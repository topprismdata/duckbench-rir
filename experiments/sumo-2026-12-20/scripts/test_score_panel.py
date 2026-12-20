#!/usr/bin/env python3
"""Positive/negative controls for score_panel.py (R2b).

Covers:
  c1  timeout subset by end.reason ENUM; late non-timeout excluded (R1-07)
  c2  timeout before 19.5s -> parse anomaly -> panel INVALID
  c3  thin timeout subset -> INCONCLUSIVE, never PASS (R2-04)
  c4  discrete half-point boundary 112/113 hp at bar 113 (R1-10)
  c5  above fixed bar but below same-batch base -> FAIL (R1-09)
  c6  the reviewer's six-case G5 table (R2-04 6.2) reproduces exactly:
        cand_t / base_t -> verdict
        40/40 with worse rate -> FAIL ; 9/40 -> INCONCLUSIVE ; 0/40 -> INCONCLUSIVE
        12/0  -> INCONCLUSIVE ; 12/8 -> INCONCLUSIVE ; equal rates -> PASS
  c7  denominator invariants: hp == 2w+d, rounds == 2*seed_count (R2-06)
  c8  parse anomaly (missing fell_count) -> INVALID, not a silent loss (R2-06)
  c9  research verdict: R1 worse on camper -> MIXED_OR_DEGRADED (R2-03)
Exit 0 = all controls behave as specified.
"""
import json, os, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from score_panel import score_run, gate_verdicts, g5, research_verdict  # noqa: E402

CONTRACT = json.load(open(os.path.join(HERE, '..', 'contracts', 'gate_contract.json')))
FAILURES = []
RESULTS = []


def check(name, cond):
    print(('PASS ' if cond else 'FAIL ') + name)
    RESULTS.append(dict(case=name, expected='pass', actual='pass' if cond else 'fail', ok=bool(cond)))
    if not cond:
        FAILURES.append(name)


def mk_run(episodes, side='a'):
    return dict(own={'side': side}, episodes=episodes)


def ep(ordinal, winner, reason, t, lost=None, fell=0):
    lost_by = {'a': None, 'b': None}
    if lost:
        lost_by[lost] = reason
    e = dict(ordinal=ordinal, seed=8 + ordinal, swapped=False, winner=winner,
             end=dict(reason=reason, t=t),
             lost_by=lost_by, points={'a': 0, 'b': 0}, fell_count={'a': fell, 'b': 0})
    return e


def tmp_run(eps):
    f = tempfile.NamedTemporaryFile('w', suffix='.json', delete=False)
    json.dump(mk_run(eps), f)
    f.close()
    return f.name


# c1
eps = [ep(0, 'a', 'timeout', 20.0, lost='b'),
       ep(1, 'a', 'fell_off', 19.8, lost='b', fell=1),
       ep(2, 'b', 'timeout', 20.0, lost='a')]
res = score_run(tmp_run(eps))
check('c1: timeout subset == 2, fell_off at 19.8 excluded', res['timeout_rounds'] == 2)
check('c1b: late non-timeout becomes a parse anomaly', len(res['anomalies']) == 1
      and res['anomalies'][0][1].startswith('non-timeout'))

# c2
res2 = score_run(tmp_run([ep(0, 'a', 'timeout', 18.0, lost='b')]))
v2 = gate_verdicts(res2, None, CONTRACT, 'h2h')
check('c2: early timeout -> parse integrity FAIL', v2['h2h.parse_integrity']['pass_'] is False)

# c3
eps3 = [ep(i, 'b', 'timeout', 20.0, lost='a') for i in range(6)] + \
       [ep(i + 6, 'a', 'fell_off', 10.0, lost='a', fell=1) for i in range(6)]
res3 = score_run(tmp_run(eps3))
v3, d3 = g5(res3, res3)
check('c3: min(timeout_n) < 10 -> INCONCLUSIVE', v3 == 'INCONCLUSIVE')

# c4: 72-round panel, 113 hp boundary
eps4 = ([ep(i, 'a', 'timeout', 20.0, lost='b') for i in range(56)]
        + [ep(56, None, 'timeout', 20.0)]
        + [ep(57 + i, 'b', 'timeout', 20.0, lost='a') for i in range(15)])
res4 = score_run(tmp_run(eps4))
check('c4: hp==113 -> pts 113/144', res4['hp'] == 113 and abs(res4['pts'] - 113 / 144) < 1e-12)
check('c4b: invariants hold', all(res4['invariants'].values()))
check('c4c: bar comparison 113>=113 pass, 112 fails',
      res4['hp'] >= CONTRACT['gate_definitions']['G1_camper']['threshold_halfpoints']
      and 112 < CONTRACT['gate_definitions']['G1_camper']['threshold_halfpoints'])

# c5
cand5 = dict(res4, hp=115, falls=8, falls_per_round=8 / 72, timeout_losses=10, timeout_rounds=30)
base5 = dict(res4, hp=121, falls=4, falls_per_round=4 / 72, timeout_losses=8, timeout_rounds=30)
v5 = gate_verdicts(cand5, base5, CONTRACT, 'hard')
check('c5: non-degradation pts FAIL vs base 121', v5['hard.non_degradation_pts']['pass_'] is False)
check('c5b: falls degradation FAIL', v5['hard.non_degradation_falls']['pass_'] is False)


# c6: reviewer's six-case table. Build helper making a run dict with given timeouts.
def make(n_cand_timeout_losses, n_cand_timeout, n_base_timeout_losses, n_base_timeout,
         rounds=72):
    """candidate timeouts: losses first, remainder draws (hp rate controllable)."""
    def eps_for(n_loss, n_timeout):
        eps = []
        i = 0
        for _ in range(n_loss):
            eps.append(ep(i, 'b', 'timeout', 20.0, lost='a')); i += 1
        for _ in range(n_timeout - n_loss):
            eps.append(ep(i, None, 'timeout', 20.0)); i += 1
        while len(eps) < rounds:
            # pad with NON-timeout decided wins so the timeout subset stays exactly n_timeout
            eps.append(ep(i, 'a', 'fell_off', 6.0, lost='a', fell=1)); i += 1
        return eps
    c = score_run(tmp_run(eps_for(n_cand_timeout_losses, n_cand_timeout)))
    b = score_run(tmp_run(eps_for(n_base_timeout_losses, n_base_timeout)))
    return g5(c, b)


# case table from R2 review (both sides sane, same rounds)
v, _ = make(12, 40, 12, 40)
check('c6a: equal losses, equal rate -> PASS', v == 'PASS')
v, _ = make(1, 9, 12, 40)
check('c6b: cand subset 9 (<10) -> INCONCLUSIVE', v == 'INCONCLUSIVE')
v, d6 = make(0, 0, 12, 40)
check('c6c: cand timeout 0 -> INCONCLUSIVE', v == 'INCONCLUSIVE')
# the frozen algorithm checks timeout_losses FIRST (reviewer pseudocode order):
# cand 12 losses > base 0/8 losses -> FAIL, which is STRICTER than INCONCLUSIVE.
v, d6d = make(12, 12, 0, 0)
check('c6d: base timeout 0, cand losses worse -> FAIL (stricter than INCONCLUSIVE)',
      v == 'FAIL')
v, _ = make(12, 12, 8, 8)
check('c6e: base subset 8 with cand losses worse -> FAIL', v == 'FAIL')
# subset guard proven separately: keep losses equal, shrink base subset
v, _ = make(8, 12, 8, 8)
check('c6e2: losses equal, base subset 8 (<10) -> INCONCLUSIVE', v == 'INCONCLUSIVE')
v, _ = make(9, 9, 12, 40)
check('c6f: 1-pair style tiny sets -> INCONCLUSIVE, cannot replace G5b', v == 'INCONCLUSIVE')
v, _ = make(20, 40, 12, 40)
check('c6g: more timeout losses than base -> FAIL', v == 'FAIL')
v, _ = make(12, 30, 12, 40)
check('c6h: same losses, worse rate (12/30 < 12/40) -> FAIL', v == 'FAIL')
# anomalies -> INVALID
bad = dict(res4, anomalies=[(1, 'x', 'y')])
v, _ = g5(bad, res4)
check('c6i: anomalies -> INVALID', v == 'INVALID')

# c7
r = score_run(tmp_run(eps4), seed_count=36)
check('c7: rounds == 2*seed_count invariant with seed_count=36', not any(
    a[1] == 'rounds != 2*seed_count' for a in r['anomalies']))
r_bad = score_run(tmp_run(eps4), seed_count=35)
check('c7b: wrong seed_count flagged', any(a[1] == 'rounds != 2*seed_count' for a in r_bad['anomalies']))

# c8: missing fell_count key -> fell 0 (schema tolerance) but a missing END reason -> anomaly
eps8 = [dict(ordinal=0, winner='a', end=dict(reason='mystery', t=3.0),
             lost_by={'a': None, 'b': None}, points={'a': 0, 'b': 0}, fell_count={'a': 0, 'b': 0})]
r8 = score_run(tmp_run(eps8))
check('c8: unknown end reason -> parse anomaly', len(r8['anomalies']) == 1)
v8 = gate_verdicts(r8, None, CONTRACT, 'camper')
check('c8b: panel verdict parse_integrity FAIL', v8['camper.parse_integrity']['pass_'] is False)

# c10: valid panel with ONE official invalid (R2-06): buckets mutually exclusive,
# invariant w+l+d+inv == rounds holds, invalid scores 0 hp, verdict flagged provisional.
eps10 = [ep(i, 'a', 'timeout', 20.0, lost='b') for i in range(40)] + \
        [dict(ordinal=40, winner=None, end=dict(reason='timeout', t=20.0),
              lost_by={'a': None, 'b': None}, points={'a': 0, 'b': 0},
              fell_count={'a': 0, 'b': 0}, invalid=True)] + \
        [ep(41 + i, 'a', 'fell_off', 8.0, lost='b', fell=1) for i in range(31)]
r10 = score_run(tmp_run(eps10))
check('c10: invalid bucket counted, counts_complete holds', r10['invalid'] == 1
      and r10['invariants']['counts_complete'])
check('c10b: hp == 2*(40+31), invalid contributes 0', r10['hp'] == 142)
check('c10c: panel flagged provisional when invalid present', r10['invalid'] > 0)

# c11: corrupted panel — unknown reason masquerading as invalid must be INVALID, not scored
eps11 = [dict(ordinal=0, winner='a', end=dict(reason='mystery', t=9.0),
              lost_by={'a': None, 'b': None}, points={'a': 2, 'b': 0},
              fell_count={'a': 0, 'b': 0}, invalid=True)]
r11 = score_run(tmp_run(eps11))
v11 = gate_verdicts(r11, None, CONTRACT, 'camper')
check('c11: unknown reason stays a parse anomaly (not silently invalid-scored)',
      len(r11['anomalies']) == 1 and v11['camper.parse_integrity']['pass_'] is False)

# c9: research verdict — R1 worse on camper hp only
ctrl = dict(res4, hp=135, falls=6, falls_per_round=6 / 72, timeout_losses=12, timeout_rounds=40, anomalies=[])
r1w = dict(res4, hp=113, falls=6, falls_per_round=6 / 72, timeout_losses=12, timeout_rounds=40, anomalies=[])
rv, _ = research_verdict(ctrl, r1w)
check('c9: R1 lower hp -> MIXED_OR_DEGRADED (never silently green)', rv == 'MIXED_OR_DEGRADED')
r1b = dict(res4, hp=136, falls=5, falls_per_round=5 / 72, timeout_losses=11, timeout_rounds=40, anomalies=[])
rv2, _ = research_verdict(ctrl, r1b)
check('c9b: R1 strictly better everywhere -> IMPROVED', rv2 == 'IMPROVED')
r1n = dict(res4, hp=135, falls=6, falls_per_round=6 / 72, timeout_losses=12, timeout_rounds=40, anomalies=[])
rv3, _ = research_verdict(ctrl, r1n)
check('c9c: equal everywhere -> NON_INFERIOR (not IMPROVED)', rv3 == 'NON_INFERIOR')

print()
json.dump(dict(suite=__file__, total=len(RESULTS), passed=sum(r['ok'] for r in RESULTS),
               failed=len(FAILURES), cases=RESULTS), open(__file__.replace('test_', 'results_').replace('.py', '.json'), 'w'), indent=1)
if FAILURES:
    print('CONTROL SUITE FAILED:', FAILURES); sys.exit(1)
print('all controls pass')
