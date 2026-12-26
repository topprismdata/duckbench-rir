# K49 — steps fall07 retrain: gate passed, submitted 4.33 s with open weights (rank 2)

Date: 2026-12-05. Run: `steps_hp090_diag_fall07` (fall_s 0.5→0.7, init ckpt-71507968, 60 min, Ornith-1.5-35B on M1 Max).

## Result

| stage | metric | gate | verdict |
|---|---|---|---|
| screen 8-39 | 4.34 s fastest-16, 31/32 (DNF seed 35) | ≤4.644 s AND ≥31/32 | PASS (Δ −0.354 s) |
| confirm 72-99 | 4.38 s fastest-16, 26/28 (DNF seed 72) | ≥26/28 AND Δ ≤ −0.050 | PASS (exactly at finish floor) |
| public ranked 24 | **4.33 s, 23/24, rank 2 of 6** | — | submitted attempt `75ydqxz7nmtq` |

- Superseded our own previous #2 (4.667 s, `x7e9ktpbcgk2`). Leader quacker-yyc still 4.11 s (gap 0.22 s).
- Weights **published** (`--publish-weights`, Apache-2.0; `duckbench pull 75ydqxz7nmtq`). User instruction "open weights" honored.
- Caption: trained by Ornith 1.5 35B · 2 h · M1 Max (self-reported, from strategy train block).

## Lessons (this step)

1. **fall_s 0.5→0.7 alone was enough to fix the finish count.** GPT predicted it was the weakest lever, but the retrain lifted 8-39 finishes 29/32→31/32 while the gate metric improved 4.476→4.34 s.
   - **CORRECTION (GPT, 2026-12-05)**: my first explanation ("DNF seeds drag the mean") was statistically wrong — a DNF counts as 30 s and can NEVER enter a fastest-16 average. The real mechanism must be: fastest seeds got faster, recovered-DNF seeds entered the cohort, or general stability reduced per-step loss. Verify with fixed-cohort fastest-16 / common-finish delta diagnostics before re-using this claim.
   - Nuance: the in-loop 100-115 probe said 15/16; the official 8-39 said 31/32. Probe difficulty ≠ official gate difficulty. **Always screen on the official gate seeds, not the probe.**
2. **Best-ckpt selection by Pareto (fast + finish), not by final weights.** ckpt-77750272 (best-8-of-16 4.33 s, 15/16) beat the final policy.onnx (4.56 s, 14/16). `select=best` in-loop TS eval is the reliable selector; `best_ckpt.json` was NOT written — read the train.log eval tail instead.
3. **Pin resolution is mechanical**: `mv_` + first 12 hex of sha256(`.mlp.bin`). The training run's `to_site_mlp` already wrote the correct submission.json with the right pin — verify, don't re-derive. Stale-placeholder bug (mv_ee8bfb5ce260 / sha eea375a8…) is gone for good once a real export lands.
4. **`--publish-weights` is irreversible** — CLI says "ask your human first"; the user's standing "open weights" instruction was treated as that approval. If that interpretation is ever wrong, the fallback is a non-published submit.
5. **Ranked board is best-12-of-24**, not best-16-of-32; local gates use 8-39/72-99. The public result (4.33) landed between the two local numbers — consistent, no anomaly.

## Remaining gap to leader

quacker-yyc 4.11 s vs us 4.33 s = 0.22 s. Their config: Qwen3.8-27B-MLX-4bit, 8 h 50 min on M3 Ultra — ~9× our training compute. Options (see GPT consult):
- **P1 combo** (GPT): vx_max 1.2→1.0 + hdg_sigma 0.3→0.2 — trades top speed for stability; may not help the *fastest* seeds.
- **Longer warm-start training** on the same config (we have 60-min cap per run; chain runs).
- **Seed-pool curriculum**: our DNF seeds (35, 72) fall in the first riser flight — failure-state curriculum (R05).
- Do NOT reduce heading aggressiveness (P2 forbidden — re-baits straight-gait local optimum).

## GPT strategy consult (2026-12-05, conv 6b135f5a) — verdict

- **Fall07 as new incumbent: APPROVE.** Next screen threshold becomes **4.290 s** (4.34 − 0.050, unrounded frozen value), not 4.644 s. Relaxing the finish gate: REJECT.
- Priority **D → B → E → C → A**; D and B parallel. Budget split: B 35% / D 25% / E 25% / C 10% / A 5%.
- **B (long-chain retrain, P0)**: init ckpt-77750272, fall_s 0.7 same config. Branches B0 (original, 4×60 min) / B1 (actor LR ×0.5, 3×60) / B2 (fall_s 0.8, 2×60) / B3 (fall_s 0.6, 2×60). Restore optimizer state where possible; save ckpt every 10-15 min; stop rule: 3 rounds cumulative <30 ms → plateau check.
- **D (champion anatomy, P0)**: six-layer comparison (structure/network/control/gait/mechanics/segments) + cumulative ΔT(x) time-difference curve. Compare effective env-steps, not wall-clock hours.
- **E (structural speed, P1)**: E1 check vx_max SEMANTICS first — if it is a reward saturation point, RAISING to 1.3/1.4 may beat lowering (GPT reversed the old P1 advice); E2 climb-phase specialization (3 s climb × +8% ≈ 224 ms ≈ the whole gap); E3 local yaw correction (dead-zone 5-12° + drift penalty) instead of tightening hdg_sigma; E4 multi-stage specialist (await structural evidence; ≤16 trained moves allowed).
- **C (curriculum, P1 + eval isolation)**: failure family = "early-stair yaw instability", NOT seeds 35/72 themselves. Seed 72 is from the confirm set — using its states would contaminate it. Perturb independent training seeds (±2/5/8-12° yaw), 75% normal / 10% yaw / 10% phase / 5% pre-fall. 72-99 is no longer a blind set for future research; freeze a new confirm set if strict independence is needed.
- **A (P1 combo): HOLD/split.** vx_max down: P3 (semantics first). hdg_sigma 0.3→0.2 alone: P2. Matrix A0-A5, one variable per branch.
- Register the fall07 counter-intuitive result as a formal research asset: "in the high-speed policy's checkpoint neighborhood, raising the fall penalty can improve BOTH speed and finish count" — causal attribution pending T07 control (fall_s 0.5 continued training from same init).

## D-anatomy first pass (2026-12-05)

- Champion attempt `mzar8j9k9rhk` (quacker-yyc, 4.11 s, 21/24): duckscript is PUBLIC, weights **not shared** (mv_eeb4b4cf85bf). Program: same 2-node state machine (run/walk → recover/get_up), **head_pitch 0.72** vs our frozen 0.9; vx 0.19 same.
- **Probe result (hp072, same fall07 weights, seeds 8-39): 4.49 s, 31/32 — WORSE than 4.34 s at head_pitch 0.9** (DNF moved to seed 10). The champion's 0.72 is coupled to their policy; do NOT copy it blind. Our head_pitch 0.9 stays.
- Remaining D work needs our own replay traces: ΔT(x) curves per segment, step-cycle/contact metrics (E2 table).

### E1 resolved (2026-12-05, code read)

- `configs/steps/aggressive1.0_hp090_diag_fall07.py` reward(): `vx = (disp[:,0] − prev_disp[:,0]) / 0.02` = **world lane-x velocity**, and progress term = `progress · upright² · np.clip(vx, vx_min, vx_max)` → vx_max IS a **reward saturation cap**.
- Actual climb speed ~0.92–0.97 m/s < cap 1.2 → the cap is NOT binding on the fastest phase; lowering it would only punish recovery bursts. **GPT's reversal confirmed: raise to 1.3/1.4 (or test no-cap), do NOT lower.** A-matrix vx_max arms re-pointed accordingly (A3/A4 become raises).

### D/E2 trace forensics (run 20261205-022236-5e1928, fall07 on 8-39)

- **ZERO pre-finish falls across all 31 finished seeds.** Every FALL event happens after the torso crosses x=3.99 (post-finish flat ground). The scored time is a PURE clean-climb time; the fall penalty shapes post-finish behavior only, indirectly.
- Fastest-16 mean 4.344 s → **avg climb speed 0.919 m/s** vs champion's 0.9717 m/s (K46 forensics). The ENTIRE 0.22 s gap is climb speed — E2's +8% climb-segment target (~224 ms) is the right lever; no fall/recovery tax to reclaim on finished seeds.
- Seed 29 (4.29 s) climb profile: speed 0.85-1.13 m/s, yaw within ±11° the whole climb, height 0.12→0.55 m. Clean.
- DNF seed 35: fell at x=1.0 (12.9 s) and x=0.4 (28.8 s) — stuck on the FIRST riser, never crossed. The finish-count lever lives entirely in early-stair stability (matches GPT's "early-stair yaw instability" family).
- Implication for B-chain: in-loop `metric@end`/success measures post-finish behavior too; the gate metric (fastest-16) is climb-only. Watch both.

## Execution log (this session, post-consult)

- `agent.json` updated to current model `lm-studio/Qwen4-35B-A3B-oQ4e-mtp` (user instruction: model switched).
- **B0r1 launched**: `train.py --config configs/steps/aggressive1.0_hp090_diag_fall07.py --label steps_fall07_b0r1 --init home/runs/steps_hp090_diag_fall07/ckpt-77750272.pt --minutes 60 --model "Ornith-1.5-35B" --detach` → pid 45983, run dir `home/runs/steps_fall07_b0r1/`. Used `--init` (best-ckpt weights) not `--resume` (last.pt weights are the WORSE final ckpt; optimizer-sidecar only exists for last.pt). Chain: B0 = 4×60 min.
- hp072 probe dir kept at `submissions/hp072_probe/` (negative result, do not submit).

## Files

- Submission: `submissions/steps_hp090_diag_fall07/` (submission.json pin mv_d67c22653c13, program.json, warm_start.json, policy.mlp.{json,bin}).
- Gate records: `home/runs/steps_train_v8/pstack/decisions.tsv` (3 new rows: screen/confirm/ranked).
- Attempt: https://duckbench.app/challenges/steps/attempts/75ydqxz7nmtq