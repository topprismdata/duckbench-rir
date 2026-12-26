# K51 — Official metric mismatch: hidden seeds vs check seeds; B0r1 overfit

**Date**: 2026-12-05 · **Challenge**: steps v4 · **Attempt**: `edx99w25kcud` (B0r1) · **Incumbent**: fall07 `75ydqxz7nmtq` (#2, 4.33 s)

## Finding

The official `steps` ranking is computed on **24 hidden seeds** (server-side; mean of the best 12, DNF = 30 s), **NOT** on the 32 **check seeds** (8-39) that local `duckbench simulate --seeds 8-39` screens use. B0r1 passed the check-seed promotion gate but **regressed on the hidden seeds**, so the board is unchanged.

## Evidence

| Policy | Check seeds 8-39 (local, fastest-16) | Official hidden (best-12 of 24) | Generalization |
|---|---|---|---|
| fall07 (incumbent #2) | 4.344 s | **4.33 s** | ✓ held (Δ −0.014) |
| B0r1 (fall07 init + 60 min retrain) | 4.24 s | **4.42 s** (20/24, 4 DNF) | ✗ regressed (Δ +0.18) |

B0r1 local wide-range probe (128 seeds, 0-123): 4.22-4.32 s per range, DNF **4/128 (3%)**, all clustered in 40-99; seeds 0-39 and 100-123 were 40/40 + 24/24 clean. Official hidden set: DNF **4/24 (17%)**. The hidden distribution punishes B0r1 ~5× harder than any local range.

## Root cause

- `duck-rl/README.md:224` — "The ranking: the mean of the best half of your seeds' results (**12 of the 24 hidden seeds**)".
- `duck-rl/README.md:226` — check seeds 8-39 are the *local* screening proxy ("Evaluate on the 32 check seeds").
- B0r1 = continued training (60 min, **same fall_s 0.7 config**) from fall07's best ckpt. Continued training optimized visible-seed conditions (check 8-39 + in-loop TS eval 100-115), making the policy faster on those but more specialized/fragile to hidden-seed conditions.
- This is policy-specific overfit, not a uniform server-sim offset: fall07 shifted −0.014 s while B0r1 shifted +0.18 s under the same official evaluation.

## Implication

1. **The check-seed gate (fastest-16 of 8-39 ≤ 4.290 s) is a weak proxy** — it cannot detect hidden-seed overfitting. B0r1 passed it and still regressed officially.
2. **The B0 chain (r2-r4, same-config continued training) risks further hidden regression** — r1 already demonstrated the pattern. Do NOT continue blindly.
3. **Robustness signals matter**: wide-seed DNF rate + worst-case, not just best-half speed. But even local 0-123 (3% DNF) under-predicts the hidden set (17%).
4. **The official score is the only ground truth** — treat each submission as an experiment; prefer policies robust across all local seeds (fall07-style) over check-seed-fast-but-fragile (B0r1-style).

## Pivot candidates (await GPT)

- **B2**: fall_s 0.8 (more conservative) — may generalize better to hidden seeds.
- **E1**: vx_max 1.3 / 1.4 (speed-ceiling axis) — a different lever, avoids the fall_s / overfit trap.
- **A6**: head_pitch 0.72 retrain (champion's coupled knob) — K50 showed head_pitch is physics-coupled, not in the 61-dim obs.
- **Wide-seed screening**: screen 0-127+ with a DNF cap as a better (still imperfect) proxy.

## Open questions for GPT

- Continue the B0 chain or pivot? (r1 regressed officially despite passing the gate.)
- Is fall_s 0.7 continued training fundamentally overfitting, or was r1 unlucky on the hidden draw?
- Should the promotion gate add a wide-seed DNF cap, or rely on official scores as ground truth?
- Does the champion's head_pitch 0.72 (A6) explain its hidden-seed robustness?

## Submission budget

18 ranked submissions left today (as of 03:5x UTC). B0r1 consumed one with no board improvement — be more selective going forward.