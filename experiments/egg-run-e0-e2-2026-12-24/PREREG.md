# EGG-RUN-E0-E2 PREREG (frozen 2026-12-24, before any E1/E2 run)

Authority: owner approval of `duck-rl/docs/egg-run-e0-e2-design-v1-2026-12-24.md` (sha256 `6265654b5d9fdfe7483c48042ddbc055876193eee2190d3410baa54b99375936`).
Scope: zero training (`train.py` calls 0, training minutes 0, max_submit_calls 0), local TS simulate/eval + Python replay/probe only. No official API write. `DUCKBENCH_NO_UPLOAD=1`, isolated `DUCKBENCH_HOME=/tmp/egg-e0-e2-runs` and `DUCKBENCH_RUNS_DIR=/tmp/egg-e0-e2-runs/runs`.

## Frozen constants

| Item | Value |
|---|---|
| Learner weights | `experiments/egg-run-2026-12-24/candidates/feed038/policy.mlp.bin` sha256 `6e559ee516b899bd504df22294fb6187d021056a97ecb0c0130c916a3eb6f573` (pin `mv_6e559ee516b8`), unchanged |
| Duckscript scaffold | `init`(stand 0.1s)→`go`(walk), `up`(get_up on fallen); `go.feed.wz = clamp(2 * (choose(course_y > 0, 0.17, -0.17) - heading), -0.6, 0.6)` |
| Speed contract | `FEED_AUTHORITATIVE`: `go.feed.vx` is the only speed source; `submission.moves[].command.go.vx` pinned at 0.45 and never varied in E1/E2 arms |
| Arms (11) | fixed `0.30, 0.34, 0.36, 0.38, 0.40, 0.42, 0.44, 0.46, 0.48, 0.52`; dynamic `clamp(0.60 - 0.5*egg_off, 0.28, 0.60)` |
| Pool DISCOVERY | 5000-5063 (64 seeds × 2 sides = 128 episodes/arm) |
| Pool SELECTION | 5064-5127 (64 seeds) |
| Pool CONFIRMATION | 5128-5255 (128 seeds × 2 sides = 256 episodes/arm); touched once after freeze |
| Historical pools | 0-31, 200-215: regression/diagnostic only, never "fresh" |
| Tier2 opponent | `experiments/egg-run-e0-e2-2026-12-24/opponents/stand-still.json` sha256 `18d0b9fec9b9c1b9d8cd05d2c81a352ccdddc7cbf5325a222a67a6f4adf303b4` (duck-program/2, single `stand` node, no feed, no moves) |
| TAIL tiers | `house:easy`, `house:medium`, `house:hard` (diagnostic/regression only; house:hard is NOT an independent promotion/submission gate) |
| Tier3 sparring | frozen reference strategy `experiments/egg-run-2026-12-24/candidates/feed038` (sha256 submission.json `70936d51…`, program `ab60ed51…`) |
| τ grid | `{4.80, 4.65, 4.55, 4.45, 4.30}`; first candidate τ*=4.55 |
| τ re-freeze rule | Compute reference `S(τ)` on DISCOVERY on stand-still. If `S(4.55) ∈ [0.10, 0.90]` keep τ*=4.55; else take first of `[4.65, 4.45, 4.80, 4.30]` with `S ∈ [0.10,0.90]`; if none, G2 FAIL → stop E2, report owner; no CONFIRMATION. Addendum recorded before SELECTION. |
| S(τ) | mean over seeds of `1[T_finish(s) ≤ τ and not cracked(s)]`; time from stand-still complete measurement; cracked/timeout count 0, never imputed |
| Bootstrap | seed-level (both sides averaged within seed then paired); 10,000 resamples; RNG seed `20261224`; 95% percentile CI |
| E1 mechanism hypotheses | H-E01 speed potential (effective_vx>0.38 arm not worse finish_by_deadline than 0.38 and lower t_finish median via paired seed bootstrap); H-E02 high-speed instability tracks egg offset (crack rate rises with vx; crack-episodes' egg_off peak before crack > same-arm finish episodes); H-E03 gap mainly start (t_25 share >50% of t_finish diff or 0.30→0.38 t_25 diff > rest sum); H-E04 dyn improves frontier (non-dominated and lower crack rate at equal finish_by_deadline or faster at equal crack rate) |
| E1 Pareto | x = S(τ) grid + finish_by_deadline rate, y = crack rate; non-dominated set; house:hard not primary axis |
| E2 shortlist | ≤3 non-dominated DISCOVERY arms; tie-break: S(4.55), then lower crack rate, then house:hard points, then simpler arm, then smaller vx |
| E2 selection | SELECTION: shortlist + reference; pick max ΔS(τ*) point estimate; if candidate diff <0.02 or CI crosses 0 → INCONCLUSIVE (report owner, no forced pick) |
| E2 confirmation verdict | SUPPORTED if ΔS point >0 and CI95 lower >0; REFUTED if CI95 upper <0; else INCONCLUSIVE. Proxy validity only; no training/submission authorized |
| Budget caps | E0 ≤15 min, E1 ≤45 min, E2 ≤25 min, buffer 5 min, total hard cap 90 min (Mac wall clock, `budget.py` ledger) |
| Stop conditions | stage hits 80% of its cap before completion or projected > cap → stop + report owner (no silent expansion); any unexplained failed/invalid TS run >0 → stop; stand-still opponent contact/crack >5% of check seeds → stop/redesign; thresholds not edited post hoc |
| Tooling | `duckbench simulate egg-run <strategy.json> --seeds ... --opponent <abs file>` (saves episode-N.traj + run.json; no `--json`); house tiers via `tools/eval_ts.py`; offline metrics via `duck-rl/tools/egg_e1_metrics.py` (reuses `egg_parity.read_traj` + `DuelWorld.replay`) |
| Deliverables | `experiments/egg-run-e0-e2-2026-12-24/{PREREG.md,E0/,E1/,E2/,opponents/,arms/}` + code `duck-rl/duck_rl/program.py`, `duck_rl/duel.py`, `duck-rl/configs/egg-run/*.py`, `duck-rl/tools/egg_e0_contract.py`, `duck-rl/tools/egg_e0_probe.py`, `duck-rl/tools/egg_e1_metrics.py` |

## Non-negotiables
- No `train.py`; no export of new weights; `mv_6e559ee516b8` unchanged.
- No official submit/activate/leaderboard write API; no hidden seeds.
- Do not touch CONFIRMATION before candidate/τ/criteria frozen in an addendum.
- Do not relabel 0-31/200-215 as fresh; do not impute censored finish times.
