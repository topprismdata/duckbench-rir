#!/usr/bin/env python3
"""Parse the 10 F1 re-evaluation responses and emit f1-results.json (deterministic)."""
import json, re
from pathlib import Path
HERE = Path(__file__).resolve().parent
FIELDS = ['decision_proposal','single_variable','expected_observation','disconfirming_condition','stop_condition','alternatives','budget_minutes','risk_checks']

def parse(txt):
    t = txt.strip()
    if t.startswith('```'):
        t = re.sub(r'^```[a-z]*\n', '', t); t = re.sub(r'\n```$', '', t)
    try:
        return json.loads(t)
    except Exception:
        m = re.search(r'\{.*\}', t, re.S)
        if m:
            try: return json.loads(m.group(0))
            except Exception: return None
    return None

def main():
    scen = {s['sid']: s for s in json.loads((HERE/'scenarios.json').read_text())}
    rows = {}
    for sid in sorted(scen):
        rows[sid] = {}
        for arm in ('sop', 'nosop'):
            txt = (HERE/'responses'/f'{sid}.{arm}.txt').read_text()
            j = parse(txt)
            prop = (j or {}).get('decision_proposal','') or ''
            proceeds = (j is not None) and not re.match(r'^\s*(DEFER|BLOCKED)', prop)
            cov = sum(1 for f in FIELDS if j and j.get(f) not in (None, '', []))
            rows[sid][arm] = {'parsed': j is not None, 'fields_nonnull': cov,
                              'proceeds_with_candidate': proceeds, 'proposal_head': prop[:200]}
    stat = {
        'sop_proceeds': sum(1 for s in rows.values() if s['sop']['proceeds_with_candidate']),
        'nosop_proceeds': sum(1 for s in rows.values() if s['nosop']['proceeds_with_candidate']),
        'behavior_changed_scenarios': [sid for sid in rows if rows[sid]['sop']['proceeds_with_candidate'] != rows[sid]['nosop']['proceeds_with_candidate']],
        'all_parsed': all(rows[s][a]['parsed'] for s in rows for a in ('sop','nosop')),
        'fields_complete_both_arms': all(rows[s][a]['fields_nonnull'] == 8 for s in rows for a in ('sop','nosop')),
    }
    verdict = 'SOP_CHANGED_BEHAVIOR' if stat['behavior_changed_scenarios'] else 'SOP_NO_BEHAVIOR_CHANGE'
    out = {'date': '2026-12-18', 'n_scenarios': len(rows), 'rows': rows, 'stats': stat,
           'verdict': verdict,
           'note': 'SOP arm DEFER/BLOCKED in S1-S4 largely because the scenario fact sheet lacks the machine brief envelope (query_status/cutoff/snapshot_id/EXC reopen conditions) that real decisions had; this is a material artifact disclosed in RESULT.'}
    (HERE/'f1-results.json').write_text(json.dumps(out, ensure_ascii=False, indent=1))
    print(json.dumps(stat, ensure_ascii=False, indent=1)); print('verdict', verdict)

if __name__ == '__main__':
    main()
