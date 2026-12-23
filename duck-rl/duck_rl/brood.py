"""Mama's Brood: the duckling brood field (match.ts createBrood, the non-`flag` branch — the shipped mamas-brood
challenge; BREAD_REFUSED's flee/cells/goose flag variants stay refused).

Kinematic herding: K ducklings wander in the nest area (area_r); each mother duck walks a line of ducklings behind
her (gap, break_r, join_r, peep_s); a duckling within nest_r of a nest is delivered (counts++, home spot at the
nest, homeYaw); a stray can be stolen from the tail of the other line (steal_r, steal_cool_s). Delivered at
to_win = win ("ate_three", match.ts bread decide). counts / lines / owner / home / joinAt / immuneTo / lineCool.

The interface matches duck_rl/crumbs.py CrumbField for the judge (update(t, ducks) -> delivered slot or -1,
counts, to_win, crumb_t via the judge) plus the prop drives (drives(t) -> 7-tuples by prop index: the ducklings,
the nests, the collars) and sense(slot, x, y, heading) -> the 9 brood signals (sensors.ts BROOD_SIGNALS).
"""
from __future__ import annotations

import math


def _wrap8(a: float) -> float:
    """match.ts wrap8: to (-pi, pi]."""
    a = (a + math.pi) % (2 * math.pi) - math.pi if (a + math.pi) % (2 * math.pi) != 0 else math.pi
    while a <= -math.pi:
        a += 2 * math.pi
    while a > math.pi:
        a -= 2 * math.pi
    return a


class BroodField:
    def __init__(self, rules: dict, n: int, centre, prng, scene_props: dict):
        """rules = rules.bread (with .brood); n = 2 (duel); centre = the ring centre; prng = the ":match" stream;
        scene_props = {prop_id: (x, y)} from the challenge scene (the nests' positions)."""
        b = rules["brood"]
        self.b, self.rules = b, rules
        self.n = n
        self.to_win = int(rules["to_win"])
        self.cx, self.cy = float(centre[0]), float(centre[1])
        self.duckling_ids = list(b["ducklings"])
        self.nest_ids = list(b["nests"])
        self.collar_ids = [list(c) for c in b.get("collars", [])]
        self.K = len(self.duckling_ids)
        self.nest = []
        for nid in self.nest_ids:
            if nid not in scene_props:
                raise ValueError(f"brood: no nest prop {nid}")
            self.nest.append(tuple(float(v) for v in scene_props[nid]))
        K = self.K
        self.px, self.py, self.yaw = [0.0] * K, [0.0] * K, [0.0] * K
        self.ph, self.pq = [0.0] * K, [0.0] * K
        for k in range(K):
            best = [self.cx, self.cy]
            best_sep = -1.0
            for _ in range(30):
                r = b["area_r"] * math.sqrt(prng.uniform(0.0, 1.0))
                a = prng.uniform(-math.pi, math.pi)
                c = [self.cx + r * math.cos(a), self.cy + r * math.sin(a)]
                sep = math.inf
                for j in range(k):
                    sep = min(sep, math.hypot(self.px[j] - c[0], self.py[j] - c[1]))
                if sep > best_sep:
                    best_sep, best = sep, c
                if sep >= b["min_sep"]:
                    break
            self.px[k], self.py[k] = best[0], best[1]
            self.yaw[k] = prng.uniform(-math.pi, math.pi)
            self.ph[k] = prng.uniform(-math.pi, math.pi)
            self.pq[k] = prng.uniform(-math.pi, math.pi)
        self.counts = [0] * n
        self.lines: list[list[int]] = [[] for _ in range(n)]
        self.owner = [-1] * K
        self.home = [-1] * K
        self.join_at = [0.0] * K
        self.immune_to = [0.0] * K
        self.line_cool = [0.0] * n
        self.last_t = -1.0
        self.is_brood = True
        self.k = self.K + self.n + sum(len(c) for c in self.collar_ids)  # the prop drives' count (drives order)

    # ---- helpers (match.ts closures) ----
    def home_yaw(self, s: int) -> float:
        return math.atan2(self.nest[s][1] - self.cy, self.nest[s][0] - self.cx)

    def home_spot(self, s: int, k: int) -> tuple[float, float]:
        b = self.b
        if k >= 6:
            return self.nest[s][0], self.nest[s][1]
        a = k * 2 * math.pi / 6 + s
        r = b["nest_r"] * 0.5
        return self.nest[s][0] + r * math.cos(a), self.nest[s][1] + r * math.sin(a)

    def _move_to(self, k: int, tx: float, ty: float, step: float) -> None:
        dx = tx - self.px[k]
        dy = ty - self.py[k]
        d = math.hypot(dx, dy)
        if d < 1e-6:
            return
        m = min(step, d)
        self.px[k] = self.px[k] + dx / d * m
        self.py[k] = self.py[k] + dy / d * m
        if m > 1e-5:
            want = math.atan2(dy, dx)
            dyaw = max(-0.15, min(0.15, _wrap8(want - self.yaw[k])))
            self.yaw[k] = self.yaw[k] + dyaw

    # ---- the tick (match.ts crumbField.update) ----
    def update(self, t: float, ducks) -> int:
        """ducks: [(x, y, hx, hy, down)] by slot. Returns the slot that delivered a duckling this tick, else -1."""
        b = self.b
        K, n = self.K, self.n
        dt = 0.0 if self.last_t < 0 else max(0.0, t - self.last_t)
        self.last_t = t
        delivered = -1
        if any(c >= self.to_win for c in self.counts):
            return -1
        # 1 nest arrivals: a line duckling within nest_r is delivered (home, counts[s]++)
        for s in range(n):
            line = self.lines[s]
            j = 0
            while j < len(line):
                k = line[j]
                if math.hypot(self.px[k] - self.nest[s][0], self.py[k] - self.nest[s][1]) > b["nest_r"]:
                    j += 1
                    continue
                line.pop(j)
                self.owner[k] = -1
                self.home[k] = s
                self.px[k], self.py[k] = self.home_spot(s, self.counts[s])
                self.yaw[k] = self.home_yaw(s)
                self.counts[s] += 1
                if delivered < 0:
                    delivered = s
        # 2 lines follow: each line duckling beyond gap is pulled to gap behind its leader; beyond break_r it breaks
        for s in range(n):
            line = self.lines[s]
            lx, ly = float(ducks[s][0]), float(ducks[s][1])
            j = 0
            while j < len(line):
                k = line[j]
                d = math.hypot(self.px[k] - lx, self.py[k] - ly)
                if d > b["gap"]:
                    self._move_to(k, lx + (self.px[k] - lx) / d * b["gap"], ly + (self.py[k] - ly) / d * b["gap"],
                                  b["v_max"] * dt)
                if math.hypot(self.px[k] - lx, self.py[k] - ly) > b["break_r"]:
                    for q in line[j:]:
                        self.owner[q] = -1
                        self.join_at[q] = t + b["peep_s"]
                    del line[j:]
                    break
                lx, ly = self.px[k], self.py[k]
                j += 1
        # 3 strays wander (an out-of-area stray walks back to the centre)
        for k in range(K):
            if self.owner[k] >= 0 or self.home[k] >= 0 or dt == 0:
                continue
            rx = self.px[k] - self.cx
            ry = self.py[k] - self.cy
            out = math.hypot(rx, ry) > b["area_r"]
            a = math.atan2(-ry, -rx) if out else self.ph[k] + 2.2 * math.sin(0.35 * t + self.pq[k])
            self._move_to(k, self.px[k] + math.cos(a), self.py[k] + math.sin(a),
                          (2.0 if out else 1.0) * b["wander_v"] * dt)
        # 4 join: a stray within join_r of a duck (not down) joins that duck's line (unshift = the head)
        for k in range(K):
            if self.owner[k] >= 0 or self.home[k] >= 0 or t + 1e-9 < self.join_at[k]:
                continue
            best, bd = -1, b["join_r"]
            for s in range(n):
                if ducks[s][4]:
                    continue
                d = math.hypot(ducks[s][0] - self.px[k], ducks[s][1] - self.py[k])
                if d <= bd:
                    bd, best = d, s
            if best >= 0:
                self.owner[k] = best
                self.lines[best].insert(0, k)
        # 5 steal: the other duck within steal_r (and nearer than the owner) takes the tail duckling
        for s in range(n):
            line = self.lines[s]
            if len(line) == 0:
                continue
            k = line[-1]
            if t + 1e-9 < self.immune_to[k] or t + 1e-9 < self.line_cool[s]:
                continue
            d_own = math.hypot(ducks[s][0] - self.px[k], ducks[s][1] - self.py[k])
            best, bd = -1, min(b["steal_r"], d_own)
            for r in range(n):
                if r == s or ducks[r][4]:
                    continue
                d = math.hypot(ducks[r][0] - self.px[k], ducks[r][1] - self.py[k])
                if d < bd:
                    bd, best = d, r
            if best < 0:
                continue
            line.pop()
            self.owner[k] = best
            self.lines[best].insert(0, k)
            self.immune_to[k] = t + b["steal_cool_s"]
            self.line_cool[s] = t + b["steal_cool_s"]
        return delivered

    # ---- prop drives (match.ts drive: ducklings, nests, collars) ----
    def pose(self, j: int, t: float) -> tuple[float, ...]:
        """Prop j's 7-qpos pose (the CrumbField interface: the recording's rec_crumbs / frames())."""
        return self.drives(t)[j]

    def drives(self, t: float) -> list[tuple[float, ...]]:
        """The 7-qpos poses of every brood prop, in the DuelWorld's prop order: ducklings, nests, collars[s][k].
        The duckling/nest collars take the current kinematics (the field is advanced in update()); t is unused."""
        out: list[tuple[float, ...]] = []
        for k in range(self.K):
            out.append((self.px[k], self.py[k], 0.0, math.cos(self.yaw[k] / 2), 0.0, 0.0, math.sin(self.yaw[k] / 2)))
        for s in range(self.n):
            out.append((self.nest[s][0], self.nest[s][1], 0.0, 1.0, 0.0, 0.0, 0.0))
        for s, ids in enumerate(self.collar_ids):
            for k, _id in enumerate(ids):
                if self.owner[k] == s or self.home[k] == s:
                    out.append((self.px[k], self.py[k], 0.0, math.cos(self.yaw[k] / 2), 0.0, 0.0,
                                math.sin(self.yaw[k] / 2)))
                else:
                    out.append((0.0, 0.0, -0.5, 1.0, 0.0, 0.0, 0.0))  # HIDDEN under the floor
        return out

    # ---- the senses (match.ts crumbField.sense, sensors.ts BROOD_SIGNALS) ----
    def sense(self, i: int, x: float, y: float, heading: float) -> dict:
        """The 9 brood signals of slot i (sensors.ts options.brood): brood, brood_home, rival_brood,
        stray_bearing, stray_dist, nest_bearing, nest_dist, tail_bearing, tail_dist."""
        b = self.b
        K, n = self.K, self.n

        def bear(tx: float, ty: float) -> float:
            return _wrap8(math.atan2(ty - y, tx - x) - heading)

        sb, sd = 0.0, 5.0
        for k in range(K):
            if self.owner[k] >= 0 or self.home[k] >= 0:
                continue
            d = math.hypot(self.px[k] - x, self.py[k] - y)
            if d < sd:
                sd, sb = d, bear(self.px[k], self.py[k])
        tb, td, rb = 0.0, 5.0, 0
        for s in range(n):
            if s == i:
                continue
            line = self.lines[s]
            rb = max(rb, len(line))
            if len(line) == 0:
                continue
            k = line[-1]
            d = math.hypot(self.px[k] - x, self.py[k] - y)
            if d < td:
                td, tb = d, bear(self.px[k], self.py[k])
        nx, ny = self.nest[i]
        return {
            "brood": float(len(self.lines[i])),
            "brood_home": float(self.counts[i]),
            "rival_brood": float(rb),
            "stray_bearing": round(sb, 6) if sd < 5.0 else 0.0,
            "stray_dist": round(sd, 6),
            "nest_bearing": round(bear(nx, ny), 6),
            "nest_dist": round(min(5.0, math.hypot(nx - x, ny - y)), 6),
            "tail_bearing": round(tb, 6),
            "tail_dist": round(td, 6),
        }
