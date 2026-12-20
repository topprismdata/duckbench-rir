#!/usr/bin/env python3
"""R4f acceptance battery (reviewer matrix T35a-T35e), all mock / zero real calls.

R4f-01 unified ba60 baseline identity:
  T35a  keep SELECTION and h2h, replace FINAL baseline_export with unrelated file -> LOCK refused
  T35b  keep FINAL and h2h, replace SELECTION ba60 with another export + recompute decl shas -> LOCK refused
  T35c  after LOCK replace baseline asset or a protected member -> SUBMIT refused
  T35d  three parties use legal copies of the same frozen ba60 -> LOCK passes
  T35e  unified identity, structured SELECTION -> FINAL 320 -> authorized mock submit -> exactly once, repeat refused
"""
import json, os, shutil, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import selection_fixture as sf
import selection_derive as sd
from test_r4e_battery import (new_sandbox, full_chain, prep_query_authorization,
                              write_group_outputs, refresh_selection_hashes, FROZEN_KEYS)

FAILURES = []
RESULTS = []


def check(name, cond, detail=''):
    print(('PASS ' if cond else 'FAIL ') + name + (('  | ' + detail) if detail else ''))
    RESULTS.append(dict(case=name, ok=bool(cond), detail=str(detail)[:200]))
    if not cond:
        FAILURES.append(name)


def g(sb, *args):
    return subprocess.run([sys.executable, os.path.join(sb, 'scripts', 'final_task_guard.py')] + list(args),
                          capture_output=True, text=True, cwd=sb)


def verify_ba_identity_g(sb, st):
    """Call the production verify_baseline_identity in the sandbox scripts dir."""
    code = f"""
import sys, json
sys.path.insert(0, {os.path.join(sb,'scripts')!r})
import final_task_guard as g
g.OPPONENTS_FROZEN = {os.path.join(sb,'contracts','opponents_frozen.json')!r}
m = json.load(open({st['mp']!r}))
ok, why, ident = g.verify_baseline_identity(m, m['selection_inputs_manifest'])
print(json.dumps(dict(ok=ok, why=why, identity=ident)))
"""
    r = subprocess.run([sys.executable, '-c', code], capture_output=True, text=True)
    try:
        return json.loads(r.stdout)
    except Exception:
        return dict(ok=False, why=r.stdout + r.stderr)


def main():
    tmp = tempfile.mkdtemp(prefix='r4f_')

    # ---------- T35a: only FINAL baseline_export replaced by an unrelated file ----------
    st = new_sandbox(tmp, 't35a')
    alt = os.path.join(st['sb'], 'unrelated_baseline.bin')
    open(alt, 'wb').write(b'unrelated')
    m = json.load(open(st['mp'])); m['baseline_export'] = alt
    json.dump(m, open(st['mp'], 'w'))
    r = g(st['sb'], 'lock', '--manifest', st['mp'])
    check('T35a: SELECTION+h2h unchanged, FINAL baseline_export replaced by unrelated file -> LOCK refused',
          r.returncode == 2 and 'baseline' in r.stdout.lower(), r.stdout.strip()[:130])

    # ---------- T35b: only SELECTION ba60 replaced by another export + recomputed decl shas ----------
    st = new_sandbox(tmp, 't35b')
    sinp = json.load(open(st['sinp']))
    ba_entry = next(it for it in sinp['inputs'] if it['role'] == 'ba60.baseline_export')
    alt_dir = sf.write_ba60_export(os.path.join(st['sb'], 'alt_export'), variant=b'OTHER-EXPORT')
    shutil.rmtree(ba_entry['path'])
    shutil.copytree(alt_dir, ba_entry['path'])
    refresh_selection_hashes(st['sb'])   # recompute declared selection shas
    r = g(st['sb'], 'lock', '--manifest', st['mp'])
    check('T35b: SELECTION ba60 replaced by another export + decl shas recomputed -> LOCK refused',
          r.returncode == 2 and 'SELECTION ba60' in r.stdout, r.stdout.strip()[:130])

    # ---------- T35d: three separate legal copies of the same frozen ba60 -> LOCK passes ----------
    st = new_sandbox(tmp, 't35d')
    # make three distinct directory copies with identical member bytes
    src = st['base']
    copy1 = os.path.join(st['sb'], 'final_baseline_copy')
    copy2 = os.path.join(st['sb'], 'h2h_opponent_copy')
    shutil.copytree(src, copy1); shutil.copytree(src, copy2)
    m = json.load(open(st['mp']))
    m['baseline_export'] = copy1
    m['opponent_paths']['h2h'] = copy2
    json.dump(m, open(st['mp'], 'w'))
    r = g(st['sb'], 'lock', '--manifest', st['mp'])
    check('T35d: three distinct legal copies of the same frozen ba60 -> LOCK passes',
          r.returncode == 0 and 'LOCKED' in r.stdout, r.stdout.strip()[:120])

    # ---------- T35c: after LOCK replace baseline asset / protected member -> SUBMIT refused ----------
    st = new_sandbox(tmp, 't35c')
    out = full_chain(st)
    okc = (out.get('lock') and out['lock'].returncode == 0 and out.get('terminal')
           and out['terminal'].returncode == 0)
    if okc:
        prep_query_authorization(st)
        r = subprocess.run([sys.executable, os.path.join(st['sb'], 'scripts', 'submit_executor.py'), '--dry-run'],
                           capture_output=True, text=True, cwd=st['sb'])
        check('T35c-0: positive control before tamper -> submit dry-run allowed',
              r.returncode == 0 and '"submit_allowed": true' in r.stdout, r.stdout.strip()[:120])
        # replace a protected member of the FINAL baseline export dir
        member = os.path.join(st['base'], 'policy.mlp.bin')
        orig = open(member, 'rb').read()
        open(member, 'wb').write(b'TAMPERED-MEMBER')
        r = subprocess.run([sys.executable, os.path.join(st['sb'], 'scripts', 'submit_executor.py'), '--dry-run'],
                           capture_output=True, text=True, cwd=st['sb'])
        check('T35c: baseline protected member replaced after LOCK -> SUBMIT refused',
              r.returncode != 0 and 'baseline' in r.stdout.lower(), r.stdout.strip()[:130])
        open(member, 'wb').write(orig)
    else:
        check('T35c: chain setup failed', False, str(out.get('terminal'))[:80] if out.get('terminal') else 'early fail')

    # T35c2: replace the h2h opponent dir member after LOCK -> refuse
    st2 = new_sandbox(tmp, 't35c2')
    out2 = full_chain(st2)
    if out2.get('lock') and out2['lock'].returncode == 0 and out2.get('terminal') and out2['terminal'].returncode == 0:
        prep_query_authorization(st2)
        member = os.path.join(st2['base'], 'submission.json')
        orig = open(member, 'rb').read()
        open(member, 'wb').write(b'TAMPERED-H2H-MEMBER')
        r = subprocess.run([sys.executable, os.path.join(st2['sb'], 'scripts', 'submit_executor.py'), '--dry-run'],
                           capture_output=True, text=True, cwd=st2['sb'])
        check('T35c2: h2h/baseline asset member replaced after LOCK -> SUBMIT refused',
              r.returncode != 0 and ('opponent' in r.stdout.lower() or 'baseline' in r.stdout.lower()),
              r.stdout.strip()[:130])
        open(member, 'wb').write(orig)
    else:
        check('T35c2: chain setup failed', False, 'early fail')

    # ---------- T35e: unified identity full chain + mock submit once ----------
    st = new_sandbox(tmp, 't35e')
    out = full_chain(st)
    oke = (out.get('lock') and out['lock'].returncode == 0
           and out.get('begin') and out['begin'].returncode == 0
           and 'complete_fail' not in out
           and out.get('terminal') and out['terminal'].returncode == 0)
    check('T35e-1: unified identity -> LOCK/BEGIN/320/PASS all pass', oke,
          out.get('terminal').stdout.strip()[:60] if out.get('terminal') else 'failed earlier')
    if oke:
        prep_query_authorization(st)
        fbin = os.path.join(tmp, 'bin'); os.makedirs(fbin, exist_ok=True)
        counter = os.path.join(tmp, 'duckbench_calls.log')
        fake = os.path.join(fbin, 'duckbench')
        open(fake, 'w').write('#!/bin/bash\necho "$@" >> ' + counter + '\nexit 0\n')
        os.chmod(fake, 0o755)
        env = dict(os.environ, PATH=fbin + ':' + os.environ['PATH'])
        ex = os.path.join(st['sb'], 'scripts', 'submit_executor.py')
        r1 = subprocess.run([sys.executable, ex], env=env, capture_output=True, text=True, cwd=st['sb'])
        n1 = len(open(counter).read().splitlines()) if os.path.exists(counter) else 0
        ledger = os.path.join(st['sb'], 'contracts', 'submitters.txt')
        if os.path.exists(ledger): os.remove(ledger)
        r2 = subprocess.run([sys.executable, ex], env=env, capture_output=True, text=True, cwd=st['sb'])
        n2 = len(open(counter).read().splitlines()) if os.path.exists(counter) else 0
        check('T35e: unified identity + structured SELECTION + FINAL 320 + auth -> mock submit exactly once, repeat refused',
              r1.returncode == 0 and n1 == 1 and r2.returncode != 0 and n2 == 1,
              f'r1={r1.returncode} n1={n1} r2={r2.returncode} n2={n2}')

    print()
    out = os.path.join(HERE, 'results_r4f_battery.json')
    json.dump(dict(suite=__file__, total=len(RESULTS), passed=sum(r['ok'] for r in RESULTS),
                   failed=FAILURES, cases=RESULTS), open(out, 'w'), indent=1)
    print(f'total={len(RESULTS)} passed={sum(r["ok"] for r in RESULTS)} failed={len(FAILURES)} -> {out}')
    sys.exit(1 if FAILURES else 0)


if __name__ == '__main__':
    main()
