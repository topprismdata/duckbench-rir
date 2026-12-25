# EGG-RUN-E5 training round PREREG (frozen 2026-12-25, before any E5 run)

Owner instruction: "继续参赛" (2026-12-25); training/submissions pre-authorized.
Evidence chain: K126/K127 (feed.vx authoritative; R1 invalid) + E0-E2 (vx042 S(4.65) supported)
+ E3 (egg_off slowdowns falsified) + E4 (t_state speed shaping: S up, crack flat).

## Design (single arm, one variable family vs baseline)
- Program `duck-rl/programs/egg-run-vx42.json`: go.feed.vx = 0.42 constant (same wz logic as egg-run.json).
- Config `duck-rl/configs/egg-run/e5_vx42_egg2.py`: warm steer-walk@1 (mv_515d077e9b30), HOST raw,
  RAW_COMMAND go vx 0.45 pinned (FEED_AUTHORITATIVE). vs baseline.py the ONLY changes:
  (a) program feed.vx 0.3 -> 0.42; (b) w_egg 1.0 -> 2.0 and egg penalty threshold 0.6 -> 0.5
  (clip(egg_off_self - 0.5, 0, 1.5)). All other knobs identical (w_prog 1.5, w_win/loss 10, LR 1e-4,
  gamma 0.995, opponents house:easy+house:medium, TS_EVAL seeds 200-215 select best).
- Dose: 60 min, seed 1202. Rate calibration: egg-ctrl60 (same challenge/host) 14,188,544 steps /
  3601.8 s = 3939 sps -> expect ~14M steps. validate_budget.py not used: its IT_LINE text-log format
  does not match this kit's JSONL logs (same as K122-K125 rounds); rate taken from stats.json instead.
- Smoke: 2 min first; must exit 0 and show non-degenerate TS eval before the 60-min launch.
- Training via o2ctl service (resource-guard: no concurrent sims during training).

## Gate (post-training, fresh stand-still pool 6500-6563, paired bootstrap 10,000, RNG 20261225)
Trained export vs C0 (zero-training vx042, same pool): pass requires BOTH
S(4.65) >= C0 - 5 pp AND crack <= C0 - 5 pp with paired CI95 upper < 0.
Plus: in-loop start_vs_trained must show improvement vs house:medium.
Pass -> submit candidate for official ladder evaluation. Fail -> honest FAIL, KB entry, no resubmit.
No post-hoc config edits; no extra seeds after gate read.
