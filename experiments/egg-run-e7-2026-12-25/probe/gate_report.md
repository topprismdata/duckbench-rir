# E7 GATE (stand-still, fresh seeds 6639-6702) — E7 export (vx44+w_egg3) vs E5 export (vx42) — E6 shown descriptively (seed-confound addendum)

| arm | S(4.65) | fbd | crack | t_finish med | eff vx |
|---|---:|---:|---:|---:|---:|
| e5-ctrl | 0.8828 | 1.0000 | 0.0000 | 4.540 | 0.4200 |
| e6-train | 0.9141 | 0.9141 | 0.0859 | 4.100 | 0.4400 |
| e7-train | 0.9922 | 0.9922 | 0.0078 | 4.340 | 0.4400 |

Δt_finish (paired per-seed median): -0.2233 s [-0.2364,-0.2103]
ΔS vs E5: +0.1094 [+0.0547,+0.1719]
Δcrack vs E5: +0.0078 [+0.0000,+0.0234]

**GATE: FAIL — honest FAIL, no submission** (criteria: {'t_finish_le_-50ms': True, 'S_point_ge_-5pp': True, 'crack_point_le_+2pp': True, 'crack_ci_upper_le_+2pp': False})
