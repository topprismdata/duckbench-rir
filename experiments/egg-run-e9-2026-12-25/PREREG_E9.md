# EGG-RUN-E9 PREREG (frozen 2026-12-25, before any E9 run; ladder reopen per K132 closure clause)

Owner approval (chat, 2026-12-25): staged two-arm design approved; confirm criteria carried from
PREREG_E8 unchanged. Reopening justification: the vx4x family evidence shows the pace lever is real
(E6 −446 ms) and the shallow dose is nearly clean (E7 point estimates passed, failure was CI width
at 128 seeds); E8's export-depth fix (deepest TS=1.000 rule) is now available to preregister.

## Arms (both resume E5 last.pt; fresh seeds)
- Arm A `egg-e9a-vx44-egg3-12min`: config `duck-rl/configs/egg-run/e9a_vx44_egg3_12min.py`
  (vx44 program, w_egg 3.0, 12 MIN cap, seed 1204, no smoke — config family proven by E7/E8,
  only w_egg value changed). Candidate = the FINAL checkpoint of the run (--ts-select last).
  Hypothesis: a real 12-min dose at w3 keeps pace AND crack <= ceiling.
- Arm B `egg-e9b-vx43-egg2-60min`: config `duck-rl/configs/egg-run/e9b_vx43_egg2_60min.py`
  (NEW program egg-run-vx43.json feed.vx 0.43, w_egg 2.0, 60 min, seed 1205, 2-min smoke first
  because the program file is new). Candidate = deepest session checkpoint with in-loop TS mean
  1.000, final checkpoint if it scores 1.000 (E8 rule, preregistered here for a fresh run).
  Hypothesis: the program axis (0.43 between clean-slow 0.42 and cracking 0.44) buys pace at w2
  without breaching the crack ceiling.

## Stage 1 — screen (SELECTION ONLY, no pass/fail claims)
Both candidates vs e5-ctrl (E5 export) on fresh stand-still pool 7100-7227 (128 seeds, 2×64
chunks). Screening rule: eligible if crack point increment <= +2.5 pp on the screen; winner =
largest t_finish paired improvement (mean of per-seed medians); tie (within 10 ms) -> lower crack
point; still tied -> arm B. If neither arm is eligible: report negative, NO confirm, ladder stays
closed (K132 verdict stands).

## Stage 2 — confirm (ONE read)
Winner vs e5-ctrl on fresh stand-still pool 7228-7483 (256 seeds, 4×64 chunks, paired bootstrap
10,000, RNG 20261226). Criteria (identical to PREREG_E8):
- t_finish: paired per-seed mean of per-seed median <= -0.05 s;
- S(4.65) point >= -5 pp;
- crack: point increment <= +2 pp AND paired CI95 upper <= +2 pp.
ONE read. Pass -> submit the winner's candidate. Fail -> the vx4x dose+program family is closed on
both axes as a NEGATIVE family result; no further egg-run training rounds without a fundamentally
new lever. No post-hoc edits.

## Budget
A 12 min + B 2+60 min + screens ~2×3 min + confirm ~7 min ≈ 90 min wall clock.
Pools 7100-7483 are fresh (used: 6500-6563, 6575-6638, 6132-6387, 6843-7098, TS 200-215).
