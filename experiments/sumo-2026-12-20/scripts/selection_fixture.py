#!/usr/bin/env python3
"""R4e selection fixture: real structured SELECTION panel records (72 rounds,
seeds 132-167 x 2 sides) for CTRL/R1 final+ts_best and ba60 on camper/hard/h2h.
Produces scores that derive the documented arms summary through score_panel.py +
arm_admission.py. Test-only helper.
"""
import hashlib, json, os

SELECTION_SEED0, SELECTION_SEED1 = 132, 167
CANON_OPPONENT = {'camper': 'camper', 'hard': 'house:hard', 'h2h': 'ba60'}


def _hh(path):
    return hashlib.sha256(open(path, 'rb').read()).hexdigest()


def make_panel_episodes(hp, falls=0, timeouts=0, timeout_wins=0, seed0=SELECTION_SEED0, seed1=SELECTION_SEED1):
    """72 episodes with exact own-side half-points `hp`, own-side falls `falls`,
    `timeouts` timeout rounds of which `timeout_wins` are own-side wins.
    Remaining rounds are 'down' decided rounds; losses carry own-side falls."""
    n = 2 * (seed1 - seed0 + 1)
    assert n == 72, n
    assert 0 <= hp <= 2 * n and hp % 2 == 0
    assert 0 <= timeouts <= n and 0 <= timeout_wins <= timeouts
    if timeouts:
        assert timeout_wins * 2 <= hp
    wins_rest = (hp - 2 * timeout_wins) // 2
    rest = n - timeouts
    assert 0 <= wins_rest <= rest, (hp, timeouts, timeout_wins, wins_rest, rest)
    losses_rest = rest - wins_rest
    assert falls <= losses_rest
    eps = []
    ordinal = 0
    for seed in range(seed0, seed1 + 1):
        for swapped in (False, True):
            i = ordinal
            if i < timeouts:
                reason, t = 'timeout', 20.0
                winner = 'a' if i < timeout_wins else 'b'
                fell = 0
            else:
                reason, t = 'down', 5.0
                j = i - timeouts
                if j < wins_rest:
                    winner, fell = 'a', 0
                else:
                    winner = 'b'
                    loss_idx = j - wins_rest
                    fell = 1 if loss_idx < falls else 0
            eps.append(dict(ordinal=ordinal, seed=seed, swapped=swapped, winner=winner,
                            end=dict(reason=reason, t=t),
                            lost_by={'a': None, 'b': None},
                            fell_count={'a': fell, 'b': 0}, invalid=False))
            ordinal += 1
    return eps


def make_panel_record(panel, obj, export_sha, hp, falls=0, timeouts=0, timeout_wins=0,
                      own_side='a'):
    eps = make_panel_episodes(hp, falls=falls, timeouts=timeouts, timeout_wins=timeout_wins)
    if own_side == 'b':
        swap = {'a': 'b', 'b': 'a'}
        for e in eps:
            e['winner'] = swap.get(e['winner'], e['winner'])
            e['swapped'] = not e['swapped']
            e['fell_count'] = {'a': e['fell_count']['b'], 'b': e['fell_count']['a']}
    return dict(export_sha256=export_sha, own=dict(side=own_side), episodes=eps)


def write_selection_panels(indir, export_shas, opponent_shas, panel_specs=None):
    """Write the three panel scoring_record files plus return their manifest items.
    `panel_specs` maps panel -> obj -> dict(hp, falls, timeouts, timeout_wins)."""
    specs = panel_specs or DEFAULT_SPECS
    items = []
    for panel in ('camper', 'hard', 'h2h'):
        objs = PANEL_OBJECTS[panel]
        records = {}
        for obj in objs:
            sp = specs[panel][obj]
            records[obj] = make_panel_record(panel, obj, export_shas[obj], **sp)
        doc = dict(format='sumo-selection-panel/1', panel=panel,
                   opponent=CANON_OPPONENT[panel],
                   opponent_sha256=opponent_shas[panel],
                   records=records)
        p = os.path.join(indir, f'{panel}_scoring_record.json')
        json.dump(doc, open(p, 'w'))
        items.append(dict(role=f'{panel}.scoring_record', path=p, sha256=_hh(p)))
    return items


CKPT_OBJECTS = ('CTRL.final', 'CTRL.ts_best', 'R1.final', 'R1.ts_best')
PANEL_OBJECTS = {
    'camper': CKPT_OBJECTS + ('ba60',),
    'hard': CKPT_OBJECTS + ('ba60',),
    'h2h': CKPT_OBJECTS,
}

# Base specs where R1 wins the lexicographic rule (camper hp 116 > CTRL 114).
# Every candidate/TS-best arm is eligible: camper hp>=113, hard hp>=121, h2h hp>=80,
# non-degradation vs ba60 (hp >= 100, falls <= 4, timeout G5 PASS), falls<=4.
DEFAULT_SPECS = {
    'camper': {
        'CTRL.final': dict(hp=114, falls=2, timeouts=12, timeout_wins=8),
        'CTRL.ts_best': dict(hp=116, falls=2, timeouts=12, timeout_wins=8),
        'R1.final': dict(hp=116, falls=0, timeouts=12, timeout_wins=8),
        'R1.ts_best': dict(hp=118, falls=0, timeouts=12, timeout_wins=8),
        'ba60': dict(hp=100, falls=4, timeouts=12, timeout_wins=8),
    },
    'hard': {
        'CTRL.final': dict(hp=122, falls=2, timeouts=12, timeout_wins=8),
        'CTRL.ts_best': dict(hp=124, falls=2, timeouts=12, timeout_wins=8),
        'R1.final': dict(hp=124, falls=0, timeouts=12, timeout_wins=8),
        'R1.ts_best': dict(hp=126, falls=0, timeouts=12, timeout_wins=8),
        'ba60': dict(hp=100, falls=4, timeouts=12, timeout_wins=8),
    },
    'h2h': {
        'CTRL.final': dict(hp=100), 'CTRL.ts_best': dict(hp=100),
        'R1.final': dict(hp=100), 'R1.ts_best': dict(hp=104),
    },
}


def arms_summary_from_specs(specs=None):
    """Expected selection_result.arms for the given panel specs (for fixture use)."""
    specs = specs or DEFAULT_SPECS
    out = {}
    for arm in ('CTRL', 'R1'):
        f_cam = specs['camper'][f'{arm}.final']
        f_hard = specs['hard'][f'{arm}.final']
        rounds = 144
        falls = f_cam.get('falls', 0) + f_hard.get('falls', 0)
        out[arm] = dict(eligible=True, camper_hp=f_cam['hp'], hard_hp=f_hard['hp'],
                        falls_per_round=falls / rounds)
    return out


def write_ba60_export(dirpath, variant=b'ba60'):
    """Create a synthetic 4-member export directory (R4f unified ba60 asset)."""
    os.makedirs(dirpath, exist_ok=True)
    contents = {
        'submission.json': b'{"format":"duck-strategy/1","challenge":"sumo"}\n' + variant,
        'policy.mlp.json': b'{"format":"duck-mlp/1"}\n' + variant,
        'policy.mlp.bin': b'POLICY-BIN\n' + variant,
        'program.json': b'{"format":"duck-program/2"}\n' + variant,
    }
    for name, data in contents.items():
        open(os.path.join(dirpath, name), 'wb').write(data)
    return dirpath


def write_opponents_frozen(path, opp_paths):
    """opponents_frozen contract for the sandbox: kind file/dir + sha + source
    (+ member hashes for export dirs, R4f)."""
    opps = {}
    for panel, p in opp_paths.items():
        if os.path.isdir(p):
            files = ['submission.json', 'policy.mlp.json', 'policy.mlp.bin', 'program.json']
            members = [[n, _hh(os.path.join(p, n))] for n in files]
            sha = hashlib.sha256(json.dumps(sorted(members), separators=(',', ':')).encode()).hexdigest()
            opps[panel] = dict(kind='export_dir', sha256=sha, source=p,
                               members={n: h for n, h in members},
                               canonical_export_sha256=sha)
        else:
            opps[panel] = dict(kind='file', sha256=_hh(p), source=p)
    doc = dict(format='sumo-opponents-frozen/1', opponents=opps)
    json.dump(doc, open(path, 'w'), indent=1)
    return doc
