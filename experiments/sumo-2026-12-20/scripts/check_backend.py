#!/usr/bin/env python3
"""Post-run backend + completion check (R3e-03).

Verdicts:
  OK                     MLX, no fallback, stopped_by == 'minutes', int steps > 0
  ABNORMAL_STOP          MLX fine but the run did not stop by the minutes budget
  INVALID_BACKEND_DRIFT  learner != mlx, or fallback marker missing/non-None

Both non-OK verdicts stop the launch chain (stage-r1 treats any non-zero exit as refusal).
Usage: check_backend.py <run_dir>  -> JSON verdict; non-zero exit on any refusal.
"""
import json, os, sys

run = sys.argv[1]
s = json.load(open(os.path.join(run, 'summary.json')))
checks = dict(
    learner_is_mlx=s.get('learner') == 'mlx',
    fallback_key_present='mlx_fallback' in s,
    fallback_is_none=s.get('mlx_fallback', 'MISSING') is None,
    # R3d F04: stopped_reason must actually PARTICIPATE in the verdict
    completed_minutes=s.get('stopped_by') == 'minutes',
    has_steps=type(s.get('steps')) is int and s['steps'] > 0,
)
if not checks['learner_is_mlx'] or not checks['fallback_key_present'] or not checks['fallback_is_none']:
    verdict, code = 'INVALID_BACKEND_DRIFT', 2
elif not (checks['completed_minutes'] and checks['has_steps']):
    verdict, code = 'ABNORMAL_STOP', 3
else:
    verdict, code = 'OK', 0
print(json.dumps(dict(run=run, verdict=verdict, checks=checks)))
sys.exit(code)
