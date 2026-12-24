#!/usr/bin/env python3
"""E2 CONFIRMATION driver (one shot): vx042 vs ref feed038 on seeds 5128-5255.

stand-still simulate (traj -> metrics), house:hard eval_ts, feed038 sparring (vx042 only).
Zero training, isolated /tmp/egg-e2c-runs, DUCKBENCH_NO_UPLOAD=1.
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
CHUNKS = ["5128-5191", "5192-5255"]  # CLI caps one simulate at 64 seeds; one-shot pool split into two contiguous chunks
STAND = EXP / "opponents" / "stand-still.json"
REF_DIR = ROOT / "experiments" / "egg-run-2026-12-24" / "candidates" / "feed038"
PY = KIT / ".venv" / "bin" / "python"
NODE = "/Users/guohongbin/.local/bin/node"
CLI = "/Users/guohongbin/1-Projects/duckbench-rir/sources/dbcli/node_modules/duckbench/dist/main.js"
ENV = dict(os.environ, DUCKBENCH_HOME="/tmp/egg-e2c-runs/home", DUCKBENCH_RUNS_DIR="/tmp/egg-e2c-runs/runs",
           DUCKBENCH_NO_UPLOAD="1")


def run(cmd, timeout=1800):
    t0 = time.time()
    r = subprocess.run(cmd, cwd=str(KIT), env=ENV, capture_output=True, text=True, timeout=timeout)
    return r, time.time() - t0


def main() -> int:
    (E2 / "confirmation").mkdir(parents=True, exist_ok=True)
    runs_root = Path("/tmp/egg-e2c-runs/runs")
    if runs_root.exists():
        shutil.rmtree(runs_root)
    runs_root.mkdir(parents=True, exist_ok=True)
    log = {"started": time.strftime("%Y-%m-%dT%H:%M:%S"), "seeds": "5128-5255", "chunks": CHUNKS, "arms": {}}
    arms = [("vx042", EXP / "arms" / "vx042", False), ("ref_feed038", REF_DIR, True)]
    for name, sub_dir, is_ref in arms:
        rec = {"chunks": {}}
        for ch in CHUNKS:
            crec = {}
            r, dt = run([NODE, CLI, "simulate", "egg-run", str(sub_dir / "submission.json"), "--seeds", ch,
                         "--opponent", str(STAND)])
            crec["stand"] = {"rc": r.returncode, "wall_s": round(dt, 2),
                             "tail": (r.stdout + r.stderr).strip().splitlines()[-3:]}
            if r.returncode != 0:
                print("FAIL stand", name, ch, r.stdout[-600:], r.stderr[-600:], flush=True)
                rec["chunks"][ch] = crec
                log["arms"][name] = rec
                (E2 / "confirmation_run_log.json").write_text(json.dumps(log, indent=1))
                return 1
            rd = sorted(runs_root.iterdir())[-1]
            mout = E2 / "confirmation" / f"metrics_{name}_stand_{ch}.json"
            mout.parent.mkdir(parents=True, exist_ok=True)
            r2, dt2 = run([str(PY), "tools/egg_e1_metrics.py", str(rd), "--out", str(mout)])
            crec["stand"].update({"metrics_rc": r2.returncode, "metrics_wall_s": round(dt2, 2), "run_id": rd.name})
            if r2.returncode != 0:
                print("FAIL metrics", name, ch, r2.stdout[-600:], r2.stderr[-600:], flush=True)
                rec["chunks"][ch] = crec
                log["arms"][name] = rec
                (E2 / "confirmation_run_log.json").write_text(json.dumps(log, indent=1))
                return 1
            rj = json.loads((rd / "run.json").read_text())
            crec["stand"]["traj_sha256"] = {f"{e['seed']}_{'sw' if e['swapped'] else 'fw'}": e["traj_sha256"]
                                            for e in rj["match"]["episodes"]}
            dest = E2 / "confirmation" / "stand" / name / ch
            dest.mkdir(parents=True, exist_ok=True)
            shutil.copy(rd / "run.json", dest / "run.json")
            for f in rd.glob("episode-*.traj"):
                f.unlink()
            shutil.rmtree(rd, ignore_errors=True)
            # house:hard for this chunk
            out_h = E2 / "confirmation" / "hard" / name / ch
            r3, dt3 = run([str(PY), "tools/eval_ts.py", "--submission", str(sub_dir), "--opponent", "house:hard",
                           "--seeds", ch, "--out", str(out_h)])
            crec["house_hard"] = {"rc": r3.returncode, "wall_s": round(dt3, 2),
                                  "tail": (r3.stdout + r3.stderr).strip().splitlines()[-2:]}
            if r3.returncode != 0:
                print("FAIL house", name, ch, r3.stdout[-600:], r3.stderr[-600:], flush=True)
                rec["chunks"][ch] = crec
                log["arms"][name] = rec
                (E2 / "confirmation_run_log.json").write_text(json.dumps(log, indent=1))
                return 1
            if not is_ref:
                out_sp = E2 / "confirmation" / "sparring" / name / ch
                r4, dt4 = run([str(PY), "tools/eval_ts.py", "--submission", str(sub_dir), "--opponent", str(REF_DIR),
                               "--seeds", ch, "--out", str(out_sp)])
                crec["sparring_feed038"] = {"rc": r4.returncode, "wall_s": round(dt4, 2),
                                            "tail": (r4.stdout + r4.stderr).strip().splitlines()[-2:]}
                if r4.returncode != 0:
                    print("FAIL sparring", name, ch, r4.stdout[-600:], r4.stderr[-600:], flush=True)
                    rec["chunks"][ch] = crec
                    log["arms"][name] = rec
                    (E2 / "confirmation_run_log.json").write_text(json.dumps(log, indent=1))
                    return 1
            rec["chunks"][ch] = crec
            log["arms"][name] = rec
            (E2 / "confirmation_run_log.json").write_text(json.dumps(log, indent=1))
            print(f"{name} {ch}: stand {dt:.1f}s/{dt2:.1f}s, hard {dt3:.1f}s" +
                  ("" if is_ref else f", sparring {crec['sparring_feed038']['wall_s']}s"), flush=True)
    log["ended"] = time.strftime("%Y-%m-%dT%H:%M:%S")
    (E2 / "confirmation_run_log.json").write_text(json.dumps(log, indent=1))
    print("CONFIRMATION RUNS DONE", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
