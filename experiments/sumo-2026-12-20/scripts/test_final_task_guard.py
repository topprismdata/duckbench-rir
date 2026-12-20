#!/usr/bin/env python3
"""Tests for final_task_guard.py (R4d contract): state machine, resume rule,
FINAL lifecycle (static inputs at LOCK, results registered after LOCK), strict
identity hashes, SELECTION scoring-input identity, G-F recompute at PASS, and the
submit gate's refusal paths. Scratch task file; never the real one. Exit 0 = pass.

R4d lifecycle contract:
  LOCK      freezes STATIC inputs only (exports, opponent sha, seed roster,
            SELECTION result + scoring-input identity, planned output paths)
  BEGIN     binds execution instance
  complete-entry  requires the result at its planned output path, real content,
            task identity == locked identities (strict sha256 presence+format)
  terminal PASS  derived via validate_final_evidence: 320 closure + registered
            result bytes + G-F recompute green
  submit_allowed  + locked SELECTION identities + derived authorization +
            authorization anchor + shared validation
"""
import json, os, sys, tempfile, hashlib

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
FAILURES = []
RESULTS = []

from r4c_fixture import (write_group_record, write_selection_result,
                         write_selection_inputs_manifest, write_receipt_and_anchor,
                         write_opponents_frozen_contract,
                         mk_episodes, CANON_OPPONENT, GROUPS, RUN_KEYS, PLANNED_NAMES,
                         key_to_group, hh, SPECS)
import selection_derive


def check(name, cond, detail=''):
    print(('PASS ' if cond else 'FAIL ') + name + (('  | ' + detail) if detail else ''))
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


def complete_all_keys(g, group_paths, task_path=None):
    done = set(json.load(open(task_path)).get('completed', [])) if task_path else set()
    for k in FROZEN_KEYS:
        if k in done:
            continue
        g.cmd_complete_entry(mk_args(key=k, result=group_paths[key_to_group(k)]))


def build_static_inputs(tmp, sb, bad_gf=False):
    """Create ONLY the static inputs (exports, baseline, opponents, selection inputs,
    selection_result) and the manifest with PLANNED output paths that do NOT exist."""
    os.makedirs(sb, exist_ok=True)
    os.makedirs(os.path.join(sb, 'contracts'), exist_ok=True)
    import selection_fixture as _sf
    import selection_derive as _sd
    exp = os.path.join(sb, 'export_A')
    open(exp, 'wb').write(b'cand-bytes')
    # R4f: the approved baseline is the ba60 export DIRECTORY; FINAL baseline_export
    # and the h2h opponent resolve to it (same canonical identity).
    base = _sf.write_ba60_export(os.path.join(sb, 'ba60'))
    opp = {p: os.path.join(sb, f'opp_{p}.bin') for p in ('camper', 'hard')}
    for p, path in opp.items():
        open(path, 'wb').write(b'opp-' + p.encode())
    opp['h2h'] = base
    exp_sha = hh(exp)
    base_sha = _sd.baseline_identity(base)
    opp_sha = {p: (_sd.canonical_opponent_identity(path) if os.path.isdir(path) else hh(path))
               for p, path in opp.items()}
    sel = write_selection_result(os.path.join(sb, 'selection_result.json'), arm='R1')
    sinp_path, sel_inputs_sha = write_selection_inputs_manifest(
        os.path.join(sb, 'selection_inputs_manifest.json'), sb, exp_sha, base_sha, arm='R1',
        opp_paths=opp)
    # R4e: sandbox frozen opponent identity contract (matches opp_* files above)
    opp_frozen = write_opponents_frozen_contract(os.path.join(sb, 'opponents_frozen.json'), opp)
    outdir = os.path.join(sb, 'final_outputs'); os.makedirs(outdir)
    planned = {rk: os.path.join(outdir, rk.replace('.', '_') + '.json') for rk in PLANNED_NAMES}
    manifest = dict(arm='R1', export=exp, baseline_export=base, seed_range='232-263',
                    rounds_per_panel=64, panels=['camper', 'hard', 'h2h'], final_run_dir=outdir,
                    opponent_sha256=opp_sha, opponent_paths=opp,
                    selection_result=sel, selection_inputs_manifest=sinp_path,
                    selection_scoring_inputs_sha256=sel_inputs_sha,
                    planned_final_outputs=planned)
    mp = os.path.join(sb, 'manifest.json')
    json.dump(manifest, open(mp, 'w'))
    return dict(manifest=manifest, mp=mp, exp=exp, base=base, exp_sha=exp_sha, base_sha=base_sha,
                opp_sha=opp_sha, opp_paths=opp, sel=sel, sinp=sinp_path,
                sel_inputs_sha=sel_inputs_sha, planned=planned, outdir=outdir,
                bad_gf=bad_gf)


def write_outputs(si):
    """After LOCK/BEGIN: the mock FINAL simulator produces the five output records."""
    paths = {}
    for (panel, role) in GROUPS:
        p = si['planned'][RUN_KEYS[(panel, role)]]
        spec = SPECS[(panel, role)]
        if si.get('bad_gf') and (panel, role) == ('camper', 'candidate'):
            spec = (40, 5, 20, 8)
        write_group_record(p, panel, role, CANON_OPPONENT[panel], si['exp_sha'], si['base_sha'],
                           si['opp_sha'][panel], spec=spec)
        paths[(panel, role)] = p
    return paths


def main():
    tmp = tempfile.mkdtemp()
    sb = os.path.join(tmp, 'sb'); os.makedirs(sb)
    task_file = os.path.join(sb, 'final_task.json')
    sys.path.insert(0, HERE)
    import final_task_guard as g
    g.TASK = task_file
    g.TASKS_FROZEN = os.path.join(HERE, '..', 'contracts', 'final_tasks.json')
    g.GATE_CONTRACT = os.path.join(HERE, '..', 'contracts', 'gate_contract.json')
    g.OPPONENTS_FROZEN = os.path.join(tmp, 'opponents_frozen_contract.json')

    si = build_static_inputs(tmp, sb)
    # one shared frozen contract for all synthetic sandboxes (same opp_* bytes)
    write_opponents_frozen_contract(g.OPPONENTS_FROZEN, si['opp_paths'])

    # ---- T30b: pre-LOCK FINAL results present -> LOCK refuses ----
    si_pre = build_static_inputs(tmp, os.path.join(tmp, 'pre'))
    write_group_record(si_pre['planned']['camper.cand'], 'camper', 'candidate', 'camper',
                       si_pre['exp_sha'], si_pre['base_sha'], si_pre['opp_sha']['camper'])
    sb_pre = os.path.join(tmp, 'pre')
    g.TASK = os.path.join(sb_pre, 'final_task.json')
    try:
        g.cmd_lock(mk_args(manifest=si_pre['mp'])); refused = False
    except SystemExit as e:
        refused = e.code == 2
    check('T30b: FINAL output already exists before LOCK -> LOCK refused (no silent reuse)', refused)

    # ---- T29a: opponent_sha256 map missing -> LOCK refused ----
    sb29 = os.path.join(tmp, 't29'); os.makedirs(sb29)
    si29 = build_static_inputs(tmp, sb29)
    si29['manifest'].pop('opponent_sha256')
    json.dump(si29['manifest'], open(si29['mp'], 'w'))
    g.TASK = os.path.join(sb29, 'final_task.json')
    try:
        g.cmd_lock(mk_args(manifest=si29['mp'])); refused = False
    except SystemExit as e:
        refused = e.code == 2
    check('T29a: manifest without opponent_sha256 -> LOCK refused', refused)
    # T29b: opponent_sha256 = non-hash string -> LOCK refused
    si29['manifest']['opponent_sha256'] = {'camper': '', 'hard': '', 'h2h': ''}
    json.dump(si29['manifest'], open(si29['mp'], 'w'))
    try:
        g.cmd_lock(mk_args(manifest=si29['mp'])); refused = False
    except SystemExit as e:
        refused = e.code == 2
    check('T29b: empty/non-hash opponent_sha256 -> LOCK refused', refused)

    # ---- T30c / T31a: tampered static inputs at LOCK ----
    g.TASK = task_file
    # ---- LOCK (with five outputs NOT existing) ----
    g.cmd_lock(mk_args(manifest=si['mp']))
    t = json.load(open(task_file))
    check('t30a-lock: LOCK succeeds with the 5 FINAL outputs absent; static inputs frozen',
          t['state'] == 'LOCKED'
          and all(not os.path.exists(p) for p in si['planned'].values())
          and t['locked_static_inputs_sha256']['export_sha256'] == si['exp_sha']
          and t['locked_static_inputs_sha256']['baseline_sha256'] == si['base_sha']
          and t['selected_final_export_sha256'] == si['exp_sha']
          and t['selection_scoring_inputs_sha256'] == si['sel_inputs_sha'])
    # second lock refused
    try:
        g.cmd_lock(mk_args(manifest=si['mp'])); refused = False
    except SystemExit as e:
        refused = e.code == 2
    check('g2: second LOCK refused', refused)

    # LOCK with a fictional selection_scoring_inputs_sha256 -> refused (T31a)
    sb31 = os.path.join(tmp, 't31'); os.makedirs(sb31)
    si31 = build_static_inputs(tmp, sb31)
    si31['manifest']['selection_scoring_inputs_sha256'] = '0' * 64
    json.dump(si31['manifest'], open(si31['mp'], 'w'))
    g.TASK = os.path.join(sb31, 'final_task.json')
    try:
        g.cmd_lock(mk_args(manifest=si31['mp'])); refused = False
    except SystemExit as e:
        refused = e.code == 2
    check('T31a: fictional selection_scoring_inputs_sha256 -> LOCK refused', refused)
    # T31b: winning final export in SELECTION inputs != manifest export -> LOCK refused
    sb31b = os.path.join(tmp, 't31b'); os.makedirs(sb31b)
    si31b = build_static_inputs(tmp, sb31b)
    # overwrite the R1.final_export selection input with different bytes
    man = json.load(open(si31b['sinp']))
    for it in man['inputs']:
        if it['role'] == 'R1.final_export':
            open(it['path'], 'wb').write(b'DIFFERENT-EXPORT')
            it['sha256'] = hh(it['path'])
    json.dump(man, open(si31b['sinp'], 'w'))
    json.dump(si31b['manifest'], open(si31b['mp'], 'w'))
    g.TASK = os.path.join(sb31b, 'final_task.json')
    try:
        g.cmd_lock(mk_args(manifest=si31b['mp'])); refused = False
    except SystemExit as e:
        refused = e.code == 2
    check('T31b: winning final export in SELECTION inputs != manifest export -> LOCK refused', refused)
    g.TASK = task_file

    # ---- begin ----
    g.cmd_begin(mk_args(now='2026-12-20T08:00:00Z', run_dir=si['outdir']))
    t = json.load(open(task_file))
    check('g3: begin -> RUNNING with bound execution instance',
          t['state'] == 'RUNNING' and t.get('execution_instance', {}).get('run_dir') == si['outdir'])

    # ---- outputs appear AFTER LOCK/BEGIN (the real order) ----
    gpaths = write_outputs(si)

    # ---- T29c: opponent asset mismatch (result identity opponent sha wrong) ----
    # a result record whose opponent_sha256 != locked -> complete-entry refused
    for (panel, role) in GROUPS:
        p = gpaths[(panel, role)]
        d = json.load(open(p))
        d['task_identity']['opponent_sha256'] = 'f' * 64
        tp = os.path.join(tmp, 'bad_opp.json'); json.dump(d, open(tp, 'w'))
        try:
            g.cmd_complete_entry(mk_args(key=f'{panel}|{role}|{CANON_OPPONENT[panel]}|232:a', result=tp))
            refused = False
        except SystemExit as e:
            refused = e.code == 2
        check(f'T29c: opponent sha mismatch ({panel}/{role}) -> complete-entry refused', refused)
        break  # one group suffices; the check is the same for all

    # T19 skeleton refused, T22 cross-panel refused
    skel = os.path.join(tmp, 'skeleton.json')
    json.dump(dict(episodes=[dict(seed=s, swapped=b) for s in range(232, 264) for b in (False, True)]),
              open(skel, 'w'))
    try:
        g.cmd_complete_entry(mk_args(key='camper|candidate|camper|232:a', result=skel)); refused = False
    except SystemExit as e:
        refused = e.code == 2
    check('t19: skeleton record refused', refused)
    camper_p = gpaths[('camper', 'candidate')]
    try:
        g.cmd_complete_entry(mk_args(key='hard|baseline|house:hard|232:a', result=camper_p)); refused = False
    except SystemExit as e:
        refused = e.code == 2
    check('t22: cross-panel record refused', refused)

    # ---- resume-check: completed entry recompute refused; foreign export refused ----
    req = os.path.join(sb, 'req.json')
    json.dump(dict(seed=232, swapped=False, side='b', panel='camper', opponent_identity='camper',
                   arm='R1', export=si['exp']), open(req, 'w'))
    g.cmd_resume_check(mk_args(request=req))
    g.cmd_complete_entry(mk_args(key='camper|candidate|camper|232:b',
                                 result=gpaths[('camper', 'candidate')]))
    try:
        g.cmd_resume_check(mk_args(request=req)); refused = False
    except SystemExit as e:
        refused = e.code == 2
    check('g4: completed entry recompute refused', refused)
    json.dump(dict(seed=233, swapped=True, side='b', panel='camper', opponent_identity='camper',
                   arm='R1', export=si['base']), open(req, 'w'))
    try:
        g.cmd_resume_check(mk_args(request=req)); refused = False
    except SystemExit as e:
        refused = e.code == 2
    check('g5: foreign export resume refused', refused)

    # ---- complete all 320 ----
    complete_all_keys(g, gpaths, task_file)
    t = json.load(open(task_file))
    check('g6a: all 320 keys completed with real group records', len(set(t.get('completed', []))) == 320)

    # T30c: replace one FINAL result after completion -> PASS refused
    gp = gpaths[('camper', 'candidate')]
    orig = open(gp, 'rb').read()
    open(gp, 'wb').write(orig + b' ')
    try:
        g.cmd_set_terminal(mk_args(terminal='PASS', now='x')); refused = False
    except SystemExit as e:
        refused = e.code == 2
    check('T30c: result replaced after registration -> PASS refused', refused)
    open(gp, 'wb').write(orig)

    # ---- PASS derives through validate_final_evidence ----
    g.cmd_set_terminal(mk_args(terminal='PASS', now='2026-12-20T09:00:00Z'))
    t = json.load(open(task_file))
    check('t30a-pass: terminal PASS derived (320 closure + registered bytes + G-F green)',
          t['state'] == 'PASS' and t.get('terminal_based_on', {}).get('completed_unique') == 320
          and t.get('terminal_based_on', {}).get('gf_green') is True)

    # T31c: selection scoring inputs replaced after LOCK -> submit gate refuses
    # (covered in submit matrix below)
    # T24: G-F FAIL -> PASS refused
    sb2 = os.path.join(tmp, 'badgf'); os.makedirs(sb2)
    si2 = build_static_inputs(tmp, sb2, bad_gf=True)
    g.TASK = os.path.join(sb2, 'final_task.json')
    g.cmd_lock(mk_args(manifest=si2['mp']))
    g.cmd_begin(mk_args(now='x', run_dir=si2['outdir']))
    gpaths2 = write_outputs(si2)
    complete_all_keys(g, gpaths2, g.TASK)
    try:
        g.cmd_set_terminal(mk_args(terminal='PASS', now='x')); refused = False
    except SystemExit as e:
        refused = e.code == 2
    check('t24: 320 complete but G-F FAIL -> PASS refused', refused)
    g.TASK = task_file

    # ---- submit gate matrix ----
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
    sel_obj = json.load(open(si['sel']))
    sel_sha = hh(si['sel'])
    full = dict(owner_auto_submit=True, r5_authorized=True, r5_bound=True,
                selected_arm='R1', arm_eligible=True,
                selected_export_sha256=t['export_sha256'], final_state='PASS',
                integrity_ok=True, gate_verdicts=gv_full,
                gf_source='rebuilt_from_locked_records', gf_rows=rows,
                selection_result=sel_obj, selection_result_sha256=sel_sha,
                selection_scoring_inputs_sha256=si['sel_inputs_sha'],
                selected_final_export_from_selection=si['exp_sha'],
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
        ('s12: "false" string rejected', lambda d: d.update(owner_auto_submit="false")),
        ('s13: 1 rejected', lambda d: d.update(r5_authorized=1)),
        ('s14: empty gate roster refused', lambda d: d.update(gate_verdicts={})),
        ('t26: selection_result sha changed after LOCK', lambda d: d.update(selection_result_sha256='other')),
        ('t20: selection_result missing', lambda d: d.pop('selection_result')),
        ('t31c: selection scoring inputs changed after LOCK',
         lambda d: d.update(selection_scoring_inputs_sha256='0' * 64)),
        ('t31b: selected final export from selection differs',
         lambda d: d.update(selected_final_export_from_selection='0' * 64)),
        ('deriv: derived authorization missing', lambda d: d.update(derived_authorization_ok=False)),
        ('deriv: derived arm differs', lambda d: d.update(derived_selected_arm='CTRL')),
        ('t27: authorization anchor missing', lambda d: d.update(authorization_anchor={})),
        ('cand: selected arm not in approved candidate set', lambda d: d.update(approved_candidate_set=['CTRL'])),
    ]
    for name, fn in cases:
        ok, why = mutate(fn)
        check(f'{name} -> refused', not ok, why)

    # tampered locked export / baseline
    open(si['exp'], 'wb').write(b'tampered')
    ok, why = g.submit_allowed(t, dict(full))
    check('s16: tampered locked export -> refused', not ok and 'recomputed' in why, why)
    open(si['exp'], 'wb').write(b'cand-bytes')
    # s16b: tampered locked baseline (export dir member swapped) -> refused
    member = os.path.join(si['base'], 'policy.mlp.bin')
    orig_member = open(member, 'rb').read()
    open(member, 'wb').write(b'tampered')
    ok, why = g.submit_allowed(t, dict(full))
    check('s16b: tampered locked baseline -> refused', not ok and 'baseline' in why, why)
    open(member, 'wb').write(orig_member)
    # authoritative task state FAIL -> refuse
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
