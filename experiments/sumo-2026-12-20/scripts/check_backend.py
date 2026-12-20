#!/usr/bin/env python3
"""Post-run backend check (R3b P1-R3-06 boundary): refuses anything but a clean MLX run.
Usage: check_backend.py <run_dir>  -> JSON verdict; exit 1 on INVALID_BACKEND_DRIFT."""
import json, os, sys

run = sys.argv[1]
s = json.load(open(os.path.join(run, 'summary.json')))
checks = dict(
    learner_is_mlx=s.get('learner') == 'mlx',
    fallback_key_present='mlx_fallback' in s,
    fallback_is_none=s.get('mlx_fallback', 'MISSING') is None,
    stopped_reason=s.get('stopped_by'),
    has_steps=isinstance(s.get('steps'), int) and s['steps'] > 0,
)
verdict = 'OK' if all([checks['learner_is_mlx'], checks['fallback_key_present'],
                        checks['fallback_is_none'], checks['has_steps']]) else 'INVALID_BACKEND_DRIFT'
print(json.dumps(dict(run=run, verdict=verdict, checks=checks)))
sys.exit(0 if verdict == 'OK' else 1)
