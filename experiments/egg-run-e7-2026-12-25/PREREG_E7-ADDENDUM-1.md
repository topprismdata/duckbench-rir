# PREREG_E7 ADDENDUM-1 (2026-12-25, before the E7 gate run; original PREREG sha unchanged)

Amendments, all made BEFORE the (re)launch and before any E7 gate read:
1. Seed 1204 -> 1203 (E6's training seed) so the E6<->E7 secondary comparison is a clean same-seed
   pair isolating the w_egg dose. Rationale (external review): different seeds would confound the
   dose with seed noise. The first launch (seed 1204) was killed at ~1 min of training (no
   checkpoint produced, no gate artifacts); the partial run dir was deleted.
2. Config docstring corrected to state the truthful single variable (w_egg 3.0 vs E6), replacing a
   carried-over line that still read "w_egg 2.0 carried over".
Primary gate unchanged: vs E5 export on pool 6639-6702, criteria as frozen in PREREG_E7.md.
