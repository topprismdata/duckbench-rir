# EGG-RUN-E5 training round — summary (2026-12-25)

PREREG: `PREREG_E5.md` (sha256 `44813025…`, frozen before the run). Training pre-authorized.

## Training
- Config `duck-rl/configs/egg-run/e5_vx42_egg2.py`, program `egg-run-vx42.json` (feed.vx 0.42,
  w_egg 2.0, egg threshold 0.5; all else = baseline). Warm steer-walk@1, seed 1202.
- 60 min, 26,927,104 steps (7476 sps), state=done. Export: best-by-TS checkpoint ckpt-18751488,
  in-loop TS eval (seeds 200-215, house easy/medium/hard) **1.000 pts (96 W 0 D 0 L)** vs start 0.042.

## Gate (fresh stand-still pool 6500-6563, paired bootstrap 10,000, RNG 20261225)
| arm | S(4.65) | fbd | crack | t_finish med |
|---|---:|---:|---:|---:|
| c0 (zero-training vx042) | 0.6953 | 0.7500 | 0.2422 | 4.56 |
| e5-train | 0.9219 | 0.9844 | 0.0156 | 4.54 |

ΔS +0.2266 [CI95 +0.1482,+0.3047]; Δcrack −0.2266 [−0.2969,−0.1562]. **GATE PASS** (all three criteria).

## Submission
- Entry `8yaatqgii7ex` (mv_be57fa09fe49), rating **1640** after first 4 matches (2–0–2 W–L–D:
  D vs @scrooge, D vs @quacker-yyc, W vs @emil-lio, W vs Arena medium), replacing the 1239 entry
  (`njz57x89dwxu`). Entry keeps playing rated matches ~hourly; re-check with
  `duckbench result 8yaatqgii7ex`.
- Training solved both axes that E3/E4 zero-training levers could not: S(4.65) and crack rate
  simultaneously. Egg Run training line is now open for a second round (e.g. house:hard curriculum
  or w_egg dose) if the ladder needs it.
