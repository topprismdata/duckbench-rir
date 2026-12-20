#!/usr/bin/env python3
"""Seed pool disjointness vs the expanded historical-exposure roster (R2-01).
Exit 0 = pools sized right and disjoint from every roster union."""
import json, re, sys, os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)

def expand(s):
    m = re.match(r'^(\d+)-(\d+)$', s.strip())
    if m:
        a, b = int(m.group(1)), int(m.group(2))
        return list(range(a, b + 1))
    return [int(x) for x in s.split(',')]

reg = json.load(open(f'{ROOT}/contracts/seed_registry.json'))
ros = json.load(open(f'{ROOT}/contracts/seed_exposure_roster.json'))
pools = {k: set(expand(v['seeds'])) for k, v in reg['pools'].items()}

sumo_union = set()
for s in ros['sumo_exposed_sets']:
    sumo_union |= set(expand(s['seeds']))
cross_union = set()
for s in ros['cross_challenge_disclosed_sets']:
    cross_union |= set(expand(s['seeds']))
conservative = sumo_union | cross_union

errs = []
# internal disjointness
names = ['DEV', 'SELECTION', 'FINAL']
for i, a in enumerate(names):
    for b in names[i + 1:]:
        ov = pools[a] & pools[b]
        if ov: errs.append(f'{a} ∩ {b} = {sorted(ov)}')
# vs roster unions (DEV is declared-exposed by design: overlap there is registered, not an error)
for name in names:
    if name == 'DEV':
        continue
    ov = pools[name] & sumo_union
    if ov: errs.append(f'{name} ∩ sumo_exposed = {sorted(ov)}')
    ov = pools[name] & cross_union
    if ov: errs.append(f'{name} ∩ cross_challenge_disclosed = {sorted(ov)}')
# EXCLUDED must cover the conservative union outside DEV (DEV declares its own exposure)
if not (conservative - pools['DEV']) <= pools['EXCLUDED']:
    errs.append(f'EXCLUDED does not cover conservative union\\DEV: missing {sorted((conservative - pools["DEV"]) - pools["EXCLUDED"])}')
# sizes
for name, want in (('DEV', 32), ('SELECTION', 36), ('FINAL', 32)):
    if len(pools[name]) != want: errs.append(f'{name} size {len(pools[name])} != {want}')
# high-index mechanics sanity: pools above 131 exist
if min(pools['SELECTION']) <= 131: errs.append('SELECTION must start above DEV range')
if errs:
    print('FAIL'); [print(' -', e) for e in errs]; sys.exit(1)
# honest accounting (R3b 5.1): EXCLUDED covers the non-DEV part of the union; DEV declares its own exposure
covered_by_excluded = len((conservative - pools['DEV']) & pools['EXCLUDED'])
covered_by_dev = len(conservative & pools['DEV'])
print(f'ok: DEV {len(pools["DEV"])} (declared-exposed), SELECTION {len(pools["SELECTION"])}, FINAL {len(pools["FINAL"])}')
print(f'conservative-exposed union = {len(conservative)} seeds: EXCLUDED covers {covered_by_excluded} of them, DEV covers {covered_by_dev}')
print(f'SELECTION & exposed = {len(pools["SELECTION"] & conservative)}; FINAL & exposed = {len(pools["FINAL"] & conservative)} (both must be 0)')
assert len(pools['EXCLUDED']) == 64 and len(pools['DEV']) == 32 and len(pools['SELECTION']) == 36 and len(pools['FINAL']) == 32
assert len(pools['SELECTION'] & conservative) == 0 and len(pools['FINAL'] & conservative) == 0
assert not (pools['SELECTION'] & pools['FINAL'])
