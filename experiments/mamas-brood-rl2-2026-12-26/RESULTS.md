# RL-R2 Gate Results — 2026-12-26 晚

## 判决：FALSIFIED（gate 层否证，未提交、无板面评级）

PREREG（PREREG.md，同日冻结）三道门全未通过；easy 止损线（<45%）触发，reward-side RL-R2 线按冻结条款终止。

## 门禁结果（官方 CLI，duck-strategy 绑定 seek/home 两节点）

| 门 | 内容 | 结果 | 判定 |
|---|---|---|---|
| baseline | formal1 ckpt-10002432（native 导出策略）vs house:hard，seeds 8-39 | **0/64 = 0.000** | 参照基线 |
| sanity60 | RL2 TS-best 导出（=warm 相位 ckpt-0253952 权重，非训练终档）vs house:easy，seeds 0-31 | **15/64 = 0.234** | **FAIL**（<0.70；<0.45 止损线触发） |
| promote120 | RL2 TS-best 导出（=warm 相位 ckpt-0253952 权重，非训练终档）vs house:hard，seeds 8-39 | **4/64 = 0.063** | **FAIL**（<0.55；配对 Δ=+6.3pp < +15pp） |

- 训练自身 TS 评测（seeds 200-215，96 rounds，per_seed=house:easy）：ckpt-0253952（warm 相位）25W/67L/4D、mean 0.2604（=96 局 best）；此后单调下滑，自 11.75M steps（stage 8）起 **连续 8 个评测 0 分**直至训练终档 24.24M——训练终档从未通过训练内官方评测（TS 选择即否决了它）。伴随遥测（log.jsonl 首/末）：vx 0.1131→0.0063、abs_yaw_rate 0.8592→0.0849 单调塌缩（sloth 吸引子：策略学会原地不动）。ts_eval 的 result_n=None 为口径字段（未完成轮次），不影响 duel 计数。

## 运行事实

- run：`duck-rl/home/runs/mamas-brood-rl2-pbrs`（launchd `com.duckbench.mamas-brood-rl2`，exit 0，`stopped_by: minutes`）
- 120min seed 1301，init=formal1/ckpt-10002432.pt（md5 4bc53ec2），步数计数续走 10,002,432 → 24,240,128（~14.2M 步训练量，mlx learner，overlap，8 workers）
- config：`configs/mamas-brood/pbrs_r2.py`（奖励侧-only：w_brood 1.2 / carrying-nest clip5 w1.5 / rival -1.0 / OPPONENT+hard）
- 评测口径：`duckbench simulate mamas-brood <strategy> --opponent house:<tier> --brief`（duck-strategy/1，seek/home 节点绑 policy.mlp.json+bin，相对路径）
- 固有偏差记录：本次评测未按 PREREG 的 iso-home 隔离成功（`/tmp/gate-iso-home` 无登录，CLI 回落使用本机 kit `~/.duckbench-player`，NO_UPLOAD=1 未阻断 runs 上报页面）；56 局评估 runs 已上本机玩家页（均为败局，无 submit）
- 执行注记：gate.py 原脚本的 spawn 路径被本机沙箱路径投影改写（详见会话记录），三道门按其等价 SOP 手动执行；strategy 生成用 run 自带导出（submissions/mamas-brood-rl2-pbrs/policy.mlp.json+bin，encoder 一致性由 run 导出保证）

## 结论与后续

- **RL-R2 双重否证**：(a) 训练终档策略在训练内评测即崩塌（自 11.75M 起连续 8 个评测 0 分、vx 塌缩至静止）；(b) TS-best 选中导出（= warm 相位 steer-walk 权重，≈init+ε）在官方门禁亦不达标（easy 23% / hard 6%）——**RL 输出未超过其热身基线**，reward 侧 RL-R2 被否证。
- 评测口径一致性：训练内 TS eval easy 0.260（25/96）与官方 CLI easy 0.234（15/64）相差 2.6pp（seed 集/round 结构不同），大体一致——未发现显著口径分歧；两套数字可直接对比。
- 止损条款生效：不再沿 reward-侧续调（R2 系），下一假设需换层（程序/观测侧或课程侧），按 evidence-gated 流程另立 PREREG。
- KB 登记：见同日 knowledge.jsonl `FND:rl-r2-falsified-gate`（含本文件 sha256 锚）。
