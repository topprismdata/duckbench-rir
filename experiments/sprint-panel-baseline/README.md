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
