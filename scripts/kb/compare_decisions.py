#!/usr/bin/env python3
"""Decision-quality comparison (Task 9 of the graph-decisions plan).

The question this module answers is narrow and deliberate: **did the graph brief change
the quality of a proposal, or did it only block things?**  Blocking is easy to fake --
a hard gate that refuses everything "improves" every safety metric -- so an improvement
that exists only in blocked-counts must never be promotable.

Design §5 (五例隔离配对流程) fixes the shape of a usable pair:

* the inputs and an independent answer are fixed **before** the run;
* both arms use the same model and the same budget (randomised, not chosen);
* the proposal is **blind-scored first**, and only then are the hard blocks compared.

A pair that violates any of those is contaminated and cannot promote anything.
"""
from __future__ import annotations

import json
import sys
from datetime import datetime
from pathlib import Path

__all__ = ["MIN_CASES", "compare"]

#: Design §5: five isolated pairs are the minimum for any effectiveness claim.
MIN_CASES = 5

#: The arms of one paired case.
ARMS = ("control", "graph")

#: Metrics a graph arm may improve on.  ``blind_score`` is the only one that speaks to
#: proposal quality; ``blocked`` is a hard gate and is tracked separately.
QUALITY_METRICS = ("blind_score", "errors", "counterexample_recall",
                   "citations_verifiable")


class CompareDenied(Exception):
    """The comparison input is unusable."""

    def __init__(self, reason: str, detail: str = ""):
        super().__init__(f"{reason}: {detail}" if detail else reason)
        self.reason = reason
        self.detail = detail


def _num(value) -> float | None:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return None
    return float(value)


def _by_case(pairs: list[dict]) -> tuple[dict, list[dict]]:
    """Group the pairs by case id; return the grouping and the structural defects."""
    if not isinstance(pairs, list):
        raise CompareDenied("pairs_not_a_list", type(pairs).__name__)
    grouped: dict[str, dict[str, dict]] = {}
    defects: list[dict] = []
    for pair in pairs:
        if not isinstance(pair, dict):
            defects.append({"kind": "pair_not_an_object", "pair": repr(pair)[:80]})
            continue
        case = pair.get("case_id")
        arm = pair.get("arm")
        if not isinstance(case, str) or not case.strip():
            defects.append({"kind": "case_id_missing", "pair": repr(pair)[:80]})
            continue
        if arm not in ARMS:
            defects.append({"kind": "arm_unknown", "case_id": case, "arm": arm})
            continue
        buckets = grouped.setdefault(case, {})
        if arm in buckets:
            defects.append({"kind": "arm_duplicated", "case_id": case, "arm": arm})
            continue
        buckets[arm] = pair
    return grouped, defects


def _contamination(case: str, arms: dict[str, dict]) -> list[str]:
    """Everything that makes a pair unusable for an effectiveness claim."""
    out: list[str] = []
    for arm in ARMS:
        if arm not in arms:
            out.append(f"{arm}_missing")
    if len(out) or set(arms) != set(ARMS):
        return out

    control, graph = arms["control"], arms["graph"]

    # the two arms must have been asked the same thing
    if control.get("inputs_digest") != graph.get("inputs_digest"):
        out.append("inputs_differ")

    # same model, same budget
    if control.get("model") != graph.get("model"):
        out.append("model_differs")
    if control.get("budget") != graph.get("budget"):
        out.append("budget_differs")

    # the snapshot must exist BEFORE the answer, or the brief saw the future.
    # Timestamps are instants, not strings: "2026-12-12T09:00:00-08:00" is 17:00Z
    # and must not be ordered lexicographically (mirrors eligibility._strict_instant).
    def _unusable(arm: str) -> None:
        problem = f"{arm}_unusable_timestamp"
        if problem not in out:
            out.append(problem)

    for arm in ARMS:
        snapshot_at = arms[arm].get("snapshot_at")
        answer_at = arms[arm].get("answer_at")
        if snapshot_at and answer_at:
            snap_dt, ans_dt = _instant(snapshot_at), _instant(answer_at)
            if snap_dt is None or ans_dt is None:
                _unusable(arm)
            elif snap_dt > ans_dt:
                out.append(f"{arm}_post_hoc_snapshot")

    # the independent answer is fixed before the run
    for arm in ARMS:
        fixed_at = arms[arm].get("independent_answer_at")
        answer_at = arms[arm].get("answer_at")
        if fixed_at and answer_at:
            fixed_dt, ans_dt = _instant(fixed_at), _instant(answer_at)
            if fixed_dt is None or ans_dt is None:
                _unusable(arm)
            elif fixed_dt > ans_dt:
                out.append(f"{arm}_answer_fixed_after_the_run")
    return out


def _instant(value) -> datetime | None:
    """An offset-bearing ISO instant -> aware datetime; anything else is None."""
    if not isinstance(value, str):
        return None
    try:
        dt = datetime.fromisoformat(value.strip().replace("Z", "+00:00"))
    except ValueError:
        return None
    return dt if dt.tzinfo is not None else None


def _flag(value) -> float | None:
    """``citations_verifiable`` may be a boolean verdict; True counts as 1, False as 0."""
    if isinstance(value, bool):
        return 1.0 if value else 0.0
    return _num(value)


def _delta(control: dict, graph: dict, metric: str) -> float | None:
    a, b = _num(graph.get(metric)), _num(control.get(metric))
    if (a is None or b is None) and metric == "citations_verifiable":
        a, b = _flag(graph.get(metric)), _flag(control.get(metric))
    if a is None or b is None:
        return None
    return a - b


def compare(pairs: list[dict]) -> dict:
    """Compare plan-quality across paired arms and decide promotion eligibility.

    Returns per-pair differences, contamination flags, cost, and a promotion verdict
    with its reasons.  A verdict of ``PROMOTABLE`` requires a complete, uncontaminated
    five-case set in which the graph arm improves *proposal quality* -- an improvement
    that exists only in hard blocks is reported as ``block_only`` and is never
    promotable -- and in which nothing regressed (design §5: repeated errors decrease,
    citation accuracy and the blind score do not drop).
    """
    if not pairs:
        return {
            "status": "NO_SAMPLES",
            "promotable": False,
            "reasons": ["no_paired_data",
                        "no paired sample exists; effectiveness is not inferred"],
            "cases": [],
            "cost": {"control": 0.0, "graph": 0.0},
        }

    grouped, defects = _by_case(pairs)
    cases: list[dict] = []
    contaminated: list[dict] = []
    cost = {"control": 0.0, "graph": 0.0}

    for case in sorted(grouped):
        arms = grouped[case]
        problems = _contamination(case, arms)
        entry = {"case_id": case, "contaminated": bool(problems), "problems": problems,
                 "deltas": {}, "blocked": {}}
        if problems:
            contaminated.append({"case_id": case, "problems": problems})
        for arm in ARMS:
            spend = _num((arms.get(arm) or {}).get("cost"))
            if spend is not None:
                cost[arm] += spend
        if not problems:
            for metric in QUALITY_METRICS:
                delta = _delta(arms["control"], arms["graph"], metric)
                if delta is not None:
                    entry["deltas"][metric] = delta
            cblocked = _num(arms["control"].get("blocked"))
            gblocked = _num(arms["graph"].get("blocked"))
            if cblocked is not None and gblocked is not None:
                entry["blocked"] = {"control": cblocked, "graph": gblocked,
                                    "delta": gblocked - cblocked}
        cases.append(entry)

    reasons: list[str] = []
    if defects:
        reasons.append("structural_defects")
    if contaminated:
        reasons.append("contaminated_pairs")
    complete = [c for c in cases if not c["contaminated"]]
    if len(complete) < MIN_CASES:
        reasons.append(f"only_{len(complete)}_complete_pairs_of_{MIN_CASES}")

    # quality vs blocking: only the quality deltas may promote, and design §5 adds
    # the non-regression side: repeated errors must not increase, citation accuracy
    # and the blind score must not drop -- however the quality gain was earned.
    def _gain(c: dict) -> bool:
        return ((c["deltas"].get("blind_score") or 0) > 0
                or (c["deltas"].get("counterexample_recall") or 0) > 0)

    def _blocks_promotion(c: dict) -> list[str]:
        """Design §5's non-regression side, fail-closed on unmeasured values.

        Repeated errors must not increase, citation accuracy and the blind score must
        not drop -- and a value nobody measured cannot demonstrate that.  An unknown
        does not pass.
        """
        d = c["deltas"]
        out = []
        if d.get("errors") is None:
            out.append("errors_unmeasured")
        elif d["errors"] > 0:
            out.append("errors_increased")
        if d.get("citations_verifiable") is None:
            out.append("citations_unmeasured")
        elif d["citations_verifiable"] < 0:
            out.append("citations_dropped")
        if d.get("blind_score") is None:
            out.append("blind_score_unmeasured")
        elif d["blind_score"] < 0:
            out.append("blind_score_dropped")
        return out

    gained = [c for c in complete if _gain(c)]
    quality_improved = [c for c in gained if not _blocks_promotion(c)]
    blocked = [c for c in complete if _blocks_promotion(c)]
    if any(_gain(c) for c in blocked):
        reasons.append("quality_gain_with_regression")
    if any(not _gain(c) for c in blocked):
        reasons.append("pair_regression")
    block_only = bool(complete) and not gained and all(
        (c["blocked"].get("delta") or 0) < 0 for c in complete if c["blocked"])

    if block_only:
        reasons.append("block_only_no_quality_gain")
    elif complete and not gained:
        reasons.append("no_measured_quality_gain")

    promotable = not reasons and len(quality_improved) >= MIN_CASES

    return {
        "status": "PROMOTABLE" if promotable else "NOT_PROMOTABLE",
        "promotable": promotable,
        "reasons": reasons,
        "cases": cases,
        "contaminated": contaminated,
        "defects": defects,
        "cost": cost,
        "policy": ("an improvement that exists only in blocked-counts is not a quality "
                   "gain; promotion needs five complete, uncontaminated pairs with a "
                   "proposal-quality delta and no regression (errors, citations, blind; "
                   "an unmeasured value does not pass), and a second project must accept "
                   "the contract independently before it is generalised"),
    }


def main(argv=None) -> int:
    import argparse
    ap = argparse.ArgumentParser(prog="compare_decisions.py")
    ap.add_argument("pairs", help="the paired-case JSON file (a list)")
    args = ap.parse_args(argv)
    try:
        pairs = json.loads(Path(args.pairs).read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        print(f"[compare] unusable input: {exc}", file=sys.stderr)
        return 2
    try:
        result = compare(pairs)
    except CompareDenied as exc:
        print(f"[compare] REFUSED {exc.reason}: {exc.detail}", file=sys.stderr)
        return 3
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if result["promotable"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
