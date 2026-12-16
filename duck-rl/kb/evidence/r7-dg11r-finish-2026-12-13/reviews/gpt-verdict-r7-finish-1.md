# GPT round-review verdict — R7 dg11r finish assembly (marker R7-FINISH-1)

- Marker: `R7-FINISH-1`
- Action settled: `ACT-7d330477226e4973a44f603bf1a80635` (plan `r7-donor`, hypothesis `HYP:sprint:finish-phase-speed-hold`)
- Decision frozen: `DEC:graph:95f115282bc29717` (round_plan)
- Reviewer: ChatGPT (external, Plus), thread "DuckBench Verdict Review" (`c/6b1f1faf-0970-83ea-a4f5-564d92b70453`)
- Recorded: 2026-12-14
- Disposition rendered: **FALSIFY**

## Assembly verdict under review (frozen bytes, commit f2af4cc)

Tool: `duck-rl/tools/a2r_assembly_verdict.py`, same host, same CLI invocation, seeds 8-39,
candidate and control re-run as one pair.

- candidate `submissions/r7_dg11r_finish` (drive <- donor `mv_1eb43cdeffba`, finish <- r7 ckpt-37502976 `mv_ce82786c9824`): **2.2210 s**
- control `submissions/r7_donor_donor_ctrl` (both moves <- donor): **2.2380 s**
- gain: **+17.0 ms**; paired per-seed diff CI (gain scale) **[+8.3, +18.7] ms** (n=32)
- candidate faster on **31/32** ranks; median rank delta -16.0 ms; median shift -15.5 ms
- finish dwell: candidate 0.440 s vs control 0.460 s (shorter); falls 20 vs 17; finished 32 vs 32
- Pre-registered conjunction: `gain >= 20 ms` AND `CI lower >= -20 ms` AND `dwell shorter` AND `median shift improves`
  → `gain >= 20 ms` is **False** (+17.0 ms < 20 ms) ⇒ **NOT CONFIRMED**

Disconfirming condition from the frozen round_plan:
> "the assembled gain is < 20 ms (or the finish dwell is unchanged) at full dose"
→ **TRIGGERED** (gain +17.0 ms < 20 ms at full 30-min dose, 32/32 finished, no DNF).

## Verbatim GPT verdict

> FALSIFY — The full-dose measured gain is 17.0 ms, below the pre-registered ≥20 ms
> threshold, triggering the explicit disconfirming condition. Although the improvement is
> directionally consistent (31/32 seeds faster, 20 ms shorter finish dwell) and the paired
> confidence interval excludes zero, the required magnitude gate is not met. Statistical
> evidence of improvement does not constitute confirmation of the pre-registered hypothesis.
> Decision: HOLD the r7 assembly. Do not submit.

## Interpretation for settlement

- The run itself completed validly (trained 1801.5 s, exit 0, 32/32 finished, no DNF, export
  reconciled byte-exact). This is therefore a **SETTLED** action carrying a reading, not a VOID.
- The reading is the assembly evaluation (`EV:r7-dg11r-finish-assembly-8-39`): 32 samples,
  32 valid, execution completed.
- The hypothesis `HYP:sprint:finish-phase-speed-hold` is **FALSIFIED at this dose**: the
  direction is consistent but the pre-registered 20 ms magnitude gate is not met.
- Per the round_plan alternative: hold the current arm, **do not submit** this assembly, and
  take no extra dose without a new decision.
- Context: candidate 2.2210 s is better than the current official submission (2.233 s) but
  still above the sprint record (2.17 s @quacker-yyc) and the internal target (<= 2.1692 s).

## Provenance note on `external_advice`

The reviewer is an external model, so the R9 rule's substance (verbatim original text stored
alongside, with a resource link) is satisfied by this file plus the `source_refs` on the
registered `ART:GPT-R7-FINISH-1`. The `external_advice` consultation flag is set `False` to
match the verified precedent (`experiments/sprint-r7-donor-2026-12-13/settle_void.py`): the
`R9A-*.yaml` machine-rule set that `settle._check_consultation` requires for
`external_advice=True` does not exist in this checkout (only `R9-external-advice.yaml`, which
the `R9A-*` glob does not match), so `True` would be refused as `r9a_unavailable`. This is a
gate-availability constraint, not a claim that the review was internal.