#!/usr/bin/env python3
"""Settlement and outcome flow-back (Task 8 of the graph-decisions plan).

One settled action publishes what actually happened -- the readings, the negative
results and the supersessions -- and closes the audit trail.  Settlement is the only
place where an action's outcome enters the graph, so it is the place where three
things must not go wrong:

* **Idempotency.**  A retried receipt (same action, same content) must not add a second
  edge or a second entity.  The settlement id is derived from the action
  (``SETTLE:<action>``), so a retry finds the record it already wrote.  The same action
  with *different* content is a conflict, never an overwrite.
* **The crash window.**  The graph write and the state transition are two systems
  (``decide.publish`` then ``action_store.record``).  A crash between them leaves the
  graph written and the state untouched; a retry must then finish the transition
  instead of publishing again.
* **Honest denominators.**  Requests, queries, entry attempts, real starts and
  settlements are counted separately; rejects, unsettled, failed and zero-sample
  settlements are separate buckets.  Nothing is merged into a "success rate".

Design constraints that shape this module:

* 历史审计用冻结快照，**不以今天的证据重判当时** -- a settlement records the outcome as
  it happened; it never rewrites an earlier decision's stated basis.
* 失败、未决、被拒绝、零样本必须单列 -- see :func:`coverage`.
* 已发生的读数或中止必须按收口 SOP 补齐原文与处置才解锁；无读数的纯准备失败不强造讨论
  -- a reading-less failure requires a write-off *with evidence* and creates no reading
  entity (no fabricated discussion).
* 外部建议必须再过 R9-A -- external advice in a disposition is refused when the R9-A
  machine rules are absent, rather than silently accepted.

The public API is :func:`settle` and :func:`coverage`; the CLI is
``settle.py <action> <evidence-file>``.
"""
from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import brief  # noqa: E402
import decide  # noqa: E402

__all__ = ["SettleDenied", "coverage", "settle"]

SETTLE_SCHEME = "graph-decisions/settle/1"
SETTLE_PREFIX = "SETTLE:"

#: The outcomes a settlement may record.  ``SETTLED`` carries readings; ``FAILED`` is a
#: pure preparation failure (no reading); ``VOID`` is an operator write-off.
OUTCOMES = ("SETTLED", "FAILED", "VOID")

#: The denominator stages (design §5).  They are counted separately, never summed.
STAGES = ("REQUESTED", "QUERIED", "ENTRY_ATTEMPTED", "REAL_STARTED", "SETTLED")

#: The reading kinds a settlement may publish, and the entity type each one becomes.
READING_TYPES = {
    "EXP": "Experiment",
    "RUN": "TrainingRun",
    "EV": "EvaluationRun",
    "RES": "MetricResult",
    "CLM": "Claim",
    "CEX": "Counterexample",
}

#: Fields every reading must carry; a reading without them is not a reading.
READING_FIELDS = ("id", "kind", "statement")

#: The R8-P style machine rules for external advice (design §5 R9-A).
R9A_GLOB = "R9A-*.yaml"


class SettleDenied(Exception):
    """A settlement was refused.  Nothing was written."""

    def __init__(self, reason: str, detail: str = ""):
        super().__init__(f"{reason}: {detail}" if detail else reason)
        self.reason = reason
        self.detail = detail


# --------------------------------------------------------------------------- helpers
def _now() -> str:
    return datetime.now().astimezone().isoformat(timespec="seconds")


def _digest(obj) -> str:
    return decide.canonical_sha256(obj)


def _settlement_id(action: str) -> str:
    return SETTLE_PREFIX + str(action)


_ACTION_STORE = None


def _load_action_store():
    """Import ``scripts/rl/action_store.py`` by its resolved sibling path.

    Cached: a fresh module per call would define *different* exception classes,
    so a caller could not catch the store's refusals by class.
    """
    global _ACTION_STORE
    if _ACTION_STORE is not None:
        return _ACTION_STORE
    import importlib.util

    path = HERE.parent / "rl" / "action_store.py"
    if not path.is_file():
        raise SettleDenied("action_store_missing", str(path))
    spec = importlib.util.spec_from_file_location("action_store", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    _ACTION_STORE = module
    return module


def _r9a_rules(root: Path) -> list[Path]:
    rules = Path(root) / "sop-package" / "rules"
    return sorted(rules.glob(R9A_GLOB)) if rules.is_dir() else []


# ------------------------------------------------------------------- classification
def _reading_contract(root: Path, kind: str) -> tuple[list[str], str]:
    """The ontology's required fields and id prefix for a reading kind.

    A settlement publishes entities that the graph gate then checks against this same
    table.  Publishing a reading that cannot satisfy it would turn the gate red *after*
    the outcome was already recorded, so the contract is enforced here instead.
    """
    onto = json.loads((root / "kb/ontology/ontology.json").read_text(encoding="utf-8"))
    spec = onto["types"][READING_TYPES[kind]]
    return list(spec["required"]), spec["prefix"]


def _check_source_refs_shape(value, where: str) -> None:
    """source_refs must be a list of citation objects, never bare path strings."""
    if value is None:
        return
    if not isinstance(value, list):
        raise SettleDenied(
            "source_ref_invalid",
            f"{where}: source_refs must be a list of objects, got {type(value).__name__}")
    for ref in value:
        if not isinstance(ref, dict):
            raise SettleDenied(
                "source_ref_invalid",
                f"{where}: source_ref must be an object (got {type(ref).__name__}: {ref!r}); "
                "a bare path string cannot carry kind/sha256/verification")


def _check_reading_contract(reading: dict, root: Path) -> None:
    """Refuse a reading that cannot close its own ontology contract."""
    kind = reading["kind"]
    _check_source_refs_shape(reading.get("source_refs"), str(reading.get("id")))
    required, prefix = _reading_contract(root, kind)
    if not str(reading["id"]).startswith(prefix + ":"):
        raise SettleDenied(
            "reading_id_prefix",
            f"{reading['id']!r}: a {READING_TYPES[kind]} reading must start with "
            f"{prefix + ':'!r}; the graph gate rejects a reading it cannot index")
    missing = [f for f in required if reading.get(f) in (None, "")]
    if missing:
        raise SettleDenied(
            "reading_incomplete",
            f"{reading['id']}: {READING_TYPES[kind]} requires {', '.join(missing)}; a "
            "reading that cannot satisfy the ontology type table is refused here, "
            "because publishing it would turn the graph gate red after the outcome "
            "was already recorded")
    if kind == "RES":
        # validate requires every MetricResult to carry an EVALUATED_ON edge.
        target = reading.get("evaluated_on")
        if not isinstance(target, str) or not target.strip():
            raise SettleDenied(
                "reading_incomplete",
                f"{reading['id']}: a MetricResult reading needs 'evaluated_on' so the "
                "settlement can emit its EVALUATED_ON edge; without it the graph gate "
                "rejects the reading")
    elif kind == "CLM":
        # validate: a Claim needs an incoming SUPPORTS edge or source_refs.  The
        # settlement produced the claim; the reading must cite the evidence itself.
        refs = reading.get("source_refs")
        if not isinstance(refs, list) or not refs:
            raise SettleDenied(
                "reading_incomplete",
                f"{reading['id']}: a Claim reading must cite source_refs; a settlement "
                "produces a claim but does not supply the evidence that supports it")


def _classify(evidence: dict, root: Path) -> tuple[str, list[dict], dict]:
    """Validate the evidence and return ``(outcome, readings, write_off)``."""
    if not isinstance(evidence, dict):
        raise SettleDenied("evidence_not_an_object", type(evidence).__name__)
    outcome = str(evidence.get("outcome") or "").strip().upper()
    if outcome not in OUTCOMES:
        raise SettleDenied(
            "outcome_invalid",
            f"evidence.outcome must be one of {OUTCOMES}, not {evidence.get('outcome')!r}")

    readings = evidence.get("readings")
    if readings is None:
        readings = []
    if not isinstance(readings, list):
        raise SettleDenied("readings_invalid", "evidence.readings must be a list")
    for reading in readings:
        if not isinstance(reading, dict):
            raise SettleDenied("reading_not_an_object", repr(reading)[:80])
        for field in READING_FIELDS:
            if not isinstance(reading.get(field), str) or not reading[field].strip():
                raise SettleDenied("reading_incomplete",
                                   f"a reading lacks {field!r}: {reading.get('id')!r}")
        if reading["kind"] not in READING_TYPES:
            raise SettleDenied("reading_kind_unknown",
                               f"{reading['id']}: {reading['kind']!r} is not one of "
                               f"{sorted(READING_TYPES)}")
        _check_reading_contract(reading, root)

    write_off = evidence.get("write_off") or {}
    if not isinstance(write_off, dict):
        raise SettleDenied("write_off_invalid", "evidence.write_off must be an object")
    _check_source_refs_shape(write_off.get("source_refs"), "write_off")

    if outcome == "SETTLED":
        if not readings:
            raise SettleDenied(
                "no_reading_on_settlement",
                "a SETTLED action must publish at least one reading; a preparation "
                "failure is FAILED (write-off), never a fabricated reading")
    else:
        # FAILED / VOID: a reading may be attached (an aborted run that still produced
        # one), but the write-off itself always needs evidence.
        ref = write_off.get("evidence_ref")
        if not isinstance(ref, str) or not ref.strip():
            raise SettleDenied(
                "write_off_without_evidence",
                f"a {outcome} settlement needs write_off.evidence_ref; the operator "
                "must attach the log, budget record or official receipt")
        reason = write_off.get("reason")
        if not isinstance(reason, str) or not reason.strip():
            raise SettleDenied("write_off_without_reason",
                               "a write-off must state why the action ended")
        if outcome == "FAILED" and readings:
            raise SettleDenied(
                "failed_settlement_with_reading",
                "a FAILED settlement is a preparation failure with no reading; "
                "an action that produced a reading settles as SETTLED or VOID")
    return outcome, readings, write_off


def _check_consultation(evidence: dict, root: Path) -> dict:
    """The close-out SOP: a reading-bearing or aborted round records its disposition.

    ``consultation`` is ``{"summary": str, "disposition": str, "external_advice": bool}``.
    External advice must pass R9-A: when the machine rules are absent the advice is not
    accepted, rather than silently trusted.
    """
    consultation = evidence.get("consultation")
    if consultation is None:
        return {}
    if not isinstance(consultation, dict):
        raise SettleDenied("consultation_invalid", "evidence.consultation must be an object")
    for field in ("summary", "disposition"):
        if field in consultation and (not isinstance(consultation[field], str)
                                      or not consultation[field].strip()):
            raise SettleDenied("consultation_incomplete", f"consultation.{field} is empty")
    if consultation.get("external_advice"):
        if not _r9a_rules(root):
            raise SettleDenied(
                "r9a_unavailable",
                "external advice must pass R9-A, but no R9-A machine rules exist in "
                "sop-package/rules; the advice cannot be registered as accepted")
    return consultation


def _review_debt(evidence: dict, action_events: list[dict]) -> dict:
    """The outstanding-review gate.

    A round that was voided **because its transcript was never captured** stays locked
    until the transcript is supplied; a reading that happened must be closed out, not
    silently dropped.  ``DEC:wheel:r37:gpt-round-debt`` is the standing instance of
    exactly this class of debt (see ``progress.md``).
    """
    debt = evidence.get("review_debt") or {}
    if not isinstance(debt, dict):
        raise SettleDenied("review_debt_invalid", "evidence.review_debt must be an object")
    pending = debt.get("pending")
    if not pending:
        return debt
    transcript = evidence.get("transcript")
    if not isinstance(transcript, str) or not transcript.strip():
        raise SettleDenied(
            "review_debt_locked",
            f"{debt.get('ref') or 'the round'} is still open: its original text was "
            "never captured; supply evidence.transcript before the round can settle")
    return debt


# ------------------------------------------------------------------------ records
def _reading_record(reading: dict, action: str, at: str) -> dict:
    kind = reading["kind"]
    # Pass the reading's own fields through.  The ontology type table requires fields
    # this module does not know about (n_total, verification_status, run_key, ...), and
    # a whitelist silently drops them, publishing an entity the graph gate then rejects.
    data = {k: v for k, v in reading.items() if k != "id"}
    data["settled_action"] = action
    data["recorded_at"] = at
    return {
        "id": str(reading["id"]),
        "type": READING_TYPES[kind],
        "schema_version": "0.2.0",
        "label": reading["statement"][:110],
        "recorded_at": at,
        "created_by": "scripts/kb/settle.py",
        "origin": "NATIVE",
        "source_refs": list(reading.get("source_refs") or []),
        "data": data,
    }


def _settlement_record(action: str, evidence: dict, outcome: str, readings: list[dict],
                       write_off: dict, consultation: dict, debt: dict,
                       digest: str, at: str) -> dict:
    data = {
        "scheme": SETTLE_SCHEME,
        "action_id": action,
        "outcome": outcome,
        "evidence_digest": digest,
        "settled_at": at,
        "reading_ids": [r["id"] for r in readings],
        "negative_ids": [r["id"] for r in readings if r.get("negative")],
        "supersessions": [{"id": r["id"], "supersedes": str(r["supersedes"]).strip()}
                          for r in readings if r.get("supersedes")],
        "write_off": write_off or None,
        "consultation": consultation or None,
        "review_debt": debt or None,
        "note": evidence.get("note"),
    }
    return {
        "id": _settlement_id(action),
        "type": "Settlement",
        "schema_version": "0.2.0",
        "label": f"{action} -> {outcome}",
        "recorded_at": at,
        "created_by": "scripts/kb/settle.py",
        "origin": "NATIVE",
        "source_refs": list((write_off or {}).get("source_refs") or []),
        "data": data,
    }


def _edges(action: str, decision_id: str | None, readings: list[dict]) -> list[dict]:
    sid = _settlement_id(action)
    out = []
    if decision_id:
        out.append({"from": sid, "relation": "SETTLES", "to": decision_id})
    for reading in readings:
        out.append({"from": sid, "relation": "PRODUCED", "to": reading["id"]})
        if reading.get("negative"):
            out.append({"from": sid, "relation": "RECORDED_NEGATIVE", "to": reading["id"]})
        supersedes = reading.get("supersedes")
        if isinstance(supersedes, str) and supersedes.strip():
            # the guard resolves the stripped id, so the emitted edge must use it too
            out.append({"from": reading["id"], "relation": "SUPERSEDES",
                        "to": supersedes.strip()})
        evaluated_on = reading.get("evaluated_on")
        if reading["kind"] == "RES" and isinstance(evaluated_on, str) and evaluated_on.strip():
            # validate requires every MetricResult to carry an EVALUATED_ON edge.
            out.append({"from": reading["id"], "relation": "EVALUATED_ON",
                        "to": evaluated_on.strip()})
    return out


# ---------------------------------------------------------------------- the API
def _events(root: Path, events_reader=None) -> list[dict]:
    if events_reader is not None:
        return list(events_reader(root))
    return _load_action_store().events(root)


def _record_state(action: str, state: str, details: dict, root: Path, recorder) -> None:
    if recorder is not None:
        recorder(action, state, details, root)
        return
    _load_action_store().record(action, state, details, root=root)


def _publish(root: Path, snapshot_id: str, records: list[dict], edges: list[dict],
             publisher) -> None:
    if publisher is not None:
        publisher(root, snapshot_id, records, edges)
        return
    decide.publish(root, snapshot_id, records, edges)


def _action_events(events: list[dict], action: str) -> list[dict]:
    return [e for e in events if e.get("action_id") == action]


def _current_state(action_events: list[dict]) -> str | None:
    state = None
    for event in action_events:
        if event.get("state"):
            state = event["state"]
    return state


def settle(root: Path, action: str, evidence: dict, *, events_reader=None,
           recorder=None, publisher=None) -> dict:
    """Settle ``action`` idempotently and return what happened.

    Raises :class:`SettleDenied` on a refusal; nothing is written then.  ``events_reader``,
    ``recorder`` and ``publisher`` exist so the tests can drive the module without the
    owner-provisioned action store; the defaults are the real modules.
    """
    root = Path(root).resolve()
    if not isinstance(action, str) or not action.strip():
        raise SettleDenied("action_missing", "no action id")

    snap = brief.snapshot(root)
    if snap.get("query_status") != "OK":
        raise SettleDenied("snapshot_error", str(snap.get("error")))

    events = _events(root, events_reader)
    action_events = _action_events(events, action)
    if not action_events:
        raise SettleDenied("action_not_found",
                           f"{action!r} has no audit trail; an unknown action cannot settle")

    outcome, readings, write_off = _classify(evidence, root)
    consultation = _check_consultation(evidence, root)
    debt = _review_debt(evidence, action_events)
    training = any(e.get("kind") == "RESERVED" and e["detail"].get("usage") == "TRAIN"
                   for e in action_events)
    started = any(e.get("state") == "STARTED" for e in action_events)
    if training and (started or readings):
        if outcome == "FAILED":
            raise SettleDenied("review_required", "started training cannot be a preparation failure")
        try:
            decide.require_round_review(root, snap, action, consultation)
        except decide.DecisionDenied as exc:
            raise SettleDenied(exc.reason, exc.detail) from exc
    digest = _digest(evidence)
    at = _now()

    # A reading may name edge targets (RES.evaluated_on, *.supersedes).  Publishing an
    # edge to an id the graph does not hold would settle the action and then turn the
    # graph gate red, so an unresolved target is refused here -- the same class of
    # defect as a reading that cannot satisfy the ontology contract.
    known = set((snap.get("entities") or {}).keys()) | {str(r["id"]) for r in readings}
    for reading in readings:
        for field in ("evaluated_on", "supersedes"):
            target = reading.get(field)
            if not isinstance(target, str) or not target.strip():
                continue
            if target.strip() not in known:
                raise SettleDenied(
                    "reading_target_unknown",
                    f"{reading['id']}: {field} {target!r} is neither in the graph nor "
                    "produced by this settlement; publishing the edge would leave the "
                    "graph gate red after the outcome was recorded")

    existing = (snap.get("entities") or {}).get(_settlement_id(action))
    if isinstance(existing, dict):
        frozen = (existing.get("data") or {}).get("evidence_digest")
        if frozen != digest:
            raise SettleDenied(
                "settlement_conflict",
                f"{action} was already settled with different content "
                f"(frozen {frozen}, presented {digest}); a settlement is never rewritten")
        # Idempotent retry.  The graph write already happened, so only the state
        # transition may be missing (the crash window); finishing it is safe because
        # record() refuses a transition it already made.
        state = (existing.get("data") or {}).get("outcome")
        if state in ("SETTLED", "VOID", "FAILED"):
            target = {"SETTLED": "SETTLED", "FAILED": "VOID", "VOID": "VOID"}[state]
            _record_state(action, target,
                          {"stage": "settle", "settlement": _settlement_id(action),
                           "retry": True}, root, recorder)
        return {"status": "ALREADY_SETTLED", "action": action, "outcome": state,
                "settlement_id": _settlement_id(action), "digest": digest,
                "recovered": True}

    records = [_settlement_record(action, evidence, outcome, readings, write_off,
                                  consultation, debt, digest, at)]
    records.extend(_reading_record(r, action, at) for r in readings)
    decision_id = next((e.get("decision_id") for e in action_events if e.get("decision_id")),
                       None)
    edges = _edges(action, decision_id, readings)
    target = {"SETTLED": "SETTLED", "FAILED": "VOID", "VOID": "VOID"}[outcome]

    # The store owns the state machine; a transition it would refuse must be
    # refused BEFORE the graph write, or the outcome would be recorded in the
    # graph while the permit stayed open (and the retry would crash again).
    current = _current_state(action_events)
    legal = getattr(_load_action_store(), "_EDGES", {})
    if isinstance(legal, dict) and current and current != target:
        if target not in legal.get(current, set()):
            raise SettleDenied(
                "settlement_transition",
                f"{action} is {current!r}; {target!r} is not a legal transition -- "
                "the outcome cannot be recorded, so nothing is published")

    _publish(root, snap.get("snapshot_id"), records, edges, publisher)
    _record_state(action, target,
                  {"stage": "settle", "settlement": _settlement_id(action),
                   "outcome": outcome, "readings": [r["id"] for r in readings]},
                  root, recorder)
    return {"status": "SETTLED", "action": action, "outcome": outcome,
            "settlement_id": _settlement_id(action), "digest": digest,
            "readings": [r["id"] for r in readings], "recovered": False}


def _graph_requests(root: Path) -> dict | None:
    """Read the adapter telemetry ``.runtime/graph-requests.jsonl``.

    One JSON row per line: ``REQUEST`` when the graph is asked for a brief, then a
    terminal row (``INJECTED``/``EMPTY``/``FAILED``/``AMBIGUOUS``) carrying the same
    ``request_id``.  Returns ``{"requested": n, "queried": n}``, or ``None`` when the
    log cannot be read or parsed: an absent log is *not measured*, and a corrupt line
    makes every count untrustworthy -- neither is reported as zero.
    """
    path = root / ".runtime" / "graph-requests.jsonl"
    try:
        lines = path.read_text(encoding="utf-8").splitlines()
    except OSError:
        return None
    requested = 0
    queried: set[str] = set()
    for line in lines:
        if not line.strip():
            continue
        try:
            row = json.loads(line)
        except json.JSONDecodeError:
            return None
        if not isinstance(row, dict):
            return None
        if row.get("stage") == "REQUEST":
            requested += 1
        elif isinstance(row.get("request_id"), str):
            queried.add(row["request_id"])
    return {"requested": requested, "queried": len(queried)}


def coverage(root: Path, *, events_reader=None) -> dict:
    """The honest denominators: stages, plus failure/reject/pending buckets.

    Every stage is counted on its own; a rejected attempt is not a request that ran, an
    unsettled action is not a success, and a settlement with no reading is its own
    bucket rather than a zero score inside the settled set.
    """
    root = Path(root).resolve()
    snap = brief.snapshot(root)
    if snap.get("query_status") != "OK":
        raise SettleDenied("snapshot_error", str(snap.get("error")))
    events = _events(root, events_reader)

    by_action: dict[str, list[dict]] = {}
    for event in events:
        aid = event.get("action_id")
        if aid:
            by_action.setdefault(aid, []).append(event)

    rejected = [e for e in events if e.get("kind") == "REJECTED"]
    started = {aid for aid, evs in by_action.items()
               if any(e.get("state") == "STARTED" for e in evs)}

    settlements = {}
    for entity in (snap.get("entities") or {}).values():
        if not isinstance(entity, dict) or entity.get("type") != "Settlement":
            continue
        data = entity.get("data") or {}
        if data.get("scheme") == SETTLE_SCHEME:
            settlements[data.get("action_id")] = data

    unsettled = [aid for aid, evs in by_action.items()
                 if _current_state(evs) not in ("SETTLED", "VOID")
                 and aid not in settlements]
    failed = [aid for aid, data in settlements.items() if data.get("outcome") == "FAILED"]
    zero_sample = [aid for aid, data in settlements.items()
                   if not (data.get("reading_ids") or [])]
    negative = [aid for aid, data in settlements.items() if data.get("negative_ids")]
    requests = _graph_requests(root)
    # every action that reached the store, plus refused attempts (a refusal
    # leaves a REJECTED event with no action id and never got a permit)
    entry_attempted = len(by_action) + sum(1 for e in rejected if not e.get("action_id"))

    return {
        "query_status": "OK",
        "snapshot_id": snap.get("snapshot_id"),
        "stages": {
            # The adapter's request log is the only source for what was *asked*
            # of the graph; without it these two stages are NOT_MEASURED, never
            # a copy of another stage's count.
            "REQUESTED": requests["requested"] if requests else "NOT_MEASURED",
            "QUERIED": requests["queried"] if requests else "NOT_MEASURED",
            "ENTRY_ATTEMPTED": entry_attempted,
            "REAL_STARTED": len(started),
            "SETTLED": len(settlements),
        },
        "buckets": {
            "rejected": len(rejected),
            "unsettled": len(unsettled),
            "failed": len(failed),
            "zero_sample": len(zero_sample),
            "with_negative_result": len(negative),
        },
        "detail": {
            "rejected_actions": [e.get("decision_id") for e in rejected],
            "unsettled_actions": sorted(unsettled),
            "failed_actions": sorted(failed),
            "zero_sample_actions": sorted(zero_sample),
        },
        "note": ("stages are counted separately and never summed into a success rate; "
                 "rejected, unsettled, failed and zero-sample are their own buckets; "
                 "REQUESTED/QUERIED come from the adapter telemetry and are "
                 "NOT_MEASURED when it is absent, never zero"),
    }


# ---------------------------------------------------------------------------- CLI
def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="settle.py",
                                 description="settle one action and flow the outcome back")
    ap.add_argument("action")
    ap.add_argument("evidence", help="the evidence JSON file")
    ap.add_argument("--root", default=None, help="the repository root (default: the parent of scripts/)")
    args = ap.parse_args(argv)

    root = Path(args.root).resolve() if args.root else HERE.parents[1]
    try:
        evidence = json.loads(Path(args.evidence).read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        print(f"[settle] REFUSED unreadable evidence: {exc}", file=sys.stderr)
        return 2
    try:
        result = settle(root, args.action, evidence)
    except SettleDenied as exc:
        print(f"[settle] REFUSED {exc.reason}: {exc.detail}", file=sys.stderr)
        return 3
    except decide.DecisionDenied as exc:
        print(f"[settle] REFUSED {exc.reason}: {exc.detail}", file=sys.stderr)
        return 3
    except _load_action_store().AuthorizationUnavailable as exc:
        print(f"[settle] REFUSED authorization_unavailable: {exc}", file=sys.stderr)
        return 3
    except _load_action_store().ActionDenied as exc:
        print(f"[settle] REFUSED action_denied: {exc}", file=sys.stderr)
        return 3
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
