#!/usr/bin/env python3
"""Recompute r19 erratum numbers from the frozen run (v15 G4 20261222-010947-2e40ff).

Outputs reproduced evidence for the r19-acquire-round1.md erratum block:
- acquire entries, visit-duration buckets, alternation count, win/loss end medians.
"""
import json, statistics

RUN = '/Users/guohongbin/1-Projects/duckbench-rir/.duckbench-home/runs/20261222-010947-2e40ff/run.json'

d = json.load(open(RUN))
eps = d['match']['episodes']
print('run', d['run_id'], 'record', d['match']['record'], 'episodes', len(eps))

# A. acquire entries and durations
durs = []
short_raid = 0
for ep in eps:
    ev = ep['events']['a']
    for i, e in enumerate(ev):
        if e['type'] == 'node_enter' and e.get('node') == 'acquire':
            nxt = next((x for x in ev[i+1:] if x['type'] == 'node_enter'), None)
            end_t = nxt['t'] if nxt else ep['end']['t']
            dur = end_t - e['t']
            durs.append((round(dur, 2), nxt.get('node') if nxt else 'END'))
short = [x for x in durs if x[0] <= 0.1]
short_to_raid = [x for x in durs if x[0] <= 0.1 and x[1] == 'raid']
fullspin = [x for x in durs if x[0] >= 6.0]
print('acquire entries total:', len(durs))
print('  dur <= 0.1s:', len(short), '| of those -> raid:', len(short_to_raid))
print('  dur == 6.1s (cap):', len([x for x in durs if x[0] == 6.1]))
print('  dur >= 6.0s:', len(fullspin))
from collections import Counter
print('  top durations:', Counter(x[0] for x in durs).most_common(8))

# B. alternation: adjacent node_enter seek/acquire pairs with dt <= 0.15s
alt_all = 0
alt_acq_seek = 0
for ep in eps:
    ne = [e for e in ep['events']['a'] if e['type'] == 'node_enter']
    for a, b in zip(ne, ne[1:]):
        pair = {a.get('node'), b.get('node')}
        if b['t'] - a['t'] <= 0.15 and pair == {'seek', 'acquire'}:
            alt_all += 1
            if a.get('node') == 'acquire' and b.get('node') == 'seek':
                alt_acq_seek += 1
print('seek<->acquire transitions <=0.15s:', alt_all, '(acquire->seek direction:', alt_acq_seek, ')')

# C. win/loss end medians
wt = sorted(ep['end']['t'] for ep in eps if ep['winner'] == 'a')
lt = sorted(ep['end']['t'] for ep in eps if ep['winner'] != 'a')
print('wins n', len(wt), 'median end', statistics.median(wt))
print('losses n', len(lt), 'median end', statistics.median(lt))
print('losses ending in acquire:', sum(1 for ep in eps if ep['winner'] != 'a' and ep['events']['a'][-1].get('node') == 'acquire'))
