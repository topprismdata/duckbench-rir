#!/usr/bin/env python3
"""Tests + MUTATION self-check for reasoning_rules.py (T2).

Per rule: trigger-boundary positives, negatives, and a MUTATION pass — each rule's
logic is programmatically mutated; the suite must FAIL against every mutant
(proving the tests are non-vacuous; the SQL-gate lesson: a checker that passes on
mutants is decoration). Exit 0 = tests green AND all mutants killed.
"""
import json, sys, os

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import reasoning_rules as rr  # noqa: E402

FAILURES = []
RESULTS = []


def check(name, cond):
    print(('PASS ' if cond else 'FAIL ') + name)
    RESULTS.append(dict(case=name, ok=bool(cond)))
    if not cond:
        FAILURES.append(name)


# ---- R1 pool-class-coverage -------------------------------------------------
w, _ = rr.rule_pool_class_coverage(['house:medium'], ['house:medium', 'camper'])
check('r1: missing camper -> warning', w is not None and 'camper' in w)
w, _ = rr.rule_pool_class_coverage(['house:medium', 'camper', 'house:hard'], ['camper'])
check('r1b: full coverage -> no warning', w is None)

# ---- R2 transfer-evidence ---------------------------------------------------
w, _ = rr.rule_transfer_evidence(True, False)
check('r2: local gain without board evidence -> warning', w is not None and 'v7' in w)
w, _ = rr.rule_transfer_evidence(False, False)
check('r2b: no local gain -> no warning', w is None)
w, _ = rr.rule_transfer_evidence(True, True)
check('r2c: board-side evidence -> no warning', w is None)

# ---- R3 tied-checkpoint-divergence -----------------------------------------
w, _ = rr.rule_tied_checkpoint_divergence([0.8646, 0.8646], [0.754, 0.829])
check('r3: tied on TS, divergent on gate -> warning', w is not None and 'diverge' in w)
w, _ = rr.rule_tied_checkpoint_divergence([0.86, 0.90], [0.75, 0.83])
check('r3b: TS separates -> no warning', w is None)
w, _ = rr.rule_tied_checkpoint_divergence([0.86, 0.865], [0.75, 0.752])
check('r3c: tied both -> no warning', w is None)

# ---- MUTATION pass: kill each rule's comparison, suite must fail ------------
ORIG = {n: rr.RULES[n] for n in rr.RULES}
# suites dispatch through RULES (the production lookup run_all uses), so a mutated
# entry actually changes what the suite exercises
SUITES = {
    'pool-class-coverage': lambda: (
        rr.RULES['pool-class-coverage'](['house:medium'], ['house:medium', 'camper'])[0] is not None
        and rr.RULES['pool-class-coverage'](['house:medium', 'camper'], ['camper'])[0] is None),
    'transfer-evidence': lambda: (
        rr.RULES['transfer-evidence'](True, False)[0] is not None
        and rr.RULES['transfer-evidence'](True, True)[0] is None),
    'tied-checkpoint-divergence': lambda: (
        rr.RULES['tied-checkpoint-divergence']([0.8646, 0.8646], [0.754, 0.829])[0] is not None
        and rr.RULES['tied-checkpoint-divergence']([0.86, 0.90], [0.75, 0.83])[0] is None),
}
MUTANTS = {
    'pool-class-coverage': lambda eval_f, reg_c: (None, {}),                     # never warns
    'transfer-evidence': lambda local, board: (None, {}),                        # never warns
    'tied-checkpoint-divergence': lambda ts, gp, tol=0.01: (None, {}),           # never warns
}
for name, mutant in MUTANTS.items():
    rr.RULES[name] = mutant
    suite_passed = SUITES[name]()
    rr.RULES.update(ORIG)
    check(f'mutation kills {name} suite (non-vacuous)', not suite_passed)

print()
json.dump(dict(total=len(RESULTS), passed=sum(r['ok'] for r in RESULTS),
               failed=len(FAILURES), cases=RESULTS),
          open(os.path.join(HERE, 'results_reasoning_rules.json'), 'w'), indent=1)
if FAILURES:
    print('RULE SUITE FAILED:', FAILURES); sys.exit(1)
print('all reasoning-rule controls pass (incl. mutation kills)')
