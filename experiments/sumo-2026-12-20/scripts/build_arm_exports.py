#!/usr/bin/env python3
"""Build the two frozen export assets of one training arm: <ARM>.final and <ARM>.ts_best.

Contract basis (experiment_contract.deployment_rule_frozen + gate_contract.checkpoint_lifecycle):
  - final   = checkpoint at the fixed 60-min training stop (run/policy.onnx / ckpt-<steps>.pt)
  - ts_best = kit select=best on DEV mean pts (ties -> earliest), the checkpoint the kit auto-export used

The kit's own auto-export (duck-rl/submissions/<label>) IS the ts_best export.  This
script rebuilds it through train.export_submission and asserts byte-identity with the
kit's auto export; the final export is the same builder called on the final onnx/pt.
Neither arm is selected or ranked here: both checkpoints of both arms exist for SELECTION.

Usage:
  build_arm_exports.py --arm CTRL --label sumo-ctrl --outdir experiments/.../exports
  build_arm_exports.py --arm R1   --label sumo-r1   --outdir experiments/.../exports
"""
import argparse
import hashlib
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
EXP = HERE.parent
ROOT = EXP.parent.parent
KIT = ROOT / 'duck-rl'
sys.path.insert(0, str(KIT))
sys.path.insert(0, str(KIT / 'tools'))


def sha_file(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--arm', required=True, choices=['CTRL', 'R1'])
    ap.add_argument('--label', required=True)
    ap.add_argument('--outdir', required=True)
    a = ap.parse_args()

    import train
    import duck_rl

    run = (KIT / 'home/runs' / a.label).resolve()
    st = json.load(open(run / 'stats.json'))
    cfg = train.load_config(KIT / st['config'])
    nodes = st['nodes']
    nm = json.load(open(run / 'node-moves.json'))
    NODE_MOVE_KEYS = ('nodes', 'move', 'pin', 'host', 'command', 'done')
    fixed = [{k: v for k, v in m.items() if k in NODE_MOVE_KEYS} for m in nm['moves']]
    hc = train.host_config(cfg, nodes,
                           train.config_knobs(cfg) if getattr(cfg, 'HOST', None) == 'raw' else ())
    move_extra = hc['move_extra']
    info = duck_rl.load_info('sumo')
    program = run / 'program.plain.json'

    auto = KIT / 'submissions' / a.label
    auto_sub_path = auto / 'submission.json'
    if not auto_sub_path.exists():
        print(f'refuse: kit auto export missing at {auto_sub_path}')
        sys.exit(2)
    auto_sub = json.load(open(auto_sub_path))
    extras = set(st) - set(auto_sub['train'])
    meta = {k: v for k, v in st.items() if k not in extras}

    recs = [r for r in st['ts_evals']
            if r.get('rank_key') is not None and Path(r['onnx']).exists()]
    if not recs:
        print('refuse: no TS eval records with existing onnx')
        sys.exit(2)
    best = max(recs, key=lambda r: tuple(r['rank_key']))
    best_onnx = Path(best['onnx'])
    best_pt = best_onnx.with_suffix('.pt')
    final_onnx = run / 'policy.onnx'
    final_pt = run / f"ckpt-{st['steps']:07d}.pt"
    if not final_pt.exists():
        # fall back to the newest checkpoint .pt beside policy.onnx (final weights)
        ck = train.checkpoints(run)
        final_pt = ck[-1].with_suffix('.pt')
    last_pt = train.checkpoints(run)[-1].with_suffix('.pt')
    assert best_onnx.exists() and best_pt.exists() and final_onnx.exists() and final_pt.exists()

    outdir = Path(a.outdir).resolve()
    outdir.mkdir(parents=True, exist_ok=True)
    out_ts = outdir / f'{a.arm}.ts_best'
    out_fin = outdir / f'{a.arm}.final'

    # 1) ts_best: rebuild the kit auto export (must be byte identical)
    meta_ts = dict(meta, onnx=str(best_onnx), choice=st['choice'])
    train.export_submission(a.label, info, program, nodes, best_onnx, out_ts, meta_ts, 'sumo',
                            ckpt=best_pt, world=best.get('world'), move_extra=move_extra,
                            warm=None, last=last_pt, fixed_moves=fixed)
    for f in ('program.json', 'policy.mlp.json', 'policy.mlp.bin', 'submission.json'):
        if (auto / f).read_bytes() != (out_ts / f).read_bytes():
            print(f'refuse: ts_best rebuild differs from kit auto export at {f}')
            sys.exit(3)
    print(f'TS_BEST_REBUILD_IDENTICAL {a.arm} files=4')

    # 2) final: the fixed-stop checkpoint (no selection)
    choice_final = (f"final checkpoint at the fixed 60-min training stop ({final_pt.name}, "
                    f"{st['steps']:,} run steps) - deployment checkpoint = final (no checkpoint selection)")
    world_final = None
    for r in st['ts_evals']:
        if r.get('steps') == st['steps'] and r.get('world'):
            world_final = r['world']
    if world_final is None:
        world_final = best.get('world')
    meta_fin = dict(meta, onnx=str(final_onnx), choice=choice_final)
    train.export_submission(a.label, info, program, nodes, final_onnx, out_fin, meta_fin, 'sumo',
                            ckpt=final_pt, world=world_final, move_extra=move_extra,
                            warm=None, last=last_pt, fixed_moves=fixed)

    manifest = dict(arm=a.arm, label=a.label, run_dir=str(run),
                    ts_best=dict(steps=best['steps'], onnx=str(best_onnx), ckpt=str(best_pt),
                                 rank_key=best['rank_key'], export_dir=str(out_ts),
                                 submission_sha256=sha_file(out_ts / 'submission.json'),
                                 policy_bin_sha256=sha_file(out_ts / 'policy.mlp.bin')),
                    final=dict(steps=st['steps'], onnx=str(final_onnx), ckpt=str(final_pt),
                               export_dir=str(out_fin),
                               submission_sha256=sha_file(out_fin / 'submission.json'),
                               policy_bin_sha256=sha_file(out_fin / 'policy.mlp.bin')))
    mp = outdir / f'{a.arm}.exports.json'
    json.dump(manifest, open(mp, 'w'), indent=1)
    print(json.dumps(manifest, indent=1))
    print('EXPORTS_BUILT', a.arm)


if __name__ == '__main__':
    main()
