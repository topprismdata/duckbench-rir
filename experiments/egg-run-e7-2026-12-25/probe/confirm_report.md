# E7 CONFIRM (one-shot, seeds 6715-6842) — criteria per PREREG_E7-CONFIRM

| arm | S(4.65) | fbd | crack | t_finish med |
|---|---:|---:|---:|---:|
| e5-ctrl2 | 0.9102 | 0.9922 | 0.0078 | 4.560 |
| e7-train | 0.9844 | 0.9844 | 0.0156 | 4.320 |

Δt_finish: -0.2278 s [-0.2370,-0.2183]
ΔS vs E5: +0.0742 [+0.0391,+0.1133]
Δcrack vs E5: +0.0078 [-0.0117,+0.0273]

**CONFIRM: FAIL — candidate closed** (criteria: {'t_finish_le_-50ms': True, 'S_point_ge_-5pp': True, 'crack_point_le_+2pp': True, 'crack_ci_upper_le_+2pp': False})
