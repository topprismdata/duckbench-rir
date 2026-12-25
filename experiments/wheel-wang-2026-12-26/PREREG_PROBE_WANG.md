# Wheel WANG probe prereg — permanent climb-incentive shift (w_ang 8→20) on the champion lineage
Frozen 2026-12-26, before the probe run. Owner authorization: "授权wheel" (this chat, 2026-12-26).

## Question (K134 reopen clause: L4 training route needs new-mechanism evidence)
The r37 chain paid for high θ only TRANSIENTLY (θ*-target penalties 26→30.5°, λ→0 washout in the last 20%):
its shipped policy is the RAW-reward attractor (steady θ 23.4°; strict attractor across two policy
generations per K134). Never tested: a policy whose own reward keeps paying the climb permanently — a
different attractor question, because the shipped policy is trained where the climb gradient never turns off.
Mechanism math: steady θ 23.4°→26° ⇒ v_eq 0.656→0.730 m/s (+11%) ⇒ ~5.08→4.56 s — exactly the 550 ms gap to #1.

## Probe (cheap mechanism read first — P3/P5)
- Config `configs/wheel/wang_probe.py`: single variable vs champion washout reward = w_ang 8.0→20.0; no
  curriculum; WARM_MLP = champion weights `submissions/r37_wheel_chain_champ/policy.mlp.json`
  (sha256 e0fd3963cc477d07…); INIT_STD 0.05, LR 1e-4, WARMUP 10; program wheel-run.json (champion's own);
  TS-host pipeline (champion lineage — the raw-feed line is closed and stays closed).
- Run: 20 min, seed 1230, label `wheel-wang-probe`.
- Readout (zero-training, `tools/theta_replay.py`, Python env, seeds 900-903 fresh, steady θ = mean over
  t∈[2,15]s): champion baseline measured first, same harness; probe final ckpt second.
- **GO rule (frozen)**: probe steady θ − champion steady θ ≥ **+1.0°** (mean over 4 seeds).
- **NO-GO**: Δθ < +1.0° → the raw-attractor claim extends to the shifted reward; wheel CLOSED permanently
  (all axes exhausted: K122 feed, K125 duration, K134 restart, L3 pretrain, WANG incentive). No arm, no
  pool spend, no re-rolls of this probe with different seeds/weights.

## If GO — full arm (pre-registered now, executed only on GO)
- Same config, 60 min, seed 1231, label `wheel-wang-arm`; TS 100-115 every_s=50 select best.
- Validity: state=done, stopped="minutes", export pin ≠ champion's mv_d1c7ce1fb098, provenance check (P4).
- **S gate**: 128 paired official-CLI seeds **1104-1231** (fresh: nothing ≥1104 ever evaluated) vs champion
  reference (mv_d1c7ce1fb098 isolated base copy), G2 rule: mean Δ ≤ −0.084 s AND paired-t 95% CI upper < 0
  (P3 arithmetic at sd 2.5041: n=128 ⇒ CI half-width ≈ 0.43 s ⇒ effectively certifies ≥ ~0.45 s).
- **Mechanism kill (mirror K125)**: same-pool steady θ (theta_replay on the S pool, 8 seeds 1104-1111):
  candidate must EXCEED champion's same-pool θ; else stop even if the score gate passes (disclose both).
- **C confirm** (only if S passes AND θ lifted): seeds 1232-1359, direction gate mean Δ < 0, disclose CI/DNF.
- Closure: any fail → wheel CLOSED permanently (this prereg's NO-GO record + arm result jointly close it).
- Submission (only on full pass) requires separate owner approval; this prereg does not authorize it.

## Budget
Probe 20 min + baselines (~5 min). On GO: arm 60 min + S ~1 h + C ~1 h compute. On NO-GO: wheel closed
forever — no further wheel compute without a NEW owner authorization naming a mechanism outside this prereg.
