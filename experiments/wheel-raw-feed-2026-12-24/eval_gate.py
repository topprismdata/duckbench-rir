"""W-RF gate: simulate a candidate submission on a seed band with the official CLI (isolated
DUCKBENCH_HOME, DUCKBENCH_NO_UPLOAD=1) and compute paired stats vs the base panel.

Usage:
  .venv/bin/python ../experiments/wheel-raw-feed-2026-12-24/eval_gate.py \
      --sub duck-rl/submissions/wheel-rf1/submission.json --seeds 320-351 \
      --base ../experiments/wheel-raw-feed-2026-12-24/panel-base-S2-320-351.json \
      --out ../experiments/wheel-raw-feed-2026-12-24/panel-cand-S2-320-351.json
Prints: best-16-of-32, finished, paired n/mean/sd/t-CI, DNF count.
"""
import argparse
import json
import math
import os
import statistics
import subprocess
import sys

NODE = "/Users/guohongbin/.local/bin/node"
CLI = "/Users/guohongbin/1-Projects/duckbench-rir/sources/dbcli/node_modules/duckbench/dist/main.js"
HOME = "/tmp/wheel_rf_eval_home"


def run_sim(sub, seeds, out):
    os.makedirs(HOME, exist_ok=True)
    env = dict(os.environ, DUCKBENCH_HOME=HOME, DUCKBENCH_NO_UPLOAD="1")
    r = subprocess.run([NODE, CLI, "simulate", "wheel", str(sub), "--seeds", str(seeds), "--json"],
                       capture_output=True, text=True, env=env)
    if r.returncode != 0:
        raise SystemExit(f"simulate failed: {r.stderr[-1000:]}")
    d = json.loads(r.stdout)
    with open(out, "w") as f:
        json.dump(d, f, indent=1)
    return d


def per_seed(d):
    return {int(s["seed"]): float(s.get("result", 15.0)) for s in d["seeds"]}


def paired(a, b):
    common = sorted(set(a) & set(b))
    diffs = [a[i] - b[i] for i in common]
    n = len(diffs)
    mean = sum(diffs) / n
    sd = statistics.stdev(diffs) if n > 1 else 0.0
    se = sd / math.sqrt(n) if n else 0.0
    # 95% t approximation: use scipy if present
    try:
        from scipy import stats
        tcrit = float(stats.t.ppf(0.975, n - 1))
    except Exception:
        tcrit = 2.093 if n <= 20 else 2.04
    return dict(n=n, mean=mean, sd=sd, ci=[mean - tcrit * se, mean + tcrit * se],
                faster=sum(1 for x in diffs if x < 0), slower=sum(1 for x in diffs if x > 0))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--sub", required=True)
    ap.add_argument("--seeds", required=True)
    ap.add_argument("--base", default=None)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    d = run_sim(a.sub, a.seeds, a.out)
    times = sorted(float(s.get("result", 15.0)) for s in d["seeds"])
    half = len(times) // 2
    print(f"cand: valid={d.get('valid')} result={d.get('result')} best-{half}-of-{len(times)}="
          f"{sum(times[:half])/half:.4f} finished={d.get('finished')} worst={d.get('worst_result')}")
    if a.base:
        b = json.load(open(a.base))
        pa = paired(per_seed(d), per_seed(b))
        print(f"paired vs base: n={pa['n']} mean={pa['mean']:+.4f} sd={pa['sd']:.4f} "
              f"ci95=[{pa['ci'][0]:+.4f},{pa['ci'][1]:+.4f}] faster={pa['faster']} slower={pa['slower']}")
        ok = pa["mean"] <= -0.084 and pa["ci"][1] < 0
        print("G2-style gate (mean<=-0.084 and ci_upper<0):", "PASS" if ok else "FAIL")
        print("direction gate (mean<0):", "PASS" if pa["mean"] < 0 else "FAIL")


if __name__ == "__main__":
    main()
