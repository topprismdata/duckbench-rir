# Sprint panel baseline (K69 §4)

Zero-training, zero-submission measurement of our current board strategy
(`strat_single.json`, r48_sprint_hinge_long, board 2.27 s) on **384 fresh seeds
72–455** split into 16 panels of 24.

Reproduce:
```sh
CLI=.../duckbench/dist/main.js
for j in 0..15; S=72+24j; E=S+23; node $CLI simulate sprint strat_single.json --seeds $S-$E --brief > b$j.txt; done
```
`panel_baseline.json` holds per-seed results and panel stats.

## Shortcut (verified this round)
`simulate <chal> <strat> --seeds S-E --json` prints `result` = **the best-half average**
(24 seeds → mean of best 12), bit-for-bit equal to parsing `--brief`'s per-seed lines
to 4 dp on all 16 panels. So a fresh panel costs **one** `--json` call (~3–4 s), not a
`--brief` pass (~58 s). Per-seed finish times (needed only for the mean−best12 gap)
must come from `--brief` or the run record's `seeds[]`, not `--json`.
Measured cost correction: 16 panels of 24 at ~58 s/panel = ~15 min, not ~84 s.
