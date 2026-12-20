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
import json, os, sys, hashlib, tempfile, fcntl, contextlib, uuid

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
TASK = os.path.join(ROOT, 'contracts', 'final_task.json')
# R4-06: every state update is a transaction: exclusive flock, read+validate the
# old state, validate the legal transition, write a same-dir temp file, os.replace,
# fsync, unlock. No direct overwrite; concurrent writers cannot lose updates.
LOCKFILE = TASK + '.lock'
TASKS_FROZEN = os.path.join(ROOT, 'contracts', 'final_tasks.json')


@contextlib.contextmanager
def _task_tx():
    d = os.path.dirname(TASK) or '.'
    os.makedirs(d, exist_ok=True)
    with open(LOCKFILE, 'a+') as lf:
        fcntl.flock(lf.fileno(), fcntl.LOCK_EX)
        try:
            yield
        finally:
            fcntl.flock(lf.fileno(), fcntl.LOCK_UN)


def _read_task_raw():
    if not os.path.exists(TASK):
        return dict(state='UNOPENED')
    # R4-06: a truncated/corrupt task file is a clean refusal, never a traceback
    try:
        with open(TASK, 'rb') as f:
            raw = f.read()
        t = json.loads(raw.decode('utf-8'))
        if not isinstance(t, dict):
            raise ValueError('task file is not a JSON object')
        return t
    except Exception as e:
        print(f'refuse: final_task state unreadable/corrupt (R4-06): {type(e).__name__}')
        sys.exit(2)


def _write_task_atomic(t):
    d = os.path.dirname(TASK) or '.'
    fd, tmp = tempfile.mkstemp(dir=d, prefix='.final_task.', suffix='.tmp')
    try:
        with os.fdopen(fd, 'w') as f:
            json.dump(t, f, indent=1)
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp, TASK)
    finally:
        if os.path.exists(tmp):
            try: os.unlink(tmp)
            except OSError: pass


def _frozen_keys():
    try:
        d = json.load(open(TASKS_FROZEN))
        ks = d.get('keys')
        if isinstance(ks, list) and len(ks) == d.get('total') == 320 and len(set(ks)) == 320:
            return set(ks)
    except Exception:
        pass
    return None


def _execution_instance_alive(t):
    """R4-03: the execution instance bound at begin/launch. A terminal status or a
    completed-entry list is only valid if it belongs to THIS bound instance."""
    inst = t.get('execution_instance')
    if not isinstance(inst, dict) or not inst.get('id'):
        return False
    run_dir = inst.get('run_dir')
    if not run_dir or not os.path.isdir(run_dir):
        return False
    return True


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
    return _read_task_raw()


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
    # R4-04: bind the FULL identities at lock time: candidate + baseline export
    # full sha256 (already), baseline path, and every final input the manifest names.
    t['baseline_path'] = manifest['baseline_export']
    final_runs = manifest.get('final_runs') or {}
    t['final_inputs_sha256'] = {k: sha256_full(v) for k, v in final_runs.items()}
    _write_task_atomic(t)
    print('LOCKED', t['arm'], t['export_sha256'][:16], t['baseline_sha256'][:16])


def cmd_begin(args):
    """RUNNING: first FINAL simulate call registers consumption."""
    t = load_task()
    if t['state'] != 'LOCKED':
        print(f'refuse: state is {t["state"]}, begin needs LOCKED'); sys.exit(2)
    t['state'] = 'RUNNING'
    t['running_since'] = args.now
    t['completed'] = []          # seed x side entries finished
    # R4-03/04: bind the execution instance (run_dir + attempt id) at begin; the
    # status/results of a different instance cannot complete this FINAL run.
    run_dir = getattr(args, 'run_dir', None) or t.get('manifest', {}).get('final_run_dir')
    t['execution_instance'] = dict(id=uuid.uuid4().hex, run_dir=run_dir,
                                   bound_at=args.now,
                                   export_sha256=t.get('export_sha256'))
    _write_task_atomic(t)
    print('RUNNING — FINAL pool consumed as of', args.now)


def entry_key(req):
    """R4-05: the canonical FINAL task key = panel|role|opponent|seed:side - the
    SAME 4-field form as the frozen 320-key roster (contracts/final_tasks.json).
    The export identity is NOT in the key: it is bound separately by the LOCKED
    export_sha256 / the resume-check full-sha comparison."""
    return (f"{req.get('panel')}|{req.get('role', 'candidate')}|{req.get('opponent_identity')}|"
            f"{req.get('seed')}:{req.get('side')}")


def cmd_resume_check(args):
    """Only unfinished entries of the SAME frozen manifest may be re-run.
    Recomputing a completed entry, switching arm/export/thresholds -> INVALID."""
    t = load_task()
    if t['state'] != 'RUNNING':
        print(f'refuse: resume check outside RUNNING ({t["state"]})'); sys.exit(2)
    req = json.load(open(args.request))
    key = entry_key(req)
    fk = _frozen_keys()
    if fk is None:
        print('refuse: frozen task roster unavailable/corrupt'); sys.exit(2)
    if key not in fk:
        print(f'refuse: key {key!r} is not a frozen FINAL task key -> INVALID'); sys.exit(2)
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
    # R4-05: a complete-entry key MUST be one of the 320 frozen task keys (the
    # R4-T05 false-accept was arbitrary unpinned keys / a zero-task PASS).
    fk = _frozen_keys()
    if fk is None:
        print('refuse: frozen task roster unavailable/corrupt'); sys.exit(2)
    if key not in fk:
        print(f'refuse: key {key!r} is not a frozen FINAL task key -> INVALID'); sys.exit(2)
    if key in t.get('completed', []):
        print(f'refuse: key {key} already completed (duplicate complete-entry)'); sys.exit(2)
    # R4-04: register the actual result file identity (full sha256) for this key;
    # the submit gate recomputes it from disk - a replaced result file refuses.
    res = getattr(args, 'result', None)
    if not res:
        print('refuse: complete-entry needs --result <actual final run record path>'); sys.exit(2)
    rsha = sha256_full(res)
    if rsha.startswith('FILE_MISSING_'):
        print(f'refuse: result file missing/unreadable: {res}'); sys.exit(2)
    # the result record must carry this task key (proves the file contains the task)
    try:
        rec = json.load(open(res))
        eps = rec['match']['episodes'] if 'match' in rec else rec['episodes']
        keys_in = {f"{e.get('seed')}:{'b' if e.get('swapped') else 'a'}" for e in eps}
        want_seed_side = key.rsplit('|', 1)[-1]
        if want_seed_side not in keys_in:
            print(f'refuse: result record {res} does not contain task {key}'); sys.exit(2)
    except SystemExit:
        raise
    except Exception as e:
        print(f'refuse: result record unreadable/corrupt ({type(e).__name__}): {res}'); sys.exit(2)
    t.setdefault('completed', []).append(key)
    t.setdefault('result_files', {})[key] = dict(path=os.path.abspath(res), sha256=rsha)
    _write_task_atomic(t)
    print('completed', key)


def cmd_set_terminal(args):
    t = load_task()
    if t['state'] != 'RUNNING':
        print(f'refuse: terminal transition needs RUNNING, got {t["state"]}'); sys.exit(2)
    if args.terminal not in ('PASS', 'FAIL', 'INVALID'):
        print('refuse: terminal must be PASS|FAIL|INVALID'); sys.exit(2)
    if args.terminal == 'PASS':
        # R4-05: PASS is DERIVED from evidence, not declared: exactly the frozen
        # 320 task keys must be complete, all unique, and the execution instance
        # must be bound. RUNNING/0, 319/320 or any foreign key -> refuse.
        fk = _frozen_keys()
        if fk is None:
            print('refuse: frozen task roster unavailable/corrupt'); sys.exit(2)
        got = t.get('completed', [])
        if len(got) != len(set(got)):
            print('refuse: duplicate completed keys -> PASS refused'); sys.exit(2)
        if set(got) != fk:
            print(f'refuse: PASS needs exactly the {len(fk)} frozen keys complete '
                  f'(got {len(set(got))} unique)'); sys.exit(2)
        if not _execution_instance_alive(t):
            print('refuse: PASS needs a bound execution instance (R4-03)'); sys.exit(2)
    t['state'] = args.terminal
    t['terminal_at'] = args.now
    t['terminal_based_on'] = dict(completed_unique=len(set(t.get('completed', []))))
    _write_task_atomic(t)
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
                'selected_export_sha256', 'final_state', 'gate_verdicts', 'integrity_ok',
                'r5_bound', 'selection_result']
    missing = [k for k in required if k not in admission]
    if missing:
        return False, f'missing admission fields: {missing}'
    owner_ok = strict_bool(admission['owner_auto_submit'], 'owner_auto_submit', errs)
    r5_ok = strict_bool(admission['r5_authorized'], 'r5_authorized', errs)
    r5_bound_ok = strict_bool(admission['r5_bound'], 'r5_bound', errs)
    elig = strict_bool(admission['arm_eligible'], 'arm_eligible', errs)
    integ = strict_bool(admission['integrity_ok'], 'integrity_ok', errs)
    if errs:
        return False, 'strict-type violations: ' + '; '.join(errs)
    if not owner_ok:
        return False, 'owner auto-submit authorization not verified'
    if not r5_ok:
        return False, 'R5 execution authorization pending'
    if not r5_bound_ok:
        return False, 'R5 authorization not bound to this execution (r5_bound)'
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
    # R4-04: symmetric baseline identity + all FINAL input files recomputed from disk
    base_path = task.get('baseline_path') or (task.get('manifest') or {}).get('baseline_export')
    if base_path:
        live_base = sha256_full(base_path)
        if live_base != task.get('baseline_sha256'):
            return False, 'recomputed baseline export FULL sha256 differs from the frozen LOCKED manifest (file changed after lock)'
    fin = task.get('manifest', {}).get('final_runs') or {}
    locked_in = task.get('final_inputs_sha256') or {}
    for k, pth in fin.items():
        if locked_in.get(k) != sha256_full(pth):
            return False, f'FINAL input {k} changed after LOCK (recomputed sha256 differs)'
    # R4-05: every frozen 320 key must have a completed entry with a result file whose
    # identity still matches what was registered at complete-entry time.
    fk = _frozen_keys()
    if fk is None:
        return False, 'frozen task roster unavailable/corrupt'
    done_list = task.get('completed', [])
    if len(done_list) != len(set(done_list)) or set(done_list) != fk:
        return False, (f'FINAL completion set != frozen 320 keys '
                       f'(got {len(set(done_list))} unique, need {len(fk)}; '
                       f'missing={len(fk - set(done_list))}, extra={len(set(done_list) - fk)})')
    rf = task.get('result_files') or {}
    for k in done_list:
        ent = rf.get(k)
        if not isinstance(ent, dict) or not ent.get('path') or not ent.get('sha256'):
            return False, f'completed key {k} has no registered result file identity'
        if sha256_full(ent['path']) != ent['sha256']:
            return False, f'result file for {k} changed after completion (sha256 differs)'
    # R4-05: PASS/cert terminal must have been derived on the full set
    if task.get('terminal_based_on', {}).get('completed_unique') != len(fk):
        return False, 'terminal was not derived on the complete 320-key set'
    # R4-07: selected arm must equal the frozen LOCKED arm
    if admission.get('selected_arm') != task.get('arm'):
        return False, f'selected_arm {admission.get("selected_arm")!r} != locked arm {task.get("arm")!r}'
    # R4-07: SELECTION eligibility must be independently re-derived, not self-described:
    # admission carries the frozen selection record {arms: {...}} and the helper
    # recomputes eligibility + the frozen lexicographic choice from it.
    sel = admission.get('selection_result')
    if not isinstance(sel, dict) or not isinstance(sel.get('arms'), dict):
        return False, 'selection_result (frozen SELECTION scoring artifact) missing - eligibility not re-derived'
    try:
        from arm_admission import select_arm
        derived_sel, cands, why = select_arm(sel['arms'])
    except Exception as e:
        return False, f'selection_result invalid: {type(e).__name__}'
    if derived_sel != admission['selected_arm']:
        return False, f'selection_result re-derivation picked {derived_sel!r}, admission claims {admission["selected_arm"]!r}'
    if sel['arms'].get(admission['selected_arm'], {}).get('eligible') is not True:
        return False, 'selection_result says the selected arm is not eligible'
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
    p = sub.add_parser('complete-entry'); p.add_argument('--key', required=True)
    p.add_argument('--result', required=True)
    p.set_defaults(fn=cmd_complete_entry)
    p = sub.add_parser('terminal'); p.add_argument('--terminal'); p.add_argument('--now'); p.set_defaults(fn=cmd_set_terminal)
    p = sub.add_parser('submit-gate'); p.add_argument('--admission'); p.add_argument('--dry-run', action='store_true')
    p.set_defaults(fn=cmd_submit_gate)
    a = ap.parse_args()
    with _task_tx():
        a.fn(a)


if __name__ == '__main__':
    main()
