# RL-R2 Gate Results — 2026-12-26 晚

## 判决：FALSIFIED（gate 层否证，未提交、无板面评级）

PREREG（PREREG.md，同日冻结）三道门全未通过；easy 止损线（<45%）触发，reward-side RL-R2 线按冻结条款终止。

## 门禁结果（官方 CLI，duck-strategy 绑定 seek/home 两节点）

| 门 | 内容 | 结果 | 判定 |
|---|---|---|---|
| baseline | formal1 ckpt-10002432（native 导出策略）vs house:hard，seeds 8-39 | **0/64 = 0.000** | 参照基线 |
| sanity60 | RL2 ckpt-24240128 vs house:easy，seeds 0-31 | **15/64 = 0.234** | **FAIL**（<0.70；<0.45 止损线触发） |
| promote120 | RL2 ckpt-24240128 vs house:hard，seeds 8-39 | **4/64 = 0.063** | **FAIL**（<0.55；配对 Δ=+6.3pp < +15pp） |

训练自身 TS 评测旁证：ts_eval.jsonl 最后三个 ckpt（19.25M / 20.75M / 24.24M steps）result=0、mean=0——训练过程中官方评测即为零分，与门禁结果一致。

## 运行事实

- run：`duck-rl/home/runs/mamas-brood-rl2-pbrs`（launchd `com.duckbench.mamas-brood-rl2`，exit 0，`stopped_by: minutes`）
- 120min seed 1301，init=formal1/ckpt-10002432.pt（md5 4bc53ec2），步数计数续走 10,002,432 → 24,240,128（~14.2M 步训练量，mlx learner，overlap，8 workers）
- config：`configs/mamas-brood/pbrs_r2.py`（奖励侧-only：w_brood 1.2 / carrying-nest clip5 w1.5 / rival -1.0 / OPPONENT+hard）
- 评测口径：`duckbench simulate mamas-brood <strategy> --opponent house:<tier> --brief`（duck-strategy/1，seek/home 节点绑 policy.mlp.json+bin，相对路径）
- 固有偏差记录：本次评测未按 PREREG 的 iso-home 隔离成功（`/tmp/gate-iso-home` 无登录，CLI 回落使用本机 kit `~/.duckbench-player`，NO_UPLOAD=1 未阻断 runs 上报页面）；56 局评估 runs 已上本机玩家页（均为败局，无 submit）
- 执行注记：gate.py 原脚本的 spawn 路径被本机沙箱路径投影改写（详见会话记录），三道门按其等价 SOP 手动执行；strategy 生成用 run 自带导出（submissions/mamas-brood-rl2-pbrs/policy.mlp.json+bin，encoder 一致性由 run 导出保证）

## 结论与后续

- **reward 侧-only 的 RL-R2 在 TS 评测口径下被否证**：训练曲线内评测（TS eval）与赛后门禁一致为零分水平；PRBS 塑形未把策略带到 house:easy 之上。
- 止损条款生效：不再沿 reward-侧续调（R2 系），下一假设需换层（程序/观测侧或课程侧），按 evidence-gated 流程另立 PREREG。
- KB 登记：见同日 knowledge.jsonl `FND:rl-r2-falsified-gate`（含本文件 sha256 锚）。
