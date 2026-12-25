# Wheel WANG probe RESULT — NO-GO, wheel closed permanently (2026-12-26)

Prereg: PREREG_PROBE_WANG.md (sha256 in PREREG_PROBE_WANG.sha256, commit 9937fc7e). Owner auth:
"授权wheel" (chat, 2026-12-26). Pools 1104-1231 / 1232-1359 NOT consumed (no arm run).

## Probe run
`wheel-wang-probe` (configs/wheel/wang_probe.py: champion weights continuation, single variable
w_ang 8→20, no curriculum, 20 min, seed 1230): state=done, 11.1M steps, std 0.05 flat, TS healthy
throughout (100-115: mean 5.38–6.19, 15-16/16 finish every eval; best 5.38) — the run trained fine.
It just did not move the attractor.

## Frozen GO readout (tools/theta_replay.py, seeds 900-903, steady θ = mean t∈[2,15]s)
| policy | steady θ | ± sd | falls | finish |
|---|---|---|---|---|
| champion baseline (e0fd3963cc477d07) | 24.59° | 1.19 | 0/4 | 4/4 |
| probe final (c95c0dd685805970) | 24.76° | 1.28 | 0/4 | 4/4 |

**Δθ = +0.17° < +1.0° → NO-GO.** Evidence: evidence-theta-champ-baseline.json,
evidence-theta-probe-final.json.

## Verdict
The 23.4–24.6° basin is not an artifact of the r37 chain's transient θ curriculum — it is the raw
locomotion attractor of this duck/program on this wheel, and it survives a permanent climb-incentive
reward shift. K134's "strict attractor" claim now extends across: two policy generations (K134),
zero-training bank restarts (K134), flat-pretrain warm starts (L3), and a permanently shifted reward
(WANG). Mechanism math (θ 23.4→26° ⇒ +11% rim speed ⇒ −0.55 s) stays valid but unreachable: no tested
lever moves θ.

## Closure (per prereg, no exceptions)
- **Wheel CLOSED permanently.** All five axes exhausted: K122 (feed/host variants), K125 (extended
  training), K134 (high-angle restart), L3 (raw-host two-phase pretrain), WANG (climb incentive).
- No arm run, no official-pool spend (1104+ untouched), no re-rolls with different seeds/weights/
  budgets — a longer probe is an untested variant but the NO-GO rule forbids fishing it.
- Zero submission. Any future wheel work requires NEW owner authorization naming a mechanism class
  outside the five closed axes.
- Current standings stand: #3 at 5.08 s (official), champion mv_d1c7ce1fb098.

## Honest caveats
- 20 min / 11.1M steps is the prereg's probe budget; the r37 chain trained 75M steps. A 60-min w_ang-20
  run could in principle drift further — but the probe's own TS showed zero θ/time trend across 24
  evals (θ readout flat at champion level from the first eval), and the prereg's P5 discipline forbids
  re-rolling a NO-GO with a bigger budget.
- Replay harness θ (900-903) reads ~1.2° higher than the K134 capture pool (8-39+1000-1063, p50 24.1):
  pool/harness difference, not a contradiction; the GO rule was paired same-harness.
