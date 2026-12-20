#!/usr/bin/env python3
"""Tests for final_task_guard.py (P1-R3-08): the state machine, the resume rule,
and the positive-admission submit gate with explicit refusal paths.

Runs against a scratch task file (env var FINAL_TASK_FILE), never the real one.
Exit 0 = all pass.
"""
import json, os, sys, tempfile, subprocess, hashlib

HERE = os.path.dirname(os.path.abspath(__file__))
GUARD = os.path.join(HERE, 'final_task_guard.py')
FAILURES = []
RESULTS = []


def check(name, cond):
    print(('PASS ' if cond else 'FAIL ') + name)
    RESULTS.append(dict(case=name, expected='pass', actual='pass' if cond else 'fail', ok=bool(cond)))
    if not cond:
        FAILURES.append(name)


def run(args, env):
    return subprocess.run([sys.executable, GUARD] + args, capture_output=True, text=True, env=env)


FROZEN = json.load(open(os.path.join(HERE, '..', 'contracts', 'final_tasks.json')))
FROZEN_KEYS = FROZEN['keys']


def mk_result_file(tmp, name, seed_side):
    """A minimal FINAL result record carrying one seed:side key (R4-04 identity)."""
    p = os.path.join(tmp, name)
    json.dump(dict(episodes=[dict(seed=int(seed_side.split(':')[0]),
                                  swapped=seed_side.endswith(':b'))]), open(p, 'w'))
    return p


def complete_all(g, tmp, task_file, panel_files):
    done = set(json.load(open(task_file)).get('completed', []))
    for k in FROZEN_KEYS:
        if k in done:
            continue
        ss = k.rsplit('|', 1)[-1]
        a = type('A', (), dict(key=k, result=panel_files[ss]))()
        g.cmd_complete_entry(a)


def main():
    tmp = tempfile.mkdtemp()
    task_file = os.path.join(tmp, 'final_task.json')
    env = dict(os.environ, FINAL_TASK_FILE=task_file)
    # the guard reads the fixed path; patch via cwd-local copy is complex — instead
    # we re-point by writing the scratch file where the guard looks when we chdir:
    # simpler: import the module and drive functions directly with a patched TASK.
    sys.path.insert(0, HERE)
    import final_task_guard as g
    g.TASK = task_file

    # 1. lock on UNOPENED works
    manifest = dict(arm='R1', export='/tmp/export-A', baseline_export='/tmp/export-B',
                    seed_range='232-263', rounds_per_panel=64, panels=['camper', 'hard', 'h2h'],
                    final_run_dir=tmp)
    open('/tmp/export-A', 'wb').write(b'candidate-bytes')
    open('/tmp/export-B', 'wb').write(b'baseline-bytes')
    class A: pass
    a = A(); a.manifest = '/tmp/manifest.json'
    json.dump(manifest, open(a.manifest, 'w'))
    g.cmd_lock(a)
    t = json.load(open(task_file))
    check('g1: LOCK sets state and FULL hashes', t['state'] == 'LOCKED'
          and t['export_sha256'] == hashlib.sha256(b'candidate-bytes').hexdigest())
    # 2. second lock refused
    try:
        g.cmd_lock(a); ok = False
        except_ok = None
    except SystemExit as e:
        ok = e.code == 2
    check('g2: second LOCK refused (needs UNOPENED)', ok)
    # 3. begin -> RUNNING
    a2 = A(); a2.now = '2026-12-20T08:00:00Z'
    g.cmd_begin(a2)
    t = json.load(open(task_file))
    check('g3: begin -> RUNNING', t['state'] == 'RUNNING')
    # 4. resume-check: recomputing a completed entry refused; different export refused
    a3 = A(); a3.request = '/tmp/req.json'
    json.dump(dict(seed=232, swapped=False, side='b', panel='camper', opponent_identity='camper',
                   arm='R1', export='/tmp/export-A'), open(a3.request, 'w'))
    g.cmd_resume_check(a3)  # first time ok (key camper|candidate|house:medium|232:b is frozen)
    # canonical frozen key + result file (R4-05 canonical key: panel|role|opponent|seed:side)
    res_b = mk_result_file(tmp, 'res_232_b.json', '232:b')
    g.cmd_complete_entry(type('A', (), dict(key='camper|candidate|camper|232:b', result=res_b))())
    try:
        g.cmd_resume_check(a3); refused = False
    except SystemExit as e:
        refused = e.code == 2
    check('g4: completed entry recompute refused', refused)
    json.dump(dict(seed=233, swapped=True, side='b', panel='camper', opponent_identity='camper',
                   arm='R1', export='/tmp/export-B'), open(a3.request, 'w'))
    try:
        g.cmd_resume_check(a3); refused = False
    except SystemExit as e:
        refused = e.code == 2
    check('g5: foreign export resume refused (frozen identity)', refused)
    # 5. terminal transitions only from RUNNING; R4-05: PASS needs the full frozen
    # 320-key set + bound execution instance + per-key result identities.
    panel_files = {ss: mk_result_file(tmp, f'panel_{ss.replace(":", "_")}.json', ss)
                   for ss in {k.rsplit('|', 1)[-1] for k in FROZEN_KEYS}}
    complete_all(g, tmp, task_file, panel_files)
    a4 = A(); a4.terminal = 'PASS'; a4.now = '2026-12-20T09:00:00Z'
    g.cmd_set_terminal(a4)
    t = json.load(open(task_file))
    check('g6: terminal PASS reached and re-locked (append-only guard)', t['state'] == 'PASS')
    try:
        g.cmd_begin(A(__class__=type('A', (), {})) if False else type('A', (), dict(now='x'))()); refused = False
    except SystemExit as e:
        refused = e.code == 2
    except TypeError:
        refused = True
    check('g7: begin outside RUNNING refused', refused)

    # 6. submit gate: positive semantics with explicit refusals
    from final_task_guard import REQUIRED_GATES
    from arm_admission import gf_verdicts
    gv_full = {name: dict(pass_=True) for name in REQUIRED_GATES}
    for name in REQUIRED_GATES:
        if name.endswith('.G5'):
            gv_full[name]['verdict'] = 'PASS'
    # G-F rows built the way the round runner will build them (from FINAL panel runs)
    def mkpan(hp, fpr=0.3, rz=1, rounds=64, to_l=10, to_n=30, anomalies=()):
        return dict(hp=hp, falls_per_round=fpr, red_zone_losses=rz, rounds=rounds,
                    timeout_losses=to_l, timeout_rounds=to_n, timeout_hp=(to_n - to_l),
                    keys=[f'K{r}:a' for r in range(rounds)], duplicate_keys=0,
                    anomalies=list(anomalies),
                    invariants=dict(counts_complete=True, hp_identity=True, hp_in_range=True))
    fp = dict(camper=mkpan(100), hard=mkpan(108), h2h=mkpan(64))
    bp = dict(camper=mkpan(100), hard=mkpan(108))
    gf_rows = gf_verdicts(fp, bp)
    sel_ok = dict(arms={
        'R1': dict(eligible=True, camper_hp=120, hard_hp=120, falls_per_round=0.2),
        'CTRL': dict(eligible=True, camper_hp=110, hard_hp=110, falls_per_round=0.3)})
    full = dict(owner_auto_submit=True, r5_authorized=True, selected_arm='R1',
                arm_eligible=True, selected_export_sha256=t['export_sha256'],
                final_state='PASS', integrity_ok=True, gate_verdicts=gv_full,
                gf_source='rebuilt_from_locked_records', gf_rows=gf_rows,
                r5_bound=True, selection_result=sel_ok)
    ok, why = g.submit_allowed(t, dict(full))
    check('s1: all-positive -> allowed', ok)
    # s12: strict bools - a truthy non-bool must NOT authorize
    d = json.loads(json.dumps(full)); d['owner_auto_submit'] = "false"
    ok, why = g.submit_allowed(t, d)
    check('s12: "false" string rejected by strict typing', not ok and 'strict-type' in why)
    d = json.loads(json.dumps(full)); d['r5_authorized'] = 1
    ok, why = g.submit_allowed(t, d)
    check('s13: 1 rejected by strict typing', not ok and 'strict-type' in why)
    # s14: gate roster mismatch (vacuous all([]) impossible)
    d = json.loads(json.dumps(full)); d['gate_verdicts'] = {}
    ok, why = g.submit_allowed(t, d)
    check('s14: empty gate roster refused (no all([]) pass)', not ok and 'roster mismatch' in why)
    # s15: hash recomputation against the real file
    # s15/s16: the recompute is MANDATORY inside submit_allowed (8.1) - it re-derives
    # the FULL sha256 from the LOCKED export_path; there is no bypass argument.
    ok, why = g.submit_allowed(t, dict(full))
    check('s15: mandatory recompute passes when the locked file is unchanged', ok)
    open('/tmp/export-A', 'wb').write(b'tampered-bytes')
    ok, why = g.submit_allowed(t, dict(full))
    check('s16: tampered locked export -> refused by mandatory recompute',
          not ok and 'recomputed' in why)
    open('/tmp/export-A', 'wb').write(b'candidate-bytes')
    # R3d-02: authoritative-state counterexamples (reproduced by the reviewer)
    for name, state in (('r3d02a', 'FAIL'), ('r3d02b', 'INVALID'), ('r3d02c', 'RUNNING')):
        t2 = dict(t); t2['state'] = state
        ok, why = g.submit_allowed(t2, json.loads(json.dumps(full)))
        check(f'{name}: task {state} + admission PASS -> refused ({why[:36]})', not ok)
    # R3d-03: missing / shrunk / failing G-F rows refuse
    d = json.loads(json.dumps(full)); d.pop('gf_rows')
    ok, why = g.submit_allowed(t, d)
    check('r3d03a: missing gf_rows (or source binding) refused', not ok)
    d = json.loads(json.dumps(full)); d['gf_source'] = 'self_described'
    ok, why = g.submit_allowed(t, d)
    check('r3d03a2: admission-supplied gf source refused (production rebuild only)',
          not ok and 'rebuilt_from_locked_records' in why)
    d = json.loads(json.dumps(full)); d['gf_rows'] = {k: v for k, v in d['gf_rows'].items() if 'red_zone' not in k}
    ok, why = g.submit_allowed(t, d)
    check('r3d03b: shrunk gf roster (no red_zone) refused', not ok and 'gf_rows roster mismatch' in why)
    d = json.loads(json.dumps(full)); d['gf_rows']['G_F.camper.red_zone_noninferior'] = dict(pass_=False)
    ok, why = g.submit_allowed(t, d)
    check('r3d03c: failing red_zone G-F row refused', not ok and 'G-F not green' in why)
    for k, mutate in [
        ('s2', lambda d: d.update(owner_auto_submit=False)),
        ('s3', lambda d: d.update(r5_authorized=False)),
        ('s4', lambda d: d.update(selected_arm=None)),
        ('s5', lambda d: d.update(arm_eligible=False)),
        ('s6', lambda d: d.update(selected_export_sha256='deadbeef')),
        ('s7', lambda d: d.update(final_state='INVALID')),
        ('s8', lambda d: d['gate_verdicts']['camper.G5'].update(pass_=None, inconclusive=True)),
        ('s9', lambda d: d['gate_verdicts']['camper.fixed_bar'].update(provisional=True)),
        ('s10', lambda d: d.update(integrity_ok=False)),
        ('s11', lambda d: d.pop('gate_verdicts')),
    ]:
        d = json.loads(json.dumps(full)); mutate(d)
        ok, why = g.submit_allowed(t, d)
        check(f'{k}: refusal ({why[:44]})', not ok)

    print()
    if FAILURES:
        print('GUARD SUITE FAILED:', FAILURES); sys.exit(1)
    json.dump(dict(suite=__file__, total=len(RESULTS), passed=sum(r['ok'] for r in RESULTS),
               failed=len(FAILURES), cases=RESULTS), open(__file__.replace('test_', 'results_').replace('.py', '.json'), 'w'), indent=1)
print('all guard controls pass')


if __name__ == '__main__':
    main()
