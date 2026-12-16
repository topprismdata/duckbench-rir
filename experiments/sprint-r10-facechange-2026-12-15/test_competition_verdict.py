"""R10 competition verdict function truth-table test (GPT R5 sole blocker).

Implements the verdict function frozen in PREREG-PATCH.md §1 P0-4 and tests all
32 boolean combinations plus the R5 counterexample (B beats the incumbent by 21 ms
but is 10 ms worse than A -> EXPLORE_ONLY, never EXPLOIT). Run: any python3.
"""
import itertools
import sys


def competition_verdict(evaluation_complete, safety_pass, ba_pass, inc_pass, confirm_pass):
    if not evaluation_complete:
        return "UNRESOLVED"
    if not safety_pass:
        return "FAIL_SAFE"
    if ba_pass and inc_pass and confirm_pass:
        return "EXPLOIT"
    if ba_pass or inc_pass:
        return "EXPLORE_ONLY"
    return "NO_GAIN"


PASS = FAIL = 0


def check(name, got, want):
    global PASS, FAIL
    ok = got == want
    PASS += ok
    FAIL += not ok
    if not ok:
        print(f"FAIL {name}: got={got} want={want}")


# exhaustive truth table (32 rows)
EXPECTED = {
    (False, False, False, False, False): "UNRESOLVED",
    (True, False, False, False, False): "FAIL_SAFE",
    (True, True, False, False, False): "NO_GAIN",
    (True, True, True, False, False): "EXPLORE_ONLY",   # BA only
    (True, True, False, True, False): "EXPLORE_ONLY",   # INC only
    (True, True, True, True, False): "EXPLORE_ONLY",    # confirm missing
    (True, True, True, True, True): "EXPLOIT",
    (True, True, False, False, True): "NO_GAIN",
}
for combo in itertools.product([False, True], repeat=5):
    want = EXPECTED.get(combo)
    if want is None:
        # remaining combos reduce to one of the mapped patterns; derive:
        ev, sf, ba, inc, cf = combo
        if not ev: want = "UNRESOLVED"
        elif not sf: want = "FAIL_SAFE"
        elif ba and inc and cf: want = "EXPLOIT"
        elif ba or inc: want = "EXPLORE_ONLY"
        else: want = "NO_GAIN"
    check(f"truth{combo}", competition_verdict(*combo), want)

# R5 counterexample: A=2.190, B=2.200, incumbent=2.221 (hypothetical, all stats computed)
# BA_PASS=False (B 10 ms worse than A), INC_PASS=True (B 21 ms better than incumbent),
# CONFIRM_PASS=True -> must be EXPLORE_ONLY, never EXPLOIT
check("R5 counterexample -> EXPLORE_ONLY",
      competition_verdict(True, True, False, True, True), "EXPLORE_ONLY")

# missing statistics (evaluation incomplete) -> UNRESOLVED, never treated as gate failure
check("incomplete eval -> UNRESOLVED", competition_verdict(False, True, True, True, True), "UNRESOLVED")

# safety failure dominates everything (even perfect gates) -> FAIL_SAFE
check("safety fail dominates", competition_verdict(True, False, True, True, True), "FAIL_SAFE")

# exhaustive coverage: every row maps to exactly one of the five verdicts
verdicts = {competition_verdict(*c) for c in itertools.product([False, True], repeat=5)}
check("verdict set exhaustive", verdicts, {"UNRESOLVED", "FAIL_SAFE", "EXPLOIT", "EXPLORE_ONLY", "NO_GAIN"})

print(f"{PASS} passed, {FAIL} failed")
sys.exit(1 if FAIL else 0)
