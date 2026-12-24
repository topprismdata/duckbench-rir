# K127 — Egg Run 轮次收口（EGG-RUN-CLOSE-1，REVISE）：R1 记无效干预、house:hard 降级、平台状态差异独立登记、研究线 OPEN（2026-12-24）

**条目类型**：轮次收口（SOP v2 §1–§6 的 GPT 总结讨论）+ 记录级整改 + 独立事件登记。
**依据**：`duck-rl/docs/egg-run-closeout-gpt-consult-packet-v1-2026-12-24.md`（我方冻结事实包）与
`duck-rl/docs/egg-run-closeout-gpt-verdict-v1-2026-12-24.md`（GPT 裁决原文，逐字；sha256 `d3f3565d98c1690d5739588b9af4a192782e5f87b350b56dc038860f7c64e467`，同字节 `.raw.txt`；
会话 `chatgpt.com/c/6b2d1ae5-d06c-83e8-8b38-8c8ef72f112c`，2026-12-24 ~13:2x UTC）。
前序记录：K126（feed 覆盖诊断 + 两次零训练提交）。本文件不覆盖 K126 历史原文。

## 总裁决（REVISE → 记录修订后收口）

| 轮 | 问题 | 裁决 | 行动 |
|---|---|---|---|
| R1 | 根因与实验前提 | **CONFIRM**（附两项表述修订） | 原 R1 改记 `INVALID_INTERVENTION`；速度训练假设 `UNTESTED`；保留全部权重/日志/提交 |
| R2 | TS→ladder 落差、代理效度 | **REVISE** | `house:hard` 取消独立训练晋级/提交门资格（保留回归与稳定性资格）；候选优劣 INCONCLUSIVE |
| R3 | 平台异常处置 | **REVISE** | 停止盲提 CONFIRM；「服务端 Bug」定性 REJECT → 改记 `PLATFORM_STATE_DISCREPANCY`，根因 UNKNOWN |
| R4 | 下一步与停机 | **REVISE** | 暂缓 K126 提议的直接单臂训练；先零训练 E0–E2（输入合同/机制诊断/竞技代理标定） |
| R5 | 总体收口 | **REVISE** | 记录整改后收口；Egg Run 研究线 **OPEN**；新训练/第三次提交 NOT_AUTHORIZED |

机器可读裁决（裁决原文内）：`overall_verdict=REVISE`，`close_disposition=CLOSE_AFTER_RECORD_CORRECTIONS`，
`research_line=OPEN`，`next_recommended_phase=ZERO_TRAINING_MECHANISM_AND_PROXY_CALIBRATION`，
`recommended_reference_baseline=feed038`（`SIMPLICITY_NOT_PROVEN_SUPERIORITY`），
`authorization.new_training=NOT_AUTHORIZED`、`additional_official_submission=NOT_AUTHORIZED`、
`max_additional_training_minutes=0`、`max_additional_submit_calls=0`、`owner_separate_approval_required=true`。

## 1. 本轮事实（读数原样）

### 1.1 K126 诊断（已确认，不重述细节）

R1 的 `RAW_COMMAND go vx 0.30→0.45` 被 `programs/egg-run.json` 的 `go.feed.vx="0.3"` 覆盖（`duck_rl/program.py:459-461,504`），
`obs[48]` 恒 0.30，改 `command.vx` 后 32/32 局 `traj_sha256` 相同。固定权重（R1 60 min 导出 `mv_6e559ee516b8`）
有效 `feed.vx` 扫描（house:hard，200-215，每档 32）：0.15→2/32，0.30→12.5/32，**0.38→29/32**，0.42→26/32，0.45→25/32，
0.48→22/32，0.52→9/32，0.56→7/32，0.65→0/32（32/32 cracked）；fresh 0-31：feed038 58.5/64（hard 0.914）、
dyn（`clamp(0.60-0.5*egg_off,0.28,0.60)`）hard 60/64，200-215 26/32。删 feed + command 同值复现。

### 1.2 两次零训练提交（owner 授权，已发生）

| 候选 | entry | 首赛 rating | 4 场（match）战绩 | 状态（复核时） |
|---|---|---|---|---|
| feed038（`feed.vx=0.38`） | `j1n4jo4rzuwq`（v5） | 1401 | 1–3–0 | retired |
| dyn（`clamp(0.60-0.5*egg_off,0.28,0.60)`） | `zujkg2v9sifx`（v6） | 1381 | 1–3–0 | retired |

两次 4 场中唯一胜场均来自 placement 的 Arena medium（5–1）；对三位真人对手合计 0 胜。
当前 active 为旧 `njz57x89dwxu`（v3，stock，1239，3–526–15，544 场）。回执 `experiments/egg-run-2026-12-24/submit-receipt-{feed038,dyn}-20261224.json`。

### 1.3 官方 ladder 逐 episode 重新计量（`experiments/egg-run-2026-12-24/ladder-episodes-20261224.json`，两候选各 4 场 = 24 ep）

| 候选 | ep 胜 | ep 负 | ep 平 | 得分 | 我方先到（胜，中位） | 对手先到（负，中位） | 我方蛋裂 | 对手蛋裂 |
|---|---|---|---|---|---|---|---|---|
| feed038 | 9 | 14 | 1 | 9.5 | 8 局，4.64 s（4.52–4.74） | 13 局，4.52 s（4.28–4.72） | 1 | 1 |
| dyn | 9 | 15 | 0 | 9 | 7 局，4.62 s（4.56–4.82） | 15 局，4.58 s（4.34–5.90） | 0 | 2 |

- 合并：29 负局中 **28 局对手先到**（rival_finished），1 局我方蛋裂。
- 本地 house:hard 对 feed038 为 29/32 胜、3 负全 cracked、**对手 finish_first 胜 0 次**，我方胜时 t 中位 4.74 s。
- **条件选择偏差**：4.64 vs 4.52 是各自获胜条件下的先到时间，不是同 episode 双侧配对完赛时间；不能宣称 feed038 慢 0.12 s、
  dyn 慢 0.04 s，也不能由 dyn 零蛋裂推断其更稳定（对手先到会截尾）。**`house:hard` 本地高分不是官方竞争能力的充分条件。**
- 四场评级（Wilson 95% 约 4.6%–69.9%）不足以判候选强弱；两候选 1401 vs 1381 是已发生评级差，不是已确认实力差；比较 INCONCLUSIVE。

### 1.4 平台状态差异（独立事件 EGG-PLATFORM-01）

v5/v6 提交受理、placement 执行、评级更新（1397→1401 / 1382→1381）均 CONFIRMED；复核时两者 `retired`、current 指向旧 v3。
准确表述：**官方已受理并产生 rating，但复核时处于 retired，公开榜单/current 指向旧 v3，原因未知**；不得断言「服务端 Bug」或
「发生过从 v6 回退」（除非有中间状态快照）。activation_history UNVERIFIED；public_activate_route NOT_FOUND_IN_REVIEWED_API；
deployment_gate BLOCKED；additional_submit_calls_allowed 0。v3 后续 daily 对局只归属于 v3，不得计入 v5/v6 或新候选证据。

## 2. 记录级整改（EGG-C01..C05，按裁决 §5.2/最终指令）

| 编号 | 纪律 | 本轮落点 |
|---|---|---|
| EGG-C01 | 配置变化不等于策略实际输入变化，必须验证干预可达性（`INTERVENTION_REACHABILITY_GATE`） | R1 改记 INVALID_INTERVENTION；后续训练臂开训前验证设计变量到达 obs、CTRL/实验臂在目标字段形成预期差异、训练/导出/评估/提交语义一致、同值等价路径逐局 traj 哈希 |
| EGG-C02 | 训练内满分不代表目标环境竞争力；饱和代理不得独立承担晋级 | `house:hard` 保留工程回归/稳定性/诊断；**取消独立训练晋级门与提交门资格**；相关门需 E2 竞技代理标定 |
| EGG-C03 | 固定策略的有效速度指令呈非单调响应（当前存在高速失稳证据）；0.38 仅本地扫描最优点 | K126 表保留；0.38 不称全局/官方最优；物理瓶颈 OPEN |
| EGG-C04 | 先到事件条件时间不等于无条件配对完赛时间，必须处理截尾 | 1.3 表按「各自先到事件」口径；完整完赛/截尾测量列入 E1 |
| EGG-C05 | 提交受理、评级更新、部署激活、持续竞技是四个独立状态 | EGG-PLATFORM-01 四态分列（1.4） |

## 3. 下一步（未授权，需 owner 审批后另行执行）

按裁决 §4.1 顺序，**先零训练 E0–E2**，新训练/第三次提交均 NOT_AUTHORIZED：

- **E0**：修复并冻结速度输入合同（`COMMAND_AUTHORITATIVE` vs `FEED_AUTHORITATIVE` 二选一明示；固定 0.30/0.38/0.45 观测核对；
  同值等价路径 traj 身份；动态 feed 逐步重算核对；训练与评估输出有效输入统计；`EVAL_OPPONENTS` 显式列出）。
- **E1**：机制诊断与密集扫描（保留 `mv_6e559ee516b8`；0.30 历史对照、0.38 参考、0.34/0.36/0.40/0.42/0.44/0.46/0.48 细扫、0.52 失稳、dyn 动态；
  指标 `effective_vx / actual_forward_velocity / t_25..t_finish / egg_off P50/P95/max / crack_time,position / distance_remaining_at_rival_finish /
  termination_reason / finish_by_deadline`；形成完赛速度—蛋裂风险 Pareto 前沿）。
- **E2**：竞技代理标定（Tier1 house 回归；Tier2 计时压力梯度 `S(tau)=P(T_finish<=tau, 未蛋裂)`，建议第一版 `S(4.55)` 并在发现池检查地板/天花板；
  Tier3 合法快速对手或冻结自建挑战者）。新池：DISCOVERY 64 / SELECTION 64 / CONFIRMATION 128；**200-215、0-31 已被观察，不得重标 fresh**。
- **E3–E4**：训练准入 G0–G6（`TRAIN-ADMISSION-GATE`）全过 + 预注册 + owner 批准后才可单臂 60 min；无同期 CTRL 的单臂只证明「相对冻结基线改善」，
  不隔离干预/时长/随机性；成功判据（建议，待冻结）：主指标提升 ≥5 pp 且 seed 配对 95% CI 下界 >0，蛋裂率增量单侧 95% 上界 ≤+2 pp，
  house:hard 回归 ≤−5 pp，输入合同零违反，60 min 不延长，提交不在训练授权内。
- **E5**：官方提交仅在竞技门通过且平台状态差异澄清之后；平台问题未清前 deployment_gate BLOCKED。

## 4. 残余假设（OPEN，裁决 §5.3）

H-E01 R1 权重仍有未利用指令速度潜力（密集扫描）；H-E02 高速失稳来自蛋偏移控制；H-E03 竞争差距主要来自起步（分段计时）；
H-E04 dyn 改善速度—稳定性前沿；H-E05 继续训练可推进前沿（UNTESTED）；H-E06 house 对候选排序仍有部分预测力；H-E07 平台自动替换/回退机制。

## 5. 工件

`duck-rl/docs/egg-run-closeout-gpt-consult-packet-v1-2026-12-24.md`、`duck-rl/docs/egg-run-closeout-gpt-verdict-v1-2026-12-24.md`
（+`.raw.txt` 同字节）；`experiments/egg-run-2026-12-24/ladder-episodes-20261224.json`；K126 及 16 份 eval summary 不变。
零训练、零提交（本轮收口）。
