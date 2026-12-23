#!/usr/bin/env python
"""Diagnostic: warm-start steer-walk@1 in DuelEnv vs house:easy only.
Logs, per episode: brood_self/delivered/nodes/stray bearings over time + end reason."""
import os, sys
from pathlib import Path
KIT = Path(__file__).resolve().parents[1]
os.chdir(KIT); sys.path.insert(0, str(KIT))
import numpy as np
import train
from duck_rl.duel_env import DuelEnv
from duckref.mlp import DuckMlp

cfg = train.duel_config(train.load_config(KIT / "configs/mamas-brood/baseline.py"), "mamas-brood")
# house:easy only
cfg["duel"]["opponents"] = [o for o in cfg["duel"]["opponents"] if o["ref"] == "house:easy"]
env = DuelEnv(cfg, 1201)
mlp = DuckMlp("/Users/guohongbin/.duckbench-home/cache/moves/mv_515d077e9b30/policy.mlp.json")
ex = env.ex  # column names
def col(S, name): return float(S[ex[name]]) if name in ex else float("nan")

for ep in range(3):
    obs, priv = env.reset()
    ticks, max_brood, deliveries, nodes_seen = 0, 0, 0, set()
    brood_hist, node_hist = [], []
    while True:
        out = env.step(mlp(obs[None])[0].astype(np.float32))
        obs, priv, S, term, tout = out[0], out[1], out[2], out[3], out[4]
        ticks += 1
        b = col(S, "brood_self"); d = col(S, "delivered_self")
        max_brood = max(max_brood, b); deliveries += int(d)
        if ticks % 50 == 0:
            w = env.world
            sig = {}
            try:
                sig = w.sides[env.world.learner_slot].sensors.signals if hasattr(w.sides[0], "sensors") else {}
            except Exception:
                pass
            node = env.world.node[0] if hasattr(env.world, "node") else "?"
            print(f"ep{ep} t={ticks} brood={b:.0f} nest_d={col(S,'nest_dist'):.2f} stray_d={col(S,'stray_dist'):.2f} node={node} sig={ {k: sig[k] for k in ('stray_bearing','stray_dist','nest_bearing','nest_dist','brood') if k in sig} }")
        if term or tout:
            r = env.row
            print(f"  BREAK ep{ep} k={r.k} decided={r.decided} stopped={r.stopped} reason={getattr(r,'reason',None)} winner={getattr(r,'winner',None)} node={r.node} external={r.external} invalid={r.invalid}")
            break
    cr = env.world.crumbs
    j = env.world.judge
    print(f"== ep{ep}: ticks={ticks} max_brood={max_brood} deliveries={deliveries} env_end={getattr(env,'end_reason',None)} term={term} tout={tout} judge winner={j.winner} reason={j.reason} t={j.t} lost_by={j.lost_by} counts={cr.counts} lines={[len(l) for l in cr.lines]} home={cr.home}")
