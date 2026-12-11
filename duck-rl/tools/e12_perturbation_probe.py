"""E12 T2 — zero-training perturbation / neighborhood-reachability probe (contract §6 T2).

Question: after a smooth, in-bounds action perturbation inside the 0.4–0.8 s start window,
does the trained gait
  (a) snap back to its slow gait  -> H3: the CURRENT policy is locked in a local basin (a faster gait
      exists but needs a different policy/params; A/C invalid), or
  (b) sustain a faster start      -> H1/H2: a faster gait is reachable but not rewarded (A can help).

Method: replay a 14-D policy with a low-dim smooth residual
        delta(k) = sin(pi*(k-k0)/(k1-k0)) * sum_j c_j u_j   (u_j fixed orthonormal basis,
        |action| <= ACT_CLIP=5.0); search c by CEM on OPT seeds, validate the best c on HELD-OUT
        seeds, and log servo saturation (atlim) + falls. Negative control: a random, unoptimised c
        must not beat the CEM optimum.

Zero training: only replays the frozen policy. Reuses tools/m0_replay.py's env + replay loop.

Usage:
  uv run python tools/e12_perturbation_probe.py --submission submissions/r38_sprint_sn3 \
    --config configs/sprint/sn_chain.py --opt-seeds 3,7 --val-seeds 11,19,23,29 --its 5 --pop 10 \
    --json home/e12_perturbation.json
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE / "tools"))

import numpy as np  # noqa: E402

import train  # noqa: E402
from duck_rl.duel import load_runner  # noqa: E402
from duck_rl.env import DT, columns, make_env  # noqa: E402
from lab.duck import ACT_CLIP, LAYOUT  # noqa: E402
from m0_replay import replay_one  # noqa: E402

T0, T1 = 0.4, 0.8                 # perturbation window (§6 T2)
POST = (1.2, 2.0)                 # steady-state post-window (after the T1=0.8 transient) — the verdict window
TRANSIENT = (0.8, 1.6)            # the rebound transient — reported, NOT used for the verdict
K0, K1 = int(round(T0 / DT)), int(round(T1 / DT))
FINISH_MISS = 29.9
FALL_PENALTY = -10.0


def _vx(rec: dict, lo: float, hi: float) -> float:
    t, dm = rec["t"], rec["dmetric"]
    m = (t >= lo) & (t <= hi)
    return float(np.mean(dm[m]) / DT) if int(m.sum()) >= 2 else float("nan")


def sustained(rec: dict) -> dict:
    post_vx = _vx(rec, *POST)           # steady-state: the "sustained" test
    transient_vx = _vx(rec, *TRANSIENT)  # rebound transient: report only
    win_vx = _vx(rec, T0, T1)           # inside the perturbation
    ft = float(rec["finish_t"][-1])
    finished = bool(ft < FINISH_MISS)
    fell = bool((rec["fell"] > 0.5).any())
    m = (rec["t"] >= POST[0]) & (rec["t"] <= POST[1])
    atlim = float(np.mean(rec["atlim"][m])) if int(m.sum()) >= 1 else float("nan")
    return {"post_vx": post_vx, "transient_vx": transient_vx, "window_vx": win_vx,
            "finish_t": ft if finished else float("nan"),
            "finished": finished, "fell": fell, "atlim_post": atlim}


def make_filter(c, U):
    """Low-dim smooth action residual inside [T0,T1]; clip to ±ACT_CLIP (the env clips again)."""
    c = np.asarray(c, dtype=np.float64)
    A = np.asarray(U, dtype=np.float64).T @ c
    def f(k: int, raw: np.ndarray):
        if K0 <= k <= K1:
            return np.clip(raw + np.sin(np.pi * (k - K0) / (K1 - K0)) * A, -ACT_CLIP, ACT_CLIP)
        return raw
    return f


def run(env_cfg, runner, cols, fell_i, seed, c, U):
    return replay_one(env_cfg, runner, cols, fell_i, seed, action_filter=make_filter(c, U))


def fitness(env_cfg, runner, cols, fell_i, seeds, c, U):
    vals = []
    for s in seeds:
        m = sustained(run(env_cfg, runner, cols, fell_i, s, c, U))
        vals.append(m["post_vx"] if (m["finished"] and not m["fell"]) else FALL_PENALTY)
    return float(np.mean(vals))


def basis(env_cfg, runner, cols, fell_i, seed, D, rng):
    """u0 = unit mean action over [T0,T1] (the 'go' direction); u1.. = random orthonormal complement."""
    acts = []
    def rec(k, raw):
        if K0 <= k <= K1:
            acts.append(np.asarray(raw).copy())
        return raw
    replay_one(env_cfg, runner, cols, fell_i, seed, action_filter=rec)
    a = np.asarray(acts)
    u0 = a.mean(0) if a.size else np.ones(14)
    u0 = u0 / (np.linalg.norm(u0) + 1e-9)
    if a.size:
        print(f"[basis] action over window: |mean| {np.abs(a.mean(0)).mean():.3f} "
              f"std {a.std(0).mean():.3f} |max| {np.abs(a).max():.3f}", flush=True)
    B = [u0]
    while len(B) < D:
        v = rng.normal(size=14)
        for b in B:
            v = v - float(v @ b) * b
        n = np.linalg.norm(v)
        if n > 1e-6:
            B.append(v / n)
    return np.array(B, dtype=np.float32)


def cem(env_cfg, runner, cols, fell_i, opt_seeds, U, its, pop, c_max, rng):
    D = U.shape[0]
    mu, sigma = np.zeros(D), np.full(D, c_max / 2)
    best_c, best_s = np.zeros(D), -1e9
    for it in range(its):
        cand = np.clip(rng.normal(mu, sigma, size=(pop, D)), -c_max, c_max)
        scores = np.array([fitness(env_cfg, runner, cols, fell_i, opt_seeds, c, U) for c in cand])
        elite = cand[np.argsort(scores)[-max(2, pop // 4):]]
        mu, sigma = elite.mean(0), elite.std(0) + 1e-2
        j = int(np.argmax(scores))
        if scores[j] > best_s:
            best_c, best_s = cand[j].copy(), float(scores[j])
        print(f"  [cem] it{it+1} best {scores[j]:+.4f} (global {best_s:+.4f}) "
              f"mu={np.round(mu, 2).tolist()}", flush=True)
    return best_c, best_s


def summarize(recs):
    if isinstance(recs, dict):
        recs = list(recs.values())
    m = [sustained(r) for r in recs]
    return {
        "n": len(m),
        "post_vx_mean": float(np.nanmean([x["post_vx"] for x in m])),
        "transient_vx_mean": float(np.nanmean([x["transient_vx"] for x in m])),
        "window_vx_mean": float(np.nanmean([x["window_vx"] for x in m])),
        "finish_t_mean": float(np.nanmean([x["finish_t"] for x in m])),
        "finished": int(sum(x["finished"] for x in m)),
        "falls": int(sum(x["fell"] for x in m)),
        "atlim_post_mean": float(np.nanmean([x["atlim_post"] for x in m])),
    }


def traj_divergence(rb: dict, rp: dict) -> float:
    """L2 divergence of the (x,y) trajectories over their common length: a positive control that
    the perturbation actually moves the duck (not absorbed by the controller)."""
    n = min(len(rb["x"]), len(rp["x"]))
    if n < 2:
        return float("nan")
    dx = rp["x"][:n] - rb["x"][:n]
    dy = rp["y"][:n] - rb["y"][:n]
    return float(np.sqrt(np.mean(dx * dx + dy * dy)))


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--submission", required=True)
    ap.add_argument("--config", required=True)
    ap.add_argument("--program", default=None)
    ap.add_argument("--opt-seeds", default="3,7")
    ap.add_argument("--val-seeds", default="11,19,23,29")
    ap.add_argument("--its", type=int, default=5)
    ap.add_argument("--pop", type=int, default=10)
    ap.add_argument("--dim", type=int, default=4)
    ap.add_argument("--c-max", type=float, default=1.5)
    ap.add_argument("--t0", type=float, default=0.4, help="perturbation window start (s)")
    ap.add_argument("--t1", type=float, default=0.8, help="perturbation window end (s)")
    ap.add_argument("--seed", type=int, default=0, help="CEM random seed")
    ap.add_argument("--json", default=None)
    a = ap.parse_args()

    # re-derive the window-dependent globals so --t0/--t1 shift POST/TRANSIENT with the window
    global T0, T1, K0, K1, POST, TRANSIENT
    T0, T1 = a.t0, a.t1
    K0, K1 = int(round(T0 / DT)), int(round(T1 / DT))
    POST = (T1 + 0.4, T1 + 1.2)            # steady-state verdict window: 0.4 s past T1
    TRANSIENT = (T1, T1 + 0.8)             # rebound transient: report only

    cfg_path = Path(a.config).resolve()
    cfg_mod = train.load_config(cfg_path)
    if callable(getattr(cfg_mod, "after_set", None)):
        cfg_mod.after_set()
    challenge = train.config_challenge(cfg_mod, cfg_path)
    prog_path = train.resolve(a.program or cfg_mod.PROGRAM)
    compiled = train.compile_program(challenge, prog_path,
                                     HERE / "home" / "e12_perturbation" / f"compiled-{Path(prog_path).stem}.json")
    env_cfg = train.env_config(cfg_mod, challenge, compiled)
    runner = load_runner((Path(a.submission) / "policy.mlp.json").resolve())

    probe = make_env(env_cfg, 0)
    cols = columns(probe.info)
    fell_i = LAYOUT["fell"][0]
    bar = float((probe.info.get("finish") or probe.info.get("success") or {}).get("metric_at_least", float("nan")))
    del probe

    opt = [int(s) for s in a.opt_seeds.split(",")]
    val = [int(s) for s in a.val_seeds.split(",")]
    rng = np.random.default_rng(a.seed)
    dummy_U = np.eye(14, dtype=np.float32)[:a.dim]   # c=0 -> A=0, so U is irrelevant for the baseline

    print(f"{a.submission}: opt {opt} val {val} dim {a.dim} pop {a.pop} its {a.its} c_max {a.c_max}", flush=True)

    # baseline (identity filter: c=0)
    vb = {s: run(env_cfg, runner, cols, fell_i, s, np.zeros(a.dim), dummy_U) for s in val}
    sb = summarize(vb)
    print(f"[baseline] {sb}", flush=True)

    # basis + CEM
    U = basis(env_cfg, runner, cols, fell_i, opt[0], a.dim, rng)
    print(f"[basis] u0 from opt seed {opt[0]}", flush=True)
    best_c, best_score = cem(env_cfg, runner, cols, fell_i, opt, U, a.its, a.pop, a.c_max, rng)

    # validation on held-out seeds + random negative control + positive control
    va = {s: run(env_cfg, runner, cols, fell_i, s, best_c, U) for s in val}
    c_rand = rng.uniform(-a.c_max, a.c_max, a.dim)
    vr = {s: run(env_cfg, runner, cols, fell_i, s, c_rand, U) for s in val}
    # positive control: a large, deliberately non-optimal perturbation MUST move the trajectory,
    # else "no faster start" is search inefficacy, not H3.
    c_pos = np.full(a.dim, a.c_max)
    vp = {s: run(env_cfg, runner, cols, fell_i, s, c_pos, U) for s in val}
    sa, sr, sp = summarize(va), summarize(vr), summarize(vp)
    max_div = float(np.nanmax([traj_divergence(vb[s], vp[s]) for s in val])) if val else 0.0
    efficacy_pass = (sp["falls"] > sb["falls"]) or (max_div > 0.05)

    print("\n=== T2 result ===")
    print(f"c_best = {np.round(best_c, 3).tolist()}  (CEM opt fitness {best_score:+.4f})")
    print(f"c_rand = {np.round(c_rand, 3).tolist()}")
    print(f"[pos-control] c={np.round(c_pos, 2).tolist()} falls {sp['falls']}/{sp['n']} "
          f"max traj L2 {max_div:.3f} -> search efficacy {'PASS' if efficacy_pass else 'FAIL'}")

    print(f"{'':<14}{'post_vx':>9}{'transient':>10}{'window_vx':>10}{'finish_t':>10}{'fin':>5}{'fall':>5}{'atlim':>8}")
    for name, s in [("baseline", sb), ("CEM best", sa), ("random ctrl", sr), ("pos-control", sp)]:
        print(f"{name:<14}{s['post_vx_mean']:>9.3f}{s['transient_vx_mean']:>10.3f}{s['window_vx_mean']:>10.3f}"
              f"{s['finish_t_mean']:>10.3f}{s['finished']:>5}{s['falls']:>5}{s['atlim_post_mean']:>8.3f}")

    d_post = sa["post_vx_mean"] - sb["post_vx_mean"]
    d_ft = sa["finish_t_mean"] - sb["finish_t_mean"]
    print(f"\nΔ (CEM - baseline): post_vx (steady {POST[0]}-{POST[1]}s) {d_post:+.3f} m/s, "
          f"finish_t {d_ft:+.3f} s")
    if not efficacy_pass:
        verdict = ("H3 NOT ESTABLISHED (search ineffective: the perturbation is absorbed; "
                   "cannot separate 'residual absorbed' from 'attractor rebound')")
    elif sa["falls"] > sb["falls"] + 1:
        verdict = "PERTURBATION DESTABILISES (falls) — cannot read H1/H2 vs H3"
    elif d_post >= 0.10 and d_ft < -0.02:
        verdict = "SUSTAINED FASTER START REACHABLE (H1/H2): A can help"
    elif abs(d_post) < 0.05 and abs(d_ft) < 0.05:
        verdict = ("SNAPS BACK TO LOCAL BASIN (H3): the CURRENT policy is locked in a local basin; "
                   "a faster gait needs a different policy/params (A/C invalid)")
    else:
        verdict = "MIXED / WEAK — re-run with more seeds or a larger perturbation"
    print(f"VERDICT: {verdict}")

    if a.json:
        out = {"submission": a.submission, "config": str(cfg_path), "opt_seeds": opt, "val_seeds": val,
               "dim": a.dim, "population": a.pop, "iterations": a.its, "c_max": a.c_max,
               "best_c": best_c.tolist(), "best_fitness": best_score, "random_c": c_rand.tolist(),
               "baseline": sb, "cem_best": sa, "random_ctrl": sr, "pos_control": sp,
               "search_efficacy": efficacy_pass, "pos_traj_l2": max_div, "verdict": verdict,
               "episodes": {"baseline": {str(s): sustained(vb[s]) for s in val},
                            "cem_best": {str(s): sustained(va[s]) for s in val},
                            "random_ctrl": {str(s): sustained(vr[s]) for s in val},
                            "pos_control": {str(s): sustained(vp[s]) for s in val}}}
        Path(a.json).parent.mkdir(parents=True, exist_ok=True)
        Path(a.json).write_text(json.dumps(out, indent=1))
        print(f"-> {a.json}")
    return 0


if __name__ == "__main__":
    sys.exit(main())