# A2b — zero-training transplant of the champion's tactic components onto r48 (seeds 8-39)

Baseline: `sprint-a2-deploy.json` (drive→finish@1.8, r48 on both, recover=BACK) = **2.27 s, 32/32**.

| transplant | result | finished | verdict |
|---|---|---|---|
| baseline | **2.27** | 32/32 | — |
| champion `feed` + `gait_yaw` reference gait (`yaw_spill`) | 2.279 | 31/32 | no gain, -1 seed |
| plain `feed` (wz on heading error) | 2.276 | 32/32 | no gain (±0 at 0.01 s resolution) |
| 4-phase start (push/launch/drive/step, champion's 0.2/0.3/0.5/0.7 s schedule), same weights | 2.32 | 28/32 | **worse** (each node entry is a re-entry; C3 again) |

## What this says about the 0.1 s tactic gap

On r48's weights, none of the champion's *structural* components helps:
- heading feedback buys ~0 → r48 does not drift enough for `feed` to matter;
- 4-phase start costs 0.05 s / 4 seeds → node entry is a penalty (K70 phase-structure C3), not a lever;
- A2 (train `finish` from its handoff, 30 min) = 2.27 → no gain over the start.

⇒ The gap is **not** reachable by grafting the champion's schedule/feedback onto our policy.
The remaining untested candidates are the ones that change the WEIGHTS:
raw-host moves trained per phase (champion) / different reward (A1) / a fresh gait.

## Confounds and the decisive control (2026-12-11 addendum)

1. **The `feed` port is OOD, so it does not condemn `feed`.** r48 was trained at `wz=0`; the port
   applies a `wz` command it never saw. "No gain" is consistent with both "steering is irrelevant"
   and "this policy cannot act on `wz`". A fair test requires a move trained *with* the feed.
2. **@bonuck is the decisive control.** He is 2.171 s with plain `walk-stand` moves, **no `feed`**,
   **no raw host**, **no gait reference**, **no body_0** — so none of the champion's scriptable
   inputs is the necessary cause. The common cause across #1 and #2 is a **faster trained gait**.
3. **Why a finish-only move cannot close the gap.** Whatever speed the preceding node hands the
   finish node at t=1.8 (~2.4 m/s for r48) is the finish node's starting speed; training 1.8→2.2 s
   cannot manufacture the champion's 2.87 m/s. Bonuck trained launch *and* drive gaits too.
4. **4-phase start targets a tied segment.** Time to 1.0 m is 0.82 s for both (K70), so a start
   schedule has nothing to recover, and each node entry costs 0.05 s (C3).

⇒ Next lever that is actually supported: **train the `drive` gait for sustained top speed**
(it owns t=0.3→1.8, i.e. the segment where the speed deficit accumulates), not more structural grafts.
Open question that would settle `feed` fairly: train a drive move *with* `wz` in its command space.

## Correction (same day): the A2 arm this section leans on is INVALID

Point 3 ("a finish-only move cannot outrun the speed handed to it") was justified with the
`a2_fin` run. That run did **not** complete 30 minutes: `home/runs/a2_fin/stats.json` records
`minutes 2.52`, `steps 2,244,608`, `stopped: sigterm`, `train_s: null`, and `home/a2_fin.log:65`
`MLX learner failed ... exit code -15. Continuing on the CPU learner` — the exact K62 §6.2 failure.
Its 2.27 s is a pre-emption snapshot, **not** a 30-minute null, so it does not support the claim.

The reasoning itself is also weaker than stated: the arm used the **control** reward
(`a2_finish_handoff.py`: no `fast` term, `w_prog=1.0`), which pays nothing for finishing inside
2.35 s, while r48's own lineage uses the hinge (`sn_chain_hinge.py`: `w_fast=40, fast_q=2.35`,
rated DIRECTIONAL_POSITIVE in K64). A finish arm that never actually ran was also a
different-reward arm. The zero-training transplant rows above are unaffected (measured directly
on the official CLI); only the A2-derived conclusion is withdrawn, pending a full-budget
finish arm.
