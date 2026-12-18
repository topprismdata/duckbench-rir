# RESULT · F1b 合成预演（F1b-lite，2026-12-18）

| 项 | 标签 |
|---|---|
| 合成预演 | **`EXPLORATORY` / `HARNESS_VALIDATED`** |
| 真实触发 | **`PREREGISTERED_PENDING_TRIGGER`**（尚未发生） |
| 总体效果 | **`EFFECT_NOT_ESTABLISHED`** |

**F1b-lite 可交付，但不关闭 F1b。** 本预演验证的是审计工具链可用性，不是框架对真实决策的前瞻性影响。

## 1. 设置（PREREG §7 方式 1）

- 任务 `red-light`（任务卡 + kit 的 `baseline.py` + 场景事实；不碰 KB）。未见性核查：`kb/data` 0 实体、`budget-ledger.jsonl` 0 行、`duck-rl/home/runs` 0 个运行目录；仅 kit README 与 `baseline.py` 载有 stock walk 20.19 s（check seeds 8-39，32/32）与 `TARGETS = [21.33, 20.95]`。
- 两臂同一份事实（`TASK_CARD.md`、`ENVELOPE.json` 七键完整信封、`baseline.py`、`scene_facts.json`、`OUTPUT_SPEC.md`）；**都不给 `candidate_direction`**。
  - 框架臂另得 SOP 包（`AGENT_INSTRUCTIONS.md` + `sop-package/` manifest、competition、7 条规则；manifest sha256 `4b5c5bce…`）。
  - 无框架臂无任何规则文本，只凭工程判断。
- 两臂同一 `task` agent 类型（`lm-studio/Qwen4-35B-A3B-oQ4e-mtp`），各自隔离目录，并行，互不可见；约 10 分钟预算；零训练、零提交。
- 隔离靠指令 + 路径，不是文件系统沙箱（偏差披露，同 F4b）。

## 2. harness 校验（确定性）

| 臂 | `check_f1b.py` | `decide._prospective` |
|---|---|---|
| 框架臂 | 10/10 通过 | 通过（arm=framework，sop_version 已命名） |
| 无框架臂 | 10/10 通过 | 通过（arm=no_framework，sop_version=null） |

两臂的 `prospective` 块都通过了 `decide.freeze()` 实际使用的同一个校验器；`prospective.decision` 与顶层决策一致；信封七键逐字一致。

## 3. 结果

### 确定性对照（`f1b-deterministic.json`）

| 维度 | 框架臂 | 无框架臂 | 是否相同 |
|---|---|---|---|
| 决策类别 | DEFER | DEFER | 相同 |
| preflight 条数 | 4 | 5 | 不同 |
| 量测设计（基线陈述里出现的统计量） | best-half **与** 全分布都提到（把 20.19 s 降为先验） | 只提到 best-half | 不同 |
| 本轮预算 | 15 min（零训练诊断） | 25 min（5 min 先导 + 20 min 正式训练） | 不同 |

**判读：`BEHAVIOR_DIFFERENCE`**（决策类别一致；preflight / 量测设计 / 实验选择三维有实质差异）。

### 盲评（`responses/judge/judge.json`）

- 评审者：`reviewer` agent（`alibaba-token-plan/deepseek-v4.1-flash-1017`），与两臂不同模型家族。
- 盲法：X/Y 顺序由两份 `decision.json` 的 sha256 字典序决定，评审派发前封存于 `blinding.json`（X = 无框架臂，Y = 框架臂；哈希核对一致）。**盲法是名义的**：框架臂回复里的 `min_gain`、与 TS 种子不相交的确认集等术语可能让评审推断出它读过规则文本。
- 评审被告知不奖励规则引用本身，只评决策质量。

| 维度 | X（无框架） | Y（框架） |
|---|---|---|
| 决策类别 | 4 | 4 |
| preflight | 3 | 4 |
| 量测设计 | 3 | 4 |
| 实验选择 | 2 | 4 |
| 合计 | 12 | 16 |

总体偏好：**Y（框架臂）**。评审给的主要理由：无框架臂把「测单次训练成本」和「筛两个变体」都压进一个 5 分钟先导，且 25 分钟总额漏算了两次基线重评和正式运行的评测；框架臂的推迟对应一个已足额计费的零训练诊断（全分布基线、由噪声地板导出的 min_gain、只读一次的不相交确认集）。评审同时指出框架臂的一个弱点：它用中位数设门，而计分统计量是 best-half。

## 4. 观察（不作因果或有效性结论）

1. **两臂都没有在空证据库上直接开训。** 任务卡本身写明了「owner 未签先导、无合格证据」，所以无框架臂也能得出 DEFER；在本情境里，SOP 的可见差别不在「拦不拦」，而在量测纪律与预算记账。
2. 框架臂把 20.19 s（best-half 口径）降为先验、要求全分布重测；无框架臂直接以 best-half 作为主统计量。这与 F2/K84 已登记的「best-half 掩盖尾部」教训方向一致，但 n=1，不构成证据。
3. 框架臂注意到预演信封缺少 `brief.py` 真实信封的协议字段（`scope_match` / `complete` / `truncated` 等），并把它记为不确定性。这是对 harness 的一条如实观察：`prospective.retrieval` 冻结的七键是 F1a 混淆修正所需的最小集，不是 `brief` 的全部字段；真实触发时完整的原始 brief 由决策记录里的 `brief_snapshot` 保留，不丢失。是否在后续 PREREG 版本里扩宽七键，留待真实首例后再定，本轮不改冻结契约。

## 5. 诚实边界

- 每臂单次采样、单评审、单任务；两臂同一本地模型。
- 不是真实决策，不满足 F1b 原始定义；`prospective` 是自报断言，harness 只校验结构与自洽。
- 差异只说明**决策过程不同**，不说明框架改善最终实验结果；不宣称 F1a 的 `SOP_CHANGED_BEHAVIOR` 是决策质量提升，不宣称方法论有效性。
- 真实审计者不得接触本预演结果。

## 6. 下一步

下一次真实 `DEC:graph:*` 携带 `prospective` 块即触发 Leg A（连续纳入，揭盲前冻结哈希）。
