# EGG-RUN-E4 segment-speed probe — summary (2026-12-25)

Zero training, zero submissions. PREREG: `PREREG_E4.md` (sha256 `d1fb2c5f…`, frozen before any E4 run).
Weights `mv_6e559ee516b8` unchanged; stand-still Tier2 opponent.

## Result — DISCOVERY (seeds 6300-6363), honest FAIL

| arm | S(4.65) | fbd | crack | ΔS vs c0 [CI95] | Δcrack vs c0 [CI95] | gate |
|---|---:|---:|---:|---|---|---|
| c0 (constant 0.42) | 0.6016 | 0.6797 | 0.3047 | — | — | control |
| s1 (t>3.5: 0.44→0.38) | 0.6641 | 0.6875 | 0.3125 | +0.0625 [−0.0078,+0.1406] | +0.0078 [−0.0703,+0.0781] | FAIL |
| s2 (t>4.0: 0.44→0.38) | 0.6953 | 0.7031 | 0.2891 | +0.0938 [+0.0234,+0.1719] | −0.0156 [−0.1016,+0.0625] | FAIL |
| s3 (t>3.5: 0.44→0.36) | 0.6719 | 0.6953 | 0.2969 | +0.0703 [−0.0078,+0.1484] | −0.0078 [−0.0859,+0.0703] | FAIL |

Gate required crack ≤ −5 pp with CI95 upper < 0 and S(4.65) point ≥ −5 pp. No arm met the crack
criterion. Per PREREG: no CONFIRM pool use (6364-6427 untouched), no training.

## Interpretation

- Speed shaping **does** lift S(4.65) (s2 +9.4 pp, CI excludes 0) — early speed pays, consistent with E2.
- It does **not** cut crack: late slowdown at t>3.5/4.0 does not prevent late cracks, consistent with
  E3-A (cracks are driven by egg_off level near the end, not by sustained high speed alone).
- Second consecutive falsified zero-training lever (after E3-B egg_off thresholds). The remaining lever
  is policy training with crack-aware reward shaping — that needs a new PREREG, fresh pool, and
  training budget; not started here.
