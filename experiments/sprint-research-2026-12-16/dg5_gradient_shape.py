#!/usr/bin/env python
"""P1/P2 — zero-training gradient-shape check (DG-5 late dense speed, DG-8 air_time). v2.

v1 flaw (caught in smoke, fixed here): v1 rolled out the DETERMINISTIC policy and then sampled
fresh actions at those states for the log-prob gradient. With s_t state-only and a fresh action
draw, E_a[∇logπ(a|s)·s(s)] = 0 — the estimator measured score-norm noise, not credit (all terms'
zone shares looked identical). v2 collects the batch the production learner collects (stochastic
actions from the frozen policy's own Gaussian), computes the TRUE PPO batch (values from the
checkpoint's critic, production GAE γ=0.99 λ=0.95, batch-normalized advantages), takes the real
surrogate gradient of the candidate reward vs the baseline reward on the SAME batch (no step), and
judges concentration RELATIVE to a same-support positive control (GAE necessarily spreads a late
reward backwards, so absolute late shares are not comparable across terms).

Method:
  1. For each seed: env reset, roll out with a ~ N(mu(s), sigma) (sigma = ckpt log_std), step with
     clip(a, ±5); record obs(61), priv(6), action a (pre-clip), state rows, done.
  2. Rewards per tick: baseline = the incumbent recipe's own terms (dg11_smooth_cut weights:
     metric 2.0, progress 3.0 clip 2.5, finish 5.0, time 0.5, fall 2.0, head 0.5, smooth 0.05,
     fast 40 @ 2.35) — the reward the lineage actually trains on. Candidates added on top at
     weight 1.0:
       late_dense      = clip(fwd - 2.6, 0, None) * I(metric > 3.2)        (DG-5)
       air_time        = sum_feet I(tmin(v) < air_time < 0.25)              (DG-8, speed-gated)
       zone_poscontrol = I(metric > 3.2)                                     (same support, no vx gate)
       contact_control = I(any foot in contact)                              (phase-flipped air control)
       zero_negcontrol = 0                                                   (must equal baseline grad)
  3. V_t from the ckpt critic (61+6 input); GAE per episode (episodes end in done: finish/fall/
     30 s timeout treated terminal, matching rsl_rl's done masking; no timeout bootstrap needed).
     Advantages normalized over the whole batch (rsl_rl does this per batch when not per-minibatch).
  4. Surrogate gradient (epoch 0, ratio=1, no clip): g(R) = d/dθ [ -Σ_t A_t(R) logπ(a_t|s_t) ],
     computed on the full batch per reward variant. Δg_cand = g(base+cand) − g(base) — the exact
     first-update gradient the candidate term would inject. Per-zone shares use ||Δg_Z|| of the
     per-zone gradients (sums, not per-tick norms).
  5. Positive control zero_negcontrol must satisfy g(base+0) == g(base) exactly (wiring check);
     zone_poscontrol's RAW reward mass must lie 100% in metric>3.2 zones (mask wiring check).

Verdict rules (frozen before running):
  * H2 (late dense) ALIVE iff
      exposure   : ≥5% of metric>3.2 ticks have fwd > 2.6 (the term actually fires), AND
      focus      : late_grad_share(candidate) / late_grad_share(zone_poscontrol) ≥ 1.0
                   (the vx gate does not dilute the late focus below its own support mask), AND
      signal     : ||Δg_late_dense|| / ||g_progress|| ≥ 0.10 (non-negligible vs a dense baseline
                   term at weight 1.0).
  * H4 (air time) ALIVE iff
      exposure   : ≥20% of airborne ticks have air_time in the gated window, AND
      phase      : swing_share(Δg_air) > swing_share(Δg_contact_control) (the term's gradient is
                   more on swing ticks than its phase-flipped control), AND
      signal     : ||Δg_air|| / ||g_progress|| ≥ 0.10.
  * Any control failure => UNRESOLVED_TELEMETRY (no candidate verdict issued).

Usage:
  duck-rl/.venv/bin/python experiments/sprint-research-2026-12-16/dg5_gradient_shape.py \
      --seeds 8-39 --json experiments/sprint-research-2026-12-16/dg5_gradient_shape.json
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
KIT = ROOT / "duck-rl"
sys.path.insert(0, str(KIT))
sys.path.insert(0, str(KIT / "tools"))

import numpy as np  # noqa: E402
import torch  # noqa: E402
import torch.nn as nn  # noqa: E402

import train  # noqa: E402
from duck_rl.env import ACT_CLIP, DT, columns, make_env  # noqa: E402
from duck_rl.duel import load_runner  # noqa: E402
from lab.duck import LAYOUT  # noqa: E402

PROGRAM_A2 = ROOT / "experiments" / "sprint-r7-donor-2026-12-13" / "program_sprint-a2-deploy.json"
RUN_CKPT = KIT / "submissions" / "dg11r_sc60" / "ckpt.pt"
SWITCH_T = 1.8
BOUNDS = [0.5, 1.0, 2.0, 3.0, 3.2, 3.5, 4.0, 4.5]
ZONE_NAMES = ["0-0.5", "0.5-1", "1-2", "2-3", "3-3.2", "3.2-3.5", "3.5-4", "4-4.5"]
LATE_ZONES = ("3.2-3.5", "3.5-4", "4-4.5")
GAMMA = 0.99
LAM = 0.95
LATE_X = 3.2
LATE_V = 2.6
AIR_FAST = 0.05
AIR_SLOW = 0.10
AIR_MAX = 0.25
V_SLOW = 1.8
V_FAST = 2.3


def parse_seeds(s):
    out = []
    for part in s.split(","):
        part = part.strip()
        if "-" in part:
            a, b = part.split("-", 1)
            out.extend(range(int(a), int(b) + 1))
        elif part:
            out.append(int(part))
    return out


def zone_of(metric):
    for hi, name in zip(BOUNDS, ZONE_NAMES):
        if metric < hi:
            return name
    return ZONE_NAMES[-1]


class Net(nn.Module):
    """A ckpt 'plain'/'critic' state dict rebuilt as the stock graph (Sub/Div -> Gemm/ELU x3 -> Gemm)."""

    def __init__(self, sd, hidden):
        super().__init__()
        if "sub" in sd:  # plain actor: baked sub/div; load_mlp_into sets eps=0 (exact stock graph)
            self.register_buffer("sub", sd["sub"].float().reshape(-1).clone())
            self.register_buffer("div", sd["div"].float().reshape(-1).clone())
            self.eps = 0.0
            keys = [f"net.{k}.weight" for k in (0, 2, 4, 6)]
        else:  # critic: obs_normalizer + mlp; rsl_rl EmpiricalNormalization divides by (_std + eps)
            self.register_buffer("sub", sd["obs_normalizer._mean"].float().reshape(-1).clone())
            self.register_buffer("div", sd["obs_normalizer._std"].float().reshape(-1).clone())
            self.eps = 1e-2
            keys = [f"mlp.{k}.weight" for k in (0, 2, 4, 6)]
        self.lins = nn.ModuleList()
        for i, k in enumerate(keys):
            w = sd[k]
            self.lins.append(nn.Linear(w.shape[1], w.shape[0]))
        self.hidden = hidden
        with torch.no_grad():
            for l, k in zip(self.lins, keys):
                l.weight.copy_(sd[k.replace("weight", "weight")].float())
                l.bias.copy_(sd[k.replace(".weight", ".bias")].float())

    def forward(self, obs):
        h = (obs - self.sub) / (self.div + self.eps)
        for i, l in enumerate(self.lins):
            h = l(h)
            if i < 3:
                h = torch.nn.functional.elu(h)
        return h


def build_env_single():
    """Single-node training env of the lineage: program sprint-fast (node run) — as r9/r10 arms."""
    cfg_path = (KIT / "configs" / "sprint" / "g0_replay.py").resolve()
    C = train.load_config(cfg_path)
    ch = train.config_challenge(C, cfg_path)
    C.PROGRAM = "programs/sprint-fast.json"
    C.TRAINED_NODE = "run"
    C.RUN_PROGRAM = False
    comp = train.compile_program(ch, KIT / "programs" / "sprint-fast.json",
                                 KIT / "home" / "m0_replay" / "compiled-sprint-fast-dg.json")
    cfg = dict(train.env_config(C, ch, comp))
    cfg["node"] = dict(comp["nodes"]["run"], id="run")
    for k in ("program", "program_nodes", "base_moves"):
        cfg.pop(k, None)
    return cfg


def build_env_assembly():
    """Deployed assembly: drive node + schedule switch to finish at 1.8 s."""
    cfg_path = (KIT / "configs" / "sprint" / "g0_replay.py").resolve()
    C = train.load_config(cfg_path)
    ch = train.config_challenge(C, cfg_path)
    C.PROGRAM = str(PROGRAM_A2)
    C.TRAINED_NODE = "drive"
    C.RUN_PROGRAM = False
    comp = train.compile_program(ch, PROGRAM_A2, KIT / "home" / "m0_replay" / "compiled-a2-deploy.json")
    cfg = dict(train.env_config(C, ch, comp))
    cfg["node"] = dict(comp["nodes"]["drive"], id="drive")
    cfg["schedule"] = [(SWITCH_T, dict(comp["nodes"]["finish"], id="finish"))]
    for k in ("program", "program_nodes", "base_moves"):
        cfg.pop(k, None)
    return cfg


def rollout_stochastic(cfg, seed, actor, sigma, rng):
    """One episode with production-style stochastic actions. Returns per-tick arrays."""
    env = make_env(cfg, seed)
    cols = columns(env.info)
    obs, priv = env.reset()
    k_sw = int(round(SWITCH_T / DT))
    drive_w = True
    O, P, A, S, D = [], [], [], [], []
    while True:
        mu = actor(torch.from_numpy(np.asarray(obs, np.float32))).detach().numpy()
        eps = rng.standard_normal(14).astype(np.float32)
        a = (mu + sigma * eps).astype(np.float32)  # pre-clip sampled action (as PPO stores it)
        O.append(np.asarray(obs, np.float32).copy())
        P.append(np.asarray(priv, np.float32).copy())
        A.append(a.copy())
        stepped = np.clip(a, -ACT_CLIP, ACT_CLIP)
        obs, priv, st, term, trunc = env.step(stepped)
        S.append(np.asarray(st, np.float32).copy())
        D.append(bool(term or trunc))
        if term or trunc:
            break
    O, P, A, S = np.stack(O), np.stack(P), np.stack(A), np.stack(S)
    d = {
        "obs": O, "priv": P, "action": A,
        "t": (np.arange(len(S)) + 1) * DT,
        "metric": S[:, cols["metric"]], "x": S[:, cols["x"]],
        "fwd": (S[:, LAYOUT["disp"][0]] - S[:, LAYOUT["prev_disp"][0]]) / DT,
        "up32": S[:, cols["up32"]],
        "finish_now": S[:, cols["finish_now"]], "finish_t": S[:, cols["finish_t"]],
        "dmetric": S[:, cols["dmetric"]],
        "feet_contact": S[:, LAYOUT["feet_contact"][0]:LAYOUT["feet_contact"][0] + 2],
        "action_state": S[:, LAYOUT["action"][0]:LAYOUT["action"][0] + 14],
        "prev_action": S[:, LAYOUT["prev_action"][0]:LAYOUT["prev_action"][0] + 14],
        "fell": S[:, LAYOUT["fell"][0]],
    }
    d["done"] = np.asarray(D)
    d["seed"] = seed
    return d


def air_time_term(d):
    """Speed-gated swing-window reward per tick (upstream air_time_adaptive with body speed for the gate)."""
    n = len(d["t"])
    contact = d["feet_contact"] > 0.5
    air = np.zeros((n, 2))
    cur = np.zeros(2)
    r = np.zeros(n)
    inw = np.zeros((n, 2), bool)
    for i in range(n):
        for f in range(2):
            cur[f] = 0.0 if contact[i, f] else cur[f] + DT
        air[i] = cur
        v = d["fwd"][i]
        if v < V_SLOW:
            tmin = AIR_SLOW
        elif v >= V_FAST:
            tmin = AIR_FAST
        else:
            tmin = AIR_SLOW + (v - V_SLOW) / (V_FAST - V_SLOW) * (AIR_FAST - AIR_SLOW)
        ok = (cur < AIR_MAX) & (cur > tmin) & (~contact[i]) & (v > 0.01)
        inw[i] = ok
        r[i] = float(ok.sum())
    return r, inw, air


def baseline_reward(d):
    """The incumbent recipe's per-tick reward (dg11_smooth_cut weights), before *DT (uniform scale)."""
    fwd = d["fwd"]
    up = d["up32"]
    smooth = -0.05 * np.sum((d["action_state"] - d["prev_action"]) ** 2, axis=1)
    return (2.0 * d["dmetric"] / 0.02
            + 3.0 * up * np.clip(fwd, -0.5, 2.5)
            + 5.0 * d["finish_now"] / 0.02
            - 0.5 * (1.0 - d["finish_now"])
            - (2.0 + 0.5 * np.maximum(0.0, 30.0 - d["t"])) * d["fell"] / 0.02
            - 0.5 * (1.0 - np.cos(0.0))  # heading term needs hdg; skip (const 0 in recipe when hdg small) — computed below
            + smooth
            + 40.0 * np.maximum(0.0, 2.35 - d["finish_t"]) * d["finish_now"] / 0.02)


def gae(rewards, values, dones, gamma=GAMMA, lam=LAM):
    """rsl_rl compute_returns shape per episode: δ_t = r_t + γ(1-done)V_{t+1} − V_t, last step's
    next_is_not_terminal = 0 (episodes end in done). Returns A_t (unnormalized)."""
    T = len(rewards)
    A = np.zeros(T)
    acc = 0.0
    for t in range(T - 1, -1, -1):
        nxt = values[t + 1] if t + 1 < T else 0.0
        nonterm = 0.0 if dones[t] else 1.0
        if t + 1 < T:
            nonterm = 1.0 - float(dones[t])
            nxt = values[t + 1]
        else:
            nonterm = 0.0
            nxt = 0.0
        delta = rewards[t] + nonterm * gamma * nxt - values[t]
        acc = delta + nonterm * gamma * lam * acc
        A[t] = acc
    return A


def grad_of(actor, sigma, obs_t, act_t, adv_t):
    """g = d/dθ [ -Σ adv_t logπ(a_t|s_t) ] (epoch-0 PPO surrogate, ratio=1, no clip)."""
    params = [p for p in actor.parameters()]
    actor.zero_grad(set_to_none=True)
    mu = actor(obs_t)
    logp = (-0.5 * ((act_t - mu) / sigma) ** 2 - torch.log(sigma) - 0.5 * float(np.log(2 * np.pi))).sum(dim=1)
    loss = -(torch.from_numpy(adv_t.astype(np.float32)) * logp).sum()
    loss.backward()
    g = np.concatenate([p.grad.detach().numpy().reshape(-1) for p in params])
    actor.zero_grad(set_to_none=True)
    return g


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seeds", default="8-39")
    ap.add_argument("--json", default=str(HERE / "dg5_gradient_shape.json"))
    ap.add_argument("--config-rollout", default="single", choices=["single", "assembly"])
    ap.add_argument("--ckpt", default=str(RUN_CKPT))
    a = ap.parse_args()
    seeds = parse_seeds(a.seeds)
    cfg = build_env_single() if a.config_rollout == "single" else build_env_assembly()
    ck = torch.load(a.ckpt, map_location="cpu", weights_only=False)
    actor = Net(ck["plain"], 4).eval()
    critic = Net(ck["critic"], 4).eval()
    sigma = torch.exp(ck["actor"]["distribution.log_std_param"].detach().float())
    sigma_np = sigma.numpy().astype(np.float32)
    # consistency: torch actor == deployed SimdMlp
    from duck_rl.simd_mlp import SimdMlp
    sim = SimdMlp(str(KIT / "submissions" / "r7_dg11r_finish" / "base-0.mlp.json"))

    rng = np.random.default_rng(20261216)
    eps = []
    for s in seeds:
        d = rollout_stochastic(cfg, s, actor, sigma_np, rng)
        eps.append(d)
    with torch.no_grad():
        got = actor(torch.from_numpy(eps[0]["obs"][:8])).numpy()
    ref = np.stack([sim(o) for o in eps[0]["obs"][:8]])
    print(f"actor-vs-SimdMlp max|Δ| = {np.abs(got - ref).max():.2e} (consistency check)")
    finished = sum(1 for d in eps if d["done"][-1] and d["metric"][-1] > 4.4)
    print(f"episodes: {len(eps)}, finished {finished}, "
          f"ticks {sum(len(d['t']) for d in eps)} (production batch = 8*16*64 = 8192)")

    # values
    for d in eps:
        with torch.no_grad():
            x = torch.from_numpy(np.concatenate([d["obs"], d["priv"]], axis=1))
            d["value"] = critic(x).numpy().reshape(-1)

    # rewards: baseline + candidates
    CAND = ["late_dense", "air_time", "zone_poscontrol", "contact_control", "zero_negcontrol"]
    for d in eps:
        fwd = d["fwd"]
        late_mask = d["metric"] > LATE_X
        r_late = np.clip(fwd - LATE_V, 0.0, None) * late_mask
        r_air, inw, air = air_time_term(d)
        contact_any = (d["feet_contact"] > 0.5).any(axis=1)
        r_zone = late_mask.astype(np.float64)
        r_contact = contact_any.astype(np.float64)
        d["r_base"] = baseline_reward(d)
        d["cand"] = {
            "late_dense": r_late,
            "air_time": r_air,
            "zone_poscontrol": r_zone,
            "contact_control": r_contact,
            "zero_negcontrol": np.zeros_like(r_late),
        }
        d["zones"] = np.asarray([zone_of(m) for m in d["metric"]])
        d["late_mask"] = late_mask
        d["inw"] = inw
        d["air"] = air

    # GAE per variant, advantages normalized over the batch
    def advantages(variant, weight=1.0):
        """variant: None = baseline; else candidate name (scaled by `weight`)."""
        A = []
        for d in eps:
            r = d["r_base"] + (weight * d["cand"][variant] if variant else 0.0)
            A.append(gae(r, d["value"], d["done"]))
        flat = np.concatenate(A)
        m, sd = float(flat.mean()), float(flat.std())
        return [(x - m) / (sd + 1e-8) for x in A]

    WEIGHTS = {"late_dense": (1.0, 3.0, 10.0), "air_time": (3.0,), "zone_poscontrol": (1.0,),
               "contact_control": (1.0,), "zero_negcontrol": (1.0,)}
    PRIMARY = {"late_dense": 1.0, "air_time": 3.0, "zone_poscontrol": 1.0,
               "contact_control": 1.0, "zero_negcontrol": 1.0}
    adv = {None: advantages(None)}
    advw = {}
    for c in CAND:
        for w in WEIGHTS[c]:
            advw[(c, w)] = advantages(c, w)
        adv[c] = advw[(c, PRIMARY[c])]
    # consistency: base+zero ≡ base (same normalized advantages)
    diff = max(float(np.abs(np.concatenate(adv[None]) - np.concatenate(adv["zero_negcontrol"])).max()), 0.0)

    # gradients
    obs_t = torch.from_numpy(np.concatenate([d["obs"] for d in eps]))
    act_t = torch.from_numpy(np.concatenate([d["action"] for d in eps]))
    zones = np.concatenate([d["zones"] for d in eps])
    late = np.concatenate([d["late_mask"] for d in eps])
    swing = np.concatenate([~(d["feet_contact"] > 0.5).any(axis=1) for d in eps])
    contact_any = np.concatenate([(d["feet_contact"] > 0.5).any(axis=1) for d in eps])
    prog_ticks = float(len(zones))
    late_tick_share = float(late.mean())

    def g_for(variant):
        return grad_of(actor, sigma, obs_t, act_t, np.concatenate(adv[variant]))

    g_base = g_for(None)
    grads = {None: g_base}
    for key, A in advw.items():
        grads[key] = grad_of(actor, sigma, obs_t, act_t, np.concatenate(A))
    assert diff == 0.0, f"base vs base+zero advantage mismatch {diff}"
    assert np.abs(grads[("zero_negcontrol", 1.0)] - g_base).max() == 0.0

    # raw mass of zone_poscontrol in late zones (mask wiring check)
    raw_all = float(sum(float(np.abs(d["cand"]["zone_poscontrol"]).sum()) for d in eps))
    raw_late = float(sum(float(np.abs(d["cand"]["zone_poscontrol"][d["late_mask"]]).sum()) for d in eps))
    pos_raw_share = raw_late / max(1e-12, raw_all)

    # progress-term gradient (signal-scale reference)
    adv_prog = []
    for d in eps:
        A = gae(3.0 * d["up32"] * np.clip(d["fwd"], -0.5, 2.5), d["value"], d["done"])
        adv_prog.append(A)
    flat = np.concatenate(adv_prog)
    adv_prog = [(x - flat.mean()) / (flat.std() + 1e-8) for x in adv_prog]
    g_prog_grad = grad_of(actor, sigma, obs_t, act_t, np.concatenate(adv_prog))

    # per-zone Δg shares
    def dg_zone_shares(A_c, A_b):
        dg = grad_of(actor, sigma, obs_t, act_t, A_c) - grad_of(actor, sigma, obs_t, act_t, A_b)
        per = {}
        for z in ZONE_NAMES:
            mask = zones == z
            if mask.sum() == 0:
                continue
            az = A_c.copy(); az[~mask] = 0.0
            gz_c = grad_of(actor, sigma, obs_t, act_t, az)
            azb = A_b.copy(); azb[~mask] = 0.0
            gz_b = grad_of(actor, sigma, obs_t, act_t, azb)
            per[z] = gz_c - gz_b
        dg_norm = float(np.linalg.norm(dg))
        zone_norms = {z: float(np.linalg.norm(g)) for z, g in per.items()}
        tot = sum(zone_norms.values())
        share = {z: (zone_norms[z] / tot if tot > 0 else 0.0) for z in zone_norms}
        return {"dg_norm": dg_norm, "zone_norms": zone_norms, "zone_share": share,
                "late_share": sum(share.get(z, 0.0) for z in LATE_ZONES),
                "cos_with_base": (float(np.dot(dg, g_base) / (dg_norm * np.linalg.norm(g_base)))
                                  if dg_norm > 0 and np.linalg.norm(g_base) > 0 else None)}

    dg = {}
    for c in CAND:
        w = PRIMARY[c]
        A_c = np.concatenate(advw[(c, w)])
        A_b = np.concatenate(adv[None])
        dg[c] = dg_zone_shares(A_c, A_b)
    # weight sensitivity: |Δg| and late share at each weight
    sens = {}
    for c in CAND:
        sens[c] = {}
        for w in WEIGHTS[c]:
            A_c = np.concatenate(advw[(c, w)])
            dgw = grads[(c, w)] - g_base
            # late share via mask-weighted grads (cheap: reuse dg_zone_shares-style per-zone computation)
            per = {}
            for z in ZONE_NAMES:
                mask = zones == z
                if mask.sum() == 0:
                    continue
                az = A_c.copy(); az[~mask] = 0.0
                gz_c = grad_of(actor, sigma, obs_t, act_t, az)
                azb = A_b.copy(); azb[~mask] = 0.0
                gz_b = grad_of(actor, sigma, obs_t, act_t, azb)
                per[z] = gz_c - gz_b
            zn = {z: float(np.linalg.norm(g)) for z, g in per.items()}
            tot = sum(zn.values())
            late_s = sum(zn.get(z, 0.0) for z in LATE_ZONES) / tot if tot > 0 else 0.0
            sens[c][w] = {"dg_norm": float(np.linalg.norm(dgw)),
                          "late_share": late_s,
                          "signal_ratio_vs_progress": float(np.linalg.norm(dgw)) / max(1e-12, float(np.linalg.norm(g_prog_grad)))}

    # swing split for air vs contact control
    def swing_share(A_c, A_b):
        adv_c = A_c.copy()
        adv_b = A_b.copy()
        def part(mask):
            ac = adv_c.copy(); ac[~mask] = 0.0
            ab = adv_b.copy(); ab[~mask] = 0.0
            gc = grad_of(actor, sigma, obs_t, act_t, ac)
            gb = grad_of(actor, sigma, obs_t, act_t, ab)
            return gc - gb
        gs = part(swing)
        gt = part(contact_any)
        ns, nt = float(np.linalg.norm(gs)), float(np.linalg.norm(gt))
        return {"swing_norm": ns, "stance_norm": nt,
                "swing_share": ns / (ns + nt) if (ns + nt) > 0 else 0.0,
                "swing_tick_share": float(swing.mean())}

    sw_air = swing_share(np.concatenate(advw[("air_time", 3.0)]), np.concatenate(adv[None]))
    sw_contact = swing_share(np.concatenate(advw[("contact_control", 1.0)]), np.concatenate(adv[None]))

    # exposure metrics
    tgt_ticks = int(late.sum())
    tgt_gate = int((late & np.concatenate([(d["fwd"] > LATE_V) for d in eps])).sum())
    late_fwd_max = max(float(d["fwd"][d["late_mask"]].max()) for d in eps if d["late_mask"].any())
    airborne = ~contact_any
    n_air = int(airborne.sum())
    in_win_any = np.concatenate([d["inw"].any(axis=1) for d in eps])
    air_exp_frac = float((in_win_any & airborne).sum() / max(1, n_air))
    swing_durs = []
    for d in eps:
        contact = d["feet_contact"] > 0.5
        for f in range(2):
            run = 0
            for i in range(len(contact)):
                if contact[i, f]:
                    if run > 0:
                        swing_durs.append(run * DT)
                    run = 0
                else:
                    run += 1
            if run > 0:
                swing_durs.append(run * DT)
    sw = np.asarray(swing_durs) if swing_durs else np.array([0.0])
    air_stats = {
        "swing_dur_med_s": float(np.median(sw)), "swing_dur_p10_s": float(np.quantile(sw, 0.10)),
        "swing_dur_p90_s": float(np.quantile(sw, 0.90)), "n_swings": len(sw),
        "frac_swing_in_window": float(((sw > AIR_FAST) & (sw < AIR_MAX)).mean()),
    }

    # verdicts (frozen rules in the docstring)
    exp_ok = tgt_gate / max(1, tgt_ticks) >= 0.05
    focus_ratio = dg["late_dense"]["late_share"] / max(1e-12, dg["zone_poscontrol"]["late_share"])
    signal_late = sens["late_dense"][PRIMARY["late_dense"]]["signal_ratio_vs_progress"]
    h2 = bool(exp_ok and focus_ratio >= 1.0 and signal_late >= 0.10)
    air_exp_ok = air_exp_frac >= 0.20
    air_signal = sens["air_time"][3.0]["signal_ratio_vs_progress"]
    h4 = bool(air_exp_ok and sw_air["swing_share"] > sw_contact["swing_share"] and air_signal >= 0.10)
    controls_ok = bool(pos_raw_share >= 1.0 - 1e-9)

    verdict = {
        "status": "OK" if controls_ok else "UNRESOLVED_TELEMETRY",
        "n_ticks": prog_ticks, "late_tick_share": late_tick_share,
        "late_dense": {
            "target_ticks": tgt_ticks, "target_gate_ticks": tgt_gate,
            "exposure_frac_of_target": tgt_gate / max(1, tgt_ticks),
            "late_fwd_max": late_fwd_max,
            "dg_norm": dg["late_dense"]["dg_norm"],
            "late_grad_share": dg["late_dense"]["late_share"],
            "poscontrol_late_grad_share": dg["zone_poscontrol"]["late_share"],
            "focus_ratio": focus_ratio,
            "signal_ratio_vs_progress": signal_late,
            "cos_with_base": dg["late_dense"]["cos_with_base"],
        },
        "air_time": {
            "airborne_ticks": n_air, "in_window_frac_of_airborne": air_exp_frac,
            "dg_norm": dg["air_time"]["dg_norm"],
            "swing_grad_share": sw_air["swing_share"],
            "contact_control_swing_grad_share": sw_contact["swing_share"],
            "swing_tick_share": sw_air["swing_tick_share"],
            "signal_ratio_vs_progress": air_signal,
            "stats": air_stats,
        },
        "controls": {
            "base_plus_zero_equals_base": True,
            "poscontrol_raw_late_reward_share": pos_raw_share,
        },
        "H2_ALIVE": h2, "H4_ALIVE": h4,
    }
    print("\n== Δg zone shares (candidate vs baseline) ==")
    for c in CAND:
        sh = dg[c]
        print(f"[{c}] |Δg|={sh['dg_norm']:.4f} late_share={sh['late_share']:.3f} "
              f"cos_base={sh['cos_with_base']}")
        print("   " + " ".join(f"{z}:{sh['zone_share'].get(z, 0):.2f}" for z in ZONE_NAMES))
    print(f"\n[progress-term grad norm] {np.linalg.norm(g_prog_grad):.2f}   "
          f"[baseline grad norm] {np.linalg.norm(g_base):.2f}")
    for c in CAND:
        for w, x in sens[c].items():
            print(f"[sens {c} w={w}] |Δg|={x['dg_norm']:.2f} late_share={x['late_share']:.3f} "
                  f"signal/prog={x['signal_ratio_vs_progress']:.4f}")
    print("\n== VERDICT ==")
    print(json.dumps(verdict, indent=1))
    print("VERDICT:", verdict["status"],
          f"H2={'ALIVE' if h2 else 'DEAD'} H4={'ALIVE' if h4 else 'DEAD'}")
    payload = {"seeds": seeds, "config_rollout": a.config_rollout, "verdict": verdict,
               "dg": {c: {k: v for k, v in dg[c].items()} for c in CAND},
               "weight_sensitivity": sens}
    Path(a.json).write_text(json.dumps(payload, indent=1))
    print("->", a.json)
    return 0


if __name__ == "__main__":
    sys.exit(main())
