"""MIN lineage sweep (PREREG_MIN.md): zero-training steady-θ replay over surviving chain ckpts.

For each sampled ckpt-*.pt: convert with the kit's tools/to_mlp.py, replay 4 seeds in the Python env
(theta_replay protocol), record steady θ mean (t∈[2,15]s), falls, finishes. Writes a JSON table.

  python tools/theta_sweep.py --dirs home/runs/r37_wheel_chain,... [--stride 4] [--seeds 900,901,902,903]
"""
import argparse, json, sys, tempfile, time
from pathlib import Path

HERE = Path(__file__).resolve().parent
KIT = HERE.parent
sys.path.insert(0, str(KIT))
sys.path.insert(0, str(KIT / "duck-rl"))
import numpy as np
import duck_rl
import train as T
from duck_rl.env import columns, make_env
from duck_rl.duel import load_runner
from tools.to_mlp import main as to_mlp_main

DT = 0.02
POLICY_STEPS = 253952  # first ckpt; stride picks ~1.02M spacing


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dirs", default="home/runs/r37_wheel_chain,home/runs/r37_wheel_e0_rebuild,home/runs/wheel-r37c,home/runs/wheel-theta-r37")
    ap.add_argument("--stride", type=int, default=4)
    ap.add_argument("--seeds", default="900,901,902,903")
    ap.add_argument("--theta-min-densify", type=float, default=25.0)
    ap.add_argument("--out", default=None)
    a = ap.parse_args()

    cfg_path = KIT / "configs/wheel/wang_probe.py"
    cfg_mod = T.load_config(cfg_path)
    challenge = T.config_challenge(cfg_mod, cfg_path)
    info = duck_rl.load_info(challenge)
    compiled = T.compile_program(challenge, T.resolve(cfg_mod.PROGRAM), HERE / "min-sweep-compiled.json")
    env_cfg = T.env_config(cfg_mod, challenge, compiled)
    env_cfg["end_on_finish"] = True
    ex = columns(info)
    ia, fin_i = ex["rim_angle_deg"], ex["finished"]
    seeds = [int(x) for x in a.seeds.split(",")]
    steady_ticks = int(round((cfg_mod.RACE_S - 2.0) / DT))

    def replay(mlp_path):
        runner = load_runner(str(mlp_path))
        res = []
        for s in seeds:
            env = make_env(env_cfg, s)
            obs, _ = env.reset()
            o = obs[0] if isinstance(obs, tuple) else obs
            theta, fell, fin = [], 0, 0
            for _ in range(int(round(cfg_mod.RACE_S / DT))):
                out = np.zeros(14, np.float32)
                runner.run(o, out)
                o, _r, st, term, tout = env.step(out)
                o = o[0] if isinstance(o, tuple) else o
                theta.append(float(st[ia]))
                fin = fin or int(float(st[fin_i]) > 0.5)
                if term:
                    fell = 1 if getattr(env, "end_reason", "") == "fall" else 0
                    break
                if tout:
                    break
            th = np.asarray(theta)
            steady = th[-steady_ticks:] if len(th) >= steady_ticks else th
            res.append(dict(seed=s, fell=fell, fin=fin, theta_steady=float(steady.mean())))
        v = [r["theta_steady"] for r in res]
        return dict(theta_steady_mean=float(np.mean(v)), theta_steady_std=float(np.std(v)),
                    falls=sum(r["fell"] for r in res), fins=sum(r["fin"] for r in res), n=len(res))

    # collect ckpts
    items = []
    for d in [x.strip() for x in a.dirs.split(",")]:
        cks = sorted(Path(KIT, d).glob("ckpt-*.pt"), key=lambda p: int(p.stem.split("-")[1]))
        for i, p in enumerate(cks):
            if i % a.stride == 0 or i == len(cks) - 1:
                items.append((d, int(p.stem.split("-")[1]), p))
    print(f"[min] {len(items)} ckpts to sweep (stride {a.stride})", flush=True)

    rows = []
    t0 = time.time()
    tmp = Path(tempfile.mkdtemp(prefix="min-mlp-"))
    for k, (d, steps, p) in enumerate(items):
        mlp = tmp / f"{Path(d).name}-{steps}.mlp.json"
        r = to_mlp_main([str(p), str(mlp)])
        if r != 0:
            rows.append(dict(dir=d, steps=steps, error="to_mlp failed"))
            continue
        m = replay(mlp)
        m.update(dir=d, steps=steps)
        rows.append(m)
        if k % 10 == 0 or k == len(items) - 1:
            print(f"[min] {k+1}/{len(items)} {d} @{steps}: θ {m['theta_steady_mean']:.2f} fin {m['fins']}/{m['n']} "
                  f"({time.time()-t0:.0f}s)", flush=True)
        if m.get("theta_steady_mean", 0) >= a.theta_min_densify:
            for j in range(1, 5):  # densify ±4 neighbors
                for nb in (steps - j * POLICY_STEPS, steps + j * POLICY_STEPS):
                    np_ = p.parent / f"ckpt-{nb:08d}.pt"
                    if np_.exists() and not any(x["dir"] == d and x["steps"] == nb for x in rows):
                        mlp2 = tmp / f"{Path(d).name}-{nb}.mlp.json"
                        if to_mlp_main([str(np_), str(mlp2)]) == 0:
                            m2 = replay(mlp2)
                            m2.update(dir=d, steps=nb, densified=True)
                            rows.append(m2)
                            print(f"[min]   densify {d} @{nb}: θ {m2['theta_steady_mean']:.2f}", flush=True)

    out = Path(a.out) if a.out else HERE / f"min-sweep-{int(time.time())}.json"
    out.write_text(json.dumps(dict(prereg="PREREG_MIN.md", stride=a.stride, seeds=seeds, rows=rows,
                                   generated_at=time.strftime("%Y-%m-%dT%H:%M:%S")), indent=1))
    ok = [r for r in rows if "theta_steady_mean" in r]
    best = max(ok, key=lambda r: r["theta_steady_mean"]) if ok else None
    print(f"[min] DONE {len(ok)} swept -> {out}; best θ {best['theta_steady_mean']:.2f} ({best['dir']} @{best['steps']})"
          if best else "[min] DONE, no readable ckpt", flush=True)


if __name__ == "__main__":
    main()
