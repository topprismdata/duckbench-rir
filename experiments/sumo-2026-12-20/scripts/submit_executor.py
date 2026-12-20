#!/usr/bin/env python3
"""The ONLY submission entry for the sumo H-E round (P1-R3-08 8.4).

Every real `duckbench submit sumo` call MUST go through here: the executor
re-runs submit_allowed (which recomputes the candidate export's FULL sha256
from the locked path) and only then invokes the CLI. A dry-run counts and
reports submit calls without making one. There is no bypass variant: a
submitters.txt ledger records every executed call; anything that would skip
the gate is, by construction, not this script.

R3b 8.4 honest status: until R5 authorisation lands in
contracts/r5_authorization.json, this executor refuses (the authorisation
fields are read from there, never from CLI arguments).
"""
import json, os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
TASK = os.path.join(ROOT, 'contracts', 'final_task.json')
R5 = os.path.join(ROOT, 'contracts', 'r5_authorization.json')
ADMISSION = os.path.join(ROOT, 'contracts', 'submission_admission.json')


def main():
    dry = '--dry-run' in sys.argv
    task = json.load(open(TASK)) if os.path.exists(TASK) else dict(state='UNOPENED')
    admission = json.load(open(ADMISSION)) if os.path.exists(ADMISSION) else {}
    # R3d-05: authorisations come ONLY from the frozen R5 record, injected as RAW
    # values (no bool() coercion) and OVERWRITTEN (admission cannot override the
    # authoritative source). A missing R5 record refuses.
    if not os.path.exists(R5):
        print(json.dumps(dict(submit_allowed=False, reason='no r5_authorization.json: not authorized',
                              dry_run=dry, submit_calls=0)))
        sys.exit(1)
    r5 = json.load(open(R5))
    admission['r5_authorized'] = r5.get('authorized') is True
    admission['owner_auto_submit'] = r5.get('owner_auto_submit') is True
    # R4-07: the authorization must be BOUND to this execution, not two loose booleans:
    # approved record sha + experiment/contract sha must equal the live frozen record,
    # and the approved arm must be the locked arm. Mismatch -> refuse.
    r5_refusals = []
    try:
        rec_sha = __import__('hashlib').sha256(open(os.path.join(ROOT, 'run_record.json'), 'rb').read()).hexdigest()
        exp_sha = __import__('hashlib').sha256(open(os.path.join(ROOT, 'contracts', 'experiment_contract.json'), 'rb').read()).hexdigest()
        gate_sha = __import__('hashlib').sha256(open(os.path.join(ROOT, 'contracts', 'gate_contract.json'), 'rb').read()).hexdigest()
        if r5.get('run_record_sha256') != rec_sha:
            r5_refusals.append('r5.run_record_sha256 != live run_record.json sha256')
        if r5.get('experiment_contract_sha256') != exp_sha:
            r5_refusals.append('r5.experiment_contract_sha256 != live experiment_contract.json sha256')
        if r5.get('gate_contract_sha256') != gate_sha:
            r5_refusals.append('r5.gate_contract_sha256 != live gate_contract.json sha256')
        if r5.get('approved_arm') != task.get('arm'):
            r5_refusals.append(f'r5.approved_arm {r5.get("approved_arm")!r} != locked arm {task.get("arm")!r}')
        if r5.get('round') != 'sumo-he-2026-12-20':
            r5_refusals.append('r5.round is not this round')
    except OSError as e:
        r5_refusals.append(f'r5 binding input unreadable: {e}')
    if r5_refusals:
        admission['r5_bound'] = False
        admission['r5_binding_refusals'] = r5_refusals
    else:
        admission['r5_bound'] = True
    # R4-07: the SELECTION record (frozen scoring artifact) is passed through to
    # submit_allowed, which RE-DERIVES eligibility + selected arm from it; the
    # admission cannot self-describe eligibility.
    sel_path = os.path.join(ROOT, 'contracts', 'selection_result.json')
    if os.path.exists(sel_path):
        try:
            admission['selection_result'] = json.load(open(sel_path))
        except Exception as e:
            admission['selection_result_error'] = type(e).__name__
    if admission.get('r5_bound') is not True:
        # force the gate to refuse with the binding reasons
        admission['r5_authorized'] = False
    sys.path.insert(0, HERE)
    # R3e-02 (reviewer 5, plan A): the PRODUCTION path rebuilds the G-F rows from the
    # locked task's actual FINAL run records - admission cannot supply them.
    runs = task.get('manifest', {}).get('final_runs') or {}
    if runs:
        sys.path.insert(0, HERE)
        from score_panel import score_run
        from arm_admission import gf_verdicts
        fp = {p: score_run(runs[f'{p}.cand']) for p in ('camper', 'hard', 'h2h')}
        bp = {p: score_run(runs[f'{p}.base']) for p in ('camper', 'hard')}
        frozen = json.load(open(os.path.join(ROOT, 'contracts', 'final_tasks.json')))['keys']
        frozen_keys = {}
        for panel in ('camper', 'hard', 'h2h'):
            role = 'candidate'
            frozen_keys[panel] = [k.split('|', 3)[3] for k in frozen
                                  if k.startswith(f'{panel}|{role}|')]
        admission['gf_rows'] = gf_verdicts(fp, bp, frozen_keys=frozen_keys)
        admission['gf_source'] = 'rebuilt_from_locked_records'
    else:
        admission['gf_rows_missing_reason'] = 'final_runs not yet recorded (FINAL not run)'
        admission['gf_rows'] = None
    from final_task_guard import submit_allowed
    ok, why = submit_allowed(task, admission)
    print(json.dumps(dict(submit_allowed=ok, reason=why, dry_run=dry, submit_calls=0)))
    if not ok:
        print('submit calls executed: 0')
        sys.exit(1)
    if dry:
        print('dry-run: submit calls executed: 0 (gate passed; real call withheld)')
        return
    # R4-07: one-shot submission claim BEFORE the external call. O_EXCL: a second
    # invocation (or a retry after an unclear outcome) refuses; no auto-retry.
    claim_path = os.path.join(ROOT, 'contracts', 'submission_claim.json')
    claim = dict(claim_id=__import__('uuid').uuid4().hex,
                 claimed_at=__import__('time').strftime('%Y-%m-%dT%H:%M:%SZ', __import__('time').gmtime()),
                 export_sha256=task['export_sha256'],
                 final_state=task.get('state'), terminal_at=task.get('terminal_at'),
                 selection_sha256=(__import__('hashlib').sha256(open(sel_path, 'rb').read()).hexdigest()
                                   if os.path.exists(sel_path) else None),
                 r5_sha256=__import__('hashlib').sha256(open(R5, 'rb').read()).hexdigest(),
                 state='INTENT')
    try:
        fd = os.open(claim_path, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o644)
    except FileExistsError:
        prev = json.load(open(claim_path))
        print(json.dumps(dict(submit_allowed=False,
                              reason=f'submission already claimed (state={prev.get("state")}) - manual verification required, no auto-retry',
                              prior_claim=prev.get('claim_id'), dry_run=dry, submit_calls=0)))
        if not dry:
            sys.exit(1)
        return
    with os.fdopen(fd, 'w') as f:
        json.dump(claim, f, indent=1)
        f.flush(); os.fsync(f.fileno())
    cmd = ['duckbench', 'submit', 'sumo', task['export_path']]
    print('EXECUTING:', ' '.join(cmd))
    try:
        r = subprocess.run(cmd)
    except Exception as e:
        claim['state'] = 'UNKNOWN_MANUAL_VERIFY'
        claim['error'] = f'{type(e).__name__}: {e}'
        json.dump(claim, open(claim_path, 'w'), indent=1)
        print(json.dumps(dict(submit_allowed=False, reason='submit raised - outcome UNKNOWN, manual verification required, no auto-retry')))
        sys.exit(1)
    claim['state'] = 'EXECUTED'
    claim['rc'] = r.returncode
    json.dump(claim, open(claim_path, 'w'), indent=1)
    ledger = os.path.join(ROOT, 'contracts', 'submitters.txt')
    with open(ledger, 'a') as f:
        f.write(json.dumps(dict(at=task.get('terminal_at'), export=task['export_sha256'], rc=r.returncode,
                                claim_id=claim['claim_id'])) + '\n')


if __name__ == '__main__':
    main()
