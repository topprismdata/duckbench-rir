#!/usr/bin/env python3
"""E2 SELECTION driver: shortlist + reference on SELECTION 5064-5127.

Per strategy: stand-still simulate (traj → metrics), house:easy/medium/hard eval_ts, feed038 sparring eval_ts (non-self).
Zero training, isolated /tmp/egg-e2-runs, DUCKBENCH_NO_UPLOAD=1.
"""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
KIT = ROOT / "duck-rl"
EXP = ROOT / "experiments" / "egg-run-e0-e2-2026-12-24"
E2 = EXP / "E2"
SEEDS = "5064-5127"
STAND = EXP / "opponents" / "stand-still.json"
REF_DIR = ROOT / "experiments" / "egg-run-2026-12-24" / "candidates" / "feed038"
PY = KIT / ".venv" / "bin" / "python"
NODE = "/Users/guohongbin/.local/bin/node"
CLI = "/Users/guohongbin/1-Projects/duckbench-rir/sources/dbcli/node_modules/duckbench/dist/main.js"
ENV = dict(os.environ, DUCKBENCH_HOME="/tmp/egg-e2-runs/home", DUCKBENCH_RUNS_DIR="/tmp/egg-e2-runs/runs",
           DUCKBENCH_NO_UPLOAD="1")


def run(cmd, timeout=1200):
    t0 = time.time()
    r = subprocess.run(cmd, cwd=str(KIT), env=ENV, capture_output=True, text=True, timeout=timeout)
    return r, time.time() - t0


def one_strategy(name: str, sub_dir: Path, is_ref: bool, log: dict) -> bool:
    rec = log["strategies"].setdefault(name, {})
    runs_root = Path("/tmp/egg-e2-runs/runs")
    # 1 stand-still simulate
    r, dt = run([NODE, CLI, "simulate", "egg-run", str(sub_dir / "submission.json"), "--seeds", SEEDS,
                 "--opponent", str(STAND)])
    rec["stand"] = {"rc": r.returncode, "wall_s": round(dt, 2), "tail": (r.stdout + r.stderr).strip().splitlines()[-3:]}
    if r.returncode != 0:
        print("FAIL stand", name, r.stdout[-600:], r.stderr[-600:], flush=True)
        return False
    rd = sorted(runs_root.iterdir())[-1]
    mout = E2 / "metrics" / f"selection_{name}_stand.json"
    mout.parent.mkdir(parents=True, exist_ok=True)
    r2, dt2 = run([str(PY), "tools/egg_e1_metrics.py", str(rd), "--out", str(mout)])
    rec["stand"].update({"metrics_rc": r2.returncode, "metrics_wall_s": round(dt2, 2), "run_id": rd.name})
    if r2.returncode != 0:
        print("FAIL metrics", name, r2.stdout[-600:], r2.stderr[-600:], flush=True)
        return False
    rj = json.loads((rd / "run.json").read_text())
    rec["stand"]["traj_sha256"] = {f"{e['seed']}_{'sw' if e['swapped'] else 'fw'}": e["traj_sha256"]
                                   for e in rj["match"]["episodes"]}
    # save run.json (part of record) then delete traj to bound disk
    dest = E2 / "selection" / "stand" / name
    dest.mkdir(parents=True, exist_ok=True)
    shutil.copy(rd / "run.json", dest / "run.json")
    for f in rd.glob("episode-*.traj"):
        f.unlink()
    shutil.rmtree(rd, ignore_errors=True)
    # 2 house tiers + feed038 sparring (one eval_ts call for houses, one for sparring)
    out_house = E2 / "selection" / "hard" / name
    r3, dt3 = run([str(PY), "tools/eval_ts.py", "--submission", str(sub_dir), "--opponent", "house:easy",
                   "--opponent", "house:medium", "--opponent", "house:hard", "--seeds", SEEDS, "--out", str(out_house)])
    rec["house"] = {"rc": r3.returncode, "wall_s": round(dt3, 2), "tail": (r3.stdout + r3.stderr).strip().splitlines()[-2:]}
    if r3.returncode != 0:
        print("FAIL house", name, r3.stdout[-600:], r3.stderr[-600:], flush=True)
        return False
    if not is_ref:
        out_sp = E2 / "selection" / "sparring" / name
        r4, dt4 = run([str(PY), "tools/eval_ts.py", "--submission", str(sub_dir), "--opponent", str(REF_DIR),
                       "--seeds", SEEDS, "--out", str(out_sp)])
        rec["sparring_feed038"] = {"rc": r4.returncode, "wall_s": round(dt4, 2),
                                   "tail": (r4.stdout + r4.stderr).strip().splitlines()[-2:]}
        if r4.returncode != 0:
            print("FAIL sparring", name, r4.stdout[-600:], r4.stderr[-600:], flush=True)
            return False
    (E2 / "selection_run_log.json").write_text(json.dumps(log, indent=1))
    print(f"{name}: stand {dt:.1f}s/{dt2:.1f}s, house {dt3:.1f}s" +
          ("" if is_ref else f", sparring {rec['sparring_feed038']['wall_s']}s"), flush=True)
    return True


def main() -> int:
    E2.mkdir(parents=True, exist_ok=True)
    runs = Path("/tmp/egg-e2-runs/runs")
    if runs.exists():
        shutil.rmtree(runs)
    runs.mkdir(parents=True, exist_ok=True)
    log = {"started": time.strftime("%Y-%m-%dT%H:%M:%S"), "seeds": SEEDS, "strategies": {}}
    # shortlist: vx046, vx042, vx040; reference: feed038 strategy dir
    todo = [("vx046", EXP / "arms" / "vx046", False), ("vx042", EXP / "arms" / "vx042", False),
            ("vx040", EXP / "arms" / "vx040", False), ("ref_feed038", REF_DIR, True)]
    for name, d, is_ref in todo:
        ok = one_strategy(name, d, is_ref, log)
        if not ok:
            (E2 / "selection_run_log.json").write_text(json.dumps(log, indent=1))
            return 1
    log["ended"] = time.strftime("%Y-%m-%dT%H:%M:%S")
    (E2 / "selection_run_log.json").write_text(json.dumps(log, indent=1))
    print("SELECTION RUNS DONE", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
