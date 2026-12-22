"""Seesaw Race (Challenge.id "seesaw-race", PvP): Sumo's duel columns and critic extras (challenges/sumo.py) plus the
race's own, from the learner's side. The judge (metrics.py MatchPoints, win "race"): the first body centre past
rules.race.finish_x while upright and not out wins ("finished_first"; both on one row: "both_finished"); out is
fell_off (trunk below the water line) or off_course (outside the painted course rect); a duck down (raw fall state)
for more than down_loses_s (5 s) loses; at the time-out nobody across: both lose. Falls on a plank do NOT lose (the
planks sit over water: only the water does), so get_up can resume — the episode ends there only in training (UNBOUND).
The planks' hinge damping carries a per-seed draw (rules.ninja.plank_damp, the ":match" stream): how fast a plank
tips differs per plank and per seed (match.ts createNinja; DuelWorld._begin draws and binds it).

Extra columns: d_fin_self / d_fin_opp (each trunk's x short of the finish line, m: + = behind the line, - = past it),
fin_rate_self (m/s the learner closes on the line, + = closer), lead (xo - xs, m: + = the learner is ahead),
lane_self (the learner trunk's y, m; it spawns at about +/-0.16 and the course bounds y to +/-0.475),
plank_tilt_self / plank_rate_self / plank_dx_self (the learner's plank_* signals: the plank under or ahead of it),
finished_self / finished_opp (1 on the decision row of a finish by that side, reason finished_first or both_finished).
Critic priv: [2 vx, 2 vy, x_self, x_opp, gap, t / the Challenge's duration] (the race's x replaces Sumo's ring
distance: the finish is a line, the ring only bounds the spawns).
"""
from __future__ import annotations

import math

from .sumo import SumoAdapter


class SeesawAdapter(SumoAdapter):
    COLUMNS = SumoAdapter.COLUMNS + ["d_fin_self", "d_fin_opp", "fin_rate_self", "lead", "lane_self",
                                     "plank_tilt_self", "plank_rate_self", "plank_dx_self",
                                     "finished_self", "finished_opp"]
    DOC = {**SumoAdapter.DOC,
           "d_fin_self, d_fin_opp": "each trunk's x short of the finish line (m; rules.race.finish_x 2.719): "
                                    "+ = behind the line, - = past it",
           "fin_rate_self": "how fast the learner closes on the line (m/s, + = closer; from the last row)",
           "lead": "the opponent's x minus the learner's (m; + = the learner is ahead)",
           "lane_self": "the learner trunk's y (m; spawns at about +/-0.16, the course bounds y to +/-0.475)",
           "plank_tilt_self, plank_rate_self, plank_dx_self": "the learner's sensed plank (match.ts createNinja.plank: "
                                                              "the first plank whose far end is ahead of its body "
                                                              "centre), read from the world directly, not the "
                                                              "learner program's signal set: tilt from level (deg, "
                                                              "the rest pose is -6), tip rate (deg/s), the plank "
                                                              "pivot's x ahead of the trunk (m; 5 when no planks)",
           "finished_self, finished_opp": "1 on the decision row when that side won by crossing first (reason "
                                          "finished_first; a both_finished draw sets neither)"}

    def __init__(self, env):
        super().__init__(env)
        race = self.info["duel"]["rules"].get("race")
        if race is None:
            raise ValueError(f"{self.info['challenge']['id']}: the seesaw adapter needs duel.rules.race")
        self.fx = float(race["finish_x"])
        self._prev = None
        # the planks' hinge addresses in this world's model (the same joints DuelWorld bound); the columns are
        # computed here so they are live whatever the learner duckscript reads (a Sensors instance only fills the
        # signals its program uses)
        import mujoco
        self.plank_q, self.plank_v = [], []
        for i in range(len(self.env.world.planks or ())):
            jname = "ninja_plank_hinge" if i == 0 else f"ninja_plank{i}_hinge"
            j = mujoco.mj_name2id(self.env.world.m, mujoco.mjtObj.mjOBJ_JOINT, jname)
            if j < 0:
                raise ValueError(f"{self.info['challenge']['id']}: no joint {jname} for the plank columns")
            self.plank_q.append(int(self.env.world.m.jnt_qposadr[j]))
            self.plank_v.append(int(self.env.world.m.jnt_dofadr[j]))
        self.planks = self.env.world.rt.planks

    def fill(self, st, EX, row) -> None:
        super().fill(st, EX, row)
        (xs, ys, _, _), (xo, yo, _, _) = self._trunks()
        ds, do = self.fx - xs, self.fx - xo
        st[EX["d_fin_self"]], st[EX["d_fin_opp"]], st[EX["lead"]] = ds, do, xo - xs
        st[EX["fin_rate_self"]] = 0.0 if self._prev is None or row.k == 0 else (self._prev - ds) / 0.02
        self._prev = None if row.stopped else ds
        st[EX["lane_self"]] = ys
        if self.planks is None:  # no ninja field: sensors.ts's [0, 0, 5] defaults
            st[EX["plank_tilt_self"]], st[EX["plank_rate_self"]], st[EX["plank_dx_self"]] = 0.0, 0.0, 5.0
        else:
            d = self.env.world.d
            i = len(self.planks) - 1
            for j, p in enumerate(self.planks):
                if p["x"] + p["len"] / 2 > xs:
                    i = j
                    break
            p = self.planks[i]
            st[EX["plank_tilt_self"]] = (float(d.qpos[self.plank_q[i]]) - p["tilt"]) * 180 / math.pi
            st[EX["plank_rate_self"]] = float(d.qvel[self.plank_v[i]]) * 180 / math.pi
            st[EX["plank_dx_self"]] = p["x"] - xs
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
