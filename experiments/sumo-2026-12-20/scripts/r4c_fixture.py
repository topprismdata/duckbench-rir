#!/usr/bin/env python3
"""R4c test fixture: real-shape FINAL group records for guard/executor tests.

Builds the 5 FINAL group records (camper.candidate, camper.baseline,
hard.candidate, hard.baseline, h2h.candidate) with the full episode content the
shared validator requires (winner / end / fell_count / ordinal / seed / swapped)
and a task_identity sidecar binding panel/role/opponent/exports. The episode
scores are chosen so the frozen G-F table passes (positive control).

Test-only helper: the production validation lives in final_task_guard.py.
"""
import json, os

CANON_OPPONENT = {'camper': 'camper', 'hard': 'house:hard', 'h2h': 'ba60'}
SEEDS = range(232, 264)   # FINAL pool 232-263

# (wins, red_zone_losses, timeout_rounds, timeout_wins) per group -> G-F green
SPECS = {
    ('camper', 'candidate'): (48, 4, 20, 12),
    ('camper', 'baseline'): (44, 6, 20, 10),
    ('hard', 'candidate'): (52, 3, 20, 13),
    ('hard', 'baseline'): (46, 5, 20, 10),
    ('h2h', 'candidate'): (40, 0, 0, 0),
}
GROUPS = list(SPECS)


def mk_episodes(wins, rzl, tn, tw, seed0=232, seed1=263):
    eps = []
    w = to = tow = rz = 0
    ordinal = 0
    for seed in range(seed0, seed1 + 1):
        for swapped in (False, True):
            if to < tn:
                reason, t = 'timeout', 20.0
                to += 1
                if tow < tw:
                    winner, tow = 'a', tow + 1
                else:
                    winner = 'b'
            else:
                reason, t = 'down', 5.0
                if w < wins:
                    winner, w = 'a', w + 1
                else:
                    winner = 'b'
            lb = {}
            if winner == 'b' and rz < rzl:
                lb = {'a': 'red_zone'}
                rz += 1
            eps.append(dict(ordinal=ordinal, seed=seed, swapped=swapped, winner=winner,
                            end=dict(reason=reason, t=t),
                            lost_by={'a': lb.get('a'), 'b': lb.get('b')},
                            fell_count={'a': 0, 'b': 0}, invalid=False))
            ordinal += 1
    return eps


def write_group_record(path, panel, role, opponent, export_sha, baseline_sha, opp_sha,
                       spec=None, seeds=None):
    spec = spec if spec is not None else SPECS[(panel, role)]
    if seeds is None:
        eps = mk_episodes(*spec)
    else:
        eps = mk_episodes(*spec, seed0=seeds[0], seed1=seeds[1])
    rec = dict(task_identity=dict(panel=panel, role=role, opponent=opponent,
                                  export_sha256=export_sha, baseline_sha256=baseline_sha,
                                  opponent_sha256=opp_sha),
               own=dict(side='a'), episodes=eps)
    with open(path, 'w') as f:
        json.dump(rec, f)
    return path


def write_group_set(dirpath, export_sha, baseline_sha, opp_map):
    """Write all 5 group records; returns {(panel, role): path}."""
    os.makedirs(dirpath, exist_ok=True)
    out = {}
    for (panel, role) in GROUPS:
        p = os.path.join(dirpath, f'{panel}_{role}.json')
        write_group_record(p, panel, role, CANON_OPPONENT[panel], export_sha, baseline_sha,
                           opp_map.get(panel))
        out[(panel, role)] = p
    return out


def write_selection_result(path, arm='R1'):
    arms = {'R1': dict(eligible=True, camper_hp=112, hard_hp=114, falls_per_round=0.0),
            'CTRL': dict(eligible=True, camper_hp=100, hard_hp=100, falls_per_round=0.05)}
    json.dump(dict(arms=arms), open(path, 'w'))
    return path


def key_to_group(key):
    panel, role, _opp, _ss = key.split('|')
    return panel, role
