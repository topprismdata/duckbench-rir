#!/usr/bin/env python3
"""E1 driver: 11 arms x DISCOVERY 5000-5063 x 2 sides on stand-still (traj) + house:hard (summary), then offline metrics.

Zero training. Isolated DUCKBENCH_HOME / DUCKBENCH_RUNS_DIR under /tmp/egg-e1-runs. DUCKBENCH_NO_UPLOAD=1.
"""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]  # repo worktree root
KIT = ROOT / "duck-rl"
EXP = ROOT / "experiments" / "egg-run-e0-e2-2026-12-24"
ARMS = ["vx030", "vx034", "vx036", "vx038", "vx040", "vx042", "vx044", "vx046", "vx048", "vx052", "dyn"]
SEEDS = "5000-5063"
STAND = EXP / "opponents" / "stand-still.json"
PY = KIT / ".venv" / "bin" / "python"
NODE = "/Users/guohongbin/.local/bin/node"
CLI = "/Users/guohongbin/1-Projects/duckbench-rir/sources/dbcli/node_modules/duckbench/dist/main.js"
ENV = dict(os.environ, DUCKBENCH_HOME="/tmp/egg-e1-runs/home", DUCKBENCH_RUNS_DIR="/tmp/egg-e1-runs/runs",
           DUCKBENCH_NO_UPLOAD="1")


def run(cmd, env=None, timeout=900):
    t0 = time.time()
    r = subprocess.run(cmd, cwd=str(KIT), env=env or ENV, capture_output=True, text=True, timeout=timeout)
    return r, time.time() - t0


def main() -> int:
    out = EXP / "E1"
    (out / "stand").mkdir(parents=True, exist_ok=True)
    (out / "hard").mkdir(parents=True, exist_ok=True)
    runs_dir = Path("/tmp/egg-e1-runs/runs")
    if runs_dir.exists():
        shutil.rmtree(runs_dir)
    runs_dir.mkdir(parents=True, exist_ok=True)
    log = {"started": time.strftime("%Y-%m-%dT%H:%M:%S"), "arms": {}, "seeds": SEEDS}
    for arm in ARMS:
        sub = EXP / "arms" / arm / "submission.json"
        rec = {"stand": {}, "house_hard": {}}
        # 1) stand-still simulate (trajectory-saving), seeds 5000-5063
        r, dt = run([NODE, CLI, "simulate", "egg-run", str(sub), "--seeds", SEEDS, "--opponent", str(STAND)])
        rec["stand"]["simulate_rc"] = r.returncode
        rec["stand"]["simulate_wall_s"] = round(dt, 2)
        rec["stand"]["simulate_tail"] = (r.stdout + r.stderr).strip().splitlines()[-3:]
        if r.returncode != 0:
            log["arms"][arm] = rec
            (out / "e1_run_log.json").write_text(json.dumps(log, indent=1))
            print("FAIL stand simulate", arm, r.stdout[-800:], r.stderr[-800:], flush=True)
            return 1
        # newest run dir in runs_dir
        run_dirs = sorted(runs_dir.iterdir())
        rd = run_dirs[-1]
        # move run.json + world.xml + traj into E1/stand/<arm>/<run_id>/ then compute metrics
        dest = out / "stand" / arm / rd.name
        dest.mkdir(parents=True, exist_ok=True)
        shutil.copy(rd / "run.json", dest / "run.json")
        # metrics from full trajectory replay
        mout = out / "metrics" / f"{arm}_stand.json"
        mout.parent.mkdir(parents=True, exist_ok=True)
        r2, dt2 = run([str(PY), "tools/egg_e1_metrics.py", str(rd), "--out", str(mout)])
        rec["stand"]["metrics_rc"] = r2.returncode
        rec["stand"]["metrics_wall_s"] = round(dt2, 2)
        rec["stand"]["run_id"] = rd.name
        if r2.returncode != 0:
            log["arms"][arm] = rec
            (out / "e1_run_log.json").write_text(json.dumps(log, indent=1))
            print("FAIL metrics", arm, r2.stdout[-800:], r2.stderr[-800:], flush=True)
            return 1
        # record trajectory hashes from run.json, then delete raw trajectories (design: keep run.json + sha256 + metrics)
        rj = json.loads((rd / "run.json").read_text())
        rec["stand"]["traj_sha256"] = {f"{e['seed']}_{'sw' if e['swapped'] else 'fw'}": e["traj_sha256"]
                                       for e in rj["match"]["episodes"]}
        rec["stand"]["run_json_sha256_saved"] = True
        # 2) house:hard via eval_ts (summary)
        hname = f"e1-{arm}-hard"
        r3, dt3 = run([str(PY), "tools/eval_ts.py", "--submission", str(EXP / "arms" / arm),
                       "--opponent", "house:hard", "--seeds", SEEDS, "--out", str(out / "hard" / hname)])
        rec["house_hard"]["eval_ts_rc"] = r3.returncode
        rec["house_hard"]["eval_ts_wall_s"] = round(dt3, 2)
        rec["house_hard"]["last_line"] = (r3.stdout + r3.stderr).strip().splitlines()[-2:]
        if r3.returncode != 0:
            log["arms"][arm] = rec
            (out / "e1_run_log.json").write_text(json.dumps(log, indent=1))
            print("FAIL eval_ts", arm, r3.stdout[-800:], r3.stderr[-800:], flush=True)
            return 1
        # house:hard: collect eval summary into E1/hard/<arm>.json (the eval_ts --out dir holds summary.json + result.md)
        hsum = out / "hard" / hname / "summary.json"
        if hsum.exists():
            js = json.loads(hsum.read_text())
            slim = {k: js.get(k) for k in ("challenge", "seeds", "n", "duel", "per_seed", "run_id",
                                           "mean_result", "worst_result", "finished")}
            (out / "hard" / f"{arm}.json").write_text(json.dumps(slim, indent=1))
            rec["house_hard"]["summary"] = str(out / "hard" / f"{arm}.json")
        log["arms"][arm] = rec
        (out / "e1_run_log.json").write_text(json.dumps(log, indent=1))
        print(f"{arm}: stand {dt:.1f}s/{dt2:.1f}s metrics, hard {dt3:.1f}s", flush=True)
        # delete raw traces for this arm to bound disk (metrics JSON keeps all episode-level data)
        for f in rd.glob("episode-*.traj"):
            f.unlink()
        shutil.rmtree(rd, ignore_errors=True)
    log["ended"] = time.strftime("%Y-%m-%dT%H:%M:%S")
    (out / "e1_run_log.json").write_text(json.dumps(log, indent=1))
    print("E1 RUNS DONE", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
