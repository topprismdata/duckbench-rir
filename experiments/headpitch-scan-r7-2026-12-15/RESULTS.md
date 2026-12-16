# Sprint head_pitch scan on r7 incumbent (2026-12-15)

Zero-training program-level scan: drive+finish both set to head_pitch X, weights = r7 incumbent
(drive mv_1eb43cdeffba / base-0, finish mv_ce82786c9824 / policy). Official CLI `simulate sprint
strategy.json --seeds 8-39 --brief --json`, panel 8-39, deterministic.

| head_pitch | result (best 16/32) | worst | finished | falls | paired vs 0.60 median |
|---|---|---|---|---|---|
| 0.60 (incumbent) | 2.2210 s | 2.327 | 32/32 | 44 | — |
| 0.65 | 2.2180 s | 2.270 | 32/32 | 43 | -8.0 ms (19/12 win) |
| 0.70 | 2.2190 s | 3.69 | 32/32 | 44 | +1.0 ms (14/16) |
| 0.75 | 2.2270 s | 30 s (DNF) | 30/32 | 37 | +5.5 ms (13/18), 2 DNF |

Verdict: 0.65 is a small free win (-8 ms median, 19/32 seeds faster, worst drops 2.327 -> 2.27);
0.70 no gain in the headline and worse tail; 0.75 DNF. Hold 0.65 as a deployment-layer candidate
(not mixed into the pre-registered r9 single-variable arms; evaluate after r9 settles).

Artifacts: hp_*/panel_8-39.json, hp_*/strategy.json, hp_*/program.json.

## Caveats (added same day)
- The −8.0 ms is **selection-band-only (8-39)**, and 19/12 wins is weak paired evidence.
  Per project precedent (wobbly r65/r66: winner's curse on the registration band, direction
  reversed on fresh seeds 40-63), any deployment switch to head_pitch=0.65 requires a fresh-band
  confirmation (e.g. seeds 40-63) before being treated as a confirmed gain. Label it: candidate,
  not confirmed.

## Fresh-band confirmation (seeds 40-63, 2026-12-15) — REVERSED
| head_pitch | result (best 16/24) | worst | finished |
|---|---|---|---|
| 0.60 (incumbent) | 2.2110 s | 2.277 | 24/24 |
| 0.65 | 2.2190 s | 2.265 | 24/24 |

Paired 40-63 (0.65 − 0.60): median **+4.0 ms** (slower), mean +4.7 ms, 9 wins / 13 losses.
**Verdict: the −8 ms on 8-39 was selection-band noise (winner's curse, same pattern as wobbly
r65/r66). head_pitch=0.65 is CLOSED; keep 0.60. No deployment change.**
