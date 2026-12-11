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
