#!/usr/bin/env python3.12
"""R-graph-decisions: point-in-time evidence eligibility for graph decision briefs.

Design: docs/specs/2026-12-12-graph-decisions-design.md.
Machine-readable rule subset: sop-package/rules/R-graph-decisions.yaml
(JSON content parsed with json.loads, per project convention).

`assess(snap, report, proposal, at)` recomputes, from the snapshot alone,
which of the proposal's cited evidence references are

  - eligible    : certified positive evidence (type + status + time + refs +
                  binding + R7/review + I3 + negative-scan all pass);
  - adverse     : discrediting evidence (cited counter/exclusion, invalidating
                  epistemic status or FALSIFIED level, qualified refutation,
                  supersession by a known-time source);
  - unresolved  : everything else that cannot be certified fail-closed
                  (dangling refs, cycles, drift, unbound bindings, pending
                  reviews, unknown times, theory-only literature, ...).

The three buckets partition exactly-once over refs ∪ discovered-adverse ids.
Global gate failures (stale/complete/truncated report, mismatched snapshot or
task id, cutoff problems, missing/unparseable rules, structurally invalid
snapshot) reject all cited refs into `unresolved` with structured blockers.

Pure function over the snapshot: no network, no writes, no training.
Caller-contract violations (naive `at`, malformed proposal) raise ValueError;
everything else is expressed through buckets/reasons/blockers.
"""

from __future__ import annotations

import hashlib
import json
import re
from datetime import datetime, timezone
from pathlib import Path

SCHEMA_VERSION = "1.0.0"

REQUIRED_RULE_KEYS = (
    "rule", "version", "description", "positive_types", "performance_types",
    "theory_types", "exclusion_type", "adverse_types", "chain_relations_out",
    "chain_relations_in", "invalidating_epistemic_statuses",
    "positive_epistemic_statuses", "invalidating_evidence_levels",
    "metric_verification_status", "required_occurrence_fields",
    "context_relations", "status_required_types", "r7", "policy",
)

PURPOSES = ("TRAIN", "SUBMIT")
DECISIONS = ("RUN", "PILOT", "DEFER", "REJECT")

SHA256_RE = re.compile(r"[0-9a-f]{64}")
_OFFSET_RE = re.compile(r"(?:Z|[+-]\d{2}:\d{2})$")

DEFAULT_R7_VERIFICATION_FILE = "kb/r7/verification-events.jsonl"
DEFAULT_R7_REPLAY_FILE = "kb/r7/replay-events.jsonl"
DEFAULT_R7_PLAN_FILE = "kb/r7/correction-plan.json"
DEFAULT_INVENTORY_FILE = "kb/r7/citation-inventory.jsonl"
DEFAULT_REVIEWS_FILE = "kb/decision-policy/reviews.jsonl"
DEFAULT_CORRECTIONS_FILE = "kb/decision-policy/time-corrections.json"
DEFAULT_RULES_FILE = "sop-package/rules/R-graph-decisions.yaml"


# --------------------------------------------------------------------------
# canonical serialization + time parsing
# --------------------------------------------------------------------------

def canonical_json(obj) -> str:
    return json.dumps(obj, sort_keys=True, ensure_ascii=False,
                      separators=(",", ":"), allow_nan=False)


def canonical_sha256(obj) -> str:
    return hashlib.sha256(canonical_json(obj).encode("utf-8")).hexdigest()


def _strict_instant(value):
    """Offset-bearing instant -> aware datetime; else None. No partial forms."""
    if not isinstance(value, str):
        return None
    s = value.strip()
    if not _OFFSET_RE.search(s):
        return None
    try:
        dt = datetime.fromisoformat(s.replace("Z", "+00:00"))
    except ValueError:
        return None
    return dt if dt.tzinfo is not None else None


def _period_instant(value):
    """'YYYY' / 'YYYY-MM' -> UTC instant of the period start; else None."""
    if not isinstance(value, str):
        return None
    s = value.strip()
    if re.fullmatch(r"\d{4}", s):
        return datetime(int(s), 1, 1, tzinfo=timezone.utc)
    m = re.fullmatch(r"(\d{4})-(\d{2})", s)
    if m and 1 <= int(m.group(2)) <= 12:
        return datetime(int(m.group(1)), int(m.group(2)), 1, tzinfo=timezone.utc)
    return None


def _parse_instant(value):
    dt = _strict_instant(value)
    if dt is not None:
        return dt
    return _period_instant(value)


def _event_time(ev) -> datetime | None:
    ts = [t for t in (_parse_instant(ev.get("verified_at")),
                      _parse_instant(ev.get("checked_at"))) if t is not None]
    return max(ts) if ts else None


# --------------------------------------------------------------------------
# file resolution (refresh_refs.py order: root, root/.work, root/kb)
# --------------------------------------------------------------------------

def _make_resolver(root):
    root_p = Path(root)

    def local(rel: str):
        for base in (root_p, root_p / ".work", root_p / "kb"):
            cand = base / rel
            try:
                if cand.is_file():
                    return cand
            except OSError:
                continue
        return None

    def resolve(rel: str):
        found = local(rel)
        if found is not None:
            return found
        # Fall back to the shared resolver only when it targets this root.
        try:
            try:
                import refresh_refs  # type: ignore
            except ImportError:
                import sys
                sib = str(Path(__file__).resolve().parent)
                if sib not in sys.path:
                    sys.path.insert(0, sib)
                import refresh_refs  # type: ignore
            if Path(refresh_refs.ROOT).resolve() == root_p.resolve():
                mine, _others = refresh_refs.resolve(rel)
                return mine
        except Exception:
            pass
        return None

    return resolve


def _sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


# --------------------------------------------------------------------------
# snapshot / rules / report gates
# --------------------------------------------------------------------------

def _snap_problems(snap) -> list[str]:
    if not isinstance(snap, dict):
        return ["snapshot is not a dict"]
    probs = []
    for key in ("root", "entities", "relations", "snapshot_id", "files"):
        if key not in snap:
            probs.append(f"snapshot missing key: {key}")
    if probs:
        return probs
    if not isinstance(snap["entities"], dict):
        probs.append("snapshot entities is not a dict")
    if not isinstance(snap["relations"], list):
        probs.append("snapshot relations is not a list")
    if not isinstance(snap["files"], dict):
        probs.append("snapshot files is not a dict")
    return probs


def _load_rules(snap):
    raw = snap["files"].get(DEFAULT_RULES_FILE)
    if raw is None:
        return None, [f"rule file missing from snapshot: {DEFAULT_RULES_FILE}"]
    try:
        rules = json.loads(raw.decode("utf-8"))
    except Exception as exc:
        return None, [f"rule file unparseable (JSON subset of YAML): {exc}"]
    if not isinstance(rules, dict):
        return None, ["rule file is not a JSON object"]
    missing = [k for k in REQUIRED_RULE_KEYS if k not in rules]
    if missing:
        return None, [f"rule file missing required keys: {missing}"]
    return rules, []


def _report_blockers(report, snap, proposal, at_dt) -> list[str]:
    if not isinstance(report, dict):
        return ["report is not a dict"]
    bl = []
    if report.get("query_status") != "OK":
        bl.append(f"report query_status is {report.get('query_status')!r}, not OK")
    if report.get("complete") is not True:
        bl.append("report is not marked complete")
    if report.get("truncated") is not False:
        bl.append("report is truncated")
    if report.get("scope_match") != "MATCH":
        bl.append(f"report scope_match is {report.get('scope_match')!r}, not MATCH")
    rb = report.get("blockers")
    if rb:
        bl.append(f"report carries blockers: {rb}")
    if report.get("snapshot_id") != snap.get("snapshot_id"):
        bl.append("report snapshot_id does not match the snapshot (stale report)")
    if report.get("task_id") != proposal["task_id"]:
        bl.append("report task_id does not match the proposal task_id")
    cutoff = _strict_instant(report.get("cutoff"))
    if cutoff is None:
        bl.append("report cutoff missing or not an offset-bearing instant")
    elif cutoff > at_dt:
        bl.append("cutoff is after the decision time")
    return bl


def _reject_all(ref_ids, blockers):
    reasons = {eid: list(blockers) for eid in ref_ids}
    return {"eligible": [], "adverse": [], "unresolved": sorted(ref_ids),
            "reasons": reasons, "dependencies": {}, "blockers": list(blockers),
            "pending_exclusions": [], "needs_review": [],
            "plan_unmatched_transactions": [], "warnings": []}


# --------------------------------------------------------------------------
# adjudicator
# --------------------------------------------------------------------------

class _Adjudicator:
    def __init__(self, snap, proposal, at_dt, cutoff_dt, rules):
        self.snap = snap
        self.root = Path(snap["root"])
        self.entities = snap["entities"]
        self.relations = snap["relations"]
        self.proposal = proposal
        self.at = at_dt
        self.cutoff = cutoff_dt
        self.rules = rules
        self.discovered: dict[str, list[str]] = {}
        self.out_edges: dict[str, list[tuple[str, str]]] = {}
        self.in_edges: dict[str, list[tuple[str, str]]] = {}
        for r in self.relations:
            if not isinstance(r, dict):
                continue
            s, rel, d = r.get("from"), r.get("relation"), r.get("to")
            if not isinstance(s, str) or not isinstance(rel, str) or not isinstance(d, str):
                continue
            self.out_edges.setdefault(s, []).append((rel, d))
            self.in_edges.setdefault(d, []).append((rel, s))
        self.cycle_tainted = _cycle_taint_map(self.entities, self.relations, self.rules)
        self._resolve = _make_resolver(self.root)
        self._digest_cache: dict[str, str] = {}
        self.warnings: list[str] = []
        self.pending_exclusions: list[str] = []
        self.needs_review: list[str] = []
        self.needs_review_reason: dict[str, str] = {}
        self._alias_index: dict[str, list[str]] = {}
        self.plan_unmatched: list[str] = []
        self._load_reviews()
        self._load_corrections()
        self._load_r7()

    # -- cached file digests -------------------------------------------------
    def _hash_file(self, path) -> str:
        key = str(path)
        digest = self._digest_cache.get(key)
        if digest is None:
            digest = _sha256_file(path)
            self._digest_cache[key] = digest
        return digest

    # -- policy file loading -------------------------------------------
    def _load_reviews(self):
        path = (self.rules.get("policy") or {}).get("reviews_file", DEFAULT_REVIEWS_FILE)
        raw = self.snap["files"].get(path, b"")
        self.reviews: dict[str, list[dict]] = {}
        if not raw:
            return
        malformed = 0
        for line in raw.decode("utf-8", errors="replace").splitlines():
            if not line.strip():
                continue
            try:
                row = json.loads(line)
            except json.JSONDecodeError:
                malformed += 1
                continue
            if isinstance(row, dict) and isinstance(row.get("id"), str):
                self.reviews.setdefault(row["id"], []).append(row)
            else:
                malformed += 1
        if malformed:
            self.warnings.append(
                f"reviews file {path}: {malformed} malformed row(s) skipped "
                "(fail-closed: the affected records stay pending review)")

    def _load_corrections(self):
        path = (self.rules.get("policy") or {}).get("time_corrections_file", DEFAULT_CORRECTIONS_FILE)
        raw = self.snap["files"].get(path)
        self.corrections: dict[tuple[str, str], list] = {}
        if raw is None:
            return
        try:
            doc = json.loads(raw.decode("utf-8"))
        except Exception:
            return
        entries = doc.get("entries") if isinstance(doc, dict) else None
        if not isinstance(entries, list):
            return
        resolve = self._resolve
        for e in entries:
            inst = self._correction_instant(e, resolve)
            if inst is None:
                continue
            key = (e.get("entity_id"), e.get("field"))
            self.corrections.setdefault(key, []).append(inst)

    def _correction_instant(self, entry, resolve):
        """A correction applies only when fully well-formed (fail-closed).

        A correction is also point-in-time: it may only be applied when it was
        reviewed no later than the brief cutoff and no later than the decision
        instant.  A correction written afterwards would be a retroactive
        approval, so it is ignored and the raw value stands.
        """
        if not isinstance(entry, dict):
            return None
        if not isinstance(entry.get("entity_id"), str) or not isinstance(entry.get("field"), str):
            return None
        val = _strict_instant(entry.get("value"))
        if val is None:
            return None
        reviewed = _strict_instant(entry.get("reviewed_at"))
        if reviewed is None:
            return None
        if reviewed > self.cutoff or reviewed > self.at:
            return None
        if not str(entry.get("reviewer") or "").strip():
            return None
        srs = entry.get("source_refs")
        if not isinstance(srs, list) or not srs:
            return None
        for r in srs:
            if not isinstance(r, dict):
                return None
            if r.get("kind") != "REPOSITORY_FILE":
                return None
            if r.get("verification") != "VERIFIED":
                return None
            sha = r.get("sha256")
            if not (isinstance(sha, str) and SHA256_RE.fullmatch(sha)):
                return None
            p = r.get("path")
            if not isinstance(p, str) or not p:
                return None
            found = resolve(p)
            if found is None:
                return None
            if self._hash_file(found) != sha:
                return None
        return val

    def _load_r7(self):
        r7 = self.rules.get("r7") or {}

        def rows(path):
            raw = self.snap["files"].get(path)
            out = []
            if raw is None:
                return out
            for line in raw.decode("utf-8", errors="replace").splitlines():
                if not line.strip():
                    continue
                try:
                    e = json.loads(line)
                except json.JSONDecodeError:
                    continue
                if isinstance(e, dict):
                    out.append(e)
            return out

        self.r7_events = rows(r7.get("verification_events_file", DEFAULT_R7_VERIFICATION_FILE))
        self.r7_replay = rows(r7.get("replay_events_file", DEFAULT_R7_REPLAY_FILE))
        raw = self.snap["files"].get(r7.get("correction_plan_file", DEFAULT_R7_PLAN_FILE))
        self.plan = None
        if raw is not None:
            try:
                p = json.loads(raw.decode("utf-8"))
                if isinstance(p, dict):
                    self.plan = p
            except Exception:
                self.plan = None
        # I3 suspensions: only while the plan is PROPOSED_NOT_APPLIED.
        #
        # The real artifact (kb/r7/correction-plan.json) carries free-text targets
        # ("k26-demillo1978", "claim on k26-demillo1978") and NO per-transaction
        # impact field -- the plan only ships the impact-level legend.  So:
        #   * impact == "I3" and the transaction names an entity  -> suspended
        #   * impact declared and not I3                          -> not suspended
        #   * impact not declared and the transaction names an entity -> pending
        #     review (not eligible), never silently ignored
        #   * a transaction that names no entity in the graph      -> reported
        self.suspended: set[str] = set()
        self._inventory_keys = self._load_inventory_keys()
        self._alias_index = self._load_alias_index()
        if self.plan is not None:
            meta = self.plan.get("meta") if isinstance(self.plan.get("meta"), dict) else {}
            if meta.get("status") == "PROPOSED_NOT_APPLIED":
                for tx in self.plan.get("transactions") or []:
                    if not isinstance(tx, dict):
                        continue
                    target = tx.get("target")
                    if not isinstance(target, str) or not target.strip():
                        continue
                    impact = tx.get("impact")
                    if impact is not None and impact != "I3":
                        # declared and not I3: not a suspension, but not dropped either
                        self.plan_unmatched.append(
                            f"{tx.get('id')}: {target} (impact={impact}, not suspended)")
                        continue
                    matched = self._plan_target_matches(target)
                    if not matched:
                        self.plan_unmatched.append(f"{tx.get('id')}: {target}")
                        continue
                    if impact == "I3":
                        for eid, conf in matched:
                            if conf == "block_convention":
                                # a naming convention is not an id: it may flag the
                                # record for review, but it never suspends it
                                self._mark_needs_review(
                                    eid, f"correction-plan transaction {tx.get('id')} "
                                         f"names the block of {eid} without naming the "
                                         f"record itself")
                            else:
                                self.suspended.add(eid)
                    else:
                        for eid, conf in matched:
                            if conf == "block_convention":
                                self._mark_needs_review(
                                    eid, f"correction-plan transaction {tx.get('id')} "
                                         f"names the block of {eid} without naming the "
                                         f"record itself")
                            else:
                                self._mark_needs_review(
                                    eid, f"correction-plan transaction {tx.get('id')} "
                                         f"targets {eid} without declaring an impact level")

    def _mark_needs_review(self, eid, reason):
        if eid not in self.needs_review:
            self.needs_review.append(eid)
        self.needs_review_reason.setdefault(eid, reason)

    def _load_inventory_keys(self) -> dict[str, str]:
        """inventory key -> work entity id (the plan names works by their key)."""
        out: dict[str, str] = {}
        raw = self.snap["files"].get(DEFAULT_INVENTORY_FILE)
        if raw is None:
            return out
        for line in raw.decode("utf-8", errors="replace").splitlines():
            if not line.strip():
                continue
            try:
                row = json.loads(line)
            except json.JSONDecodeError:
                continue
            if not isinstance(row, dict):
                continue
            key, work = row.get("key"), row.get("work_entity_id")
            if isinstance(key, str) and key and isinstance(work, str) and work:
                out[key] = work
        return out

    def _plan_target_matches(self, target: str) -> list[tuple[str, str]]:
        """conservative match of a plan target onto graph entities.

        Returns [(entity_id, confidence)] with confidence in

          explicit          the entity id appears as a whole token in the target
          inventory         the target names an inventory key and that key resolves
                            to the work entity through the recorded identifier
          block_convention  the target names a knowledge block ("k26-...") and the
                            graph encodes that block in entity ids ("CLM:K26:*").
                            A naming convention, not an id -- it may mark a record
                            for review, but it never suspends one.

        The real plan names works by their inventory key, so the inventory join is
        the precise route; the block convention is the last, weakest one.
        """
        out: list[tuple[str, str]] = []
        seen: set[str] = set()
        low = target.lower()

        def push(eid, conf):
            if eid in self.entities and eid not in seen:
                seen.add(eid)
                out.append((eid, conf))

        for eid in self.entities:
            if len(eid) < 6 or ":" not in eid:
                continue
            if re.search(r"(?<![0-9A-Za-z_:-])" + re.escape(eid.lower()) +
                         r"(?![0-9A-Za-z_:-])", low):
                push(eid, "explicit")
        if out:
            return out

        for key, work in self._inventory_keys.items():
            if not re.search(r"(?<![0-9A-Za-z])" + re.escape(key.lower()) +
                             r"(?![0-9A-Za-z])", low):
                continue
            for eid in self._alias_index.get(work, ()):
                push(eid, "inventory")

        # the block convention is the weakest join: it may flag records for review,
        # but it is never enough to suspend one.
        m = re.search(r"(?<![0-9A-Za-z])(k\d{1,3})[-_]", low)
        if m:
            block = m.group(1)
            for eid in self.entities:
                if any(seg.lower() == block for seg in eid.split(":") if seg):
                    push(eid, "block_convention")
        return out

    def _load_alias_index(self) -> dict[str, list[str]]:
        """recorded identifier -> entity ids.

        The inventory keys point at works by identifier ("doi:10.1109/2.351001")
        while the graph records the same identifier on the entity, so this is the
        precise join between a plan target and a graph record.
        """
        out: dict[str, list[str]] = {}
        fields = ("identifier_as_given", "verified_identifier", "identifier",
                  "work_entity_id", "doi", "pmid", "arxiv_id")
        for eid, ent in self.entities.items():
            data = self._data(ent)
            values = [eid, eid.lower()]
            for f in fields:
                v = data.get(f)
                if isinstance(v, str) and v.strip():
                    v = v.strip()
                    values.append(v)
                    values.append(v.lower())
                    if f in ("doi", "pmid", "arxiv_id"):
                        values.append(f"{f}:{v}")
                        values.append(f"{f}:{v}".lower())
            for v in values:
                out.setdefault(v, []).append(eid)
        return out

    # -- per-entity helpers ----------------------------------------------
    def _correction(self, eid, field):
        lst = self.corrections.get((eid, field))
        return lst[0] if lst else None

    def _data(self, ent):
        d = ent.get("data")
        return d if isinstance(d, dict) else {}

    def _recorded_instant(self, ent, eid):
        corr = self._correction(eid, "recorded_at")
        if corr is not None:
            return corr
        return _parse_instant(ent.get("recorded_at"))

    def _entity_time(self, ent, eid):
        return self._recorded_instant(ent, eid)

    def _data_instant(self, ent, eid, field):
        corr = self._correction(eid, field)
        if corr is not None:
            return corr
        return _parse_instant(self._data(ent).get(field))

    def _time_problems(self, ent, eid):
        probs = []
        t = self._recorded_instant(ent, eid)
        if t is None:
            probs.append(("recorded_at unknown or missing", "unresolved"))
        elif t > self.cutoff:
            probs.append(("recorded_at after cutoff", "unresolved"))
        for f in ("observed_at", "published_at", "started_at"):
            if self._data(ent).get(f) is None:
                continue
            t = self._data_instant(ent, eid, f)
            if t is None:
                probs.append((f"{f} unknown or unparseable", "unresolved"))
            elif t > self.cutoff:
                probs.append((f"{f} after cutoff", "unresolved"))
        return probs

    def _ref_problems(self, ent) -> list[str]:
        """Fail-closed provenance check over top-level + data.source_refs."""
        resolve = self._resolve
        probs = []
        pairs = []
        for r in ent.get("source_refs") or []:
            pairs.append(("source_refs", r))
        for r in self._data(ent).get("source_refs") or []:
            pairs.append(("data.source_refs", r))
        for origin, r in pairs:
            if not isinstance(r, dict):
                probs.append(f"{origin}: string reference without provenance metadata")
                continue
            kind = r.get("kind")
            if kind != "REPOSITORY_FILE":
                probs.append(f"{origin}: {kind!r} reference is not verifiable in-repo")
                continue
            if r.get("verification") != "VERIFIED":
                probs.append(f"{origin}: reference not VERIFIED (unverified provenance)")
                continue
            sha = r.get("sha256")
            if not (isinstance(sha, str) and SHA256_RE.fullmatch(sha)):
                probs.append(f"{origin}: reference lacks a valid recorded sha256")
                continue
            path = r.get("path")
            if not isinstance(path, str) or not path:
                probs.append(f"{origin}: reference lacks a path")
                continue
            found = resolve(path)
            if found is None:
                probs.append(f"{origin}: source file unreachable: {path}")
                continue
            if self._hash_file(found) != sha:
                probs.append(f"{origin}: hash drift at {path}")
        return probs

    def _has_clean_ref(self, ent) -> bool:
        """is there at least one REPOSITORY_FILE/VERIFIED reference that resolves
        and hashes clean?  A formal basis needs a verifiable source."""
        pairs = list(ent.get("source_refs") or [])
        pairs += list(self._data(ent).get("source_refs") or [])
        for r in pairs:
            if not isinstance(r, dict):
                continue
            if r.get("kind") != "REPOSITORY_FILE" or r.get("verification") != "VERIFIED":
                continue
            sha = r.get("sha256")
            path = r.get("path")
            if not (isinstance(sha, str) and SHA256_RE.fullmatch(sha)):
                continue
            if not (isinstance(path, str) and path):
                continue
            found = self._resolve(path)
            if found is None:
                continue
            if self._hash_file(found) == sha:
                return True
        return False

    def _task_binding(self, ent):
        """Return (task_id|None, problem|None). None/None == unbound."""
        data = self._data(ent)
        ref = data.get("task_ref")
        if isinstance(ref, str) and ref:
            t = self.entities.get(ref)
            if t is not None and t.get("type") == "Task":
                return ref, None
            return None, f"task_ref {ref} does not resolve to a Task entity"
        scope = data.get("scope")
        if isinstance(scope, str) and scope:
            s = self.entities.get(scope)
            if s is None:
                return None, f"scope {scope} does not resolve to any entity"
            if s.get("type") != "Scope":
                return None, f"scope {scope} is not a Scope entity"
            tref = self._data(s).get("task_ref")
            if not (isinstance(tref, str) and tref):
                return None, f"scope {scope} carries no task_ref"
            t = self.entities.get(tref)
            if t is not None and t.get("type") == "Task":
                return tref, None
            return None, f"scope {scope} task_ref {tref} does not resolve to a Task entity"
        return None, None

    def _review_row_problems(self, row, ent):
        probs = []
        if row.get("sha256") != canonical_sha256(ent):
            probs.append("review digest does not match the canonical entity digest")
        if row.get("task_id") != self.proposal["task_id"]:
            probs.append("review task_id mismatch")
        cond = row.get("conditions")
        inv = self.proposal.get("invocation") or {}
        if not isinstance(cond, dict):
            probs.append("review conditions missing or not a dict")
        else:
            for k, v in cond.items():
                if k not in inv or inv[k] != v:
                    probs.append(f"review condition {k!r} is not covered by the invocation")
        ra = _strict_instant(row.get("reviewed_at"))
        if ra is None:
            probs.append("review reviewed_at unknown or naive")
        elif ra > self.cutoff:
            probs.append("review reviewed_at after cutoff")
        if not str(row.get("reviewer") or "").strip():
            probs.append("review reviewer missing")
        srs = row.get("source_refs")
        if not isinstance(srs, list) or not srs or not all(
                isinstance(x, dict) and x.get("path") for x in srs):
            probs.append("review source_refs missing or malformed")
        return probs

    def _review_ok(self, eid, ent):
        rows = self.reviews.get(eid)
        if not rows:
            return False, ["no review binding on record for this entity: pending review"]
        problems: list[str] = []
        for row in rows:
            row_problems = self._review_row_problems(row, ent)
            if not row_problems:
                return True, []
            problems.extend(row_problems)
        # every recorded row failed: report all of their problems, not just the first
        return False, problems

    def _r7_status(self, ent, eid):
        reasons = []
        data = self._data(ent)
        declared = data.get("citation_revision_hash")
        decl_sub = data.get("r7_subject_id")

        def matches(ev):
            s = ev.get("subject_id")
            return s == eid or (isinstance(decl_sub, str) and s == decl_sub)

        subject_events = [e for e in self.r7_events if matches(e)]
        if not subject_events:
            if any(matches(e) for e in self.r7_replay):
                reasons.append("only a replay-qualified R7 event exists for this literature; "
                               "replay does not confer eligibility")
            else:
                reasons.append("no R7 verification event for this literature record")
            return False, reasons
        if not isinstance(declared, str) or not declared:
            reasons.append("citation revision not declared on the literature record; "
                           "R7 revision binding is impossible")
            return False, reasons
        rev_events = [e for e in subject_events if e.get("citation_revision_hash") == declared]
        if not rev_events:
            reasons.append("no R7 event for the cited citation revision "
                           "(same-name/different-revision events do not bind)")
            return False, reasons
        timed = [(t, e) for t, e in ((_event_time(e), e) for e in rev_events) if t is not None]
        if not timed:
            reasons.append("R7 event times unknown or unparseable")
            return False, reasons
        timed.sort(key=lambda x: x[0])
        t, gov = timed[-1]
        if t > self.at:
            reasons.append("latest R7 event for this revision postdates the decision time")
            return False, reasons
        if gov.get("retracted") is True:
            reasons.append("latest R7 verification for this revision is retracted "
                           "(later rejection governs)")
            return False, reasons
        if gov.get("decision_eligible") is not True:
            reasons.append("latest R7 check for this revision is not decision-eligible")
            return False, reasons
        if t > self.cutoff:
            reasons.append("R7 qualification reviewed after the brief cutoff")
            return False, reasons
        return True, ["R7-qualified for the cited citation revision"]

    # -- chain closure -----------------------------------------------------
    def _closure(self, eid):
        members = {eid}
        missing = set()
        chain_out = set(self.rules["chain_relations_out"])
        chain_in = set(self.rules["chain_relations_in"])
        stack = [eid]
        while stack:
            n = stack.pop()
            for rel, dst in self.out_edges.get(n, []):
                if rel not in chain_out:
                    continue
                if dst in self.entities:
                    if dst not in members:
                        members.add(dst)
                        stack.append(dst)
                else:
                    missing.add(dst)
            for rel, src in self.in_edges.get(n, []):
                if rel not in chain_in:
                    continue
                if src in self.entities:
                    if src not in members:
                        members.add(src)
                        stack.append(src)
                else:
                    missing.add(src)
        return members, missing

    def _dependency_digest(self, eid, members) -> str:
        edges = []
        for r in self.relations:
            if not isinstance(r, dict):
                continue
            if r.get("from") in members and r.get("to") in members:
                edges.append(canonical_json(r))
        edges.sort()
        ent_block = {m: self.entities[m] for m in sorted(members)}
        preimage = {"item": eid, "entities": ent_block, "edges": edges}
        return hashlib.sha256(canonical_json(preimage).encode("utf-8")).hexdigest()

    # -- discovery ---------------------------------------------------------
    def _discover(self, eid, reason):
        self.discovered.setdefault(eid, []).append(reason)

    def _scan_exclusions(self):
        """discover exclusions that hit the proposal's route.

        An exclusion only becomes adverse evidence for THIS decision when it is
        bound to this task (task_ref / scope, or a review row that binds it) and
        when it existed no later than the cutoff.  Everything else is reported as
        pending -- the same split task 1 uses between items and pending_exclusions.
        """
        inv = self.proposal["invocation"]
        routes = {v for k in ("mechanism", "control")
                  if isinstance((v := inv.get(k)), str)}
        if not routes:
            return
        for eid, ent in sorted(self.entities.items()):
            if ent.get("type") != self.rules.get("exclusion_type", "Exclusion"):
                continue
            route = self._data(ent).get("route")
            if not (isinstance(route, str) and route in routes):
                continue
            t = self._recorded_instant(ent, eid)
            if t is None or t > self.cutoff:
                self.pending_exclusions.append(eid)
                continue
            task_id, bprob = self._task_binding(ent)
            if bprob or (task_id is not None and task_id != self.proposal["task_id"]):
                self.pending_exclusions.append(eid)
                continue
            if task_id is None:
                ok, _ = self._review_ok(eid, ent)
                if not ok:
                    self.pending_exclusions.append(eid)
                    continue
            self._discover(eid, "excluded route matches the proposal mechanism/control")

    # -- item assessment ----------------------------------------------------
    def _assess_item(self, eid):
        reasons: list[tuple[str, str]] = []

        def add(text, severity="unresolved"):
            reasons.append((text, severity))

        ent = self.entities.get(eid)
        if ent is None:
            return ("unresolved",
                    [f"dangling evidence reference: {eid} not present in snapshot"], None)

        members, missing = self._closure(eid)
        if eid in self.cycle_tainted:
            add("cycle in the positive-evidence chain: not positive evidence")
        for m in sorted(missing):
            add(f"chain references missing entity {m}")

        etype = ent.get("type")
        data = self._data(ent)

        if etype in self.rules["adverse_types"]:
            add(f"{etype} cited as evidence: counter/exclusion evidence is not a positive basis",
                "adverse")

        st = data.get("epistemic_status")
        if st is None:
            if etype in set(self.rules.get("status_required_types") or ()):
                add("epistemic status not recorded: an unknown status cannot certify "
                    "positive evidence")
        elif st in self.rules["invalidating_epistemic_statuses"]:
            add(f"epistemic status {st} is disqualifying", "adverse")
        elif st not in self.rules["positive_epistemic_statuses"]:
            add(f"epistemic status {st} is not a positive status")

        lv = data.get("evidence_level")
        if lv in self.rules["invalidating_evidence_levels"]:
            add(f"evidence level {lv} is disqualifying", "adverse")

        if etype in self.rules["positive_types"]:
            pass
        elif etype in self.rules["performance_types"]:
            if self.proposal["purpose"] != "SUBMIT":
                add(f"leaderboard snapshot proves performance only; "
                    f"not usable for purpose {self.proposal['purpose']}")
        elif etype in self.rules["theory_types"]:
            qualified, r7r = self._r7_status(ent, eid)
            for t in r7r:
                add(t)
            if qualified:
                add("theory-only basis: R7-qualified literature is not execution evidence")
        else:
            add(f"entity type {etype!r} is not whitelisted as positive evidence")

        if etype == "MetricResult" and data.get("verification_status") != \
                self.rules.get("metric_verification_status", "VERIFIED"):
            add("metric verification status is not VERIFIED")

        for text, sev in self._time_problems(ent, eid):
            add(text, sev)

        for f in (self.rules.get("required_occurrence_fields") or {}).get(etype, []):
            if data.get(f) is None and (eid, f) not in self.corrections:
                add(f"occurrence field {f} not recorded")

        for text in self._ref_problems(ent):
            add(text)
        if etype in self.rules["positive_types"] and not self._has_clean_ref(ent):
            add("no verifiable in-repo source reference: a formal basis needs a "
                "REPOSITORY_FILE/VERIFIED reference that resolves and hashes clean")

        task_id, bprob = self._task_binding(ent)
        if bprob:
            add(bprob)
        elif task_id is None:
            ok, rprobs = self._review_ok(eid, ent)
            if not ok:
                for t in rprobs:
                    add(t)
        elif task_id != self.proposal["task_id"]:
            add(f"task scope mismatch: resolved {task_id}, "
                f"expected {self.proposal['task_id']}")

        # chain member disqualifier scan (status / refs / time / I3)
        for m in sorted(members):
            if m == eid:
                continue
            ment = self.entities.get(m)
            if ment is None:
                continue
            mdata = self._data(ment)
            mst = mdata.get("epistemic_status")
            if mst in self.rules["invalidating_epistemic_statuses"]:
                add(f"chain member {m} epistemic status {mst} is disqualifying", "adverse")
            mlv = mdata.get("evidence_level")
            if mlv in self.rules["invalidating_evidence_levels"]:
                add(f"chain member {m} evidence level {mlv} is disqualifying", "adverse")
            for text in self._ref_problems(ment):
                add(f"chain member {m}: {text}")
            mt = self._recorded_instant(ment, m)
            if mt is None:
                add(f"chain member {m} recorded_at unknown: backfill cannot be ruled out")
            elif mt > self.cutoff:
                add(f"chain member {m} recorded after cutoff: backfill suspicion")
            if m in self.suspended:
                add(f"I3 suspension pending: correction plan targets {m}")
            if m in self.needs_review:
                add(self.needs_review_reason.get(
                    m, f"correction plan targets {m} without a declared impact level: "
                       "pending review"))
        if eid in self.suspended:
            add(f"I3 suspension pending: correction plan targets {eid}")
        if eid in self.needs_review:
            add(self.needs_review_reason.get(
                eid, f"correction plan targets {eid} without a declared impact level: "
                   "pending review"))

        # negative scan: incoming REFUTES / SUPERSEDES over closure members
        for m in sorted(members):
            for rel, src in self.in_edges.get(m, []):
                if rel == "REFUTES":
                    sent = self.entities.get(src)
                    if sent is None:
                        add(f"unresolved refutation from missing source {src}")
                        self._discover(src, f"counter-evidence recorded against {m} "
                                            "(source absent from snapshot)")
                    else:
                        t = self._entity_time(sent, src)
                        if t is not None and t <= self.at:
                            add(f"refuted by qualified source {src}", "adverse")
                            self._discover(src, f"refutes {m} with qualified timing")
                        else:
                            add(f"unresolved counterexample from {src} (source time unknown)")
                            self._discover(src, f"refutes {m} at unknown time")
                elif rel == "SUPERSEDES":
                    sent = self.entities.get(src)
                    t = self._entity_time(sent, src) if sent is not None else None
                    if t is not None and t <= self.at:
                        add(f"superseded by {src}", "adverse")
                    else:
                        add(f"superseding record {src} has unknown time")

        # context artifacts: ref hygiene only (incoming PRODUCES,
        # outgoing EVALUATED_ON / DERIVES_FROM)
        ctx_out = set((self.rules.get("context_relations") or {}).get(
            "out", ["EVALUATED_ON", "DERIVES_FROM"]))
        ctx_in = set((self.rules.get("context_relations") or {}).get("in", ["PRODUCES"]))
        for rel, dst in self.out_edges.get(eid, []):
            if rel not in ctx_out:
                continue
            target = self.entities.get(dst)
            if target is None:
                add(f"context artifact {dst} missing from snapshot")
            else:
                for text in self._ref_problems(target):
                    add(f"context artifact {dst}: {text}")
        for rel, src in self.in_edges.get(eid, []):
            if rel not in ctx_in:
                continue
            target = self.entities.get(src)
            if target is None:
                add(f"context artifact {src} missing from snapshot")
            else:
                for text in self._ref_problems(target):
                    add(f"context artifact {src}: {text}")

        if any(sev == "adverse" for _, sev in reasons):
            bucket = "adverse"
        elif reasons:
            bucket = "unresolved"
        else:
            bucket = "eligible"
        out = [t for t, _ in reasons]
        if bucket == "eligible":
            out = ["recomputed from snapshot: meets R-graph-decisions positive-evidence criteria"]
        return bucket, out, members

    # -- entry point ---------------------------------------------------------
    def run(self, ref_ids):
        self._scan_exclusions()
        buckets = {"eligible": [], "adverse": [], "unresolved": []}
        reasons: dict[str, list[str]] = {}
        deps: dict[str, str] = {}
        seen: set[str] = set()
        for eid in ref_ids:
            bucket, rsn, members = self._assess_item(eid)
            buckets[bucket].append(eid)
            reasons[eid] = rsn
            seen.add(eid)
            if bucket == "eligible":
                deps[eid] = self._dependency_digest(eid, members)
        for eid in sorted(self.discovered):
            if eid in seen:
                continue
            buckets["adverse"].append(eid)
            reasons[eid] = list(self.discovered[eid])
            seen.add(eid)
        for b in buckets.values():
            b.sort()
        return {"eligible": buckets["eligible"], "adverse": buckets["adverse"],
                "unresolved": buckets["unresolved"], "reasons": reasons,
                "dependencies": deps, "blockers": [],
                "pending_exclusions": sorted(set(self.pending_exclusions)),
                "needs_review": sorted(set(self.needs_review)),
                "plan_unmatched_transactions": list(self.plan_unmatched),
                "warnings": list(self.warnings)}


# --------------------------------------------------------------------------
# public API
# --------------------------------------------------------------------------

def assess(snap, report, proposal, at):
    """Recompute point-in-time evidence eligibility for a decision proposal.

    snap:     {"root": Path, "entities": id->raw, "relations": [raw edges],
               "snapshot_id": str, "files": relpath->bytes}
    report:   graph query report (query_status/complete/truncated/scope_match/
              blockers/snapshot_id/task_id/cutoff)
    proposal: {"task_id", "purpose" in TRAIN|SUBMIT, "decision" in RUN|PILOT|
              DEFER|REJECT, "evidence_refs": [id], "invocation": {...}}
    at:       decision time, offset-bearing ISO instant string.

    Returns {"eligible", "adverse", "unresolved", "reasons", "dependencies",
    "blockers"}; bucket lists are sorted, partition exact-once over
    refs ∪ discovered-adverse ids.
    """
    if not isinstance(proposal, dict):
        raise ValueError("proposal must be a dict")
    for key in ("task_id", "purpose", "decision", "evidence_refs", "invocation"):
        if key not in proposal:
            raise ValueError(f"proposal missing required field: {key}")
    if proposal["purpose"] not in PURPOSES:
        raise ValueError(f"proposal.purpose must be one of {PURPOSES}")
    if proposal["decision"] not in DECISIONS:
        raise ValueError(f"proposal.decision must be one of {DECISIONS}")
    refs = proposal["evidence_refs"]
    if not isinstance(refs, list) or not all(isinstance(r, str) for r in refs):
        raise ValueError("proposal.evidence_refs must be a list of id strings")
    if not isinstance(proposal["invocation"], dict):
        raise ValueError("proposal.invocation must be a dict")
    at_dt = _strict_instant(at)
    if at_dt is None:
        raise ValueError("decision time 'at' must be an offset-bearing instant")

    ref_ids = list(dict.fromkeys(refs))

    struct = _snap_problems(snap)
    if struct:
        return _reject_all(ref_ids, struct)
    rules, rblock = _load_rules(snap)
    if rblock:
        return _reject_all(ref_ids, rblock)
    rblock = _report_blockers(report, snap, proposal, at_dt)
    if rblock:
        return _reject_all(ref_ids, rblock)
    cutoff_dt = _strict_instant(report.get("cutoff"))
    return _Adjudicator(snap, proposal, at_dt, cutoff_dt, rules).run(ref_ids)


def _cycle_taint_map(entities, relations, rules):
    """Nodes on directed cycles of certified chain relations (Tarjan SCC).

    Chain edges are directed source->target for both chain-relation families
    (outgoing DEPENDS_ON/CONSUMES_KNOWLEDGE, incoming SUPPORTS): mutual
    support/dependency makes neither side independently certifiable, so every
    node of a non-trivial SCC (or a self-loop) is cycle-tainted.
    """
    chain = set(rules["chain_relations_out"]) | set(rules["chain_relations_in"])
    adj = {eid: [] for eid in entities}
    for r in relations:
        if not isinstance(r, dict):
            continue
        s, rel, d = r.get("from"), r.get("relation"), r.get("to")
        if not isinstance(s, str) or not isinstance(rel, str) or not isinstance(d, str):
            continue
        if rel in chain and s in adj and d in adj:
            adj[s].append(d)
    tainted: set = set()
    index: dict = {}
    low: dict = {}
    onstack: set = set()
    stack: list = []
    counter = 0

    def strongconnect(root):
        nonlocal counter
        index[root] = low[root] = counter
        counter += 1
        stack.append(root)
        onstack.add(root)
        work = [(root, 0)]
        while work:
            v, pi = work[-1]
            if pi < len(adj[v]):
                work[-1] = (v, pi + 1)
                w = adj[v][pi]
                if w not in index:
                    index[w] = low[w] = counter
                    counter += 1
                    stack.append(w)
                    onstack.add(w)
                    work.append((w, 0))
                elif w in onstack:
                    low[v] = min(low[v], index[w])
            else:
                if low[v] == index[v]:
                    comp = []
                    while True:
                        w = stack.pop()
                        onstack.discard(w)
                        comp.append(w)
                        if w == v:
                            break
                    if len(comp) > 1 or v in adj[v]:
                        tainted.update(comp)
                work.pop()
                if work:
                    low[work[-1][0]] = min(low[work[-1][0]], low[v])

    for n in entities:
        if n not in index:
            strongconnect(n)
    return tainted