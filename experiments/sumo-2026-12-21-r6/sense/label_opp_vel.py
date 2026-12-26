# Sense label: opponent trunk position + relative velocity (body frame), via finite difference of true poses.
import math

def label(row):
    w = row.world
    nxt = row.at(0.1)
    if nxt is None:
        return None
    w2 = nxt.world
    dx = w["other0_x"] - w["true_x"]; dy = w["other0_y"] - w["true_y"]
    h = w["true_heading"]; c, s = math.cos(h), math.sin(h)
    rx = c * dx + s * dy; ry = -s * dx + c * dy
    # opponent velocity in our body frame
    vx = (w2["other0_x"] - w["other0_x"]) / 0.1
    vy = (w2["other0_y"] - w["other0_y"]) / 0.1
    rvx = c * vx + s * vy; rvy = -s * vx + c * vy
    return {"dx": rx, "dy": ry, "vx": rvx, "vy": rvy}
