#!/usr/bin/env python3
"""E0-5 harness validation: verify egg_parity check 4 actually compares TS saw {egg_*}. 

Mutation test: (1) run egg_parity on a run with a saw egg_off transition (parity-probe) -> PASS with compared>0;
(2) patch the comparison formula by +0.01 (mutation) and rerun unchanged -> must FAIL (proving non-vacuous).
Outputs JSON summary to E0/e0_5_harness_validation.json.
"""
import json, subprocess, sys, re
from pathlib import Path

run = sys.argv[1]
out = Path(sys.argv[2])
HERE = Path(__file__).resolve().parents[1] if '__file__' in globals() else Path.cwd()
tool = Path.cwd() / 'tools' / 'egg_parity.py'
src = tool.read_text()
# count saw-egg transitions in this run dir
runj = json.loads((Path(run) / 'run.json').read_text())
saw_n = 0
for e in runj['match']['episodes']:
    for side in ('a', 'b'):
        for ev in e['events'][side]:
            saw = ev.get('saw') or {}
            if any(k in saw for k in ('egg_dx', 'egg_dy', 'egg_off')):
                saw_n += 1
r0 = subprocess.run([sys.executable, str(tool), run], capture_output=True, text=True)
# mutation: perturb the TS saw value by +0.01 in the comparison line (only in a temp copy)
mut = src.replace("abs(v - float(saw[kk])) > 1e-3", "abs(v + 0.01 - float(saw[kk])) > 1e-3")
assert mut != src, 'mutation anchor not found'
mt = Path('/tmp/egg_parity_mut.py'); mt.write_text(mut)
# copy import path context: run with PYTHONPATH? tool inserts HERE itself; /tmp copy resolves HERE=/tmp -> fails import.
# Instead, write mutant inside tools/ and run it.
mut_in_tools = Path.cwd() / 'tools' / '_egg_parity_mutation_tmp.py'
mut_in_tools.write_text(mut)
try:
    r1 = subprocess.run([sys.executable, str(mut_in_tools), run], capture_output=True, text=True)
finally:
    mut_in_tools.unlink(missing_ok=True)
res = {
    'run_dir': run, 'saw_egg_transitions': saw_n,
    'original_exit': r0.returncode, 'original_pass': r0.returncode == 0 and 'PARITY PASS' in r0.stdout,
    'mutation_exit': r1.returncode, 'mutation_failed_as_expected': r1.returncode != 0,
    'mutation_stderr_head': (r1.stdout + r1.stderr)[-400:],
    'verdict': 'PASS' if (saw_n > 0 and r0.returncode == 0 and r1.returncode != 0) else 'FAIL',
}
out.write_text(json.dumps(res, indent=1))
print(json.dumps(res, indent=1))
sys.exit(0 if res['verdict'] == 'PASS' else 1)
