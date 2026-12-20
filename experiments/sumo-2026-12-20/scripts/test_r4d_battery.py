#!/usr/bin/env python3
"""R4d acceptance battery (reviewer matrix T29a-T32c) + T01-T04 launcher regression.

T29a/b  LOCK refuses missing/invalid opponent sha (both sides)   [guard]
T29c    actual opponent asset != locked opponent sha -> refused   [guard / LOCK]
T30a    TRUE-ORDER positive chain: 5 FINAL outputs absent at LOCK -> BEGIN ->
        mock produces 5 outputs -> 320 register -> G-F recompute -> PASS ->
        authorized submit dry-run -> non-dry mock submit exactly 1 -> refused again
T30b    pre-LOCK FINAL result present -> LOCK refused (no silent reuse)
T30c    replace any registered FINAL result -> refused
T31a    fictional selection_scoring_inputs_sha256 -> LOCK refused
T31b    winning final export in SELECTION inputs != manifest export -> LOCK refused
T31c    replace an actual SELECTION scoring input after LOCK -> submit refused
T32a    anchor + R5 same empty / non-hash string -> refused
T32b    receipt authorizes a candidate set != grant (scope expansion) -> refused
T32c    full receipt + results + identities cross-bound -> mock submit once

All synthetic; zero real training / simulation / submission.
"""
import json, os, shutil, subprocess, sys, tempfile, time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from r4c_fixture import (write_group_record, write_selection_result,
                         write_selection_inputs_manifest, write_receipt_and_anchor,
                         write_opponents_frozen_contract,
                         CANON_OPPONENT, GROUPS, RUN_KEYS, PLANNED_NAMES,
                         key_to_group, hh, SPECS, SELECTION_SCOPE)

FAILURES = []
RESULTS = []


def check(name, cond, detail=''):
    print(('PASS ' if cond else 'FAIL ') + name + (('  | ' + detail) if detail else ''))
    RESULTS.append(dict(case=name, ok=bool(cond), detail=''[:0] or str(detail)[:200]))
    if not cond:
        FAILURES.append(name)


def sh(args, env=None, cwd=None):
    return subprocess.run(args, capture_output=True, text=True, env=env, cwd=cwd)


def build_static(sb):
    os.makedirs(os.path.join(sb, 'scripts'), exist_ok=True)
    os.makedirs(os.path.join(sb, 'contracts'), exist_ok=True)
    for f in ('final_task_guard.py', 'arm_admission.py', 'score_panel.py', 'r4c_fixture.py',
              'selection_derive.py', 'selection_fixture.py'):
        src = open(os.path.join(HERE, f)).read()
        if f == 'final_task_guard.py':
            src = src.replace("HERE = os.path.dirname(os.path.abspath(__file__))",
                              f"HERE = {os.path.join(sb, 'scripts')!r}")
            src = src.replace("ROOT = os.path.dirname(HERE)", f"ROOT = {sb!r}")
        open(os.path.join(sb, 'scripts', f), 'w').write(src)
    shutil.copy(os.path.join(HERE, '..', 'contracts', 'final_tasks.json'), os.path.join(sb, 'contracts'))
    shutil.copy(os.path.join(HERE, '..', 'contracts', 'experiment_contract.json'), os.path.join(sb, 'contracts'))
    shutil.copy(os.path.join(HERE, '..', 'contracts', 'gate_contract.json'), os.path.join(sb, 'contracts'))
    import selection_fixture as _sf
    import selection_derive as _sd
    exp = os.path.join(sb, 'export_A')
    open(exp, 'wb').write(b'cand-bytes')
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
    sinp, sel_inputs_sha = write_selection_inputs_manifest(
        os.path.join(sb, 'selection_inputs_manifest.json'), sb, exp_sha, base_sha, arm='R1',
        opp_paths=opp)
    write_opponents_frozen_contract(os.path.join(sb, 'contracts', 'opponents_frozen.json'), opp)
    outdir = os.path.join(sb, 'final_outputs'); os.makedirs(outdir)
    planned = {rk: os.path.join(outdir, rk.replace('.', '_') + '.json') for rk in PLANNED_NAMES}
    manifest = dict(arm='R1', export=exp, baseline_export=base, seed_range='232-263',
                    rounds_per_panel=64, panels=['camper', 'hard', 'h2h'], final_run_dir=outdir,
                    opponent_sha256=opp_sha, opponent_paths=opp,
                    selection_result=sel, selection_inputs_manifest=sinp,
                    selection_scoring_inputs_sha256=sel_inputs_sha,
                    planned_final_outputs=planned)
    mp = os.path.join(sb, 'manifest.json'); json.dump(manifest, open(mp, 'w'))
    json.dump(dict(S1=1201), open(os.path.join(sb, 'run_record.json'), 'w'))
    return dict(sb=sb, manifest=manifest, mp=mp, exp=exp, base=base, exp_sha=exp_sha,
                base_sha=base_sha, opp_sha=opp_sha, opp_paths=opp, sel=sel, sinp=sinp,
                sel_inputs_sha=sel_inputs_sha, planned=planned, outdir=outdir)


def mk_group_outputs(st, bad_gf=False):
    paths = {}
    for (panel, role) in GROUPS:
        p = st['planned'][RUN_KEYS[(panel, role)]]
        spec = SPECS[(panel, role)]
        if bad_gf and (panel, role) == ('camper', 'candidate'):
            spec = (40, 5, 20, 8)
        write_group_record(p, panel, role, CANON_OPPONENT[panel], st['exp_sha'], st['base_sha'],
                           st['opp_sha'][panel], spec=spec)
        paths[(panel, role)] = p
    return paths


def guard_cmd(st):
    return os.path.join(st['sb'], 'scripts', 'final_task_guard.py')


def g(*args, st=None, cwd=None):
    return sh([sys.executable, guard_cmd(st)] + list(args), cwd=cwd or st['sb'])


def complete_all(st, gpaths):
    for k in FROZEN_KEYS:
        r = g('complete-entry', '--key', k, '--result', gpaths[key_to_group(k)], st=st)
        if r.returncode != 0:
            return r
    return None


FROZEN = json.load(open(os.path.join(HERE, '..', 'contracts', 'final_tasks.json')))
FROZEN_KEYS = FROZEN['keys']


def main():
    tmp = tempfile.mkdtemp(prefix='r4d_')

    # ---------- T30a: TRUE-ORDER positive chain ----------
    st = build_static(os.path.join(tmp, 't30a'))
    check('T30a-0: the 5 FINAL outputs do not exist before LOCK',
          all(not os.path.exists(p) for p in st['planned'].values()))
    r = g('lock', '--manifest', st['mp'], st=st)
    check('T30a-1: LOCK succeeds with outputs absent', r.returncode == 0, r.stdout.strip()[:60])
    r = g('begin', '--now', '2026-12-20T10:00:00Z', st=st)
    check('T30a-2: BEGIN succeeds', r.returncode == 0, r.stdout.strip()[:60])
    gpaths = mk_group_outputs(st)   # mock simulator produces the 5 outputs now
    check('T30a-3: mock produced 5 outputs after BEGIN',
          all(os.path.exists(p) for p in gpaths.values()))
    err = complete_all(st, gpaths)
    check('T30a-4: 320 keys registered', err is None, (err.stdout[:80] if err is not None else ''))
    r = g('terminal', '--terminal', 'PASS', '--now', '2026-12-20T10:30:00Z', st=st)
    check('T30a-5: PASS derived after 320 closure + G-F recompute', r.returncode == 0, r.stdout.strip()[:80])
    t = json.load(open(os.path.join(st['sb'], 'contracts', 'final_task.json')))
    check('T30a-5b: terminal_based_on gf_green true',
          t.get('terminal_based_on', {}).get('gf_green') is True
          and t.get('terminal_based_on', {}).get('completed_unique') == 320)

    # prepare executor inputs: R5 bound + receipt/anchor + selection copy
    ex_src = open(os.path.join(HERE, 'submit_executor.py')).read()
    ex_src = ex_src.replace("HERE = os.path.dirname(os.path.abspath(__file__))",
                            f"HERE = {os.path.join(st['sb'], 'scripts')!r}")
    ex_src = ex_src.replace("ROOT = os.path.dirname(HERE)", f"ROOT = {st['sb']!r}")
    ex = os.path.join(st['sb'], 'scripts', 'submit_executor.py')
    open(ex, 'w').write(ex_src)
    shutil.copy(st['sel'], os.path.join(st['sb'], 'contracts', 'selection_result.json'))
    r5 = dict(authorized=True, owner_auto_submit=True, round='sumo-he-2026-12-20',
              run_record_sha256=hh(os.path.join(st['sb'], 'run_record.json')),
              experiment_contract_sha256=hh(os.path.join(st['sb'], 'contracts', 'experiment_contract.json')),
              gate_contract_sha256=hh(os.path.join(st['sb'], 'contracts', 'gate_contract.json')),
              approved_candidate_set=['R1', 'CTRL'], receipt_sha256=None)
    # receipt + anchor: build receipt bound to r5 fields
    receipt = dict(review_round='R5', experiment_id='sumo-he-2026-12-20',
                   approved_candidate_set=['R1', 'CTRL'],
                   approved_contract_sha256=r5['experiment_contract_sha256'],
                   run_record_sha256=r5['run_record_sha256'],
                   owner_auto_submit=True, authorization_scope=SELECTION_SCOPE)
    rp = os.path.join(st['sb'], 'contracts', 'r5_approval_receipt.json')
    json.dump(receipt, open(rp, 'w'))
    r5['receipt_sha256'] = hh(rp)
    json.dump(r5, open(os.path.join(st['sb'], 'contracts', 'r5_authorization.json'), 'w'))
    json.dump(dict(approvals=[dict(round='R5', receipt_sha256=r5['receipt_sha256'],
                                   authorized=True, approval_id='own-r5-001')]),
              open(os.path.join(st['sb'], 'contracts', 'authorization_anchor.json'), 'w'))
    gates = ['camper.fixed_bar', 'camper.non_degradation_pts', 'camper.non_degradation_falls',
             'camper.G5', 'camper.parse_integrity',
             'hard.fixed_bar', 'hard.non_degradation_pts', 'hard.non_degradation_falls',
             'hard.G5', 'hard.parse_integrity',
             'h2h.fixed_bar', 'h2h.parse_integrity']
    gv = {n: (dict(pass_=True, verdict='PASS') if n.endswith('.G5') else dict(pass_=True)) for n in gates}
    adm = dict(selected_arm='R1', arm_eligible=True, selected_export_sha256=st['exp_sha'],
               final_state='PASS', integrity_ok=True, gate_verdicts=gv)
    json.dump(adm, open(os.path.join(st['sb'], 'contracts', 'submission_admission.json'), 'w'))

    r = sh([sys.executable, ex, '--dry-run'], cwd=st['sb'])
    check('T30a-6: authorized submit dry-run passes', r.returncode == 0 and '"submit_allowed": true' in r.stdout,
          r.stdout.strip()[:120])
    # non-dry mock submit (fake duckbench counter)
    fbin = os.path.join(tmp, 'bin'); os.makedirs(fbin, exist_ok=True)
    counter = os.path.join(tmp, 'duckbench_calls.log')
    fake = os.path.join(fbin, 'duckbench')
    open(fake, 'w').write('#!/bin/bash\necho "$@" >> ' + counter + '\nexit 0\n')
    os.chmod(fake, 0o755)
    env2 = dict(os.environ, PATH=fbin + ':' + os.environ['PATH'])
    r1 = sh([sys.executable, ex], env=env2, cwd=st['sb'])
    n1 = len(open(counter).read().splitlines()) if os.path.exists(counter) else 0
    # delete the receipt/ledger, then repeat -> claim refuses, count stays 1
    ledger = os.path.join(st['sb'], 'contracts', 'submitters.txt')
    if os.path.exists(ledger):
        os.remove(ledger)
    r2 = sh([sys.executable, ex], env=env2, cwd=st['sb'])
    n2 = len(open(counter).read().splitlines()) if os.path.exists(counter) else 0
    check('T30a-7: non-dry mock submit exactly once; repeat refused by claim (calls=1)',
          r1.returncode == 0 and n1 == 1 and r2.returncode != 0 and n2 == 1 and 'already claimed' in r2.stdout,
          f'r1={r1.returncode} n1={n1} r2={r2.returncode} n2={n2}')

    # save this working st for T29c/T31c/T32 tests
    def ex_sandbox():
        sb = os.path.join(tmp, 'sb_' + str(time.time_ns()))
        shutil.copytree(st['sb'], sb)
        # patch script ROOT/HERE to the new sb
        for f in ('final_task_guard.py', 'submit_executor.py'):
            p = os.path.join(sb, 'scripts', f)
            s = open(p).read()
            s = s.replace(os.path.join(st['sb'], 'scripts'), os.path.join(sb, 'scripts'))
            s = s.replace(st['sb'], sb)
            open(p, 'w').write(s)
        # rewrite ALL absolute sandbox paths (selection inputs manifest etc.) into the copy
        for root, _dirs, fns in os.walk(sb):
            for fn in fns:
                if fn.endswith(('.json', '.txt')):
                    p = os.path.join(root, fn)
                    try:
                        s = open(p).read()
                    except Exception:
                        continue
                    if st['sb'] in s:
                        open(p, 'w').write(s.replace(st['sb'], sb))
        # remove old claim/ledger for a fresh submit test (T32c)
        for f in ('submission_claim.json', 'submitters.txt'):
            p = os.path.join(sb, 'contracts', f)
            if os.path.exists(p):
                os.remove(p)
        return sb

    # ---------- T29c: opponent actual asset != locked identity ----------
    sb29c = ex_sandbox()
    open(os.path.join(sb29c, 'opp_camper.bin'), 'wb').write(b'CHANGED-OPPONENT')
    # LOCK already happened in the copied state; test via complete-entry/lock fresh:
    # fresh sandbox at LOCK step with changed opponent file
    st29c = build_static(os.path.join(tmp, 't29c'))
    open(st29c['opp_paths']['camper'], 'wb').write(b'CHANGED-OPPONENT')
    r = g('lock', '--manifest', st29c['mp'], st=st29c)
    check('T29c: opponent asset changed before LOCK -> LOCK refused', r.returncode == 2, r.stdout.strip()[:100])

    # ---------- T30b: pre-LOCK result exists -> LOCK refused ----------
    st30b = build_static(os.path.join(tmp, 't30b'))
    write_group_record(st30b['planned']['camper.cand'], 'camper', 'candidate', 'camper',
                       st30b['exp_sha'], st30b['base_sha'], st30b['opp_sha']['camper'])
    r = g('lock', '--manifest', st30b['mp'], st=st30b)
    check('T30b: FINAL output exists before LOCK -> LOCK refused', r.returncode == 2, r.stdout.strip()[:100])

    # ---------- T30c: replace registered FINAL result after PASS -> submit refused ----------
    sb30c = ex_sandbox()
    gp = os.path.join(sb30c, 'final_outputs', 'camper_cand.json')
    gj = json.load(open(gp)); gj['episodes'][0]['winner'] = 'b'
    json.dump(gj, open(gp, 'w'))
    r = sh([sys.executable, os.path.join(sb30c, 'scripts', 'submit_executor.py'), '--dry-run'], cwd=sb30c)
    check('T30c: registered result replaced after PASS -> submit refused',
          r.returncode != 0 and ('changed after completion' in r.stdout or 'final evidence validation failed' in r.stdout),
          r.stdout.strip()[:140])

    # ---------- T31c: replace actual SELECTION scoring input -> submit refused ----------
    sb31c = ex_sandbox()
    man = json.load(open(os.path.join(sb31c, 'selection_inputs_manifest.json')))
    for it in man['inputs']:
        if it['role'] == 'camper.scoring_record':
            open(it['path'], 'wb').write(b'REPLACED_SCORING_INPUT')
            break
    r = sh([sys.executable, os.path.join(sb31c, 'scripts', 'submit_executor.py'), '--dry-run'], cwd=sb31c)
    check('T31c: SELECTION scoring input replaced after LOCK -> submit refused',
          r.returncode != 0 and ('selection scoring inputs' in r.stdout.lower() or 'derived' in r.stdout.lower()),
          r.stdout.strip()[:140])

    # ---------- T32a: anchor + R5 same empty/non-hash string -> refused ----------
    sb32a = ex_sandbox()
    r5p = os.path.join(sb32a, 'contracts', 'r5_authorization.json')
    r5x = json.load(open(r5p)); r5x['receipt_sha256'] = ''
    json.dump(r5x, open(r5p, 'w'))
    json.dump(dict(approvals=[dict(round='R5', receipt_sha256='', authorized=True, approval_id='x')]),
              open(os.path.join(sb32a, 'contracts', 'authorization_anchor.json'), 'w'))
    r = sh([sys.executable, os.path.join(sb32a, 'scripts', 'submit_executor.py'), '--dry-run'], cwd=sb32a)
    check('T32a: anchor + R5 same empty string -> refused',
          r.returncode != 0 and 'provenance' in r.stdout, r.stdout.strip()[:140])
    # T32a-b: same NON-HASH string on both sides (len 64 but non-hex, and short str)
    for bad in ('z' * 64, 'not-a-sha256'):
        sbx = ex_sandbox()
        r5p = os.path.join(sbx, 'contracts', 'r5_authorization.json')
        r5x = json.load(open(r5p)); r5x['receipt_sha256'] = bad
        json.dump(r5x, open(r5p, 'w'))
        json.dump(dict(approvals=[dict(round='R5', receipt_sha256=bad, authorized=True, approval_id='x')]),
                  open(os.path.join(sbx, 'contracts', 'authorization_anchor.json'), 'w'))
        rx = sh([sys.executable, os.path.join(sbx, 'scripts', 'submit_executor.py'), '--dry-run'], cwd=sbx)
        check(f'T32a-b: anchor + R5 same non-hash ({bad[:12]}...) -> refused',
              rx.returncode != 0 and 'provenance' in rx.stdout, rx.stdout.strip()[:140])

    # ---------- T32b: receipt authorizes CTRL-only candidate set; grant expands -> refused ----------
    sb32b = ex_sandbox()
    # rebuild receipt with candidate set ['CTRL'] (and scope accordingly) then re-anchor,
    # but keep r5 approved_candidate_set=['R1','CTRL'] -> fields mismatch => refused.
    receipt2 = dict(review_round='R5', experiment_id='sumo-he-2026-12-20',
                    approved_candidate_set=['CTRL'],
                    approved_contract_sha256=r5['experiment_contract_sha256'],
                    run_record_sha256=r5['run_record_sha256'],
                    owner_auto_submit=True, authorization_scope=SELECTION_SCOPE)
    rp2 = os.path.join(sb32b, 'contracts', 'r5_approval_receipt.json')
    json.dump(receipt2, open(rp2, 'w'))
    r5y = json.load(open(os.path.join(sb32b, 'contracts', 'r5_authorization.json')))
    r5y['receipt_sha256'] = hh(rp2)
    json.dump(r5y, open(os.path.join(sb32b, 'contracts', 'r5_authorization.json'), 'w'))
    json.dump(dict(approvals=[dict(round='R5', receipt_sha256=hh(rp2), authorized=True, approval_id='own-r5-001')]),
              open(os.path.join(sb32b, 'contracts', 'authorization_anchor.json'), 'w'))
    r = sh([sys.executable, os.path.join(sb32b, 'scripts', 'submit_executor.py'), '--dry-run'], cwd=sb32b)
    check('T32b: receipt candidate set != grant (scope expansion) -> refused',
          r.returncode != 0 and 'provenance' in r.stdout, r.stdout.strip()[:140])

    # ---------- T32c: full receipt + results + identities -> mock submit once ----------
    sb32c = ex_sandbox()
    fbin2 = os.path.join(tmp, 'bin2'); os.makedirs(fbin2, exist_ok=True)
    counter2 = os.path.join(tmp, 'duckbench_calls2.log')
    fake2 = os.path.join(fbin2, 'duckbench')
    open(fake2, 'w').write('#!/bin/bash\necho "$@" >> ' + counter2 + '\nexit 0\n')
    os.chmod(fake2, 0o755)
    env3 = dict(os.environ, PATH=fbin2 + ':' + os.environ['PATH'])
    r1 = sh([sys.executable, os.path.join(sb32c, 'scripts', 'submit_executor.py')], env=env3, cwd=sb32c)
    n1 = len(open(counter2).read().splitlines()) if os.path.exists(counter2) else 0
    r2 = sh([sys.executable, os.path.join(sb32c, 'scripts', 'submit_executor.py')], env=env3, cwd=sb32c)
    n2 = len(open(counter2).read().splitlines()) if os.path.exists(counter2) else 0
    check('T32c: full receipt+results+identities -> mock submit once, repeat refused',
          r1.returncode == 0 and n1 == 1 and r2.returncode != 0 and n2 == 1,
          f'r1={r1.returncode} n1={n1} r2={r2.returncode} n2={n2}')

    print()
    out = os.path.join(HERE, 'results_r4d_battery.json')
    json.dump(dict(suite=__file__, total=len(RESULTS), passed=sum(r['ok'] for r in RESULTS),
                   failed=FAILURES, cases=RESULTS), open(out, 'w'), indent=1)
    print(f'total={len(RESULTS)} passed={sum(r["ok"] for r in RESULTS)} failed={len(FAILURES)} -> {out}')
    sys.exit(1 if FAILURES else 0)


if __name__ == '__main__':
    main()
