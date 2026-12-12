#!/usr/bin/env python3
"""Recompute every paired statistic of the wheel r37 legs from the raw CLI panels.

Design decisions (each one closes a review finding):

* **One t-distribution implementation.**  The published numbers come from
  `g3_panels.t_ppf` (the bisection solver that the frozen-gate panels were produced
  with).  scipy's exact quantile is computed as a *labelled cross-check* column, so a
  second implementation can confirm the numbers without the published values depending
  on two implementations at once.
* **Verdicts read from the frozen protocol, not from constants in this file.**  The
  threshold, the DNF value and the seed bands are parsed out of
  `r37_wheel_theta/P0-FREEZE.md`; if the expected text is not there the script aborts
  (fail-closed) instead of falling back to a default.
* **Every input is fingerprinted.**  The output JSON records the sha256 of each panel
  file, of this script and of the protocol document, so a reader can tell which bytes
  produced the numbers.
* **One panel per leg.**  Where the same candidate was evaluated twice in the gate pool
  (a determinism repeat), exactly one file is the primary evidence and the other is
  recorded as the repeat.

Usage: python3 g3_stats.py [--out JSON]
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import random
import re
import statistics as st
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from g3_panels import best_k, best_k_of, per_seed, pool_of, t_ppf  # noqa: E402  (frozen solver)

PROTOCOL = HERE / "P0-FREEZE.md"
PANELS = HERE / "g3-panels"

# leg name -> (candidate panel, reference panel, role, note)
LEGS = {
    "s-g2-frozen": ("leg-s-g2-frozen/candidate-e2_endpoint.json", "leg-s-g2-frozen/reference-bg_212.json",
                    "primary", "frozen gate leg: G2 candidate vs bg_212 baseline"),
    "s-g2-repeat": ("leg-s-g2-repeat/candidate-e2_endpoint.json", "leg-s-g2-frozen/reference-bg_212.json",
                    "repeat", "same candidate, independent CLI session (determinism repeat)"),
    "s-e0": ("leg-s-e0/candidate-e2_endpoint.json", "leg-s-e0/reference-e0_orig.json",
             "secondary", "second leg vs the ORIGINAL E0 (cross-code-generation reference)"),
    "s-e0r": ("leg-s-e0r/candidate-e2_endpoint.json", "leg-s-e0r/reference-e0_rebuild.json",
              "primary", "second leg vs the REBUILT E0 (same-code matched-step reference)"),
    "h-e0": ("leg-h-e0/candidate-e2_endpoint.json", "leg-h-e0/reference-e0_orig.json",
             "secondary", "G3 H pool vs the ORIGINAL E0"),
    "h-e0r": ("leg-h-e0r/candidate-e2_endpoint.json", "leg-h-e0r/reference-e0_rebuild.json",
               "primary", "G3 H pool vs the REBUILT E0 (same-code matched-step reference)"),
    "f-e0": ("leg-f-e0/candidate-e2_endpoint.json", "leg-f-e0/reference-e0_orig.json",
             "secondary", "G3 F pool vs the ORIGINAL E0"),
    "f-e0r": ("leg-f-e0r/candidate-e2_endpoint.json", "leg-f-e0r/reference-e0_rebuild.json",
              "primary", "G3 F pool vs the REBUILT E0 (same-code matched-step reference)"),
}

# A leg whose reference is the rebuilt E0 is the same-code control; the original-E0 legs
# are cross-code-generation corroboration.
SAME_CODE_REFERENCE = {"s-e0r", "h-e0r", "f-e0r"}
GATE_LEGS = {"s-g2-frozen"}


def sha256_file(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def read_frozen_criteria() -> dict:
    """Parse the frozen gate criteria out of the protocol document (fail-closed)."""
    text = PROTOCOL.read_text(encoding="utf-8")
    m_thr = re.search(r"Δ̄\s*≤\s*[-−]?0\.(\d+)", text)
    m_dnf = re.search(r"DNF\s*=\s*(\d+)\s*s", text)
    m_s = re.search(r"seeds\s*8-39", text)
    m_h = re.search(r"H\(128-191\)", text)
    m_f = re.search(r"F\(256-319\)", text)
    if not (m_thr and m_dnf and m_s and m_h and m_f):
        raise SystemExit(f"cannot read the frozen criteria from {PROTOCOL} (fail-closed)")
    return {
        "threshold_s": float("0." + m_thr.group(1)),
        "dnf_s": float(m_dnf.group(1)),
        "gate_seed_band": "8-39",
        "h_seed_band": "128-191",
        "f_seed_band": "256-319",
        "source": str(PROTOCOL.relative_to(HERE.parent)),
        "source_sha256": sha256_file(PROTOCOL),
        "verdict_rule": "G2: paired mean delta <= -threshold_s AND paired-t 95% CI upper < 0; "
                        "G3 H/F: direction gate mean delta < 0 with full DNF disclosure",
    }


def paired(cand: dict, base: dict, boot_seed: int = 20261212, draws: int = 10000) -> dict:
    """The published paired statistic (frozen solver: t_ppf from g3_panels)."""
    seeds = sorted(set(cand) & set(base))
    deltas = [cand[s] - base[s] for s in seeds]
    n = len(deltas)
    mean = st.mean(deltas)
    sd = st.stdev(deltas)
    se = sd / math.sqrt(n)
    tcrit = t_ppf(0.975, n - 1)
    rng = random.Random(boot_seed)
    boots = sorted(sum(deltas[rng.randrange(n)] for _ in range(n)) / n for _ in range(draws))
    return {
        "n": n,
        "mean_delta": mean,
        "sd": sd,
        "se": se,
        "t_crit": tcrit,
        "t95ci": [mean - tcrit * se, mean + tcrit * se],
        "boot95ci": [boots[int(0.025 * draws)], boots[min(draws - 1, int(0.975 * draws) - 1)]],
        "cand_faster": sum(1 for d in deltas if d < 0),
        "cand_slower": sum(1 for d in deltas if d > 0),
        "t95ci_scipy_crosscheck": scipy_crosscheck(deltas),
    }


def scipy_crosscheck(deltas: list[float]) -> dict | None:
    """Label second-implementation check; None when scipy is unavailable."""
    try:
        from scipy import stats as sps
    except Exception:
        return None
    n = len(deltas)
    mean = st.mean(deltas)
    se = st.stdev(deltas) / math.sqrt(n)
    t = float(sps.t.ppf(0.975, n - 1))
    return {"t_crit": t, "t95ci": [mean - t * se, mean + t * se],
            "abs_diff_vs_published": max(abs((mean - t * se) - (mean - t_ppf(0.975, n - 1) * se)),
                                        abs((mean + t * se) - (mean + t_ppf(0.975, n - 1) * se)))}


def load(rel: str) -> dict:
    d = json.loads((PANELS / rel).read_text())
    values, dnfs = per_seed(d)
    return values, dnfs, d


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(PANELS / "paired_stats.json"))
    args = ap.parse_args()
    crit = read_frozen_criteria()
    out = {
        "note": ("paired per-seed statistics recomputed from the raw official-CLI panel JSONs; "
                 "DNF counted at the frozen value; published t quantile = g3_panels.t_ppf "
                 "(bisection), scipy value reported as a labelled cross-check"),
        "frozen_criteria": crit,
        "script_sha256": sha256_file(Path(__file__).resolve()),
        "legs": {},
    }
    for name, (cand_rel, ref_rel, role, note) in LEGS.items():
        cand, cand_dnf, cand_panel = load(cand_rel)
        ref, ref_dnf, ref_panel = load(ref_rel)
        stats = paired(cand, ref)
        pool = pool_of(cand_panel)
        k = best_k_of(pool, len(cand))
        same_code = name in SAME_CODE_REFERENCE
        gate = name in GATE_LEGS
        stats.update({
            "role": role,
            "note": note,
            "pool": pool,
            "seed_range": [min(cand), max(cand)],
            "candidate_panel": f"{PANELS.name}/{cand_rel}",
            "reference_panel": f"{PANELS.name}/{ref_rel}",
            "panel_sha256": {
                "candidate": sha256_file(PANELS / cand_rel),
                "reference": sha256_file(PANELS / ref_rel),
            },
            "candidate_result": cand_panel.get("result"),
            "reference_result": ref_panel.get("result"),
            "candidate_best_k_mean": best_k(cand, k),
            "reference_best_k_mean": best_k(ref, k),
            "best_k_delta": best_k(cand, k) - best_k(ref, k),
            "dnf_candidate_seeds": cand_dnf,
            "dnf_reference_seeds": ref_dnf,
            "mean_delta_excluding_ref_dnf": (
                st.mean([cand[s] - ref[s] for s in sorted(set(cand) & set(ref)) if ref[s] != crit["dnf_s"]])
                if any(ref[s] == crit["dnf_s"] for s in set(cand) & set(ref)) else None),
            "same_code_reference": same_code,
        })
        if gate:
            stats["verdict"] = (
                "PASS" if (stats["mean_delta"] <= -crit["threshold_s"] and stats["t95ci"][1] < 0)
                else "FAIL")
        else:
            stats["verdict"] = ("PASS (direction gate)" if stats["mean_delta"] < 0
                                else "FAIL (direction gate)")
        out["legs"][name] = stats
        print(f"== {name} ({role}, pool {pool}) ==")
        print(f"   mean_delta={stats['mean_delta']:+.5f}  t95ci=[{stats['t95ci'][0]:+.4f}, {stats['t95ci'][1]:+.4f}]"
              f"  boot95ci=[{stats['boot95ci'][0]:+.4f}, {stats['boot95ci'][1]:+.4f}]"
              f"  faster={stats['cand_faster']}/{stats['n']}  verdict={stats['verdict']}")
    dest = Path(args.out)
    dest.write_text(json.dumps(out, indent=2) + "\n")
    print(f"wrote {dest}")


if __name__ == "__main__":
    main()
