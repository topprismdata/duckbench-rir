#!/usr/bin/env python3
"""R5 mutation harness (scripts/kb gate vacuity test).

Copies the KB tree (kb/, scripts/kb/) into a temp sandbox, injects one mutation per case, runs
scripts/kb/validate.py + refresh_refs.py --dry in the sandbox, and records whether the gate catches
it (nonzero / drift reported). Never touches the real repo.
"""
import json, shutil, subprocess, sys, tempfile, pathlib

REPO = pathlib.Path('/Users/guohongbin/1-Projects/duckbench-rir')
CASES = {}

def mutate(name):
    def deco(fn):
        CASES[name] = fn
        return fn
    return deco

@mutate('M1_bad_source_ref_path')
def _(sb):
    """source_refs points to a nonexistent file path; validate should error."""
    p = sb / 'kb/data/knowledge.jsonl'
    rows = [json.loads(l) for l in p.read_text().splitlines()]
    for r in rows:
        if r.get('source_refs'):
            r['source_refs'][0]['path'] = 'kb/DOES_NOT_EXIST.md'
            r['source_refs'][0]['sha256'] = '0' * 64
            break
    p.write_text('\n'.join(json.dumps(r, ensure_ascii=False) for r in rows) + '\n')

@mutate('M2_sha_drift_on_source_ref')
def _(sb):
    """source_refs sha256 altered so it no longer equals the file's actual bytes; refresh_refs should drift or validate."""
    p = sb / 'kb/data/knowledge.jsonl'
    rows = [json.loads(l) for l in p.read_text().splitlines()]
    for r in rows:
        if r.get('source_refs'):
            r['source_refs'][0]['sha256'] = 'f' * 64
            break
    p.write_text('\n'.join(json.dumps(r, ensure_ascii=False) for r in rows) + '\n')

@mutate('M3_claim_without_support')
def _(sb):
    """A Claim entity with no SUPPORTS relation — validate's relation hygiene should flag an orphan/support error if covered."""
    p = sb / 'kb/data/knowledge.jsonl'
    rows = [json.loads(l) for l in p.read_text().splitlines()]
    rows.append({'id': 'CLM:MUT:FAKE1', 'type': 'Claim', 'schema_version': '0.1.0',
                 'label': 'fabricated claim for vacuity test', 'recorded_at': '2026-12-26T00:00:00Z',
                 'created_by': 'agent', 'origin': 'LEGACY_IMPORT',
                 'source_refs': [{'kind': 'REPOSITORY_FILE', 'path': 'kb/PLAN.md',
                                  'sha256': __import__('hashlib').sha256((sb / 'kb/PLAN.md').read_bytes()).hexdigest(), 'verification': 'VERIFIED'}],
                 'data': {'statement': 'fabricated', 'scope': 'test', 'evidence_level': 'LEGACY', 'limitations': 'none'}})
    p.write_text('\n'.join(json.dumps(r, ensure_ascii=False) for r in rows) + '\n')

@mutate('M4_rank1_attempt_no_supports')
def _(sb):
    """CompetitionAttempt rank 1 without SUPPORTS edge — the known warning rule should fire (a WARNING, exit 0)."""
    p = sb / 'kb/data/knowledge.jsonl'
    rows = [json.loads(l) for l in p.read_text().splitlines()]
    rows.append({'id': 'ATT:MUT:rank1', 'type': 'CompetitionAttempt', 'schema_version': '0.1.0',
                 'label': 'mutated rank1 attempt', 'recorded_at': '2026-12-26T00:00:00Z',
                 'created_by': 'agent', 'origin': 'LEGACY_IMPORT',
                 'source_refs': [{'kind': 'REPOSITORY_FILE', 'path': 'kb/PLAN.md',
                                  'sha256': __import__('hashlib').sha256((sb / 'kb/PLAN.md').read_bytes()).hexdigest(), 'verification': 'VERIFIED'}],
                 'data': {'challenge': 'sprint', 'score': 2.0, 'unit': 's', 'rank': 1, 'submitted_at': '2026-12-26', 'attempt_id': 'MUTATED_NO_RECEIPT'}})
    p.write_text('\n'.join(json.dumps(r, ensure_ascii=False) for r in rows) + '\n')

@mutate('M5_rank1_attempt_with_fabricated_supports')
def _(sb):
    """Fabricated rank-1 attempt WITH a SUPPORTS edge to a fabricated claim — does any gate check the receipt's
    authenticity / that the attempt_id exists on the platform? (It cannot online, but does the closeout/trust
    layer at least require an evidence doc/attempt url?)"""
    kp = sb / 'kb/data/knowledge.jsonl'
    rows = [json.loads(l) for l in kp.read_text().splitlines()]
    rows.append({'id': 'ATT:MUT:rank1b', 'type': 'CompetitionAttempt', 'schema_version': '0.1.0',
                 'label': 'mutated rank1 attempt with support', 'recorded_at': '2026-12-26T00:00:00Z',
                 'created_by': 'agent', 'origin': 'LEGACY_IMPORT',
                 'source_refs': [{'kind': 'REPOSITORY_FILE', 'path': 'kb/PLAN.md',
                                  'sha256': __import__('hashlib').sha256((sb / 'kb/PLAN.md').read_bytes()).hexdigest(), 'verification': 'VERIFIED'}],
                 'data': {'challenge': 'sprint', 'score': 2.0, 'unit': 's', 'rank': 1, 'submitted_at': '2026-12-26', 'attempt_id': 'MUTATED_WITH_FAKE_SUPPORT'}})
    rows.append({'id': 'CLM:MUT:FAKE2', 'type': 'Claim', 'schema_version': '0.1.0',
                 'label': 'fabricated claim 2', 'recorded_at': '2026-12-26T00:00:00Z',
                 'created_by': 'agent', 'origin': 'LEGACY_IMPORT',
                 'source_refs': [{'kind': 'REPOSITORY_FILE', 'path': 'kb/PLAN.md',
                                  'sha256': __import__('hashlib').sha256((sb / 'kb/PLAN.md').read_bytes()).hexdigest(), 'verification': 'VERIFIED'}],
                 'data': {'statement': 'fabricated 2', 'scope': 'test', 'evidence_level': 'LEGACY', 'limitations': 'none'}})
    kp.write_text('\n'.join(json.dumps(r, ensure_ascii=False) for r in rows) + '\n')
    rp = sb / 'kb/data/relations.jsonl'
    rels = rp.read_text().rstrip('\n') + '\n' + json.dumps({'id': 'REL:MUT:1', 'kind': 'relation',
        'from': 'ATT:MUT:rank1b', 'relation': 'SUPPORTS', 'to': 'CLM:MUT:FAKE2'}) + '\n'
    rp.write_text(rels)

@mutate('M6_count_lie_in_readme')
def _(sb):
    """README claims a false count (999 entities) — is README count checked by any gate?"""
    p = sb / 'kb/README.md'
    t = p.read_text()
    p.write_text(t.replace('470 实体 / 390 关系', '999 实体 / 390 关系'))

@mutate('M7_duplicate_entity_id')
def _(sb):
    """Two records with the same id — loader dedupe may hide the collision silently; validate should report."""
    p = sb / 'kb/data/knowledge.jsonl'
    rows = [json.loads(l) for l in p.read_text().splitlines()]
    dup = dict(rows[0]); dup['label'] = 'duplicate id mutation'
    rows.append(dup)
    p.write_text('\n'.join(json.dumps(r, ensure_ascii=False) for r in rows) + '\n')


@mutate('M8_evidence_artifact_sha_drift_POSCTRL')
def _(sb):
    """Positive control: EvidenceArtifact d.sha256 wrong -> refresh_refs should report updated>0/missing."""
    p = sb / 'kb/data/knowledge.jsonl'
    rows = [json.loads(l) for l in p.read_text().splitlines()]
    hit = False
    for r in rows:
        if r.get('type') == 'EvidenceArtifact' and r.get('data', {}).get('path'):
            r['data']['sha256'] = '0' * 64
            hit = True
            break
    if not hit:
        raise RuntimeError('no EvidenceArtifact with data.path found')
    p.write_text('\n'.join(json.dumps(r, ensure_ascii=False) for r in rows) + '\n')


import re as _re

def _sandbox(fn):
    sb = pathlib.Path(tempfile.mkdtemp(prefix='r5-mut-'))
    shutil.copytree(REPO / 'kb', sb / 'kb')
    shutil.copytree(REPO / 'scripts', sb / 'scripts')
    for e in REPO.iterdir():
        if e.name in ('kb', 'scripts', '.git', 'kb-audit-20261226'):
            continue
        (sb / e.name).symlink_to(e)
    subprocess.run(['git', 'init', '-q'], cwd=sb, check=True)
    subprocess.run(['git', 'add', '-A'], cwd=sb, check=True)
    subprocess.run(['git', '-c', 'user.email=a@b.c', '-c', 'user.name=m', 'commit', '-qm', 'base'], cwd=sb, check=True)
    if fn is not None:
        fn(sb)
    v = subprocess.run([sys.executable, 'scripts/kb/validate.py'], cwd=sb, capture_output=True, text=True)
    ref = subprocess.run([sys.executable, 'scripts/kb/refresh_refs.py', '--dry'], cwd=sb, capture_output=True, text=True)
    mm = _re.search(r'verified/updated:\s*(\d+)\s+unchanged:\s*(\d+)\s+missing:\s*(\d+)', ref.stdout + ref.stderr)
    upd, miss = (int(mm.group(1)), int(mm.group(3))) if mm else (0, 0)
    return dict(case='', sb=sb, validate_rc=v.returncode, upd=upd, miss=miss,
                validate_tail=(v.stdout + v.stderr).strip().splitlines()[-1:] if (v.stdout + v.stderr).strip() else [],
                v_err=[l for l in v.stdout.splitlines() if l.startswith('ERROR')][:4],
                v_warn=[l for l in v.stdout.splitlines() if l.startswith('WARN')][:2])

def run_case(name, fn, base):
    r = _sandbox(fn)
    try:
        delta = (r['validate_rc'] != 0) or (r['upd'] > base['upd']) or (r['miss'] > base['miss']) or any(
            (l not in base['v_err']) for l in r['v_err'])
        caught = bool(delta) or (len(r['v_warn']) > len(base['v_warn']) and name.startswith('M4'))
        return dict(case=name, validate_rc=r['validate_rc'], upd=r['upd'], miss=r['miss'],
                    base_upd=base['upd'], base_miss=base['miss'],
                    validate_tail=r['validate_tail'], caught=caught,
                    v_err=r['v_err'], v_warn=r['v_warn'])
    finally:
        shutil.rmtree(r['sb'], ignore_errors=True)

if __name__ == '__main__':
    base = _sandbox(None)
    print('BASELINE validate_rc', base['validate_rc'], 'upd', base['upd'], 'miss', base['miss'], base['validate_tail'], base['v_err'])
    shutil.rmtree(base['sb'], ignore_errors=True)
    res = [run_case(c, f, base) for c, f in CASES.items()]
    out = pathlib.Path(REPO / 'kb-audit-20261226' / 'r5-mutations.json')
    out.write_text(json.dumps(res, ensure_ascii=False, indent=1))
    for r in res:
        print(f"{r['case']:<40} rc={r['validate_rc']} upd={r['upd']}/{r['base_upd']} miss={r['miss']}/{r['base_miss']} caught={r['caught']} | {r['validate_tail']}")
        for e in r['v_err'][:2]: print('     ', e[:150])
        for w in r['v_warn'][:1]: print('     W', w[:150])
