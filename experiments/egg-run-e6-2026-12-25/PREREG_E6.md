# EGG-RUN-E6 training round PREREG (frozen 2026-12-25, before any E6 run)

Owner instruction: "继续训练，追上quacker-yyc" (2026-12-25); training/submissions pre-authorized.

## Evidence (official ladder, entry 8yaatqgii7ex)
- vs quacker-yyc (m_dzqmdu5ooc 3-3): all 3 lost rounds "they crossed the line first at 4.5 s";
  our wins cross at 4.6 s or their egg cracks.
- vs scrooge (m_suyy938k45 3-3): same pattern — their wins at 4.5 s, ours at 4.6 s.
- The gap to #1 is a ~100 ms crossing-time deficit, not egg safety (our gate crack 0.0156).

## Design (single variable vs E5)
- Program `duck-rl/programs/egg-run-vx44.json`: go.feed.vx 0.42 -> 0.44 (only change).
- Config `duck-rl/configs/egg-run/e6_vx44_resume.py`: identical to e5_vx42_egg2.py except PROGRAM
  and docstring; warm start = E5 export (mv_be57fa09fe49) via `--resume submissions/egg-e5-vx42-egg2/last.pt`
  (optimizer state continued; crossing-time adaptation at 2x the egg-penalty recipe).
- Dose: 60 min, seed 1203. Smoke 2 min first (exit 0, non-degenerate TS).
- Expected effect (pre-registered): crossing ~4.5 s (−100 ms), crack stays < 0.10.

## Gate (fresh stand-still pool 6575-6638, paired bootstrap 10,000, RNG 20261225; control = E5 export)
- t_finish: paired per-seed mean of per-seed median <= -0.05 s (faster);
- S(4.65) point >= E5 - 5 pp;
- crack: point increment <= +2 pp with paired CI95 upper <= +2 pp.
Pass -> submit (replaces current entry; direction authorized). Fail -> honest FAIL + KB entry, no submit.
No post-hoc edits; gate read once.
