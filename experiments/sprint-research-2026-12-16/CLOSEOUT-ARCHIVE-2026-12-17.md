# Sprint 收口归档（2026-12-17，GPT SPRINTCLOSE-1 裁决后）

> 对应 GPT 裁决原文：`duck-rl/docs/sprint-closeout-gpt-verdict-v1-2026-12-17.md`
> （sha256 `4ed991def6fcaf993906099a65b680d03e9d2de79077e9e3f3c206afb673c6f6`）、
> `kb/external/sprint-closeout-gpt-verdict-v1-2026-12-17.raw.md`
> （sha256 `325cd650782a8c0d79a146d020c27f547e27095304aec2064ac971a1ace04f3e`）。
> 咨询包：`duck-rl/docs/sprint-closeout-gpt-consult-packet-v1-2026-12-17.md`
> （sha256 `ff74f3d1fc1834d3d3cd0ad6949e8fb43259eb9f1b75f2d62b5958d35e48d541`）。
> GPT 总裁决：**CLOSE_WITH_OPEN_HYPOTHESIS**（接受 2.217350 s、Sprint 收口；R9 CONFIRM / R10 INCONCLUSIVE /
> P0–P4 CONFIRM / 决策 c CLOSE_WITH_OPEN_HYPOTHESIS）。对话：
> `https://chatgpt.com/c/6b20bda2-ac64-83ea-ac80-3106f6e469e4`（真实 relay 交换，逐字落盘）。

## 1. SOP 收口记录
R9 / R10 / P0–P4 的正式 GPT 总结讨论欠账已由本裁决关闭。R9/R10 此前的历史评审文件保持原样
（R10 六轮设计评审 + R7 追加 DENY 均已在 `experiments/sprint-r10-facechange-2026-12-15/gpt-review-*.md`）。

## 2. R9 统计口径（回复 GPT §4.1；2026-12-17 复核更正）

GPT 问的是 `RESULT.md` 的 B−A「9/23 胜」分母。复核结论：**不是笔误、无分母缺失**——
`X/Y 胜` 是「X 胜 / Y 负」（X+Y=32，全 32 seed），与 `result` 列逐 seed 配对完全一致：

- 面板 8-39 共 32 seed，全部 `finished=true`；`ranked_by` = best-16-of-32 平均完赛时间。
- 单节点 B−A（`result` 列，3 位小数）：配对所有 32 seed，中位 **+9.0 ms**、均值 +9.41 ms、
  B 更快 **9/32**（即「9 胜 / 23 负」= 原文 9/23）；`milestones.finish_t`（未取整）中位
  **+8.98 ms、9/32 胜**；`finish_t`（2 位取整，11 对相等）中位 +10.0 ms、3/21 非零胜。
- 同结构装配 `asm_*` B−A（`result`）：中位 **+10.5 ms**、均值 +14.75 ms、B 更快 **6/32**；
  `milestones.finish_t` 中位 +10.03 ms、7/32 胜；`finish_t`（7 对相等）中位 +20.0 ms、4/25 胜。
- 表内其余「X/Y 胜」同为胜/负计数（6/26、3/29、13/19、8/24 均和 =32），不是「X of Y」。
- 结论方向不变（B 不快于 A ⇒ HOLD）；此前初稿误判为「旧口径不可复现」已在本条更正。
- 两臂各 30.22 / 30.23 min、seed 1209、CPU learner、非 warm-start 权重；TS 带亦均劣于 start。

## 3. R10 覆盖记录（回复 GPT §4.2）
- GPT R7 追加资格审查 = **DENY**（`gpt-review-r7-extension-verdict.md`，2026-12-15）。
- 实际追加 = **OWNER_OVERRIDE**（`OVERRIDE-2026-12-15.md`，所有者覆盖 GPT DENY，偏差已披露）。
- 实际剂量（`duck-rl/home/runs/*/stats.json`）：
  - `r10_clip25f` 30.25 min（1801.3 s）+ `r10_clip25f_ext` 60.53 min 累计（session 1801.1 s）= A 臂累计 60.53 min；
  - `r10_clip28f` 30.26 min（1801.0 s）+ `r10_clip28f_ext` 60.54 min 累计（session 1801.0 s）= B 臂累计 60.54 min；
  - 名义预算：2×30 + 2×30 = 120 min；实际累计约 **121.1 min**（基础各 30.25/30.26 + 追加各 30.28 min）。
  - 追加 resume 的 env RNG 重新播种：A ext seed 983922327、B ext seed 1417295015（≠ base 1201）；
    权重/优化器续自终点，RNG 限制已披露（`OVERRIDE-2026-12-15.md`）。
- 追加暴露：A 10 steps / 0.1% updates / 0.002% episodes；B 5 steps / 0.06% updates / 0.001% episodes；
  门 2 两臂 FAIL → mechanism `INCONCLUSIVE_AT_DOSE`，科学假设 `OPEN_UNTESTED`，budget `BUDGET_CLOSE`。
- 限定语（GPT §4.2）：仅在本次 stock walker + 固定配方 + seed + 实际 resume 执行路径下，
  累计约 60 min 仍未取得充分干预暴露；不等价于所有严格连续 60 min 训练。

## 4. 假设状态台账（区分范围限定）
| 事项 | 状态 | 限定 |
|---|---|---|
| H1 着地制动冲量（DG-4） | UNRESOLVED | 动量闭合过门；比值判据被稳态动量平衡混淆；无冠军力数据 |
| H2 晚期 dense 速度（DG-5） | DEAD_TESTED_SCOPE | 梯度门在当前分布/梯度定义下饿死；非完整训练后证伪 |
| H4 air_time（DG-8） | DEAD_TESTED_SCOPE | 无相位特异性（0.613 ≈ 翻转对照 0.614 ≈ 自然 0.640） |
| H3(a) 接触形态奖励（DG-13） | NO_ALIVE_IN_TESTED_CANDIDATES | 三批 8 候选零 ALIVE；stance_late_bonus cos 0.92–0.96 克隆正对照 |
| H3(b) BC 模仿（DG-15） | NOT_EVALUABLE_INSTRUMENT_CANNOT_RECOVER | 合成阳性对照失败（action rms 0.889、开环根 x 4.07 m）；**仅限**当前观测条件与已测逆解方法 |
| H3(c) 新 donor（R7） | CLOSED_BY_OWNER_DECISION | 未执行；`plan-budgets.json` 不存在 |
| H3 整体 | CLOSED_BY_OWNER_DECISION；H3_GLOBAL_FALSIFICATION: NOT_ESTABLISHED | 项目主动收口，非科学全局否证 |
| R10 Formative clip 科学假设 | OPEN_UNTESTED | 干预从未充分生效 |
| Face B 步频重定向 | OPEN_HYPOTHESIS / HOLD | — |
| R9 收敛端续训配方 | CLOSED_TESTED_SCOPE | 已测配方无净增益（A 零改动续训也退化）；不外推所有阶段 |

## 5. 面板使用登记（回复 GPT §4.6）
- 8-39：历史复用比较/选择带（多轮已用，非新鲜）。
- 40-71、72-103：P3 DG-13 三批种子已使用（`dg13_contact_shape_gate_batchB_40-71.json`、`batchC_72-103.json`）。
- 64-95：此前被 R10 保留为“未使用确认带”的资格**已被 P3 使用覆盖**；未来 Sprint 重开时不得再称其为
  完全未使用的独立确认带。
- 2002-2385：仍 SEALED（未见使用记录）。
- 100-115：TS 选择带（多轮 in-loop 使用）。

## 6. 现任策略保全
- 目录：`duck-rl/submissions/r7_dg11r_finish/`（gitignored store 内；以下 sha256 为 2026-12-17 实测）
- `submission.json` `a59d1007f83cfef3f34f13610c9ea823650d3fc5a57a411931c7b6eaff04362c`
- `program.json` `61543689a3d3a168321119085ab639f51fbd25053df1fc416cd34e057c03aa64`
- `policy.mlp.json` `175a7fb01dc0de10fe814082f07d8ee196af0c025e5e90f0a0dca50046447866`
  （pin `mv_ce82786c9824`，finish 节点）
- `policy.mlp.bin` `ce82786c98249907761f160194046dbfe5ad960661619f08970e27162a555deb`
- `base-0.mlp.json` `dd1af460e71a0f877a5a593357634b8f11c774f71c10fd982b88fe2ccf498b81`
  （pin `mv_1eb43cdeffba`，drive 节点；= donor `dg11r_sc60`）
- `base-0.mlp.bin` `1eb43cdeffba0a26cc3b0520f1417ac653e9ed02141d61ce5786985f57acbdc3`
- 官方回执：attempt `4kbudvner71w`，**2.217350 s**，官方第 3（24-seed best-12 榜单分）；
  本地 8-39 best-16 确定性口径 2.2208717（两者不混用）。
- program：`drive→finish@1.8`（vx 0.19, head_pitch 0.6）+ recover。

## 7. GOV-1 新赛道前置门
- 任何新 RUN（含新 donor）必须先有所有者落盘的 `~/.local/state/duckbench-rir/graph-decisions/plan-budgets.json`
  及预算授权；当前该文件不存在。**不补造 Sprint 历史授权**，不为了使档案完整而写 RUN decision。

## 8. 下一步与停机规则
- Sprint 正式停机：不启动 R11、不重开 A3、不降 R10 暴露门、不发射 DG-5/DG-8/DG-13 训练、
  不用未过阳性对照的 BC 标签、不启动未经新治理授权的 donor 训练。
- 重开条件（GPT §5.3）：仅当出现实质性新增信息（可信的冠军接触动力学数据 / BC 逆解仪器通过独立
  阳性对照 / 符合暴露要求的 formative 权重 / 通过预注册梯度门的新机制候选）才可提出重新立项；
  即使满足，也只是获得重新立项资格，不构成自动训练授权。
- 不得仅因榜变、算力空闲或再试奖励权重而自动重启 Sprint。
- 默认资源方向：Face C（其它赛事）。
