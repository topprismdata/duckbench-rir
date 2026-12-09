#!/usr/bin/env python3
"""P0 λ calibration for the wheel θ-curriculum (r37_wheel_theta/P0-FREEZE.md §3.1).

Rolls the frozen r17_w741 policy (deterministic PlainActor mean, the eval-time actor) in the TRAINING env — the exact
env_config train.py builds for configs/wheel/baseline.py — and solves

    λ* = TARGET_RATIO · mean(|r_rim| + |r_angle|) / mean(sat(θ)),
    sat(θ) = min(((θ* − θ)₊ / 5°)², 1),

at the worst stage θ* = 30.5° with g = 1. TARGET_RATIO = 0.05 is the stage-1 verdict's freeze condition
(E[|r_new − r_base|] / E[|r_rim| + |r_angle|] = 5%). r_new − r_base = −λ·g·sat holds exactly (the penalty is the only
difference between the two reward functions), so the ratio is linear in λ and one rollout solves it.

The script also reports the other scheduled θ* stages (26 / 27.5 / 29°), the saturation occupancy (share of ticks with
a shortfall sat > 0, and with a full ≥5° shortfall), the θ distribution, and the episode outcomes.

G0 self-checks (the run aborts on a hard failure):
  G0-1  init ckpt sha256 == the frozen r17_w741 select-best hash (docs/P0-freeze-2026-12-01.md);
  G0-2  obs dim == 61;
  G0-3  the denominator formula (r_rim / r_angle with the baseline's clips and constants) == the baseline config's
        reward() "rim" / "angle" terms on the same state rows (make_unpack(info)(S), the exact training reward path,
        train.py: L.unpack = make_unpack(info); lab/learn.py PoolVecEnv.step).
θ is read from the rim_angle_deg state column the wheel adapter writes (duck_rl/challenges/wheel.py fill()) — the same
source the census uses, no re-derivation.

Determinism: given the pool seeds, the envs and the deterministic policy are reproducible (env seeds =
pool_seed*100_000 + worker*1000 + env_i). The pool seed IS the training/eval seed namespace (train.py --seed ->
L.train(seed) -> PoolVecEnv -> ChallengePool seed), so P0-FREEZE.md §3 freezes pool seed 741: the baseline training
seed (calibration distribution = the E0/E1/E2 training distribution) and disjoint from every decision pool
(S 8-39 / TS 100-115 / H 128-191 / F 256-319).

Run (from anywhere):  duck-rl/.venv/bin/python r37_wheel_theta/calibrate_lambda.py [--pool-seeds 741] ...
A quick smoke:        --pool-seeds 741 --workers 2 --per-worker 4 --ticks 60
"""
from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
KIT = HERE.parent / "duck-rl"
if str(KIT) not in sys.path:  # the mp-spawn workers import __main__ (this script): the kit must be on their path too
    sys.path.insert(0, str(KIT))

import argparse  # noqa: E402
import hashlib  # noqa: E402
import json  # noqa: E402
import time  # noqa: E402

import numpy as np  # noqa: E402

FROZEN_CKPT_SHA256 = "23a4c10448064c954c5b6c793ee522dba49f0fd36e1aac9912d0abff16dc411c"
THETA_STAGES = (26.0, 27.5, 29.0, 30.5)  # the θ* schedule (P0-FREEZE.md §2; budget 20/40/60/80%)
WORST_THETA = 30.5                       # the stage the frozen λ is calibrated at (g = 1)
TARGET_RATIO = 0.05                      # stage-1 verdict: E[|r_new − r_base|] / E[|r_rim| + |r_angle|] = 5%
SAT_WIDTH_DEG = 5.0                      # the (θ* − θ)₊ / 5° saturation width


def sha256_file(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def sat(theta: np.ndarray, theta_star: float) -> np.ndarray:
    """min(((θ* − θ)₊ / 5°)², 1): the one-sided saturated shortfall. Squaring is monotone on [0, ∞), so
    clip-then-square == square-then-min."""
    return np.minimum(np.maximum((theta_star - theta) / SAT_WIDTH_DEG, 0.0), 1.0) ** 2


def _dist(a: np.ndarray) -> dict:
    if a.size == 0:
        return dict(mean=None, std=None, p5=None, p50=None, p95=None, min=None, max=None)
    return dict(mean=float(a.mean()), std=float(a.std()),
                p5=float(np.percentile(a, 5)), p50=float(np.percentile(a, 50)), p95=float(np.percentile(a, 95)),
                min=float(a.min()), max=float(a.max()))


def _stage_block(th: np.ndarray, den: np.ndarray) -> dict:
    nt = int(th.size)
    out = {}
    for ts in THETA_STAGES:
        s_ = sat(th, ts)
        b = dict(
            sat_mean=float(s_.mean()) if nt else None,
            shortfall_frac=float((s_ > 0).mean()) if nt else None,
            full_sat_frac=float(((ts - th) >= SAT_WIDTH_DEG).mean()) if nt else None,
            lambda_stage=None,
        )
        if nt and s_.mean() > 0:
            b["lambda_stage"] = TARGET_RATIO * float(den.mean()) / float(s_.mean())
        out[f"theta_{ts}"] = b
    return out


def main() -> int:
    ap = argparse.ArgumentParser(description="P0 λ calibration for the wheel θ-curriculum (see the module docstring).")
    ap.add_argument("--init", default=str(KIT / "submissions/r17_w741/ckpt.pt"), help="the frozen policy ckpt")
    ap.add_argument("--config", default=str(KIT / "configs/wheel/baseline.py"), help="the baseline wheel config")
    ap.add_argument("--pool-seeds", default="741", help="comma-separated ChallengePool seeds (frozen: 741, P0-FREEZE.md §3)")
    ap.add_argument("--workers", type=int, default=8)
    ap.add_argument("--per-worker", type=int, default=16)
    ap.add_argument("--ticks", type=int, default=None, help="policy-tick cap per pool (default: RACE_S / DT)")
    ap.add_argument("--out", default=None, help="JSON output (default: calibration/lambda-calib-<ts>.json here)")
    a = ap.parse_args()

    import torch
    import duck_rl
    import train as T
    import lab.learn as L
    from duck_rl.env import ChallengePool, columns, make_unpack

    init, config = Path(a.init).resolve(), Path(a.config).resolve()

    # G0-1: the init checkpoint is the frozen r17_w741 select-best ckpt
    ckpt_sha = sha256_file(init)
    if ckpt_sha != FROZEN_CKPT_SHA256:
        raise SystemExit(f"G0-1 FAIL: init ckpt sha256 {ckpt_sha} != frozen {FROZEN_CKPT_SHA256} ({init})")

    cfg_mod = T.load_config(config)
    challenge = T.config_challenge(cfg_mod, config)
    info = duck_rl.load_info(challenge)
    out_path = Path(a.out).resolve() if a.out else HERE / "calibration" / f"lambda-calib-{time.strftime('%Y%m%d-%H%M%S')}.json"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    compiled = T.compile_program(challenge, T.resolve(cfg_mod.PROGRAM), out_path.parent / "compiled.json")
    env_cfg = T.env_config(cfg_mod, challenge, compiled)

    ex = columns(info)
    if "rim_angle_deg" not in ex or "rim_speed" not in ex:
        raise SystemExit(f"G0 FAIL: wheel state columns missing from {sorted(ex)}")
    ia, isr = ex["rim_angle_deg"], ex["rim_speed"]

    # the baseline reward's constants, from the config (not hardcoded)
    R_, MGR_, FRIC_, DAMP_ = cfg_mod.R, cfg_mod.MGR, cfg_mod.FRIC, cfg_mod.DAMP
    p = dict(cfg_mod.REWARD_PARAMS)
    w_rim, w_ang = p["w_rim"], p["w_ang"]

    actor = L.load_plain(init)
    unpack = make_unpack(info)
    pool_seeds = [int(s) for s in a.pool_seeds.split(",") if s.strip()]
    ticks_cap = a.ticks or int(round(cfg_mod.RACE_S / 0.02))

    per_seed, th_all, den_all = [], [], []
    checks = {"ckpt_sha256": ckpt_sha, "reward_equivalence": []}

    for seed in pool_seeds:
        pool = ChallengePool(env_cfg, workers=a.workers, per_worker=a.per_worker, seed=seed)
        try:
            obs, _priv = pool.reset()
            n = pool.n
            # G0-2: the training obs is the 61-dim duck obs
            if obs.shape[1] != 61:
                raise SystemExit(f"G0-2 FAIL: obs dim {obs.shape[1]} != 61 (pool seed {seed})")
            alive = np.ones(n, bool)  # this env's FIRST episode is still running; later episodes (auto-resets) are ignored
            th_s, den_s, eps_all = [], [], []
            equiv = None
            t0 = time.time()
            for _ in range(ticks_cap):
                with torch.no_grad():
                    acts = actor(torch.from_numpy(obs)).numpy().astype(np.float32)
                obs, _priv, S, term, tout, eps, _k = pool.step(acts)
                eps_all.extend(eps)
                if equiv is None:  # G0-3, once per pool, on the first tick's rows
                    try:
                        ref = cfg_mod.reward(unpack(S), p)
                        # float32, same op order as reward(): bit-identical is the check (the stats path uses float64)
                        th_rows = S[:, ia]
                        mine_rim = w_rim * np.clip(S[:, isr], -0.2, 0.8)
                        v_eq = np.clip(R_ * (MGR_ * np.sin(np.radians(th_rows)) - FRIC_) / DAMP_, -0.2, 0.8)
                        mine_ang = w_ang * v_eq
                        equiv = dict(
                            rows=int(n),
                            rim_max_abs_diff=float(np.max(np.abs(np.asarray(ref["rim"], np.float64) - mine_rim.astype(np.float64)))),
                            angle_max_abs_diff=float(np.max(np.abs(np.asarray(ref["angle"], np.float64) - mine_ang.astype(np.float64)))),
                            passed=bool(np.array_equal(ref["rim"], mine_rim) and np.array_equal(ref["angle"], mine_ang)),
                        )
                    except Exception as e:  # reward() failing on the unpacked state is a G0 finding, not a crash
                        equiv = dict(passed=False, error=f"{type(e).__name__}: {e}")
                    checks["reward_equivalence"].append(dict(pool_seed=seed, **equiv))
                m = alive
                th = S[m, ia].astype(np.float64)
                rim = S[m, isr].astype(np.float64)
                v_eq = np.clip(R_ * (MGR_ * np.sin(np.radians(th)) - FRIC_) / DAMP_, -0.2, 0.8)
                th_s.append(th)
                den_s.append(np.abs(w_rim * np.clip(rim, -0.2, 0.8)) + np.abs(w_ang * v_eq))
                alive &= ~(term | tout)
                if not alive.any():
                    break
        finally:
            pool.close()
        th = np.concatenate(th_s) if th_s else np.zeros(0)
        den = np.concatenate(den_s) if den_s else np.zeros(0)
        nt = int(th.size)
        rec = dict(
            pool_seed=seed,
            env_seed_first=seed * 100_000,
            env_seed_last=seed * 100_000 + (a.workers - 1) * 1000 + a.per_worker - 1,
            env_ticks=nt, wall_s=round(time.time() - t0, 1),
            theta=_dist(th),
            denom=dict(mean=float(den.mean()) if nt else None, std=float(den.std()) if nt else None,
                       zero_frac=float((den == 0).mean()) if nt else None),
            stages=_stage_block(th, den),
            episodes=dict(n=len(eps_all),
                          fell=int(sum(e["fell"] for e in eps_all)),
                          finished=int(sum(1 for e in eps_all if e["terminated"] and not e["fell"])),
                          mean_t_end=float(np.mean([e["t_end"] for e in eps_all])) if eps_all else None,
                          mean_len=float(np.mean([e["len"] for e in eps_all])) if eps_all else None),
        )
        per_seed.append(rec)
        th_all.append(th)
        den_all.append(den)
        print(f"[calib] pool seed {seed}: {nt} env-ticks, {rec['episodes']['n']} episodes, "
              f"E[den]={rec['denom']['mean']:.4f}, λ*(30.5°)={rec['stages']['theta_30.5']['lambda_stage']}", flush=True)

    if not any(c.get("passed") for c in checks["reward_equivalence"]):
        raise SystemExit(f"G0-3 FAIL: reward() equivalence did not pass: {checks['reward_equivalence']}")

    th = np.concatenate(th_all)
    den = np.concatenate(den_all)
    agg = dict(env_ticks=int(th.size), theta=_dist(th),
               denom=dict(mean=float(den.mean()), std=float(den.std()), zero_frac=float((den == 0).mean())),
               stages=_stage_block(th, den))
    lam = agg["stages"][f"theta_{WORST_THETA}"]["lambda_stage"]

    meta = dict(
        generated=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        script=dict(path=str(Path(__file__).resolve()), sha256=sha256_file(Path(__file__))),
        init=dict(path=str(init), sha256=ckpt_sha),
        config=dict(path=str(config), sha256=sha256_file(config)),
        challenge=challenge, challenge_version=info["challenge"]["version"],
        pool_seeds=pool_seeds, workers=a.workers, per_worker=a.per_worker,
        env_seed_formula="pool_seed*100_000 + worker*1000 + env_i",
        ticks_cap=ticks_cap, dt=0.02, race_s=cfg_mod.RACE_S,
        policy="PlainActor deterministic mean (the eval-time actor)",
        target_ratio=TARGET_RATIO, sat_width_deg=SAT_WIDTH_DEG, theta_stages=list(THETA_STAGES),
        python=sys.version.split()[0], numpy=np.__version__, torch=torch.__version__,
        mujoco=__import__("mujoco").__version__,
    )

    result = dict(meta=meta, checks=checks, per_seed=per_seed, aggregate=agg,
                  lambda_frozen=dict(theta_star=WORST_THETA, target_ratio=TARGET_RATIO, lambda_=lam,
                                     denom_mean=agg["denom"]["mean"], sat_mean=agg["stages"][f"theta_{WORST_THETA}"]["sat_mean"]))
    out_path.write_text(json.dumps(result, indent=2) + "\n")

    # the §3.1 markdown block
    md = [
        "## §3.1 λ 标定（P0，冻结值）",
        "",
        f"- 策略：r17_w741 ckpt.pt（sha256 `{ckpt_sha[:12]}…`），确定性 mean 动作（eval-time actor）",
        f"- 环境：configs/wheel/baseline.py 的训练 env（train.py env_config），ChallengePool {a.workers}×{a.per_worker}，"
        f"pool seeds {','.join(map(str, pool_seeds))}（env seeds = pool_seed·10⁵ + w·10³ + i，与决策池不相交）",
        f"- 样本：{agg['env_ticks']:,} env-ticks（每 env 首 episode 的逐 tick 口径；auto-reset 后的 tick 不计）",
        f"- θ 分布：mean {agg['theta']['mean']:.2f}°，std {agg['theta']['std']:.2f}°，"
        f"p5/p50/p95 = {agg['theta']['p5']:.2f}/{agg['theta']['p50']:.2f}/{agg['theta']['p95']:.2f}°",
        f"- E[|r_rim| + |r_angle|] = {agg['denom']['mean']:.4f}（std {agg['denom']['std']:.4f}，零值占比 {agg['denom']['zero_frac']:.3f}）",
        "",
        "| θ* | E[sat] | 短缺占比 (sat>0) | 全饱和占比 (θ*−θ≥5°) | λ_stage |",
        "|----|--------|------------------|------------------------|---------|",
    ]
    for ts in THETA_STAGES:
        b = agg["stages"][f"theta_{ts}"]
        ls = "—" if b["lambda_stage"] is None else f"{b['lambda_stage']:.4f}"
        md.append(f"| {ts}° | {b['sat_mean']:.5f} | {b['shortfall_frac']:.3f} | {b['full_sat_frac']:.3f} | {ls} |")
    md += [
        "",
        f"- **冻结 λ（θ*={WORST_THETA}°, g=1，目标比率 {TARGET_RATIO:.0%}）：λ = {lam:.4f}**" if lam is not None
        else f"- **θ*={WORST_THETA}° 下 E[sat]=0：短缺惩罚在最坏档永不触发，λ 不可标定 —— 需回裁决（降 θ* 或改惩罚形状）**",
        f"- G0-3 等价检查（reward() rim/angle vs 手算公式，{sum(c.get('rows', 0) for c in checks['reward_equivalence'])} 行/pool）："
        + "；".join(f"seed {c['pool_seed']} rim|Δ|max={c.get('rim_max_abs_diff', float('nan')):.2e} "
                   f"angle|Δ|max={c.get('angle_max_abs_diff', float('nan')):.2e} {'PASS' if c.get('passed') else 'FAIL'}"
                   for c in checks["reward_equivalence"]),
        f"- 产物：{out_path}（含全部 per-seed 明细与脚本/配置/ckpt sha256）",
    ]
    print("\n" + "\n".join(md), flush=True)
    print(f"\n[calib] wrote {out_path}", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())