# PREREG_E9-ADDENDUM-1 (2026-12-25, written BEFORE stage-1 screen completes; stage-2 not started)

Timing disclosure: arm A training launched (~3 min before this addendum); no E9 evaluation data
exists yet (screen pool not run, confirm pool not run). The amendment touches ONLY the confirm
pool size — arm definitions, screen pool/rule, criteria, ONE-read rule, RNG are unchanged.

## Amendment (single change)
Confirm pool: 7228-7483 (256 seeds) -> **7228-7739 (512 seeds, 8×64 chunks)**. Rationale: PREREG_E9
reused the 256-seed confirm that produced E7's power failure (crack CI half-width ~1.5 pp at 128,
~1.07 pp at 256): a true +0.8 pp crack delta is a coin flip against the ≤ +2 pp CI-upper clause and
a fail permanently closes the family. At 512 seeds the half-width is ~0.76 pp, certifying true
deltas up to ~+1.2 pp. Sim cost ≈ +3 min, metrics ≈ +4 min. Paired bootstrap: unchanged (10,000,
RNG 20261226).
