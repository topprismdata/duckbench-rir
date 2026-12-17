#!/usr/bin/env python3
"""Scoped, snapshot-consistent retrieval over the JSONL fact layer.

Two stages, both machine readable:

  stage 1  broad recall   full-table field scan (type / data.task_ref / data.scope /
                          data.reason_ref) plus typed bidirectional traversal, de-cycled
  stage 2  candidate recall  recompute the relevant set for a concrete proposal
                          (task version, world, mechanism, control, protocol, seed use)

Ground rules (see docs/specs/2026-12-12-graph-decisions-design.md §2):

* the authoritative source is ``kb/data/*.jsonl``; the derived SQLite is never read
  as the source of truth, only reported on (``derived_db.state``)
* the file list is read twice and both reads must agree -- a concurrent change is an
  ERROR, not a smaller answer
* a missing / broken / half-written fact layer is an ERROR, never an empty answer
* an empty answer is a valid, explicit state: ``query_status == "EMPTY"``
* zero edges is never a reason to drop a record: ``EXC:sprint:eval-noise`` and
  ``EXC:saucer:reward-weights`` have no edges at all and must still come back
* a brief is an input for a model, never a qualification certificate
"""
from __future__ import annotations

import hashlib
import json
import re
from datetime import datetime, timezone
from pathlib import Path

import factlayer

DATA_FILES = ("knowledge", "domain", "assets", "evaluations", "experiments", "learning")
RELATION_FILE = "relations"

# extra inputs that belong to the same consistent manifest as the fact layer:
# the decision policy, the R7 verification tables and the normative rule package.
# A pattern that matches nothing is recorded as a missing input (a caveat), never
# silently omitted from the manifest.
EXTRA_INPUT_GLOBS = (
    "kb/decision-policy/*",
    "kb/r7/*.jsonl",
    "kb/r7/correction-plan.json",
    "sop-package/manifest.yaml",
    "sop-package/rules/*.yaml",
)

# normative inputs: without them the rule package itself is incomplete, which is
# a blocker, not a footnote.  The R7 tables are evidence inputs and stay optional.
NORMATIVE_INPUT_GLOBS = (
    "kb/decision-policy/*",
    "sop-package/manifest.yaml",
    "sop-package/rules/*.yaml",
)
ENTITY_REQUIRED = ("id", "type", "label", "recorded_at", "created_by", "origin",
                   "source_refs", "data")

# relations that carry evidence meaning for a research task.  the derived-graph
# housekeeping relations (REVISES, TRANSFERS_*) are kept too: they explain why a
# record is or is not still current.
TRAVERSE_RELATIONS = frozenset({
    "SUPPORTS", "REFUTES", "SUPERSEDES", "EXCLUDES", "REVISES", "PRODUCES",
    "DEPENDS_ON", "USES_RESOURCE", "DERIVES_FROM", "USED_IN", "EVALUATED_ON",
    "TESTED_BY", "EXECUTED_VIA", "YIELDS_KNOWLEDGE", "DEMONSTRATED_BY",
    "ADDRESSES_OBJECTIVE", "REQUIRES_FOR_GOAL", "BOUND_TO", "TRANSFERS_FROM",
    "TRANSFERS_TO", "TRANSFERS_ASSET", "MEASURED_BY", "OBSERVED_BY",
})

# section order in the summary: refutation / exclusion / unknown first, then the
# positive side, then open hypotheses and transferable method.
SECTION_ORDER = ("adverse", "unknown", "positive", "open_hypothesis", "transferable")

CHALLENGE_ALIASES = {
    "sprint": "sprint", "saucer": "saucer", "wheel": "wheel", "steps": "steps",
    "hurdles": "hurdles", "turntable": "turntable", "sumo": "sumo",
    "cliff": "cliff", "wobbly-raft": "wobbly-raft", "wobbly_raft": "wobbly-raft",
    "egg-run": "egg-run", "egg_run": "egg-run", "seesaw-race": "seesaw-race",
    "seesaw_race": "seesaw-race", "mamas-brood": "mamas-brood", "mamas_brood": "mamas-brood",
}


# --------------------------------------------------------------------------- utils
def canonical(obj) -> str:
    return json.dumps(obj, sort_keys=True, ensure_ascii=False, separators=(",", ":"))


def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def sha256_obj(obj) -> str:
    return sha256_text(canonical(obj))


def parse_instant(value):
    """parse an offset-aware instant; 'Z' suffix allowed.  None when unparsable."""
    if not isinstance(value, str) or not value.strip():
        return None
    raw = value.strip()
    if raw.endswith("Z"):
        raw = raw[:-1] + "+00:00"
    try:
        dt = datetime.fromisoformat(raw)
    except ValueError:
        return None
    if dt.tzinfo is None:
        # a naive timestamp is an unknown time, not an instant: it may not be
        # compared against a cutoff and it may not pass as "before the cutoff".
        return None
    return dt


def _split_scopes(value):
    if not isinstance(value, str):
        return []
    return [p.strip() for p in re.split(r"[+,;]", value) if p.strip()]


def _relpaths():
    return [f"kb/data/{name}.jsonl" for name in DATA_FILES] + [f"kb/data/{RELATION_FILE}.jsonl"]


def _extra_paths(root: Path):
    """resolve the extra manifest inputs; returns (relpath -> path, missing patterns)."""
    root = Path(root)
    found, missing = {}, []
    for pattern in EXTRA_INPUT_GLOBS:
        matches = sorted(root.glob(pattern))
        if not matches:
            missing.append(pattern)
            continue
        for match in matches:
            if match.is_file():
                found[str(match.relative_to(root))] = match
    return found, missing


def sha256_bytes(payload: bytes) -> str:
    return hashlib.sha256(payload).hexdigest()


def _default_reader(root: Path, relpath: str) -> str:
    return (Path(root) / relpath).read_text(encoding="utf-8")


# ---------------------------------------------------------------------- snapshot
def _error_snapshot(root, code, detail, extra=None):
    snap = {
        "root": Path(root),
        "query_status": "ERROR",
        "error": {"code": code, "detail": detail},
        "entities": {},
        "relations": [],
        "out": {},
        "inn": {},
        "files": {},
        "fact_files": {},
        "missing_inputs": list(EXTRA_INPUT_GLOBS),
        "derived_db": {"state": "unknown", "path": None},
        "snapshot_id": None,
        "counts": {"entities": 0, "relations": 0},
    }
    if extra:
        snap["error"].update(extra)
    return snap


def _sha256_path(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(8 * 1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def snapshot(root, reader=None) -> dict:
    """read the authoritative fact layer twice and require both reads to agree.

    ``reader(root, relpath) -> str`` is injectable so that tests can simulate a
    file being replaced between the two passes.  The default path streams each
    file twice (hash-only), then parses entities with ``factlayer`` so the
    multi-GB brief_snapshot lines are projected instead of fully materialized.
    """
    root = Path(root)
    if not (root / "kb" / "data").is_dir():
        return _error_snapshot(root, "kb_missing", "kb/data is not a directory")

    fact_files = {}
    if reader is not None:
        first, second = {}, {}
        for rel in _relpaths():
            try:
                first[rel] = reader(root, rel)
            except OSError as exc:
                return _error_snapshot(root, "unreadable_file", f"{rel}: {exc}")
        for rel in _relpaths():
            try:
                second[rel] = reader(root, rel)
            except OSError as exc:
                return _error_snapshot(root, "unreadable_file", f"{rel}: {exc}")
        for rel in _relpaths():
            if sha256_text(first[rel]) != sha256_text(second[rel]):
                return _error_snapshot(root, "changed_during_read",
                                       "file changed between the two consistency passes",
                                       {"file": rel})
        for rel in _relpaths():
            fact_files[rel] = sha256_text(first[rel])
    else:
        for rel in _relpaths():
            path = root / rel
            try:
                h1 = _sha256_path(path)
                h2 = _sha256_path(path)
            except OSError as exc:
                return _error_snapshot(root, "unreadable_file", f"{rel}: {exc}")
            if h1 != h2:
                return _error_snapshot(root, "changed_during_read",
                                       "file changed between the two consistency passes",
                                       {"file": rel})
            fact_files[rel] = h1

    # the extra inputs (decision policy, R7 tables, normative rule package) belong to
    # the same manifest: read twice, must agree.  A pattern that matches nothing is
    # recorded as a missing input -- a caveat, not an omission.
    extra_paths, missing_inputs = _extra_paths(root)
    extra_first, extra_second = {}, {}
    for rel, path in extra_paths.items():
        try:
            extra_first[rel] = path.read_bytes()
        except OSError as exc:
            return _error_snapshot(root, "unreadable_file", f"{rel}: {exc}")
    for rel, path in extra_paths.items():
        try:
            extra_second[rel] = path.read_bytes()
        except OSError as exc:
            return _error_snapshot(root, "unreadable_file", f"{rel}: {exc}")
    for rel in extra_paths:
        if extra_first[rel] != extra_second[rel]:
            return _error_snapshot(root, "changed_during_read",
                                   "file changed between the two consistency passes",
                                   {"file": rel})

    def _parse_lines(rel):
        if reader is not None:
            for lineno, line in enumerate(first[rel].splitlines(), 1):
                if line.strip():
                    try:
                        yield lineno, json.loads(line)
                    except json.JSONDecodeError as exc:
                        raise ValueError(f"{rel}:{lineno}: {exc}") from exc
        else:
            with open(root / rel, "rb") as fh:
                for lineno, raw in enumerate(fh, 1):
                    if not raw.strip():
                        continue
                    try:
                        yield lineno, factlayer.loads_line(raw)
                    except json.JSONDecodeError as exc:
                        raise ValueError(f"{rel}:{lineno}: {exc}") from exc

    entities, relations = {}, []
    for name in DATA_FILES:
        rel = f"kb/data/{name}.jsonl"
        try:
            obj_iter = _parse_lines(rel)
            for lineno, obj in obj_iter:
                if not isinstance(obj, dict) or "id" not in obj:
                    return _error_snapshot(root, "invalid_entity",
                                           f"{rel}:{lineno}: no id field")
                missing = [f for f in ENTITY_REQUIRED if f not in obj]
                if missing:
                    return _error_snapshot(root, "invalid_entity",
                                           f"{rel}:{lineno}: missing {missing}",
                                           {"id": obj.get("id")})
                eid = obj["id"]
                if eid in entities:
                    return _error_snapshot(root, "duplicate_id", f"{eid} appears twice",
                                           {"id": eid})
                entities[eid] = obj
        except ValueError as exc:
            return _error_snapshot(root, "bad_line", str(exc))

    rel_rel = f"kb/data/{RELATION_FILE}.jsonl"
    try:
        for lineno, rel_obj in _parse_lines(rel_rel):
            if not isinstance(rel_obj, dict) or not all(k in rel_obj for k in ("from", "relation", "to")):
                return _error_snapshot(root, "invalid_entity",
                                       f"{rel_rel}:{lineno}: incomplete edge")
            relations.append(rel_obj)
    except ValueError as exc:
        return _error_snapshot(root, "bad_line", str(exc))

    dangling = [r for r in relations
                if r["from"] not in entities or r["to"] not in entities]
    if dangling:
        return _error_snapshot(root, "dangling_edge",
                               f"{len(dangling)} edge(s) point at unknown ids",
                               {"edges": [f"{r['from']} -{r['relation']}-> {r['to']}"
                                          for r in dangling[:10]]})

    out, inn = {}, {}
    for r in relations:
        out.setdefault(r["from"], []).append((r["relation"], r["to"]))
        inn.setdefault(r["to"], []).append((r["relation"], r["from"]))

    derived = _derived_db_state(root)
    snap = {
        "root": root,
        "query_status": "OK",
        "error": None,
        "entities": entities,
        "relations": relations,
        "out": out,
        "inn": inn,
        "files": extra_first,
        "fact_files": fact_files,
        "missing_inputs": missing_inputs,
        "derived_db": derived,
        "snapshot_id": sha256_obj({"entities": {k: sha256_obj(v) for k, v in entities.items()},
                                   "relations": relations}),
        "counts": {"entities": len(entities), "relations": len(relations)},
    }
    return snap


def _derived_db_state(root: Path) -> dict:
    """report the derived SQLite state; it is never the source of truth."""
    path = Path(root) / "kb" / "generated" / "graph.sqlite"
    if not path.exists():
        return {"state": "missing", "path": str(path), "used": False}
    try:
        db_mtime = path.stat().st_mtime
    except OSError:
        return {"state": "unreadable", "path": str(path), "used": False}
    newest = 0.0
    for name in DATA_FILES:
        f = Path(root) / "kb" / "data" / f"{name}.jsonl"
        if f.exists():
            newest = max(newest, f.stat().st_mtime)
    state = "fresh" if db_mtime >= newest else "stale"
    return {"state": state, "path": str(path), "used": False}


# ------------------------------------------------------------------------- task
def _tasks(snap):
    return [e for e in snap["entities"].values() if e.get("type") == "Task"]


def _resolve_task(snap, task):
    """return (task_entity, scope_ids, challenge_key, status)."""
    tasks = _tasks(snap)
    wanted = (task or "").strip()
    low = wanted.lower()
    for t in tasks:
        if t["id"].lower() == low:
            return t, _scope_ids_for(snap, t["id"]), _challenge_of(t), "exact"
    # bare challenge key, e.g. "sprint" or "wheel"
    key = CHALLENGE_ALIASES.get(low, low)
    matches = [t for t in tasks
               if _challenge_of(t) == key or t["id"].lower().endswith(f":{key}")]
    if len(matches) == 1:
        t = matches[0]
        return t, _scope_ids_for(snap, t["id"]), _challenge_of(t), "exact"
    if len(matches) > 1:
        return None, [], key, "ambiguous"
    return None, [], key, "none"


def _challenge_of(task_entity) -> str:
    data = task_entity.get("data", {})
    return str(data.get("challenge_key") or task_entity["id"].split(":")[-2])


def _scope_ids_for(snap, task_id):
    out = []
    for e in snap["entities"].values():
        if e.get("type") == "Scope" and e.get("data", {}).get("task_ref") == task_id:
            out.append(e["id"])
    return sorted(out)


def _namespace_match(eid: str, challenge_key: str) -> bool:
    """'OBS:wheel:...' / 'ART:wheel-r37-...' belong to the wheel namespace."""
    if not challenge_key:
        return False
    parts = eid.split(":")
    if len(parts) < 2:
        return False
    head = parts[1].lower()
    key = challenge_key.lower()
    return head == key or head.startswith(key + "-") or head.startswith(key + "_")


# ---------------------------------------------------------------------- selection
def _entity_scope_tokens(entity):
    data = entity.get("data", {}) or {}
    tokens = set()
    for field in ("scope", "task_ref", "applies_to", "domain"):
        tokens.update(_split_scopes(data.get(field)))
    if isinstance(data.get("scope"), str):
        tokens.add(data["scope"].strip())
    return tokens


def _seed_entities(snap, task_id, scope_ids, challenge_key):
    """stage 1 seeds: structured task/scope binding first, namespace affinity second."""
    scope_set = set(scope_ids)
    bound, affinity = set(), set()
    for eid, e in snap["entities"].items():
        data = e.get("data", {}) or {}
        if data.get("task_ref") == task_id:
            bound.add(eid)
            continue
        tokens = _entity_scope_tokens(e)
        if scope_set & tokens:
            bound.add(eid)
            continue
        if any(tok.startswith("SCP:") and tok in scope_set for tok in tokens):
            bound.add(eid)
            continue
        if challenge_key and any(
                tok.lower() == challenge_key.lower() for tok in tokens):
            bound.add(eid)
            continue
        if _namespace_match(eid, challenge_key):
            affinity.add(eid)
    # the full-table backfill consults reason_ref as well: a record that points at
    # a seed through reason_ref belongs to the task, and so does the record a seed
    # points at.
    reason_owners = {}
    for eid, e in snap["entities"].items():
        ref = _reason_ref(e)
        if ref:
            reason_owners.setdefault(ref, set()).add(eid)
    seeds = bound | affinity
    for eid in list(seeds):
        ref = _reason_ref(snap["entities"][eid])
        if ref and ref in snap["entities"]:
            bound.add(ref)
    for ref, owners in reason_owners.items():
        if ref in seeds:
            bound |= owners
    return bound, affinity


def _traverse(snap, seeds, max_hops=3):
    """typed bidirectional traversal, de-cycled."""
    reached, frontier = set(seeds), set(seeds)
    hops = 0
    while frontier and hops < max_hops:
        nxt = set()
        for eid in frontier:
            for rel, other in snap["out"].get(eid, ()):
                if rel in TRAVERSE_RELATIONS and other not in reached:
                    nxt.add(other)
            for rel, other in snap["inn"].get(eid, ()):
                if rel in TRAVERSE_RELATIONS and other not in reached:
                    nxt.add(other)
        reached |= nxt
        frontier = nxt
        hops += 1
    return reached


def _refuted_ids(snap):
    out = set()
    for r in snap["relations"]:
        if r["relation"] == "REFUTES":
            out.add(r["to"])
    return out


def _superseded_ids(snap):
    out = set()
    for e in snap["entities"].values():
        data = e.get("data", {}) or {}
        if data.get("superseded_by"):
            out.add(e["id"])
    return out


def _exclusions(snap):
    return [e for e in snap["entities"].values() if e.get("type") == "Exclusion"]


def _reason_ref(entity):
    data = entity.get("data", {}) or {}
    ref = data.get("reason_ref")
    return ref if isinstance(ref, str) and ref else None


def _candidate_matches(snap, candidate, scope_ids, challenge_key):
    """stage 2: recompute the relevant set for a concrete proposal."""
    if not candidate:
        return {}
    fields = {}
    for key in ("mechanism", "protocol", "world", "control", "seed_usage", "action",
                "task_version", "route", "hypothesis"):
        value = candidate.get(key)
        if isinstance(value, str) and value.strip():
            fields[key] = value.strip()
    hits = {}
    if not fields:
        return hits
    scope_set = set(scope_ids)
    for eid, e in snap["entities"].items():
        blob = canonical(e).lower()
        matched = []
        for key, value in fields.items():
            if value.lower() in blob:
                matched.append(key)
        tokens = _entity_scope_tokens(e)
        if matched and (scope_set & tokens or _namespace_match(eid, challenge_key)):
            hits[eid] = sorted(matched)
    return hits


def brief(snap, task, cutoff, candidate=None) -> dict:
    """build the task brief.  Never raises for data problems: returns a status."""
    if snap.get("query_status") == "ERROR":
        err = snap.get("error") or {}
        return _envelope(snap, task, cutoff, status="ERROR", scope_match="MISMATCH",
                         blockers=[err.get("code", "snapshot_error")],
                         caveats=[f"snapshot_error:{err.get('code')}"],
                         complete=False)

    cutoff_dt = parse_instant(cutoff)
    if cutoff_dt is None:
        # an unparsable cutoff would silently disable the point-in-time filter
        return _envelope(snap, task, cutoff, status="ERROR", scope_match="MISMATCH",
                         blockers=["invalid_cutoff"],
                         caveats=["invalid_cutoff"],
                         complete=False)

    task_entity, scope_ids, challenge_key, match = _resolve_task(snap, task)
    if match == "none":
        # an unknown task is a caller error, not "there is no knowledge"
        return _envelope(snap, task, cutoff, status="ERROR", scope_match="MISMATCH",
                         blockers=["task_not_found"],
                         caveats=["task_not_found"],
                         complete=False)
    if match == "ambiguous":
        cands = sorted(t["id"] for t in _tasks(snap)
                       if _challenge_of(t) == challenge_key)
        return _envelope(snap, task, cutoff, status="ERROR", scope_match="MISMATCH",
                         blockers=["ambiguous_task"],
                         caveats=["ambiguous_task", "task_binding_required"],
                         complete=False, extra={"candidates": cands})

    task_id = task_entity["id"]
    bound, affinity = _seed_entities(snap, task_id, scope_ids, challenge_key)
    reached = _traverse(snap, bound | affinity)
    candidate_hits = _candidate_matches(snap, candidate, scope_ids, challenge_key)

    refuted = _refuted_ids(snap)
    superseded = _superseded_ids(snap)

    selected = set(bound) | set(affinity) | reached
    selected |= set(candidate_hits)

    # cutoff filter: a record registered after the cutoff is not part of the brief,
    # and a record whose time is unknown may not pass as "before the cutoff".
    after_cutoff, unknown_time = [], []
    for eid in list(selected):
        rec = parse_instant(snap["entities"][eid].get("recorded_at"))
        if rec is None:
            unknown_time.append(eid)
            selected.discard(eid)
        elif rec > cutoff_dt:
            after_cutoff.append(eid)
            selected.discard(eid)

    items, conflicts, reopen_conditions, gaps = [], [], [], []
    caveats = ["brief_is_input_not_qualification"]
    seen_scopes = {}

    def add(eid, section, kind, basis, risk, extra=None):
        e = snap["entities"].get(eid)
        if e is None or eid in {i["id"] for i in items}:
            return
        data = e.get("data", {}) or {}
        item = {
            "id": eid,
            "type": e.get("type"),
            "label": e.get("label"),
            "section": section,
            "kind": kind,
            "risk": risk,
            "binding_basis": basis,
            "binding_verified": basis in ("task_ref", "scope", "reason_ref", "relation"),
            "recorded_at": e.get("recorded_at"),
            "summary": _summary(e),
            "data": data,
            "reopen_condition": data.get("reopen_condition"),
            "reason_ref": _reason_ref(e),
            "source_refs": e.get("source_refs", []),
            "candidate_match": candidate_hits.get(eid),
        }
        if extra:
            item.update(extra)
        items.append(item)

    for eid in sorted(selected):
        e = snap["entities"][eid]
        etype = e.get("type")
        data = e.get("data", {}) or {}
        tokens = _entity_scope_tokens(e)
        for tok in tokens:
            seen_scopes.setdefault(tok, set()).add(eid)

        if etype == "Exclusion":
            reason = _reason_ref(e)
            if reason:
                target = snap["entities"].get(reason)
                if target is None:
                    gaps.append({"kind": "dangling_reason_ref", "id": eid, "ref": reason})
                else:
                    for tok in _entity_scope_tokens(target):
                        seen_scopes.setdefault(tok, set()).add(target["id"])
            continue
        if etype == "Counterexample":
            add(eid, "adverse", "counterexample", _basis(eid, bound, affinity, task_id), "high")
            continue
        if eid in superseded:
            add(eid, "adverse", "superseded_record", _basis(eid, bound, affinity, task_id),
                "medium")
            continue
        if eid in refuted:
            add(eid, "adverse", "refuted_record", _basis(eid, bound, affinity, task_id), "high")
            continue
        if _is_negative_result(e)[0]:
            add(eid, "adverse", "negative_result",
                _basis(eid, bound, affinity, task_id), "high",
                extra={"negative_basis": _is_negative_result(e)[1]})
            continue
        if etype == "Hypothesis":
            if str(data.get("status", "")).upper() == "OPEN":
                add(eid, "open_hypothesis", "open_hypothesis",
                    _basis(eid, bound, affinity, task_id), "medium")
            continue
        if etype == "Scope" or etype == "Task":
            continue
        # transferable method: records that span more than one task scope
        scope_tokens = [tok for tok in tokens if tok.startswith("SCP:")]
        cross = len(scope_tokens) > 1 or any(
            tok.lower() in ("scp:all", "scp:method") for tok in tokens)
        if cross:
            add(eid, "transferable", "cross_task_record",
                _basis(eid, bound, affinity, task_id), "low")
            continue
        add(eid, "positive", "supporting_record",
            _basis(eid, bound, affinity, task_id), "low")

    # exclusions: full-table scan.  zero edges is not a reason to drop a record.
    # the scan is task-scoped and point-in-time; the off-task remainder is listed
    # for adjudication in its own field, not injected into this task's evidence.
    pending_exclusions = []
    for exc in sorted(_exclusions(snap), key=lambda e: e["id"]):
        eid = exc["id"]
        exc_rec = parse_instant(exc.get("recorded_at"))
        if exc_rec is None:
            unknown_time.append(eid)
            continue
        if exc_rec > cutoff_dt:
            after_cutoff.append(eid)
            continue
        tokens = _entity_scope_tokens(exc)
        reason = _reason_ref(exc)
        reason_entity = snap["entities"].get(reason) if reason else None
        reason_tokens = _entity_scope_tokens(reason_entity) if reason_entity else set()
        if exc.get("data", {}).get("task_ref") == task_id or (
                set(scope_ids) & tokens):
            basis = "task_ref" if exc.get("data", {}).get("task_ref") == task_id else "scope"
            add(eid, "adverse", "exclusion", basis, "high")
        elif _namespace_match(eid, challenge_key):
            add(eid, "adverse", "exclusion", "id_namespace", "high")
            caveats.append("namespace_affinity_unverified")
            if reason_entity is None:
                gaps.append({"kind": "dangling_reason_ref", "id": eid, "ref": reason})
        else:
            # old exclusions without a structured task binding are listed for
            # adjudication (design §2: all of them, none of them as this task's
            # evidence) -- they are not items and they do not block the brief.
            pending_exclusions.append({
                "id": eid,
                "type": "Exclusion",
                "route": exc.get("data", {}).get("route"),
                "reason_ref": reason,
                "reopen_condition": exc.get("data", {}).get("reopen_condition"),
                "binding_basis": "unbound",
            })
            continue
        if reason and reason_entity is not None:
            rt = {t for t in reason_tokens if t.startswith("SCP:")}
            if rt and not (rt & set(scope_ids)):
                conflicts.append({
                    "kind": "cross_task_reason_ref",
                    "id": eid,
                    "ref": reason,
                    "reason_scopes": sorted(rt),
                })
        rc = exc.get("data", {}).get("reopen_condition")
        if rc:
            reopen_conditions.append({"id": eid, "reopen_condition": rc})

    # conflicts: records that are claimed by more than one task scope
    for tok, ids in sorted(seen_scopes.items()):
        if not tok.startswith("SCP:") or len(ids) < 2:
            continue
        if tok in scope_ids:
            continue
        conflicts.append({"kind": "shared_scope", "scope": tok, "ids": sorted(ids)[:10]})

    for eid in sorted(after_cutoff):
        gaps.append({"kind": "recorded_after_cutoff", "id": eid})
    for eid in sorted(unknown_time):
        gaps.append({"kind": "unknown_recorded_at", "id": eid})

    if not items:
        return _envelope(snap, task, cutoff, status="EMPTY", scope_match=_scope_match(match),
                         blockers=["no_matching_knowledge"],
                         caveats=["no_matching_knowledge"], complete=True,
                         extra={"task_id": task_id, "scope_ids": scope_ids,
                                "pending_exclusions": pending_exclusions,
                                "evidence_gaps": gaps})

    risk_rank = {"high": 0, "medium": 1, "low": 2}
    items.sort(key=lambda i: (SECTION_ORDER.index(i["section"]),
                              risk_rank.get(i["risk"], 3), i["id"]))

    if snap.get("derived_db", {}).get("state") in ("stale", "missing", "unreadable"):
        caveats.append("derived_db_not_fresh_jsonl_is_authoritative")
    missing_inputs = list(snap.get("missing_inputs", []))
    if missing_inputs:
        caveats.append("manifest_inputs_missing:" + ",".join(missing_inputs))
    if any(i["binding_basis"] == "id_namespace" for i in items):
        caveats.append("namespace_affinity_unverified")
    if any(i.get("negative_basis") == "token_heuristic" for i in items):
        caveats.append("negative_result_token_heuristic_used")
    if conflicts:
        caveats.append("cross_task_reference_requires_review")

    blockers = []
    if gaps:
        blockers.append("evidence_gaps_present")
    # A Decision surfaced by namespace affinity is a record of a past call about
    # the route, not task evidence the current decision leans on being bound. It
    # cannot be rebound (its content digest is frozen in the pre-launch legacy
    # registry), so counting it as an unverified route binding would make every
    # decision on a task with legacy namespace-bound Decisions permanently
    # unfreezable. Non-Decision items bound only by affinity still block.
    if any(i["binding_basis"] == "id_namespace" and i.get("type") != "Decision"
           for i in items):
        blockers.append("route_binding_unverified")
    if any(p in NORMATIVE_INPUT_GLOBS for p in missing_inputs):
        blockers.append("manifest_incomplete")

    return _envelope(snap, task, cutoff, status="OK", scope_match=_scope_match(match),
                     blockers=blockers, caveats=caveats, complete=True,
                     extra={
                         "task_id": task_id,
                         "task_version": task_entity.get("data", {}).get("task_version"),
                         "scope_ids": scope_ids,
                         "items": items,
                         "conflicts": conflicts,
                         "reopen_conditions": reopen_conditions,
                         "evidence_gaps": gaps,
                         "pending_exclusions": pending_exclusions,
                     })


def _scope_match(match: str) -> str:
    """the contract only knows MATCH and MISMATCH (AGENT_INSTRUCTIONS.md §5)."""
    return "MATCH" if match == "exact" else "MISMATCH"


def _basis(eid, bound, affinity, task_id):
    if eid in bound:
        return "scope"
    if eid in affinity:
        return "id_namespace"
    return "relation"


NEGATIVE_STATUS = frozenset({"REFUTED", "CONTRADICTED", "FALSIFIED", "REJECTED"})
NEGATIVE_FIELDS = ("outcome", "verdict", "gate_result", "direction_gate", "result",
                   "status_verdict")
NEGATIVE_TOKENS = ("fail", "failed", "failure", "refuted", "negative", "regression",
                   "worse", "not-generalize", "错误", "失败")


def _is_negative_result(entity):
    """is this record a negative result about the task's route?

    returns (is_negative, basis).  Structured markers first (epistemic status,
    explicit verdict fields), then a narrow identifier/label token check.  The
    token check is a heuristic and the brief discloses it as such.
    """
    data = entity.get("data", {}) or {}
    if str(data.get("epistemic_status", "")).upper() in NEGATIVE_STATUS:
        return True, "epistemic_status"
    for field in NEGATIVE_FIELDS:
        value = data.get(field)
        if isinstance(value, str) and value.strip().upper() in ("FAIL", "FAILED",
                                                                 "NEGATIVE", "NO"):
            return True, f"verdict_field:{field}"
    blob = f"{entity.get('id', '')} {entity.get('label', '')}".lower()
    if any(token in blob for token in NEGATIVE_TOKENS):
        return True, "token_heuristic"
    return False, None


def _summary(entity):
    data = entity.get("data", {}) or {}
    for key in ("statement", "route", "prediction", "note"):
        value = data.get(key)
        if isinstance(value, str) and value.strip():
            return value.strip()
    return entity.get("label", "")


def _envelope(snap, task, cutoff, status, scope_match, blockers, caveats, complete,
              extra=None):
    out = {
        "query_status": status,
        "truncated": False,
        "scope_match": scope_match,
        "required_caveats": caveats,
        "cutoff": cutoff,
        "task": task,
        "task_id": (extra or {}).get("task_id"),
        "task_version": (extra or {}).get("task_version"),
        "scope_ids": (extra or {}).get("scope_ids", []),
        "snapshot_id": snap.get("snapshot_id"),
        "complete": complete,
        "items": (extra or {}).get("items", []),
        "blockers": blockers,
        "conflicts": (extra or {}).get("conflicts", []),
        "reopen_conditions": (extra or {}).get("reopen_conditions", []),
        "evidence_gaps": (extra or {}).get("evidence_gaps", []),
        "pending_exclusions": (extra or {}).get("pending_exclusions", []),
        "candidates": (extra or {}).get("candidates", []),
        "sources": ([{"path": p, "sha256": h}
                     for p, h in sorted(snap.get("fact_files", {}).items())]
                    + [{"path": p, "sha256": sha256_bytes(b)}
                       for p, b in sorted(snap.get("files", {}).items())]),
        "missing_inputs": list(snap.get("missing_inputs", [])),
        "counts": snap.get("counts", {}),
        "derived_db": snap.get("derived_db", {}),
    }
    return out


def claim(snap, topic) -> dict:
    """structured topic lookup: explicit matches, aliases and unresolved gaps."""
    if snap.get("query_status") == "ERROR":
        err = snap.get("error") or {}
        return {"query_status": "ERROR", "topic": topic, "items": [], "truncated": False,
                "scope_match": "MISMATCH",
                "required_caveats": [f"snapshot_error:{err.get('code')}"],
                "blockers": [err.get("code", "snapshot_error")], "complete": False}
    tokens = [t for t in re.split(r"[\s,;]+", (topic or "").strip().lower()) if t]
    if not tokens:
        return {"query_status": "EMPTY", "topic": topic, "items": [], "truncated": False,
                "scope_match": "MISMATCH", "required_caveats": ["empty_topic"],
                "blockers": ["empty_topic"], "complete": True}
    hits, weak = [], []
    for eid, e in sorted(snap["entities"].items()):
        blob = canonical(e).lower()
        matched = [t for t in tokens if t in blob]
        if not matched:
            continue
        strong = all(t in (e.get("id", "") + " " + e.get("label", "")).lower() for t in tokens)
        (hits if strong else weak).append({
            "id": eid, "type": e.get("type"), "label": e.get("label"),
            "matched": matched, "summary": _summary(e),
            "source_refs": e.get("source_refs", []),
        })
    status = "OK" if hits else "EMPTY"
    weak_cap = 20
    weak_window = weak[:weak_cap]
    caveats = ["claim_is_input_not_qualification"]
    if len(weak) > weak_cap:
        caveats.append("weak_matches_truncated")
    return {
        "query_status": status,
        "topic": topic,
        "items": hits,
        "weak_matches": weak_window,
        "truncated": len(weak) > weak_cap,
        "scope_match": "MATCH" if hits else "MISMATCH",
        "required_caveats": caveats,
        "blockers": [] if hits else ["no_matching_knowledge"],
        "complete": True,
        "snapshot_id": snap.get("snapshot_id"),
        "counts": snap.get("counts", {}),
        "pagination": {"offset": 0, "limit": None, "total": len(hits),
                       "returned": len(hits), "weak_total": len(weak),
                       "weak_returned": len(weak_window)},
    }


def paginate(payload, limit=None, offset=0):
    """stable pagination; the caller can always tell a truncated page from the whole."""
    items = payload.get("items", [])
    total = len(items)
    start = max(0, int(offset or 0))
    if limit is None:
        payload = dict(payload)
        payload["items"] = items[start:]
        # any offset drops a prefix of the set: the result is not the whole set,
        # and an offset past the end yields an empty page that is not complete.
        payload["truncated"] = start > 0
        payload["pagination"] = {"offset": start, "limit": None, "total": total,
                                 "returned": len(payload["items"])}
        return payload
    limit = max(0, int(limit))
    window = items[start:start + limit]
    payload = dict(payload)
    payload["items"] = window
    # a page that does not carry the whole set is truncated: any offset drops a
    # prefix, and a window shorter than the end of the set drops the tail.
    payload["truncated"] = start > 0 or (start + limit) < total
    payload["pagination"] = {"offset": start, "limit": limit, "total": total,
                             "returned": len(window)}
    return payload


def main(argv=None):
    import argparse
    ap = argparse.ArgumentParser(prog="brief.py")
    ap.add_argument("--root", default=str(Path(__file__).resolve().parents[2]))
    ap.add_argument("--task", required=True)
    ap.add_argument("--cutoff", required=True)
    ap.add_argument("--candidate", default=None)
    ap.add_argument("--limit", type=int, default=None)
    ap.add_argument("--offset", type=int, default=0)
    args = ap.parse_args(argv)
    snap = snapshot(Path(args.root))
    candidate = None
    if args.candidate:
        try:
            candidate = json.loads(Path(args.candidate).read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            print(json.dumps({"query_status": "ERROR", "truncated": False,
                              "scope_match": "MISMATCH",
                              "required_caveats": ["candidate_unreadable"],
                              "blockers": ["candidate_unreadable"],
                              "error": {"code": "candidate_unreadable", "detail": str(exc)}},
                             ensure_ascii=False, indent=2, sort_keys=True))
            return 1
    payload = brief(snap, args.task, args.cutoff, candidate)
    payload = paginate(payload, args.limit, args.offset)
    print(json.dumps(payload, ensure_ascii=False, indent=2, sort_keys=True))
    return 0 if payload["query_status"] in ("OK", "EMPTY") else 1


if __name__ == "__main__":
    raise SystemExit(main())
