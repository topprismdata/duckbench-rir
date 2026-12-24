# EGG-RUN-E3-CLOSED-LOOP-1 PREREG (frozen 2026-12-25, before any E3 run)

Owner instruction: "批准，执行吧" (approve GPT E3 recommendation from EGG-RUN-E0-E2-CLOSE-1, 2026-12-25).
Scope: zero training (`train.py` calls 0, training minutes 0), zero official submissions/API writes, fixed weights
`mv_6e559ee516b8` (bin sha256 `6e559ee516b899bd504df22294fb6187d021056a97ecb0c0130c916a3eb6f573`). Isolated
`DUCKBENCH_HOME`/`DUCKBENCH_RUNS_DIR`, `DUCKBENCH_NO_UPLOAD=1`. Wall budget: target 45-60 min, hard cap 90 min.

## Frozen inputs
- Design authority: GPT verdict `EGG-RUN-E0-E2-CLOSE-1` (saved `duck-rl/docs/egg-run-e0-e2-gpt-verdict-v1-2026-12-25.md`), R4 §4.3-4.6.
- Stand-still Tier2 opponent: `experiments/egg-run-e3-2026-12-25/opponents/stand-still.json` (copy of E1 opponent sha `18d0b9fe…`).
- Reference arms: B0 vx038 = feed038 strategy; B1 vx042; B2 vx040; B3 dyn; all from `experiments/egg-run-e0-e2-2026-12-24/arms/` (unchanged copies under E3/arms).
- Speed contract `FEED_AUTHORITATIVE`: `go.feed.vx` only speed source; `command.vx` pinned 0.45 in all E3 arms.
- Runtime support check required before use: D1-D4 use duck-program/2 expressions `choose`, `egg_off`, `t_state`, `since`, `delta`, `mod`; TS compile + Python `egg_parity.py` must PASS on smoke seeds 200-203 (historical).

## Seed pools (checked unused for egg-run before freeze; any all-repo grep hit was non-egg)
| Pool | Seeds | n | Use |
|---|---|---:|---|
| HISTORY | 5000-5255 | 256 | E3-A forensics only (re-generated trajectories, never fresh) |
| DISCOVERY | 6000-6063 | 64 | threshold calibration + D4 duty-cycle calibration |
| SELECTION | 6064-6127 | 64 | dynamic arm selection |
| CONFIRMATION | 6128-6255 | 128 | one-shot confirmation |

## E3-A historical trajectory forensics (HISTORY pool, B1 vx042 + B0 vx038, 5128-5255)
Re-generate stand-still trajectories under frozen config (E1/E2 traj were deleted; register this). Replay via
`tools/egg_e1_metrics.py --signals` to obtain per-row traces (qpos-based). Analyze cracked episodes in windows
400/200/100/50 ms before crack (tick = 50 Hz, 5-row program tick):
- H-E05a: at same speed & segment, higher egg_off predicts crack within 0.2 s (compare crack episodes' egg_off at t_crack−0.2 vs matched intact episodes at same progress; report AUC/means).
- H-E05b: delta egg_off over 0.2 s adds predictive value beyond level (logistic/AUC direction; descriptive).
- H-E05c: there exists an early observable recoverable risk state (egg_off > 0.6 while intact, with >= 0.2 s lead before crack); report lead time distribution.
- E3-A records egg_dx vs egg_dy at crack, segment share (t25/t50/t75) of crack episodes vs finish episodes.
Descriptive only; no threshold tuned on HISTORY (hidden confirmation pooling: thresholds calibrated on DISCOVERY only).

## E3-B control arms (thresholds calibrated on DISCOVERY, frozen before SELECTION)
Base speed 0.42, slow speed v_safe=0.30.
- D1 `choose(egg_off > th, 0.30, 0.42)` — offset threshold slow.
- D2 `choose(egg_off > th or (egg_off > th0 and since(egg_off > th) < hold), 0.30, 0.42)` — hysteresis (th0 = th − 0.10, hold = 0.30 s).
- D3 `choose(egg_off > th or delta(egg_off, 0.2) > g, 0.30, 0.42)` — growth warning, g = 0.20.
- D4 matched open-loop: `choose(mod(t_state, 1.0) < p, 0.30, 0.42)` with p = DISCOVERY D1 go-tick slow fraction rounded to 0.05, period 1.0 s (same duty cycle, no state dependence).
### DISCOVERY calibration (seeds 6000-6063)
Grid th ∈ {0.45, 0.55, 0.65} for D1 (v_safe 0.30). Measure S(4.65), finish_by_deadline, crack rate vs B1 vx042 (same pool).
Selection rule for th: among th with S(4.65) ≥ S(vx042) − 0.05 (non-inferiority), pick the lowest crack rate (tie-break: higher S(4.65), then smaller th).
If none satisfies the constraint, stop E3-B and report "no eligible threshold" (no SELECTION).
After th frozen: build D2, D3 (th0, hold, g as above), calibrate p from D1 DISCOVERY trace (go-tick fraction at 0.30), build D4.
### SELECTION (seeds 6064-6127)
Arms: B1 vx042, D1, D2, D3, D4 (stand-still trajectories; paired seed bootstrap 10,000, RNG 20261224).
Gate M (vs B1 vx042):
- crack rate change ≤ −5 pp AND paired CI95 upper < 0;
- S(4.65) change non-inferior: point ≥ −5 pp AND paired CI95 lower ≥ −5 pp;
- vs D4 matched open-loop: crack rate lower (point) with paired CI95 upper < 0 (extra egg protection at same duty cycle).
Pick main dynamic candidate = among D1-D3 passing all three, lowest crack rate (tie-break higher S(4.65), then simpler D1<D2<D3).
If none passes → record "Gate M not met at SELECTION", no dynamic CONFIRMATION; report vx042 vs feed038 S(τ) curve only.
### CONFIRMATION (seeds 6128-6255, one shot)
Candidate vs B1 vx042 vs D4; primary = Gate M criteria re-evaluated on CONFIRMATION (same thresholds).
Secondary: finish_by_deadline, crack rate, S(τ) curve at 4.30/4.45/4.55/4.65/4.75/4.85, house:hard (candidate & vx042, 128 seeds),
feed038 sparring (candidate), Tier3 opponents vx042/vx046/feed038 (candidate), feed038 self-play symmetry check (seeds 6128-6191).
Gate P (competitive): candidate vs feed038, ΔS(4.65) ≥ +5 pp with CI95 lower > 0; crack increment one-sided 95% upper ≤ +2 pp;
house:hard regression ≤ 5 pp; Tier3 aggregate positive. No submission regardless.

## Verdict rules
- Wall clock > 90 min: stop, report partial.
- Any invalid TS run / parity failure: stop stage.
- Any candidate fails Gate M: honest FAIL, no training/submission.
- No threshold edits post hoc; no official API write.
