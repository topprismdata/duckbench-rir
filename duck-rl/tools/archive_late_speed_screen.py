#!/usr/bin/env python
"""DG-6 ARCHIVE-QD (docs/decisions/2026-12-11-sprint-post-A3-gates.md).

Mine the policies this machine has ALREADY exported for one that does not decelerate after 1.8 s.
Motivation, measured this session: the archived trace of our submitted r48 (single-node `run`, no
handoff at all) slows over 1.8 -> line (root vx 2.50 -> 2.45 m/s) while the leader's rises
(2.70 -> 2.78). So "the finish node decelerates" is intrinsic gait behaviour, not a splice cost.
K60 counted ~229 export dirs holding `policy.mlp.json` across the whole Sprint chain — that archive
is an unexploited population, and screening it costs zero training minutes.

Two outcomes matter, and both are informative (this is the cheap half of E12's Plan D):
  * some policy holds/gains speed late            -> the gait exists in the explored family; the
                                                    blocker is reward / credit assignment (DG-5, A2R)
  * every policy decelerates late, all doses      -> K68's basin claim upgrades from "this policy's
                                                    neighbourhood" to "the explored family is latched";
                                                    only a different donor can move it

Caveat recorded on purpose: m0_replay runs the PYTHON env, which drifts from the TS sim after a few
seconds (skill: only `duckbench simulate` predicts the server). Rankings here are DIAGNOSTIC; any
candidate worth pursuing gets re-scored in the official TS sim before it is believed.

Usage (after the training lock releases — it refuses otherwise):
    duck-rl/.venv/bin/python duck-rl/tools/archive_late_speed_screen.py [--seeds 8-23] [--limit N]
"""
from __future__ import annotations

import argparse
import glob
import json
import math
import os
import statistics as st
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
KIT = HERE.parent                       # duck-rl/
REPO = KIT.parent
ZONES = ("start", "accel", "cruise", "finish")


def locks_present() -> list[str]:
    d = Path(os.environ.get("OMP_LOCK_DIR") or (Path.home() / ".omp" / "run-locks"))
    return sorted(str(p) for p in d.glob("*.json")) if d.is_dir() else []


def find_policies() -> list[Path]:
    """Every exported move on this box: submissions/, home/runs/ exports, plus loose archives.
    Deduplicated by the .mlp.bin hash so a re-export of the same weights is not counted twice."""
    pats = [str(KIT / "submissions" / "*" / "policy.mlp.json"),
            str(KIT / "submissions" / "*" / "*.mlp.json"),
            str(KIT / "home" / "**" / "policy.mlp.json"),
            str(REPO / "r*/**/policy.mlp.json"),
            str(REPO / "r*/*/*.mlp.json")]
    seen: dict[str, Path] = {}
    for pat in pats:
        for f in glob.glob(pat, recursive=True):
            f = Path(f)
            if not f.exists() or f.stat().st_size < 200:
                continue
            if "base-" in f.name or "warm" in f.name:      # BASE_STRATEGY copies of moves we also have directly
                continue
            binf = f.with_suffix("").with_suffix(".bin")    # policy.mlp.json -> policy.mlp.bin
            if binf.exists():
                s = binf.stat()
                key = f"{s.st_size}-{int(s.st_mtime)}"       # size+mtime dedupes the re-exports of one run
            else:
                key = str(f)
            seen.setdefault(key, f)
    return sorted(seen.values(), key=lambda p: str(p))


def one(policy: Path, seeds: str) -> dict | None:
    """Run m0_replay for a single policy and pull the per-zone speeds out of its JSON."""
    out = KIT / "home" / "archive-screen" / f"{policy.parent.name}-{policy.stem}.json"
    cached = out.exists() and out.stat().st_size > 1000
    out.parent.mkdir(parents=True, exist_ok=True)
    cmd = [str(KIT / ".venv" / "bin" / "python"), str(HERE / "m0_replay.py"),
           "--submission", str(policy.parent), "--config", "configs/sprint/sn_chain.py",
           "--seeds", seeds, "--json", str(out)]
    if not cached:                                    # resume-safe: a finished policy is never redone
        try:
            r = subprocess.run(cmd, cwd=KIT, capture_output=True, text=True, timeout=180)
        except subprocess.TimeoutExpired:
            return {"policy": str(policy), "err": "timeout"}
        if not out.exists():
            return {"policy": str(policy), "err": (r.stderr or r.stdout).strip().splitlines()[-1][:160] if (r.stderr or r.stdout) else "no json"}
    d = json.loads(out.read_text())
    eps = [e for e in d["episodes"] if e["splits"].get("finish", {}).get("zone_s")]
    if not eps:
        return {"policy": str(policy), "err": "no finished episodes"}

    def zone_mean(z, key="vx"):
        v = [e["speeds"].get(z, {}).get(key) if isinstance(e["speeds"].get(z), dict) else e["speeds"].get(z) for e in eps]
        v = [x for x in v if isinstance(x, (int, float)) and not math.isnan(x)]
        return st.mean(v) if v else float("nan")

    vx = {z: zone_mean(z) for z in ZONES}
    tot = [e["splits"]["total"]["t_at"] if "total" in e["splits"] else e["splits"]["finish"]["t_at"] for e in eps]
    return {"policy": str(policy), "n_finished": len(eps), "vx": {k: round(v, 4) for k, v in vx.items()},
            "late_delta": round(vx["finish"] - vx["cruise"], 4) if not math.isnan(vx["finish"]) else None,
            "total_t": round(st.mean([t for t in tot if t]), 4)}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--seeds", default="8-23", help="16 seeds keeps the whole sweep ~10 min (m0_replay: ~4 s/32)")
    ap.add_argument("--limit", type=int, default=0, help="screen only the first N (0 = all)")
    ap.add_argument("--force", action="store_true", help="run even if a training lock exists")
    a = ap.parse_args()
    lk = locks_present()
    if lk and not a.force:
        print("refusing: training lock present (the run beside it would be starved):\n  " + "\n  ".join(lk), file=sys.stderr)
        return 3
    pol = find_policies()
    print(f"{len(pol)} distinct exported policies under submissions/ + home/runs/ + r*/")
    if a.limit:
        pol = pol[: a.limit]
    rows, errs = [], []
    for i, p in enumerate(pol, 1):
        r = one(p, a.seeds)
        if r is None or "err" in (r or {}):
            errs.append((str(p), (r or {}).get("err")))
        else:
            rows.append(r)
        if i % 20 == 0:
            print(f"  {i}/{len(pol)} screened, {len(rows)} usable", flush=True)
    rows.sort(key=lambda r: -(r["late_delta"] if r["late_delta"] is not None else -9))
    print("\nlate_delta = vx(finish zone 3.5->bar) - vx(cruise 2->3.5)   [+ = still accelerating to the line]")
    print(f"{'policy':<58}{'n':>3}{'cruise':>8}{'finish':>8}{'late':>8}{'total_t':>9}")
    for r in rows[:25]:
        v = r["vx"]
        print(f"{r['policy'].replace(str(REPO) + '/', ''):<58}{r['n_finished']:>3}"
              f"{v['cruise']:>8.3f}{v['finish']:>8.3f}{(r['late_delta'] or 0):>8.3f}{r['total_t']:>9.3f}")
    keep = [r for r in rows if (r["late_delta"] or -9) >= 0.0]
    fast = [r for r in rows if not math.isnan(r["vx"]["finish"]) and r["vx"]["finish"] >= 2.7]
    print(f"\nholding or gaining speed late: {len(keep)}/{len(rows)}   finish-zone vx >= 2.7 m/s: {len(fast)}")
    if errs:
        print(f"unscored: {len(errs)} (first: {errs[0]})")
    (KIT / "home" / "archive-screen" / "summary.json").write_text(
        json.dumps({"seeds": a.seeds, "rows": rows, "errors": errs}, indent=1))
    print("-> duck-rl/home/archive-screen/summary.json")
    print("re-score anything interesting in the TS sim (`duckbench simulate sprint <strategy> --seeds 8-39 --json`)"
          " before believing it: this ran the Python env.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
