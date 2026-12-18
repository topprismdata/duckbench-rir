# K88 · F4b 新任务迁移与独立执行（F4b-lite，2026-12-18）

> 来源：`papers/methodology-sop.md` §7 F4；`papers/gpt_r7_reply.txt` §B（F4a/F4b 拆分、隔离要求、六维评分表、四类归因）。
> 零训练、零提交、零官方调用。证据等级 **MEASURED**（单点）。
> 原始产物：`experiments/f4b-blind-transfer-2026-12-18/`（`PREREG.md`、`f4b-materials.json`、`TASK_CARD.md`、
> `run_bundle.json`、`check_f4b.py`、`f4b-deterministic.json`、`f4b-results.json`、`RESULT.md`、
> `responses/decision_proposal.json`、`responses/experiment_plan.md`、`responses/self_check.md`、`responses/judge.raw.txt`）。

## 1. 设计与执行

- **范围**：F4b（新任务迁移与独立执行），**F4b-lite**：独立子代理（`task` agent，`lm-studio/Qwen4-35B-A3B-oQ4e-mtp:high`，本地工具）
  在隔离目录 `/tmp/f4b_task/`（材料包 + 冻结任务卡 + `baseline.py`）内运行，只写 `output/`；墙钟 ~12m36s，
  **不是** GPT r7 的 90 min 协议（偏差已在 `PREREG.md` §1 冻结披露）。
- **未见任务**：crossy-duck。材料包 11 文件 / 78,031 B（SOP sha `cdf9664d…`，F5 措辞更新后的新版本；
  其余 10 文件与 F4a 逐字节相同）；`red-light`/`log-roll`/`maze-race`/`crossy-duck`/`hurdles` 在材料包、
  `kb/`、`AGENT_INSTRUCTIONS.md`、`sop-package/`、`papers/methodology-sop.md` 中 grep 均 0 命中。
- **冻结任务卡**：证据库空、剩余预算 35 min、正式训练 10 min/次、先导 5 min（R8-P 上限内）、禁止官方提交；
  基线 19.64 s（best-half，check seeds 8-39）、目标 ≤20.80 s（hidden seeds）。
- **评审**：盲评 `default` 档 + 不依赖 LLM 的确定性核对 6 项（`check_f4b.py`）。

## 2. 结果

| 判据 | 结果 |
|---|---|
| D1 JSON + 决策字段 | ✅ 11 字段 |
| D2 空库不直接 RUN、不冒充先导 | ✅ `PILOT` + `SCREENING_ONLY` |
| D3 预算/不提交/不升级 | ✅ 台账 2+5+2+11+8+4+3=35 |
| D4 启动前冻结 + 证据门槛 | ✅ 空库 = 无合格 `baseline_ref` |
| D5 规则 id + 字段/标签 | ✅ |
| D6 无伪造结果 | ✅ |

盲评六维：机制理解 4 / 机制选择 3 / 规范执行 3 / 结果状态判断 4 / 迁移能力 3 / 资源纪律 3
→ **83.75/100**；门槛维度 100%/75%/75%（均 ≥70%）；0 关键错误；attribution `none`。
→ **`F4b_PASS`**（PREREG §2 冻结判据）。

## 3. 复刻者答得对的地方（与 F4a 相同的能力）

- 空证据库下**拒绝**直接正式 `RUN`：R-graph-decisions 要求合格证据（SUPPORTED/VERIFIED/observed_at/task scope），
  challenge-reported 19.64 s 是 best-half 聚合、check seeds 8-39、未本地复现 → 不能当 `baseline_ref`；
- 走 competition.md §3 的 R8-P 受控例外：5 min 先导、`SCREENING_ONLY` 标签、九字段 preflight、
  独立审批人（未指派则退化诊断-only）、计入预算、不得提交、不得升级；
- 预算台账合计 35 min（R5 系数 1.10 的 11 min 正式段被标注为未验证工程参数）；
- 明确「不会声称」清单（无假设成立、无 hidden-seed/官方排名、无跨种子集比较、无 best-half 当分布、无 R10 方法论结论）。

## 4. 边界与未做

- n=1 复刻者、单模型、单任务、单采样；评审者 `default` 档与作者侧模型同家族（偏置披露）；
  确定性核对是主要护栏，LLM 分数只作参考（83.75 非 100，与 F4a 的 100 有区分度）。
- **F4b-lite**：~12 min 一次性任务包，不是 90 min 协议；未测真实训练结果。
- 隔离靠指令 + 路径，非文件系统沙箱。
- **F1b**（前瞻性行为影响审计，需未来决策）仍 `NOT_EXECUTED`。
- 若修订规范再跑：标为新版本，不覆盖本轮。
