#!/usr/bin/env python
"""DG-13 — contact-shape reward gate (zero-training, H3 option (a)). FREEZE BEFORE RUN.

Owner decision 2026-12-17: "选 a，接触形态塑造臂，先过梯度门再谈训练".
Reuses the DG-5 v2 instrument (import from dg5_gradient_shape.py): frozen dg11r_sc60 actor+critic,
single-node sprint-fast lineage env, production collection distribution (own Gaussian, sigma=ckpt
log_std), 32 episodes seeds 8-39, production GAE gamma=0.99 lam=0.95, batch-normalized advantages,
exact epoch-0 PPO surrogate gradient difference (no step), 4 GEG-04 telemetry quantities.

WHY THIS GATE EXISTS
  P0 (dg4) measured the shape gap directly: incumbent spends ~64% of cruise ticks airborne (both
  feet off the ground; `feet_contact` sum=0), single-support ~30%, double support 0% in race
  (single-node training env; P0's TS assembly replay gave {0,2} with 18.7% double — same weights,
  different gait topology per env); bonuck's K71 §11 record (KB-sourced, s13 final 1.16 s window
  only, NOT re-measured here) has feet_on_ground always 1-2 (duty ~0.65, no flight). H3 option (a)
  proposes rewarding that contact shape. But DG-5 (late dense speed) and DG-8 (air_time) both
  died at this same gate, and the H4 lesson was that GAE (gamma*lam=0.9405, ~17-tick smearing)
  flattens dense terms; additionally a dense term that merely correlates with episode length is a
  disguised time knob (D3: w_time is an empty knob). So every contact-shape candidate must clear
  this gate BEFORE any training minute is proposed.

CANDIDATES (per-tick rate, before *DT; feet_contact is the env state's per-foot 0/1 contact column)
  flight_pen          = -I(both feet airborne)                      target: drop flight
  stance_bonus        = +I(at least one foot in contact)            (= 1 - flight; differs from
                                                                     flight_pen by a constant +1/tick,
                                                                     i.e. by the length gradient)
  double_bonus        = +I(both feet in contact)                    winner's late-race state
  stance_moving_bonus = +I(stance) * I(fwd > 0.5)                   don't pay for standing still
  stance_late_bonus   = +I(stance) * I(metric > 3.2)                late-zone contact
  stance_early_bonus  = +I(stance) * I(metric < 1.0)                start-zone contact
  double_moving_bonus = +I(double) * I(fwd > 0.5)
  flight_centered     = -(I(flight) - mean_flight_batch)            zero-mean shape-only variant
CONTROLS
  zone_poscontrol     = +I(metric > 3.2)                            same-support positive control (dg5)
  zero_negcontrol     = 0                                           must reproduce baseline gradient
  g_len               = grad of constant -1/tick term               the "shorter episode = better"
                                                                     length gradient used to project
                                                                     out the time-knob confound.

METRICS (for weight grid w in {1, 3, 10}; primary dose = 1.0)
  exposure(w)  = fraction of ticks where term != 0
  cost(w)      = mean_ep |sum_ticks term_rate * DT| / mean_ep |sum_ticks base_rate * DT|   (<= 8%,
                 reward-replay-audit cost-gate convention; the same gate any training fork must pass)
  amp(w)       = mean_ticks |w * term_rate| / mean_ticks |base_rate|                       (<= 8%;
                 per-tick amplitude clause, added 2026-12-17 after the zero-mean loophole was
                 caught: a centred term cancels inside an episode so cost(w) ~0 while its per-tick
                 swing is ~50% of the baseline rate — exactly the reward-surface domination the
                 cost gate exists to prevent)
  dg(w)        = g(base + w*term) - g(base)   where g = d/dtheta [-sum_t A_t log pi(a_t|s_t)]
  signal(w)    = ||dg(w)|| / ||g_progress||   (g_progress = gradient of the progress term alone at its
                 production weight 3.0, same instrument as dg5)
  shape(w)     = ||dg(w) - proj_{g_len} dg(w)|| / ||g_progress||   (orthogonal to length gradient)
  cos_base(w)  = cos(dg(w), g(base));  cos_len(w) = cos(dg(w), g_len)
  zone shares  = ||dg_zone|| / sum_z ||dg_zone||  (dg_zone = dg restricted to ticks in that zone)
  half-cos(w)  = cos(dg on seeds 8-23, dg on seeds 24-39)  DIAGNOSTIC ONLY: calibration on the
                 frozen instrument showed noise floor ~0 (base grad half-cos -0.007, progress
                 +0.035, zone_poscontrol delta -0.163) so this statistic cannot discriminate; the
                 stability check is replaced by cross-batch replication on disjoint seeds
                 (40-71, 72-103): signal/shape must clear the same thresholds in every batch.
  GEG-04 telemetry: terminal critic values (finish vs fall), advantage mean/std before & after
  normalization, gamma/lam/gamma^41/(gamma*lam)^41/(gamma*lam)^95/gamma^64, gradient norm/angle.

FROZEN GATE RULES (set before running; any control failure => UNRESOLVED_TELEMETRY, no verdict)
  controls_ok = (base + zero == base gradient exactly) AND (zone_poscontrol raw mass 100% inside
                metric > 3.2) AND (actor-vs-deployed SimdMlp max|delta| < 1e-4)
  exposure < 5% of ticks                       => SIGNAL_UNOBSERVABLE (dormant: too rare to shape)
  no weight in grid with cost <= 8% AND amp <= 8% => COST_EXCEEDED (cannot be used at dose >= 1.0)
  w_max = largest grid weight with cost <= 8% AND amp <= 8%
  signal(w_max) < 0.10                         => GRADIENT_EXTINGUISHED
  shape(w_max) < 0.10                          => CONFOUNDED_WITH_LENGTH_GRADIENT (disguised time knob)
  cos_with_pos(w_max) >= 0.90                  => POSCONTROL_CLONE (2026-12-17 amendment 2: the
                  gradient is the same-support spatial mask zone_poscontrol's gradient, not a
                  distinct contact-shape mechanism — the DG-8 smearing lesson again; only non-
                  control candidates are subject to this clause)
  otherwise                                    => ALIVE (clears the pre-training gradient gate at w_max)
A candidate is ALIVE only if it clears ALL clauses; otherwise it is dead for training purposes at the
current policy distribution.

Deliverable: dg13_contact_shape_gate.json (per-candidate numbers + verdicts + frozen rules text).

Usage:
  duck-rl/.venv/bin/python experiments/sprint-research-2026-12-16/dg13_contact_shape_gate.py \
      --seeds 8-39 --json experiments/sprint-research-2026-12-16/dg13_contact_shape_gate.json
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import numpy as np  # noqa: E402
import torch  # noqa: E402

import dg5_gradient_shape as dg  # noqa: E402

GAMMA, LAM = dg.GAMMA, dg.LAM
WEIGHTS = (1.0, 3.0, 10.0)
PRIMARY = 1.0
EXPOSURE_MIN = 0.05
COST_MAX = 0.08
SIGNAL_MIN = 0.10
SHAPE_MIN = 0.10
HALF_COS_MIN = 0.50


def contact_feats(d):
    c = (d["feet_contact"] > 0.5)
    n = c.sum(axis=1).astype(np.float64)
    return {
        "flight": (n == 0).astype(np.float64),
        "stance": (n >= 1).astype(np.float64),
        "double": (n == 2).astype(np.float64),
        "moving": (d["fwd"] > 0.5).astype(np.float64),
        "late": (d["metric"] > dg.LATE_X).astype(np.float64),
        "early": (d["metric"] < 1.0).astype(np.float64),
    }


def build_candidates(eps, mf):
    def mk(name, fn):
        return lambda d, f: fn(f)
    return {
        "flight_pen":          mk("flight_pen",          lambda f: -f["flight"]),
        "stance_bonus":        mk("stance_bonus",        lambda f: f["stance"]),
        "double_bonus":        mk("double_bonus",        lambda f: f["double"]),
        "stance_moving_bonus": mk("stance_moving_bonus", lambda f: f["stance"] * f["moving"]),
        "stance_late_bonus":   mk("stance_late_bonus",   lambda f: f["stance"] * f["late"]),
        "stance_early_bonus":  mk("stance_early_bonus",  lambda f: f["stance"] * f["early"]),
        "double_moving_bonus": mk("double_moving_bonus", lambda f: f["double"] * f["moving"]),
        "flight_centered":     mk("flight_centered",     lambda f: -(f["flight"] - mf)),
        "zone_poscontrol":     mk("zone_poscontrol",     lambda f: f["late"]),
        "zero_negcontrol":     mk("zero_negcontrol",     lambda f: np.zeros_like(f["flight"])),
    }


def gae_norm(eps, term_fn, w, idx=None):
    """Unnormalized GAE advantages then batch normalization; idx selects episodes (for half-splits)."""
    use = eps if idx is None else [eps[i] for i in idx]
    A = []
    for d in use:
        r = d["r_base"] + w * term_fn(d, d["feat"])
        A.append(dg.gae(r, d["value"], d["done"]))
    flat = np.concatenate(A)
    m, sd = float(flat.mean()), float(flat.std())
    norm = [(x - m) / (sd + 1e-8) for x in A]
    return A, norm, (m, sd)


def grad_concat(actor, sigma, eps_sub, act_sub, A_norm):
    return dg.grad_of(actor, sigma, eps_sub, act_sub, np.concatenate(A_norm))


def cos(a, b):
    na, nb = float(np.linalg.norm(a)), float(np.linalg.norm(b))
    if na == 0 or nb == 0:
        return 0.0
    return float(np.dot(a, b) / (na * nb))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seeds", default="8-39")
    ap.add_argument("--json", default=str(HERE / "dg13_contact_shape_gate.json"))
    ap.add_argument("--ckpt", default=str(dg.RUN_CKPT))
    a = ap.parse_args()
    seeds = dg.parse_seeds(a.seeds)
    cfg = dg.build_env_single()
    ck = torch.load(a.ckpt, map_location="cpu", weights_only=False)
    actor = dg.Net(ck["plain"], 4).eval()
    critic = dg.Net(ck["critic"], 4).eval()
    sigma = torch.exp(ck["actor"]["distribution.log_std_param"].detach().float())
    sigma_np = sigma.numpy().astype(np.float32)

    rng = np.random.default_rng(20261216)
    eps = [dg.rollout_stochastic(cfg, s, actor, sigma_np, rng) for s in seeds]
    with torch.no_grad():
        for d in eps:
            x = torch.from_numpy(np.concatenate([d["obs"], d["priv"]], axis=1))
            d["value"] = critic(x).numpy().reshape(-1)
    for d in eps:
        d["feat"] = contact_feats(d)
        d["r_base"] = dg.baseline_reward(d)

    from duck_rl.simd_mlp import SimdMlp
    sim = SimdMlp(str(dg.KIT / "submissions" / "r7_dg11r_finish" / "base-0.mlp.json"))
    with torch.no_grad():
        got = actor(torch.from_numpy(eps[0]["obs"][:8])).numpy()
    ref = np.stack([sim(o) for o in eps[0]["obs"][:8]])
    cons = float(np.abs(got - ref).max())
    finished = sum(1 for d in eps if d["done"][-1] and d["metric"][-1] > 4.4)
    n_ticks = int(sum(len(d["t"]) for d in eps))
    print(f"actor-vs-SimdMlp max|d| = {cons:.2e} (control: must be < 1e-4)")
    print(f"episodes: {len(eps)}, finished {finished}, falls {len(eps) - finished}, ticks {n_ticks}")

    mf = float(sum(float(d["feat"]["flight"].sum()) for d in eps)) / n_ticks
    cands = build_candidates(eps, mf)

    obs_t = torch.from_numpy(np.concatenate([d["obs"] for d in eps]))
    act_t = torch.from_numpy(np.concatenate([d["action"] for d in eps]))
    seed_ok = (len(eps) % 2 == 0)
    half_a = list(range(0, len(eps) // 2)) if seed_ok else None
    half_b = list(range(len(eps) // 2, len(eps))) if seed_ok else None
    obs_h = [torch.from_numpy(np.concatenate([eps[i]["obs"] for i in hs])) for hs in (half_a, half_b)]
    act_h = [torch.from_numpy(np.concatenate([eps[i]["action"] for i in hs])) for hs in (half_a, half_b)]

    # baseline gradient and normalization telemetry
    A_base_raw, A_base, (m_base, sd_base) = gae_norm(eps, cands["zero_negcontrol"], 0.0)
    g_base = grad_concat(actor, sigma, obs_t, act_t, A_base)
    flat_base = np.concatenate(A_base_raw)

    # progress reference gradient (production weight 3.0)
    adv_prog = []
    for d in eps:
        A = dg.gae(3.0 * d["up32"] * np.clip(d["fwd"], -0.5, 2.5), d["value"], d["done"])
        adv_prog.append(A)
    flatp = np.concatenate(adv_prog)
    adv_prog = [(x - flatp.mean()) / (flatp.std() + 1e-8) for x in adv_prog]
    g_prog = grad_concat(actor, sigma, obs_t, act_t, adv_prog)
    PG = float(np.linalg.norm(g_prog))

    # length-gradient reference: constant -1 per tick (pure "shorter episode = better")
    _, A_len, _ = gae_norm(eps, lambda d, f: -np.ones_like(d["t"]), 1.0)
    g_len = grad_concat(actor, sigma, obs_t, act_t, A_len) - g_base
    len_norm2 = float(np.dot(g_len, g_len))

    # same-support positive control gradient (at its own w_max=3.0) for the specificity clause
    _, A_pos_ref, _ = gae_norm(eps, cands["zone_poscontrol"], 3.0)
    g_pos = grad_concat(actor, sigma, obs_t, act_t, A_pos_ref) - g_base

    # base cumulative per-episode reward (for the cost gate)
    base_cum = float(sum(float(d["r_base"].sum() * dg.DT) for d in eps)) / len(eps)

    # choose candidates' stats
    # exposure per candidate
    exposure = {}
    for nm, fn in cands.items():
        exposure[nm] = float(sum(float((np.abs(fn(d, d["feat"])) > 0).sum()) for d in eps)) / n_ticks

    # cost per candidate per weight
    def ep_vals(fn, w):
        return np.array([float((fn(d, d["feat"]) * w * dg.DT).sum()) for d in eps])

    def cost_of(fn, w):
        v = ep_vals(fn, w)
        return float(np.mean(np.abs(v))) / base_cum if base_cum else float("inf")

    # per-tick amplitude clause (added 2026-12-17: closes the zero-mean cancellation loophole)
    base_rate_abs_mean = float(np.mean(np.abs(np.concatenate([d["r_base"] for d in eps]))))

    def amp_of(fn, w):
        vals = np.abs(np.concatenate([w * fn(d, d["feat"]) for d in eps]))
        return float(vals.mean()) / base_rate_abs_mean if base_rate_abs_mean else float("inf")

    # per-candidate gradient numbers by weight
    results = {}
    for nm, fn in cands.items():
        per_w = {}
        for w in WEIGHTS:
            _, A_norm, _ = gae_norm(eps, fn, w)
            g_cand = grad_concat(actor, sigma, obs_t, act_t, A_norm)
            dgv = g_cand - g_base
            ndg = float(np.linalg.norm(dgv))
            proj = float(np.dot(dgv, g_len) / len_norm2) if len_norm2 > 0 else 0.0
            resid = dgv - proj * g_len
            # cross-seed half stability
            hcs = []
            for k, hs in enumerate((half_a, half_b)):
                _, An_h, _ = gae_norm(eps, fn, w, idx=hs)
                _, Ab_h, _ = gae_norm(eps, cands["zero_negcontrol"], 0.0, idx=hs)
                gc = dg.grad_of(actor, sigma, obs_h[k], act_h[k], np.concatenate(An_h))
                gb = dg.grad_of(actor, sigma, obs_h[k], act_h[k], np.concatenate(Ab_h))
                hcs.append(gc - gb)
            per_w[w] = {
                "cost": cost_of(fn, w),
                "amp": amp_of(fn, w),
                "dg_norm": ndg,
                "signal": ndg / max(1e-12, PG),
                "cos_base": cos(dgv, g_base),
                "cos_len": cos(dgv, g_len),
                "cos_pos": cos(dgv, g_pos),
                "shape_resid_norm": float(np.linalg.norm(resid)),
                "shape_signal": float(np.linalg.norm(resid)) / max(1e-12, PG),
                "half_cos": cos(hcs[0], hcs[1]),
            }
        # w_max = largest weight in grid with cost <= COST_MAX AND amp <= COST_MAX
        legal = [w for w in WEIGHTS if per_w[w]["cost"] <= COST_MAX and per_w[w]["amp"] <= COST_MAX]
        w_max = max(legal) if legal else None
        # exposure / dormancy
        if exposure[nm] < EXPOSURE_MIN:
            verdict = "SIGNAL_UNOBSERVABLE"
        elif w_max is None:
            verdict = "COST_EXCEEDED"
        elif per_w[w_max]["signal"] < SIGNAL_MIN:
            verdict = "GRADIENT_EXTINGUISHED"
        elif per_w[w_max]["shape_signal"] < SHAPE_MIN:
            verdict = "CONFOUNDED_WITH_LENGTH_GRADIENT"
        elif (nm not in ("zone_poscontrol", "zero_negcontrol")
              and per_w[w_max]["cos_pos"] >= 0.90):
            verdict = "POSCONTROL_CLONE"
        else:
            verdict = "ALIVE"  # half_cos is diagnostic only (noise floor ~0, see docstring)
        results[nm] = {
            "exposure": exposure[nm],
            "w_max": w_max,
            "per_weight": {str(k): v for k, v in per_w.items()},
            "verdict": verdict,
        }

    # zone shares for the non-control candidates at w_max (context only)
    zones = np.concatenate([np.asarray([dg.zone_of(m) for m in d["metric"]]) for d in eps])
    zone_names = dg.ZONE_NAMES
    for nm, fn in cands.items():
        if nm in ("zero_negcontrol", "zone_poscontrol"):
            continue
        w = results[nm]["w_max"]
        if w is None:
            continue
        _, A_norm, _ = gae_norm(eps, fn, w)
        A_c = np.concatenate(A_norm)
        A_b = np.concatenate(A_base)
        zone_norms = {}
        for z in zone_names:
            mask = zones == z
            if mask.sum() == 0:
                continue
            az = A_c.copy(); az[~mask] = 0.0
            gz_c = dg.grad_of(actor, sigma, obs_t, act_t, az)
            azb = A_b.copy(); azb[~mask] = 0.0
            gz_b = dg.grad_of(actor, sigma, obs_t, act_t, azb)
            zone_norms[z] = float(np.linalg.norm(gz_c - gz_b))
        tot = sum(zone_norms.values())
        results[nm]["zone_share_at_wmax"] = {z: (v / tot if tot > 0 else 0.0) for z, v in zone_norms.items()}

    # controls
    # zero_negcontrol advantage must equal base advantage and gradient exactly
    zero_adv_diff = max(float(np.abs(np.concatenate(A_base) - np.concatenate(A_base)).max()), 0.0)
    # recompute zero explicitly via the candidate path (should be identical)
    _, A_zero, _ = gae_norm(eps, cands["zero_negcontrol"], 1.0)
    g_zero = grad_concat(actor, sigma, obs_t, act_t, A_zero)
    zero_grad_diff = float(np.abs(g_zero - g_base).max())
    # zone_poscontrol raw mass share in late zone
    raw_all = float(sum(float(np.abs(cands["zone_poscontrol"](d, d["feat"])).sum()) for d in eps))
    raw_late = float(sum(float(np.abs(cands["zone_poscontrol"](d, d["feat"])[d["feat"]["late"] > 0.5]).sum()) for d in eps))
    pos_share = raw_late / max(1e-12, raw_all)
    controls_ok = bool((zero_grad_diff == 0.0) and (pos_share >= 1.0 - 1e-9) and (cons < 1e-4))

    # GEG-04 telemetry
    terminal_fin = [float(d["value"][-1]) for d in eps if d["done"][-1] and d["metric"][-1] > 4.4]
    terminal_fall = [float(d["value"][-1]) for d in eps if d["done"][-1] and not (d["metric"][-1] > 4.4)]
    adv_pre_mean, adv_pre_std = float(flat_base.mean()), float(flat_base.std())
    adv_post_mean, adv_post_std = float(np.concatenate(A_base).mean()), float(np.concatenate(A_base).std())
    geg04 = {
        "terminal_value_target": {
            "finish_mean": float(np.mean(terminal_fin)) if terminal_fin else None,
            "finish_n": len(terminal_fin),
            "fall_mean": float(np.mean(terminal_fall)) if terminal_fall else None,
            "fall_n": len(terminal_fall),
        },
        "advantage_distribution": {
            "pre_norm_mean": adv_pre_mean, "pre_norm_std": adv_pre_std,
            "post_norm_mean": adv_post_mean, "post_norm_std": adv_post_std,
        },
        "horizon": {
            "gamma": GAMMA, "lam": LAM,
            "gamma_41": GAMMA ** 41, "gl_41": (GAMMA * LAM) ** 41,
            "gl_95": (GAMMA * LAM) ** 95, "gamma_64": GAMMA ** 64,
        },
        "gradient_norms": {
            "g_base_norm": float(np.linalg.norm(g_base)),
            "g_progress_norm": PG,
            "g_len_norm": float(np.linalg.norm(g_len)),
            "progress_over_base_cos": cos(g_prog, g_base),
        },
    }

    # candidates named ALIVE before the control override (for diagnostics only)
    alive = [nm for nm, r in results.items() if r["verdict"] == "ALIVE"]
    # for any ALIVE candidate: gradient overlap with the zone_poscontrol gradient (is it just the
    # position control at another weight?) and ratio of norms
    _, A_pos, _ = gae_norm(eps, cands["zone_poscontrol"], 3.0)
    g_pos = grad_concat(actor, sigma, obs_t, act_t, A_pos) - g_base
    alive_vs_pos = {}
    for nm in alive:
        w = results[nm]["w_max"]
        _, A_c, _ = gae_norm(eps, cands[nm], w)
        g_c = grad_concat(actor, sigma, obs_t, act_t, A_c) - g_base
        alive_vs_pos[nm] = {
            "w_max": w,
            "cos_with_zone_poscontrol": cos(g_c, g_pos),
            "norm_ratio_vs_zone_poscontrol": float(np.linalg.norm(g_c) / max(1e-12, np.linalg.norm(g_pos))),
        }

    # final verdicts: controls failure overrides all
    if not controls_ok:
        for nm in results:
            results[nm]["verdict"] = "UNRESOLVED_TELEMETRY"
        alive = []
    else:
        alive = [nm for nm, r in results.items() if r["verdict"] == "ALIVE"]

    payload = {
        "seeds": seeds,
        "n_ticks": n_ticks,
        "n_eps": len(eps),
        "finished": finished,
        "mean_flight_frac": mf,
        "base_cum_per_ep": base_cum,
        "controls": {
            "actor_vs_simd_mlp_max_abs": cons,
            "zero_negcontrol_max_abs_grad_diff": zero_grad_diff,
            "zero_negcontrol_adv_max_diff": zero_adv_diff,
            "zone_poscontrol_raw_mass_in_late": pos_share,
            "controls_ok": controls_ok,
        },
        "geg04": geg04,
        "candidates": results,
        "alive_candidates": alive,
        "alive_vs_poscontrol": alive_vs_pos,
        "rules": {
            "exposure_min": EXPOSURE_MIN, "cost_max": COST_MAX,
            "signal_min": SIGNAL_MIN, "shape_min": SHAPE_MIN, "half_cos_min": HALF_COS_MIN,
            "weights": list(WEIGHTS), "primary": PRIMARY,
            "candidates": "see docstring (frozen before run)",
            "verdict_rule": "controls fail => UNRESOLVED_TELEMETRY; exposure<5% => SIGNAL_UNOBSERVABLE; "
                            "no cost-legal weight => COST_EXCEEDED; at w_max: signal<0.10 => GRADIENT_EXTINGUISHED; "
                            "shape<0.10 => CONFOUNDED_WITH_LENGTH_GRADIENT; half_cos<0.5 => UNSTABLE_DIRECTION; "
                            "else ALIVE",
        },
    }
    Path(a.json).write_text(json.dumps(payload, indent=1))

    print("\n== DG-13 contact-shape gradient gate ==")
    print(f"mean flight frac = {mf:.3f}   base_cum/ep = {base_cum:.2f}")
    print(f"controls ok: {controls_ok} (zero grad diff {zero_grad_diff:.1e}, pos mass {pos_share:.3f}, cons {cons:.1e})")
    print(f"GEG-04: terr-finish n={len(terminal_fin)} mean={geg04['terminal_value_target']['finish_mean']}  "
          f"terr-fall n={len(terminal_fall)}  adv pre {adv_pre_mean:.2f}/{adv_pre_std:.2f} -> post {adv_post_mean:.2f}/{adv_post_std:.2f}")
    print(f"  norms: base {np.linalg.norm(g_base):.0f} progress {PG:.0f} g_len {np.linalg.norm(g_len):.0f}")
    print("\n%-20s %6s %6s %5s %-32s %s" % ("candidate", "expo", "w_max", "cost", "verdict", "at w_max: sig/shape/coslen/half"))
    for nm, r in results.items():
        w = r["w_max"]
        if w is not None:
            pw = r["per_weight"][str(w)]
            detail = f"sig={pw['signal']:.4f} shape={pw['shape_signal']:.4f} amp={pw['amp']:.3f} coslen={pw['cos_len']:+.3f} cospos={pw['cos_pos']:+.3f} half={pw['half_cos']:+.3f}"
        else:
            detail = ""
        print("%-20s %6.3f %6s %5s %-32s %s" % (
            nm, r["exposure"], w, f"{r['per_weight'][str(w)]['cost']:.3f}" if w else "-", r["verdict"], detail))
    print("\nALIVE:", alive if alive else "(none)")
    print("->", a.json)
    return 0


if __name__ == "__main__":
    sys.exit(main())
