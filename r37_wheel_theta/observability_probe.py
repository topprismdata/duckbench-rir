#!/usr/bin/env python3
"""P0 §8.2 observability probe: is the rim angle θ inferable from the 61-dim observation?

Forensic premise (P0-FREEZE §1.2): the 61-dim obs has NO rim_angle_deg / rim_speed / hinge angle /
contact force; θ is only indirectly perceptible via grav[3:6] (torso tilt) + proprioception. This probe
tests whether θ is nonetheless recoverable offline.

Data: frozen-policy (r17_w741 ckpt.pt) rollouts in the training env, same setup as probe_high_angle.py
(seed namespace 741·10⁵+i). Per tick we record the POST-step observation o_t and the POST-step θ_t
(st[rim_angle_deg]) — a consistent (obs, θ) pair describing the same state.

Regressions θ̂ = f(o_t):
  P1 single frame | P2 last 5 frames | P3 last 20 frames | P4 time baseline (normalised tick).
Grouped holdout by seed (no random frame split) to control θ↔episode-time correlation.
Report MAE overall + target region [27, 30.5]°. Thresholds (MAE≤1.5° observable / ≥3° aliasing) are
diagnostic suggestions, not frozen gates; probe success ≠ actor learns to use it, failure ≠ unobservable.

    python observability_probe.py [--episodes 32] [--npz calibration/obs-data.npz]
"""
from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
KIT = HERE.parent / "duck-rl"
if str(KIT) not in sys.path:
    sys.path.insert(0, str(KIT))

import argparse  # noqa: E402
import hashlib  # noqa: E402
import json  # noqa: E402
import time  # noqa: E402

import numpy as np  # noqa: E402

FROZEN_CKPT_SHA256 = "23a4c10448064c954c5b6c793ee522dba49f0fd36e1aac9912d0abff16dc411c"
POOL_SEED = 741  # frozen P0 namespace: env seeds = 741·10⁵ + i
TARGET_LO, TARGET_HI = 27.0, 30.5  # θ-curriculum target region (deg)


def sha256_file(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def collect(episodes: int, npz_path: Path) -> None:
    import torch  # noqa: F401
    import duck_rl
    import train as T
    import lab.learn as L
    from duck_rl.env import columns, make_env

    init = (KIT / "submissions/r17_w741/ckpt.pt").resolve()
    config = (KIT / "configs/wheel/baseline.py").resolve()
    if sha256_file(init) != FROZEN_CKPT_SHA256:
        raise SystemExit(f"G0-1 FAIL: init ckpt sha256 != {FROZEN_CKPT_SHA256} ({init})")

    cfg_mod = T.load_config(config)
    challenge = T.config_challenge(cfg_mod, config)
    info = duck_rl.load_info(challenge)
    npz_path = Path(npz_path).resolve()
    npz_path.parent.mkdir(parents=True, exist_ok=True)
    compiled = T.compile_program(challenge, T.resolve(cfg_mod.PROGRAM), npz_path.parent / "obs-compiled.json")
    env_cfg = T.env_config(cfg_mod, challenge, compiled)

    ex = columns(info)
    if "rim_angle_deg" not in ex:
        raise SystemExit(f"G0 FAIL: rim_angle_deg missing from {sorted(ex)}")
    ia = ex["rim_angle_deg"]
    DT = 0.02
    ticks_cap = int(round(cfg_mod.RACE_S / DT))
    actor = L.load_plain(init)

    obs_l, th_l, seed_l, ep_l, tick_l = [], [], [], [], []
    t0 = time.time()
    for i in range(episodes):
        env = make_env(env_cfg, POOL_SEED * 100_000 + i)
        obs, _priv = env.reset()
        o = obs[0] if isinstance(obs, tuple) else obs
        n_ep = 0
        for _ in range(ticks_cap):
            with torch.no_grad():
                act = actor(torch.from_numpy(o.astype(np.float32))).numpy().astype(np.float32).reshape(14)
            o, _r, st, term, tout = env.step(act)
            o = o[0] if isinstance(o, tuple) else o
            obs_l.append(np.asarray(o, np.float32).reshape(-1))
            th_l.append(float(st[ia]))
            seed_l.append(POOL_SEED * 100_000 + i)
            ep_l.append(i)
            tick_l.append(n_ep)
            n_ep += 1
            if term or tout:
                break
        print(f"[collect] ep {i}: {n_ep} ticks, θ max {max(th_l[-n_ep:]):.2f}°, "
              f"total {len(th_l)}", flush=True)
    dt = time.time() - t0
    np.savez_compressed(npz_path, obs=np.stack(obs_l), theta=np.array(th_l),
                        seed=np.array(seed_l), ep=np.array(ep_l), tick=np.array(tick_l))
    th = np.array(th_l)
    print(f"[collect] saved {npz_path} in {dt:.1f}s: {len(th)} samples, obs dim {obs_l[0].shape[0]}, "
          f"θ range [{th.min():.2f},{th.max():.2f}], target-region ticks {int(((th>=TARGET_LO)&(th<=TARGET_HI)).sum())}")


def grouped_split(seeds: np.ndarray, n_groups_test: int, rng: np.random.Generator):
    uniq = np.unique(seeds)
    rng.shuffle(uniq)
    n_test = max(1, min(n_groups_test, len(uniq) // 4))
    test_seeds = set(uniq[:n_test].tolist())
    rest = uniq[n_test:].tolist()
    n_val = max(1, len(rest) // 5)
    val_seeds = set(rest[:n_val])
    train_seeds = set(rest[n_val:])
    return train_seeds, val_seeds, test_seeds


def fit_mlp(Xtr, ytr, Xva, yva, D, seed=0, epochs=300, patience=30, bs=256):
    import torch
    import torch.nn as nn
    torch.manual_seed(seed)
    model = nn.Sequential(nn.Linear(D, 256), nn.ReLU(), nn.Linear(256, 128), nn.ReLU(), nn.Linear(128, 1))
    opt = torch.optim.Adam(model.parameters(), lr=1e-3)
    lossf = nn.MSELoss()
    Xt = torch.tensor(Xtr, dtype=torch.float32)
    yt = torch.tensor(ytr, dtype=torch.float32).unsqueeze(1)
    Xv = torch.tensor(Xva, dtype=torch.float32)
    yv = torch.tensor(yva, dtype=torch.float32).unsqueeze(1)
    best = (float("inf"), None)
    wait = 0
    for _ in range(epochs):
        model.train()
        perm = torch.randperm(len(Xt))
        for i in range(0, len(Xt), bs):
            idx = perm[i:i + bs]
            opt.zero_grad()
            loss = lossf(model(Xt[idx]), yt[idx])
            loss.backward()
            opt.step()
        model.eval()
        with torch.no_grad():
            vloss = lossf(model(Xv), yv).item()
        if vloss < best[0] - 1e-6:
            best = (vloss, {k: v.clone() for k, v in model.state_dict().items()})
            wait = 0
        else:
            wait += 1
            if wait > patience:
                break
    model.load_state_dict(best[1])
    return model


def predict(model, X):
    import torch
    model.eval()
    with torch.no_grad():
        return model(torch.tensor(X, dtype=torch.float32)).squeeze(1).numpy()


def report(name, pred, y, tgt_mask):
    mae = float(np.abs(pred - y).mean())
    tgt = float(np.abs(pred[tgt_mask] - y[tgt_mask]).mean()) if tgt_mask.any() else float("nan")
    n_tgt = int(tgt_mask.sum())
    return dict(probe=name, mae_deg=round(mae, 3), target_mae_deg=round(tgt, 3), n_target=n_tgt, n=int(len(y)))


def main() -> int:
    ap = argparse.ArgumentParser(description="P0 §8.2 observability probe (see module docstring).")
    ap.add_argument("--episodes", type=int, default=32)
    ap.add_argument("--npz", default=str(HERE / "calibration" / "obs-data.npz"))
    ap.add_argument("--out", default=None)
    ap.add_argument("--regress-only", action="store_true")
    a = ap.parse_args()

    npz_path = Path(a.npz)
    out_path = Path(a.out) if a.out else HERE / "calibration" / "observability-probe.json"

    if not a.regress_only:
        collect(a.episodes, npz_path)
    if not npz_path.exists():
        raise SystemExit(f"npz not found: {npz_path}")

    d = np.load(npz_path)
    obs, theta, seed, ep, tick = d["obs"], d["theta"], d["seed"], d["ep"], d["tick"]
    N, D = obs.shape
    tgt_mask = (theta >= TARGET_LO) & (theta <= TARGET_HI)
    print(f"[regress] N={N}, obs dim={D}, target-region ticks={int(tgt_mask.sum())}, "
          f"θ range [{theta.min():.2f},{theta.max():.2f}]")

    # per-episode index lists (for history windows that must not cross episode boundaries)
    by_ep = {}
    for i in range(N):
        by_ep.setdefault(int(ep[i]), []).append(i)

    results = []

    # P1 single frame
    X1 = obs
    rng = np.random.default_rng(741)
    tr, va, te = grouped_split(seed, n_groups_test=max(2, len(np.unique(seed)) // 5), rng=rng)
    m_tr = np.isin(seed, list(tr)); m_va = np.isin(seed, list(va)); m_te = np.isin(seed, list(te))
    model = fit_mlp(X1[m_tr], theta[m_tr], X1[m_va], theta[m_va], D)
    pred = predict(model, X1[m_te])
    results.append(report("P1_single_frame", pred, theta[m_te], tgt_mask[m_te]))

    # P2 last 5 frames / P3 last 20 frames (history within episode)
    for window, label in ((5, "P2_last5"), (20, "P3_last20")):
        idx_keep, feats = [], []
        for e, idxs in by_ep.items():
            idxs = sorted(idxs, key=lambda i: tick[i])
            for j in range(window - 1, len(idxs)):
                i = idxs[j]
                feats.append(np.concatenate([obs[idxs[j - window + 1 + k]] for k in range(window)]))
                idx_keep.append(i)
        Xw = np.stack(feats)
        idx_keep = np.array(idx_keep)
        yw = theta[idx_keep]
        sw = seed[idx_keep]
        tw = tgt_mask[idx_keep]
        D_w = Xw.shape[1]
        tr2, va2, te2 = grouped_split(sw, n_groups_test=max(2, len(np.unique(sw)) // 5), rng=np.random.default_rng(741))
        m_tr = np.isin(sw, list(tr2)); m_va = np.isin(sw, list(va2)); m_te = np.isin(sw, list(te2))
        model = fit_mlp(Xw[m_tr], yw[m_tr], Xw[m_va], yw[m_va], D_w)
        pred = predict(model, Xw[m_te])
        results.append(report(label, pred, yw[m_te], tw[m_te]))

    # P4 time baseline: linear fit on normalised tick (within-episode progress), grouped holdout
    tnorm = np.array([tick[i] / max(1, len(by_ep[int(ep[i])]) - 1) for i in range(N)])
    X4 = np.stack([tnorm, np.ones(N)], axis=1)
    m_tr = np.isin(seed, list(tr)); m_va = np.isin(seed, list(va)); m_te = np.isin(seed, list(te))
    # least squares on train seeds
    A = X4[m_tr]; b = theta[m_tr]
    coef, *_ = np.linalg.lstsq(A, b, rcond=None)
    pred4 = X4[m_te] @ coef
    results.append(report("P4_time_baseline", pred4, theta[m_te], tgt_mask[m_te]))

    out = dict(
        n_samples=int(N), obs_dim=int(D),
        theta_range=[round(float(theta.min()), 2), round(float(theta.max()), 2)],
        target_region=[TARGET_LO, TARGET_HI], n_target_ticks=int(tgt_mask.sum()),
        n_seeds=int(len(np.unique(seed))), results=results,
        interpretation="MAE<=1.5deg observable; MAE>=3deg + target residual overlap => aliasing; "
                       "history-only helps => actor cannot exploit history (not sensor absence)",
    )
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(out, indent=2))
    print(json.dumps(out, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())