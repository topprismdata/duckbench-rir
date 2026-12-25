# EGG-RUN-E7 — summary (2026-12-25)

PREREG_E7.md (+ADDENDUM-1: seed 1203 for the clean E6↔E7 pair) + PREREG_E7-CONFIRM.md, both sha-frozen.
Training: vx44 + w_egg 3.0, resume from E5 last.pt, seed 1203, 60 min, 13,697,024 steps (3801 sps).
Export verified session 2 (ckpt-27181056 > 26.9M), program feed.vx 0.44.

## Gate 1 (pool 6639-6702, 128 seeds) — FAIL on CI clause only
t_finish −0.2233 s [−0.2364,−0.2103] ✓; S +0.1094 [+0.0547,+0.1719] ✓; crack +0.0078 (≤+2pp ✓)
but CI95 upper +0.0234 (> +2pp ✗). 1/128 vs 0/128.

## CONFIRM (one-shot, pool 6715-6842, 128 seeds) — FAIL on the same clause, candidate CLOSED
t_finish −0.2278 s [−0.2370,−0.2183] ✓; S +0.0742 [+0.0391,+0.1133] ✓; crack +0.0078 (✓) but
CI95 upper +0.0273 (✗). E5-ctrl2 itself cracked 1/128 on this pool.

## Reading
The candidate is speed-clean (−228 ms crossing, exactly the ladder gap) with crack essentially flat
(+0.8 pp point, twice read). The ≤+2 pp CI clause is under-powered at 128 seeds when the difference
is 1–2 events; both reads failed on width, never on point. Per PREREG: candidate closed, no
submission, no further re-reads. E8 (w_egg 4.0 + 256-seed gate pool) preregistered next.
