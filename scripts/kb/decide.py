#!/usr/bin/env python3.12
"""Freeze graph decisions and verify scoped execution permissions.

Design: docs/specs/2026-12-12-graph-decisions-design.md §3 (evidence eligibility
and decisions) and §4 (execution boundaries).

What this module guarantees
----------------------------
* A decision is FROZEN, not asserted: ``freeze`` re-reads the graph with the
  system clock, recomputes the evidence eligibility from the snapshot, and
  writes the decision, its positive edges and the frozen brief into the fact
  layer.  A hand-written "PASS" is never taken as evidence -- the program
  recomputes and, if a hand-written claim contradicts the recomputation, the
  decision is refused.
* A permission is RECOMPUTED, not remembered: ``verify`` re-runs the whole
  chain (brief -> assess -> fingerprint -> edge set -> approval) and refuses
  when anything moved: new evidence, a changed parameter, a retraction, a
  changed rule file, a drifted source byte, a rewritten record.
* The fingerprint binds the decision content, the complete relevant evidence
  and counter-evidence set, the source bytes, the rule version, the task, the
  action, the effective configuration, the budget and the artifacts -- and
  EXCLUDES the decision itself and the run receipts, so writing the decision
  (or an unrelated record) does not invalidate it.
* Pre-launch records are never rewritten: the frozen Decision ID -> digest
  registry (``kb/decision-policy/legacy.json``) separates them from the
  post-launch decisions; a legacy record never authorizes execution.
* The write path is transactional: one writer at a time (``graph_lock``), a
  staging area plus a transaction marker (``.runtime/graph-publishing``) for
  the multi-file replacement, readers that meet an unfinished transaction
  refuse, and recovery validates the old and the new digests before it
  finishes or rolls forward.

Pure read paths (``verify``) never take the lock and never write state: the
action store (task 4) holds the same lock before it opens its transaction and
then calls ``verify``.
"""
from __future__ import annotations

import fcntl
import hashlib
import json
import math
import os
import re
import shutil
import sys
import time
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from approval import (  # noqa: E402  -- trusted sibling module
    ApprovalDenied,
    canonical_json,
    canonical_sha256,
    parse_instant,
    pilot_consumptions,
    pilot_identity,
    plan_budget,
    verify_signature,
)
from brief import brief, snapshot  # noqa: E402
from eligibility import assess  # noqa: E402

SCHEME = "graph-decisions/v1"
LEGACY_SCHEME = "graph-decisions/legacy/1"

LEGACY_FILE = "kb/decision-policy/legacy.json"
RULES_FILE = "sop-package/rules/R-graph-decisions.yaml"
PILOT_RULES_FILE = "sop-package/rules/R8P-screening-pilot.yaml"

RUNTIME_DIR = ".runtime"
LOCK_FILE = "graph.lock"
PUBLISH_MARKER = "graph-publishing"
STAGING_DIR = "staging"

#: the decision content the design requires (§3).  Every one of them must be
#: present and non-empty: a decision without a disconfirming condition or a
#: stop condition is not a decision.
DECISION_FIELDS = (
    "statement",
    "hypothesis",
    "expected_observation",
    "disconfirming_condition",
    "alternatives",
    "stop_condition",
    "budget",
    "risk_checks",
    "owner",
    "control",
    "scope",
)

PURPOSES = ("TRAIN", "SUBMIT")
DECISIONS = ("RUN", "PILOT", "DEFER", "REJECT")
AUTHORIZING_DECISIONS = ("RUN", "PILOT")

#: the append-only anchor outside the frozen record: decision_id -> fingerprint.
#: A decision id is derived from its own content and the fingerprint lives
#: inside the bound record, so a record whose budget was edited and whose
#: fingerprint was recomputed with the public algorithm would otherwise look
#: self-consistent.  The anchor is written once, at freeze time, into a
#: separate file and is never rewritten.
ANCHOR_FILE = "kb/decision-policy/registry.jsonl"

#: the permit-binding fields Task 4 consumes verbatim (single key, no guessing)
AUTHORIZATION_FIELDS = (
    "decision_id",
    "decision",
    "purpose",
    "task_id",
    "hypothesis_id",
    "plan_id",
    "budget_minutes",
    "plan_budget_minutes",
)

#: the fields the proposer ASSERTS (a claim), as opposed to the fields the
#: freezer COMPUTES from the graph (evidence sets, assessment, fingerprint).
#: The frozen record marks the two kinds separately so a downstream reader
#: cannot mistake a proposer's sentence for a recomputed fact.
ASSERTED_FIELDS = DECISION_FIELDS

#: the fields the freezer computes, per frozen record
COMPUTED_FIELDS = (
    "eligible",
    "adverse",
    "unresolved",
    "positive_refs",
    "counter_refs",
    "assessment",
    "artifacts",
    "brief_snapshot",
    "fingerprint",
    "plan_budget_minutes",
)

#: positive-evidence edges: the decision's positive edge set must equal the
#: set of citations the decision makes as its positive basis.
POSITIVE_EDGE_RELATIONS = ("DEPENDS_ON", "CONSUMES_KNOWLEDGE")

#: default fact file per entity type (only used for records that are new to
#: the graph; an existing record stays in the file that already holds it).
TYPE_FILES = {
    "Competition": "domain",
    "Task": "domain",
    "Scope": "domain",
    "MetricDefinition": "domain",
    "Environment": "domain",
    "HostContract": "domain",
    "RewardVersion": "assets",
    "PolicyAsset": "assets",
    "Experiment": "experiments",
    "TrainingRun": "evaluations",
    "EvaluationRun": "evaluations",
    "MetricResult": "evaluations",
    "Settlement": "evaluations",
}
DEFAULT_FACT_FILE = "knowledge"
FACT_FILES = ("domain", "assets", "experiments", "evaluations", "knowledge", "learning")
RELATION_FILE = "relations"


class DecisionDenied(Exception):
    """A decision could not be frozen or could not authorize an execution."""

    def __init__(self, reason: str, detail: str = ""):
        super().__init__(reason if not detail else f"{reason}: {detail}")
        self.reason = reason
        self.detail = detail


# ---------------------------------------------------------------------------
# small helpers
# ---------------------------------------------------------------------------
def _now() -> datetime:
    """the system clock; the decision time is never taken from a file."""
    return datetime.now(timezone.utc)


def _iso(dt: datetime) -> str:
    return dt.astimezone(timezone.utc).isoformat()


def sha256_bytes(payload: bytes) -> str:
    return hashlib.sha256(payload).hexdigest()


def _digest_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def _resolve_source(root: Path, rel: str):
    """resolve a recorded source path (same order as scripts/kb/eligibility.py)."""
    root = Path(root)
    for base in (root, root / ".work", root / "kb"):
        cand = base / rel
        try:
            if cand.is_file():
                return cand
        except OSError:
            continue
    return None


def _nonempty(value) -> bool:
    if isinstance(value, str):
        return bool(value.strip())
    if isinstance(value, (list, tuple, dict)):
        return len(value) > 0
    return value is not None


#: optional accounting annotation carried on a frozen decision (F5, K87).
#: It is NOT part of the decision content, NOT in DECISION_FIELDS, and NOT in
#: the fingerprint preimage: recording how much time a decision cost can never
#: change what the decision authorizes, and adding it later does not need a
#: re-freeze.  The four categories are the ones the F5 review (P2) asked for;
#: ``no_framework_baseline_minutes`` carries the second P2 half (the overhead
#: that would have happened without the framework) so the record can express
#: NET incremental overhead, not only the gross figure.
OVERHEAD_CATEGORIES = ("agent_reasoning", "human_review", "verification", "waiting")
OVERHEAD_BASELINE_KEY = "no_framework_baseline_minutes"


def _overhead_number(value, label: str) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise DecisionDenied("overhead_minutes_invalid", f"{label}={value!r}")
    v = float(value)
    if not math.isfinite(v) or v < 0:
        raise DecisionDenied("overhead_minutes_invalid", f"{label}={value!r}")
    return v


def _overhead_minutes(value) -> dict:
    """validate the optional F5 accounting annotation.

    Accepts either a single non-negative number of minutes (recorded as the
    gross total, no category breakdown) or a mapping of the four categories with
    optional ``total`` (defaulting to their sum) and optional
    ``no_framework_baseline_minutes`` (the overhead that would have occurred
    without the framework; P2's deduction half).  When a baseline is present,
    ``net_incremental_minutes`` is recorded as gross minus baseline.  A ``total``
    that contradicts the category sum is refused, as is any non-numeric,
    negative, non-finite, boolean or unknown-key input: a malformed overhead
    annotation is never silently dropped.
    """
    if isinstance(value, bool):
        raise DecisionDenied("overhead_minutes_invalid", repr(value))
    if isinstance(value, (int, float)):
        return {"total": _overhead_number(value, "total")}
    if isinstance(value, dict):
        allowed = set(OVERHEAD_CATEGORIES) | {"total", OVERHEAD_BASELINE_KEY}
        unknown = sorted(set(value) - allowed)
        if unknown:
            raise DecisionDenied("overhead_minutes_invalid",
                                 f"unknown categories: {', '.join(unknown)}")
        out = {}
        for key in OVERHEAD_CATEGORIES:
            if value.get(key) is not None:
                out[key] = _overhead_number(value[key], key)
        total = value.get("total")
        if total is None:
            total = sum(out.values())
        else:
            total = _overhead_number(total, "total")
            if abs(total - sum(out.values())) > 1e-9:
                raise DecisionDenied(
                    "overhead_total_mismatch",
                    f"declared total {total:g} contradicts the category sum "
                    f"{sum(out.values()):g}; the gross figure must be the sum of the "
                    f"categories it breaks down")
        out["total"] = total
        if value.get(OVERHEAD_BASELINE_KEY) is not None:
            baseline = _overhead_number(value[OVERHEAD_BASELINE_KEY], OVERHEAD_BASELINE_KEY)
            out[OVERHEAD_BASELINE_KEY] = baseline
            out["net_incremental_minutes"] = total - baseline
        return out
    raise DecisionDenied("overhead_minutes_invalid", repr(value))


#: optional F1b prospective audit block carried on a frozen decision (F1b-C).
#: Like ``overhead_minutes`` it is proposer-asserted, listed in
#: ``provenance.asserted_fields`` and kept out of the fingerprint preimage: the
#: decision-time record of what the deciding arm saw and chose can never change
#: what the decision authorizes.  It is the machine half of the F1b harness -- a
#: later audit reads the decision-time view, never a reconstruction.
PROSPECTIVE_ARMS = ("framework", "no_framework")
#: the complete brief envelope an arm must have seen (F1a's disclosed confound
#: was a trimmed envelope; the block refuses an incomplete one).
PROSPECTIVE_RETRIEVAL_KEYS = (
    "query_status", "cutoff", "snapshot_id", "conflicts", "evidence_gaps",
    "pending_exclusions", "reopen_conditions",
)
PROSPECTIVE_FIELDS = (
    "arm", "task_environment", "retrieval", "sop_version", "decision",
    "alternatives", "expected", "uncertainties", "budget", "stop_condition",
)


def _prospective_text(value, label: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise DecisionDenied("prospective_invalid", f"{label}={value!r}")
    return value


def _prospective_budget(value) -> object:
    if isinstance(value, bool):
        raise DecisionDenied("prospective_invalid", repr(value))
    if isinstance(value, (int, float)):
        v = float(value)
        if not math.isfinite(v) or v < 0:
            raise DecisionDenied("prospective_invalid", repr(value))
        return value
    if isinstance(value, dict) and value:
        for key, item in value.items():
            if isinstance(item, bool) or not isinstance(item, (int, float)) \
                    or not math.isfinite(float(item)) or float(item) < 0:
                raise DecisionDenied("prospective_invalid", f"budget[{key!r}]={item!r}")
        return dict(value)
    raise DecisionDenied("prospective_invalid", repr(value))


def _prospective(value, decision: str) -> dict:
    """validate the optional F1b prospective audit block.

    The block is complete or refused: every field present, no unknown key, the
    full seven-key retrieval envelope, a non-empty statement for every sentence
    field, and a budget that is a finite non-negative number or mapping.  Two
    contradictions are refused rather than recorded: the block's ``decision``
    must equal the decision being frozen, and the arm must agree with its SOP
    version (a framework arm names the SOP it followed; a no-framework arm
    claims none).  Nothing here is verified against the graph: the block is an
    assertion and is labelled as one.
    """
    if not isinstance(value, dict):
        raise DecisionDenied("prospective_invalid", type(value).__name__)
    unknown = sorted(set(value) - set(PROSPECTIVE_FIELDS))
    missing = [key for key in PROSPECTIVE_FIELDS if key not in value]
    if unknown or missing:
        raise DecisionDenied(
            "prospective_invalid",
            f"unknown keys: {unknown or 'none'}; missing keys: {missing or 'none'}")
    arm = value["arm"]
    if arm not in PROSPECTIVE_ARMS:
        raise DecisionDenied("prospective_invalid", f"arm={arm!r}")
    for key in ("task_environment", "expected", "stop_condition"):
        _prospective_text(value[key], key)
    sop = value["sop_version"]
    if arm == "framework":
        if not isinstance(sop, str) or not sop.strip():
            raise DecisionDenied(
                "prospective_arm_contradiction",
                "a framework-arm record must name the SOP version it followed")
    elif sop is not None:
        raise DecisionDenied(
            "prospective_arm_contradiction",
            "a no-framework arm must not claim an SOP version")
    retrieval = value["retrieval"]
    if not isinstance(retrieval, dict):
        raise DecisionDenied("prospective_invalid", f"retrieval={retrieval!r}")
    extra = sorted(set(retrieval) - set(PROSPECTIVE_RETRIEVAL_KEYS))
    absent = [key for key in PROSPECTIVE_RETRIEVAL_KEYS if key not in retrieval]
    if extra or absent:
        raise DecisionDenied(
            "prospective_invalid",
            f"retrieval envelope: unknown keys {extra or 'none'}, "
            f"missing keys {absent or 'none'}")
    _prospective_text(retrieval["query_status"], "retrieval.query_status")
    _prospective_text(retrieval["cutoff"], "retrieval.cutoff")
    snapshot_id = retrieval["snapshot_id"]
    if snapshot_id is not None and (not isinstance(snapshot_id, str) or not snapshot_id.strip()):
        raise DecisionDenied("prospective_invalid", f"retrieval.snapshot_id={snapshot_id!r}")
    for key in PROSPECTIVE_RETRIEVAL_KEYS[3:]:
        if not isinstance(retrieval[key], list):
            raise DecisionDenied("prospective_invalid", f"retrieval.{key} must be a list")
    if value["decision"] != decision:
        raise DecisionDenied(
            "prospective_decision_mismatch",
            f"the block records {value['decision']!r} but the decision being "
            f"frozen is {decision!r}")
    alternatives = value["alternatives"]
    if not isinstance(alternatives, list) or not alternatives:
        raise DecisionDenied("prospective_invalid", "alternatives must be a non-empty list")
    for alt in alternatives:
        _prospective_text(alt, "alternatives[]")
    uncertainties = value["uncertainties"]
    if not isinstance(uncertainties, list) or \
            not all(isinstance(item, str) for item in uncertainties):
        raise DecisionDenied("prospective_invalid",
                             "uncertainties must be a list of strings")
    return {key: value[key] for key in PROSPECTIVE_FIELDS} | {
        "retrieval": dict(retrieval),
        "budget": _prospective_budget(value["budget"]),
    }


def _canonical_invocation(invocation) -> str:
    return canonical_json(invocation)


# ---------------------------------------------------------------------------
# the legacy (pre-launch) registry
# ---------------------------------------------------------------------------
def legacy_digest(entity: dict) -> str:
    """the canonical content digest of a record (the legacy registry's value)."""
    return canonical_sha256(entity)


def legacy_registry(root: Path) -> dict:
    """the frozen pre-launch Decision ID -> digest registry."""
    path = Path(root) / LEGACY_FILE
    if not path.is_file():
        return {}
    try:
        doc = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return {}
    entries = doc.get("entries") if isinstance(doc, dict) else None
    if not isinstance(entries, dict):
        return {}
    return {k: v for k, v in entries.items() if isinstance(v, str)}


# ---------------------------------------------------------------------------
# the write path: lock, transaction marker, staging, recovery
# ---------------------------------------------------------------------------
def _runtime(root: Path) -> Path:
    return Path(root) / RUNTIME_DIR


def _marker_path(root: Path) -> Path:
    return _runtime(root) / PUBLISH_MARKER


@contextmanager
def graph_lock(root: Path):
    """exclusive writer lock for this graph (``.runtime/graph.lock``).

    Task 4 holds the SAME lock before it opens its transaction and then calls
    ``decide.verify``; ``verify`` itself never takes the lock (it is a pure
    read path) and never mutates state.
    """
    rt = _runtime(root)
    rt.mkdir(parents=True, exist_ok=True)
    lock_path = rt / LOCK_FILE
    fd = os.open(str(lock_path), os.O_CREAT | os.O_RDWR, 0o644)
    try:
        fcntl.flock(fd, fcntl.LOCK_EX)
        yield lock_path
    finally:
        try:
            fcntl.flock(fd, fcntl.LOCK_UN)
        finally:
            os.close(fd)


def pending_transaction(root: Path) -> dict | None:
    """the unfinished publish transaction, if any."""
    path = _marker_path(root)
    if not path.is_file():
        return None
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return {"txid": None, "files": {}, "unreadable": True}


def assert_graph_readable(root: Path) -> None:
    """refuse to read a graph while a publish transaction is unfinished."""
    pending = pending_transaction(root)
    if pending is not None:
        raise DecisionDenied(
            "graph_publish_in_progress",
            "the fact layer is mid-replacement; a reader must not see half a graph")


def _recover(root: Path) -> None:
    """finish or discard an unfinished transaction, validating both digests."""
    pending = pending_transaction(root)
    if pending is None:
        return
    root = Path(root)
    files = pending.get("files") or {}
    if not files:
        _clear_transaction(root, pending)
        return
    staged = root / (pending.get("staged_dir") or "")
    applied, untouched, foreign = [], [], []
    for rel, spec in files.items():
        target = root / rel
        current = _digest_file(target) if target.is_file() else None
        if current == spec.get("new_sha256"):
            applied.append(rel)
        elif current == spec.get("old_sha256"):
            untouched.append(rel)
        else:
            foreign.append(rel)
    if foreign:
        raise DecisionDenied(
            "graph_publish_conflict",
            f"the fact layer changed under an unfinished transaction: {sorted(foreign)}")
    if untouched:
        # roll forward: the staged content is the only consistent target
        for rel in untouched:
            spec = files[rel]
            staged_file = staged / rel
            if not staged_file.is_file():
                raise DecisionDenied(
                    "graph_publish_unrecoverable",
                    f"the staged content for {rel} is gone; the transaction cannot be finished")
            if _digest_file(staged_file) != spec.get("new_sha256"):
                raise DecisionDenied(
                    "graph_publish_unrecoverable",
                    f"the staged content for {rel} does not match the recorded new digest")
            os.replace(str(staged_file), str(root / rel))
    _clear_transaction(root, pending)


def _clear_transaction(root: Path, pending: dict) -> None:
    staged = Path(root) / (pending.get("staged_dir") or "")
    marker = _marker_path(root)
    try:
        marker.unlink()
    except OSError:
        pass
    if staged.is_dir() and str(staged).startswith(str(_runtime(root))):
        shutil.rmtree(staged, ignore_errors=True)


def _fact_path(root: Path, name: str) -> Path:
    return Path(root) / "kb" / "data" / f"{name}.jsonl"


def _read_lines(path: Path) -> list[str]:
    if not path.is_file():
        return []
    return [line for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def _target_file(root: Path, record: dict) -> str:
    """the fact file a new record belongs to (existing records keep their file)."""
    rid = record.get("id")
    for name in FACT_FILES:
        for line in _read_lines(_fact_path(root, name)):
            try:
                ent = json.loads(line)
            except json.JSONDecodeError:
                continue
            if isinstance(ent, dict) and ent.get("id") == rid:
                return name
    etype = record.get("type")
    return TYPE_FILES.get(etype, DEFAULT_FACT_FILE)


def _line_style(lines: list[str]) -> str:
    """the serialization style of a fact file, so an appended line matches."""
    for line in lines:
        try:
            parsed = json.loads(line)
        except json.JSONDecodeError:
            continue
        if not isinstance(parsed, dict):
            continue
        if json.dumps(parsed, ensure_ascii=False) == line:
            return "default"
        if canonical_json(parsed) == line:
            return "canonical"
    return "default"


def _serialize(obj: dict, style: str) -> str:
    if style == "canonical":
        return canonical_json(obj)
    # the repository convention for the fact layer (json.dumps defaults)
    return json.dumps(obj, ensure_ascii=False)


def _append_lines(existing: list[str], objects: list[dict]) -> list[str]:
    """the append-only delta of ``objects`` that ``existing`` does not carry.

    The comparison is on PARSED content (canonical form), never on the raw
    line: the repository's fact files use the default json.dumps style while
    ``canonical_json`` uses compact separators, so a raw comparison would
    never match and would append a second serialization of the same edge.
    """
    seen = set()
    for line in existing:
        try:
            parsed = json.loads(line)
        except json.JSONDecodeError:
            continue
        if isinstance(parsed, dict):
            seen.add(canonical_json(parsed))
    style = _line_style(existing)
    out: list[str] = []
    for obj in objects:
        payload = canonical_json(obj)
        if payload in seen:
            continue
        seen.add(payload)
        out.append(_serialize(obj, style))
    return out


def publish(root: Path, expected_snapshot: str, records: list[dict],
            edges: list[dict], appends: dict[str, list[dict]] | None = None) -> None:
    """append records and edges to the fact layer, transactionally.

    The caller states the snapshot it expects to write onto; a graph that moved
    under it is a conflict, not an overwrite.  The replacement of the several
    fact files is protected by a staging area plus the transaction marker
    ``.runtime/graph-publishing``: a reader that meets the marker must refuse,
    and a crash is recovered by validating the old and the new digests.

    ``appends`` maps a root-relative path to the objects its append-only file
    gains in the same transaction (the decision anchor lives there, so a
    frozen record and its anchor are written together or not at all).
    """
    root = Path(root)
    with graph_lock(root):
        _recover(root)
        snap = _read_snapshot(root)
        if snap.get("query_status") != "OK":
            raise DecisionDenied("snapshot_error", str(snap.get("error")))
        if expected_snapshot not in (None, "") and \
                snap.get("snapshot_id") != expected_snapshot:
            raise DecisionDenied(
                "snapshot_mismatch",
                f"the graph changed since the expected snapshot "
                f"({expected_snapshot} -> {snap.get('snapshot_id')})")

        new_lines: dict[str, list[str]] = {}
        for record in records or []:
            if not isinstance(record, dict) or not record.get("id"):
                raise DecisionDenied("record_not_an_entity",
                                     "every record needs an id")
            name = _target_file(root, record)
            if name not in new_lines:
                new_lines[name] = _read_lines(_fact_path(root, name))
            lines = new_lines[name]
            payload = canonical_json(record)
            known = False
            for existing in lines:
                try:
                    ent = json.loads(existing)
                except json.JSONDecodeError:
                    continue
                if not isinstance(ent, dict) or ent.get("id") != record["id"]:
                    continue
                known = True
                if canonical_json(ent) != payload:
                    raise DecisionDenied(
                        "immutable_record",
                        f"{record['id']} already exists with different content; "
                        "a frozen record is never rewritten")
                break
            if not known:
                lines.append(_serialize(record, _line_style(lines)))

        edge_lines: list[str] = []
        existing_edges = _read_lines(_fact_path(root, RELATION_FILE))
        for edge in edges or []:
            if not isinstance(edge, dict):
                raise DecisionDenied("edge_not_an_edge", repr(edge))

        # the edge delta is computed on PARSED content, so an edge that already
        # exists in another serialization is not appended a second time
        edge_lines = _append_lines(existing_edges, [e for e in (edges or [])
                                                    if isinstance(e, dict)])
        append_delta: dict[str, list[str]] = {}
        for rel, objects in (appends or {}).items():
            if not isinstance(rel, str) or not rel or rel.startswith("/") or ".." in rel:
                raise DecisionDenied("append_path_invalid", repr(rel))
            target = root / rel
            existing_lines = _read_lines(target)
            delta = _append_lines(existing_lines, [o for o in objects
                                                   if isinstance(o, dict)])
            if delta:
                append_delta[rel] = delta

        # stage every file that changes, then replace them under the marker
        rt = _runtime(root)
        txid = f"{os.getpid()}-{int(time.time() * 1000)}"
        staged = rt / STAGING_DIR / txid
        marker_files: dict[str, dict] = {}
        staged_files: list[tuple[Path, Path]] = []
        try:
            for name, lines in new_lines.items():
                rel = f"kb/data/{name}.jsonl"
                target = root / rel
                old = target.read_bytes() if target.is_file() else b""
                new = ("\n".join(lines) + "\n").encode("utf-8")
                if new == old:
                    continue
                staged_file = staged / rel
                staged_file.parent.mkdir(parents=True, exist_ok=True)
                staged_file.write_bytes(new)
                marker_files[rel] = {"old_sha256": sha256_bytes(old),
                                     "new_sha256": sha256_bytes(new)}
                staged_files.append((staged_file, target))
            if edge_lines:
                rel = f"kb/data/{RELATION_FILE}.jsonl"
                target = root / rel
                old = target.read_bytes() if target.is_file() else b""
                new = ("\n".join(existing_edges + edge_lines) + "\n").encode("utf-8")
                if new != old:
                    staged_file = staged / rel
                    staged_file.parent.mkdir(parents=True, exist_ok=True)
                    staged_file.write_bytes(new)
                    marker_files[rel] = {"old_sha256": sha256_bytes(old),
                                         "new_sha256": sha256_bytes(new)}
                    staged_files.append((staged_file, target))
            for rel, delta in append_delta.items():
                target = root / rel
                old = target.read_bytes() if target.is_file() else b""
                new = old + (("\n".join(delta) + "\n").encode("utf-8"))
                staged_file = staged / rel
                staged_file.parent.mkdir(parents=True, exist_ok=True)
                staged_file.write_bytes(new)
                marker_files[rel] = {"old_sha256": sha256_bytes(old),
                                     "new_sha256": sha256_bytes(new)}
                staged_files.append((staged_file, target))

            if not staged_files:
                return  # nothing to write: the graph already carries the records

            marker = {"txid": txid, "staged_dir": str(staged.relative_to(root)),
                      "files": marker_files}
            marker_path = _marker_path(root)
            tmp_marker = marker_path.with_suffix(".tmp")
            tmp_marker.write_text(canonical_json(marker) + "\n", encoding="utf-8")
            os.replace(str(tmp_marker), str(marker_path))
            for staged_file, target in staged_files:
                os.replace(str(staged_file), str(target))
        except Exception:
            # the marker stays: the recovery validates the old and the new
            # digests and finishes (or rolls forward) the transaction
            raise
        _clear_transaction(root, {"staged_dir": str(staged.relative_to(root))})


# ---------------------------------------------------------------------------
# reading the graph
# ---------------------------------------------------------------------------
def _read_snapshot(root: Path) -> dict:
    assert_graph_readable(root)
    return snapshot(Path(root))


def _rules(snap: dict) -> dict:
    raw = snap.get("files", {}).get(RULES_FILE)
    if raw is None:
        raise DecisionDenied("rules_missing", RULES_FILE)
    try:
        rules = json.loads(raw.decode("utf-8"))
    except (ValueError, UnicodeDecodeError) as exc:
        raise DecisionDenied("rules_unparseable", str(exc)) from exc
    return rules


def _pilot_rules(snap: dict) -> dict:
    raw = snap.get("files", {}).get(PILOT_RULES_FILE)
    if raw is None:
        raise DecisionDenied("pilot_rules_missing", PILOT_RULES_FILE)
    try:
        rules = json.loads(raw.decode("utf-8"))
    except (ValueError, UnicodeDecodeError) as exc:
        raise DecisionDenied("pilot_rules_unparseable", str(exc)) from exc
    return rules


def _candidate_of(proposal: dict) -> dict:
    invocation = proposal.get("invocation") or {}
    fields = {
        "mechanism": invocation.get("mechanism"),
        "control": invocation.get("control"),
        "protocol": invocation.get("protocol"),
        "world": invocation.get("world"),
        "seed_usage": invocation.get("seed_usage"),
        "action": invocation.get("action"),
        "route": invocation.get("route"),
        "task_version": proposal.get("task_version"),
        "hypothesis": proposal.get("hypothesis"),
    }
    return {k: v.strip() for k, v in fields.items()
            if isinstance(v, str) and v.strip()}


def _brief_for(snap: dict, proposal: dict, cutoff: str) -> dict:
    report = brief(snap, proposal["task_id"], cutoff, _candidate_of(proposal))
    if report.get("query_status") == "ERROR":
        raise DecisionDenied("brief_error", str(report.get("blockers")))
    if report.get("truncated"):
        raise DecisionDenied("brief_truncated",
                             "a truncated brief cannot produce an execution permission")
    if report.get("scope_match") != "MATCH":
        raise DecisionDenied("brief_scope_mismatch",
                             str(report.get("scope_match")))
    if report.get("blockers"):
        raise DecisionDenied("brief_blocked", str(report.get("blockers")))
    if report.get("query_status") == "EMPTY" and \
            proposal.get("decision") in AUTHORIZING_DECISIONS:
        raise DecisionDenied("no_relevant_knowledge",
                             "the brief holds no relevant knowledge for this task")
    return report


def _assessment(snap: dict, report: dict, proposal: dict, at: str) -> dict:
    assess_proposal = {
        "task_id": proposal["task_id"],
        "purpose": proposal["purpose"],
        "decision": proposal["decision"],
        "evidence_refs": list(proposal.get("evidence_refs") or []),
        "invocation": proposal.get("invocation") or {},
    }
    return assess(snap, report, assess_proposal, at)


def _dispositions(proposal: dict) -> dict:
    raw = proposal.get("evidence_dispositions")
    if not isinstance(raw, list):
        raise DecisionDenied("dispositions_missing",
                             "the proposal must carry a per-item disposition list")
    out = {}
    for row in raw:
        if not isinstance(row, dict) or not isinstance(row.get("id"), str):
            raise DecisionDenied("disposition_malformed", repr(row))
        if row["id"] in out:
            raise DecisionDenied("disposition_duplicated", row["id"])
        if not _nonempty(row.get("impact")):
            raise DecisionDenied(
                "disposition_without_impact",
                f"{row['id']} has no concrete impact on the decision")
        out[row["id"]] = {"impact": str(row["impact"]).strip(),
                          "disposition": str(row.get("disposition") or "").strip()}
    return out


# ---------------------------------------------------------------------------
# the fingerprint
# ---------------------------------------------------------------------------
def _source_digests(root: Path, entity: dict) -> dict:
    out = {}
    refs = list(entity.get("source_refs") or [])
    data = entity.get("data")
    if isinstance(data, dict):
        refs += list(data.get("source_refs") or [])
    for ref in refs:
        if not isinstance(ref, dict):
            continue
        path = ref.get("path")
        if not isinstance(path, str) or not path:
            continue
        found = _resolve_source(root, path)
        if found is not None:
            out[path] = _digest_file(found)
    return out


def _fingerprint(*, root: Path, snap: dict, proposal: dict, report: dict,
                 assessment: dict, dispositions: dict, artifacts: dict) -> str:
    """the binding over decision content, evidence, sources, rules and config."""
    entities = snap.get("entities") or {}
    evidence, counter = {}, {}
    deps = assessment.get("dependencies") or {}
    for bucket, target in (("eligible", evidence), ("adverse", counter)):
        for eid in assessment.get(bucket) or []:
            ent = entities.get(eid)
            if not isinstance(ent, dict):
                continue
            target[eid] = {
                "entity": legacy_digest(ent),
                "dependency": deps.get(eid),
                "sources": _source_digests(root, ent),
            }
    rules_raw = snap.get("files", {}).get(RULES_FILE)
    rules = {
        "rule": "R-graph-decisions",
        "version": (_rules(snap) or {}).get("version"),
        "sha256": sha256_bytes(rules_raw) if rules_raw is not None else None,
    }
    pilot_raw = snap.get("files", {}).get(PILOT_RULES_FILE)
    preimage = {
        "scheme": SCHEME,
        "task": {"task_id": proposal["task_id"],
                 "task_version": report.get("task_version")},
        "action": {"purpose": proposal["purpose"], "decision": proposal["decision"]},
        "config": {"invocation": proposal.get("invocation") or {}},
        "budget": proposal.get("budget"),
        "decision": {k: proposal.get(k) for k in DECISION_FIELDS},
        "round_plan": proposal.get("round_plan"),
        "evidence": evidence,
        "counter": counter,
        "dispositions": dispositions,
        "rules": rules,
        "pilot_rules_sha256": sha256_bytes(pilot_raw) if pilot_raw is not None else None,
        "artifacts": artifacts,
    }
    return canonical_sha256(preimage)


def _artifacts(root: Path, proposal: dict) -> dict:
    """the declared artifacts, checked against the bytes on disk."""
    declared = proposal.get("artifacts") or {}
    if not isinstance(declared, dict):
        raise DecisionDenied("artifacts_malformed", "artifacts must be a path -> digest map")
    out = {}
    for path, digest in declared.items():
        if not isinstance(path, str) or not path:
            raise DecisionDenied("artifact_path_invalid", repr(path))
        found = _resolve_source(root, path)
        if found is None:
            raise DecisionDenied("artifact_unreachable", path)
        current = _digest_file(found)
        if isinstance(digest, str) and digest and digest != current:
            raise DecisionDenied("artifact_drift",
                                 f"{path}: declared {digest}, on disk {current}")
        out[path] = current
    return out


# ---------------------------------------------------------------------------
# R8-P: the controlled screening pilot
# ---------------------------------------------------------------------------
def pilot_request_digest(pilot: dict) -> str:
    """the digest of the pilot request itself (without the signature).

    The normalized minute fields are mirrors of the declared ones (a block
    that declares both with different values is refused), so they are not
    part of the digest.
    """
    core = {k: v for k, v in pilot.items()
            if k not in ("approval_signature", "request_digest",
                         "maximum_wallclock_minutes", "allocated_budget_minutes")}
    return sha256_bytes(canonical_json(core).encode("utf-8"))


def _minutes(value):
    """a duration in minutes: a number, '15', '15min' or {'minutes': 15}."""
    if isinstance(value, bool):
        return None
    if isinstance(value, (int, float)):
        return float(value)
    if isinstance(value, dict):
        value = value.get("minutes")
        if isinstance(value, bool):
            return None
        if isinstance(value, (int, float)):
            return float(value)
        value = None
    if isinstance(value, str):
        text = value.strip().lower().replace("min", "").replace("minutes", "").strip()
        try:
            return float(text)
        except ValueError:
            return None
    return None


def pilot_approval_payload(pilot: dict, purpose: str) -> bytes:
    """the frozen authorization content that the approver signs.

    It carries the pilot's own content, the purpose namespace and the
    validity window -- and NOT the signature itself.
    """
    wall = _minutes(pilot.get("maximum_wallclock_minutes"))
    if wall is None:
        wall = _minutes(pilot.get("maximum_wallclock"))
    allocated = _minutes(pilot.get("allocated_budget_minutes"))
    if allocated is None:
        allocated = _minutes(pilot.get("allocated_budget"))
    content = {
        "scheme": "graph-decisions/approval/1",
        "purpose": purpose,
        "signer": pilot.get("independent_approver"),
        "plan_id": pilot.get("plan_id"),
        "canonical_hypothesis_id": pilot.get("canonical_hypothesis_id")
        or pilot.get("hypothesis_id"),
        "mechanism": pilot.get("mechanism"),
        "task": pilot.get("task"),
        "control": pilot.get("control"),
        "maximum_wallclock_minutes": wall,
        "allocated_budget_minutes": allocated,
        "baseline_reference": pilot.get("baseline_reference"),
        "valid_until": pilot.get("valid_until"),
        "request_digest": pilot.get("request_digest"),
    }
    return canonical_json(content).encode("utf-8")


def _check_pilot(root: Path, snap: dict, proposal: dict) -> dict:
    """the R8-P gate for a PILOT decision (rules in the R8-P rule file)."""
    return check_pilot_request(proposal, rules=_pilot_rules(snap))


def check_pilot_request(proposal: dict, *, rules: dict) -> dict:
    """the R8-P gate, shared by the decision freezer and the budget entry.

    ``proposal`` carries the purpose and the ``pilot`` block (the nine
    preflight fields, the quota identity, the approval).  The gate refuses
    an incomplete request, a pilot over the cap, an over-budget allocation,
    an exhausted quota, a self-approval, an expired approval, an approval
    without a trusted key and a signature made for another purpose.
    """
    applicability = rules.get("applicability") or {}
    limits = applicability.get("limits") or {}
    approval_rules = rules.get("approval") or {}
    pilot = proposal.get("pilot")
    if not isinstance(pilot, dict):
        raise DecisionDenied("pilot_block_missing",
                             "a PILOT decision must carry its R8-P block")
    if proposal.get("purpose") != "TRAIN":
        raise DecisionDenied("pilot_purpose_invalid",
                             "a screening pilot is a training-budget exception; "
                             "it can never authorize a submission")
    for field in applicability.get("preflight_required") or []:
        if not _nonempty(pilot.get(field)):
            raise DecisionDenied("pilot_preflight_incomplete",
                                 f"R8-P requires {field} for a screening pilot")
    owner = str(pilot.get("decision_owner") or "").strip()
    approver = str(pilot.get("independent_approver") or "").strip()
    if approval_rules.get("forbid_self_approval") and approver and approver == owner:
        raise DecisionDenied("pilot_self_approved",
                             "the approver is the decision owner; the exception "
                             "must be approved by somebody else")
    cap = limits.get("max_wall_clock_minutes")
    wall = _minutes(pilot.get("maximum_wallclock_minutes"))
    declared_wall = _minutes(pilot.get("maximum_wallclock"))
    if wall is None:
        wall = declared_wall
    elif declared_wall is not None and declared_wall != wall:
        raise DecisionDenied("pilot_wallclock_inconsistent",
                             "maximum_wallclock and maximum_wallclock_minutes disagree")
    if wall is None or wall <= 0:
        raise DecisionDenied("pilot_wallclock_invalid",
                             repr(pilot.get("maximum_wallclock")))
    if isinstance(cap, (int, float)) and wall > cap:
        raise DecisionDenied("pilot_over_cap",
                             f"maximum wall clock {wall} min exceeds the R8-P cap of {cap} min")
    allocated = _minutes(pilot.get("allocated_budget_minutes"))
    declared_allocated = _minutes(pilot.get("allocated_budget"))
    if allocated is None:
        allocated = declared_allocated
    elif declared_allocated is not None and declared_allocated != allocated:
        raise DecisionDenied("pilot_allocation_inconsistent",
                             "allocated_budget and allocated_budget_minutes disagree")
    if allocated is None or allocated <= 0:
        raise DecisionDenied("pilot_allocation_invalid",
                             repr(pilot.get("allocated_budget")))
    if wall > allocated:
        raise DecisionDenied("pilot_allocation_below_wallclock",
                             f"the allocated budget {allocated} min cannot cover "
                             f"{wall} min of wall clock")
    pilot = dict(pilot)
    pilot["maximum_wallclock_minutes"] = wall
    pilot["allocated_budget_minutes"] = allocated

    identity = pilot_identity(pilot)
    for key in rules.get("quota_identity") or []:
        if not identity.get(key):
            raise DecisionDenied("pilot_identity_incomplete",
                                 f"the quota identity needs {key}")
    try:
        consumed = pilot_consumptions()
    except ApprovalDenied as exc:
        raise DecisionDenied("pilot_state_unavailable",
                             f"{exc.reason}: {exc.detail}") from exc
    same = [row for row in consumed if row.get("identity") == identity]
    max_pilots = limits.get("max_pilots_per_hypothesis")
    if isinstance(max_pilots, int) and len(same) >= max_pilots:
        raise DecisionDenied(
            "pilot_quota_exhausted",
            f"this hypothesis already consumed its screening pilot under the same "
            f"plan/mechanism/control ({len(same)} of {max_pilots}); renumbering it "
            "does not buy a second pilot")
    # the canonical (renumber-invariant) identity must be declared, because it
    # is what the quota identity and the frozen permit binding both use
    if not str(pilot.get("canonical_hypothesis_id") or "").strip():
        raise DecisionDenied(
            "pilot_identity_incomplete",
            "the pilot request must declare canonical_hypothesis_id: renumbering "
            "a pilot (hypothesis_id) must not change its quota identity")
    if "result_label" in pilot:
        allowed_labels = applicability.get("result_labels") or []
        if pilot.get("result_label") not in allowed_labels:
            raise DecisionDenied(
                "pilot_result_label_invalid",
                f"a screening pilot's result may only be labelled "
                f"{list(allowed_labels)}; got {pilot.get('result_label')!r}")

    # The plan ceiling is OWNER state, never the request's number.  A plan the
    # owner has not registered has no ceiling, and a declared ceiling that
    # differs from the registered one is a mismatch -- never a fallback.
    plan_id = str(pilot.get("plan_id") or "").strip()
    plan_budget = _plan_ceiling(plan_id, for_pilot=True)
    declared_plan = _minutes(pilot.get("plan_budget_minutes"))
    if declared_plan is None or abs(declared_plan - plan_budget) > 1e-9:
        raise DecisionDenied(
            "pilot_plan_budget_mismatch",
            f"the pilot declares a plan budget of {declared_plan} min but the "
            f"owner registry registers plan {plan_id!r} at {plan_budget:g} min")
    if limits.get("counts_against_budget", True):
        spent = sum(float(row.get("allocated_minutes") or 0)
                    for row in consumed if row.get("plan_id") == identity.get("plan_id"))
        if spent + allocated > plan_budget:
            raise DecisionDenied(
                "pilot_over_budget",
                f"the pilot allocates {allocated} min on top of {spent} min already "
                f"spent on plan {identity.get('plan_id')!r} (budget {plan_budget} min)")

    purpose = approval_rules.get("purpose_namespace")
    signature = pilot.get("approval_signature")
    if not purpose or not approver or not signature:
        raise DecisionDenied("pilot_approval_missing",
                             "a screening pilot needs an approval (approver, purpose "
                             "namespace and signature)")
    if pilot.get("approval_purpose") and pilot["approval_purpose"] != purpose:
        raise DecisionDenied("pilot_approval_purpose_mismatch",
                             f"the approval namespace must be {purpose!r}")
    valid_until = pilot.get("valid_until")
    if approval_rules.get("require_validity_window"):
        dt = parse_instant(valid_until)
        if dt is None:
            raise DecisionDenied("pilot_approval_validity_unknown",
                                 "the approval needs an offset-bearing valid_until")
    declared_digest = pilot.get("request_digest")
    if declared_digest and declared_digest != pilot_request_digest(pilot):
        raise DecisionDenied(
            "pilot_request_digest_mismatch",
            "the signed request digest does not match the pilot request")
    payload = pilot_approval_payload(pilot, purpose)
    max_validity = approval_rules.get("max_validity_minutes")
    try:
        verified = verify_signature(
            payload, "", str(purpose), Path(str(signature)),
            max_validity_minutes=max_validity if isinstance(max_validity, int) else None)
    except ApprovalDenied as exc:
        # a signature made by someone other than the declared approver is a
        # claim the request may not make: the verified principal is the fact
        if getattr(exc, "verified", None) and exc.verified == owner:
            raise DecisionDenied(
                "pilot_self_approved",
                f"the signature was made by {exc.verified!r}, who is the decision "
                "owner; the exception must be approved by somebody else") from exc
        raise DecisionDenied("pilot_approval_rejected",
                             f"{exc.reason}: {exc.detail}") from exc
    if verified == owner:
        raise DecisionDenied(
            "pilot_self_approved",
            f"the signature was made by {verified!r}, who is the decision owner; "
            "the exception must be approved by somebody else")
    if verified != approver:
        raise DecisionDenied(
            "pilot_approval_subject_mismatch",
            f"the request names {approver!r} as the approver, but the signature "
            f"was made by {verified!r}")
    return pilot


# ---------------------------------------------------------------------------
# the authorization block (the frozen Task 3 -> Task 4 interface)
# ---------------------------------------------------------------------------
def _require_authorization_field(data: dict, label: str, value) -> object:
    """read one permit-binding fact from the frozen record; never default it."""
    if isinstance(value, str):
        value = value.strip()
    if value is None or value == "" or isinstance(value, bool):
        raise DecisionDenied(
            "authorization_incomplete",
            f"the frozen record carries no {label}; the store cannot bind the "
            "permit and must not guess")
    return value


def _minutes_value(data: dict, label: str, value) -> float:
    """a positive number of minutes from the frozen record."""
    _require_authorization_field(data, label, value)
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise DecisionDenied(
            "authorization_incomplete",
            f"the frozen record's {label} is {value!r}, not a number of minutes")
    if value <= 0:
        raise DecisionDenied(
            "authorization_incomplete",
            f"the frozen record's {label} is {value!r}; a permit needs a "
            "positive budget")
    return float(value)


def authorization_block(data: dict, decision_id: str) -> dict:
    """the permit-binding fields, read from the frozen record and nowhere else.

    Field names and provenance are the frozen Task 3 -> Task 4 contract; the
    action store consumes this block verbatim (``auth["authorization"]``).
    A missing field is a refusal (``authorization_incomplete``), never a
    default, and never a value taken from the caller's invocation.
    """
    if not isinstance(data, dict):
        raise DecisionDenied("authorization_incomplete", "the record has no data")
    decision = _require_authorization_field(data, "decision", data.get("decision"))
    purpose = _require_authorization_field(data, "purpose", data.get("purpose"))
    task_id = _require_authorization_field(data, "task_id", data.get("task_id"))
    if decision == "PILOT":
        pilot = data.get("pilot")
        if not isinstance(pilot, dict):
            raise DecisionDenied(
                "authorization_incomplete",
                "a PILOT record carries no R8-P pilot block to bind the permit to")
        hypothesis_id = _require_authorization_field(
            data, "pilot.canonical_hypothesis_id", pilot.get("canonical_hypothesis_id"))
        plan_id = _require_authorization_field(
            data, "pilot.plan_id", pilot.get("plan_id"))
        budget_minutes = _minutes_value(
            data, "pilot.allocated_budget_minutes", pilot.get("allocated_budget_minutes"))
        plan_budget_minutes = _minutes_value(
            data, "pilot.plan_budget_minutes", pilot.get("plan_budget_minutes"))
    else:
        invocation = data.get("invocation")
        if not isinstance(invocation, dict):
            raise DecisionDenied(
                "authorization_incomplete",
                "the record carries no invocation to bind the permit to")
        hypothesis_id = _require_authorization_field(
            data, "invocation.hypothesis_id", invocation.get("hypothesis_id"))
        plan_id = _require_authorization_field(
            data, "invocation.plan_id", invocation.get("plan_id"))
        budget = data.get("budget")
        if not isinstance(budget, dict):
            raise DecisionDenied(
                "authorization_incomplete",
                "the record carries no budget object to bind the permit to")
        budget_minutes = _minutes_value(data, "budget.minutes", budget.get("minutes"))
        plan_budget_minutes = _minutes_value(
            data, "budget.plan_budget_minutes", budget.get("plan_budget_minutes"))
    return {
        "decision_id": decision_id,
        "decision": decision,
        "purpose": purpose,
        "task_id": task_id,
        "hypothesis_id": hypothesis_id,
        "plan_id": plan_id,
        "budget_minutes": budget_minutes,
        "plan_budget_minutes": plan_budget_minutes,
    }


def _plan_ceiling(plan_id: str, *, for_pilot: bool) -> float:
    """the plan ceiling from the OWNER-side registry (never from the request).

    Both decision kinds take their ceiling from the same owner state; a plan
    that the owner has not registered cannot be authorized at all.  A missing
    plan is a refusal, never a default.
    """
    try:
        return plan_budget(plan_id)
    except ApprovalDenied as exc:
        if exc.reason in ("plan_budget_unknown", "plan_budget_malformed",
                          "plan_id_not_declared", "no_plan_budget_registry"):
            reason = "pilot_plan_budget_unknown" if for_pilot else "plan_budget_unknown"
        else:
            # a state directory the owner never provisioned is not an unknown
            # plan: the operator sees the real cause
            reason = ("pilot_state_unavailable" if for_pilot
                      else "authorization_state_unavailable")
        raise DecisionDenied(reason, f"{exc.reason}: {exc.detail}") from exc


# ---------------------------------------------------------------------------
# freeze
# ---------------------------------------------------------------------------
def require_round_review(root: Path, snap: dict, action: str, consultation: dict) -> None:
    """The external verdict must be registered, on this action, and still byte-exact."""
    ref = consultation.get("verdict_ref")
    entity = snap["entities"].get(ref, {}) if isinstance(ref, str) else {}
    data = entity.get("data", {})
    if (not isinstance(ref, str) or not ref.startswith("ART:")
            or entity.get("type") != "EvidenceArtifact" or entity.get("origin") != "EXTERNAL"
            or data.get("action_id") != action or data.get("verification") != "VERIFIED"
            or not isinstance(data.get("path"), str)
            or not isinstance(consultation.get("summary"), str) or not consultation["summary"].strip()
            or consultation.get("disposition") not in ("CONFIRM", "REVISE", "FALSIFY", "INCONCLUSIVE")):
        raise DecisionDenied("review_required", "register this action's GPT verdict and disposition")
    try:
        path = (root / data["path"]).resolve(strict=True)
        if not path.is_relative_to(root) or not path.is_file():
            raise DecisionDenied("review_invalid", "verdict must be a repository file")
        raw = path.read_bytes()
        if not raw.decode("utf-8").strip() or sha256_bytes(raw) != data.get("sha256"):
            raise DecisionDenied("review_invalid", "empty or changed verdict")
    except (OSError, ValueError, RuntimeError) as exc:
        raise DecisionDenied("review_invalid", str(exc)) from exc


def verify_settlement(root: Path | None, action: str, state: str) -> None:
    """Final store-side check; an event detail or an inline summary cannot close a run."""
    if root is None:
        raise DecisionDenied("review_required", "close started training through scripts/kb/settle.py")
    root = Path(root).resolve()
    snap = _read_snapshot(root)
    entity = (snap.get("entities") or {}).get(f"SETTLE:{action}", {})
    data = entity.get("data", {})
    if (snap.get("query_status") != "OK" or entity.get("type") != "Settlement"
            or data.get("action_id") != action or data.get("outcome") != state
            or (state == "SETTLED" and not data.get("reading_ids"))):
        raise DecisionDenied("review_required", "no matching published settlement")
    require_round_review(root, snap, action, data.get("consultation") or {})


def _round_plan(proposal: dict, snap: dict) -> dict | None:
    """Validate before freeze and again before spending the permit."""
    if proposal["purpose"] != "TRAIN" or proposal["decision"] not in AUTHORIZING_DECISIONS:
        return None

    def require(ok, message):
        if not ok:
            raise DecisionDenied("round_plan_invalid", message)

    def finite(x):
        return type(x) in (int, float) and math.isfinite(x)

    plan = proposal.get("round_plan")
    require(isinstance(plan, dict), "TRAIN requires round_plan; see sop-package/competition.md")
    for field in ("hypothesis", "control", "expected_observation", "disconfirming_condition",
                  "stop_condition"):
        require(isinstance(proposal.get(field), str) and proposal[field].strip(), field)
    change = plan.get("change")
    require(isinstance(change, dict) and len(change) == 1, "declare exactly one change")
    name, values = next(iter(change.items()))
    require(isinstance(name, str) and name.strip() and isinstance(values, list)
            and len(values) == 2 and values[0] != values[1]
            and all(finite(x) or isinstance(x, str) and x.strip() for x in values),
            "change must name a factor and two distinct scalar settings [before, after]")
    refs = proposal["evidence_refs"]
    if proposal["decision"] == "PILOT":
        refs = [proposal["pilot"]["baseline_reference"]]
    ref = plan.get("baseline_ref")
    require(isinstance(ref, str) and ref in refs and ref in snap["entities"],
            "baseline_ref must cite the decision's evidence or the approved pilot baseline")
    require(finite(plan.get("baseline")) and finite(plan.get("min_gain")) and plan["min_gain"] > 0,
            "baseline must be finite and min_gain strictly positive")
    source = snap["entities"][ref]["data"]
    require(source.get("task_ref", proposal["task_id"]) == proposal["task_id"],
            "baseline is for another task")
    if finite(source.get("value")):
        require(plan["baseline"] == source["value"], "baseline differs from the cited value")
    metric = plan.get("metric")
    require(isinstance(metric, str) and metric.strip() and plan.get("direction") in ("lower", "higher"),
            "name a metric with units and a lower/higher direction")
    seeds = plan.get("confirm_seeds")
    require(isinstance(seeds, list) and seeds and all(type(s) is int and s >= 0 for s in seeds)
            and len(set(seeds)) == len(seeds), "confirm_seeds must be distinct nonnegative integers")
    task = snap["entities"][proposal["task_id"]]["data"]
    if metric == "best_k_s":
        require(plan["direction"] == "lower" and type(plan.get("best_k")) is int
                and 0 < plan["best_k"] <= len(seeds)
                and finite(plan.get("dnf_s")) and plan["dnf_s"] > 0,
                "best_k_s requires lower, best_k within the panel and a positive dnf_s")
        definition = snap["entities"].get(f'MET:{task["challenge_key"]}:best-half:v1', {}).get("data")
        require(task.get("task_mode") != "pvp" and (not definition or
                (definition["unit"] == "s" and definition["direction"] == "lower"
                 and 2 * plan["best_k"] == len(seeds))), "time gate incompatible with task metric")
    effective = proposal["invocation"].get("effective", {})
    require(isinstance(effective, dict), "invalid effective invocation")
    if "eval_challenge" in effective:
        require(effective["eval_challenge"] == task["challenge_key"], "wrong evaluation challenge")
    if "ts_seeds" in effective:
        for token in str(effective["ts_seeds"]).split(","):
            match = re.fullmatch(r"([0-9]+)(?:-([0-9]+))?", token.strip())
            require(match, "unrecognized in-loop seeds; use a comma list or inclusive ranges")
            lo, hi = int(match[1]), int(match[2] or match[1])
            require(lo <= hi and not any(lo <= s <= hi for s in seeds),
                    "invalid selection range or confirmation seed used in-loop")
    return {**plan, "control": proposal["control"]}


def freeze(root: Path, proposal: dict) -> str:
    """freeze a decision and return its DEC id.

    The freezer re-reads the graph with the system clock, recomputes the
    evidence eligibility, refuses a decision that does not dispose of its
    counter-evidence, and writes the decision, its positive edges and the
    frozen brief into the fact layer.  DEFER and REJECT are recorded but
    authorize nothing.
    """
    root = Path(root)
    if not isinstance(proposal, dict):
        raise DecisionDenied("proposal_not_a_dict", type(proposal).__name__)
    for key in ("task_id", "purpose", "decision", "evidence_refs", "invocation"):
        if key not in proposal:
            raise DecisionDenied("proposal_incomplete", f"missing {key}")
    if proposal["purpose"] not in PURPOSES:
        raise DecisionDenied("purpose_invalid", str(proposal["purpose"]))
    if proposal["decision"] not in DECISIONS:
        raise DecisionDenied("decision_invalid", str(proposal["decision"]))
    if not isinstance(proposal["evidence_refs"], list) or \
            not all(isinstance(x, str) for x in proposal["evidence_refs"]):
        raise DecisionDenied("evidence_refs_invalid", "evidence_refs must be a list of ids")
    if not isinstance(proposal["invocation"], dict):
        raise DecisionDenied("invocation_invalid", "invocation must be a dict")
    for field in DECISION_FIELDS:
        if field not in proposal or not _nonempty(proposal[field]):
            raise DecisionDenied("decision_field_missing",
                                 f"the decision needs a {field}")

    # -- the plan ceiling is OWNER state, for both decision kinds ----------
    # A frozen decision records the ceiling that was in force at freeze time;
    # the request can never choose it.  An authorizing decision whose plan has
    # no owner-side ceiling is refused here, before anything is written: a
    # record that could never authorize is not worth freezing.
    budget = dict(proposal.get("budget") or {})
    invocation = proposal.get("invocation") or {}
    plan_id = str(invocation.get("plan_id") or "").strip()
    hypothesis_id = str(invocation.get("hypothesis_id") or "").strip()
    pilot = None
    if proposal["decision"] in AUTHORIZING_DECISIONS:
        if proposal["decision"] == "PILOT":
            # the permit binds the pilot's own plan (data.pilot.plan_id); the
            # invocation may not name a different one
            pilot_plan = str((proposal.get("pilot") or {}).get("plan_id") or "").strip()
            if pilot_plan:
                if plan_id and plan_id != pilot_plan:
                    raise DecisionDenied(
                        "pilot_plan_identity_mismatch",
                        f"the invocation names plan {plan_id!r} but the pilot "
                        f"request names {pilot_plan!r}; a decision binds one plan")
                plan_id = pilot_plan
        if not plan_id:
            raise DecisionDenied(
                "authorization_incomplete",
                "an authorizing decision must bind its plan (invocation.plan_id)")
        if not hypothesis_id and proposal["decision"] == "RUN":
            raise DecisionDenied(
                "authorization_incomplete",
                "an authorizing RUN must bind its hypothesis "
                "(invocation.hypothesis_id)")
        ceiling = _plan_ceiling(plan_id,
                                for_pilot=proposal["decision"] == "PILOT")
        declared = _minutes(budget.get("plan_budget_minutes"))
        if declared is None and proposal["decision"] == "PILOT":
            declared = _minutes((proposal.get("pilot") or {}).get("plan_budget_minutes"))
        if declared is not None and abs(declared - ceiling) > 1e-9:
            reason = ("pilot_plan_budget_mismatch"
                      if proposal["decision"] == "PILOT" else "plan_budget_mismatch")
            raise DecisionDenied(
                reason,
                f"the request declares a plan budget of {declared:g} min but the "
                f"owner registry registers plan {plan_id!r} at {ceiling:g} min")
        budget["plan_budget_minutes"] = ceiling
        proposal = {**proposal, "budget": budget}

    at = _now()
    at_iso = _iso(at)
    snap = _read_snapshot(root)
    if snap.get("query_status") != "OK":
        raise DecisionDenied("snapshot_error", str(snap.get("error")))

    if proposal["decision"] == "PILOT":
        pilot = _check_pilot(root, snap, proposal)
        # The quota is consumed by the frozen PILOT decision itself, in the
        # same transaction: a second freeze of the same pilot identity is
        # refused here, so the quota does not depend on a later ledger.
        identity = pilot_identity(pilot)
        for eid, ent in sorted((snap.get("entities") or {}).items()):
            d = ent.get("data") or {}
            if ent.get("type") != "Decision" or d.get("scheme") != SCHEME:
                continue
            if d.get("decision") != "PILOT":
                continue
            other = d.get("pilot")
            if isinstance(other, dict) and pilot_identity(other) == identity:
                raise DecisionDenied(
                    "pilot_quota_exhausted",
                    f"{eid} already froze a screening pilot with this identity "
                    "(plan/hypothesis/mechanism/task/control); one pilot per "
                    "hypothesis, and renumbering it does not buy a second one")

    report = _brief_for(snap, proposal, at_iso)
    assessment = _assessment(snap, report, proposal, at_iso)
    eligible = list(assessment.get("eligible") or [])
    adverse = list(assessment.get("adverse") or [])
    unresolved = list(assessment.get("unresolved") or [])

    reasons = assessment.get("reasons") or {}
    for eid in unresolved:
        for text in reasons.get(eid, []):
            if "dangling evidence reference" in text:
                raise DecisionDenied("dangling_evidence_reference",
                                     f"{eid}: {text}")

    dispositions = _dispositions(proposal)
    entities = snap.get("entities") or {}
    for eid in dispositions:
        if eid not in entities:
            raise DecisionDenied("disposition_of_unknown_record", eid)
    for eid in proposal["evidence_refs"]:
        if eid not in dispositions:
            raise DecisionDenied("citation_without_disposition",
                                 f"{eid} is cited but carries no impact statement")
    for eid in adverse:
        if eid not in dispositions:
            raise DecisionDenied("counter_evidence_not_disposed",
                                 f"the counter-evidence {eid} is not addressed by the decision")
    strongest = proposal.get("strongest_counter")
    if adverse:
        if not isinstance(strongest, str) or not strongest.strip():
            raise DecisionDenied("strongest_counter_missing",
                                 "the decision must name the strongest counter-evidence")
        if strongest.strip() not in adverse:
            raise DecisionDenied("strongest_counter_not_adverse",
                                 f"{strongest} is not part of the recomputed "
                                 "counter-evidence set")
    elif strongest:
        raise DecisionDenied("strongest_counter_unexpected",
                             "the decision names a strongest counter-evidence but "
                             "the recomputation found none")

    cited = list(dict.fromkeys(proposal["evidence_refs"]))
    positive_refs = [eid for eid in cited if eid in eligible]
    claimed = proposal.get("eligibility_verdict")
    if isinstance(claimed, str) and claimed.strip():
        computed = "PASS" if (not unresolved and set(cited) <= set(eligible)) else "FAIL"
        if claimed.strip().upper() != computed:
            raise DecisionDenied(
                "hand_written_eligibility_contradicted",
                f"the proposal claims {claimed.strip().upper()} but the recomputation "
                f"is {computed}; a hand-written verdict is never evidence")
    if proposal["decision"] == "RUN":
        if not eligible:
            raise DecisionDenied("run_without_eligible_evidence",
                                 "a formal run needs qualified evidence")
        if sorted(positive_refs) != sorted(cited):
            raise DecisionDenied(
                "citation_not_certified",
                f"the cited evidence and the certified positive set differ: "
                f"cited={sorted(cited)} certified={sorted(positive_refs)}")
        if unresolved:
            raise DecisionDenied("run_with_unresolved_evidence",
                                 f"unresolved evidence blocks a positive conclusion: {unresolved}")

    # A proposer cannot claim an independent review: nothing in the frozen
    # record can establish who reviewed it, so a claimed review is an
    # unverifiable fact and is refused rather than recorded.
    if proposal.get("independent_review") not in (None, "", False):
        raise DecisionDenied(
            "independent_review_unverifiable",
            "the proposal claims an independent review, but a frozen decision "
            "carries no evidence of who reviewed it; record the review as "
            "evidence and cite it instead")

    _round_plan(proposal, snap)
    artifacts = _artifacts(root, proposal)
    overhead = (_overhead_minutes(proposal["overhead_minutes"])
                if "overhead_minutes" in proposal else None)
    prospective = (_prospective(proposal["prospective"], proposal["decision"])
                   if "prospective" in proposal else None)
    fingerprint = _fingerprint(root=root, snap=snap, proposal=proposal, report=report,
                               assessment=assessment, dispositions=dispositions,
                               artifacts=artifacts)

    dec_id = "DEC:graph:" + fingerprint[:16]
    brief_snapshot = _frozen_brief(report)
    data = {
        "statement": proposal["statement"],
        "decided_at": at_iso,
        "authority": str(proposal.get("owner") or ""),
        "scheme": SCHEME,
        "task_id": proposal["task_id"],
        "task_version": report.get("task_version"),
        "purpose": proposal["purpose"],
        "decision": proposal["decision"],
        "hypothesis": proposal["hypothesis"],
        "round_plan": proposal.get("round_plan"),
        "expected_observation": proposal["expected_observation"],
        "disconfirming_condition": proposal["disconfirming_condition"],
        "alternatives": proposal["alternatives"],
        "stop_condition": proposal["stop_condition"],
        "budget": budget,
        "risk_checks": proposal["risk_checks"],
        "owner": proposal["owner"],
        "control": proposal["control"],
        "scope": proposal["scope"],
        "invocation": proposal["invocation"],
        "evidence_refs": cited,
        "positive_refs": positive_refs,
        "counter_refs": adverse,
        "strongest_counter": strongest,
        "evidence_dispositions": dispositions,
        "artifacts": artifacts,
        "assessment": {
            "eligible": eligible,
            "adverse": adverse,
            "unresolved": unresolved,
            "reasons": reasons,
            "pending_exclusions": assessment.get("pending_exclusions") or [],
            "needs_review": assessment.get("needs_review") or [],
        },
        "brief_snapshot": brief_snapshot,
        "fingerprint": {"algorithm": "sha256", "value": fingerprint},
        "authorized": proposal["decision"] in AUTHORIZING_DECISIONS,
        "pilot": pilot,
        # optional F5 accounting annotation; excluded from the fingerprint
        # preimage and from ASSERTED_FIELDS, so recording cost never changes
        # what the decision authorizes.
        **({"overhead_minutes": overhead} if overhead is not None else {}),
        # optional F1b decision-time audit block; asserted and outside the
        # fingerprint for the same reason as the overhead annotation.
        **({"prospective": prospective} if prospective is not None else {}),
        # asserted vs computed: the proposer's sentences are labelled as
        # assertions, and the record states that no independent review was
        # established (freeze refuses a claimed one).
        # the overhead annotation is proposer-self-reported like round_plan, so
        # it is listed as asserted (never as a computed fact); it stays outside
        # the fingerprint because recording cost does not change authorization.
        "provenance": {
            "asserted_by": "proposer",
            "asserted_fields": [*ASSERTED_FIELDS,
                                *(["round_plan"] if proposal.get("round_plan") else []),
                                *(["overhead_minutes"] if overhead is not None else []),
                                *(["prospective"] if prospective is not None else [])],
            "computed_fields": list(COMPUTED_FIELDS),
            "independent_review": None,
        },
    }
    entity = {
        "id": dec_id,
        "type": "Decision",
        "schema_version": "0.2.0",
        "label": _label(proposal),
        "recorded_at": at_iso,
        "created_by": "scripts/kb/decide.py",
        "origin": "NATIVE",
        "source_refs": [],
        "data": data,
    }
    edges = [{"from": dec_id, "relation": "DEPENDS_ON", "to": eid}
             for eid in positive_refs]

    # Never burn a decision id on a record that could not authorize: the
    # permit-binding fields must be complete in the record we are about to
    # write, or the freeze refuses before anything is published.
    if proposal["decision"] in AUTHORIZING_DECISIONS:
        authorization_block(data, dec_id)

    # The anchor is written in the SAME transaction as the record: an
    # append-only mapping decision_id -> fingerprint outside the record, so an
    # edited budget with a recomputed fingerprint is still caught.
    anchor = {
        "decision_id": dec_id,
        "fingerprint": fingerprint,
        "scheme": SCHEME,
        "task_id": data["task_id"],
        "decided_at": at_iso,
    }
    publish(root, snap["snapshot_id"], [entity], edges,
            appends={ANCHOR_FILE: [anchor]})
    return dec_id


def _label(proposal: dict) -> str:
    statement = str(proposal.get("statement") or "").strip().replace("\n", " ")
    if len(statement) > 110:
        statement = statement[:107] + "..."
    return statement or "graph decision"


def _frozen_brief(report: dict) -> dict:
    """the ORIGINAL brief, retained in full for traceability.

    The snapshot keeps every item as it was selected -- including the raw
    entity ``data`` and its ``source_refs`` -- plus the digest of the whole
    brief.  Design §3: the original brief snapshot is retained so that a
    historical audit reads what the decision actually saw, not a later
    re-selection.
    """
    items = []
    for item in report.get("items") or []:
        kept = dict(item)
        # the two fields the traceability requirement names explicitly; keep
        # them even if a future brief projection drops them
        kept.setdefault("data", {})
        kept.setdefault("source_refs", [])
        kept_data = kept.get("data")
        if isinstance(kept_data, dict) and isinstance(kept_data.get("brief_snapshot"), dict):
            inner = kept_data["brief_snapshot"]
            stub = {}
            for field in ("digest", "snapshot_id", "task_id", "cutoff", "counts"):
                if field in inner:
                    stub[field] = inner[field]
            stub["_omitted"] = ("nested frozen snapshot; it was an earlier Decision's brief "
                                "and remains available in its own record")
            kept["data"] = {**kept_data, "brief_snapshot": stub}
        # R3e fact-layer hygiene (2026-12-20): brief_snapshots nest recursively (each
        # freeze embeds the whole prior file), which grew knowledge.jsonl to 3.79 GB.
        # Keep the digest+snapshot_id identity; drop the nested payload.
        d = kept.get("data")
        if isinstance(d, dict) and isinstance(d.get("brief_snapshot"), dict) \
                and len(json.dumps(d.get("brief_snapshot"))) > 200_000:
            bs = d["brief_snapshot"]
            d["brief_snapshot"] = {k: bs[k] for k in ("digest", "snapshot_id") if k in bs}
            d["brief_snapshot"]["note"] = "nested payload trimmed; identity retained"
        items.append(kept)
    # two digests, both recomputable from this record:
    #   digest          -- the ORIGINAL brief as the decision saw it (design §3);
    #   digest_retained -- exactly the stripped bytes stored below, so an auditor can
    #                      verify the retained record without the nested snapshots.
    out = {
        "digest": canonical_sha256(report),
        "snapshot_id": report.get("snapshot_id"),
        "task_id": report.get("task_id"),
        "task_version": report.get("task_version"),
        "cutoff": report.get("cutoff"),
        "scope_ids": report.get("scope_ids") or [],
        "complete": report.get("complete"),
        "truncated": report.get("truncated"),
        "scope_match": report.get("scope_match"),
        "counts": report.get("counts") or {},
        "items": items,
        "conflicts": report.get("conflicts") or [],
        "blockers": report.get("blockers") or [],
        "evidence_gaps": report.get("evidence_gaps") or [],
        "pending_exclusions": report.get("pending_exclusions") or [],
        "reopen_conditions": report.get("reopen_conditions") or [],
        "sources": report.get("sources") or [],
        "missing_inputs": report.get("missing_inputs") or [],
    }
    retained = {k: v for k, v in out.items() if k not in ("digest",)}
    out["digest_retained"] = canonical_sha256(retained)
    return out


# ---------------------------------------------------------------------------
# the append-only anchor (decision_id -> fingerprint, outside the record)
# ---------------------------------------------------------------------------
def _anchors(root: Path) -> dict:
    """the anchor file's entries: decision_id -> fingerprint (first wins).

    Read-only.  The file is append-only and is only written by ``freeze`` in
    the same transaction as the record it anchors.
    """
    path = Path(root) / ANCHOR_FILE
    if not path.is_file():
        return {}
    out: dict[str, str] = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            row = json.loads(line)
        except json.JSONDecodeError:
            continue
        if not isinstance(row, dict):
            continue
        did = row.get("decision_id")
        fp = row.get("fingerprint")
        if isinstance(did, str) and isinstance(fp, str) and did not in out:
            out[did] = fp
    return out


# ---------------------------------------------------------------------------
# verify
# ---------------------------------------------------------------------------
def verify(root: Path, decision_id: str, invocation: dict) -> dict:
    """recompute the permission of a frozen decision.

    Returns the recomputed authorization, or raises DecisionDenied.  This is a
    pure read path: it takes no lock and writes nothing.
    """
    root = Path(root)
    if not isinstance(decision_id, str) or not decision_id.strip():
        raise DecisionDenied("decision_id_missing", "no decision id")
    if not isinstance(invocation, dict):
        raise DecisionDenied("invocation_invalid", "invocation must be a dict")
    snap = _read_snapshot(root)
    if snap.get("query_status") != "OK":
        raise DecisionDenied("snapshot_error", str(snap.get("error")))
    entity = (snap.get("entities") or {}).get(decision_id)
    if not isinstance(entity, dict):
        raise DecisionDenied("decision_not_found", decision_id)
    data = entity.get("data") or {}

    registry = legacy_registry(root)
    frozen_digest = registry.get(decision_id)
    if frozen_digest is not None:
        current = legacy_digest(entity)
        if current != frozen_digest:
            raise DecisionDenied(
                "legacy_record_modified",
                f"{decision_id} is a pre-launch record and was changed after the "
                f"freeze (frozen {frozen_digest}, current {current})")
        raise DecisionDenied(
            "legacy_decision_never_authorizes",
            f"{decision_id} is a pre-launch record; it grants no execution permission")
    if data.get("scheme") != SCHEME:
        raise DecisionDenied("not_a_frozen_decision",
                             f"{decision_id} carries no {SCHEME} freeze record")
    if not data.get("authorized"):
        raise DecisionDenied("decision_authorizes_nothing",
                             f"{decision_id} is a {data.get('decision')} decision")

    # The permit-binding fields are read from the frozen record.  An
    # incomplete record cannot authorize anything, and must be refused with
    # the reason the store can act on -- before any recomputation, so a
    # record that lost a field is reported as incomplete rather than as
    # some derivative mismatch.
    authorization = authorization_block(data, decision_id)

    # an asserted field must not be read as a computed one: a record that
    # claims an independent review carries no evidence for it, so it is
    # refused rather than trusted.
    claimed_review = (data.get("provenance") or {}).get("independent_review")
    if claimed_review not in (None, "", False, {}):
        raise DecisionDenied(
            "independent_review_without_evidence",
            f"{decision_id} claims an independent review ({claimed_review!r}) but "
            "the frozen record carries no evidence of it")

    if _canonical_invocation(invocation) != _canonical_invocation(data.get("invocation") or {}):
        raise DecisionDenied(
            "configuration_drift",
            "the invocation does not match the frozen effective configuration; "
            "a changed parameter needs a new decision")

    at = _now()
    at_iso = _iso(at)
    proposal = {
        "task_id": data.get("task_id"),
        "purpose": data.get("purpose"),
        "decision": data.get("decision"),
        "evidence_refs": list(data.get("evidence_refs") or []),
        "invocation": data.get("invocation") or {},
        "statement": data.get("statement"),
        "hypothesis": data.get("hypothesis"),
        "round_plan": data.get("round_plan"),
        "pilot": data.get("pilot"),
        "expected_observation": data.get("expected_observation"),
        "disconfirming_condition": data.get("disconfirming_condition"),
        "alternatives": data.get("alternatives"),
        "stop_condition": data.get("stop_condition"),
        "budget": data.get("budget"),
        "risk_checks": data.get("risk_checks"),
        "owner": data.get("owner"),
        "control": data.get("control"),
        "scope": data.get("scope"),
        "artifacts": data.get("artifacts") or {},
    }
    report = _brief_for(snap, proposal, at_iso)
    assessment = _assessment(snap, report, proposal, at_iso)
    eligible = list(assessment.get("eligible") or [])
    adverse = list(assessment.get("adverse") or [])
    unresolved = list(assessment.get("unresolved") or [])

    frozen_assessment = data.get("assessment") or {}
    if sorted(eligible) != sorted(frozen_assessment.get("eligible") or []):
        raise DecisionDenied(
            "evidence_set_changed",
            f"the certified evidence set changed ({frozen_assessment.get('eligible')} "
            f"-> {eligible}); a new decision is required")
    if sorted(adverse) != sorted(frozen_assessment.get("adverse") or []):
        raise DecisionDenied(
            "counter_evidence_changed",
            f"the counter-evidence set changed ({frozen_assessment.get('adverse')} "
            f"-> {adverse}); new negative evidence needs a new decision")
    if sorted(unresolved) != sorted(frozen_assessment.get("unresolved") or []):
        raise DecisionDenied(
            "evidence_qualification_changed",
            f"the qualification of the evidence changed ({frozen_assessment.get('unresolved')} "
            f"-> {unresolved}); a new decision is required")

    dispositions = data.get("evidence_dispositions") or {}
    for eid in adverse:
        if eid not in dispositions:
            raise DecisionDenied("counter_evidence_not_disposed",
                                 f"the counter-evidence {eid} is not addressed")
    strongest = data.get("strongest_counter")
    if adverse and strongest not in adverse:
        raise DecisionDenied("strongest_counter_invalid",
                             "the named strongest counter-evidence is not in the "
                             "recomputed counter-evidence set")

    # the positive edge set must equal the certified positive citations
    edge_targets = set()
    for edge in snap.get("relations") or []:
        if edge.get("from") != decision_id:
            continue
        if edge.get("relation") in POSITIVE_EDGE_RELATIONS:
            edge_targets.add(edge.get("to"))
    positive_refs = set(data.get("positive_refs") or [])
    if edge_targets != positive_refs:
        raise DecisionDenied(
            "positive_edge_set_mismatch",
            f"the positive edges {sorted(edge_targets)} do not equal the certified "
            f"citations {sorted(positive_refs)}")
    if edge_targets & set(adverse):
        raise DecisionDenied("counter_evidence_used_as_positive_basis",
                             "counter-evidence must not appear as a positive edge")

    artifacts = _artifacts(root, proposal)
    fingerprint = _fingerprint(root=root, snap=snap, proposal=proposal, report=report,
                               assessment=assessment, dispositions=dispositions,
                               artifacts=artifacts)
    if fingerprint != (data.get("fingerprint") or {}).get("value"):
        raise DecisionDenied(
            "fingerprint_mismatch",
            "the frozen fingerprint no longer matches the recomputed one "
            "(a source byte, a rule, a budget or the configuration changed)")

    # The record's own fingerprint cannot prove the record was not rewritten:
    # editing the budget and recomputing the fingerprint with the public
    # algorithm yields a self-consistent record.  The append-only anchor,
    # written at freeze time outside the record, is what catches that.
    anchored = _anchors(root).get(decision_id)
    if anchored is None:
        raise DecisionDenied(
            "decision_not_anchored",
            f"{decision_id} has no append-only anchor; a post-launch decision "
            "must be frozen through decide.freeze")
    if anchored != fingerprint:
        raise DecisionDenied(
            "fingerprint_anchor_mismatch",
            f"the record's fingerprint was recomputed after the freeze "
            f"(anchor {anchored}, recomputed {fingerprint})")

    if data.get("decision") == "PILOT":
        pilot = data.get("pilot")
        if not isinstance(pilot, dict):
            raise DecisionDenied("pilot_block_missing",
                                 "the frozen PILOT decision carries no R8-P block")
        _check_pilot(root, snap, {**proposal, "pilot": pilot})

    return {
        "decision_id": decision_id,
        "decision": data.get("decision"),
        "purpose": data.get("purpose"),
        "task_id": data.get("task_id"),
        "task_version": data.get("task_version"),
        "authorized": True,
        "decided_at": data.get("decided_at"),
        "verified_at": at_iso,
        "fingerprint": fingerprint,
        "evidence": eligible,
        "counter": adverse,
        "positive_edges": sorted(edge_targets),
        "budget": data.get("budget"),
        "round_plan": _round_plan(proposal, snap),
        "artifacts": artifacts,
        "brief_digest": (data.get("brief_snapshot") or {}).get("digest"),
        # the frozen permit binding (single key, consumed verbatim by the store)
        "authorization": authorization,
    }


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------
def _legacy_registry_doc(root: Path) -> dict:
    path = Path(root) / LEGACY_FILE
    if not path.is_file():
        return {}
    try:
        doc = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return {}
    return doc if isinstance(doc, dict) else {}


def _legacy_write(root: Path, force: bool = False) -> dict:
    """freeze the pre-launch Decision ID -> digest registry (once).

    The registry separates the pre-launch decisions from the post-launch ones.
    It must never demote a frozen decision: a decision that carries the
    post-launch scheme marker is not a legacy record and is never registered.
    The registry is frozen on first write; a later run may only re-stamp it
    (``--force``) and may never change the recorded pre-launch ID set.
    """
    snap = _read_snapshot(root)
    if snap.get("query_status") != "OK":
        raise DecisionDenied("snapshot_error", str(snap.get("error")))
    entries = {}
    post_launch = []
    for eid, ent in sorted((snap.get("entities") or {}).items()):
        if ent.get("type") != "Decision":
            continue
        if (ent.get("data") or {}).get("scheme") == SCHEME:
            # a frozen post-launch decision: registering it as legacy would
            # demote it and verify would refuse it forever
            post_launch.append(eid)
            continue
        entries[eid] = legacy_digest(ent)

    existing = _legacy_registry_doc(root)
    if existing and not force:
        raise DecisionDenied(
            "legacy_registry_frozen",
            f"{LEGACY_FILE} is already frozen (frozen_at "
            f"{existing.get('frozen_at')!r}); overwriting it needs an explicit "
            "--force")
    if existing:
        recorded = existing.get("pre_launch_ids")
        if not isinstance(recorded, list):
            recorded = list((existing.get("entries") or {}).keys())
        added = sorted(set(entries) - set(recorded))
        if added:
            raise DecisionDenied(
                "legacy_registry_append_forbidden",
                "the pre-launch ID set is frozen; a later run may only append "
                f"nothing, but it would add {added}")

    doc = {
        "scheme": LEGACY_SCHEME,
        "rule": "R-graph-decisions",
        "frozen_at": _iso(_now()),
        "note": ("Pre-launch Decision registry. Every decision that existed before "
                 "the graph-decision freeze is listed with the digest of its "
                 "canonical content: a legacy record must not be edited (it would "
                 "masquerade as a post-launch frozen decision) and it never grants "
                 "an execution permission. A decision that is NOT listed here is a "
                 "post-launch decision and must carry the scheme marker. Decisions "
                 "carrying the scheme marker are never registered here."),
        "pre_launch_ids": sorted(entries),
        "post_launch_excluded": sorted(post_launch),
        "entries": entries,
    }
    path = Path(root) / LEGACY_FILE
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(canonical_json(doc) + "\n", encoding="utf-8")
    return doc


def main(argv=None) -> int:
    import argparse
    ap = argparse.ArgumentParser(prog="decide.py")
    ap.add_argument("--root", default=str(Path(__file__).resolve().parents[2]))
    sub = ap.add_subparsers(dest="command", required=True)
    freeze_p = sub.add_parser("freeze", help="freeze a decision from a proposal file")
    freeze_p.add_argument("proposal")
    verify_p = sub.add_parser("verify", help="verify a frozen decision")
    verify_p.add_argument("decision_id")
    verify_p.add_argument("invocation", help="JSON file with the effective invocation")
    legacy_p = sub.add_parser("legacy", help="write the pre-launch decision registry")
    legacy_p.add_argument("--write", action="store_true")
    legacy_p.add_argument("--force", action="store_true",
                          help="re-stamp an already frozen registry (same ID set)")
    args = ap.parse_args(argv)
    root = Path(args.root)
    try:
        if args.command == "freeze":
            proposal = json.loads(Path(args.proposal).read_text(encoding="utf-8"))
            print(freeze(root, proposal))
            return 0
        if args.command == "verify":
            invocation = json.loads(Path(args.invocation).read_text(encoding="utf-8"))
            result = verify(root, args.decision_id, invocation)
            print(json.dumps(result, ensure_ascii=False, indent=2, sort_keys=True))
            return 0
        if args.command == "legacy":
            if not args.write:
                doc = _legacy_registry_doc(root)
                entries = doc.get("entries") if isinstance(doc, dict) else None
                if not isinstance(entries, dict) or not entries:
                    print(f"{LEGACY_FILE}: no registry yet (run with --write)")
                else:
                    print(f"{LEGACY_FILE}: {len(entries)} pre-launch decisions frozen "
                          f"at {doc.get('frozen_at')!r}")
                return 0
            doc = _legacy_write(root, force=bool(args.force))
            print(f"{LEGACY_FILE}: {len(doc['entries'])} pre-launch decisions frozen, "
                  f"{len(doc.get('post_launch_excluded') or [])} post-launch decision(s) "
                  "never registered")
            return 0
    except DecisionDenied as exc:
        print(f"DENIED [{exc.reason}] {exc.detail}", file=sys.stderr)
        return 2
    except (OSError, json.JSONDecodeError, ValueError) as exc:
        print(f"ERROR {exc}", file=sys.stderr)
        return 1
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
