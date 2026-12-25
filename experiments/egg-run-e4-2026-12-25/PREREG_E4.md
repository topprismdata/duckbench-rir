# EGG-RUN-E4 segment-speed probe PREREG (frozen 2026-12-25, before any E4 run)

Owner instruction: "继续参赛" (2026-12-25); training/submissions pre-authorized, no owner gate.
Scope: zero training (train.py calls 0), zero official submissions/API writes. Fixed weights
`mv_6e559ee516b8`. Isolated `DUCKBENCH_HOME`/`DUCKBENCH_RUNS_DIR`, `DUCKBENCH_NO_UPLOAD=1`.

## Rationale (from KB K127 + E3-A)
E3-A: crack episodes are late (median crack 4.56 s at vx042, finish-fraction >= 0.93); egg_off level
predicts crack near the end, growth does not. E3-B falsified egg_off-threshold slowdowns. Untested:
time-based (t_state) speed shaping — fast early, slow late — which preserves early finish advantage
while cutting late crack risk.

## Arms (weights unchanged; `command.vx` pinned 0.45; `go.feed.vx` authoritative)
- C0 control: constant 0.42 (copy of E3 b_vx042).
- S1: `choose(t_state > 3.5, 0.38, 0.44)`
- S2: `choose(t_state > 4.0, 0.38, 0.44)`
- S3: `choose(t_state > 3.5, 0.36, 0.44)`
Opponent: stand-still (`experiments/egg-run-e3-2026-12-25/opponents/stand-still.json`).

## Seed pools (grep-verified unused for egg-run before freeze)
| Pool | Seeds | Use |
|---|---|---|
| DISCOVERY | 6300-6363 | 64 | screening, all arms |
| CONFIRM | 6364-6427 | 64 | one-shot, only if a discovery arm passes |

## Gate (paired seed bootstrap, 10,000, RNG 20261225)
Discovery pass (vs C0): crack rate change <= -5 pp AND paired CI95 upper < 0; S(4.65) point >= -5 pp.
Confirm (one shot, only passing arms): crack <= -5 pp AND CI95 upper < 0; S(4.65) point >= -5 pp
AND CI95 lower >= -5 pp. Any arm passing confirm -> design training round (new PREREG, fresh pool).
No arm passing discovery -> honest FAIL, no confirm, no training. No post-hoc threshold edits.
