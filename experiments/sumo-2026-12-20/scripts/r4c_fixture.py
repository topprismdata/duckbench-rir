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


def write_selection_result(path, arm='R1', specs=None):
    """Write the SELECTION summary (arms) matching the structured scoring records
    produced by write_selection_inputs_manifest for the same specs."""
    import selection_fixture as sf
    arms = sf.arms_summary_from_specs(specs)
    json.dump(dict(arms=arms), open(path, 'w'))
    return path


def write_opponents_frozen_contract(path, opp_paths):
    """Write the frozen opponent identity contract matching these sandbox assets."""
    import selection_fixture as sf
    return sf.write_opponents_frozen(path, opp_paths)


def write_selection_inputs_manifest(path, sb, export_sha, baseline_sha, arm='R1',
                                    panel_specs=None, opp_paths=None):
    """R4e-02: real structured SELECTION scoring inputs. Five export files plus
    three structured panel scoring_record files (72 rounds each, seeds 132-167 x 2)
    from which CTRL/R1 eligibility + choice are independently derivable."""
    import selection_fixture as sf
    indir = os.path.join(sb, 'selection_inputs'); os.makedirs(indir, exist_ok=True)
    if opp_paths is None:
        opp_paths = {p: os.path.join(sb, f'opp_{p}.bin') for p in ('camper', 'hard', 'h2h')}
    for p, pp in opp_paths.items():
        if not os.path.exists(pp):
            open(pp, 'wb').write(b'opp-' + p.encode())
    opp_sha = {p: hh(pp) if os.path.isfile(pp) else None for p, pp in opp_paths.items()}
    # export files: all five roles always present; the candidate export (export_A)
    # is the {arm}.final_export identity; ba60 is an export DIRECTORY (R4f unified
    # baseline asset) and the SELECTION copy must preserve its canonical identity.
    import selection_derive as sd
    exp_content = {
        'CTRL.final': b'ctrl-final-export',
        'CTRL.ts_best': b'ctrl-tsbest-export',
        'R1.final': b'r1-final-export',
        'R1.ts_best': b'r1-tsbest-export',
    }
    exp_content[arm + '.final'] = (open(os.path.join(sb, 'export_A'), 'rb').read()
                                   if os.path.exists(os.path.join(sb, 'export_A')) else b'cand-bytes')
    items = []
    export_shas = {}
    for obj, role in (('CTRL.final', 'CTRL.final_export'), ('CTRL.ts_best', 'CTRL.ts_best_export'),
                      ('R1.final', 'R1.final_export'), ('R1.ts_best', 'R1.ts_best_export')):
        p = os.path.join(indir, role.replace('.', '_') + '.bin')
        open(p, 'wb').write(exp_content[obj])
        h = hh(p)
        items.append(dict(role=role, path=p, sha256=h))
        export_shas[obj] = h
    # ba60 export dir: the SELECTION copy (immutable copy of the h2h approved asset)
    src_ba = opp_paths['h2h']
    ba_copy = os.path.join(indir, 'ba60_baseline_export')
    if os.path.isdir(src_ba):
        os.makedirs(ba_copy, exist_ok=True)
        for f in sd.EXPORT_RUNTIME_FILES:
            open(os.path.join(ba_copy, f), 'wb').write(open(os.path.join(src_ba, f), 'rb').read())
    else:
        os.makedirs(ba_copy, exist_ok=True)
        for f in sd.EXPORT_RUNTIME_FILES:
            open(os.path.join(ba_copy, f), 'wb').write(b'ba60-' + f.encode())
    ba_canon = sd.canonical_opponent_identity(ba_copy)
    items.append(dict(role='ba60.baseline_export', path=ba_copy, sha256=ba_canon))
    export_shas['ba60'] = ba_canon
    # opponent canonical identities for the record sidecars
    import selection_derive as sd
    opp_canon = {p: sd.canonical_opponent_identity(pp) for p, pp in opp_paths.items()}
    panel_items = sf.write_selection_panels(indir, export_shas, opp_canon, panel_specs)
    items += panel_items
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
