#!/usr/bin/env python3
"""Identity freeze/verify authority (R3h): SINGLE entry for the sumo round's
run_record lifecycle.

Modes:
  --create S1   first freeze ONLY: refuses if a record already exists, refuses
                S1 != 1201 (F07), refuses MISSING identity inputs BEFORE writing (F13)
  (no mode)     verify: refuses missing record, refuses S1 != 1201 (F10), refuses
                MISSING inputs (F13), refuses hash drift (F08)

SUMO_RUN_RECORD env re-points the record (dry-run preview / tests); the formal
record is experiments/sumo-2026-12-20/run_record.json.
Exit codes: 0 ok/created, 2 refusal.
"""
import os, tempfile
import json, hashlib, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
EXP = os.path.dirname(HERE)
KIT = os.path.abspath(os.path.join(EXP, '..', '..', 'duck-rl'))
RECORD = os.environ.get('SUMO_RUN_RECORD', os.path.join(EXP, 'run_record.json'))
SIGNED_S1 = 1201

def full(p):
    """Full sha256, or None when the input is missing/unreadable (callers refuse)."""
    try:
        return hashlib.sha256(open(p, 'rb').read()).hexdigest()
    except OSError:
        return None

def current():
    return dict(
        ctrl_config_sha256=full(os.path.join(KIT, 'configs/sumo/board_aligned.py')),
        r1_config_sha256=full(os.path.join(KIT, 'configs/sumo/raw_host.py')),
        program_sha256=full(os.path.join(KIT, 'programs/sumo-roles.json')),
        gate_contract_sha256=full(os.path.join(EXP, 'contracts/gate_contract.json')),
        experiment_contract_sha256=full(os.path.join(EXP, 'contracts/experiment_contract.json')),
        seed_registry_sha256=full(os.path.join(EXP, 'contracts/seed_registry.json')),
        runtime_identity_sha256=full(os.path.join(EXP, 'contracts/runtime_identity.json')),
    )

def missing_inputs(cur):
    return [k for k, v in cur.items() if v is None]

def main():
    cur = current()
    missing = missing_inputs(cur)
    argv = sys.argv[1:]
    creating = '--create' in argv
    if creating:
        s1 = int(argv[argv.index('--create') + 1])
        if s1 != SIGNED_S1:
            print(json.dumps(dict(refused=True, reason=f'first-freeze S1={s1} != signed {SIGNED_S1} (F07)')))
            return 2
        if os.path.exists(RECORD):
            print(json.dumps(dict(refused=True, reason='run_record already frozen (immutable)')))
            return 2
        if missing:
            # F13: refuse BEFORE writing anything
            print(json.dumps(dict(refused=True, reason='identity inputs missing on disk (F13)',
                                  missing=missing)))
            return 2
        rec = dict(S1=s1, frozen_at='dry-run' if os.environ.get('SUMO_RUN_RECORD') else 'formal', **cur)
        # R4-06: atomic write - a partial/interrupted write must never leave a
        # readable-but-corrupt frozen record. tmp + os.replace is atomic on POSIX.
        fd, tmp = tempfile.mkstemp(dir=os.path.dirname(RECORD) or '.', prefix='.run_record.', suffix='.tmp')
        with os.fdopen(fd, 'w') as f:
            json.dump(rec, f, indent=1)
        os.replace(tmp, RECORD)
        print(json.dumps(dict(created=True, s1=s1, record=RECORD)))
        return 0
    # verify mode
    if not os.path.exists(RECORD):
        print(json.dumps(dict(refused=True, reason='no frozen run_record — run the freeze first')))
        return 2
    if missing:
        print(json.dumps(dict(refused=True, reason='identity inputs missing on disk (F13)',
                              missing=missing)))
        return 2
    # R4-06: a truncated / non-UTF8 / non-object frozen record must REFUSE cleanly
    # (never crash-trace or be read as some accidental subset).
    try:
        with open(RECORD, 'rb') as f:
            raw = f.read()
        rec = json.loads(raw.decode('utf-8'))
        if not isinstance(rec, dict):
            raise ValueError('record is not a JSON object')
    except Exception as e:
        print(json.dumps(dict(refused=True, reason=f'frozen run_record unreadable/corrupt (R4-06): {type(e).__name__}')))
        return 2
    if type(rec.get('S1')) is not int or rec['S1'] != SIGNED_S1:
        print(json.dumps(dict(refused=True, reason=f'frozen S1 is not signed S1={SIGNED_S1} (F10)')))
        return 2
    # R4-01/04 (substitution): a PREVIEW record (frozen_at == 'dry-run') is byte-identical
    # to a formal one except this field. Verify MUST refuse it: a formal stage may only
    # consume a record that was frozen by the formal first-freeze (frozen_at = 'formal'
    # or a real ISO timestamp), never a preview record copied over the formal path.
    fa = rec.get('frozen_at')
    if not isinstance(fa, str) or fa.strip() == '':
        print(json.dumps(dict(refused=True, reason='frozen record provenance invalid (R4-01/04)')))
        return 2
    if fa == 'dry-run':
        # Preview records are only legal inside the isolated --dry-run path, which
        # is the ONLY caller that exports SUMO_RUN_RECORD (formal stages refuse any
        # override). A preview record copied to the formal path has no env -> refuse.
        if os.environ.get('SUMO_RUN_RECORD', '') == '':
            print(json.dumps(dict(refused=True, reason='frozen record provenance is preview (R4-01/04) - formal stages require a formal freeze')))
            return 2
    drift = {k: dict(frozen=rec.get(k), current=v) for k, v in cur.items() if rec.get(k) != v}
    if drift:
        print(json.dumps(dict(refused=True, reason='identity drift (F08)', drift=drift)))
        return 2
    print(json.dumps(dict(identity_ok=True)))
    return 0

if __name__ == '__main__':
    sys.exit(main())
