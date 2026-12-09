#!/usr/bin/env python3
"""§8.2 supplementary report (GPT P0 verdict §8.2 PASS_WITH_LIMITATIONS).

From the EXISTING artifact calibration/obs-data.npz (no new rollouts, no retraining), compute:
  - independent seed count covering the target region [27, 30.5]° (overall + test split)
  - error P90 and signed bias (P1 single frame, test seeds — deterministic re-fit)
  - actual θ range (overall + target region occupancy)

Determinism: reproduces the archived P1 regression exactly (grouped_split rng=default_rng(741),
n_groups_test=max(2, n_unique//5); fit_mlp torch.manual_seed(0), same hyperparameters).
Reproducing the archived MAEs (overall 1.277°, target 1.692°) proves the same fitted model.
Does NOT overwrite the archived observability-probe.json; writes obs-supplement-*.json.

Verdict constraint honoured: no feature ablation ⇒ NO grav/proprio attribution (verdict §8.2).
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

from observability_probe import (  # noqa: E402
    TARGET_LO, TARGET_HI, grouped_split, fit_mlp, predict, sha256_file,
)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--npz", default=str(HERE / "calibration" / "obs-data.npz"))
    ap.add_argument("--out", default=str(HERE / "calibration" / "obs-supplement-20261208.json"))
    a = ap.parse_args()

    npz_path = Path(a.npz)
    d = np.load(npz_path)
    obs, theta, seed, ep, tick = d["obs"], d["theta"], d["seed"], d["ep"], d["tick"]
    N, D = obs.shape

    tgt_all = (theta >= TARGET_LO) & (theta <= TARGET_HI)

    # --- coverage (no model needed) ---
    seeds_all = np.unique(seed)
    seeds_tgt_all = np.unique(seed[tgt_all])
    tgt_theta = theta[tgt_all]

    # --- deterministic re-fit of the archived P1 regression ---
    rng = np.random.default_rng(741)
    tr, va, te = grouped_split(seed, n_groups_test=max(2, len(seeds_all) // 5), rng=rng)
    m_tr = np.isin(seed, list(tr))
    m_va = np.isin(seed, list(va))
    m_te = np.isin(seed, list(te))
    model = fit_mlp(obs[m_tr], theta[m_tr], obs[m_va], theta[m_va], D)
    pred = predict(model, obs[m_te])
    y_te = theta[m_te]
    tgt_te = (y_te >= TARGET_LO) & (y_te <= TARGET_HI)
    err = pred - y_te  # signed

    mae_overall = float(np.abs(err).mean())
    mae_target = float(np.abs(err[tgt_te]).mean()) if tgt_te.any() else float("nan")
    p90_target = float(np.percentile(np.abs(err[tgt_te]), 90)) if tgt_te.any() else float("nan")
    p90_overall = float(np.percentile(np.abs(err), 90))
    bias_overall = float(err.mean())
    bias_target = float(err[tgt_te].mean()) if tgt_te.any() else float("nan")
    seeds_te = np.unique(seed[m_te])
    seeds_tgt_te = np.unique(seed[m_te][tgt_te]) if tgt_te.any() else np.array([])

    out = dict(
        source_npz=str(npz_path),
        source_npz_sha256=sha256_file(npz_path),
        script_sha256=sha256_file(Path(__file__).resolve()),
        n_samples=int(N), obs_dim=int(D),
        theta_range_overall=[round(float(theta.min()), 2), round(float(theta.max()), 2)],
        target_region=[TARGET_LO, TARGET_HI],
        target_ticks_total=int(tgt_all.sum()),
        target_theta_range=[round(float(tgt_theta.min()), 2), round(float(tgt_theta.max()), 2)]
        if tgt_theta.size else None,
        seeds_total=int(len(seeds_all)),
        seeds_with_target_ticks=int(len(seeds_tgt_all)),
        seeds_test=int(len(seeds_te)),
        seeds_test_with_target_ticks=int(len(seeds_tgt_te)),
        p1_reproduced=dict(
            mae_overall_deg=round(mae_overall, 3),
            mae_target_deg=round(mae_target, 3),
            archived_mae_overall_deg=1.277,
            archived_mae_target_deg=1.692,
            reproduces_archived=(abs(mae_overall - 1.277) <= 0.005 and abs(mae_target - 1.692) <= 0.005),
        ),
        error_stats_test_seeds=dict(
            p90_abs_overall_deg=round(p90_overall, 3),
            p90_abs_target_deg=round(p90_target, 3),
            signed_bias_overall_deg=round(bias_overall, 3),
            signed_bias_target_deg=round(bias_target, 3),
        ),
        verdict_constraints="no feature ablation -> no grav/proprio attribution; "
                            "target-region aliasing stays NOT_PROVEN; 1.692 deg is bounded risk, not a launch blocker",
    )
    out_path = Path(a.out)
    out_path.write_text(json.dumps(out, indent=2))
    print(json.dumps(out, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())