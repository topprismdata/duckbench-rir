# r8-dg12 预算授权请求（queue，2026-12-14）

## 阻塞
`freeze_decision_r8.py` → `decide.freeze` → GOV-1 deny:
`plan_budget_unknown: plan 'r8-dg12' has no owner-side budget`（已实测显现，非猜测）。

GOV-1 never-rule：「The agent never writes that budget table」。夜间授权不覆盖此规则。
用户已选 r8-dg12 但未注明「授权代写」⇒ agent 不动表，仅 queue。

## 所有者执行（一行）
```
printf '%s\n' '{"plans": {"r7-donor": {"budget_minutes": 60}, "wobbly-selfplay-night": {"budget_minutes": 400}, "sprint-speed-night": {"budget_minutes": 160}, "r8-dg12": {"budget_minutes": 30}}}' > ~/.local/state/duckbench-rir/graph-decisions/plan-budgets.json
```
（保留现有三条目，仅追加 `"r8-dg12": {"budget_minutes": 30}`。）

## 附带勘误（cpu-learner re-freeze）
现有 `freeze_decision_r8.py` 的 invocation 绑定 `"learner": "mlx"`（2026-12-13 写定）。
本机实测 MLX 与 oMLX.app 争 Metal 崩溃，稳定 learner 是 **cpu**（r65 即用 cpu）。
⇒ 预算落盘后，需以 `learner: cpu` **重新冻结**（另写 freeze 脚本/勘误段，不静默改冻结件），
再经 `train_gate.py --decision-id <新DEC> --learner cpu --detach` 启动。

## 预算落盘后 agent 动作
1. 以 cpu 重新冻结 r8-dg12 RUN 决策（新 DEC id）。
2. `train_gate.py --config configs/sprint/dg12_smooth_zero.py --label r8_dg12_smooth_zero --minutes 30 --seed 1208 --learner cpu --decision-id <DEC> --detach`。
3. 30min 后 eval（band 8-39，对照 dg11r baseline 2.236s）+ settle。
