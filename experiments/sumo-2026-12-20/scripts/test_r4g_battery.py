#!/usr/bin/env python3
"""R4g acceptance battery (reviewer matrix T36a-T36f), all mock / zero real calls.

R4g-01 strict ba60 export_dir asset type:
  T36a  only FINAL baseline_export replaced by a plain file whose bytes == canonical members JSON -> LOCK refused (cause mentions export directory/type)
  T36b  only SELECTION ba60 replaced by that plain canonical-digest file             -> LOCK refused
  T36c  only h2h opponent replaced by that plain canonical-digest file               -> LOCK refused
  T36d  all three use the same plain canonical-digest file                           -> shared validator AND LOCK refuse
  T36e  legal LOCK then replace a ba60 export dir with the same-digest plain file   -> SUBMIT refused
  T36f  three legal 4-member copies, structured SELECTION -> FINAL -> authorized mock submit -> exactly once, repeat refused
"""
import json, os, shutil, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import selection_fixture as sf
import selection_derive as sd
from test_r4e_battery import new_sandbox, full_chain, prep_query_authorization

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


def canonical_digest_file(sb, name='fake_canonical_digest.bin'):
    """Plain file whose raw bytes are the canonical member-digest JSON: its raw
    sha256 equals the ba60 canonical export identity 47077ffa... / sandbox equivalent."""
    froz = json.load(open(os.path.join(sb, 'contracts', 'opponents_frozen.json')))
    members = froz['opponents']['h2h']['members']
    payload = json.dumps(sorted(members.items()), separators=(',', ':')).encode()
    path = os.path.join(sb, name)
    open(path, 'wb').write(payload)
    return path, froz['opponents']['h2h']['sha256']


def shared_verify(sb, manifest_path):
    code = f"""
import sys, json
sys.path.insert(0, {os.path.join(sb,'scripts')!r})
import final_task_guard as g
g.OPPONENTS_FROZEN = {os.path.join(sb,'contracts','opponents_frozen.json')!r}
m = json.load(open({manifest_path!r}))
ok, why, ident = g.verify_baseline_identity(m, m['selection_inputs_manifest'])
print(json.dumps(dict(ok=ok, why=why, identity=ident)))
"""
    r = subprocess.run([sys.executable, '-c', code], capture_output=True, text=True)
    try:
        return json.loads(r.stdout)
    except Exception:
        return dict(ok=False, why=r.stdout + r.stderr, identity=None)


def set_selection_ba60_to_file(st, fake):
    """Point the SELECTION ba60 input entry at the plain digest file and update its
    declared sha + manifest selection_scoring_inputs_sha256 (so only the type check
    can catch it)."""
    sinp = json.load(open(st['sinp']))
    for it in sinp['inputs']:
        if it['role'] == 'ba60.baseline_export':
            it['path'] = fake
            it['sha256'] = sf._hh(fake)
    json.dump(sinp, open(st['sinp'], 'w'))
    canon = sorted((it['role'], it['sha256']) for it in sinp['inputs'])
    import hashlib
    sha = hashlib.sha256(json.dumps(canon, separators=(',', ':')).encode()).hexdigest()
    m = json.load(open(st['mp']))
    m['selection_scoring_inputs_sha256'] = sha
    json.dump(m, open(st['mp'], 'w'))


def main():
    tmp = tempfile.mkdtemp(prefix='r4g_')

    # ---------- T36d: all three sources = plain canonical-digest file ----------
    st = new_sandbox(tmp, 't36d')
    fake, frozen_id = canonical_digest_file(st['sb'])
    assert sf._hh(fake) == frozen_id, 'fixture digest file must hash to the frozen identity'
    m = json.load(open(st['mp']))
    m['baseline_export'] = fake
    m['opponent_paths']['h2h'] = fake
    m['opponent_sha256']['h2h'] = frozen_id
    json.dump(m, open(st['mp'], 'w'))
    set_selection_ba60_to_file(st, fake)
    sv = shared_verify(st['sb'], st['mp'])
    check('T36d: all three = plain canonical-digest file -> shared verify_baseline_identity refuses with asset-type reason',
          sv['ok'] is False and ('export directory' in (sv['why'] or '') or 'asset kind' in (sv['why'] or '') or 'export_dir' in (sv['why'] or '')),
          str(sv)[:160])
    r = g(st['sb'], 'lock', '--manifest', st['mp'])
    check('T36d-2: ... -> LOCK refused with asset-type reason',
          r.returncode == 2 and ('export directory' in r.stdout or 'export_dir' in r.stdout or 'asset kind' in r.stdout),
          r.stdout.strip()[:140])

    # ---------- T36a: only FINAL baseline_export = plain digest file ----------
    st = new_sandbox(tmp, 't36a')
    fake, _ = canonical_digest_file(st['sb'])
    m = json.load(open(st['mp'])); m['baseline_export'] = fake
    json.dump(m, open(st['mp'], 'w'))
    r = g(st['sb'], 'lock', '--manifest', st['mp'])
    check('T36a: only FINAL baseline_export replaced by plain canonical-digest file -> LOCK refused (export directory reason)',
          r.returncode == 2 and 'export directory' in r.stdout, r.stdout.strip()[:140])

    # ---------- T36b: only SELECTION ba60 = plain digest file ----------
    st = new_sandbox(tmp, 't36b')
    fake, _ = canonical_digest_file(st['sb'])
    set_selection_ba60_to_file(st, fake)
    r = g(st['sb'], 'lock', '--manifest', st['mp'])
    check('T36b: only SELECTION ba60 replaced by plain canonical-digest file -> LOCK refused (export directory reason)',
          r.returncode == 2 and ('export directory' in r.stdout or 'ba60 must be' in r.stdout),
          r.stdout.strip()[:140])

    # ---------- T36c: only h2h opponent = plain digest file ----------
    st = new_sandbox(tmp, 't36c')
    fake, frozen_id = canonical_digest_file(st['sb'])
    m = json.load(open(st['mp']))
    m['opponent_paths']['h2h'] = fake
    m['opponent_sha256']['h2h'] = frozen_id
    json.dump(m, open(st['mp'], 'w'))
    # NB: frozen contract still has kind=export_dir; verify_opponent_sources uses
    # canonical_opponent_identity (file branch) and would pass h2h; the strict
    # baseline identity must reject the h2h file.
    sv = shared_verify(st['sb'], st['mp'])
    check('T36c: only h2h replaced by plain canonical-digest file -> shared validator refuses (export directory)',
          sv['ok'] is False and 'export directory' in (sv['why'] or ''),
          str(sv)[:150])
    r = g(st['sb'], 'lock', '--manifest', st['mp'])
    check('T36c-2: ... -> LOCK refused (export directory reason)',
          r.returncode == 2 and 'export directory' in r.stdout, r.stdout.strip()[:140])

    # ---------- T36e: legal LOCK then replace ba60 export dir with digest file -> SUBMIT refused ----------
    # Build a legal full chain first (T36f covers positive); reuse for T36e.
    st = new_sandbox(tmp, 't36f')
    out = full_chain(st)
    okc = (out.get('lock') and out['lock'].returncode == 0 and out.get('terminal')
           and out['terminal'].returncode == 0)
    if okc:
        prep_query_authorization(st)
        # positive baseline submit dry-run
        r = subprocess.run([sys.executable, os.path.join(st['sb'], 'scripts', 'submit_executor.py'), '--dry-run'],
                           capture_output=True, text=True, cwd=st['sb'])
        check('T36f-0: positive control (three legal copies) before tamper -> dry-run allowed',
              r.returncode == 0 and '"submit_allowed": true' in r.stdout, r.stdout.strip()[:120])
        # now replace the FINAL baseline export dir with the plain digest file
        dig = os.path.join(st['sb'], 'digest_swap.bin')
        froz = json.load(open(os.path.join(st['sb'], 'contracts', 'opponents_frozen.json')))
        payload = json.dumps(sorted(froz['opponents']['h2h']['members'].items()), separators=(',', ':')).encode()
        open(dig, 'wb').write(payload)
        shutil.rmtree(st['base'])
        open(st['base'], 'wb').write(payload)   # now a plain file at the baseline path
        r = subprocess.run([sys.executable, os.path.join(st['sb'], 'scripts', 'submit_executor.py'), '--dry-run'],
                           capture_output=True, text=True, cwd=st['sb'])
        check('T36e: legal LOCK then ba60 export dir replaced by same-digest plain file -> SUBMIT refused (export directory)',
              r.returncode != 0 and ('export directory' in r.stdout or 'baseline' in r.stdout.lower()),
              r.stdout.strip()[:150])
    else:
        check('T36e: chain setup failed', False, 'early fail')
        check('T36f-0: chain setup failed', False, 'early fail')

    # ---------- T36f: three legal 4-member copies -> structured SELECTION -> FINAL -> mock submit once ----------
    st = new_sandbox(tmp, 't36f_copies')
    # make three separate dir copies of the frozen ba60 (all same member bytes)
    src = st['base']
    c_base = os.path.join(st['sb'], 'copy_final_baseline')
    c_h2h = os.path.join(st['sb'], 'copy_h2h_opponent')
    shutil.copytree(src, c_base); shutil.copytree(src, c_h2h)
    # SELECTION ba60 copy already lives at selection_inputs/ba60_baseline_export
    m = json.load(open(st['mp']))
    m['baseline_export'] = c_base
    m['opponent_paths']['h2h'] = c_h2h
    json.dump(m, open(st['mp'], 'w'))
    out = full_chain(st)
    okf = (out.get('lock') and out['lock'].returncode == 0
           and out.get('begin') and out['begin'].returncode == 0
           and 'complete_fail' not in out
           and out.get('terminal') and out['terminal'].returncode == 0)
    check('T36f-1: three legal 4-member copies -> LOCK/BEGIN/320/PASS all pass', okf,
          out.get('terminal').stdout.strip()[:60] if out.get('terminal') else 'failed earlier')
    if okf:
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
        check('T36f: three legal 4-member copies + structured SELECTION + FINAL 320 + auth -> mock submit exactly once, repeat refused',
              r1.returncode == 0 and n1 == 1 and r2.returncode != 0 and n2 == 1,
              f'r1={r1.returncode} n1={n1} r2={r2.returncode} n2={n2}')

    print()
    out = os.path.join(HERE, 'results_r4g_battery.json')
    json.dump(dict(suite=__file__, total=len(RESULTS), passed=sum(r['ok'] for r in RESULTS),
                   failed=FAILURES, cases=RESULTS), open(out, 'w'), indent=1)
    print(f'total={len(RESULTS)} passed={sum(r["ok"] for r in RESULTS)} failed={len(FAILURES)} -> {out}')
    sys.exit(1 if FAILURES else 0)


if __name__ == '__main__':
    main()
