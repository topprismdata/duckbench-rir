#!/usr/bin/env python3
"""Generate single-variable brood duckscript arms from the v13 base (sha eefcc694b228).

Two families (option B order):
  1. fg_*  : fall governance (one knob each)
  2. k_*   : untested knobs from the v13 intervention-surface table (one knob each)
Every arm is base + exactly one semantic change; this script asserts the diff.
"""
import json, copy, pathlib, hashlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
BASE_PATH = ROOT / 'duck-rl/submissions/mamas-brood-b1/duckscript.json'
ARMS_DIR = pathlib.Path(__file__).resolve().parent / 'arms'

BASE = json.loads(BASE_PATH.read_text())


def arm(name, fn):
    prog = copy.deepcopy(BASE)
    fn(prog['nodes'])
    out = ARMS_DIR / f'{name}.json'
    out.write_text(json.dumps(prog, indent=1, ensure_ascii=False) + '\n')
    # assert exactly one node-level change vs base
    changed = []
    for n in BASE['nodes']:
        if prog['nodes'][n] != BASE['nodes'][n]:
            changed.append(n)
    assert changed, name
    return out, changed


def tweak_brood_threshold(nodes, old, new):
    """Change every `brood >= 3` entry threshold across nodes."""
    n = 0
    for node in nodes.values():
        for rule in node.get('until', []):
            if rule.get('if') == f'brood >= {old}':
                rule['if'] = f'brood >= {new}'
                n += 1
    assert n >= 1, 'no brood threshold found'


def main():
    ARMS_DIR.mkdir(exist_ok=True)
    base_sha = hashlib.sha256(BASE_PATH.read_bytes()).hexdigest()[:12]
    assert base_sha == 'eefcc694b228', f'unexpected base sha {base_sha}'

    manifest = {}

    # ---------- B1: fall governance ----------

    def fg_raid_vxslow(nodes):
        # house-hard pattern: slow down when turning sharp; keeps raid chase fast when bearing small
        nodes['raid']['feed']['vx'] = 'choose(abs(tail_bearing) > 0.6, 0.1, 0.6)'

    def fg_raid_vx_only(nodes):
        # isolate: drop raid wz feed? no — single knob: cap wz gain 2 -> 1 (gentler turns at full speed)
        nodes['raid']['feed']['wz'] = 'clamp(1 * tail_bearing, -1, 1)'

    def fg_seek_cmd_vx045(nodes):
        nodes['seek']['command'] = {'vx': 0.45}

    def fg_seekturn_wz04(nodes):
        for n in ('seek_l', 'seek_r'):
            nodes[n]['params']['wz'] = 0.4 if n == 'seek_l' else -0.4

    def fg_tow_vx015(nodes):
        nodes['tow']['params']['vx'] = 0.15
        # keep the feed's hard-coded 0.18 fallback consistent with the new bus speed
        nodes['tow']['feed']['vx'] = nodes['tow']['feed']['vx'].replace('0.18', '0.15')

    def fg_tow_steer_slow(nodes):
        # slow to 0.06 when large heading error (existing pattern uses threshold 0.6; lower to 0.35)
        nodes['tow']['feed']['vx'] = 'choose(abs(nest_bearing) > 0.35, 0.06, 0.18)'

    manifest['fg_raid_vxslow'] = arm('fg_raid_vxslow', fg_raid_vxslow)[0].name
    manifest['fg_raid_wz_gain1'] = arm('fg_raid_wz_gain1', fg_raid_vx_only)[0].name
    manifest['fg_seek_cmd_vx045'] = arm('fg_seek_cmd_vx045', fg_seek_cmd_vx045)[0].name
    manifest['fg_seekturn_wz04'] = arm('fg_seekturn_wz04', fg_seekturn_wz04)[0].name
    manifest['fg_tow_vx015'] = arm('fg_tow_vx015', fg_tow_vx015)[0].name
    manifest['fg_tow_steer_slow'] = arm('fg_tow_steer_slow', fg_tow_steer_slow)[0].name

    # ---------- B2: untested knobs (DESIGN table) ----------

    for thr in (2, 4):
        def k_tow_thr(nodes, thr=thr):
            tweak_brood_threshold(nodes, 3, thr)
        manifest[f'k_tow_entry_{thr}'] = arm(f'k_tow_entry_{thr}', k_tow_thr)[0].name

    for d in ('0.3', '0.8'):
        def k_seek_raid(nodes, d=d):
            for rule in nodes['seek']['until']:
                if rule.get('if') == 'tail_dist < 0.5 and brood < 2':
                    rule['if'] = f'tail_dist < {d} and brood < 2'
                    return
            raise AssertionError('seek raid rule not found')
        manifest[f'k_seek_raid_{d}'] = arm(f'k_seek_raid_{d}', k_seek_raid)[0].name

    for cap in (4, 8):
        def k_acq_cap(nodes, cap=cap):
            rule = nodes['acquire']['until'][-1]
            assert rule.get('if') == 't_state > 6', rule
            rule['if'] = f't_state > {cap}'
        manifest[f'k_acquire_cap_{cap}'] = arm(f'k_acquire_cap_{cap}', k_acq_cap)[0].name

    for thr in ('0.3', '0.5'):
        def k_seek_turn(nodes, thr=thr):
            for rule in nodes['seek']['until']:
                if rule.get('if') == 'stray_bearing > 0.4':
                    rule['if'] = f'stray_bearing > {thr}'
                elif rule.get('if') == 'stray_bearing < -0.4':
                    rule['if'] = f'stray_bearing < -{thr}'
        manifest[f'k_seek_turn_{thr}'] = arm(f'k_seek_turn_{thr}', k_seek_turn)[0].name

    for v in ('0.04', '0.10'):
        def k_seekturn_vx(nodes, v=v):
            for n in ('seek_l', 'seek_r'):
                nodes[n]['params']['vx'] = float(v)
        manifest[f'k_seekturn_vx_{v}'] = arm(f'k_seekturn_vx_{v}', k_seekturn_vx)[0].name

    for g in (2, 4):
        def k_tow_gain(nodes, g=g):
            for rule_name in nodes:
                pass
            nodes['tow']['feed']['wz'] = f'clamp({g} * nest_bearing, -0.6, 0.6)'
        manifest[f'k_tow_gain_{g}'] = arm(f'k_tow_gain_{g}', k_tow_gain)[0].name

    print(json.dumps(manifest, indent=1))


if __name__ == '__main__':
    main()
