# G0 零训练克隆等价性门禁 — 设计草稿 v2（2026-12-11）

状态：**v2.1（已实施；用户 2026-12-11 批准执行；GPT `SPRINT-G0-CLOSEOUT` 判 ACCEPT_WITH_MINOR_ERRATA，E01/E02 已回填）** · 上游：GPT R3 执行裁决 `SPRINT-GPT-R3-EXECUTION-CLOSEOUT`（G0 OPEN，LAUNCH_ONLY BLOCKED）、K59 条件放行纪律、E12 管线契约、K21/K06 失效条件、K64 §3。
v2 变更：按 builder-check（2026-12-11）修正 A1/A2/A5/A6/A7 的可实现性，按用户裁决采用 **two-clones** 口径（严格放行 + 诊断放行分离）。

## 0. 一句话

在给三相位程序的 launch 节点投入任何训练之前，先证明**零训练克隆**与单节点基线在行为上等价；否则后续任何成绩提升都无法归因于「launch 训练」。G0 FAIL ⇒ LAUNCH_ONLY 训练准入保持 BLOCKED。

## 1. 目标 / 非目标 / 反目标

**目标**
1. 给出可判定、可复算、可拒的门禁：PASS ⇒ 程序结构本身不改变已训练策略行为，训练效果可归因。
2. 把 GPT 的 G0（相同权重、命令、种子、控制器状态；动作序列、切换边界、整场结果）落成逐项断言。
3. FAIL 时定位到层/seed/tick/差异量；两个克隆分别给结论，不混为一谈。

**非目标**：不训练、不提交、不改物理/actuator/动作界；不证明三相位优于单节点；不复跑已否证族群。

**反目标**：用「CI 跨 0」单独放行（与 E12 同类错误）；只写协议不执行就声称通过；用三相位自己的输出当基线。

## 2. 两个克隆（用户 2026-12-11 裁决：two-clones）

| 克隆 | launch 节点 | 作用 | 门禁角色 |
|---|---|---|---|
| **C-strict** | 绑定与 drive/finish **同一个已训练 move**（r45 `mv_04d504a2fa75` 或 r48 `mv_309871ec9f73`，二选一钉死） | 证明「程序结构本身」等价；同权重同命令 ⇒ 逐 tick 动作可对账 | **严格放行门** |
| **C-stock** | 保持 `programs/sprint-phase3.json` 的 stock walk（vx=0.19、head_pitch=0.6） | 定位 stock launch 与 trained 基线的差异；只在两节点都绑同一 move 的共享段做逐 tick 比较 | **诊断门，不放行** |

两者都零训练、零提交。C-strict PASS 是 LAUNCH_ONLY 的必要条件；C-stock 的差异只用于解释将来训练效果的来源，不能作为 C-strict 的替代品。

## 3. 约束与既有件（不重造）

| 需求 | 既有件 | 用法 |
|---|---|---|
| 入口/权重对账 | `tools/p1_equivalence.py` | 复用「两条入口、同一 seed 集、逐项比较」范式 |
| 逐步轨迹/切换边界 | `tools/m0_replay.py`（支持 `--program`） | 导出三相位程序逐步记录；节点进入 tick 由程序状态机记录 |
| TS 官方仿真 | `tools/eval_ts.py`（`--program` + policy 绑定） | 两套入口跑同一 seed 集比较 finish_t/完赛率 |
| 程序资产 | `programs/sprint-phase3.json` | C-stock 原件；C-strict 是其 launch 改绑 trained move 的变体（另存，不覆盖原件） |
| 基线 | `submissions/r45_sprint_hinge`（本地 best 2.2633）**或** `submissions/r48_sprint_hinge_long`（官方回执 2.27）—— **必须钉一份**，记录其政策文件 sha256；r45 只有 `policy.mlp.json`、无 `.bin`，按实际文件对账，不强求 `.bin` | 单节点基线 |
| 统计诊断 | `tools/e12_paired_bootstrap.py` | 只作 Tier B，不放行 |

**已确认的代码事实（builder-check）**：`duck_rl/program.py` 的 `t` 是全局时间、`t_state` 在节点进入时重置；若 61 维 obs 含计时相关量，即使同 move 的 drive 重入也可能与单节点在同一全局 tick 出现差异 ⇒ A5 若因此 FAIL，先定位 obs 的计时维度，不直接判「结构不等价」。

## 4. 严格放行门（C-strict；A1–A7 全真才 PASS）

预注册：seeds 8–39（32 个，逐元素相等、无重复）；DNF=30 s；10 Hz program tick，50 Hz policy（POLICY_DT=0.02）。

| A# | 断言 | 判定 | FAIL 含义 |
|---|---|---|---|
| A1 | 权重同一 | 两侧绑同一 policy 文件：sha256(json+bin 若存在) 相等；基线钉一份并在 manifest 记录；C-strict 的 launch 也绑它 | 入口污染 |
| A2 | 命令同一（逐活跃节点） | 节点集合不同是预期的；只比较**同一活跃节点**的 skill/params（vx、head_pitch）与 until 条件：C-strict 的 launch/drive/finish 各与基线 run 的对应参数相等；唯一新增是节点切分本身 | 命令被偷改 |
| A3 | 种子同一 | seed 列表逐元素相等 | 选择偏差 |
| A4 | 控制器状态同一 | 起始 qpos/qvel 与控制器可读状态逐字段相等；不可读项显式登记 `NOT_OBSERVABLE` 及不影响理由 | 初始状态漂移 |
| A5 | 动作逐 tick 同一 | C-strict 全程（launch 也绑同 move）与基线每个 50 Hz tick 的 14 维动作向量逐位相等；若 `t_state` 重置导致 obs 差异，记录首个不同 tick/维度/幅值为 FAIL 并附 obs 剖面 | 程序结构改变了策略行为 |
| A6 | 切换边界同一 | 明确定义：10 Hz program tick 上 `until t>=0.3` 求值于 tick k，下一次 policy 调用（tick k+1 对应的 5 个 50 Hz tick）起进入 drive；基线无切换，以**同一全局 tick 的时间切片**对照。recover 分支：两程序各自 `fall→recover→返回 launch/run`，比较触发 tick、recover 持续 tick、返回后首个动作 tick | 时钟/状态机语义改变 |
| A7 | 整场结果同一 | 每 seed 的 finish_t（DNF=30）、done 事件完整序列（含 recover 往返）、traj_sha256 全等 | 端到端行为不等价 |

## 5. 诊断门（C-stock；不用于放行）

- B1：动作逐 tick 比较**仅限**两程序都绑同一 move 的共享段（drive+finish vs 基线同时间窗）；launch 段另报差异剖面。
- B2：平台期均值/best-half 差与 CI（工具 e12_paired_bootstrap），并标注「CI 跨 0 ≠ 等价」。
- B3：`g0_diagnostics.json` 记录首个动作差异 tick/维度/幅值、切换差异、完赛差、recover 计数差，供 GPT/人工判断 FAIL 来源。

**判定（三态，互不覆盖）**：

| 状态 | 含义 | 退出码 |
|---|---|---|
| `PASS` | 程序真实执行（非等同记录、节点事件非空），且 A1–A7 全真 | 0 |
| `BLOCKED` | 程序真实执行，但至少一项 A 不满足 | 2 |
| `NOT_EVALUABLE` | 程序未能真实执行（如 challenge 缺 `info.runtime`），无法取得等价性证据 | 3 |

`NOT_EVALUABLE` 既不是 PASS 也不是 FAIL：它不证明等价，也不证明不等价，不得计入 K21 类否证。C-stock 只产出诊断，不影响放行；判据不得在看到结果后修改（K53 纪律）。

## 6. 证据包与复算

`duck-rl/home/evals/g0-clone-equivalence-2026-12-11/`：

| 文件 | 内容 |
|---|---|
| `manifest.json` | seed 集、两侧入口命令、policy sha、两份程序 sha、基线选择、kit/环境版本、时间戳 |
| `baseline_steps.json` / `c_strict_steps.json` / `c_stock_steps.json` | 三套逐步回放（m0_replay 或等价工具） |
| `g0_assertions.json` | C-strict 的 A1..A7 逐项 `{id, pass, detail, evidence_ref}` |
| `g0_diagnostics.json` | C-stock 诊断 + C-strict FAIL 剖面 |
| `g0_verdict.json` | `{strict_pass, stock_summary, verdict: PASS|BLOCKED, notes}` |

复算：一条命令重建三套回放与断言；退出码 0=PASS、2=BLOCKED、3=NOT_EVALUABLE（程序模式不可用）或操作错误（缺文件/环境不一致）。

## 7. 失败处置（预注册，不得事后改）

| 情形 | 处置 |
|---|---|
| A1/A2 FAIL | 修入口对齐（policy sha/参数），重跑；不训练 |
| A3/A4 FAIL | 修种子/初始状态对齐，重跑；不训练 |
| A5 FAIL | 先看是否 `t_state` 重置导致 obs 计时维度差异；是则可修程序/参数并重跑（改程序须重新签署 spec 版本），否则判「结构本身改变行为」⇒ 三相位结构需重新设计 |
| A6 FAIL | 修 until 求值/切换 tick 定义或 recover 规则，重跑 |
| A7 FAIL 但 A5/A6 PASS | 先排除 traj 哈希/done 记录的测量器差异；确认后判结构不等价 |
| C-stock 有显著差异但 C-strict PASS | 记录为诊断：stock launch 与 trained 基线不等价是**预期**，不推翻严格门 |
| Tier B CI 跨 0 | 只说明未测出统计差，不放行、不推翻严格门 |

## 8. 风险 / 未决（builder-check 已消项）

- R1（原 head_pitch 语义）→ 由 two-clones 化解：C-strict 同 move 同参数，不需要 stock 语义可比性。
- R2（控制器内部状态可读性）→ A4 显式登记 `NOT_OBSERVABLE`，不能静默假设。
- R3（recover 往返）→ A6/A7 已包含 recover 序列比较。
- R4（10Hz/50Hz 对齐）→ A5 首个差异 tick 剖面定位。
- **仍未决**：基线钉 r45 还是 r48（影响 policy sha）；spec 签署时定。

## 9. 签署位

本 spec 只定义门禁，**不批准任何训练预算**。签署 = 同意按此口径实现门禁工具并跑零训练回放；G0 PASS 后 LAUNCH_ONLY 训练仍需另立 spec + 预算批准（K59 / G2）。
