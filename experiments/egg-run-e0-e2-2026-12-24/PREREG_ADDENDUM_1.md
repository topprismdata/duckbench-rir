# PREREG addendum 1 — tau* re-freeze after E1 (before SELECTION / CONFIRMATION)

Frozen 2026-12-25, before any SELECTION or CONFIRMATION run. Base PREREG sha256 `70636b9e0ad1c723bc8edec0ec75f6c072ae558c8cf289370e31c4a12b0c8899`.

## Inputs (DISCOVERY 5000-5063, stand-still Tier2, frozen weights mv_6e559ee516b8)
- E1 artifact: `experiments/egg-run-e0-e2-2026-12-24/E1/e1_analysis.json`; report `E1/e1_report.md`.
- Reference feed038 (`vx038` arm = feed.vx 0.38) on DISCOVERY: S(τ) = {4.80: 0.8359, 4.65: 0.2891, 4.55: 0.0078, 4.45: 0.0, 4.30: 0.0}.
- Pre-registered rule: keep τ*=4.55 if reference S(4.55) ∈ [0.10, 0.90]; else first of [4.65, 4.45, 4.80, 4.30] with S ∈ [0.10, 0.90].
- S(4.55)=0.0078 ∉ [0.10,0.90] → next candidate 4.65 has S=0.2891 ∈ [0.10,0.90] → **τ* = 4.65**. (No threshold edited; rule applied verbatim.)

## DISCOVERY E1 Pareto (axes: S(4.65)↑, finish_by_deadline↑, crack_rate↓)
Non-dominated: `vx034`, `vx036`, `vx040`, `vx042`, `vx046`, `dyn`.
Shortlist (≤3, ordered by S(4.65), then crack rate, then house:hard, then simpler, then smaller vx):
**`vx046` (S=0.711, crack 0.281), `vx042` (S=0.703, crack 0.180), `vx040` (S=0.539, crack 0.125)**.
Reference for ΔS: frozen `feed038` strategy (`experiments/egg-run-2026-12-24/candidates/feed038`, sha256 submission.json `70936d51…`), which is identical to E1 arm `vx038`.

## E1 mechanism verdicts (descriptive, fixed weights)
- H-E01 speed potential: NOT supported (all vx>0.38 arms lose finish_by_deadline; none with CI>0 on fbd; higher vx lowers t_finish median but increases crack rate so fbd falls).
- H-E02 instability tracks egg offset: NOT supported as stated (crack rate non-monotone 0.30→0.34 dip; crack pre-peak egg_off 1.077 > finish p95 0.602 — the second half holds).
- H-E03 start-share: NOT supported (t25 share 0.21).
- H-E04 dyn improves frontier: NOT supported (dyn non-dominated but at equal fbd vx036 has lower crack rate 0.070 vs 0.086).

## Frozen E2 protocol (unchanged from PREREG)
- SELECTION pool 5064-5127 (64 seeds): shortlist 3 + reference feed038; stand-still traj (S(τ*)) + house:easy/medium/hard (Tier1 diagnostic) + feed038 sparring (for non-self candidates).
- Selection: pick max ΔS(τ*) vs reference; if top-two diff < 0.02 or paired CI vs reference crosses 0 → INCONCLUSIVE (report owner, no forced pick).
- CONFIRMATION pool 5128-5255 (128 seeds), one shot after a second addendum freezes the main candidate: main vs reference, stand S(τ*) (primary) + house:hard points (secondary) + feed038 sparring if candidate≠feed038; 10,000 paired seed bootstrap, RNG seed 20261224; SUPPORTED if ΔS>0 and CI95 lower>0; REFUTED if CI95 upper<0; else INCONCLUSIVE.
- No training, no official submission, budget cap 25 min for E2.
