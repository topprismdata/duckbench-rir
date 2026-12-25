#!/usr/bin/env python3
"""Generic E3 stand-still runner: arms x seed chunks -> metrics JSON (traj deleted after metrics)."""
from __future__ import annotations
import argparse, json, os, shutil, subprocess, sys, time
from pathlib import Path
ROOT=Path('/Users/guohongbin/.omp/wt/graph-decisions-duckbench-rir-e09-launch')
KIT=ROOT/'duck-rl'; E9=ROOT; E3=E9/'experiments/egg-run-e9-2026-12-25'
STAND=ROOT/'experiments/egg-run-e3-2026-12-25/opponents/stand-still.json'
PY=KIT/'.venv/bin/python'; NODE='/Users/guohongbin/.local/bin/node'
CLI='/Users/guohongbin/1-Projects/duckbench-rir/sources/dbcli/node_modules/duckbench/dist/main.js'
def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--stage', required=True)   # e.g. discovery
    ap.add_argument('--arms', required=True)    # comma list of names (dirs under E3/arms, or abs paths)
    ap.add_argument('--chunks', required=True)  # comma list of seed ranges (each <=64 seeds)
    ap.add_argument('--signals', action='store_true')
    args=ap.parse_args()
    home=f'/tmp/egg-e8-{args.stage}-runs'
    ENV=dict(os.environ, DUCKBENCH_HOME=home+'/home', DUCKBENCH_RUNS_DIR=home+'/runs', DUCKBENCH_NO_UPLOAD='1')
    def run(cmd, timeout=1200):
        t0=time.time(); r=subprocess.run(cmd, cwd=str(KIT), env=ENV, capture_output=True, text=True, timeout=timeout); return r, time.time()-t0
    out=E3/'probe'/args.stage; (out/'metrics').mkdir(parents=True, exist_ok=True); (out/'runs').mkdir(parents=True, exist_ok=True)
    runs_root=Path(home+'/runs')
    if runs_root.exists(): shutil.rmtree(runs_root)
    runs_root.mkdir(parents=True, exist_ok=True)
    log={'started':time.strftime('%Y-%m-%dT%H:%M:%S'),'stage':args.stage,'arms':{}}
    for arm in args.arms.split(','):
        sub=E3/'arms'/arm/'submission.json'
        if not sub.exists(): sub=Path(arm)/'submission.json'
        for ch in args.chunks.split(','):
            mout=out/'metrics'/f'{arm}_{ch}.json'
            if mout.exists():
                print('skip existing', arm, ch, flush=True); continue
            r,dt=run([NODE, CLI, 'simulate', 'egg-run', str(sub), '--seeds', ch, '--opponent', str(STAND)])
            if r.returncode!=0:
                print('FAIL simulate', arm, ch, r.stdout[-600:], r.stderr[-600:]); return 1
            rd=sorted(runs_root.iterdir())[-1]
            cmd=[PY, 'tools/egg_e1_metrics.py', str(rd), '--out', str(mout)]
            if args.signals: cmd.append('--signals')
            r2,dt2=run(cmd)
            if r2.returncode!=0:
                print('FAIL metrics', arm, ch, r2.stdout[-600:], r2.stderr[-600:]); return 1
            rj=json.loads((rd/'run.json').read_text())
            dest=out/'runs'/arm/ch; dest.mkdir(parents=True, exist_ok=True); shutil.copy(rd/'run.json', dest/'run.json')
            log['arms'].setdefault(arm,{})[ch]={'run_id':rd.name,'sim_wall':round(dt,2),'metrics_wall':round(dt2,2),
                'n_ep':len(rj['match']['episodes']),
                'traj_sha':{f"{e['seed']}_{'sw' if e['swapped'] else 'fw'}": e['traj_sha256'] for e in rj['match']['episodes']}}
            for f in rd.glob('episode-*.traj'): f.unlink()
            shutil.rmtree(rd, ignore_errors=True)
            (out/'run_log.json').write_text(json.dumps(log, indent=1))
            print(arm, ch, 'sim', round(dt,1), 'metrics', round(dt2,1), flush=True)
    log['ended']=time.strftime('%Y-%m-%dT%H:%M:%S'); (out/'run_log.json').write_text(json.dumps(log, indent=1))
    print('DONE', args.stage); return 0
if __name__=='__main__': sys.exit(main())
