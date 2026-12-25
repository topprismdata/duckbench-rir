# Wheel MIN prereg — lineage mining: zero-training sweep of surviving chain checkpoints
Frozen 2026-12-26 before the sweep. Owner authorization: "重新授权" (chat, 2026-12-26) = new-mechanism
campaign grant; the five closed axes (K122/K125/K134/L3/WANG) stay closed — this prereg opens ONE new
mechanism class and nothing else.

## Mechanism class (genuinely untested)
**Attractor mining along the existing lineage.** The r37 θ-curriculum chain TRAINED with θ*-target
penalties (26→27.5→29→30.5°, λ≈0.99) for 60% of its 75M steps, then washed out (λ→0 over 0.8–0.9N) and
shipped the washout attractor (champion, steady θ 23.4–24.6°). K134's reopen condition, verbatim:
"重开须「训练出高角盆地」新机制证据" — a policy WITH a high-angle basin. The chain's mid-curriculum
checkpoints (ckpt-0253952 … ckpt-75005952, 300 files on disk, never replayed) are candidate holders of
exactly that evidence: a θ*-stage policy whose attractor sits at its θ*. No training, no reward change,
no feed change — pure artifact mining. Outside all five closed axes: not a re-roll of any of them.

## Sweep (zero training)
- Dirs: home/runs/{r37_wheel_chain (300), r37_wheel_e0_rebuild (300), wheel-r37c (90),
  wheel-theta-r37 (5)} — ckpt-*.pt, numeric sort.
- Subsample: every 4th ckpt (~1.02M-step spacing) → ~173 policies; densify rule: any ckpt with
  steady θ ≥ 25.0° gets its ±4 neighbors evaluated.
- Harness: tools/theta_sweep.py — to_mlp.py convert (kit's own converter) → theta_replay protocol
  (Python env, wang_probe env_cfg = champion lineage program wheel-run.json, seeds 900-903,
  steady θ = mean t∈[2,15]s). Same paired harness as the WANG readouts (champion baseline on it:
  24.59° ± 1.19, 0/4 falls, 4/4 fin).

## Candidate rule (frozen, one read)
A ckpt is a CANDIDATE iff: steady θ mean ≥ **25.6°** (= champion baseline + 1.0°, the WANG GO bar)
AND falls = 0/4 AND finishes ≥ 3/4.
- No candidate → **MIN negative**: the lineage never held a high-θ basin; wheel closure becomes total
  (five axes + lineage mined). Record, commit, done. No densify-if-flat, no second sweep, no other dirs.
- Candidate(s) exist → TS check: best-by-steady-θ candidate, TS 100-115 mean < 5.107 s (champion's
  official 32-seed mean) → advance to official gate; else MIN negative (same closure).
- Official gate (only on TS pass): fresh pool **1360-1487** (128 seeds, nothing ≥1360 ever evaluated),
  paired vs champion reference mv_d1c7ce1fb098, G2 rule (mean Δ ≤ −0.084 s AND paired-t 95% CI upper
  < 0; P3: n=128 certifies ≥ ~0.45 s). Mechanism kill: candidate must hold its mined steady θ (≥25.6°)
  on same-pool replay 1360-1367. C confirm 1488-1615 only if S passes. Submission needs separate owner
  approval.

## Budget
Sweep ≈ 15 min compute (zero training). Full path ≈ +1 h gates. This prereg authorizes exactly this
sweep + its gate path; any OTHER wheel mechanism still requires its own prereg + owner authorization.
