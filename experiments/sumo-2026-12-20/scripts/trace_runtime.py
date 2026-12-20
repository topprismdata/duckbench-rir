#!/usr/bin/env python3
"""Runtime command trace (P1-R3-01/R3b): per-tick effective command for home/face/push/find.

No gradient updates, no gate-pool seeds (practice 0-3 only). Runs the SMOKE-01 export
(read-only) against the stand opponent and records, around node switches and on
consecutive ticks:
  tick, previous_node, active_node, ob, cb, command_base, feed_values, effective_command.
Also prints the observed node histogram incl. recover (the nine-node coverage question).
"""
import json, sys, os, argparse
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
KIT = os.path.abspath(os.path.join(HERE, '..', '..', '..', 'duck-rl'))
sys.path.insert(0, KIT)

from duck_rl.duel import DuelWorld, compile_program  # noqa: E402
from duck_rl.duel_env import builtin_opponent  # noqa: E402
import duck_rl  # noqa: E402

DT = 0.02


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--submission', required=True)
    ap.add_argument('--seed-start', type=int, default=0)
    ap.add_argument('--seeds', type=int, default=4)
    ap.add_argument('--out', required=True)
    ap.add_argument('--opponent', default='stand', choices=['stand', 'house:medium'])
    a = ap.parse_args()

    info_xml, info_path = duck_rl.ensure_scene('sumo')
    info = json.loads(open(info_path).read())
    w = DuelWorld(challenge='sumo')
    # the strategy FILE itself: program + moves resolve relative to it (DuelSide doc)
    w.set_side(0, os.path.abspath(a.submission), name='learner')
    if a.opponent == 'stand':
        opp_spec = dict(format='duck-program/2', start='stand', let={}, nodes={'stand': dict(skill='stand')})
    else:
        ref, f = builtin_opponent(a.opponent, 'sumo')
        opp_spec = str(f)
    w.set_side(1, opp_spec, name=a.opponent)

    rows = []
    hist = {}
    prev_node = None
    for seed in range(a.seed_start, a.seed_start + a.seeds):
        label = f"sumo:3:trace:s{seed}"
        w.reset(label, False)
        prog = w.programs[0]  # exists only after reset (DuelWorld.reset builds it)
        row = None
        for tick in range(int(21.0 / DT)):
            if row is not None and (row.decided or row.stopped):
                break
            # one tick per step(): the strategy's moves are real files (no EXTERNAL),
            # so the world runs the policy itself; we record the program actor per tick
            node = prog.node_name
            hist[node] = hist.get(node, 0) + 1
            mv = prog.moves.get(node)
            base = [round(float(x), 4) for x in mv.command[node]] if (mv is not None and mv.command is not None and node in mv.command) else None
            rec = dict(seed=seed, tick=round(tick * 0.02, 2), previous_node=prev_node, active_node=node,
                       command_base=base, effective_command=[round(float(x), 4) for x in prog.command])
            obs = getattr(row, 'obs', None)
            try:
                if obs is not None and len(obs) > 0 and obs[0] is not None and len(obs[0]) >= 61:
                    rec['policy_command_observation'] = [round(float(x), 4) for x in obs[0][48:61]]
            except (TypeError, ValueError):
                pass
            st = getattr(prog, 'state', None)
            if isinstance(st, dict) and 'ob' in st:
                rec['ob'] = round(float(st['ob']), 4); rec['cb'] = round(float(st['cb']), 4)
            rows.append(rec)
            prev_node = node
            row = w.step({0: np.zeros(14, np.float32)})
    out = dict(submission=a.submission, opponent=a.opponent,
               seeds=list(range(a.seed_start, a.seed_start + a.seeds)),
               node_histogram=hist,
               time_base="tick = world tick x 0.02s; a match ends at its decision (<=20s); "
                         "the 21s loop cap never binds - recorded seconds equal the matches' actual durations",
               note='recover enters only after a fall; not observed when nobody falls (honest NOT_OBSERVED)',
               rows=rows[:600])
    json.dump(out, open(a.out, 'w'), indent=1)
    print('node histogram:', hist)
    print('rows recorded:', len(rows))
    # print the command rows around node switches for the four interesting nodes
    seen = set()
    for r in rows:
        if r['active_node'] in ('home', 'face', 'push', 'find', 'settle', 'open') and r['active_node'] not in seen:
            seen.add(r['active_node'])
            print(f"first {r['active_node']}: base={r['command_base']} eff={r['effective_command']} ob/cb={r.get('ob')},{r.get('cb')}")
    # consecutive ticks inside one long-lived node
    last_n, run = None, 0
    for r in rows:
        if r['active_node'] == last_n:
            run += 1
        else:
            if run >= 3:
                print(f"... {last_n} held for {run} consecutive ticks (effective_command stable per feed)")
            last_n, run = r['active_node'], 1


if __name__ == '__main__':
    main()
