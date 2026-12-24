# PREREG addendum 2 — main candidate frozen before CONFIRMATION (5128-5255)

Frozen 2026-12-25, before any CONFIRMATION run. Base PREREG sha256 `70636b9e…`; Addendum 1 sha256 `94c14e94…`.

## Inputs (SELECTION 5064-5127, tau*=4.65, stand-still Tier2)
- Artifact: `experiments/egg-run-e0-e2-2026-12-24/E2/selection_analysis.json`; report `E2/selection_report.md`.
- SELECTION S(4.65): vx046 0.6328 (crack 0.336), **vx042 0.7500 (crack 0.164)**, vx040 0.5938 (crack 0.102), ref feed038 0.2969 (crack 0.078).
- ΔS vs ref: vx042 +0.453 CI95 [+0.367,+0.539]; vx046 +0.336; vx040 +0.297.
- Rule (Addendum 1): max ΔS; require gap vs second ≥ 0.02 and CI95 lower > 0. Gap vx042−vx046 = 0.1172 ≥ 0.02; CI lower 0.367 > 0 → **main candidate = `vx042`** (go.feed.vx="0.42", weights mv_6e559ee516b8 unchanged).

## CONFIRMATION protocol (one shot, pooled separately from DISCOVERY/SELECTION)
- Seeds **5128-5255** (128 seeds × 2 sides = 256 episodes/arm). Never touched before this run; no re-run after seeing results.
- Arms: main candidate `vx042` vs frozen reference `feed038` (same strategy as `vx038` arm).
- Measurements:
  1. Tier2 stand-still (primary): S(τ*=4.65) from saved TS trajectories replayed via `tools/egg_e1_metrics.py`.
  2. Tier1 `house:hard` via `tools/eval_ts.py` (secondary diagnostic, not an independent gate).
  3. Tier3 feed038 sparring via `tools/eval_ts.py` (for vx042 only; ref vs itself omitted).
- Statistic: seed-level paired difference ΔS(τ*) = mean over seeds (candidate mean over 2 sides − ref mean over 2 sides); 10,000 paired bootstrap resamples, RNG seed 20261224, 95% percentile CI.
- Pre-registered verdict: **SUPPORTED** if ΔS point > 0 and CI95 lower > 0; **REFUTED** if CI95 upper < 0; else **INCONCLUSIVE**. Proxy validity only (G2/G3 input); no training, no official submission, no automatic E3.
- Budget: E2 hard cap 25 min total (SELECTION already used ~10.5 min wall incl. evals; CONFIRMATION estimated 4–6 min); no threshold edits.
