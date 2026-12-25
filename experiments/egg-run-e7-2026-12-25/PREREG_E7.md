# EGG-RUN-E7 training round PREREG (frozen 2026-12-25, before any E7 run)

Owner instruction: "继续训练，追上quacker-yyc" (2026-12-25); pre-authorized.

## Evidence
E6 (K130): vx44 resume crossing −446 ms vs E5 (4.12 s vs 4.56 s median) but crack +6.25 pp
(0.078 vs 0.016, CI95 [+0.0156,+0.1172]) — exceeded the frozen +2 pp ceiling. Speed works; the egg
penalty dose is the limiting knob at vx44.

## Design (single variable vs E6)
- Program `duck-rl/programs/egg-run-vx44.json` (unchanged, feed.vx 0.44).
- Config `duck-rl/configs/egg-run/e7_vx44_egg3.py`: identical to e6_vx44_resume.py except
  w_egg 2.0 -> 3.0 (docstring notes it). Resume from E5 export last.pt (same as E6: comparing
  E6 vs E7 isolates the w_egg dose on the same init, program, seed-family).
- Dose: 60 min, seed 1204. Smoke 2 min first.

## Gate (fresh stand-still pool 6639-6702, paired bootstrap 10,000, RNG 20261225; control = E5 export)
- t_finish: paired per-seed mean of per-seed median <= -0.05 s (faster than E5);
- S(4.65) point >= E5 - 5 pp;
- crack: point increment <= +2 pp with paired CI95 upper <= +2 pp (the criterion E6 failed).
Secondary (descriptive): E7 vs E6 on the same axes (is the egg dose buying crack back at speed cost?).
Pass -> submit. Fail -> honest FAIL + KB entry, no submit. No post-hoc edits; gate read once.
