# E6 GATE (stand-still, fresh seeds 6575-6638) — E6 export (vx44) vs E5 export (vx42)

| arm | S(4.65) | fbd | crack | t_finish med | eff vx |
|---|---:|---:|---:|---:|---:|
| e5-ctrl | 0.8906 | 0.9844 | 0.0156 | 4.560 | 0.4200 |
| e6-train | 0.9219 | 0.9219 | 0.0781 | 4.120 | 0.4400 |

Δt_finish (paired per-seed median): -0.4463 s [-0.4602,-0.4330]
ΔS vs E5: +0.0312 [-0.0312,+0.0938]
Δcrack vs E5: +0.0625 [+0.0156,+0.1172]

**GATE: FAIL — honest FAIL, no submission** (criteria: {'t_finish_le_-50ms': True, 'S_point_ge_-5pp': True, 'crack_point_le_+2pp': False, 'crack_ci_upper_le_+2pp': False})
