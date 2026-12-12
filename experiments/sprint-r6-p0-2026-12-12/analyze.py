"""Recompute the frozen P0 contrast, the BACK-graph diagnostic and the as-declared replay, offline.

Deterministic: reads only the archived CLI JSON in this directory. No training, no submission,
no confirmation band (2002-2385) is ever read here.
"""
import hashlib
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent
DG11R = 'mv_1eb43cdeffba'
R48 = 'mv_309871ec9f73'
BANDS = {'32-63': 32, '1264-1295': 1264}
CONFIRMATION = set(range(2002, 2386))


def panel(path, arm, pin, band):
    """Load one official-CLI panel JSON and re-derive its headline from raw per-seed finish_t."""
    doc = json.loads((ROOT / path).read_bytes())
    nodes = ['run,finish'] if arm == 'B' else ['run', 'finish']
    if not doc['valid'] or doc['challenge'] != 'sprint v6' or doc['moves'] != [f'{n} ← {pin}' for n in nodes]:
        raise ValueError(f'{path}: unexpected challenge, validity or move binding: {doc["moves"]}')
    rows = sorted(doc['seeds'], key=lambda r: r['seed'])
    seeds = [r['seed'] for r in rows]
    if seeds != list(range(BANDS[band], BANDS[band] + 32)):
        raise ValueError(f'{path}: missing, duplicate or wrong seed')
    if set(seeds) & CONFIRMATION:
        raise AssertionError(f'{path}: touched the sealed confirmation band')
    if not all(r['timeline'].startswith('0 run(walk), 1.8 finish(walk),') for r in rows):
        raise ValueError(f'{path}: t>=1.8 transition not established')
    x = np.array([r['milestones']['finish_t'] if r['finished'] else 30.0 for r in rows])
    if not np.isfinite(x).all() or abs(score(x) - doc['result']) > 0.000501:
        raise ValueError(f'{path}: headline mismatch (recomputed {score(x):.6f} vs CLI {doc["result"]})')
    return x, rows


def score(x):
    """Sprint headline: mean of the best half of the seed results (16 of 32 here)."""
    return np.sort(x, axis=-1)[..., :16].mean(axis=-1)


def stats(x, rows):
    return dict(n=len(x), best16_s=score(x), mean_s=x.mean(), median_s=float(np.median(x)),
                p90_s=float(np.quantile(x, .90)), p95_s=float(np.quantile(x, .95)), max_s=x.max(),
                dnf_rate=sum(not r['finished'] for r in rows) / len(rows),
                falls_full_sim=sum(r['falls'] for r in rows))


def compare(b, c):
    """Paired B/C contrast; bootstrap re-draws both arms together so the best-16 rank is resampled."""
    (x, rb), (y, rc) = b, c
    ix = np.random.Generator(np.random.PCG64(1206)).integers(32, size=(10000, 32))
    samples = 1000 * (score(y[ix]) - score(x[ix]))
    return dict(B=stats(x, rb), C=stats(y, rc), delta_ms=1000 * float(score(y) - score(x)),
                paired_ci95_ms=[float(v) for v in np.quantile(samples, [.025, .975])],
                paired_median_ms=float(np.median((y - x) * 1000)),
                equal_finish=int((x == y).sum()), identical_seed_records=rb == rc,
                pairs=[dict(seed=r['seed'], B_s=float(u), C_s=float(v), delta_ms=float((v - u) * 1000))
                       for r, u, v in zip(rb, x, y, strict=True)])


def contrast(paths, pin, band):
    """Run one matched B/C pair on a given pin and band."""
    return compare(*(panel(p, arm, pin, band) for arm, p in zip('BC', paths)))


def main():
    primary, back, declared = {}, {}, {}
    for band in BANDS:
        primary[band] = contrast([f'raw/{band}-{a}-1.80.json' for a in 'BC'], DG11R, band)
    for band in BANDS:
        back[f'DG11R-{band}'] = contrast([f'diagnostic/check-DG11R-{band}-{a}.json' for a in 'BC'],
                                         DG11R, band)
    back['r48-32-63'] = contrast(['diagnostic/check-r48-32-63-B.json', 'diagnostic/check-r48-32-63-C.json'],
                                 R48, '32-63')
    declared['32-63'] = contrast(['diagnostic/replay-as-declared-B.json', 'diagnostic/replay-as-declared-C.json'],
                                 DG11R, '32-63')

    receipts = {r['artifact_sha256']: r for r in map(json.loads,
                  (ROOT / 'diagnostic/receipts.jsonl').read_text().splitlines())}
    legacy = {}
    for path, arm, pin in [('freeze/R5-B.json', 'B', DG11R), ('diagnostic/legacy-C.json', 'C', R48)]:
        digest = hashlib.sha256((ROOT / path).read_bytes()).hexdigest()
        if digest not in receipts:
            raise ValueError(f'{path}: not the fleet-ledger registered artifact')
        x, rows = panel(path, arm, pin, '32-63')
        legacy[arm] = dict(pin=pin, sha256=digest, **stats(x, rows))

    # Negative controls (run with --selftest): a wrong band and a wrong pin must be rejected,
    # not silently accepted. Kept out of main()'s stdout so results.json stays pure JSON.
    if '--selftest' in sys.argv:
        for args, why in [(('freeze/R5-B.json', 'B', R48, '32-63'), 'wrong pin'),
                          (('raw/32-63-B-1.80.json', 'B', DG11R, '1264-1295'), 'wrong band'),
                          (('raw/32-63-B-1.80.json', 'C', DG11R, '32-63'), 'wrong arm label')]:
            try:
                panel(*args)
            except ValueError:
                print(f'negative control ({why}) correctly rejected', file=sys.stderr)
            else:
                raise AssertionError(f'negative control ({why}) was accepted')
        # a mutation of the sealed band must fail closed
        CONFIRMATION.add(32)
        try:
            panel('raw/32-63-B-1.80.json', 'B', DG11R, '32-63')
        except AssertionError:
            print('negative control (sealed-band overlap) correctly blocked', file=sys.stderr)
        else:
            CONFIRMATION.discard(32)
            raise AssertionError('sealed confirmation band guard was accepted')
        CONFIRMATION.discard(32)

    gate = 'REPRODUCTION_FAILED'
    if abs(primary['32-63']['delta_ms'] - 38) <= 10:
        gate = 'GENERALIZED' if primary['1264-1295']['delta_ms'] >= 20 else 'SEED_DEPENDENT'
    weight_gap = 1000 * (back['r48-32-63']['C']['best16_s'] - back['DG11R-32-63']['C']['best16_s'])
    print(json.dumps(dict(
        primary=primary, gate=gate,
        attribution='INVALID_CONTROL: the historical pair changed weights, not entries',
        weight_only_gap_ms=weight_gap,
        legacy_pair=dict(B=legacy['B'], C=legacy['C'], same_weight=legacy['B']['pin'] == legacy['C']['pin'],
                         headline_gap_ms=1000 * (legacy['C']['best16_s'] - legacy['B']['best16_s'])),
        diagnostic_BACK_graph=back, as_declared_replay=declared),
        indent=2, allow_nan=False))


if __name__ == '__main__':
    main()
