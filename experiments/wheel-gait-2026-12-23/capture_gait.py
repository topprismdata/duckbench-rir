"""Step 1 (zero-training offline): capture per-tick trajectory of champion wheel policy
(submissions/r37_wheel_chain_champ, pin mv_d1c7ce1fb098) and wheel-r37c (mv_338fb2270396)
on S seeds 8-39 in the Python wheel ChallengeEnv (same physics as TS).
Saves per-seed arrays: t, theta(rim_angle_deg), rim_speed, heading, obs(61), action(14),
fell, finish_t, plus joint qpos/qvel for gait-phase analysis."""
import os, sys, json, time
from pathlib import Path
KIT = Path("/Users/guohongbin/.omp/wt/graph-decisions-duckbench-rir-e09-launch/duck-rl")
os.chdir(KIT); sys.path.insert(0, str(KIT))
import numpy as np
import duck_rl, train as T
from duck_rl.env import columns, make_env
from duck_rl.duel import load_runner
from lab.duck import LAYOUT

cfg_path = KIT / "configs/wheel/baseline.py"
cfg_mod = T.load_config(cfg_path)
challenge = T.config_challenge(cfg_mod, cfg_path)
out_dir = Path(KIT / "home" / "wheel_gait"); out_dir.mkdir(parents=True, exist_ok=True)
compiled = T.compile_program(challenge, T.resolve(cfg_mod.PROGRAM), out_dir / "compiled.json")
env_cfg = T.env_config(cfg_mod, challenge, compiled)

def capture(label, sub_path, seeds):
    runner = load_runner((Path(sub_path) / "policy.mlp.json").resolve())
    probe = make_env(env_cfg, 0); cols = columns(probe.info)
    theta_i, rim_i = cols["rim_angle_deg"], cols["rim_speed"]
    omega_i = cols["prop_omega"]
    fell_i = LAYOUT["fell"][0]
    jpos = LAYOUT["joint_pos"][0]; jvel = LAYOUT["joint_vel"][0]
    print("joint_pos slice", LAYOUT["joint_pos"], "joint_vel", LAYOUT["joint_vel"])
    del probe
    rows = {}
    for s in seeds:
        env = make_env(env_cfg, s)
        obs, _ = env.reset()
        act = np.zeros(14, np.float32)
        rec = {k: [] for k in ("t","theta","rim","omega","heading","up32","height","action","prev_action",
                               "joint_pos","joint_vel","gyro","grav","feet_contact","feet_z","speed","yaw_rate","y")}
        while True:
            runner.run(obs, act)
            t_now = (env.k + 1) * 0.02
            obs, _, st, term, trunc = env.step(act.copy())
            rec["t"].append(t_now)
            rec["theta"].append(float(st[theta_i]))
            rec["rim"].append(float(st[rim_i]))
            rec["omega"].append(float(st[omega_i]))
            for key in ("heading","up32","height","speed","yaw_rate","y","fell"):
                k = cols.get(key if key != "fell" else "lost")
            rec["heading"].append(float(st[cols["heading"]]) if "heading" in cols else 0.0)
            rec["up32"].append(float(st[cols["up32"]]) if "up32" in cols else 0.0)
            rec["height"].append(float(st[LAYOUT["height"][0]]))
            rec["speed"].append(float(st[LAYOUT["lin_vel"][0]]) if "lin_vel" in cols else 0.0)
            rec["action"].append(act.copy())
            rec["prev_action"].append(np.asarray(env.duck.prev_action).copy())
            rec["joint_pos"].append(np.asarray(st[jpos:jpos+14]).copy() if jpos+14 <= len(st) else np.zeros(14))
            rec["joint_vel"].append(np.asarray(st[jvel:jvel+14]).copy() if jvel+14 <= len(st) else np.zeros(14))
            if term or trunc:
                rec["end"] = ((env.k)*0.02, bool(term), bool(trunc))
                break
        # finish_t from metric? finish is at 1 full turn: detect first cum theta / 360? use st metric column
        rows[s] = {k: np.asarray(v, np.float32) for k, v in rec.items()}
        print(f"{label} seed {s}: {len(rec['theta'])} ticks, theta_max {max(rec['theta']):.1f}, "
              f"theta_end {rec['theta'][-1]:.1f}, omega_end {rec['omega'][-1]:.2f}", flush=True)
    # save compressed
    out = out_dir / f"capture-{label}.npz"
    flat = {}
    for s, d in rows.items():
        for k, v in d.items():
            flat[f"s{s}_{k}"] = v
    np.savez_compressed(out, **flat)
    meta = dict(label=label, sub=str(sub_path), seeds=list(seeds), n_ticks={str(s): int(len(d["theta"])) for s,d in rows.items()},
                theta_max={str(s): float(d["theta"].max()) for s,d in rows.items()})
    (out_dir / f"capture-{label}.json").write_text(json.dumps(meta, indent=1))
    print("saved", out, out.stat().st_size//1024, "KB")

if __name__ == "__main__":
    which = sys.argv[1] if len(sys.argv) > 1 else "champ"
    seeds = list(range(8, 40))
    if which == "champ":
        capture("champ", KIT/"submissions/r37_wheel_chain_champ", seeds)
    elif which == "r37c":
        capture("r37c", KIT/"submissions/wheel-r37c", seeds)
    elif which == "signed5":
        capture("signed5", KIT/"submissions/wheel-c2-signed5", seeds)
