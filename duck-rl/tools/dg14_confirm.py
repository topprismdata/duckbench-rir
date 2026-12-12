#!/usr/bin/env python3
"""DG-14 confirmation: ONE precommitted finalist, ONE read, on a FRESH untouched seed band.

The protocol amendments (GPT review rounds 1 and 2, kept verbatim in
`kb/external/gpt-dg14-review-r1.raw.md` and `kb/external/gpt-dg14-review-r2.raw.md`) require:

* G07 - the confirmation endpoint must be the **objective-aligned** one: the mean paired
  per-panel difference in the official-shaped statistic (each panel = mean of its best 12 of 24
  seeds), with a bootstrap CI over the 16 panels (panels kept intact) whose **upper bound is
  below zero**. The per-seed median is only a secondary endpoint; the panel win count is a
  robustness diagnostic; falls / clean finishes / DNF are hard feasibility gates.
* G08 - **exactly one precommitted finalist**, confirmed exactly once. This tool writes a frozen
  contract before it measures anything, and a lock file makes a second confirmation of the same
  candidate impossible.
* R2/Q3 - the confirmation band must be **fresh and untouched**. The historical band 472-855 has
  been read 22 times (the arms' checkpoints, and each arm's best checkpoint was chosen on it),
  so it is demoted to "descriptive comparison only". The default confirmation band here is
  **2000-2383** (384 seeds, 16 panels of 24) - outside the union of every seed this campaign has
  touched: the practice seeds 0-7, the in-loop eval bands 8-39 and 100-123, the historical eval
  pool 72-871 (which contains the 472-855 confirmation band and the 856-871 reserved band), and
  the 256 training-bank seeds 1000-1255. That union and the selection rule are written into the
  frozen contract, so the claim "this band was untouched" is auditable, not asserted.
* R2/Q4 - a negative result is **protocol-scoped**: it says that this finite-budget search
  procedure did not find a qualifying policy; it does NOT refute the intervention family, and it
  is not automatically "not evaluable".

Usage (on the box, where the CLI and the policies live):

  dg14_confirm.py --baseline-dir DIR --candidate-dir DIR --cli main.js --band 2000-2383 \
      --contract-out contract.json --out confirm.json
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

import numpy as np

DNF_SECONDS = 30.0
BASE_FILES = ("strategy.json", "program.json", "policy.mlp.json")
BOOTSTRAP_RESAMPLES = 10000
BOOTSTRAP_SEED = 20261212
PANEL_SIZE = 24
BEST_OF = 12

# Every seed this campaign has already touched. The confirmation band must lie outside it.
# 0-63     the practice seeds 0-7, the in-loop TS eval band 8-39 and the DG-14 dev band 32-63
#          (GPT R3 Q3-A: the dev band seeds 40-63 were missing from the first union)
# 72-871   the historical eval pool (contains the 472-855 confirmation band, read 22 times, and
#          the 856-871 reserved band, partly used)
# 1000-1255 the 256 training-bank seeds (duck-rl/banks/a2drv-r48-bank.json)
USED_SEED_RANGES = ((0, 63), (72, 871), (1000, 1255))
# Seeds we have already simulated for a control and therefore burned (GPT R3 Q3-C): the 2000-2001
# probe that checked the CLI accepts high seed indices.
ALREADY_SIMULATED = (2000, 2001)
# The band: the contiguous 384-seed block immediately above the highest seed this campaign has
# simulated - i.e. above max(used union, already simulated) - so the rule is reproducible and
# outcome-independent (GPT R3 Q3-B: the previous wording did not reproduce this band).
FRESH_BAND = "2002-2385"


def sha256_file(path: Path) -> str:
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def expected_seeds(band: str) -> list:
    lo, _, hi = band.partition("-")
    a = int(lo)
    b = int(hi or lo)
    return list(range(a, b + 1))


def used_seed_union(ranges=USED_SEED_RANGES) -> set:
    """Every seed the campaign has already touched (practice, in-loop eval, historical pool, banks)."""
    out = set()
    for a, b in ranges:
        out.update(range(a, b + 1))
    return out


def band_is_fresh(seeds: list, ranges=USED_SEED_RANGES) -> tuple[bool, list]:
    """(is the band outside every used or already-simulated seed?, the colliding seeds)."""
    used = used_seed_union(ranges)
    used.update(range(ALREADY_SIMULATED[0], ALREADY_SIMULATED[1] + 1))
    hits = sorted(set(seeds) & used)
    return (not hits), hits


def panels_of(seeds: list, panel_size: int = PANEL_SIZE) -> list:
    """The frozen partition into fixed panels (consecutive seeds, panel_size each)."""
    return [seeds[i:i + panel_size] for i in range(0, len(seeds), panel_size)]


def _parse_cli_json(raw: bytes) -> dict:
    text = raw.decode("utf-8-sig", "replace").strip()
    start = text.find("{")
    if start < 0:
        raise ValueError("no JSON object in CLI output")
    return json.loads(text[start:])


def run_panel(cli: str, policy_dir: Path, seeds: list, timeout: int = 120) -> dict:
    """One official-shaped panel: `simulate sprint strategy.json --seeds a-b --brief --json`."""
    lo, hi = seeds[0], seeds[-1]
    cmd = ["node", str(cli), "simulate", "sprint", "strategy.json",
           "--seeds", "%d-%d" % (lo, hi), "--brief", "--json"]
    proc = subprocess.run(cmd, cwd=str(policy_dir), capture_output=True, timeout=timeout)
    if proc.returncode != 0:
        raise RuntimeError("CLI rc=%d: %s" % (proc.returncode, proc.stderr.decode("utf-8", "replace")[:300]))
    payload = _parse_cli_json(proc.stdout)
    if not payload.get("valid"):
        raise RuntimeError("CLI invalid run: %s" % str(payload.get("errors"))[:200])
    rows = {}
    for r in payload.get("seeds") or []:
        rows[int(r["seed"])] = {"t": float(r["result"]),
                                "finished": bool(r.get("finished", True)),
                                "falls": int(r.get("falls", 0) or 0)}
    want = set(seeds)
    if set(rows) != want:
        raise RuntimeError("seed set mismatch: got %d of %d seeds" % (len(rows), len(want)))
    return rows


def panel_statistic(rows: dict) -> dict:
    """The official shape: mean of the best 12 of 24 (a run that never finishes counts as 30 s)."""
    times = np.sort(np.array([r["t"] if r["finished"] else DNF_SECONDS for r in rows.values()], float))
    best = float(times[:BEST_OF].mean())
    falls = int(sum(r["falls"] for r in rows.values()))
    seeds_with_fall = int(sum(1 for r in rows.values() if r["falls"] > 0))
    unfinished = int(sum(1 for r in rows.values() if not r["finished"]))
    clean = int(sum(1 for r in rows.values() if r["finished"] and r["falls"] == 0))
    return {"board": best, "falls_total": falls, "seeds_with_fall": seeds_with_fall,
            "unfinished": unfinished, "clean_finishes": clean, "worst": float(times[-1])}


def bootstrap_ci(deltas: np.ndarray, resamples: int = BOOTSTRAP_RESAMPLES,
                 seed: int = BOOTSTRAP_SEED) -> tuple[float, float]:
    """Paired panel bootstrap: the panels are resampled as whole units."""
    rng = np.random.default_rng(seed)
    n = len(deltas)
    means = [rng.choice(deltas, n, replace=True).mean() for _ in range(resamples)]
    lo, hi = np.percentile(means, [2.5, 97.5])
    return float(lo), float(hi)


def verdict_from(primary_ci: tuple[float, float], stability_ok: bool, direction_reversed: bool) -> str:
    """R1's taxonomy, as fixed by the review."""
    lo, hi = primary_ci
    if not stability_ok:
        return "CONFIRM_STABILITY_FAIL"
    if direction_reversed:
        return "CONFIRM_DIRECTION_REVERSED"
    if hi < 0:
        return "CONFIRMED_GAIN"
    if lo > 0:
        return "CONFIRMED_DIRECTION_REVERSED"
    return "NOT_EVALUABLE"


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="DG-14 confirmation of one finalist on a fresh band")
    ap.add_argument("--baseline-dir", required=True)
    ap.add_argument("--candidate-dir", required=True)
    ap.add_argument("--cli", required=True)
    ap.add_argument("--band", default=FRESH_BAND,
                    help="fresh, never-used confirmation band (472-855 is historical: descriptive only)")
    ap.add_argument("--panel-size", type=int, default=PANEL_SIZE)
    ap.add_argument("--contract-out", required=True, help="the frozen contract, written BEFORE any read")
    ap.add_argument("--lock-dir", default=None, help="where the one-shot lock lives (default: next to the contract)")
    ap.add_argument("--out", required=True)
    ap.add_argument("--timeout", type=int, default=120)
    args = ap.parse_args(argv)

    base_dir = Path(args.baseline_dir)
    cand_dir = Path(args.candidate_dir)
    contract_path = Path(args.contract_out)
    lock_dir = Path(args.lock_dir) if args.lock_dir else contract_path.parent
    lock_dir.mkdir(parents=True, exist_ok=True)

    baseline_hash = sha256_file(base_dir / "policy.mlp.bin")
    candidate_hash = sha256_file(cand_dir / "policy.mlp.bin")

    # G08: one finalist, one read. The lock is keyed by the candidate's own bytes.
    lock = lock_dir / ("confirmed_%s.lock" % candidate_hash[:12])
    if lock.exists():
        print("REFUSING: candidate %s was already confirmed once (lock %s)" % (candidate_hash[:12], lock))
        return 4

    seeds = expected_seeds(args.band)
    fresh, hits = band_is_fresh(seeds)
    if not fresh:
        print("REFUSING: the band %s touches %d seed(s) this campaign has already used "
              "(first collisions: %s). Pick a band outside the used-seed union." % (args.band, len(hits), hits[:8]))
        return 4
    panel_list = panels_of(seeds, args.panel_size)
    if len(panel_list) * args.panel_size != len(seeds) or len(seeds) != 384:
        print("REFUSING: the confirmation band must be exactly 384 seeds = 16 panels of 24 "
              "(got %d seeds in %d panels)" % (len(seeds), len(panel_list)))
        return 4

    contract = {
        "kind": "dg14-confirmation-contract",
        "frozen_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "baseline_policy_sha256": baseline_hash,
        "candidate_policy_sha256": candidate_hash,
        "band": args.band,
        "seed_list": seeds,
        "panels": [[s[0], s[-1]] for s in panel_list],
        "n_panels": len(panel_list),
        "estimand": "mean over panels of (candidate best-12-of-24 - baseline best-12-of-24)",
        "primary_endpoint": "mean paired per-panel difference; promotion requires the bootstrap CI upper bound < 0",
        "secondary_endpoint": "median paired per-seed difference",
        "diagnostics": ["panels improved", "worst seed"],
        "hard_gates": ["falls_total <= baseline", "seeds_with_fall <= baseline",
                       "unfinished <= baseline", "clean_finishes >= baseline"],
        "ci_procedure": {"method": "paired panel bootstrap, panels kept intact",
                         "resamples": BOOTSTRAP_RESAMPLES, "rng_seed": BOOTSTRAP_SEED,
                         "interval": [2.5, 97.5]},
        "note": "G08: exactly one precommitted finalist, read exactly once. R2/Q3: the band must be "
                "fresh; 472-855 was read 22 times and is historical (descriptive comparison only).",
        "used_seed_union": {"ranges": [list(r) for r in USED_SEED_RANGES],
                            "n_seeds": len(used_seed_union()),
                            "already_simulated": list(ALREADY_SIMULATED),
                            "sources": ["practice seeds 0-7, the in-loop TS eval band 8-39 and the DG-14 "
                                        "dev band 32-63 (GPT R3 Q3-A)",
                                        "historical eval pool 72-871 (contains the 472-855 confirmation "
                                        "band, read 22 times, and the partly used 856-871 reserved band)",
                                        "256 training-bank seeds 1000-1255 "
                                        "(duck-rl/banks/a2drv-r48-bank.json)",
                                        "seeds 2000-2001, simulated once as a CLI seed-index control"]},
        "band_selection_rule": "the confirmation band is the contiguous 384-seed block immediately "
                               "above the highest seed this campaign has simulated (max of the used "
                               "union and the already-simulated control seeds) - i.e. 2002-2385. The "
                               "rule is outcome-independent and reproducible from the union; the band "
                               "was frozen before any outcome on the band was examined (GPT R3 Q3-B/C).",
        "band_is_fresh": True,
        "seed_provenance": "the CLI maps an integer seed to an initialisation draw; the band was probed "
                           "once (seeds 2000-2001: valid, 2/2 finished) to confirm the CLI accepts seed "
                           "indices above the used range, and those two seeds are therefore excluded "
                           "from the band and recorded as already simulated.",
        "equivalence_margin_s": 0.010,
        "equivalence_note": "if a comparability control against the historical band 472-855 is run, the "
                            "equivalence margin is pre-declared at 10 ms and is fixed BEFORE any "
                            "diagnostic outcome is examined; no equivalence to the historical band is "
                            "claimed without it (GPT R3 Q3-C).",
    }
    contract_path.write_text(json.dumps(contract, indent=1) + "\n", encoding="utf-8")
    print("contract frozen: %s" % contract_path)
    print("  candidate %s  baseline %s  band %s (%d panels)"
          % (candidate_hash[:12], baseline_hash[:12], args.band, len(panel_list)))

    per_panel = []
    base_rows_all, cand_rows_all = {}, {}
    for j, panel in enumerate(panel_list):
        try:
            b = run_panel(args.cli, base_dir, panel, timeout=args.timeout)
            c = run_panel(args.cli, cand_dir, panel, timeout=args.timeout)
        except Exception as exc:
            # A failed panel aborts the confirmation: the band is read ONCE, so a partial read
            # must not be resumable as if it were a clean run.
            print("ABORTED at panel %d (seeds %d-%d): %s" % (j, panel[0], panel[-1], exc))
            print("the contract stays frozen; the band has been partially read - a fresh band is "
                  "required for the next attempt")
            return 5
        base_rows_all.update(b)
        cand_rows_all.update(c)
        sb = panel_statistic(b)
        sc = panel_statistic(c)
        per_panel.append({"panel": j, "seeds": [panel[0], panel[-1]],
                          "baseline": sb, "candidate": sc, "delta": sc["board"] - sb["board"]})
        print("panel %2d seeds %d-%d  base %.4f  cand %.4f  delta %+7.1f ms"
              % (j, panel[0], panel[-1], sb["board"], sc["board"], (sc["board"] - sb["board"]) * 1000),
              flush=True)

    deltas = np.array([p["delta"] for p in per_panel])
    lo, hi = bootstrap_ci(deltas)
    seed_deltas = np.array([cand_rows_all[s]["t"] - base_rows_all[s]["t"] for s in sorted(base_rows_all)])
    stability = {
        "falls_total": (sum(p["candidate"]["falls_total"] for p in per_panel),
                        sum(p["baseline"]["falls_total"] for p in per_panel)),
        "seeds_with_fall": (sum(p["candidate"]["seeds_with_fall"] for p in per_panel),
                            sum(p["baseline"]["seeds_with_fall"] for p in per_panel)),
        "unfinished": (sum(p["candidate"]["unfinished"] for p in per_panel),
                       sum(p["baseline"]["unfinished"] for p in per_panel)),
        "clean_finishes": (sum(p["candidate"]["clean_finishes"] for p in per_panel),
                           sum(p["baseline"]["clean_finishes"] for p in per_panel)),
    }
    stability_ok = (stability["falls_total"][0] <= stability["falls_total"][1]
                    and stability["seeds_with_fall"][0] <= stability["seeds_with_fall"][1]
                    and stability["unfinished"][0] <= stability["unfinished"][1]
                    and stability["clean_finishes"][0] >= stability["clean_finishes"][1])
    direction_reversed = bool(hi > 0 and lo > 0)
    verdict = verdict_from((lo, hi), stability_ok, direction_reversed)

    result = {
        "kind": "dg14-confirmation-result",
        "verdict": verdict,
        "primary": {"mean_panel_delta_ms": float(deltas.mean() * 1000),
                    "median_panel_delta_ms": float(np.median(deltas) * 1000),
                    "ci_ms": [lo * 1000, hi * 1000],
                    "promotion_rule": "CI upper bound < 0"},
        "secondary": {"median_paired_per_seed_delta_ms": float(np.median(seed_deltas) * 1000),
                      "seeds_faster": int((seed_deltas < 0).sum()), "n_seeds": int(len(seed_deltas))},
        "diagnostics": {"panels_improved": int((deltas < 0).sum()), "n_panels": len(deltas)},
        "stability": {k: {"candidate": v[0], "baseline": v[1]} for k, v in stability.items()},
        "stability_ok": stability_ok,
        "band": args.band,
        "candidate_policy_sha256": candidate_hash,
        "baseline_policy_sha256": baseline_hash,
        "per_panel": per_panel,
        "at": time.time(),
    }
    Path(args.out).write_text(json.dumps(result, indent=1) + "\n", encoding="utf-8")
    lock.write_text(json.dumps({"candidate": candidate_hash, "band": args.band,
                                "at": time.time()}) + "\n", encoding="utf-8")
    print("VERDICT %s" % verdict)
    print("  primary mean panel delta %+.1f ms  CI [%+.1f, %+.1f] ms"
          % (deltas.mean() * 1000, lo * 1000, hi * 1000))
    print("  secondary median per-seed %+.1f ms  (%d/%d seeds faster)"
          % (np.median(seed_deltas) * 1000, int((seed_deltas < 0).sum()), len(seed_deltas)))
    print("  panels improved %d/%d  stability_ok=%s" % (int((deltas < 0).sum()), len(deltas), stability_ok))
    return 0


if __name__ == "__main__":
    sys.exit(main())
