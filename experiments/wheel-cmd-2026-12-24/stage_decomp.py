"""Zero-training stage decomposition of the 5.08 champion wheel run (GPT review §5.4: "优先做零训练成本
的轨迹分解，判断可改善时间究竟存在于哪个阶段").

For each seed (replayed in the Python env, train=False → cmd pinned to the program's vx 0.19):
  - t_ramp: first tick where rim_speed >= 0.9 * steady_rim (steady = mean rim over [2s, finish])
  - angle_covered_ramp: net rim angle (turns) accumulated by t_ramp
  - t_cruise: finish_t - t_ramp; cruise_rate = (1 - angle_covered_ramp) / t_cruise  (turns/s to the bar)
  - shares: ramp vs cruise fraction of the finish time.
Consumed pool only (S4 512-543, K124); no gate pool is touched; diagnostic only, no submission.

Usage (workdir duck-rl):
  .venv/bin/python3 ../experiments/wheel-cmd-2026-12-24/stage_decomp.py \
    --sub ../experiments/wheel-raw-feed-2026-12-24/base --config configs/wheel/baseline.py \
    --seeds 512-543 --out ../experiments/wheel-cmd-2026-12-24/stage-decomp-champ-S4-512-543.json
"""
import argparse
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, ".")
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "duck-rl"))
import train as T  # noqa: E402
from duck_rl.duel import load_runner  # noqa: E402
from duck_rl.env import columns, make_env  # noqa: E402


def parse_seeds(s):
    lo, hi = s.split("-")
    return range(int(lo), int(hi) + 1)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--sub", required=True)
    ap.add_argument("--config", required=True)
    ap.add_argument("--seeds", default="512-543")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()

    cfg_path = Path(a.config).resolve()
    cfg = T.load_config(cfg_path)
    ch = T.config_challenge(cfg, cfg_path)
    comp = T.compile_program(ch, T.resolve(cfg.PROGRAM), Path("/tmp/decomp_compiled.json"))
    env_cfg = T.env_config(cfg, ch, comp)
    env_cfg["end_on_finish"] = True
    _base = Path(a.sub)
    _kit = Path(__file__).resolve().parents[2] / "duck-rl"
    runner = load_runner(((_base / "policy.mlp.json").resolve()
                          if _base.resolve().exists() else (_kit / a.sub / "policy.mlp.json").resolve()))
    probe = make_env(env_cfg, 0)
    cols = columns(probe.info)
    theta_i, rim_i, fin_i = cols["rim_angle_deg"], cols["rim_speed"], cols["finished"]
    del probe

    res = {}
    for s in parse_seeds(a.seeds):
        env = make_env(env_cfg, s)
        obs, _ = env.reset()
        act = np.zeros(14, np.float32)
        ts, rims = [], []
        finished = False
        while True:
            runner.run(obs, act)
            obs, _, st, term, trunc = env.step(act.copy())
            ts.append(env.k * 0.02)
            rims.append(float(st[rim_i]))
            if float(st[fin_i]) > 0:
                finished = True
            if term or trunc:
                break
        ts, rims = np.array(ts), np.array(rims)
        fin_t = float(ts[-1]) if finished else 15.0
        mask = (ts >= 2.0) & ((ts <= fin_t) if finished else np.ones_like(ts, bool))
        steady = float(rims[mask].mean()) if mask.any() else 0.0
        thresh = 0.9 * steady
        idx = np.argmax(rims >= thresh) if (rims >= thresh).any() else -1
        t_ramp = float(ts[idx]) if idx >= 0 else fin_t
        turns_ramp = float(np.trapezoid(rims[: idx + 1], ts[: idx + 1]) / (2 * np.pi)) if idx >= 0 else 0.0
        t_cruise = max(0.0, fin_t - t_ramp)
        res[s] = dict(finish_t=fin_t, finished=finished, steady_rim=steady, t_ramp=t_ramp,
                      turns_ramp=round(turns_ramp, 4), t_cruise=round(t_cruise, 3),
                      cruise_rate=round((1.0 - turns_ramp) / t_cruise, 4) if t_cruise > 0 else None,
                      ramp_share=round(t_ramp / fin_t, 3) if fin_t > 0 else None)

    fin = [v for v in res.values() if v["finished"]]
    summary = dict(seeds=len(res), finished=len(fin),
                   finish_mean=float(np.mean([v["finish_t"] for v in res.values()])),
                   t_ramp_mean=float(np.mean([v["t_ramp"] for v in fin])) if fin else None,
                   t_cruise_mean=float(np.mean([v["t_cruise"] for v in fin])) if fin else None,
                   ramp_share_mean=float(np.mean([v["ramp_share"] for v in fin])) if fin else None,
                   cruise_rate_mean=float(np.mean([v["cruise_rate"] for v in fin])) if fin else None)
    Path(a.out).write_text(json.dumps(dict(summary=summary, per_seed=res), indent=1))
    print(json.dumps(summary, indent=1))


if __name__ == "__main__":
    main()
