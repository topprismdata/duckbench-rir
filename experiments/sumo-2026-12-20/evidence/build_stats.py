#!/usr/bin/env python3
"""Rated-play evidence closure (R1-01/R1-02 closure): all stats derived from raw API
match JSONs. No hand-joined numbers. Writes rated_summary.json."""
import json, glob, collections, hashlib, os

def own_side(d):
    return 'b' if d.get('own', {}).get('side') == 'b' else 'a'

rows = []
closure = collections.Counter()
for f in sorted(glob.glob('matches/*.json')):
    d = json.load(open(f))
    own = own_side(d); opp = 'a' if own == 'b' else 'b'
    A, B = d['a'], d['b']
    me, op = (A, B) if own == 'a' else (B, A)
    eps = d['episodes']
    pa, pb = d['points']['a'], d['points']['b']
    myp, oppp = (pa, pb) if own == 'a' else (pb, pa)
    w = sum(1 for e in eps if e['winner'] == own)
    l = sum(1 for e in eps if e['winner'] == opp)
    dr = sum(1 for e in eps if e['winner'] not in ('a', 'b'))
    assert len(eps) == 6, (d['id'], len(eps))
    assert abs(w + 0.5 * dr - myp) < 1e-9, (d['id'], 'points mismatch')
    res = 'W' if w > l else ('L' if l > w else 'D')  # match verdict by round points
    closure['matches'] += 1; closure['rounds'] += len(eps)
    for e in eps:
        mine = e['lost_by'].get(own); theirs = e['lost_by'].get(opp)
        out = 'W' if e['winner'] == own else ('L' if e['winner'] == opp else 'D')
        closure['r' + out] += 1
        closure[f"out:{out}:{e['end']['reason']}"] += 1
        closure['myfalls'] += (e.get('fell_count') or {}).get(own, 0)
        closure['oppfalls'] += (e.get('fell_count') or {}).get(opp, 0)
    rounds_me = {}
    mrec = dict(id=d['id'], created=d['created_at'][:10], opponent=op['handle'],
                opp_entry=op['entry_id'], opp_rating=op.get('rating_before'),
                opp_minutes=(op.get('trained') or {}).get('minutes'),
                opp_model=(op.get('trained') or {}).get('model'),
                my_rating=me.get('rating_before'), result=res,
                my_points=myp, opp_points=oppp, rounds=w, rounds_lost=l, rounds_drawn=dr,
                my_falls=sum((e.get('fell_count') or {}).get(own, 0) for e in eps),
                opp_falls=sum((e.get('fell_count') or {}).get(opp, 0) for e in eps))
    rows.append(mrec)

per_opp = collections.defaultdict(lambda: collections.Counter())
for r in rows:
    c = per_opp[r['opponent']]
    c['matches'] += 1
    c['result:' + r['result']] += 1
    c['rounds'] += 6
    c['my_falls'] += r['my_falls']; c['opp_falls'] += r['opp_falls']

# R2-07 closure evidence (unique identity + per-match points consistency)
uniq_ids = {r['id'] for r in rows}
uniq_rounds = set()
non_six = 0
pts_mismatch = 0
for f in sorted(glob.glob('matches/*.json')):
    d = json.load(open(f))
    eps = d['episodes']
    if len(eps) != 6:
        non_six += 1
    own = own_side(d)
    pa, pb = d['points']['a'], d['points']['b']
    myp = pa if own == 'a' else pb
    acc = sum(2 if e['winner'] == own else (1 if e['winner'] not in ('a', 'b') else 0) for e in eps) / 2
    if abs(acc - myp) > 1e-9:
        pts_mismatch += 1
    for e in eps:
        uniq_rounds.add((d['id'], e['ordinal']))

out = {
    'generated_by': 'build_stats.py (script-derived; no hand-joined numbers)',
    'closure_evidence': {
        'unique_match_ids': len(uniq_ids),
        'duplicate_match_ids': len(rows) - len(uniq_ids),
        'unique_round_keys': len(uniq_rounds),
        'duplicate_round_keys': (50 * 6) - len(uniq_rounds),
        'matches_with_non_six_rounds': non_six,
        'match_points_mismatches': pts_mismatch,
    },
    'source_files': sorted(os.path.basename(f) for f in glob.glob('matches/*.json')),
    'window': 'the entry API recent-50 rated matches of entry pvl1vjvewbyn (of 84 career; '
              'window starts 2026-12-19, includes only these 50; career totals kept separate)',
    'closure': {k: v for k, v in sorted(closure.items())},
    'checks': {
        'matches_50': closure['matches'] == 50,
        'rounds_300': closure['rounds'] == 300,
        'round_WLD_114_160_26': [closure['rW'], closure['rL'], closure['rD']] == [114, 160, 26],
        'match_WLD_12_31_7': sum(1 for r in rows if r['result'] == 'W') == 12
                             and sum(1 for r in rows if r['result'] == 'L') == 31
                             and sum(1 for r in rows if r['result'] == 'D') == 7,
    },
    'termination_matrix': {  # outcome x end reason, rounds
        'timeout': {o: closure[f'out:{o}:timeout'] for o in ('W', 'L', 'D')},
        'fell_off': {o: closure[f'out:{o}:fell_off'] for o in ('W', 'L', 'D')},
        'down': {o: closure[f'out:{o}:down'] for o in ('W', 'L', 'D')},
        'red_zone': {o: closure[f'out:{o}:red_zone'] for o in ('W', 'L', 'D')},
    },
    'timeout_rates': {
        'timeout_rounds': closure['out:W:timeout'] + closure['out:L:timeout'] + closure['out:D:timeout'],
        'win_rate_in_timeout': round(closure['out:W:timeout'] / (closure['out:W:timeout'] + closure['out:L:timeout'] + closure['out:D:timeout']), 4),
        'loss_rate_in_timeout': round(closure['out:L:timeout'] / (closure['out:W:timeout'] + closure['out:L:timeout'] + closure['out:D:timeout']), 4),
        'timeout_loss_share_of_all_rounds': round(closure['out:L:timeout'] / closure['rounds'], 4),
    },
    'falls_per_round': round(closure['myfalls'] / closure['rounds'], 3),
    'matches': rows,
    'per_opponent': {k: dict(v) for k, v in sorted(per_opp.items(), key=lambda kv: -kv[1]['matches'])},
}
ok = all(out['checks'].values())
out['closure_ok'] = ok
json.dump(out, open('rated_summary.json', 'w'), indent=1)
print('closure_ok:', ok)
print(json.dumps(out['termination_matrix'], indent=1))
print(json.dumps(out['timeout_rates'], indent=1))
print('falls/round:', out['falls_per_round'])
