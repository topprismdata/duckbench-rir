"""Egg Run (Challenge.id "egg-run", PvP duel): Sumo's duel columns and critic extras (challenges/sumo.py) plus the
race's own (challenges/seesaw.py) and the egg's. The judge (metrics.py MatchPoints, win "race" + rules.egg): the
first body centre past rules.race.finish_x while upright and not out wins; a cracked egg (the egg centre more than
rules.egg.out_at dish radii from the dish centre, or its world z below rules.egg.drop_z) is an "out" ("cracked",
latched: an egg on the rim that slides back is still in); out is off_course (outside the painted course rect); a
duck down for more than down_loses_s loses (none here: rules.down_loses_s is absent); at the time-out: both lose
(rules.timeout "both_lose").

Extra columns: the seesaw race set (d_fin_self / d_fin_opp / fin_rate_self / lead / lane_self / finished_self /
finished_opp) plus the egg's own sense, from the judge's state (metrics.py: the TS eggField's latched sense —
frozen at the spill frame): egg_dx_self / egg_dy_self (the egg's dish offset as a share of the dish radius, +
toward the head / + to the left) and egg_off_self (their radial share, about 0.6 when the egg leans on the rim,
past rules.egg.out_at it is out), and egg_spilled_self (1 once cracked this episode).
Critic priv: [2 vx, 2 vy, x_self, x_opp, gap, t / the Challenge's duration] (the race's x, seesaw's).
"""
from __future__ import annotations

import math

from .sumo import SumoAdapter


class EggRunAdapter(SumoAdapter):
    COLUMNS = SumoAdapter.COLUMNS + ["d_fin_self", "d_fin_opp", "fin_rate_self", "lead", "lane_self",
                                     "egg_dx_self", "egg_dy_self", "egg_off_self", "egg_spilled_self",
                                     "finished_self", "finished_opp"]
    DOC = {**SumoAdapter.DOC,
           "d_fin_self, d_fin_opp": "each trunk's x short of the finish line (m; rules.race.finish_x 2.3): "
                                    "+ = behind the line, - = past it",
           "fin_rate_self": "how fast the learner closes on the line (m/s, + = closer; from the last row)",
           "lead": "the opponent's x minus the learner's (m; + = the learner is ahead)",
           "lane_self": "the learner trunk's y (m; it spawns at about +/-0.15 and the course bounds y to +/-0.64)",
           "egg_dx_self, egg_dy_self, egg_off_self": "the learner's egg sense (the judge's latched state, frozen at "
                                                      "the spill frame): the egg's offset in its dish as a share of "
                                                      "the dish radius (+x toward the head, +y to the left), and "
                                                      "their radial share (about 0.6 on the rim, out_at 1.3 = out)",
           "egg_spilled_self": "1 once the learner's egg has cracked this episode",
           "finished_self, finished_opp": "1 on the decision row when that side won by crossing first (reason "
                                          "finished_first; a both_finished draw sets neither)"}

    def __init__(self, env):
        super().__init__(env)
        race = self.info["duel"]["rules"].get("race")
        if race is None:
            raise ValueError(f"{self.info['challenge']['id']}: the egg-run adapter needs duel.rules.race")
        self.fx = float(race["finish_x"])
        self._prev = None

    def fill(self, st, EX, row) -> None:
        super().fill(st, EX, row)
        (xs, ys, _, _), (xo, yo, _, _) = self._trunks()
        ds, do = self.fx - xs, self.fx - xo
        st[EX["d_fin_self"]], st[EX["d_fin_opp"]], st[EX["lead"]] = ds, do, xo - xs
        st[EX["fin_rate_self"]] = 0.0 if self._prev is None or row.k == 0 else (self._prev - ds) / 0.02
        self._prev = None if row.stopped else ds
        st[EX["lane_self"]] = ys
        j = self.env.world.judge
        slot = self.env.world.slot_of[0]  # the learner is side 0
        dx, dy, off = j.egg_sense[slot]
        st[EX["egg_dx_self"]], st[EX["egg_dy_self"]], st[EX["egg_off_self"]] = dx, dy, off
        st[EX["egg_spilled_self"]] = 1.0 if j.egg_spilled[slot] else 0.0
        fin = bool(row.decided) and row.reason == "finished_first"
        st[EX["finished_self"]] = float(fin and row.winner == 0)
        st[EX["finished_opp"]] = float(fin and row.winner == 1)

    def priv(self, row, out) -> None:
        """The critic's 6 extras: the learner's heading-frame velocity, then the race's x positions and gap."""
        (xs, ys, _, _), (xo, yo, _, _) = self._trunks()
        out[0], out[1] = row.priv[0, 0], row.priv[0, 1]
        out[2], out[3] = xs, xo
        out[4] = math.hypot(xo - xs, yo - ys)
        out[5] = row.t / self.challenge_s
