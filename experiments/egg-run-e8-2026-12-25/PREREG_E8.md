# EGG-RUN-E8 training round PREREG (frozen 2026-12-25, before any E8 run)

Owner instruction: "继续训练，追上quacker-yyc"; pre-authorized.

## Evidence
K130 (E6, vx44 w_egg 2.0): crack +6.25 pp — too much. K131 (E7, vx44 w_egg 3.0, same seed 1203):
crossing −228 ms with crack point +0.78 pp but BOTH gate reads failed the frozen CI-width clause
(CI95 upper +2.34/+2.73 pp > +2 pp) — a power failure at 128 seeds (difference = 1–2 events).
Candidate E7 closed per prereg; this is a NEW arm + a POWERED gate.

## Design (single variable vs E7)
- Config `duck-rl/configs/egg-run/e8_vx44_egg4.py`: identical to e7_vx44_egg3.py except
  w_egg 3.0 -> 4.0. Program egg-run-vx44.json; resume E5 last.pt; seed 1203; 60 min; smoke 2 min first.

## Gate (fresh stand-still pool 6843-7098, 256 seeds = 4×64 chunks, paired bootstrap 10,000, RNG 20261225)
Control = E5 export. Criteria (same thresholds, powered pool):
- t_finish: paired per-seed mean of per-seed median <= -0.05 s;
- S(4.65) point >= -5 pp;
- crack: point increment <= +2 pp AND paired CI95 upper <= +2 pp (at 256 seeds the CI half-width
  is ~halved: ~1.3-1.4 pp if the point difference stays ~1 pp).
ONE read. Pass -> submit E8 export. Fail -> close the vx44 dose ladder at w_egg 4.0 and report the
family verdict; no further re-reads. No post-hoc edits.
