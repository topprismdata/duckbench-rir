# PREREG_E8-ADDENDUM-1 (2026-12-25, written while E8 training is still running, BEFORE any E8 gate read)

## Verified fact (E7 ts_eval forensics, external review prompt)
E7's best-by-TS export picked ckpt-27181056 = the FIRST session-2 checkpoint (~254k steps ≈ 1 min
of vx44+w_egg3 training): the in-loop TS eval (house seeds 200-215) is saturated — 20 of 39 E7
checkpoints scored mean 1.000, starting with the first one, and ties keep the earliest. So the E7
gate read measured mostly the PROGRAM effect (feed.vx 0.44 on E5-like weights), not the w_egg 3.0
dose; K131's E6↔E7 "dose pair" wording is corrected by `kb/K131-ADDENDUM-1-2026-12-25.md`.

## Amendment (single change, before the read)
Candidate := the FINAL session-2 checkpoint of the E8 run (`last.pt` / ckpt at max steps), not the
best-by-TS export. Rationale: best-by-TS cannot discriminate under saturation and would hand back a
~1-minute checkpoint, leaving the w_egg 4.0 dose untested; the final checkpoint carries the full
60-min dose. Guard: the final checkpoint's in-loop TS mean must be 1.000 (E7's final scored 1.000);
if it is < 1.000, use instead the LAST checkpoint whose TS mean = 1.000 (deepest saturated checkpoint).
Gate pool, criteria, control, one-read rule: unchanged from PREREG_E8.md.
