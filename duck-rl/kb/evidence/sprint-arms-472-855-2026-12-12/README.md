# Sprint arms on the Windows box - 472-855 confirmation-band panels (2026-12-12)

## What this is

The per-seed rows of the official-seed confirmation band (seeds 472-855, 16 panels of 24) for
**every checkpoint of the eight arms** the previous round trained on `ghb-win`
(`tw_ctl tw_cand tw_zero tw_ctl_s1202 cu_ctl cu_cand cu_zero cu_ctl_s1202`), plus the two
checkpoints of the Mac-trained DG-11R run, plus the r48 baseline denominator the comparison is
made against.

`maps/<arm>_<ckpt>.map.json` - montar per-seed rows: `{seed: {t, fin, falls}}` (384 seeds).
`base_472_855.json` - the r48 denominator (the same policy bytes the official attempt
`dk3btg8dotam` used).

These maps are **re-scorable**: they carry per-seed finish times, so any comparator can be
re-run over them. The raw chunk JSONs the maps were distilled from are NOT copied here (16 MB);
they live on the box (`C:\Users\ghb\<label>\out`) and in the campaign runtime dir
(`.runtime/panels_raw/`), and `duck-rl/tools/panel_map.py` rebuilds a map from a chunk dir.

## Reproduce

```bash
# one arm vs the r48 denominator (official-shaped per-panel statistic + bootstrap CI)
python3 duck-rl/tools/panel_compare.py \
    duck-rl/kb/evidence/sprint-arms-472-855-2026-12-12/base_472_855.json \
    cu_ctl_11755520=duck-rl/kb/evidence/sprint-arms-472-855-2026-12-12/maps/cu_ctl_11755520.map.json

# rebuild a map from the raw chunk dir
python3 duck-rl/tools/panel_map.py <chunk-dir> <out.map.json>
```

## The verdict of the round (all numbers measured, same machine, same seeds, 384 paired seeds)

| checkpoint | board (official shape) | ref | per-panel Δ | bootstrap CI | per-seed median | chunks better | falls (ref 273) |
|---|---|---|---|---|---|---|---|
| dg11r_58753024 (the submitted DG-11R export) | **2.213** | 2.244 | **−37.9 ms** | **[−41.0, −35.6]** | −41.0 ms | **16/16** | 424 |
| cu_zero_24256512 (best box checkpoint) | 2.248 | 2.244 | +2.6 ms | [+2.3, +7.5] | +6.0 ms | 3/16 | 420 |
| cu_cand_28000256 | 2.255 | 2.244 | +7.5 ms | [+5.6, +10.3] | +6.0 ms | 1/16 | 367 |
| tw_cand_253440 | 2.257 | 2.244 | +9.0 ms | [+7.0, +11.1] | +8.0 ms | 1/16 | 247 |
| cu_ctl_s1202_253952 | 2.259 | 2.244 | +12.3 ms | [+9.5, +15.3] | +13.0 ms | 0/16 | 275 |
| dg11r_11755520 | 2.260 | 2.244 | +13.0 ms | [+11.9, +16.2] | +13.0 ms | 0/16 | 149 |
| cu_ctl_18751488 | 2.260 | 2.244 | +15.1 ms | [+13.4, +17.4] | +17.0 ms | 0/16 | 493 |
| tw_ctl_s1202_253952 | 2.266 | 2.244 | +16.1 ms | [+15.5, +20.0] | +18.0 ms | 0/16 | 238 |
| tw_zero_253952 | 2.262 | 2.244 | +16.2 ms | [+13.8, +18.4] | +14.0 ms | 0/16 | 232 |
| cu_zero_17752064 | 2.261 | 2.244 | +17.2 ms | [+16.0, +21.1] | +17.0 ms | 0/16 | 329 |
| tw_ctl_253440 | 2.263 | 2.244 | +18.1 ms | [+15.5, +20.5] | +17.0 ms | 0/16 | 310 |
| cu_ctl_253952 | 2.266 | 2.244 | +20.8 ms | [+18.9, +23.3] | +25.0 ms | 0/16 | 302 |
| cu_cand_20750336 | 2.261 | 2.244 | +22.2 ms | [+20.1, +23.6] | +25.0 ms | 0/16 | 247 |
| tw_ctl_s1202_9756672 | 2.271 | 2.244 | +24.1 ms | [+22.3, +25.8] | +25.0 ms | 0/16 | 133 |
| cu_cand_11755520 | 2.282 | 2.244 | +38.5 ms | [+36.5, +41.9] | +38.0 ms | 0/16 | 203 |
| cu_ctl_11755520 | 2.280 | 2.244 | +42.6 ms | [+39.1, +44.8] | +46.0 ms | 0/16 | 418 |
| cu_ctl_s1202_11755520 | 2.299 | 2.244 | +56.9 ms | [+54.3, +58.9] | +58.0 ms | 0/16 | 188 |
| tw_ctl_11751168 | 2.312 | 2.244 | +65.4 ms | [+64.0, +67.8] | +66.5 ms | 0/16 | 234 |
| cu_ctl_9756672 | 2.301 | 2.244 | +62.0 ms | [+58.6, +63.5] | +61.5 ms | 0/16 | 491 |
| cu_zero_11755520 | 2.308 | 2.244 | +67.8 ms | [+64.0, +69.7] | +65.5 ms | 0/16 | 464 |
| tw_cand_11751168 | 2.305 | 2.244 | +75.0 ms | [+71.2, +77.7] | +74.5 ms | 0/16 | 216 |
| tw_zero_11755520 | 2.328 | 2.244 | +78.6 ms | [+78.7, +84.5] | +84.0 ms | 0/16 | 149 |

**Reading**: every checkpoint of every box arm is *significantly worse* than the r48 denominator
(all CIs strictly above 0, 0/16 or 1/16 panels improved). The only policy in this round that beats
the baseline is the Mac-trained DG-11R export (`dg11r_58753024`), by −37.9 ms per panel with a
bootstrap CI of [−41.0, −35.6] ms and 16/16 panels improved - the same numbers the campaign
recorded in K72, which is an independent re-derivation of that receipt.

**Caveat that must travel with these numbers**: each arm's *best* checkpoint was selected using
these same 384 seeds, so an arm's score is **not** an unbiased held-out read - it is a maximum over
3 selection points. The direction is nevertheless robust: even each arm's best checkpoint is worse
than the baseline.

## Training budget: the settlement is NOT a per-host claim

Final step counts from each arm's own stats/log:

| policy | learner | wall clock | steps | sps |
|---|---|---|---|---|
| r48 baseline export (the denominator) | MLX (Mac) | 30.32 min | 29,179,904 | 17,488 |
| DG-11R export (the only policy that beats the baseline) | MLX (Mac) | 60.37 min | 59,367,424 | 18,023 |
| `tw_ctl` (CPU, r48 recipe, seed 1201) | rsl_rl CPU | 60 min | 17,453,568 | 3,083 |
| `tw_cand` (CPU, w_smooth 0.05) | rsl_rl CPU | 60 min | 17,267,712 | 2,611 |
| `tw_zero` (CPU, w_smooth 0.0) | rsl_rl CPU | 60 min | 17,424,384 | 4,780 |
| `tw_ctl_s1202` (CPU, r48 recipe, seed 1202) | rsl_rl CPU | 60 min | 10,256,384 | 5,910 |
| `cu_ctl` (CUDA, r48 recipe, seed 1201) | rsl_rl CUDA | 60 min | 19,169,280 | 8,279 |
| `cu_cand` (CUDA, w_smooth 0.05) | rsl_rl CUDA | 60 min | 31,375,360 | 12,127 |
| `cu_zero` (CUDA, w_smooth 0.0) | rsl_rl CUDA | 60 min | 31,973,376 | 14,868 |
| `cu_ctl_s1202` (CUDA, r48 recipe, seed 1202) | rsl_rl CUDA | 60 min | 15,220,736 | 9,263 |

At equal wall clock the box arms trained **10.3-32.0 M steps** while the Mac's MLX trained **59.4 M**
in 60 min, i.e. the box arms are **1.9x to 5.8x behind in steps**. The highest-step box arm
(`cu_zero`, 32.0 M) is step-comparable to the r48 baseline export (29.2 M, 30 min) and is still
**+2.6 ms [+2.3, +7.5]** worse, so the measured loss is not only a step-count artefact - and what
these data CANNOT separate is **host** (two machines) vs **learner** (rsl_rl CPU/CUDA vs Apple MLX)
vs **recipe** (w_smooth 0.0 / 0.05 vs the baseline's 0.1). Read the settlement as a statement about
wall clock and learner throughput, **not** as "this host cannot train the policy": at equal wall
clock with 1.9-5.8x fewer steps the box arms did not reproduce the Mac's result, and the
highest-step box arm is still +2.6 ms worse than the step-comparable baseline.

## Source

Panel runs executed on `ghb-win` with the vendored CLI
(`C:\Users\ghb\duckbench\node_modules\duckbench\dist\main.js simulate sprint strategy.json
--seeds <a-b> --brief --json`), 16 chunks of 24 seeds, pulled back with
`duck-rl/scripts/remote/panel.sh`.
