# Opponent velocity in the WORLD frame, by finite difference of other0 position.
#
# duck 0 = the strategy's duck (kit convention); other0 = the opponent.
# World frame aligns with the program's dead-reckoned frame: body.heading ==
# world.true_heading exactly (verified on train_a), so a world-frame velocity is
# directly usable by program.json's ox/oy (dead-reckoned) + v*dt prediction.
#
# The label is a forward difference over one tick (0.1 s). The sense sees the
# current tick's camera plus the previous tick (prev=True), so it learns the
# current+previous apparent motion -> forward velocity mapping.
import math

DT = 0.1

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
    x0 = w0["other0_x"]
    y0 = w0["other0_y"]
    x1 = w1["other0_x"]
    y1 = w1["other0_y"]
    vx = (x1 - x0) / DT
    vy = (y1 - y0) / DT
    if not (math.isfinite(vx) and math.isfinite(vy)):
        return None
    return {"opp_vx": vx, "opp_vy": vy}