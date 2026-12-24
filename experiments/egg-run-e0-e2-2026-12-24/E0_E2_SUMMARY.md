# Egg Run E0–E2 zero-training calibration — summary (2026-12-25)

Owner approved the design (`duck-rl/docs/egg-run-e0-e2-design-v1-2026-12-24.md`, sha `6265654b…`) on 2026-12-24.
Zero training (`train.py` calls 0), zero official submissions/API writes, isolated `DUCKBENCH_HOME`/`DUCKBENCH_RUNS_DIR`, `DUCKBENCH_NO_UPLOAD=1`.

## E0 — input contract / runtime / equivalence (all PASS)
- Contract validator `duck-rl/tools/egg_e0_contract.py`: PASS for 2 configs + 12 arm dirs (`E0/e0_1_contract.log`); configs now carry `SPEED_INPUT_CONTRACT` and explicit non-empty `EVAL_OPPONENTS` (incl. `house:hard`), docstring corrected (feed overrides raw command).
- Python runtime egg signals ported: `duck_rl/program.py` (`EGG_SIGNALS`, `Sensors.see_egg`, `DuckProgram.reset(egg=(judge,slot))`), `duck_rl/duel.py` passes judge/slot. `egg_parity.py` PASS on parity-probe run with TS `saw {egg_off}` transitions (8 ep) and dyn vs house:hard; mutation test proves check-4 non-vacuous (`E0/e0_5_harness_validation.json`).
- Effective input: `E0/e0_3_probe_python.json` (fixed 0.30/0.38/0.45 max_abs_err ≤1.2e-8; dyn max 3e-8, 8 runs each), eval-path replay `E0/e0_3_probe_evalpath.json` (vx038 distinct {0.38}; dyn 373 go-ticks recomputed bad=0).
- Equivalence paths `E0/e0_4_equivalence.json`: base feed038 vs nofeed-cmd0.38, vs feed-fixed cmd0.30, vs feed-fixed cmd0.65 → 32/32 traj sha identical each; historical cmd0.30 vs cmd0.65 house:medium 32/32 identical.

## E1 — DISCOVERY 5000-5063, 11 arms × 64 seeds × 2 sides, stand-still Tier2 + house:hard Tier1
- Frozen stand-still opponent (`opponents/stand-still.json` sha `18d0b9fe…`): determinism 8/8, max displacement 0.0016 m, min duck-duck separation 0.233 m, 0 opponent cracks over 1408 episodes (`E1/opponent_check.json`).
- Table and hypotheses: `E1/e1_report.md`, `E1/e1_analysis.json` (sha `a6148ef7…`). Key points: finish_by_deadline falls from 0.98 (vx030/034) to 0.32 (vx052) while crack rate rises ~monotone from 0.02 to 0.67; S(4.55) reference 0.0078 → τ re-frozen to 4.65 per PREREG rule (ref S=0.289).
- H-E01..H-E04: all `supported=False` as stated (H-E02 second half holds: crack pre-peak egg_off 1.077 > finish p95 0.602; H-E04 dyn non-dominated but at equal fbd vx036 has lower crack).
- Pareto (S(4.65)↑, fbd↑, crack↓): vx034, vx036, vx040, vx042, vx046, dyn → shortlist `vx046`, `vx042`, `vx040` (Addendum 1 sha `94c14e94…`).

## E2 — SELECTION 5064-5127 → CONFIRMATION 5128-5255 (one shot)
- SELECTION (`E2/selection_report.md`, `E2/selection_analysis.json` sha `a4633f59…`): S(4.65) vx042 0.750 vs ref 0.297 (+0.453, CI [+0.367,+0.539]); vx046 0.633, vx040 0.594. Main candidate `vx042` frozen (Addendum 2 sha `6916712f…`).
- CONFIRMATION (`E2/confirmation_report.md`, `E2/confirmation_analysis.json` sha `f90b3168…`): primary S(4.65) **0.691 vs ref 0.285 (+0.406, CI95 [+0.340,+0.473]) → SUPPORTED** by pre-registered rule. Secondary: finish_by_deadline −0.145, crack rate +0.145 (0.238 vs 0.094), t_finish median 4.56 vs 4.70, house:hard 0.762 vs 0.900, feed038 sparring 0.699.
- Interpretation: the timing-pressure proxy S(4.65) favors faster higher-vx; the deadline/crack-rate secondary metrics favor the reference — the proxy is valid only for τ-pressure, not a substitute for crack-aware opponent play. No training or submission authorized by this result.

## Budget
- Mac wall: E1 ~9.5 min, E2 SELECTION ~10.5 min, E2 CONFIRMATION ~5 min, E0 ~5 min → ~30 min total, well under 90 min hard cap. eval_ts ledger charged seconds listed in `duck-rl/budget-ledger.jsonl` (uncharged `simulate` wall times logged in `E1/e1_run_log.json`, `E2/selection_run_log.json`, `E2/confirmation_run_log.json`).
- Raw trajectories deleted after metrics extraction; `run.json` per run kept under `E1/stand/<arm>/<run_id>/`, `E2/selection/stand/<name>/`, `E2/confirmation/stand/<name>/<chunk>/`; traj sha256 recorded in run logs.

## Stop conditions hit
- None of the stop conditions triggered (no invalid episodes, opponent validity PASS, no unexplained failures, budget fine). The only intermissions: CLI caps `simulate` at 64 seeds, so CONFIRMATION was split into two contiguous chunks (5128-5191, 5192-5255) matching the frozen pool; fixed script bugs (ROOT path, metrics combine) before final analysis.
