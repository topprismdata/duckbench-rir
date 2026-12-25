#!/usr/bin/env python3
"""E3-A: regenerate HISTORY 5000-5255 stand-still trajectories for vx038 and vx042, replay with --signals."""
from __future__ import annotations
import json, os, shutil, subprocess, sys, time
from pathlib import Path
ROOT = Path('/Users/guohongbin/.omp/wt/graph-decisions-duckbench-rir-e09-launch')
KIT = ROOT/'duck-rl'; E3 = ROOT/'experiments/egg-run-e3-2026-12-25'
ARMS = ROOT/'experiments/egg-run-e0-e2-2026-12-24/arms'
STAND = E3/'opponents/stand-still.json'
PY = KIT/'.venv/bin/python'; NODE='/Users/guohongbin/.local/bin/node'
CLI='/Users/guohongbin/1-Projects/duckbench-rir/sources/dbcli/node_modules/duckbench/dist/main.js'
CHUNKS = ['5000-5063','5064-5127','5128-5191','5192-5255']
ENV = dict(os.environ, DUCKBENCH_HOME='/tmp/egg-e3a-runs/home', DUCKBENCH_RUNS_DIR='/tmp/egg-e3a-runs/runs', DUCKBENCH_NO_UPLOAD='1')

def run(cmd, timeout=1200):
    t0=time.time(); r=subprocess.run(cmd, cwd=str(KIT), env=ENV, capture_output=True, text=True, timeout=timeout)
    return r, time.time()-t0

def main():
    out = E3/'E3A'; (out/'runs').mkdir(parents=True, exist_ok=True); (out/'metrics').mkdir(parents=True, exist_ok=True)
    runs_root = Path('/tmp/egg-e3a-runs/runs')
    if runs_root.exists(): shutil.rmtree(runs_root)
    runs_root.mkdir(parents=True, exist_ok=True)
    log={'started':time.strftime('%Y-%m-%dT%H:%M:%S'), 'arms':{}}
    for arm in ('vx042','vx038'):
        sub = ARMS/arm/'submission.json'
        rec = {}
        for ch in CHUNKS:
            if (out/'metrics'/f'{arm}_{ch}.json').exists():
                print('skip existing', arm, ch, flush=True); continue
            r, dt = run([NODE, CLI, 'simulate', 'egg-run', str(sub), '--seeds', ch, '--opponent', str(STAND)])
            if r.returncode != 0:
                print('FAIL simulate', arm, ch, r.stdout[-500:], r.stderr[-500:]); return 1
            rd = sorted(runs_root.iterdir())[-1]
            mout = out/'metrics'/f'{arm}_{ch}.json'
            r2, dt2 = run([PY, 'tools/egg_e1_metrics.py', str(rd), '--out', str(mout), '--signals'])
            if r2.returncode != 0:
                print('FAIL metrics', arm, ch, r2.stdout[-500:], r2.stderr[-500:]); return 1
            rj = json.loads((rd/'run.json').read_text())
            dest = out/'runs'/arm/ch; dest.mkdir(parents=True, exist_ok=True)
            shutil.copy(rd/'run.json', dest/'run.json')
            rec[ch] = {'sim_wall': round(dt,2), 'metrics_wall': round(dt2,2), 'run_id': rd.name,
                       'n_ep': len(rj['match']['episodes']), 'traj_sha': {f"{e['seed']}_{'sw' if e['swapped'] else 'fw'}": e['traj_sha256'] for e in rj['match']['episodes']}}
            for f in rd.glob('episode-*.traj'): f.unlink()
            shutil.rmtree(rd, ignore_errors=True)
            log['arms'].setdefault(arm, {})[ch]=rec[ch]
            (out/'e3a_run_log.json').write_text(json.dumps(log, indent=1))
            print(arm, ch, 'sim', round(dt,1), 'metrics', round(dt2,1), flush=True)
    log['ended']=time.strftime('%Y-%m-%dT%H:%M:%S'); (out/'e3a_run_log.json').write_text(json.dumps(log, indent=1))
    print('E3A DONE'); return 0
if __name__=='__main__': sys.exit(main())
