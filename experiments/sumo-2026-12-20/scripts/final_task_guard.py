#!/usr/bin/env python3
"""FINAL pool consumption guard + conditional auto-submit gate (P1-R3-08).

Implements the state machine in contracts/seed_registry.json (final_pool_state_machine)
and the positive-admission semantics the R2c ruling requires:

  submit_allowed = owner_auto_submit AND r5_authorized AND selected_arm exists
      AND arm eligible AND export hash == locked hash AND final_state == PASS
      AND all gate verdicts PASS AND no provisional/unknown/inconclusive results
      AND no integrity violation.

Everything UNKNOWN / PROVISIONAL / INCONCLUSIVE / INVALID / missing / crashed is a
refusal, never a pass-by-absence. Dry-run mode prints the decision without writing.

States file: contracts/final_task.json (append-only after RUNNING).
"""
import json, os, sys, hashlib

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
TASK = os.path.join(ROOT, 'contracts', 'final_task.json')


def sha256_full(path):
    """Missing/unreadable file -> a value no real hash matches (a refusal, not a crash)."""
    try:
        return hashlib.sha256(open(path, 'rb').read()).hexdigest()
    except OSError:
        return 'FILE_MISSING_' + hashlib.sha256(str(path).encode()).hexdigest()[:16]


def sha16(path):
    """16-char INDEX prefix; never the identity check (R3b 8.2)."""
    return sha256_full(path)[:16]


def load_task():
    if not os.path.exists(TASK):
        return dict(state='UNOPENED')
    return json.load(open(TASK))


def cmd_lock(args):
    """LOCK: freeze the candidate + baseline export hashes and the seed x side manifest."""
    t = load_task()
    if t['state'] != 'UNOPENED':
        print(f'refuse: state is {t["state"]}, LOCK needs UNOPENED'); sys.exit(2)
    manifest = json.load(open(args.manifest))
    need = ['arm', 'export', 'baseline_export', 'seed_range', 'rounds_per_panel', 'panels']
    missing = [k for k in need if k not in manifest]
    if missing:
        print(f'refuse: manifest missing {missing}'); sys.exit(2)
    t['state'] = 'LOCKED'
    t['locked_at'] = manifest.get('locked_at')
    t['arm'] = manifest['arm']
    # full SHA-256 is the identity of record; 16-char prefixes are indexes only (R3b 8.2)
    t['export_sha256'] = sha256_full(manifest['export'])
    t['baseline_sha256'] = sha256_full(manifest['baseline_export'])
    t['export_path'] = manifest['export']
    t['manifest'] = manifest
    json.dump(t, open(TASK, 'w'), indent=1)
    print('LOCKED', t['arm'], t['export_sha256'][:16], t['baseline_sha256'][:16])


def cmd_begin(args):
    """RUNNING: first FINAL simulate call registers consumption."""
    t = load_task()
    if t['state'] != 'LOCKED':
        print(f'refuse: state is {t["state"]}, begin needs LOCKED'); sys.exit(2)
    t['state'] = 'RUNNING'
    t['running_since'] = args.now
    t['completed'] = []          # seed x side entries finished
    json.dump(t, open(TASK, 'w'), indent=1)
    print('RUNNING — FINAL pool consumed as of', args.now)


def entry_key(req):
    """7.1: a FINAL task key binds at least export_sha256 (derived from the actual
    file, 16-char index), opponent_identity, panel, seed and side - seed x side
    alone is ambiguous across the 320 formal tasks."""
    return (f"{req.get('panel')}|{req.get('opponent_identity')}|{req.get('seed')}:"
            f"{req.get('side')}|{sha16(req['export'])}")


def cmd_resume_check(args):
    """Only unfinished entries of the SAME frozen manifest may be re-run.
    Recomputing a completed entry, switching arm/export/thresholds -> INVALID."""
    t = load_task()
    if t['state'] != 'RUNNING':
        print(f'refuse: resume check outside RUNNING ({t["state"]})'); sys.exit(2)
    req = json.load(open(args.request))
    key = entry_key(req)
    if key in t.get('completed', []):
        print(f'refuse: {key} already completed - recomputation forbidden'); sys.exit(2)
    if req.get('arm') != t['arm']:
        print('refuse: arm differs from the frozen manifest -> mark INVALID'); sys.exit(2)
    if sha256_full(req['export']) != t['export_sha256']:
        print('refuse: export FULL sha256 differs from the frozen manifest -> mark INVALID'); sys.exit(2)
    print('resume ok:', key)


def cmd_complete_entry(args):
    t = load_task()
    if t['state'] != 'RUNNING':
        print('refuse: not RUNNING'); sys.exit(2)
    key = args.key
    t.setdefault('completed', []).append(key)
    json.dump(t, open(TASK, 'w'), indent=1)
    print('completed', key)


def cmd_set_terminal(args):
    t = load_task()
    if t['state'] != 'RUNNING':
        print(f'refuse: terminal transition needs RUNNING, got {t["state"]}'); sys.exit(2)
    if args.terminal not in ('PASS', 'FAIL', 'INVALID'):
        print('refuse: terminal must be PASS|FAIL|INVALID'); sys.exit(2)
    t['state'] = args.terminal
    t['terminal_at'] = args.now
    t.setdefault('completed', []).append('__terminal__')
    json.dump(t, open(TASK, 'w'), indent=1)
    print('terminal', args.terminal)


REQUIRED_GATES = ('camper.fixed_bar', 'camper.non_degradation_pts', 'camper.non_degradation_falls',
                  'camper.G5', 'camper.parse_integrity',
                  'hard.fixed_bar', 'hard.non_degradation_pts', 'hard.non_degradation_falls',
                  'hard.G5', 'hard.parse_integrity',
                  'h2h.fixed_bar', 'h2h.parse_integrity')


def strict_bool(x, name, errs):
    """7.1 invariant: only real booleans count; 'false', 1, {} are invalid, not truthy."""
    if not isinstance(x, bool):
        errs.append(f'{name} is {type(x).__name__}, want bool (strict)')
        return False
    return x


def submit_allowed(task, admission):
    """Pure function over the admission record (P1-R3-08 / R3b 8.1). All inputs
    explicit; absence of evidence is a refusal, never a pass.
    8.1: the recompute is MANDATORY - the candidate export path comes from the
    LOCKED task itself and its FULL sha256 is re-derived here; there is no bypass."""
    errs = []
    required = ['owner_auto_submit', 'r5_authorized', 'selected_arm', 'arm_eligible',
                'selected_export_sha256', 'final_state', 'gate_verdicts', 'integrity_ok']
    missing = [k for k in required if k not in admission]
    if missing:
        return False, f'missing admission fields: {missing}'
    owner_ok = strict_bool(admission['owner_auto_submit'], 'owner_auto_submit', errs)
    r5_ok = strict_bool(admission['r5_authorized'], 'r5_authorized', errs)
    elig = strict_bool(admission['arm_eligible'], 'arm_eligible', errs)
    integ = strict_bool(admission['integrity_ok'], 'integrity_ok', errs)
    if errs:
        return False, 'strict-type violations: ' + '; '.join(errs)
    if not owner_ok:
        return False, 'owner auto-submit authorization not verified'
    if not r5_ok:
        return False, 'R5 execution authorization pending'
    if not admission['selected_arm']:
        return False, 'no arm selected (frozen lexicographic rule produced none)'
    if not elig:
        return False, 'selected arm not eligible (final+TS-best must both pass G1-G5)'
    # R3d-02: the authoritative FINAL terminal state is the TASK's, not the
    # admission's self-description. FAIL/INVALID/RUNNING must refuse even when the
    # admission claims PASS (the reviewer's three reproduced false-accepts).
    if task.get('state') != 'PASS':
        return False, f'authoritative FINAL task is not PASS (state {task.get("state")!r})'
    if admission.get('final_state') != task.get('state'):
        return False, f'FINAL state mismatch: admission {admission.get("final_state")!r} vs task {task.get("state")!r}'
    # 8.1 MANDATORY recompute: derive the candidate's FULL sha256 from the locked path
    export_path = task.get('export_path')
    if not export_path:
        return False, 'locked task has no export path'
    live_full = sha256_full(export_path)
    if live_full != task.get('export_sha256'):
        return False, 'recomputed export FULL sha256 differs from the frozen LOCKED manifest (file changed after lock)'
    if admission['selected_export_sha256'] != live_full:
        return False, 'declared selected export hash differs from the recomputed identity'
    # R3d-03/R3e-02: G-F rows are REQUIRED and must come from the production rebuild
    # (submit_executor rebuilds them from the locked records; admission-supplied rows
    # are refused so the data source cannot be self-described).
    gf = admission.get('gf_rows')
    if admission.get('gf_source') != 'rebuilt_from_locked_records':
        return False, 'gf_rows must carry gf_source=rebuilt_from_locked_records (production rebuild)'
    if not isinstance(gf, dict):
        return False, 'gf_rows (FINAL verdict rows) missing - G-F is not optional'
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from arm_admission import gf_green, FINAL_REQUIRED
    if set(gf) != set(FINAL_REQUIRED):
        return False, (f'gf_rows roster mismatch: missing={sorted(set(FINAL_REQUIRED) - set(gf))} '
                       f'extra={sorted(set(gf) - set(FINAL_REQUIRED))}')
    gf_ok, gf_refusal = gf_green(gf)
    if not gf_ok:
        return False, f'G-F not green: {gf_refusal[:3]}'
    gv = admission['gate_verdicts']          # dict name -> {pass_, provisional, inconclusive, verdict}
    if not isinstance(gv, dict):
        return False, 'gate_verdicts must be a mapping'
    names = set(gv)
    want = set(REQUIRED_GATES)
    if names != want:
        return False, (f'gate roster mismatch: missing={sorted(want - names)} '
                       f'extra={sorted(names - want)} (no vacuous all([]) pass)')
    if admission['final_state'] != 'PASS':
        return False, f'FINAL state {admission["final_state"]!r}'
    for name, v in gv.items():
        if v.get('pass_') is not True:
            return False, f'gate {name} not PASS'
        if v.get('provisional') or v.get('inconclusive') or v.get('verdict') not in (None, 'PASS'):
            return False, f'gate {name} is provisional/inconclusive/non-PASS'
    if not admission['integrity_ok']:
        return False, 'integrity violation recorded'
    return True, 'all positive conditions hold'


def cmd_submit_gate(args):
    t = load_task()
    admission = json.load(open(args.admission))
    if 'final_state' not in admission:
        admission['final_state'] = t.get('state')
    ok, why = submit_allowed(t, admission)
    print(json.dumps(dict(submit_allowed=ok, reason=why)))
    if ok and not args.dry_run:
        print('EXECUTING SUBMIT (auto authorization)')  # the actual duckbench submit call is invoked by the round runner, not the guard
    sys.exit(0 if ok else 1)


def main():
    import argparse
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest='cmd', required=True)
    p = sub.add_parser('lock'); p.add_argument('--manifest'); p.set_defaults(fn=cmd_lock)
    p = sub.add_parser('begin'); p.add_argument('--now'); p.set_defaults(fn=cmd_begin)
    p = sub.add_parser('resume-check'); p.add_argument('--request'); p.set_defaults(fn=cmd_resume_check)
    p = sub.add_parser('complete-entry'); p.add_argument('--seed', type=int); p.add_argument('--swapped', type=bool)
    p.set_defaults(fn=cmd_complete_entry)
    p = sub.add_parser('terminal'); p.add_argument('--terminal'); p.add_argument('--now'); p.set_defaults(fn=cmd_set_terminal)
    p = sub.add_parser('submit-gate'); p.add_argument('--admission'); p.add_argument('--dry-run', action='store_true')
    p.set_defaults(fn=cmd_submit_gate)
    a = ap.parse_args()
    a.fn(a)


if __name__ == '__main__':
    main()
