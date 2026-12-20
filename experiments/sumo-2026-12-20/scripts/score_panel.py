#!/usr/bin/env python3
"""Score a sumo panel run JSON per contracts/gate_contract.json (R2b).

All gate numbers come from here. Scoring: win=2, draw=1, loss/invalid=0 half-points
(hp) per round; panel pts = hp / (2 * rounds). Timeout subset: end.reason enum only.
Enforces the contract invariants and the invalid-vs-parse-anomaly split.
"""
import json, math, os

VALID_REASONS = {'timeout', 'fell_off', 'down', 'red_zone'}


class ParseAnomaly(Exception):
    """Schema/consistency problem: panel verdict must be INVALID, not a scored loss."""


def score_run(run_path, own=None, seed_count=None):
    d = json.load(open(run_path))
    if own is None:
        own = 'b' if d.get('own', {}).get('side') == 'b' else 'a'
    opp = 'a' if own == 'b' else 'b'
    eps = d['match']['episodes'] if 'match' in d else d['episodes']
    hp = 0; w = l = dr = inv = 0; falls = 0
    timeout_rounds = []
    anomalies = []
    for e in eps:
        ordinal = e.get('ordinal')
        reason = e['end']['reason']
        t = float(e['end']['t'])
        if reason not in VALID_REASONS:
            anomalies.append((ordinal, 'unknown end.reason', reason))
            continue
        if reason == 'timeout' and t < 19.5:
            anomalies.append((ordinal, 'timeout before 19.5s', t))
        if reason != 'timeout' and t >= 19.5:
            anomalies.append((ordinal, 'non-timeout at t>=19.5 (negative control bucket)', reason))
        fell = (e.get('fell_count') or {}).get(own, 0)
        falls += fell
        if e.get('invalid'):
            inv += 1
            continue
        if e['winner'] == own:
            hp += 2; w += 1
        elif e['winner'] not in ('a', 'b'):
            hp += 1; dr += 1
        else:
            l += 1
        if reason == 'timeout':
            timeout_rounds.append(e)
    n = len(eps)
    if seed_count is not None and n != 2 * seed_count:
        anomalies.append((None, 'rounds != 2*seed_count', n))
    # R3f-01: the panel's frozen task keys, derived from the actual records
    keys = [f"{e.get('seed')}:{'b' if e.get('swapped') else 'a'}" for e in eps]
    dup_keys = len(keys) - len(set(keys))
    if dup_keys:
        anomalies.append((None, 'duplicate task keys (repeated/copied episodes)', dup_keys))
    thp = sum(2 if e['winner'] == own else (1 if e['winner'] not in ('a', 'b') else 0)
              for e in timeout_rounds)
    return dict(run_path=run_path, own=own, rounds=n, hp=hp, pts=hp / (2 * n),
                w=w, l=l, d=dr, invalid=inv, falls=falls, falls_per_round=falls / n,
                timeout_rounds=len(timeout_rounds), timeout_hp=thp,
                timeout_losses=sum(1 for e in timeout_rounds if e['winner'] == opp),
                red_zone_losses=sum(1 for e in eps if (e.get('lost_by') or {}).get(own) == 'red_zone'),
                anomalies=anomalies,
                keys=keys, unique_keys=len(set(keys)), duplicate_keys=dup_keys,
                invariants=dict(
                    hp_identity=hp == 2 * w + dr,
                    counts_complete=w + l + dr + inv == n,
                    hp_in_range=0 <= hp <= 2 * n))


def g5(cand, base):
    """Frozen G5 algorithm (gate_contract.G5_timeout.algorithm_frozen). Per panel."""
    if cand['anomalies'] or base['anomalies'] or not cand['invariants']['counts_complete'] \
            or not base['invariants']['counts_complete'] or cand['rounds'] != base['rounds']:
        return 'INVALID', dict(reason='panel pair invalid or anomalies present',
                               cand_anom=len(cand['anomalies']), base_anom=len(base['anomalies']))
    if cand['timeout_losses'] > base['timeout_losses']:
        return 'FAIL', dict(rule='timeout_losses worse than base',
                            cand=cand['timeout_losses'], base=base['timeout_losses'])
    if min(cand['timeout_rounds'], base['timeout_rounds']) < 10:
        return 'INCONCLUSIVE', dict(rule='timeout subset < 10 rounds',
                                    cand_n=cand['timeout_rounds'], base_n=base['timeout_rounds'])
    # cross-multiplied pts-rate comparison: cand_hp/cand_n < base_hp/base_n -> FAIL
    if cand['timeout_hp'] * base['timeout_rounds'] < base['timeout_hp'] * cand['timeout_rounds']:
        return 'FAIL', dict(rule='timeout pts rate worse than base',
                            cand_rate=cand['timeout_hp'] / cand['timeout_rounds'],
                            base_rate=base['timeout_hp'] / base['timeout_rounds'])
    return 'PASS', dict(cand_loss_share=cand['timeout_losses'] / cand['rounds'],
                        base_loss_share=base['timeout_losses'] / base['rounds'],
                        cand_rate=cand['timeout_hp'] / cand['timeout_rounds'],
                        base_rate=base['timeout_hp'] / base['timeout_rounds'])


def gate_verdicts(cand, base, contract, panel):
    """G1-G5 rows for one panel. base=None only valid for a first-pass sanity print:
    gates that need the base then report MISSING_BASE (never PASS)."""
    gd = contract['gate_definitions']
    fixed_bar = {'camper': gd['G1_camper']['threshold_halfpoints'],
                 'hard': gd['G2_hard']['threshold_halfpoints'],
                 'h2h': gd['G3_h2h']['threshold_halfpoints']}[panel]
    v = {}
    if cand['anomalies'] or not all(cand['invariants'].values()):
        v[f'{panel}.parse_integrity'] = dict(pass_=False, detail=dict(anomalies=cand['anomalies'],
                                                                      invariants=cand['invariants']))
        return v
    v[f'{panel}.parse_integrity'] = dict(pass_=True, detail=dict(anomalies=[]),
                                         provisional=(cand['invalid'] > 0) or (base is not None and base['invalid'] > 0))
    v[f'{panel}.fixed_bar'] = dict(pass_=cand['hp'] >= fixed_bar,
                                   detail=dict(cand_hp=cand['hp'], bar=fixed_bar, cand_pts=cand['pts']))
    if base is None:
        v[f'{panel}.non_degradation_pts'] = dict(pass_=False, missing_base=True)
        v[f'{panel}.non_degradation_falls'] = dict(pass_=False, missing_base=True)
        v[f'{panel}.G5'] = dict(pass_=False, missing_base=True)
        return v
    v[f'{panel}.non_degradation_pts'] = dict(pass_=cand['hp'] >= base['hp'],
                                             detail=dict(cand_hp=cand['hp'], base_hp=base['hp']))
    v[f'{panel}.non_degradation_falls'] = dict(
        pass_=cand['falls_per_round'] <= base['falls_per_round'],
        detail=dict(cand_fpr=cand['falls_per_round'], base_fpr=base['falls_per_round']))
    verdict, detail = g5(cand, base)
    v[f'{panel}.G5'] = dict(pass_=verdict == 'PASS', verdict=verdict, detail=detail)
    return v


def research_verdict(ctrl, r1):
    """gate_contract.G_research_CTRL_vs_R1 on the shared camper/hard panel results."""
    if ctrl['anomalies'] or r1['anomalies']:
        return 'INVALID', dict(reason='anomalies present')
    rows = []
    for panel in ('camper', 'hard'):
        rows.append((f'{panel}_hp_noninferior', r1['hp'] >= ctrl['hp']))
        rows.append((f'{panel}_falls_noninferior', r1['falls_per_round'] <= ctrl['falls_per_round']))
        rows.append((f'{panel}_timeout_share_noninferior',
                     r1['timeout_losses'] / r1['rounds'] <= ctrl['timeout_losses'] / ctrl['rounds']))
    ok = all(x for _, x in rows)
    if not ok:
        return 'MIXED_OR_DEGRADED', dict(checks=rows)
    improved = r1['hp'] > ctrl['hp']  # preregistered primary: camper/hard hp any strictly greater
    return ('IMPROVED' if improved else 'NON_INFERIOR'), dict(checks=rows)


def main():
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument('--candidate', required=True)
    ap.add_argument('--baseline')
    ap.add_argument('--panel', required=True, choices=['camper', 'hard', 'h2h'])
    ap.add_argument('--contract', required=True)
    ap.add_argument('--seed-count', type=int)
    ap.add_argument('--out')
    a = ap.parse_args()
    contract = json.load(open(a.contract))
    cand = score_run(a.candidate, seed_count=a.seed_count)
    base = score_run(a.baseline, seed_count=a.seed_count) if a.baseline else None
    verdicts = gate_verdicts(cand, base, contract, a.panel)
    out = dict(panel=a.panel, candidate=cand, baseline=base, verdicts=verdicts,
               all_pass=all(v.get('pass_') is True for v in verdicts.values()),
               any_inconclusive=any(v.get('verdict') == 'INCONCLUSIVE' for v in verdicts.values()))
    print(json.dumps(out, indent=1))
    if a.out:
        json.dump(out, open(a.out, 'w'), indent=1)
    if not out['all_pass']:
        sys.exit(3)


if __name__ == '__main__':
    import sys
    main()
