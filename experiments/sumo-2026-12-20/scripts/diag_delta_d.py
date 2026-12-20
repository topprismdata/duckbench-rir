#!/usr/bin/env python3
"""Paired terminal delta-d diagnostic (gate_contract.paired_deltad_diagnostic).

delta_d = d_self - d_opp at the final frame of timeout-decided rounds, decoded from
DUCKTRJ2 episode trajs (trunk xy at qpos[adr+0:2]; ring centre at origin).
Pairing: same seed x side where BOTH runs reached the timeout decision.

Usage:
  python3 diag_delta_d.py --cand-run DIR_A --base-run DIR_B [--out file.json]

Each DIR is a run folder containing run.json and episode-<n>.traj files.
"""
import argparse, json, glob, math, os, re, statistics, struct, sys


def decode_terminal(path):
    """-> (nq, n_frames, duck_d[2], end_reason, t, seed, swapped, winner) or None."""
    b = open(path, 'rb').read()
    if b[:8] != b'DUCKTRJ2':
        raise ValueError(f'{path}: not DUCKTRJ2')
    nq, fr, extra = struct.unpack('<III', b[8:20])
    stride = nq + extra
    tail = b[20:20 + 4 * fr * stride]
    if len(tail) != 4 * fr * stride:
        raise ValueError(f'{path}: truncated')
    vals = struct.unpack(f'<{fr * stride}f', tail)
    last = vals[(fr - 1) * stride:(fr) * stride]
    return nq, fr, last


def run_episodes(run_dir):
    """-> {key: {seed, swapped, winner, end, adr, dx, dy}} parsed from run.json + trajs."""
    run = json.load(open(os.path.join(run_dir, 'run.json')))
    m = run['match'] if 'match' in run else run
    adr = m['frames']['duck_qpos_adr']
    out = {}
    for e in m['episodes']:
        tf = e.get('traj_file')
        if not tf:
            continue
        p = os.path.join(run_dir, tf)
        if not os.path.exists(p):
            continue
        nq, fr, last = decode_terminal(p)
        ds = [math.hypot(last[a], last[a + 1]) for a in adr]
        out[(e['seed'], e.get('swapped', False))] = dict(
            winner=e['winner'], end=e['end'], ds=ds,
            frames=fr, dur=(fr - 1) / 50.0)
    return out


def pct(xs, q):
    xs = sorted(xs)
    if not xs:
        return None
    i = max(0, min(len(xs) - 1, int(round(q * (len(xs) - 1)))))
    return xs[i]


def _consistency(ep_meta, dur, draw_band=0.03):
    """gate_contract.paired_deltad_diagnostic.consistency_checks. -> anomaly list."""
    bad = []
    if abs(dur - ep_meta['end']['t']) > 0.02 + 1e-9:
        bad.append('traj duration disagrees with end.t')
    return bad


def paired_deltad(cand_dir, base_dir, min_pairs=10):
    """cand vs base on same (seed, swapped) timeout-decided rounds.
    PRIMARY: median over pairs of (dd_cand - dd_base) computed within each pair.
    Marginal quantiles are supplementary. <10 pairs or any decode/consistency
    failure -> status NOT_EVALUABLE (pure diagnostic; cannot affect any gate).
    R3b: decode errors are CONVERTED to NOT_EVALUABLE here - the entry point never
    raises, never fills zeros, and cannot leak into G5."""
    try:
        return _paired_deltad_inner(cand_dir, base_dir, min_pairs)
    except (ValueError, OSError, KeyError, struct.error) as e:
        return dict(status='NOT_EVALUABLE', paired_rounds=0, anomalies=[str(e)],
                    reason=f'decode/consistency failure: {e}')


def _paired_deltad_inner(cand_dir, base_dir, min_pairs=10):
    C, B = run_episodes(cand_dir), run_episodes(base_dir)
    rows = []
    anomalies = []
    for k in sorted(set(C) & set(B)):
        ce, be = C[k], B[k]
        if ce['end']['reason'] != 'timeout' or be['end']['reason'] != 'timeout':
            continue
        for tag, e in (('cand', ce), ('base', be)):
            for a in _consistency(e, e['dur']):
                anomalies.append(f'{tag} seed {k[0]} swapped {k[1]}: {a}')
        rows.append(dict(seed=k[0], swapped=k[1],
                         cand_dd=round(ce['ds'][0] - ce['ds'][1], 4),
                         base_dd=round(be['ds'][0] - be['ds'][1], 4),
                         cand_end_t=ce['end']['t'], base_end_t=be['end']['t']))
    dd = [r['cand_dd'] - r['base_dd'] for r in rows]
    cand_dds = [r['cand_dd'] for r in rows]
    base_dds = [r['base_dd'] for r in rows]
    if len(rows) < min_pairs or anomalies:
        return dict(status='NOT_EVALUABLE', paired_rounds=len(rows), anomalies=anomalies,
                    reason=('paired rounds < %d' % min_pairs) if len(rows) < min_pairs
                           else 'consistency anomalies present', rows=rows)
    return dict(status='EVALUABLE', paired_rounds=len(rows), anomalies=[],
                rows=rows,
                paired_median_diff=dict(  # PRIMARY (R2-04: within-pair differences first)
                    n=len(dd), median=statistics.median(dd),  # R3d-07: true median (even-n aware)
                    p10=pct(dd, .10), p90=pct(dd, .90),
                    cand_better=sum(1 for x in dd if x < 0),
                    cand_worse=sum(1 for x in dd if x > 0),
                    crossing_band_cand=sum(1 for r in rows
                                           if r['cand_dd'] <= -0.03 < r['base_dd']),
                    crossing_band_base=sum(1 for r in rows
                                           if r['base_dd'] <= -0.03 < r['cand_dd'])),
                cand_dd_marginal=dict(n=len(cand_dds), p10=pct(cand_dds, .10),
                                      p25=pct(cand_dds, .25), p50=pct(cand_dds, .50),
                                      p75=pct(cand_dds, .75), p90=pct(cand_dds, .90)),
                base_dd_marginal=dict(n=len(base_dds), p10=pct(base_dds, .10),
                                      p25=pct(base_dds, .25), p50=pct(base_dds, .50),
                                      p75=pct(base_dds, .75), p90=pct(base_dds, .90)))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--cand-run', required=True)
    ap.add_argument('--base-run', required=True)
    ap.add_argument('--out')
    a = ap.parse_args()
    res = paired_deltad(a.cand_run, a.base_run)
    print(json.dumps({k: v for k, v in res.items() if k != 'rows'}, indent=1))
    if a.out:
        json.dump(res, open(a.out, 'w'), indent=1)


if __name__ == '__main__':
    main()
