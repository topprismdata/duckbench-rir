# Sense label: opponent trunk relative position (body frame) + opponent velocity (body frame)
# World frame: true_x/y, true_heading for own; other0_x/y/heading for opponent.
# Body frame: x forward, y left. Output: dx, dy (opponent pos relative to us, rotated into our heading),
# vx, vy (opponent velocity relative to us, rotated), dist.
import math

def label(row):
    w = row.world
    dx = w["other0_x"] - w["true_x"]
    dy = w["other0_y"] - w["true_y"]
    h = w["true_heading"]
    c, s = math.cos(h), math.sin(h)
    rx = c * dx + s * dy      # forward
    ry = -s * dx + c * dy     # left
    return {"dx": rx, "dy": ry, "dist": min(math.hypot(dx, dy), 3.0)}
