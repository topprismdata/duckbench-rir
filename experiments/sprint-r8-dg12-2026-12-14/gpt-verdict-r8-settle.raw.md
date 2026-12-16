# GPT VERDICT — r8-dg12 settle (verbatim)

## Request
GPT VERDICT REQUEST (DuckBench governance, r8-dg12 settle): r8 sprint arm (w_smooth 0.05->0.0, single-move, warm r48 mv_309871ec9f73, full 30-min dose, seed 1208, CPU learner) COMPLETED.

RESULT: The pre-registered confirm panel (seeds 8-39, best-16 of 32) gives r8-dg12 = 2.28s vs the dg11r control (w_smooth=0.05) = 2.236s — paired delta +44ms (TRAINED WORSE; lower is better). 32/32 finished, 27 total falls across seeds. In-loop TS panel (seeds 100-115): start 2.26s -> trained best 2.28s ("training didn't help").

The prereg hypothesis was "w_smooth 0.05->0.0 continues the dose-response ladder, beating dg11r 2.236s by >=10ms (EXPLOIT) or segment median <=-15ms with no regression (EXPLORE)". Disconfirming condition: "full dose, zero DNF, yields neither EXPLOIT nor EXPLORE => HOLD".

Question: strictly per protocol, does this round settle as CONFIRM (hypothesis held), REVISE (needs re-test), FALSIFY (disconfirming condition met, w_smooth=0.0 over the edge and slower than 0.05), or INCONCLUSIVE? Reply with one verdict word first, then 2 sentences.

## Verdict (verbatim)
FALSIFY

The full-dose confirm-panel regression of +44 ms with zero DNF fails both EXPLOIT (≥10 ms improvement) and EXPLORE (which requires no regression), explicitly triggering the pre-registered disconfirming condition. HOLD r8-dg12; do not submit—the hypothesis that reducing w_smooth from 0.05 to 0.0 continues the beneficial dose-response ladder is falsified under the tested configuration, without establishing a universal optimum for w_smooth.
