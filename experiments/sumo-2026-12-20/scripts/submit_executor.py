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
        cand_set = r5.get('approved_candidate_set')
        if not isinstance(cand_set, list) or task.get('arm') not in cand_set:
            r5_refusals.append(f'r5.approved_candidate_set {cand_set!r} does not include locked arm {task.get("arm")!r}')
        if r5.get('round') != 'sumo-he-2026-12-20':
            r5_refusals.append('r5.round is not this round')
    except OSError as e:
        r5_refusals.append(f'r5 binding input unreadable: {e}')
    if r5_refusals:
        admission['r5_bound'] = False
        admission['r5_binding_refusals'] = r5_refusals
    else:
        admission['r5_bound'] = True
    # R4d-03 (T32): authorization PROVENANCE with RECEIPT CONTENT CLOSURE.
    # The approval receipt is an independent file; its SHA256 is recomputed from the
    # receipt BYTES, and the receipt's own authorization fields must match the grant
    # (round, candidate set, contracts, owner_auto_submit, scope). A same-string
    # anchor entry or non-canonical string is refused.
    import re as _re
    _sha_ok = lambda v: type(v) is str and _re.fullmatch(r'[0-9a-f]{64}', v) is not None
    anchor_path = os.path.join(ROOT, 'contracts', 'authorization_anchor.json')
    receipt_path = os.path.join(ROOT, 'contracts', 'r5_approval_receipt.json')
    r5_receipt = r5.get('receipt_sha256')
    admission['r5_receipt_sha256'] = r5_receipt
    admission['authorization_anchor'] = dict(verified=False)
    anchor_ok = False
    receipt_ok = False
    try:
        if os.path.exists(anchor_path) and os.path.exists(receipt_path):
            raw_receipt = open(receipt_path, 'rb').read()
            actual_receipt_sha = __import__('hashlib').sha256(raw_receipt).hexdigest()
            rec_obj = json.loads(raw_receipt.decode('utf-8'))
            anchor = json.load(open(anchor_path))
            entries = anchor.get('approvals') or []
            hit = next((a for a in entries if isinstance(a, dict) and a.get('round') == 'R5'
                        and a.get('receipt_sha256') == actual_receipt_sha), None)
            anchor_ok = (hit is not None and hit.get('authorized') is True
                         and _sha_ok(r5_receipt) and r5_receipt == actual_receipt_sha)
            if isinstance(rec_obj, dict):
                fields_ok = (
                    rec_obj.get('review_round') == 'R5'
                    and rec_obj.get('experiment_id') == 'sumo-he-2026-12-20'
                    and rec_obj.get('approved_candidate_set') == r5.get('approved_candidate_set')
                    and rec_obj.get('approved_contract_sha256') == r5.get('experiment_contract_sha256')
                    and rec_obj.get('run_record_sha256') == r5.get('run_record_sha256')
                    and rec_obj.get('owner_auto_submit') is True
                    and isinstance(rec_obj.get('authorization_scope'), str)
                    and rec_obj.get('authorization_scope') == 'CTRL_and_R1_60min_each_then_auto_submit_if_all_gates_green')
                receipt_ok = bool(fields_ok)
            if anchor_ok and receipt_ok:
                admission['authorization_anchor'] = dict(verified=True, round='R5',
                                                         receipt_sha256=actual_receipt_sha,
                                                         approval_id=hit.get('approval_id'))
    except Exception:
        admission['authorization_anchor'] = dict(verified=False)
    admission['approved_candidate_set'] = r5.get('approved_candidate_set')
    # R4d-03 (T31): SELECTION scoring inputs recomputed from the ACTUAL input files
    # (via selection_inputs_manifest), and bound to the selection_result + export.
    admission['selection_scoring_inputs_sha256'] = None
    try:
        sinp = task.get('selection_inputs_manifest') or (task.get('manifest') or {}).get('selection_inputs_manifest')
        sinp_obj = json.load(open(sinp))
        items = sinp_obj.get('inputs')
        sys.path.insert(0, HERE)
        from selection_derive import canonical_opponent_identity, baseline_identity
        canon = []
        for it in items:
            role = it.get('role'); pth = it.get('path'); want = it.get('sha256')
            # R4f-01/R4g-01: ba60.baseline_export is an export DIRECTORY (strict type)
            actual = baseline_identity(pth) if role == 'ba60.baseline_export' else canonical_opponent_identity(pth)
            if not _sha_ok(want) or want != actual:
                raise ValueError(f'selection input {role} sha mismatch')
            canon.append((role, actual))
        recomputed = __import__('hashlib').sha256(json.dumps(sorted(canon), separators=(',', ':')).encode()).hexdigest()
        if recomputed == task.get('selection_scoring_inputs_sha256'):
            admission['selection_scoring_inputs_sha256'] = recomputed
    except Exception:
        admission['selection_scoring_inputs_sha256'] = None
    # R4d-03 (T31b): selected final export identity must equal the SELECTION input's
    # winning final export sha
    try:
        sel_in = {it['role']: it['sha256'] for it in json.load(open(task.get('selection_inputs_manifest') or ''))['inputs']}
        admission['selected_final_export_from_selection'] = sel_in.get(f"{task.get('arm')}.final_export")
    except Exception:
        admission['selected_final_export_from_selection'] = None
    # R4c-C (T20/T21): the SELECTION record is AUTHORITATIVE from disk only. Purge
    # any admission-supplied selection_result first; a missing/corrupt/non-object
    # file refuses outright - never falls back to self-description.
    admission.pop('selection_result', None)
    admission.pop('selection_result_error', None)
    admission.pop('selection_result_sha256', None)
    sel_path = os.path.join(ROOT, 'contracts', 'selection_result.json')
    try:
        with open(sel_path, 'rb') as f:
            sel_raw = f.read()
        sel = json.loads(sel_raw.decode('utf-8'))
        if not isinstance(sel, dict) or not isinstance(sel.get('arms'), dict):
            raise ValueError('selection_result is not an object with arms')
    except Exception as e:
        print(json.dumps(dict(submit_allowed=False,
                              reason=f'authoritative selection unavailable: {type(e).__name__}',
                              dry_run=dry, submit_calls=0)))
        sys.exit(1)
    admission['selection_result'] = sel
    admission['selection_result_sha256'] = __import__('hashlib').sha256(sel_raw).hexdigest()
    # R4c-C: post-selection DERIVED authorization (deterministic from the frozen
    # SELECTION rule + locked export + locked selection identity). R5 authorizes the
    # experiment and candidate set; the derived authorization binds the chosen arm.
    try:
        from arm_admission import select_arm
        derived_sel, _cands, _why = select_arm(sel['arms'])
    except Exception:
        derived_sel = None
    ok_derived = (derived_sel is not None
                  and derived_sel == task.get('arm')
                  and task.get('selected_arm') == derived_sel
                  and admission['selection_result_sha256'] == task.get('selection_result_sha256')
                  and task.get('selected_final_export_sha256') == task.get('export_sha256'))
    admission['derived_authorization_ok'] = bool(ok_derived)
    admission['derived_selected_arm'] = derived_sel
    admission['derived_selected_export_sha256'] = task.get('export_sha256')
    if admission.get('r5_bound') is not True:
        # force the gate to refuse with the binding reasons
        admission['r5_authorized'] = False
    sys.path.insert(0, HERE)
    # R4d-02: the PRODUCTION path rebuilds G-F from the REGISTERED result files
    # (outputs produced after LOCK), never from pre-lock frozen paths.
    from final_task_guard import registered_group_paths
    runs = registered_group_paths(task)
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
                 selection_sha256=admission.get('selection_result_sha256'),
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
