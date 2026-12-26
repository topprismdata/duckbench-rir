# Opponent AVERAGE velocity over the NEXT 0.5 s (world frame), by finite difference.
#
# vs label_opp_vel.py (DT=0.1): a 0.5 s window averages out per-tick jitter, so
# the target is smoother and the learnable signal is less drowned in noise.
# It is also exactly what program.json needs: displacement over the dodge
# horizon = this velocity * 0.5.
#
# The sense sees only current+prev (0.1 s of history), so this is a genuine
# PREDICTION target: mae vs mae_constant measures how well the opponent's
# near-future motion is inferable from its present state.
import math

DT = 0.5

OUTPUTS = {
    "opp_vx": {"activation": "linear", "unit": "m/s", "min": -1.5, "max": 1.5},
    "opp_vy": {"activation": "linear", "unit": "m/s", "min": -1.5, "max": 1.5},
}


def label(row):
    later = row.at(DT)
    if later is None:
        return None
    w0 = row.world
    w1 = later.world
    vx = (w1["other0_x"] - w0["other0_x"]) / DT
    vy = (w1["other0_y"] - w0["other0_y"]) / DT
    if not (math.isfinite(vx) and math.isfinite(vy)):
        return None
    return {"opp_vx": vx, "opp_vy": vy}
