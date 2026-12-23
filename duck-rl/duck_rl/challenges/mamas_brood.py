"""Mama's Brood (Challenge.id "mamas-brood", win "bread" + rules.bread.brood): Sumo's duel columns plus the brood
field's own (duck_rl/brood.py BroodField, the judge's counts and deliveries). The judge (metrics.py MatchPoints,
win "bread"): the to_win-th delivery wins ("ate_three"); at the time-out the larger count wins ("more_crumbs"),
else the time-out rule.

Extra columns: brood_self (ducklings in the learner's line), brood_home_self (delivered to the learner's nest),
rival_brood (ducklings in the opponent's line), stray_dist / nest_dist (true, ungated distances to the nearest
unowned duckling and to the learner's own nest), delivered_self (1 on the row the learner delivers a duckling).
The critic priv is Sumo's (distances and gap).
"""
from __future__ import annotations

import math

from .sumo import SumoAdapter


class MamasBroodAdapter(SumoAdapter):
    COLUMNS = SumoAdapter.COLUMNS + ["brood_self", "brood_home_self", "rival_brood", "stray_dist", "nest_dist",
                                     "delivered_self"]
    DOC = {**SumoAdapter.DOC,
           "brood_self": "ducklings in the learner's line (duck_rl/brood.py: joined, not yet delivered)",
           "brood_home_self": "ducklings delivered to the learner's nest this episode (the judge's counts)",
           "rival_brood": "ducklings in the opponent's line",
           "stray_dist": "distance (m) from the learner's trunk to the nearest unowned, undelivered duckling "
                         "(5.0 when none: the Sensors default)",
           "nest_dist": "distance (m) from the learner's trunk to its own nest (capped at 5.0, as the sense)",
           "delivered_self": "1 on the row the learner delivers a duckling (the judge's ate)"}

    def __init__(self, env):
        super().__init__(env)
        if self.info["duel"]["rules"].get("bread", {}).get("brood") is None:
            raise ValueError(f"{self.info['challenge']['id']}: the mamas-brood adapter needs duel.rules.bread.brood")

    def fill(self, st, EX, row) -> None:
        super().fill(st, EX, row)
        w = self.env.world
        slot = w.slot_of[0]  # the learner's slot in the brood field
        bf = w.crumbs
        if bf is None:
            st[EX["brood_self"]], st[EX["brood_home_self"]], st[EX["rival_brood"]] = 0.0, 0.0, 0.0
            st[EX["stray_dist"]], st[EX["nest_dist"]] = 5.0, 5.0
            st[EX["delivered_self"]] = 0.0
            return
        (xs, ys, _, _), _ = self._trunks()
        st[EX["brood_self"]] = float(len(bf.lines[slot]))
        st[EX["brood_home_self"]] = float(bf.counts[slot])
        st[EX["rival_brood"]] = float(max(len(bf.lines[s]) for s in range(bf.n) if s != slot))
        sd = 5.0
        for k in range(bf.K):
            if bf.owner[k] >= 0 or bf.home[k] >= 0:
                continue
            sd = min(sd, math.hypot(bf.px[k] - xs, bf.py[k] - ys))
        st[EX["stray_dist"]] = sd
        st[EX["nest_dist"]] = min(5.0, math.hypot(bf.nest[slot][0] - xs, bf.nest[slot][1] - ys))
        st[EX["delivered_self"]] = 1.0 if w.judge.ate == slot else 0.0
