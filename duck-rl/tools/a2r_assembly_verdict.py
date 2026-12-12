#!/usr/bin/env python
"""A2R assembly verdict: drive(r48) -> finish(A2R) vs the r48/r48 control assembly.

The arm's success criterion (DG-1, as amended by its 2026-12-12 addendum):
  the assembled strategy on the COMPARISON band (8-39, official "choose" band; the
  untouched confirmation band 2002-2385 stays reserved for a final one-shot) beats the
  SAME-STRUCTURE control (drive=r48 + finish=r48 as two move entries) by >= 20 ms, the
  paired bootstrap CI lower bound is >= -20 ms, the median of per-seed deltas improves
  (a best-half-only gain is a tail artifact), AND the finish dwell
  (median finish_t - 1.8 s) is shorter.
  Statistic note: DG-1 pre-registered "best-12" over its 24-seed chunks; the CLI's own
  headline on a 32-seed panel is the best half of 32 (the official-shaped analogue of
  best-12-of-24). The tool prints the CLI's own number, never a recomputed one.

Reads two official-CLI panel JSONs (one per assembly, same host, same seeds) and prints
the verdict. It never trusts a training-side metric.
"""
from __future__ import annotations

import json
import random
import statistics
import sys
from pathlib import Path


def load(path: str) -> tuple[dict, float]:
    """Return (per-seed rows, the CLI's own headline result).

    The headline must be the CLI's `result` (best half of the seeds; a DNF counts as
    30 s). Recomputing it from `finish_t` alone silently drops DNF seeds and would
    measure something else than the board.
    """
    d = json.loads(Path(path).read_text(encoding="utf-8-sig"))
    rows = d.get("seeds") or d.get("results") or []
    return {int(r["seed"]): r for r in rows if r.get("seed") is not None}, d.get("result")


def seed_metric(row: dict) -> float | None:
    """Per-seed score in the CLI's own units (DNF = 30 s)."""
    val = row.get("result")
    return float(val) if isinstance(val, (int, float)) else None


def dwell(rows: dict, entry: float = 1.8) -> tuple[float, int]:
    ts = [r["finish_t"] for r in rows.values() if r.get("finish_t") is not None]
    return (statistics.median(ts) - entry if ts else float("nan")), len(ts)


def paired_ci(cand: dict, ctrl: dict, n_boot: int = 20000, seed: int = 1204) -> tuple[float, float, float, int]:
    """Paired per-seed difference on the CLI's own per-seed score, bootstrap over seeds."""
    common = sorted(set(cand) & set(ctrl))
    diffs = []
    for s in common:
        ca, cb = seed_metric(cand[s]), seed_metric(ctrl[s])
        if ca is None or cb is None:
            continue
        diffs.append(ca - cb)
    if not diffs:
        return float("nan"), float("nan"), float("nan"), 0
    rnd = random.Random(seed)
    boots = []
    for _ in range(n_boot):
        sample = [diffs[rnd.randrange(len(diffs))] for _ in diffs]
        boots.append(sum(sample) / len(sample))
    boots.sort()
    lo = boots[int(0.025 * n_boot)]
    hi = boots[int(0.975 * n_boot) - 1]
    return sum(diffs) / len(diffs), lo, hi, len(diffs)


def rank_comparison(cand: dict, ctrl: dict) -> tuple[int, int, list[float]]:
    """Paired per-rank comparison over ALL ranks (DG-1: best-12 alone cannot decide an arm).

    Returns (ranks where the candidate is faster, ranks compared, per-rank deltas in ms).
    Rank i compares the candidate's i-th best score with the control's i-th best score.
    """
    a = sorted(v for v in (seed_metric(r) for r in cand.values()) if v is not None)
    b = sorted(v for v in (seed_metric(r) for r in ctrl.values()) if v is not None)
    n = min(len(a), len(b))
    deltas = [(a[i] - b[i]) * 1000 for i in range(n)]
    wins = sum(1 for d in deltas if d < 0)
    return wins, n, deltas


def median_shift(cand: dict, ctrl: dict) -> tuple[float, int]:
    """Median of per-seed deltas: the distribution-shift estimate DG-1 requires."""
    common = sorted(set(cand) & set(ctrl))
    diffs = []
    for s in common:
        ca, cb = seed_metric(cand[s]), seed_metric(ctrl[s])
        if ca is None or cb is None:
            continue
        diffs.append(ca - cb)
    if not diffs:
        return float("nan"), 0
    return statistics.median(diffs) * 1000, len(diffs)


def main() -> None:
    if len(sys.argv) < 3:
        print("usage: a2r_assembly_verdict.py <candidate.json> <control.json> [label]")
        raise SystemExit(2)
    cand, cand_result = load(sys.argv[1])
    ctrl, ctrl_result = load(sys.argv[2])
    for name, value in (("candidate", cand_result), ("control", ctrl_result)):
        if not isinstance(value, (int, float)) or isinstance(value, bool):
            raise SystemExit(f"{name} panel JSON has no numeric 'result' headline "
                             f"(got {value!r}); the CLI JSON looks incomplete")
    for name, rows in (("candidate", cand), ("control", ctrl)):
        if not rows:
            raise SystemExit(f"{name} panel JSON has no seed rows; a truncated or empty panel "
                             f"cannot be scored (the CLI always writes one row per seed)")
    # The two panels must be the same seeds. Intersecting them silently would compare two
    # different populations while the headline gain came from each panel's own best half.
    cand_seeds, ctrl_seeds = set(cand), set(ctrl)
    if cand_seeds != ctrl_seeds:
        only_c = sorted(cand_seeds - ctrl_seeds)
        only_k = sorted(ctrl_seeds - cand_seeds)
        raise SystemExit(
            "candidate and control panels cover different seeds, so their headline 'best half' "
            f"numbers come from different populations and cannot be paired. "
            f"only in candidate: {only_c[:8]}{'...' if len(only_c) > 8 else ''} "
            f"(n={len(only_c)}); only in control: {only_k[:8]}{'...' if len(only_k) > 8 else ''} "
            f"(n={len(only_k)}). Re-run both arms on the same seed band.")
    label = sys.argv[3] if len(sys.argv) > 3 else "A2R"
    mean_d, lo, hi, n = paired_ci(cand, ctrl)
    dc, n_dc = dwell(cand)
    dctrl, n_dctrl = dwell(ctrl)
    wins, n_ranks, rank_deltas = rank_comparison(cand, ctrl)
    shift_ms, n_shift = median_shift(cand, ctrl)
    gain_ms = (ctrl_result - cand_result) * 1000
    print(f"[{label}] CLI result (best half of {len(cand)}): candidate {cand_result:.4f} s | "
          f"control {ctrl_result:.4f} s | gain {gain_ms:+.1f} ms")
    print(f"[{label}] paired per-seed score diff (cand-ctrl) {mean_d*1000:+.1f} ms, bootstrap 95% CI "
          f"[{lo*1000:+.1f}, {hi*1000:+.1f}] ms (n={n} paired seeds); on the GAIN scale (ctrl-cand) "
          f"the CI is [{-hi*1000:+.1f}, {-lo*1000:+.1f}] ms")
    print(f"[{label}] per-rank comparison: candidate faster on {wins}/{n_ranks} ranks; "
          f"median rank delta {statistics.median(rank_deltas):+.1f} ms")
    print(f"[{label}] median of per-seed deltas (shift estimate): {shift_ms:+.1f} ms (n={n_shift})")
    print(f"[{label}] finish dwell (median finish_t - 1.8 s): candidate {dc:.3f} s (n={n_dc}) | "
          f"control {dctrl:.3f} s (n={n_dctrl}) | change {(dctrl-dc)*1000:+.1f} ms")
    falls_c = sum(1 for r in cand.values() if r.get("falls"))
    falls_k = sum(1 for r in ctrl.values() if r.get("falls"))
    fin_c = sum(1 for r in cand.values() if r.get("finished"))
    fin_k = sum(1 for r in ctrl.values() if r.get("finished"))
    print(f"[{label}] falls {falls_c} vs {falls_k} | finished {fin_c} vs {fin_k}")
    # DG-1 acceptance: gain >= 20 ms, CI lower bound >= -20 ms, dwell shorter, AND the gain must
    # not be a tail-only artifact (the per-seed median shift must also improve).
    ok_gain = gain_ms >= 20.0
    # DG-1: "paired CI lower bound >= -20 ms" is stated on the GAIN scale (positive = candidate
    # faster). Our per-seed diffs are cand-ctrl, so the gain-scale CI is [-hi, -lo] and its lower
    # bound is -hi. Checking `lo` here tested the OPTIMISTIC end of the candidate-minus-control
    # diff, which a genuine 24 ms improvement failed (lo = -24 < -20) and only a tail artifact
    # could pass.
    ok_ci = -hi * 1000 >= -20.0
    ok_dwell = dctrl - dc > 0
    ok_shift = shift_ms < 0
    if ok_gain and not ok_shift:
        print(f"[{label}] SHAPE ARTIFACT WARNING (DG-1): the best-half gain is >= 20 ms but the median of "
              f"per-seed deltas is {shift_ms:+.1f} ms (not a distribution-wide shift) -> the gain is a tail "
              f"artifact, not progress.")
    print(f"[{label}] VERDICT: gain>=20ms {ok_gain} | CI lower>=-20ms {ok_ci} | dwell shorter {ok_dwell} "
          f"| median shift improves {ok_shift} "
          f"=> {'PASS' if (ok_gain and ok_ci and ok_dwell and ok_shift) else 'NOT CONFIRMED'}")


if __name__ == "__main__":
    main()
