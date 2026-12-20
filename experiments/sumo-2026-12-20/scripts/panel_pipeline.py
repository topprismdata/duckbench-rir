#!/usr/bin/env python3
"""Execute the frozen R5 SELECTION and FINAL panels via the official CLI.

This is an orchestration/evidence-builder only. Scoring, arm admission, LOCK,
320-key completion, terminal derivation and submit gating remain in the frozen
production scripts (score_panel.py, arm_admission.py, selection_derive.py,
final_task_guard.py, submit_executor.py); nothing here changes a threshold,
a roster, an identity or a verdict.

Subcommands:
  selftest                       local schema/identity self-check (no pool seeds)
  simulate --me ...              one CLI match run, raw episode evidence out
  selection --outdir ...         14 panel calls -> scoring records -> selection_result
  prepare-final --arm ...        build the FINAL lock manifest (no state change)
  final --manifest ...           guard lock/begin -> 5 panel calls -> 320 entries -> PASS
"""
import argparse
import datetime as _dt
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import time

HERE = Path(__file__).resolve().parent
EXP = HERE.parent
ROOT = EXP.parent.parent
sys.path.insert(0, str(HERE))
import selection_derive as sd  # noqa: E402
from score_panel import gate_verdicts  # noqa: E402

CLI_NODE = Path('/Users/guohongbin/.local/bin/node')
CLI_MAIN = Path('/Users/guohongbin/1-Projects/duckbench-rir/sources/dbcli/node_modules/duckbench/dist/main.js')
CAMPER = (ROOT / 'experiments/sumo-2026-12-16/camper.json').resolve()
HARD = Path('/Users/guohongbin/1-Projects/duckbench-rir/sources/dbcli/node_modules/duckbench/baselines/sumo/house-hard.json').resolve()
BA60_DIR = (ROOT / 'duck-rl/submissions/sumo-ba60').resolve()
BA60_SUB = BA60_DIR / 'submission.json'
CONTRACTS = EXP / 'contracts'
FROZEN_OPP = json.loads((CONTRACTS / 'opponents_frozen.json').read_text())
GATE_CONTRACT = json.loads((CONTRACTS / 'gate_contract.json').read_text())
GUARD = HERE / 'final_task_guard.py'
PANELS = ('camper', 'hard', 'h2h')
CANON = {'camper': 'camper', 'hard': 'house:hard', 'h2h': 'ba60'}


def now():
    return _dt.datetime.now(_dt.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')


def sha_file(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def identity(path):
    return sd.canonical_opponent_identity(str(path))


def export_dirs():
    out = {}
    for arm in ('CTRL', 'R1'):
        meta = json.loads((EXP / 'exports' / f'{arm}.exports.json').read_text())
        for ck in ('final', 'ts_best'):
            out[f'{arm}.{ck}'] = Path(meta[ck]['export_dir']).resolve()
    return out


def expected_keys(seed0, seed1):
    return {f'{s}:{side}' for s in range(seed0, seed1 + 1) for side in ('a', 'b')}


def simulate(me, opponent, seed0, seed1, runs_dir, label):
    """Run one official CLI match and return raw episode evidence (candidate is a)."""
    runs = Path(runs_dir).resolve()
    runs.mkdir(parents=True, exist_ok=True)
    before = {p for p in runs.glob('*/run.json')}
    me_path = str(Path(me).resolve())
    opp_ref = str(opponent)
    cmd = [str(CLI_NODE), str(CLI_MAIN), 'simulate', 'sumo', me_path,
           '--opponent', opp_ref, '--seeds', f'{seed0}-{seed1}', '--json']
    env = {
        'HOME': os.path.expanduser('~'),
        'PATH': '/Users/guohongbin/.local/bin:/usr/bin:/bin:/usr/sbin:/sbin',
        'DUCKBENCH_RUNS_DIR': str(runs),
        'DUCKBENCH_NO_UPLOAD': '1',
        'DUCKBENCH_NO_OPEN': '1',
    }
    t0 = time.time()
    proc = subprocess.run(cmd, cwd=str(ROOT), env=env, capture_output=True, text=True)
    wall = round(time.time() - t0, 2)
    if proc.returncode != 0:
        raise RuntimeError(f'{label}: CLI rc={proc.returncode}\nstdout={proc.stdout[-2000:]}\nstderr={proc.stderr[-2000:]}')
    try:
        summary = json.loads(proc.stdout)
    except Exception as e:
        raise RuntimeError(f'{label}: unreadable CLI --json: {e}: {proc.stdout[:500]!r}')
    after = {p for p in runs.glob('*/run.json')} - before
    if len(after) != 1:
        raise RuntimeError(f'{label}: expected one new run.json, got {len(after)}')
    run_path = after.pop()
    run = json.loads(run_path.read_text())
    eps = run.get('match', run).get('episodes')
    if not isinstance(eps, list):
        raise RuntimeError(f'{label}: run has no episodes')
    want = expected_keys(seed0, seed1)
    got = {f"{e['seed']}:{'b' if e['swapped'] else 'a'}" for e in eps}
    if got != want or len(eps) != 2 * (seed1 - seed0 + 1):
        raise RuntimeError(f'{label}: episode seed:side set mismatch ({len(eps)} eps, missing {sorted(want - got)[:4]})')
    if [e['ordinal'] for e in eps] != list(range(len(eps))):
        raise RuntimeError(f'{label}: episode ordinals not 0..n-1')
    for e in eps:
        for k in ('winner', 'end', 'fell_count', 'ordinal', 'seed', 'swapped'):
            if k not in e:
                raise RuntimeError(f'{label}: episode missing {k}')
    return dict(run_id=summary.get('run_id'), run_path=str(run_path.resolve()),
                run_sha256=sha_file(run_path), wall_s=wall, episodes=eps)


def _opp_ref(panel):
    if panel == 'camper':
        return str(CAMPER)
    if panel == 'hard':
        return 'house:hard'
    return str(BA60_SUB)


def _write_json(path, obj):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, indent=1, ensure_ascii=False) + '\n')


def cmd_simulate(args):
    out = simulate(args.me, args.opponent, args.seed0, args.seed1, args.runs_dir, args.label)
    _write_json(args.out, out)
    print(json.dumps(dict(label=args.label, run_id=out['run_id'], rounds=len(out['episodes']),
                          wall_s=out['wall_s'], out=str(args.out))))


def cmd_selection(args):
    outdir = Path(args.outdir).resolve()
    runs_root = outdir / 'runs'
    records = {}
    provenance = {}
    exports = export_dirs()
    id_by_obj = {obj: identity(p / 'submission.json') for obj, p in exports.items()}
    if not getattr(args, 'build_only', False):
        for panel in PANELS:
            objects = ('CTRL.final', 'CTRL.ts_best', 'R1.final', 'R1.ts_best') + (('ba60',) if panel != 'h2h' else ())
            for obj in objects:
                me = BA60_SUB if obj == 'ba60' else exports[obj] / 'submission.json'
                label = f'selection.{panel}.{obj}'
                rec = simulate(me, _opp_ref(panel), 132, 167, runs_root / panel / obj, label)
                print(json.dumps(dict(panel=panel, object=obj, rounds=len(rec['episodes']),
                                      wall_s=rec['wall_s'], run_id=rec['run_id'])), flush=True)
    for panel in PANELS:
        objects = ('CTRL.final', 'CTRL.ts_best', 'R1.final', 'R1.ts_best') + (('ba60',) if panel != 'h2h' else ())
        docs = {}
        for obj in objects:
            found = sorted((outdir / 'runs' / panel / obj).glob('*/run.json'))
            if len(found) != 1:
                raise RuntimeError(f'selection.{panel}.{obj}: expected exactly one run.json, got {len(found)}')
            run_path = found[0]
            run = json.loads(run_path.read_text())
            eps = run['match']['episodes']
            label = f'selection.{panel}.{obj}'
            provenance[label] = dict(run_id=run.get('run_id'), run_path=str(run_path.resolve()),
                                     run_sha256=sha_file(run_path))
            docs[obj] = dict(export_sha256=(sd.baseline_identity(str(BA60_DIR)) if obj == 'ba60' else id_by_obj[obj]),
                             own=dict(side='a'), episodes=eps)
        path = outdir / f'selection_{panel}.json'
        _write_json(path, dict(format='sumo-selection-panel/1', panel=panel,
                               opponent=CANON[panel], opponent_sha256=FROZEN_OPP['opponents'][panel]['sha256'],
                               records=docs))
        records[f'{panel}.scoring_record'] = dict(path=str(path.resolve()), sha256=sha_file(path))
    items = []
    for obj, p in exports.items():
        f = p / 'submission.json'
        items.append(dict(role=f'{obj}_export', path=str(f), sha256=identity(f)))
    items.append(dict(role='ba60.baseline_export', path=str(BA60_DIR), sha256=sd.baseline_identity(str(BA60_DIR))))
    for panel in PANELS:
        items.append(dict(role=f'{panel}.scoring_record', **records[f'{panel}.scoring_record']))
    sinp = outdir / 'selection_inputs_manifest.json'
    _write_json(sinp, dict(format='sumo-selection-inputs/1', inputs=items))
    out = sd.derive_selection_from_records(str(sinp), str(CONTRACTS / 'opponents_frozen.json'),
                                           str(CONTRACTS / 'gate_contract.json'))
    sel = dict(format='sumo-selection-result/1', arms=out['arms'], selected=out['selected'],
               candidate_set=out['candidate_set'], reason=out['reason'],
               eligibility_reason=out['eligibility_reason'])
    sel_path = EXP / 'contracts/selection_result.json'
    _write_json(sel_path, sel)
    _write_json(outdir / 'selection_derived.json', out)
    _write_json(outdir / 'selection_run_provenance.json', provenance)
    arm = out['selected']
    gates = {}
    if arm:
        for panel in PANELS:
            cand = out['scores'][f'{arm}.final'][panel]
            base = out['scores']['ba60'][panel] if panel != 'h2h' else None
            for k, v in gate_verdicts(cand, base, GATE_CONTRACT, panel).items():
                if panel == 'h2h' and k.split('.', 1)[1] not in ('parse_integrity', 'fixed_bar'):
                    continue
                gates[k] = v
    _write_json(outdir / 'selection_gate_verdicts.json', dict(arm=arm, gates=gates))
    gates_pass = bool(gates) and all(
        v.get('pass_') is True and not v.get('provisional') and not v.get('inconclusive')
        and v.get('verdict', 'PASS') == 'PASS' for v in gates.values())
    print(json.dumps(dict(selected=arm, arms=out['arms'], gates_pass=gates_pass,
                          reason=out['reason'], eligibility_reason=out['eligibility_reason'],
                          selection_result=str(sel_path), sha256=sha_file(sel_path))))


def _inputs_sha(sinp_path):
    doc = json.loads(Path(sinp_path).read_text())
    canon = []
    for it in doc['inputs']:
        role, path = it['role'], it['path']
        actual = sd.baseline_identity(path) if role == 'ba60.baseline_export' else identity(path)
        canon.append((role, actual))
    return hashlib.sha256(json.dumps(sorted(canon), separators=(',', ':')).encode()).hexdigest()


def cmd_prepare_final(args):
    sel = json.loads((EXP / 'contracts/selection_result.json').read_text())
    arm = sel.get('selected')
    if not arm or sel['arms'].get(arm, {}).get('eligible') is not True:
        raise RuntimeError(f'no eligible selected arm: {arm}')
    exports = export_dirs()
    export = exports[f'{arm}.final'] / 'submission.json'
    outdir = Path(args.outdir).resolve()
    run_dir = outdir / 'final'
    run_dir.mkdir(parents=True, exist_ok=True)
    names = dict(camper_cand='result_camper_candidate.json', camper_base='result_camper_baseline.json',
                 hard_cand='result_hard_candidate.json', hard_base='result_hard_baseline.json',
                 h2h_cand='result_h2h_candidate.json')
    manifest = dict(
        format='sumo-final-manifest/1', arm=arm, export=str(export),
        baseline_export=str(BA60_DIR), seed_range='232-263', rounds_per_panel=64,
        panels=list(PANELS),
        selection_result=str((EXP / 'contracts/selection_result.json').resolve()),
        selection_inputs_manifest=str((outdir / 'selection_inputs_manifest.json').resolve()),
        opponent_sha256={p: FROZEN_OPP['opponents'][p]['sha256'] for p in PANELS},
        opponent_paths=dict(camper=str(CAMPER), hard=str(HARD), h2h=str(BA60_DIR)),
        planned_final_outputs={k: str((run_dir / v).resolve()) for k, v in names.items()},
        final_run_dir=str(run_dir.resolve()), locked_at=now(),
        selection_scoring_inputs_sha256=_inputs_sha(outdir / 'selection_inputs_manifest.json'))
    for p in manifest['planned_final_outputs'].values():
        if os.path.exists(p):
            raise RuntimeError(f'planned FINAL output already exists (T30b): {p}')
    path = EXP / 'contracts/final_manifest.input.json'
    _write_json(path, manifest)
    print(json.dumps(dict(arm=arm, export=str(export), export_sha256=sha_file(export),
                          manifest=str(path.resolve()), run_dir=str(run_dir))))


def _guard(*args):
    cmd = [sys.executable, str(GUARD), *[str(a) for a in args]]
    proc = subprocess.run(cmd, cwd=str(ROOT), capture_output=True, text=True)
    print('guard:', ' '.join(str(a) for a in args[:2]), '->', proc.stdout.strip() or proc.stderr.strip())
    if proc.returncode != 0:
        raise RuntimeError(f'guard failed: {cmd}\nstdout={proc.stdout}\nstderr={proc.stderr}')


def cmd_final(args):
    manifest_path = Path(args.manifest).resolve()
    manifest = json.loads(manifest_path.read_text())
    arm = manifest['arm']
    _guard('lock', '--manifest', manifest_path)
    _guard('begin', '--now', now())
    exports = export_dirs()
    candidate = exports[f'{arm}.final'] / 'submission.json'
    export_sha = sha_file(candidate)
    baseline_sha = sd.baseline_identity(str(BA60_DIR))
    groups = [
        ('camper', 'candidate', 'camper', candidate, _opp_ref('camper'), 'camper.cand'),
        ('camper', 'baseline', 'camper', BA60_SUB, _opp_ref('camper'), 'camper.base'),
        ('hard', 'candidate', 'house:hard', candidate, _opp_ref('hard'), 'hard.cand'),
        ('hard', 'baseline', 'house:hard', BA60_SUB, _opp_ref('hard'), 'hard.base'),
        ('h2h', 'candidate', 'ba60', candidate, _opp_ref('h2h'), 'h2h.cand'),
    ]
    group_paths = {}
    for panel, role, opp_id, me, opp_ref, gk in groups:
        runs = Path(manifest['final_run_dir']) / 'runs' / gk
        rec = simulate(me, opp_ref, 232, 263, runs, f'final.{gk}')
        out = Path(manifest['planned_final_outputs'][gk])
        payload = dict(format='sumo-final-panel/1',
                       task_identity=dict(panel=panel, role=role, opponent=opp_id,
                                          export_sha256=export_sha, baseline_sha256=baseline_sha,
                                          opponent_sha256=manifest['opponent_sha256'][panel]),
                       own=dict(side='a'),
                       provenance={k: rec[k] for k in ('run_id', 'run_path', 'run_sha256', 'wall_s')},
                       episodes=rec['episodes'])
        _write_json(out, payload)
        group_paths[gk] = out
        print(json.dumps(dict(group=gk, rounds=len(rec['episodes']), wall_s=rec['wall_s'],
                              out=str(out), sha256=sha_file(out))), flush=True)
    tasks = json.loads((CONTRACTS / 'final_tasks.json').read_text())['keys']
    for key in tasks:
        panel, role, _opponent, _ss = key.split('|')
        gk = 'h2h.cand' if panel == 'h2h' else f'{panel}.{"cand" if role == "candidate" else "base"}'
        _guard('complete-entry', '--key', key, '--result', group_paths[gk])
    _guard('terminal', '--terminal', 'PASS', '--now', now())
    task = json.loads((CONTRACTS / 'final_task.json').read_text())
    print(json.dumps(dict(state=task['state'], completed=len(task.get('completed', [])),
                          gf=task.get('terminal_based_on'))))


def cmd_selftest(args):
    from selection_fixture import make_panel_episodes
    eps = make_panel_episodes(112)
    assert len(eps) == 72
    assert {f"{e['seed']}:{'b' if e['swapped'] else 'a'}" for e in eps} == expected_keys(132, 167)
    assert identity(CAMPER) == FROZEN_OPP['opponents']['camper']['sha256']
    assert identity(HARD) == FROZEN_OPP['opponents']['hard']['sha256']
    assert sd.baseline_identity(str(BA60_DIR)) == FROZEN_OPP['opponents']['h2h']['sha256']
    print('selftest OK: episode roster + three frozen opponent identities')


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest='cmd', required=True)
    sub.add_parser('selftest').set_defaults(fn=cmd_selftest)
    p = sub.add_parser('simulate')
    p.add_argument('--me', required=True); p.add_argument('--opponent', required=True)
    p.add_argument('--seed0', type=int, required=True); p.add_argument('--seed1', type=int, required=True)
    p.add_argument('--runs-dir', required=True); p.add_argument('--out', required=True)
    p.add_argument('--label', required=True); p.set_defaults(fn=cmd_simulate)
    p = sub.add_parser('selection'); p.add_argument('--outdir', required=True)
    p.add_argument('--build-only', action='store_true'); p.set_defaults(fn=cmd_selection)
    p = sub.add_parser('prepare-final'); p.add_argument('--outdir', required=True); p.set_defaults(fn=cmd_prepare_final)
    p = sub.add_parser('final'); p.add_argument('--manifest', required=True); p.set_defaults(fn=cmd_final)
    args = ap.parse_args()
    args.fn(args)


if __name__ == '__main__':
    main()
