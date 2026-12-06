# K47 — Steps: unbounded-policy divergence (smooth overflow) and the action-clamp fix

**Status**: fix applied + verified on a 5-min smoke run; full 60-min path-B run in progress.
**Related**: K46 (leader diagonal-gait diagnosis).

## Symptom

Every `steps` training run — base `aggressive1.0_hp090.py` AND the path-B heading-flip
`aggressive1.0_hp090_diag.py` — crashed identically with a `FloatingPointError` raised from the
`smooth` reward term:

```
smooth = -p["action_rate"] * np.sum((s["action"] - s["prev_action"]) ** 2, axis=1)
```

`reward_fn` in `train.py` (finite-check at lines 1163-1164) raised the error once `smooth`
went non-finite. `ret` values in the log climbed to billions/trillions instead of the normal
tens/hundreds.

## Root cause

The actor is **unbounded**. `lab/learn.py:157-159` `PlainActor.forward` returns
`self.net((obs - self.sub) / self.div)` — the final layer is a linear `Gemm`; ELU appears only
in the hidden layers. There is **no tanh / squashing** on the 14 action outputs.

A diverging policy drives the actions to ~1000 magnitude. Then `smooth = -action_rate * Σ(action−prev_action)²`
overflows float32. The crash is independent of the reward shape — it is a policy-output problem,
so base and path-B crash the same way.

## Fix — clamp the action before sim application

The clamp must sit on the **training** path, not the legacy `env="ref"`/`env="fast"` path.

- The training env is `duck_rl/env.py` `ChallengeEnv`, which overrides the step at `_step1`.
  The action is applied at `_step1` via `bam.latch(duck.default_pos + 1.0 * action.astype(np.float64))`,
  and the `smooth` term reads `s["action"]`/`s["prev_action"]` (populated by `nb_state(...)` at
  lines 835-837 from the `_step1` `action`/`prev` variables).
- Clamp at `_step1` line 742 (`action = np.asarray(action, np.float32)`), **before** the
  `hold_head` branch and **before** `bam.latch`. This covers both the fused (`self._fused.run`)
  and non-fused substep paths, since both use the latched `bam`.

```python
# duck_rl/env.py, ChallengeEnv._step1, after line 742
action = np.clip(action, -ACT_CLIP, ACT_CLIP)  # kill unbounded-policy divergence (smooth reward overflow)
```

`ACT_CLIP` is a named constant in `lab/duck.py` (lines 34-35), imported into `duck_rl/env.py`
(line 88: `from lab.duck import DT, LAYOUT, STATE_DIM, ACT_CLIP, Tracker, apply_episode, draw_episode, is_fall, make_duck`).

A prior attempt edited `lab/duck.py` + `lab/fastenv.py` (the legacy path). Those edits are harmless
but do NOT fix the crash — the training uses `duck_rl/env.py`. The fix went into `duck_rl/env.py`.

## Why ±5.0

Measured the natural action range of the 4.72 s checkpoint
(`home/runs/steps_train_v8/ckpt-103751680.onnx`) via `duck-rl/tmp/measure_action_range.py`
(ONNX io: `obs` [1,61] → `actions` [1,14]; 400 steps on seeds [8,15,20,27,32,39,72,99]):

| quantity | value |
|---|---|
| action min / max | -4.120 / 3.316 |
| `|action|` p50 / p90 / p99 / max | 0.871 / 1.996 / 3.008 / 4.120 |
| frac `|action|>1/>2/>5/>10` | 0.44 / 0.10 / 0.00 / 0.00 |

The good policy **never exceeds ±5**. So `ACT_CLIP = 5.0` preserves the entire natural gait while
killing the ±1000 explosion.

## Verification

**5-min smoke run** (`steps_hp090_diag_clamped`, `--seed 20`, 315 s wall):
- 8,585,216 env steps, median 28,936 steps/s. **No `FloatingPointError`.**
- `ret` stayed in the 40-50 range (not billions). `smooth` bounded ~-1.2.
- TS eval: start 4.72 s → best 8 of 16 = 4.68 s (finished 16/16, worst 4.99 s) on seeds 100-115.
- ONNX export clean: ops `['Sub','Div','Gemm','Elu','Gemm','Elu','Gemm','Elu','Gemm']`,
  61→512+elu→256+elu→128+elu→14; numpy vs onnxruntime max |diff| 2.67e-05.

**Full 60-min path-B run** (`steps_hp090_diag_full`, `--seed 20`): in progress at time of writing
(~72M steps, `smooth` bounded ~-1.1, `vx` ~0.82, falls/1k dropping, 0 `FloatingPointError`).
Final result pending.

## Health signal for the full run

`smooth` should stay around **-1.2** (bounded). If it climbs toward billions/trillions or a
`FloatingPointError` appears, the clamp is not in the right place — re-check `duck_rl/env.py:742`.

## Screen-01 gate (promotion)

Promote only if fastest 16/32 delta ≤ `-0.050 s` AND finish count ≥ 31/32 on seeds 8-39; confirm
on seeds 72-99 with ≥ 26/28 finishes and delta ≤ `-0.050 s`. Never submit anything dropping
8-39 finish count below 31/32.

- path-B base (for the delta) = incumbent `ckpt-100507648` = 4.694 s on 8-39. So path-B must hit
  ≤ 4.644 s on best-16 to pass.
- base `aggressive1.0_hp090.py` base = v7 `ckpt-72007680` = 4.90 s; its −0.050 s gate means ≤ 4.85 s.

Screening command (CLI wrapper `duck-rl/scripts/db.sh`):
```
duck-rl/scripts/db.sh simulate steps submissions/<label>/submission.json --seeds 8-39
```
