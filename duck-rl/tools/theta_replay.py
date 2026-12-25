"""Zero-training steady-θ replay for wheel policies (WANG probe readout; PREREG_PROBE_WANG.md).

Adapted from experiments/wheel-l4-probe-2026-12-25/probe_l4_bank.py's capture loop (bit-exact fidelity
gate there: dq=dv=0 vs official TS on this harness family). For each seed: run one episode in the
Python training env, record rim_angle_deg per tick, report the steady-state θ (mean over t∈[2s, RACE_S]),
p50/p95/max, falls, and finishes.

  python tools/theta_replay.py --mlp <policy.mlp.json> [--config configs/wheel/wang_probe.py]
                               [--seeds 900,901,902,903] [--out out.json]
"""
import argparse, hashlib, json, sys, time
from pathlib import Path

HERE = Path(__file__).resolve().parent
KIT = HERE.parent
sys.path.insert(0, str(KIT / "duck-rl"))
sys.path.insert(0, str(KIT))
import numpy as np
import duck_rl
import train as T
from duck_rl.env import columns, make_env
from duck_rl.duel import load_runner

DT = 0.02


def sha256_file(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for c in iter(lambda: f.read(1 << 20), b""):
            h.update(c)
    return h.hexdigest()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--mlp", required=True)
    ap.add_argument("--config", default="configs/wheel/baseline.py")
    ap.add_argument("--seeds", default="900,901,902,903")
    ap.add_argument("--out", default=None)
    a = ap.parse_args()

    cfg_path = KIT / "duck-rl" / a.config
    cfg_mod = T.load_config(cfg_path)
    challenge = T.config_challenge(cfg_mod, cfg_path)
    info = duck_rl.load_info(challenge)
    compiled = T.compile_program(challenge, T.resolve(cfg_mod.PROGRAM), HERE / "theta-replay-compiled.json")
    env_cfg = T.env_config(cfg_mod, challenge, compiled)
    env_cfg["end_on_finish"] = True
    ex = columns(info)
    ia, fin_i = ex["rim_angle_deg"], ex["finished"]

    mlp = Path(a.mlp).resolve()
    runner = load_runner(mlp)
    print(f"[theta] policy: {mlp} sha={sha256_file(mlp)[:16]}", flush=True)

    steady_ticks = int(round((cfg_mod.RACE_S - 2.0) / DT))  # t in [2, RACE_S)
    eps = []
    for s in [int(x) for x in a.seeds.split(",")]:
        env = make_env(env_cfg, s)
        obs, _ = env.reset()
        o = obs[0] if isinstance(obs, tuple) else obs
        theta, fell, fin, fin_t = [], 0, 0, None
        for t in range(int(round(cfg_mod.RACE_S / DT))):
            out = np.zeros(14, np.float32)
            runner.run(o, out)
            o, r, done, inf = env.step(out[None, :])
            st = inf["state"] if "state" in inf else o[0]
            theta.append(float(st[ia]))
            fin = fin or int(st[fin_i] > 0.5)
            if done:
                fell = 1
                break
        th = np.asarray(theta)
        steady = th[-steady_ticks:] if len(th) >= steady_ticks else th
        eps.append(dict(seed=s, ticks=len(th), fell=fell, finished=fin,
                        theta_steady_mean=float(steady.mean()) if len(steady) else None,
                        theta_p50=float(np.percentile(th, 50)), theta_p95=float(np.percentile(th, 95)),
                        theta_max=float(th.max())))
        print(f"[theta] seed {s}: steady θ {eps[-1]['theta_steady_mean']:.2f}°  p95 {eps[-1]['theta_p95']:.1f}°  "
              f"max {eps[-1]['theta_max']:.1f}°  fell {fell}  fin {fin}", flush=True)

    val = [e["theta_steady_mean"] for e in eps if e["theta_steady_mean"] is not None]
    summary = dict(policy=str(mlp), config=a.config, seeds=[e["seed"] for e in eps],
                   steady_mean=float(np.mean(val)), steady_std=float(np.std(val)),
                   falls=sum(e["fell"] for e in eps), finishes=sum(e["finished"] for e in eps),
                   per_episode=eps, generated_at=time.strftime("%Y-%m-%dT%H:%M:%S"))
    out = Path(a.out) if a.out else HERE / f"theta-replay-{int(time.time())}.json"
    out.write_text(json.dumps(summary, indent=1))
    print(f"[theta] SUMMARY steady_mean θ {summary['steady_mean']:.2f}° ± {summary['steady_std']:.2f}  "
          f"falls {summary['falls']}/{len(eps)}  fin {summary['finishes']}/{len(eps)}  -> {out}", flush=True)


if __name__ == "__main__":
    main()
