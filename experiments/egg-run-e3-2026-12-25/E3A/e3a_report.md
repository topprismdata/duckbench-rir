# E3-A historical forensics (HISTORY 5000-5255, stand-still)

Descriptive only. Row traces regenerated under frozen config; trajectories deleted after metrics.

| arm | episodes | cracked | earlier window egg_off>0.6 | lead median (s) | dip-back | |dx| vs |dy| @0.1s |
|---|---:|---:|---:|---:|---:|---|
| vx042 | 512 | 105 | 105/105 (lead≥0.2s: 105) | 4.140000000000001 (p25 3.9200000000000004, p75 4.42) | 105 | 0.367 vs 0.434 |
| vx038 | 512 | 48 | 48/48 (lead≥0.2s: 48) | 4.359999999999999 (p25 4.18, p75 4.545) | 48 | 0.395 vs 0.319 |

## vx042 windows before crack

| window (s) | n | crack egg_off mean | matched intact mean | AUC level | Δ0.2s pos/neg | AUC Δ | cmd_vx at crack |
|---|---:|---:|---:|---:|---|---:|---:|
| 0.4 | 105 | 0.435 | 0.406 | 0.624 | +0.030/+0.057 | 0.483 | 0.420 |
| 0.2 | 105 | 0.482 | 0.405 | 0.709 | +0.046/+0.145 | 0.396 | 0.416 |
| 0.1 | 105 | 0.624 | 0.406 | 0.892 | +0.149/+0.134 | 0.526 | 0.416 |
| 0.05 | 105 | 0.836 | 0.406 | 0.952 | +0.365/+0.122 | 0.744 | 0.416 |

crack segment: crack_t median 4.56 s, frac median 0.9329004955333882, frac<0.25 0.0, frac<0.50 0.0

## vx038 windows before crack

| window (s) | n | crack egg_off mean | matched intact mean | AUC level | Δ0.2s pos/neg | AUC Δ | cmd_vx at crack |
|---|---:|---:|---:|---:|---|---:|---:|
| 0.4 | 48 | 0.442 | 0.392 | 0.688 | +0.049/+0.138 | 0.408 | 0.380 |
| 0.2 | 48 | 0.473 | 0.397 | 0.620 | +0.033/+0.106 | 0.409 | 0.380 |
| 0.1 | 48 | 0.571 | 0.395 | 0.845 | +0.149/+0.022 | 0.628 | 0.380 |
| 0.05 | 48 | 0.825 | 0.395 | 0.938 | +0.361/+0.092 | 0.760 | 0.380 |

crack segment: crack_t median 4.8100000000000005 s, frac median 0.9524036328464527, frac<0.25 0.0, frac<0.50 0.0
