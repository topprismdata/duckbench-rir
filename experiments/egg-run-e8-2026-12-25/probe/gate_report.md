# E8 GATE (stand-still, fresh seeds 6843-7098) — candidate ckpt-40681472 (vx44+w_egg4) vs E5 export (vx42)

| arm | S(4.65) | fbd | crack | t_finish med | eff vx |
|---|---:|---:|---:|---:|---:|
| e5-ctrl | 0.8809 | 0.9902 | 0.0098 | 4.560 | 0.4200 |
| e8-train | 0.8340 | 0.9941 | 0.0059 | 4.580 | 0.4400 |

Δt_finish (paired per-seed median): +0.0161 s [+0.0105,+0.0216]
ΔS vs E5: -0.0469 [-0.0859,-0.0078]
Δcrack vs E5: -0.0039 [-0.0156,+0.0059]

**GATE: FAIL — honest FAIL, no submission** (criteria: {'t_finish_le_-50ms': False, 'S_point_ge_-5pp': True, 'crack_point_le_+2pp': True, 'crack_ci_upper_le_+2pp': True})
