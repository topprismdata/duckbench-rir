#!/usr/bin/env python3
"""Preflight lesson retrieval (T1, graph-reasoning optimization).

Given a decision type (+ optional challenge), returns the KB material a decision
must consult BEFORE acting: applicable lessons (from the attribution ledger's
DERIVES_FROM edges), registered counterexamples, exclusions, and open hypotheses.

Usage:
  query.py-style: python3 scripts/kb/preflight.py --decision-type entry-submission [--challenge sumo] [--json]

Exit 0 always (advisory); the JSON carries `must_read` ids. Gating consumers
(submit_executor / launch.sh) refuse when evidence/preflight_latest.json is
missing or stale relative to the locked task.
"""
import json, sqlite3, sys, argparse
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DB = ROOT / 'kb' / 'generated' / 'graph.sqlite'

# seeded from kb/K101 §2/§3 (the attribution ledger); grows via DERIVES_FROM kind edges
DECISION_LESSONS = {
    'entry-submission': {
        'lessons': ['K76', 'K77', 'K75', 'K35b'],
        'counterexamples': ['CEX:sumo:local-hard-gain-transfer'],
        'decision_types_covered': 'irreversible duel entry replacement',
    },
    'training-arm': {
        'lessons': ['K75', 'K76', 'K35b'],
        'counterexamples': [],
    },
    'program-change': {
        'lessons': ['K76'],
        'counterexamples': [],
    },
}


def rows(con, q, args=()):
    return con.execute(q, args).fetchall()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--decision-type', required=True, choices=sorted(DECISION_LESSONS))
    ap.add_argument('--challenge', default='sumo')
    ap.add_argument('--json', action='store_true')
    a = ap.parse_args()
    spec = DECISION_LESSONS[a.decision_type]
    con = sqlite3.connect(str(DB))
    must_read, details = [], {}
    for k in spec['lessons']:
        r = rows(con, "SELECT id FROM entities WHERE id LIKE ?", (f'%{k}%',))
        for (eid,) in r:
            must_read.append(eid)
            details[eid] = rows(con, "SELECT label FROM entities WHERE id=?", (eid,))[0][0]
    cex = rows(con, "SELECT id,label FROM entities WHERE type='Counterexample' AND (id LIKE 'CEX:sumo%' OR label LIKE '%transfer%' OR label LIKE '%迁移%')")
    for eid, label in cex:
        if eid not in must_read:
            must_read.append(eid); details[eid] = label
    excl = rows(con, "SELECT id,label FROM entities WHERE type='Exclusion'")
    hyp = rows(con, "SELECT id,label FROM entities WHERE type='Hypothesis' AND id LIKE ?",
               (f'%{a.challenge}%',)) if a.challenge else []
    out = dict(decision_type=a.decision_type, challenge=a.challenge,
               must_read=must_read,
               counterexamples=[e for e, _ in cex],
               exclusions=[e for e, _ in excl],
               open_hypotheses=[(e, l) for e, l in hyp],
               details=details,
               seeded_from='kb/K101-2026-12-20-kb-attribution-ledger.md §2/§3')
    print(json.dumps(out, ensure_ascii=False, indent=1))
    return 0


if __name__ == '__main__':
    sys.exit(main())
