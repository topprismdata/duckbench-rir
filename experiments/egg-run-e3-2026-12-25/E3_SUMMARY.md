# EGG-RUN-E3-CLOSED-LOOP-1 — final summary (2026-12-25)

Zero training, zero official submissions/API writes. Fixed weights `mv_6e559ee516b8`.
PREREG: `PREREG_E3.md` (sha256 in `PREREG_E3.sha256`, frozen before any E3 run).
Wall clock: within the 90 min hard cap; all stages ran on isolated `DUCKBENCH_HOME`, `DUCKBENCH_NO_UPLOAD=1`.

## E3-A — historical trajectory forensics (HISTORY 5000-5255, vx038/vx042)

Regenerated stand-still trajectories (512 ep/arm); details in `E3A/e3a_report.md`, `E3A/e3a_forensics.json`.
- Crack episodes are late: median crack time 4.56 s (vx042) / 4.81 s (vx038), fraction of finish ≥ 0.93; no crack in first half.
- H-E05c (early recoverable risk state): all 105/105 vx042 and 48/48 vx038 cracked episodes crossed `egg_off > 0.6` intact with ≥ 0.2 s lead (lead median ~4.1–4.4 s, measured as crossing time).
- H-E05a (level predicts crack): egg_off level AUC rises sharply near crack — 0.2 s: 0.709, 0.1 s: 0.892, 0.05 s: 0.952 (vx042).
- H-E05b (delta adds value): Δ0.2 s AUC is poor (0.396 at 0.2 s, 0.526 at 0.1 s) — growth alone does **not** predict crack beyond level; this foreshadows D3's failure.

## E3-B — dynamic speed control (DISCOVERY 6000-6063 → SELECTION 6064-6127)

Runtime supports the stateful DSL (`choose`, `egg_off`, `t_state`, `since`, `delta`, `mod`) — TS compile + parity smoke PASS.
- DISCOVERY calibration froze th = 0.65 (only eligible threshold under S(4.65) ≥ S(vx042) − 0.05; v_safe = 0.30).
  D4 matched open-loop duty p = 0.05 (period 1.0 s) from D1 slow fraction.
- SELECTION (see `E3B/selection_report.md`, `E3B/selection_analysis.json`):

| arm | S(4.65) | fbd | crack | ΔS vs vx042 [CI95] | Δcrack vs vx042 [CI95] |
|---|---:|---:|---:|---|---|
| b_vx042 (B1) | 0.7422 | 0.8359 | 0.1641 | — | — |
| d1 | 0.7266 | 0.8438 | 0.1484 | −0.0156 [−0.0703,+0.0391] | −0.0156 [−0.0703,+0.0391] |
| d2 | 0.7031 | 0.8672 | 0.1172 | −0.0391 [−0.1016,+0.0234] | −0.0469 [−0.1016,0.0000] |
| d3 | 0.3516 | 0.7656 | 0.2266 | −0.3906 [−0.4844,−0.2969] | +0.0625 [+0.0000,+0.1250] |
| d4 | 0.6094 | 0.8281 | 0.1641 | −0.1328 [−0.2109,−0.0547] | 0.0000 [−0.0625,+0.0625] |

**Gate M: NOT MET.** No dynamic arm passed all three criteria. D1/D2 reduced crack only marginally (−1.6 / −4.7 pp,
CI upper not < 0, and not significantly better than matched open-loop D4). D3 (growth warning) is worse on every axis —
consistent with E3-A H-E05b. Per PREREG, no dynamic CONFIRMATION was run and no candidate was frozen.
Honest FAIL; no training, no submission.

## E3-C — Tier3 proxy calibration (seeds 6128-6191)

| matchup | rounds | mean pts (first-listed) | W/D/L |
|---|---:|---:|---|
| feed038 self-play | 128 | 0.500 | 59/10/59 — symmetric ✓ |
| vx042 vs feed038 (seeds 6128–6159) | 64 | 0.6875 | 44/0/20 |
| feed038 vs vx042 | 128 | 0.2695 | 32/5/91 |
| vx042 vs vx046 | 128 | 0.324 | 41/1/86 |
| feed038 vs vx046 | 128 | 0.320 | 41/0/87 |

Summaries in `E3C/tier3/*/summary.json`. Every eval plays each seed in both slots (2 rounds/seed).
Caveat: `vx042 vs feed038` used seeds 6128–6159 (32 seeds) while `feed038 vs vx042` used 6128–6191 (64 seeds),
so the two means are not complements (1 − 0.2695 = 0.7305 ≠ 0.6875); do not read them as a symmetric pair.
Self-play is symmetric; vx046 dominates both slower carriers
(consistent with E2: vx046 S(4.65) high, crack cost paid in stand-still only).

## E3-D — time-pressure curve (HISTORY 5000-5255, `E3D_time_pressure_curve.json`)

| τ | vx038 (feed038) | vx042 |
|---|---:|---:|
| 4.30 | 0.0000 | 0.0000 |
| 4.45 | 0.0000 | 0.0352 |
| 4.55 | 0.0137 | 0.3281 |
| 4.65 | 0.2891 | 0.7090 |
| 4.75 | 0.6777 | 0.7734 |
| 4.85 | 0.8926 | 0.7812 |

Speed buys early finishes (τ ≤ 4.65) at the cost of crack rate (0.2051 vs 0.0938); beyond τ = 4.75 the advantage
vanishes and inverts. The S(4.65) proxy advantage of vx042 is real but deadline-fragile.

## Verdict

- E3-A: risk state is observable early and level (not growth) predicts crack — supported.
- E3-B: **Gate M NOT MET** — no egg-offset-driven slowdown policy beats fixed vx042 on crack rate without
  sacrificing S(4.65); the dynamic-control lever is falsified at these thresholds.
- E3-C/D: calibration consistent with E2; S(τ) advantage is τ-local.
- Next step (requires owner decision): no training or submission authorized by this round.
  A future round would need a different lever (e.g. per-segment speed shaping from the E3-A crack-window
  evidence, or a new policy family), with a fresh PREREG and a fresh seed pool.
