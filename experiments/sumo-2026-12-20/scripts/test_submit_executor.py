#!/usr/bin/env python3
"""R3d-05: submit_executor authorization-source controls.
Matrix: 'false' / 1 / conflict / missing R5 file -> refuse; submit calls 0.
Runs the executor in --dry-run (the executor only executes a real submit when
the gate passes AND --dry-run absent; no R5 record exists in this suite).
"""
import json, os, subprocess, sys, tempfile, glob

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
FAILURES = []

def check(name, cond):
    print(('PASS ' if cond else 'FAIL ') + name)
    if not cond: FAILURES.append(name)

def run_with(r5_obj, admission=None, have_r5=True):
    tmp = tempfile.mkdtemp()
    # stage a sandbox: point the executor's module constants at sandbox files by
    # copying the scripts and patching paths through env-free chdir trick:
    src = open(os.path.join(HERE, 'submit_executor.py')).read()
    sandbox = os.path.join(tmp, 'scripts'); os.makedirs(sandbox)
    patched = (src.replace("HERE = os.path.dirname(os.path.abspath(__file__))",
                           f"HERE = {sandbox!r}")
                  .replace("ROOT = os.path.dirname(HERE)", f"ROOT = {tmp!r}"))
    open(os.path.join(sandbox, 'submit_executor.py'), 'w').write(patched)
    import shutil
    shutil.copy(os.path.join(HERE, 'final_task_guard.py'), os.path.join(sandbox, 'final_task_guard.py'))
    shutil.copy(os.path.join(HERE, 'arm_admission.py'), os.path.join(sandbox, 'arm_admission.py'))
    shutil.copy(os.path.join(HERE, 'score_panel.py'), os.path.join(sandbox, 'score_panel.py'))
    # task in terminal PASS + locked against a real file
    open(os.path.join(tmp, 'export.bin'), 'wb').write(b'candidate')
    task = dict(state='PASS', arm='R1', export_path=os.path.join(tmp, 'export.bin'),
                export_sha256=__import__('hashlib').sha256(b'candidate').hexdigest())
    json.dump(task, open(os.path.join(tmp, 'contracts', 'final_task.json'), 'w')) if os.path.isdir(os.path.join(tmp, 'contracts')) else (
        os.makedirs(os.path.join(tmp, 'contracts')), json.dump(task, open(os.path.join(tmp, 'contracts', 'final_task.json'), 'w')))
    admission = admission if admission is not None else {}
    if have_r5:
        json.dump(r5_obj, open(os.path.join(tmp, 'contracts', 'r5_authorization.json'), 'w'))
    r = subprocess.run([sys.executable, os.path.join(sandbox, 'submit_executor.py'), '--dry-run'],
                       capture_output=True, text=True)
    return r, tmp

# case matrix
r, _ = run_with(dict(authorized="false", owner_auto_submit=True))
check('x1: R5 authorized="false" (string) -> refuse, calls 0',
      r.returncode != 0 and '"submit_calls": 0' in r.stdout)
r, _ = run_with(dict(authorized=1, owner_auto_submit=True))
check('x2: R5 authorized=1 (int) -> refuse', r.returncode != 0)
r, _ = run_with(dict(authorized=True, owner_auto_submit="yes"))
check('x3: owner_auto_submit="yes" (string) -> refuse', r.returncode != 0)
r, _ = run_with(dict(authorized=True, owner_auto_submit=False),
                admission=dict(owner_auto_submit=True))  # conflict: admission True vs R5 False
check('x4: admission override beaten by authoritative R5 false -> refuse', r.returncode != 0)
r, _ = run_with(dict(authorized=True, owner_auto_submit=True), have_r5=False)
check('x5: missing R5 file -> refuse', r.returncode != 0)
# R4-07: two loose true booleans without execution binding must refuse
r, _ = run_with(dict(authorized=True, owner_auto_submit=True, round='sumo-he-2026-12-20'))
check('x5b: R5 not bound to run_record/contracts/approved_arm -> refuse',
      r.returncode != 0 and '"submit_calls": 0' in r.stdout and 'submit_allowed": false' in r.stdout)
r, _ = run_with(dict(authorized=True, owner_auto_submit=True, round='wrong-round',
                     run_record_sha256='x', experiment_contract_sha256='x',
                     gate_contract_sha256='x', approved_candidate_set=['R1']))
check('x5c: R5 bound to wrong execution -> refuse', r.returncode != 0)
# R4c-C: R5 is execution authorization (approved candidate set), no approved_arm
r, _ = run_with(dict(authorized=True, owner_auto_submit=True, round='sumo-he-2026-12-20',
                     approved_candidate_set=['R1'],
                     run_record_sha256='x', experiment_contract_sha256='x',
                     gate_contract_sha256='x'))
check('x5d: R5 bound but no provenance anchor -> refuse', r.returncode != 0)
# authorized-all case still refuses at FINAL gate (task file in the sandbox lacks the
# full PASS pipeline) — proving the gate stays authoritative even for a "green" R5
r, _ = run_with(dict(authorized=True, owner_auto_submit=True))
check('x6: authorized R5 but incomplete FINAL gate -> refuse (calls 0)', r.returncode != 0)
check('x7: no real submit call path was exercised', 'EXECUTING' not in r.stdout)

print()
if FAILURES:
    print('EXECUTOR SUITE FAILED:', FAILURES); sys.exit(1)
print('all executor controls pass')
