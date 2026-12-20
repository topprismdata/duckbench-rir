#!/usr/bin/env python3
"""R4c/R4d test fixture: real-shape FINAL group records + static inputs + selection
inputs for guard/executor tests (R4d lifecycle: results do NOT exist at LOCK).

Test-only helper: production validation lives in final_task_guard.py.
"""
import hashlib, json, os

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
RUN_KEYS = {('camper', 'candidate'): 'camper.cand', ('camper', 'baseline'): 'camper.base',
            ('hard', 'candidate'): 'hard.cand', ('hard', 'baseline'): 'hard.base',
            ('h2h', 'candidate'): 'h2h.cand'}
PLANNED_NAMES = ('camper.cand', 'camper.base', 'hard.cand', 'hard.base', 'h2h.cand')
SELECTION_SCOPE = 'CTRL_and_R1_60min_each_then_auto_submit_if_all_gates_green'


def hh(path):
    return hashlib.sha256(open(path, 'rb').read()).hexdigest()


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
    eps = mk_episodes(*spec) if seeds is None else mk_episodes(*spec, seed0=seeds[0], seed1=seeds[1])
    rec = dict(task_identity=dict(panel=panel, role=role, opponent=opponent,
                                  export_sha256=export_sha, baseline_sha256=baseline_sha,
                                  opponent_sha256=opp_sha),
               own=dict(side='a'), episodes=eps)
    with open(path, 'w') as f:
        json.dump(rec, f)
    return path


def write_selection_result(path, arm='R1'):
    arms = {'R1': dict(eligible=True, camper_hp=112, hard_hp=114, falls_per_round=0.0),
            'CTRL': dict(eligible=True, camper_hp=100, hard_hp=100, falls_per_round=0.05)}
    json.dump(dict(arms=arms), open(path, 'w'))
    return path


def write_selection_inputs_manifest(path, sb, export_sha, baseline_sha, arm='R1'):
    """R4d-03: the real SELECTION scoring input roster (CTRL/R1 final + ts_best, ba60
    baseline, per-panel records) each with its real file sha256."""
    indir = os.path.join(sb, 'selection_inputs'); os.makedirs(indir, exist_ok=True)
    items = []
    def add(role, content):
        p = os.path.join(indir, role.replace('.', '_') + '.bin')
        open(p, 'wb').write(content)
        items.append(dict(role=role, path=p, sha256=hh(p)))
    add('CTRL.final_export', b'ctrl-final-export')
    add('CTRL.ts_best_export', b'ctrl-tsbest-export')
    add(f'{arm}.final_export', open(os.path.join(sb, 'export_A'), 'rb').read()
        if os.path.exists(os.path.join(sb, 'export_A')) else b'cand-bytes')
    add(f'{arm}.ts_best_export', b'r1-tsbest-export')
    add('ba60.baseline_export', open(os.path.join(sb, 'baseline_B'), 'rb').read()
        if os.path.exists(os.path.join(sb, 'baseline_B')) else b'base-bytes')
    for panel in ('camper', 'hard', 'h2h'):
        add(f'{panel}.scoring_record', f'{panel}-scoring-record'.encode())
    json.dump(dict(inputs=items), open(path, 'w'))
    canon = sorted((it['role'], it['sha256']) for it in items)
    sel_inputs_sha = hashlib.sha256(json.dumps(canon, separators=(',', ':')).encode()).hexdigest()
    return path, sel_inputs_sha


def write_receipt_and_anchor(sb, r5_fields, candidate_set=('R1', 'CTRL'), scope=SELECTION_SCOPE):
    """R4d-03/T32: independent approval receipt file + anchor entry binding it."""
    receipt = dict(review_round='R5', experiment_id='sumo-he-2026-12-20',
                   approved_candidate_set=list(candidate_set),
                   approved_contract_sha256=r5_fields['experiment_contract_sha256'],
                   run_record_sha256=r5_fields['run_record_sha256'],
                   owner_auto_submit=True, authorization_scope=scope)
    rp = os.path.join(sb, 'contracts', 'r5_approval_receipt.json')
    json.dump(receipt, open(rp, 'w'))
    sha = hh(rp)
    json.dump(dict(approvals=[dict(round='R5', receipt_sha256=sha, authorized=True,
                                   approval_id='own-r5-001')]),
              open(os.path.join(sb, 'contracts', 'authorization_anchor.json'), 'w'))
    return rp, sha


def key_to_group(key):
    panel, role, _opp, _ss = key.split('|')
    return panel, role
