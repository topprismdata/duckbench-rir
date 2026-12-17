# ADDENDUM · F2 历史运行离线分类普查（2026-12-17，登记后追记）

> 本文件是 `PREREG.md` / `RESULT.md` 的**登记后追记层**。两份文件已以 sha256 入册
> （`ART:f2-decision-quality-census-2026-12-17-prereg` / `-result`），字节不可改，
> 所有更正落在本文件，不回写原件。
>
> 触发：外部评审提出四处缺陷。逐条对 KB 实测核实：A1、A2、A3 成立，A4 为列标题误导（数值无误）。

## A1 · RESULT §0 的指标计数错（成立）

原文：「四个 SOP 指标中，**两个可导出**（决策推翻率、实验→假设链接率），**一个只能给下界**（重复失败率），
**两个不可导出**（无效实验率、Useful Experiment Rate）」——列了 5 项却称「四个」。

SOP F2 的四个指标是**无效实验率、重复失败率、决策推翻率、Useful Experiment Rate**
（`papers/methodology-sop.md` F2 行）。「实验→可证伪假设链接率」（M-2）是本案自加的**代理量**，
不是四指标之一（RESULT §4 标题已自标「代理，非目标量」）。

正确表述：

| SOP F2 指标 | 可导出性 | 值 |
|---|---|---|
| 决策推翻率 | 可导出 | 7/54 = 0.1296 |
| 重复失败率 | 仅下界（见 A2：排除规则核算后 sigterm 腿为 0） | raw 2/26 = 0.0769 |
| 无效实验率 | `NOT_DERIVABLE` | — |
| Useful Experiment Rate | `NOT_DERIVABLE` | — |

附加代理量（**非** SOP 指标）：实验→可证伪假设链接率 12/37 = 0.3243。

## A2 · M-3 的 sigterm 腿：排除规则核算后分子为 0（成立，且比原披露更强）

RESULT §5 当时写「需比对 `effective_parameters` 是否变化……本案**不**自动判定」。现已比对
（`kb/data/evaluations.jsonl`，两条 `TrainingRun`，只读）：

| 字段 | `RUN:wheel:r37-e0-original` | `RUN:wheel:r37-e0-rebuild` |
|---|---|---|
| `train_seed` | 741 | 741（同） |
| `run_key` | `r37_wheel_e0` | `r37_wheel_e0_rebuild` |
| `effective_parameters.config` | `configs/wheel/baseline.py (default path, no curriculum)` | 同 |
| `effective_parameters.init` | `submissions/r17_w741/ckpt.pt` | 同 |
| `actual_steps` | 75,235,328 | 75,153,408 |
| `matched_step_checkpoint` | ckpt-75005952 | ckpt-75005952 |
| 仅该条有的字段 | `sps`、`clone`、`select_best_checkpoint` | `recipe`、`charged_s`、`learner`、`stop`、`ledger_run`、`train_s=null`、`train_s_gap` |

配置字段（`config` / `init` / `train_seed`）逐项相同；差异字段是**剂量与溯源描述**
（checkpoint 数、TS 评测数、learner、ledger run id），不是配置。
⇒ PREREG §3 M-3 的「条件实质变化后的重新验证」**排除不适用**（条件没变）。

更强的事实——这两次 `sigterm` 根本不是失败：

- 两条 `actual_steps` 都停在 75.0M 步目标之上一点；
- rebuild 的 `effective_parameters.stop` 明写 `watcher kill at the first stable checkpoint >= 75,000,000 steps`；
- original 的 `validity` 明写「VALID as the matched-step reference」，并记录 rebuild
  「reproduces this run's ts_eval curve step for step (35/35 common steps identical, max |delta| = 0.0)」。

⇒ 两次 `termination_reason = sigterm` 都是**按目标步数由 watcher 主动停表**，不是失败截断。
`sigterm` 在本 KB 里因此**不是失败签名**：M-3 的 sigterm 腿在排除规则下**分子 = 0**。

更正后的 M-3：

| 签名 | raw | 排除规则核算后 |
|---|---|---|
| `termination_reason = sigterm` | 2 / 26 = 0.0769 | **0 / 26**（两例均为按量停表，非失败） |
| CompetitionAttempt `duplicate_attempt` | 1 / 34 = 0.0294 | 1 / 34（无排除依据，维持） |

`RFR` 仍是**下界**：机器层只有这两类签名，其余「重复已知失败」实例没有标签（RESULT §6）。
但 2/26 不是该率的界——它是**签名计数**，既非上界也非下界；原披露措辞需按本表读。

**治理缺口（冻结命名，供后续补齐）**：`termination_reason` 不区分「按量停表」与「失败截断」。

- `TrainingRun.data.stop_kind ∈ {TARGET_REACHED_WATCHER_KILL, FAILURE_TRUNCATION, EXTERNAL_KILL}`
- `TrainingRun.data.replication_of ∈ {RUN:<id> | null}`（使「必要复现」排除规则可机判）

## A3 · `R_yields` 方向：冻结文本与实测口径不一致（成立，此前未披露）

PREREG §3 M-1 冻结：`R_yields` = 有**出边** `YIELDS_KNOWLEDGE` 的 Decision 占比。
脚本与 `f2-results.json` 实际算的是**入边**，键名 `yields_knowledge_incoming_overall`。

实测（`kb/data/relations.jsonl`，31 条 `YIELDS_KNOWLEDGE`）：

- `from` 前缀：`LR` 22、`LA` 8、`EXP` 1 —— **没有** `DEC`；
- `to` 前缀：`CLM` 16、`LIT` 12、`LR` 1、`DEC` 1、`ART` 1；
- 入边到 DEC 的唯一一条：`LA:kb-gpt-verdict` → `DEC:KB-V30-2026-12-02`。

⇒ 按冻结的**出边**定义 `R_yields = 0 / 54 = 0.0`；脚本报告的 `1 / 54 = 0.0185` 是**入边**口径。
两个数都可直接复算，但含义不同：出边口径下「决策不产出知识边」本身是一个发现（与 RESULT §8 盲区 1 同源）。

**处置**：RESULT 未把 `R_yields` 当作 headline 率报告（§2 只在入边关系普查里出现 `YIELDS_KNOWLEDGE×1`），
故无数字错误。三处口径以本条为准统一：**本案报告的是入边口径**；冻结文本的「出边」属措辞含糊，
此为登记后澄清，**不是**先验定义。

## A4 · PREREG §6 表头（部分成立：列标题误导，数值无误）

§6 表第一列标题「只在 knowledge.jsonl」只对 Decision 行成立。实测各平面分布：

| 类型 | 首版分母 | 首版来源平面 | 另一平面的同类型 | 全平面合计 |
|---|---|---|---|---|
| Decision | 53 | `knowledge.jsonl` | `domain.jsonl` 1 | 54 |
| Experiment | 29 | `experiments.jsonl` | `knowledge.jsonl` 8 | 37 |
| TrainingRun | 21 | `evaluations.jsonl` | `knowledge.jsonl` 5 | 26 |
| MetricResult | 53 | `evaluations.jsonl` | `knowledge.jsonl` 2 | 55 |

第一列应读作「**首版单平面分母**」，不是「只在 knowledge.jsonl 的计数」。
§6 的修正结论（全平面分母）不受影响。

## A5 · 对已入册结论的影响

- **不**改变 `verdict = NOT_FALSIFIED_BY_THIS_CENSUS`；
- **不**改变 M-1 / M-2 / M-4 的任何数字；
- 改变 M-3 sigterm 腿的**解释**（0 个失败实例，而非 2 个），`RFR` 仍为下界；
- 新增两个冻结字段名（`stop_kind`、`replication_of`）。

复算：A2 的字段比对与 A3 的关系普查均由 `kb/data/evaluations.jsonl` / `kb/data/relations.jsonl`
直接读出，只读，无训练、无提交。