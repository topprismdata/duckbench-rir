#!/usr/bin/env python3
"""Tests for final_task_guard.py: state machine, resume rule, FINAL evidence
validation (roster identity + result content identity + G-F recompute) and the
submit gate's refusal paths. Scratch task file; never the real one. Exit 0 = all pass.

R4c contract (see required_gates_mapping.md):
  - LOCK binds exports + final inputs + SELECTION artifact identity + opponent hashes
  - complete-entry requires a real match record matching panel|role|opponent|seed:side
  - terminal PASS is DERIVED via validate_final_evidence (incl. G-F recompute)
  - submit_allowed requires locked SELECTION identity, derived authorization,
    authorization provenance anchor, shared evidence validation
"""
import json, os, sys, tempfile, subprocess, hashlib

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
GUARD = os.path.join(HERE, 'final_task_guard.py')
FAILURES = []
RESULTS = []

from r4c_fixture import (write_group_set, write_selection_result, write_group_record,
                         mk_episodes, CANON_OPPONENT, GROUPS, key_to_group)


def check(name, cond, detail=''):
    print(('PASS ' if cond else 'FAIL ') + name)
    RESULTS.append(dict(case=name, ok=bool(cond), detail=''))
    if not cond:
        FAILURES.append(name)


FROZEN = json.load(open(os.path.join(HERE, '..', 'contracts', 'final_tasks.json')))
FROZEN_KEYS = FROZEN['keys']


class A:
    pass


def mk_args(**kw):
    a = A()
    for k, v in kw.items():
        setattr(a, k, v)
    return a


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


def complete_all_keys(g, group_paths, task_path=None):
    """Register all 320 keys against their group's record file (skips completed)."""
    done = set(json.load(open(task_path)).get('completed', [])) if task_path else set()
    for k in FROZEN_KEYS:
        if k in done:
            continue
        g.cmd_complete_entry(mk_args(key=k, result=group_paths[key_to_group(k)]))


def build_manifest(tmp, sb):
    """Full LOCK manifest for the R4c contract (fixtures in sb)."""
    exp = os.path.join(sb, 'export_A'); base = os.path.join(sb, 'baseline_B')
    open(exp, 'wb').write(b'cand-bytes')
    open(base, 'wb').write(b'base-bytes')
    opp = {p: os.path.join(sb, f'opp_{p}.bin') for p in ('camper', 'hard', 'h2h')}
    for p, path in opp.items():
        open(path, 'wb').write(b'opp-' + p.encode())
    exp_sha, base_sha = sha(exp), sha(base)
    opp_sha = {p: sha(path) for p, path in opp.items()}
    gpaths = write_group_set(os.path.join(sb, 'records'), exp_sha, base_sha, opp_sha)
    sel = write_selection_result(os.path.join(sb, 'selection_result.json'), arm='R1')
    runs = {'camper.cand': gpaths[('camper', 'candidate')],
            'camper.base': gpaths[('camper', 'baseline')],
            'hard.cand': gpaths[('hard', 'candidate')],
            'hard.base': gpaths[('hard', 'baseline')],
            'h2h.cand': gpaths[('h2h', 'candidate')]}
    manifest = dict(arm='R1', export=exp, baseline_export=base,
                    seed_range='232-263', rounds_per_panel=64, panels=['camper', 'hard', 'h2h'],
                    final_run_dir=sb, opponent_sha256=opp_sha, final_runs=runs,
                    selection_result=sel,
                    selection_scoring_inputs_sha256=hashlib.sha256(b'selection_inputs').hexdigest())
    mp = os.path.join(sb, 'manifest.json')
    json.dump(manifest, open(mp, 'w'))
    return manifest, mp, gpaths


def main():
    tmp = tempfile.mkdtemp()
    sb = os.path.join(tmp, 'sb'); os.makedirs(sb)
    task_file = os.path.join(sb, 'final_task.json')
    sys.path.insert(0, HERE)
    import final_task_guard as g
    g.TASK = task_file
    g.TASKS_FROZEN = os.path.join(HERE, '..', 'contracts', 'final_tasks.json')

    manifest, mp, gpaths = build_manifest(tmp, sb)

    # ---- LOCK ----
    g.cmd_lock(mk_args(manifest=mp))
    t = json.load(open(task_file))
    check('g1: LOCK sets state, FULL hashes and the locked SELECTION identity',
          t['state'] == 'LOCKED'
          and t['export_sha256'] == sha(manifest['export'])
          and t['selection_result_sha256'] == sha(manifest['selection_result'])
          and t['selected_arm'] == 'R1'
          and t['selected_final_export_sha256'] == t['export_sha256']
          and t['selection_scoring_inputs_sha256'] == manifest['selection_scoring_inputs_sha256'])
    # second lock refused
    try:
        g.cmd_lock(mk_args(manifest=mp)); refused = False
    except SystemExit as e:
        refused = e.code == 2
    check('g2: second LOCK refused (needs UNOPENED)', refused)
    # LOCK with a selection-result arm that disagrees with manifest arm -> refuse
    os.makedirs(os.path.join(tmp, 'badlock'))
    bad = os.path.join(tmp, 'badlock')
    m2 = dict(manifest); m2['selection_result'] = write_selection_result(os.path.join(bad, 'sel.json'), arm='R1')
    # make selection pick CTRL by making CTRL better
    json.dump(dict(arms={'R1': dict(eligible=True, camper_hp=100, hard_hp=100, falls_per_round=0.1),
                         'CTRL': dict(eligible=True, camper_hp=120, hard_hp=120, falls_per_round=0.0)}),
              open(m2['selection_result'], 'w'))
    mp2 = os.path.join(bad, 'manifest.json'); json.dump(m2, open(mp2, 'w'))
    g.TASK = os.path.join(bad, 'final_task.json')
    try:
        g.cmd_lock(mk_args(manifest=mp2)); refused = False
    except SystemExit as e:
        refused = e.code == 2
    check('g2b: LOCK refuses manifest arm != SELECTION-derived arm', refused)
    g.TASK = task_file

    # ---- begin ----
    g.cmd_begin(mk_args(now='2026-12-20T08:00:00Z', run_dir=sb))
    t = json.load(open(task_file))
    check('g3: begin -> RUNNING with bound execution instance',
          t['state'] == 'RUNNING' and t.get('execution_instance', {}).get('run_dir') == sb)

    # ---- resume-check: completed entry recompute refused; foreign export refused ----
    req = os.path.join(sb, 'req.json')
    json.dump(dict(seed=232, swapped=False, side='b', panel='camper', opponent_identity='camper',
                   arm='R1', export=manifest['export']), open(req, 'w'))
    g.cmd_resume_check(mk_args(request=req))
    g.cmd_complete_entry(mk_args(key='camper|candidate|camper|232:b',
                                 result=gpaths[('camper', 'candidate')]))
    try:
        g.cmd_resume_check(mk_args(request=req)); refused = False
    except SystemExit as e:
        refused = e.code == 2
    check('g4: completed entry recompute refused', refused)
    json.dump(dict(seed=233, swapped=True, side='b', panel='camper', opponent_identity='camper',
                   arm='R1', export=manifest['baseline_export']), open(req, 'w'))
    try:
        g.cmd_resume_check(mk_args(request=req)); refused = False
    except SystemExit as e:
        refused = e.code == 2
    check('g5: foreign export resume refused (frozen identity)', refused)

    # ---- R4c-B identity/content refusals (T19/T22) ----
    skeleton = os.path.join(sb, 'skeleton.json')
    json.dump(dict(episodes=[dict(seed=s, swapped=b) for s in range(232, 264) for b in (False, True)]),
              open(skeleton, 'w'))
    try:
        g.cmd_complete_entry(mk_args(key='hard|candidate|house:hard|232:a', result=skeleton)); refused = False
    except SystemExit as e:
        refused = e.code == 2
    check('t19: skeleton record (seed/swapped only) refused', refused)
    # cross-panel substitution: a camper candidate record used for hard baseline
    camper_rec = os.path.join(sb, 'records', 'camper_candidate.json')
    try:
        g.cmd_complete_entry(mk_args(key='hard|baseline|house:hard|232:a', result=camper_rec)); refused = False
    except SystemExit as e:
        refused = e.code == 2
    check('t22: camper candidate record used for hard baseline refused', refused)

    # ---- complete all 320 ----
    complete_all_keys(g, gpaths, task_file)
    t = json.load(open(task_file))
    check('g6a: all 320 keys completed with real group records', len(set(t.get('completed', []))) == 320)

    # ---- T25/T23 refusals before PASS ----
    # T23: modify one result file after completion -> PASS refused
    gpath = gpaths[('camper', 'candidate')]
    orig = open(gpath, 'rb').read()
    open(gpath, 'wb').write(orig + b' ')
    try:
        g.cmd_set_terminal(mk_args(terminal='PASS', now='x')); refused = False
    except SystemExit as e:
        refused = e.code == 2
    check('t23: result file modified after completion -> PASS refused', refused)
    open(gpath, 'wb').write(orig)

    # ---- PASS derives through validate_final_evidence ----
    g.cmd_set_terminal(mk_args(terminal='PASS', now='2026-12-20T09:00:00Z'))
    t = json.load(open(task_file))
    check('g6: terminal PASS reached; terminal_based_on records the evidence',
          t['state'] == 'PASS' and t.get('terminal_based_on', {}).get('completed_unique') == 320
          and t.get('terminal_based_on', {}).get('gf_green') is True)
    try:
        g.cmd_begin(mk_args(now='x')); refused = False
    except SystemExit as e:
        refused = e.code == 2
    check('g7: begin outside RUNNING refused', refused)

    # ---- T24: G-F FAIL -> PASS refused (fresh sandbox) ----
    sb2 = os.path.join(tmp, 'sb2'); os.makedirs(sb2)
    g.TASK = os.path.join(sb2, 'final_task.json')
    exp = os.path.join(sb2, 'export_A'); base = os.path.join(sb2, 'baseline_B')
    open(exp, 'wb').write(b'c2'); open(base, 'wb').write(b'b2')
    opp_sha = {p: sha(os.path.join(sb, 'opp_' + p + '.bin')) for p in ('camper', 'hard', 'h2h')}
    # candidate WEAKER than baseline on camper -> G-F.camper.hp_noninferior FAIL
    bad_specs = {('camper', 'candidate'): (40, 5, 20, 8), ('camper', 'baseline'): (46, 5, 20, 10),
                 ('hard', 'candidate'): (52, 3, 20, 13), ('hard', 'baseline'): (46, 5, 20, 10),
                 ('h2h', 'candidate'): (40, 0, 0, 0)}
    paths2 = {}
    for (panel, role) in GROUPS:
        p = os.path.join(sb2, 'records', f'{panel}_{role}.json')
        os.makedirs(os.path.dirname(p), exist_ok=True)
        write_group_record(p, panel, role, CANON_OPPONENT[panel], sha(exp), sha(base),
                           opp_sha[panel], spec=bad_specs[(panel, role)])
        paths2[(panel, role)] = p
    sel2 = write_selection_result(os.path.join(sb2, 'selection_result.json'), arm='R1')
    runs2 = {'camper.cand': paths2[('camper', 'candidate')], 'camper.base': paths2[('camper', 'baseline')],
             'hard.cand': paths2[('hard', 'candidate')], 'hard.base': paths2[('hard', 'baseline')],
             'h2h.cand': paths2[('h2h', 'candidate')]}
    m2 = dict(arm='R1', export=exp, baseline_export=base, seed_range='232-263',
              rounds_per_panel=64, panels=['camper', 'hard', 'h2h'], final_run_dir=sb2,
              opponent_sha256=opp_sha, final_runs=runs2, selection_result=sel2,
              selection_scoring_inputs_sha256='x')
    mp2 = os.path.join(sb2, 'manifest.json'); json.dump(m2, open(mp2, 'w'))
    g.cmd_lock(mk_args(manifest=mp2))
    g.cmd_begin(mk_args(now='x', run_dir=sb2))
    complete_all_keys(g, paths2, g.TASK)
    try:
        g.cmd_set_terminal(mk_args(terminal='PASS', now='x')); refused = False
    except SystemExit as e:
        refused = e.code == 2
    check('t24: 320 complete but G-F FAIL -> PASS refused', refused)
    g.TASK = task_file

    # ---- T26: selection_result replaced after LOCK -> submit_allowed refuses ----
    t_saved = json.load(open(task_file))
    t_tampered = json.loads(json.dumps(t_saved))
    # simulate: task locked with old sel sha, admission carries new sel sha
    t_tampered['selection_result_sha256'] = 'deadbeef'
    # (covered in submit_allowed test below)

    # ---- submit gate positive/negative matrix ----
    from final_task_guard import REQUIRED_GATES
    from arm_admission import gf_verdicts
    gv_full = {name: dict(pass_=True) for name in REQUIRED_GATES}
    for name in REQUIRED_GATES:
        if name.endswith('.G5'):
            gv_full[name]['verdict'] = 'PASS'

    def mkpan(hp, fpr=0.3, rz=1, rounds=64, to_l=10, to_n=30):
        return dict(hp=hp, falls_per_round=fpr, red_zone_losses=rz, rounds=rounds,
                    timeout_losses=to_l, timeout_rounds=to_n, timeout_hp=(to_n - to_l),
                    keys=[f'K{r}:a' for r in range(rounds)], duplicate_keys=0,
                    anomalies=[], invariants=dict(counts_complete=True, hp_identity=True, hp_in_range=True))

    fp = dict(camper=mkpan(100), hard=mkpan(108), h2h=mkpan(64))
    bp = dict(camper=mkpan(100), hard=mkpan(108))
    rows = gf_verdicts(fp, bp)
    t = json.load(open(task_file))
    sel_obj = json.load(open(os.path.join(sb, 'selection_result.json')))
    sel_sha = sha(os.path.join(sb, 'selection_result.json'))
    full = dict(owner_auto_submit=True, r5_authorized=True, r5_bound=True,
                selected_arm='R1', arm_eligible=True,
                selected_export_sha256=t['export_sha256'], final_state='PASS',
                integrity_ok=True, gate_verdicts=gv_full,
                gf_source='rebuilt_from_locked_records', gf_rows=rows,
                selection_result=sel_obj, selection_result_sha256=sel_sha,
                derived_authorization_ok=True, derived_selected_arm='R1',
                derived_selected_export_sha256=t['export_sha256'],
                approved_candidate_set=['R1', 'CTRL'],
                authorization_anchor=dict(verified=True, round='R5', receipt_sha256='rcpt-1'),
                r5_receipt_sha256='rcpt-1')
    ok, why = g.submit_allowed(t, dict(full))
    check('s1: all-positive admission -> allowed', ok, why)

    def mutate(fn):
        d = json.loads(json.dumps(full)); fn(d)
        return g.submit_allowed(t, d)

    cases = [
        ('s2: owner_auto_submit False', lambda d: d.update(owner_auto_submit=False)),
        ('s3: r5_authorized False', lambda d: d.update(r5_authorized=False)),
        ('s4: no selected arm', lambda d: d.update(selected_arm=None)),
        ('s5: arm_eligible False', lambda d: d.update(arm_eligible=False)),
        ('s6: selected export sha wrong', lambda d: d.update(selected_export_sha256='deadbeef')),
        ('s7: admission final_state INVALID', lambda d: d.update(final_state='INVALID')),
        ('s8: gate G5 inconclusive', lambda d: d['gate_verdicts']['camper.G5'].update(pass_=None, inconclusive=True)),
        ('s9: gate provisional', lambda d: d['gate_verdicts']['camper.fixed_bar'].update(provisional=True)),
        ('s10: integrity False', lambda d: d.update(integrity_ok=False)),
        ('s11: missing gate_verdicts', lambda d: d.pop('gate_verdicts')),
        ('s12: "false" string rejected (strict)', lambda d: d.update(owner_auto_submit="false")),
        ('s13: 1 rejected (strict)', lambda d: d.update(r5_authorized=1)),
        ('s14: empty gate roster refused', lambda d: d.update(gate_verdicts={})),
        ('r4c-t26: selection_result sha changed after LOCK', lambda d: d.update(selection_result_sha256='other')),
        ('r4c-t20: selection_result missing', lambda d: d.pop('selection_result')),
        ('r4c-deriv: derived authorization missing', lambda d: d.update(derived_authorization_ok=False)),
        ('r4c-deriv: derived arm differs', lambda d: d.update(derived_selected_arm='CTRL')),
        ('r4c-deriv: derived export sha differs', lambda d: d.update(derived_selected_export_sha256='x')),
        ('r4c-t27: authorization anchor missing', lambda d: d.update(authorization_anchor={})),
        ('r4c-t27: anchor receipt differs from R5 receipt', lambda d: d.update(r5_receipt_sha256='rcpt-other')),
        ('r4c-cand: selected arm not in approved candidate set', lambda d: d.update(approved_candidate_set=['CTRL'])),
        ('r4c-sel: selection_result arms say selected not eligible',
         lambda d: d.update(selection_result=dict(arms={'R1': dict(eligible=False, camper_hp=120, hard_hp=120, falls_per_round=0.2),
                                                        'CTRL': dict(eligible=True, camper_hp=110, hard_hp=110, falls_per_round=0.3)}))),
    ]
    for name, fn in cases:
        ok, why = mutate(fn)
        check(f'{name} -> refused', not ok, why)

    # T15-style: forged SELECTION self-description re-derivation disagrees
    d = json.loads(json.dumps(full))
    d['selection_result'] = dict(arms={'R1': dict(eligible=True, camper_hp=90, hard_hp=90, falls_per_round=0.2),
                                       'CTRL': dict(eligible=True, camper_hp=120, hard_hp=120, falls_per_round=0.0)})
    ok, why = g.submit_allowed(t, d)
    check('r4c-sel: forged arms (CTRL better) -> re-derivation picks CTRL, refuse', not ok, why)

    # T23/T10: tampered locked export -> refused by mandatory recompute
    open(manifest['export'], 'wb').write(b'tampered')
    ok, why = g.submit_allowed(t, dict(full))
    check('s16: tampered locked export -> refused by mandatory recompute', not ok and 'recomputed' in why, why)
    open(manifest['export'], 'wb').write(b'cand-bytes')
    # baseline tampered
    open(manifest['baseline_export'], 'wb').write(b'tampered')
    ok, why = g.submit_allowed(t, dict(full))
    check('s16b: tampered locked baseline -> refused', not ok and 'baseline' in why, why)
    open(manifest['baseline_export'], 'wb').write(b'base-bytes')
    # final_run input tampered
    open(gpaths[('camper', 'candidate')], 'wb').write(b'{}')
    ok, why = g.submit_allowed(t, dict(full))
    check('s16c: tampered FINAL input -> refused', not ok, why)
    open(gpaths[('camper', 'candidate')], 'wb').write(open(gpaths[('camper', 'candidate')], 'rb').read() if False else b'') if False else None
    # restore via rewrite
    write_group_record(gpaths[('camper', 'candidate')], 'camper', 'candidate', 'camper',
                       t['export_sha256'], t['baseline_sha256'], t['manifest']['opponent_sha256']['camper'])
    # authoritative task state FAIL -> refuse even with admission PASS
    t2 = json.loads(json.dumps(t)); t2['state'] = 'FAIL'
    ok, why = g.submit_allowed(t2, json.loads(json.dumps(full)))
    check('r3d02: task FAIL + admission PASS -> refused', not ok)

    print()
    if FAILURES:
        print('GUARD SUITE FAILED:', FAILURES); sys.exit(1)
    json.dump(dict(suite=__file__, total=len(RESULTS), passed=sum(r['ok'] for r in RESULTS),
                   failed=len(FAILURES), cases=RESULTS),
              open(__file__.replace('test_', 'results_').replace('.py', '.json'), 'w'), indent=1)
    print('all guard controls pass')


if __name__ == '__main__':
    main()
