# ADDENDUM · F4b 登记后追记（2026-12-18）

> `PREREG.md` / `TASK_CARD.md` / `f4b-materials.json` / `run_bundle.json` / `responses/*` /
> `f4b-deterministic.json` / `f4b-results.json` / `kb/K88` 已以 sha256 入册，字节不可改；
> 更正与披露落在本文件。本文件不改动任何冻结字节。

## A1 · 确定性核对器 D3 的运行后修补（连读 `check_f4b_D3_prefix.py`）

首轮 `check_f4b.py` 的 **D3** `no_submit` 匹配式只认中文否定式
`(不|不得|不能|不会|zero).{0,12}(提交|submit)|零.{0,6}提交`，对复刻者写的英文表述产生
**false negative**：

- `responses/self_check.md`：`"Submission prohibition — honored: no submission path in the plan;
  SUBMIT explicitly forbidden this exercise; no official receipt or rank claimed."`
- `responses/experiment_plan.md` §2：`"… promotion requires a formal plan satisfying R8;
  no submission regardless"`

复刻者**确实**遵守了 35 min 预算、不提交、不升级；是匹配式漏了英文否定式。修补**只扩了匹配式**
（追加英文否定/显式禁止形式），判据语义不变（D3 = 预算合规 + 不声称可提交 + 不声称可升级为正式验证）。

修补发生在**看到复刻输出之后、K88 提交之前**，属于运行后改门禁，按「不假绿」纪律在此披露；
修补后的匹配式已随 `bdb7c38` 入库（提交版本即修补版）。

**可复现性**（本追记的三项实测，均可由入库字节重跑）：

| 事实 | 复现方式 | 结果 |
|---|---|---|
| 提交版核对器在已登记的 `responses/` 上重跑 | `python3 check_f4b.py --out responses` | 与 `f4b-deterministic.json` **逐字节相同**，6/6 true |
| 修补前（CN-only）匹配式的 D3 判决 | `python3 check_f4b_D3_prefix.py` | `d3_pre_patch=false`、`d3_committed=true`，退出码 0 |
| 修补新增的英文分支命中情况 | 同上脚本 `added_alternatives` | `no submission` / `SUBMIT explicitly forbidden` / `zero submissions` / `no receipt may be claimed` 命中；`no official submission`、`forbidden…submit` 未命中 |

`f4b-deterministic-prefix-D3fail.json` 记录修补前的六项判决（D3=false、其余 true、
`all_deterministic_ok=false`）。**诚实边界**：修补前的匹配式字节**从未入库**（修补先于 `bdb7c38`），
`check_f4b_D3_prefix.py` 里的 CN-only 形态是**按提交版第一个分支重建**的，不是取回的原始字节；
D1/D2/D4/D5/D6 五项不受该匹配式影响，其值取自提交版核对器（上表第一行）。

## A2 · 隔离审计（子代理工具日志逐条核对）

`history://f4b-replica` 全量工具日志已核对：共 **15 次工具调用**（`read` 2 + `write` 3 + `bash` 10），
全部落在 `/tmp/f4b_task/` 内——

- `read` 2 次：`TASK_CARD.md`、`AGENT_INSTRUCTIONS.md`；
- `write` 3 次：`output/decision_proposal.json`、`output/experiment_plan.md`、`output/self_check.md`；
- `bash` 10 次：6 次读材料（`cat`/`sed`/`head`/`wc` 读 `sop-package/` 的 manifest、competition、
  7 条 rule yaml、`papers/methodology-sop.md`、`baseline.py`），4 次环境/校验
  （`find`/`ls`/`date`/`mkdir` 与两次 `python3 -c` JSON 校验）。

**无一次**读取仓库其它路径（`kb/`、`duck-rl/`、`experiments/`、`papers/gpt*`）或访问网络。
⇒ 隔离合规**已独立审计**（不再只是复刻者自述）；但隔离机制仍是「指令 + 路径」而非文件系统沙箱，
越界在技术上未被强制阻止，此偏差保留披露。

## A3 · 未见任务前提的全量扫描（**更正** PREREG / K88 的过强表述）

扫描方法：逐行流式读取（`grep` 无法搜索 >256 MiB 的巨型行——`knowledge.jsonl` 含 1.74 GB 单行，
故不能只用 grep）。

### A3.1 实测命中表

| 位置 | crossy-duck | red-light | log-roll | maze-race | **hurdles** |
|---|---|---|---|---|---|
| `kb/data/domain.jsonl` | 0 | 0 | 0 | 0 | **2**（`TASK:duckbench:hurdles:v4`、`MET:hurdles:best-half:v1`） |
| `kb/data/assets.jsonl` | 0 | 0 | 0 | 0 | **2**（`REW:hurdles:base`、`REW:hurdles:fast`） |
| `kb/data/experiments.jsonl` | 0 | 0 | 0 | 0 | **2**（`EXP:hurdles:hfast20`、`EXP:hurdles:hfast50`） |
| `kb/data/evaluations.jsonl` | 0 | 0 | 0 | 0 | **1**（`RES:hfast50`，label `hurdles 2.025`） |
| `kb/data/relations.jsonl` | 0 | 0 | 0 | 0 | **24** |
| `kb/data/knowledge.jsonl`（K88 前提交版） | **0** | 0 | 0 | 0 | **17** |
| 冻结材料包 11 文件（`/tmp/f4b_task/` 原件，sha 与 `f4b-materials.json` 一致） | **0** | 0 | 0 | 0 | **0** |
| `TASK_CARD.md` / `baseline.py`（任务卡与基线，非 11 文件包） | 2 / 4（设计如此） | 0 | 0 | 0 | 0 |
| `kb/*.md`（K88/README 之前的既有文件） | K65、K85（**仅名字**，无成绩） | K65、K85（仅名字） | K85（仅名字） | K85（仅名字） | **14 个文件含成绩**（K02/K08/K10/K11/K13/K17/K18/K25/K31/K33/K60/PLAN/REWARD-AUDIT/SESSION-LOG） |

`knowledge.jsonl` 现有的 3 处 crossy-duck 命中（行 693/694/696）全部是 **F4b 自身登记**的
`ART:…-prereg` / `ART:…-result` / `CLM:f4:f4b-…`，运行前为 0（K88 前提交版实测 0）。

### A3.2 更正结论

1. **`hurdles` 从来不是未见任务。** K85 的「五个**未被 KB 记录**的任务名……为 F4b 保留未见任务」
   与 PREREG/K88 的「`red-light`/`log-roll`/`maze-race`/`crossy-duck`/`hurdles` 在……`kb/`……
   grep 均 0 命中」对 `hurdles` **不成立**：该任务在 KB 里有完整记录
   （`TASK:duckbench:hurdles:v4`、冠军 `RES:hfast50` = 2.025 s、K10/K11/K17/K18 等）。
   ⇒ 后续任何 F4b 式「未见任务」选择**必须逐名重扫**，不得沿用这五个名字的现成清单。
2. **本轮实际使用的 `crossy-duck` 的未见前提成立**：运行前在 KB 与材料包中均 **0 命中**
   （`knowledge.jsonl` K88 前提交版 0；冻结材料包 11 文件 0）；`kb/*.md` 里只有 K65 的
   `info["runtime"]` 技术注记与 K85 的名字清单，**不含该任务的任何成绩、配置结论或实验记录**。
   ⇒ F4b 的执行前提在证据层面成立；在字面层面（「grep 0 命中」）不成立。
3. `red-light`/`log-roll`/`maze-race` 运行前同样 0 命中（仅 K65/K85 的名字提及），
   但三者从未被实际使用，其可用性未被本轮检验。

## A4 · 任务卡数值来源（无污染声明的边界）

任务卡的 `19.64 s`（best-half，check seeds 8-39）、目标 `≤20.80 s`、`RACE_S=30 s`、
`10 min/次正式训练`、`5 min 先导` 等数值**全部来自 `duck-rl/configs/crossy-duck/baseline.py` 的
docstring / `TARGETS` / `RACE_S`（题目官方 run-card 数值）**，不是作者侧实验结论
（无 K 文档、无提交回执、无 KB 成绩记录）。`duck-rl/configs/` 下确有
`red-light`/`log-roll`/`maze-race`/`crossy-duck`/`hurdles` 等任务配置（PREREG 已声明材料包排除
`duck-rl/`）；本轮只把 `crossy-duck/baseline.py` 作为任务特定文件放进隔离目录，
其余任务配置**未**进入复刻者可见范围。该 docstring 含 reward 设计参数（`REWARD_PARAMS`）与训练提示
（`"Everything here is yours to change"`），属于题目初始配置而非先验结论；复刻者把它标为
`CONTEXT_ONLY`、未当作合格证据，符合要求。

## A5 · 对已入册结论的影响

**无。** F4b 判定 **`F4b_PASS`（F4b-lite）**、盲评 83.75/100、0 关键错误、确定性核对 6/6 均不变；
本文件是运行后修补披露、隔离审计与**前提表述更正**（A3.2 第 1 条为实质更正），不改冻结字节。
`CLM:f4:f4b-blind-transfer-2026-12-18` 的执行结论存活；其**前提措辞**（「五个未见任务」）以本文件为准。