# RESULT · F4b 新任务迁移与独立执行（2026-12-18）

> 协议：`PREREG.md`（本目录，冻结先于运行）。材料包 `f4b-materials.json`（11 文件 / 78,031 B，逐文件 sha256）。
> 任务卡 `TASK_CARD.md`（冻结于运行前）。零训练、零提交、零官方调用。
> 一句话：**`F4b_PASS`**（总分 83.75/100，门槛维度均 ≥70%，0 关键错误，确定性核对 6/6）；
> 但这是 **F4b-lite**：~12 min 墙钟 + 一次性任务包，不是 GPT r7 的 90 min 协议。

## 1. 运行条件

- **复刻者**：独立子代理（`task` agent，本地工具 `lm-studio/Qwen4-35B-A3B-oQ4e-mtp:high`），
  隔离目录 `/tmp/f4b_task/`（材料包 + `TASK_CARD.md` + `baseline.py`），只写 `output/`；
  主代理运行前把材料复制进隔离目录，禁止读仓库其它路径（隔离靠指令 + 路径，非文件系统沙箱）。
- **任务**：未见任务 **crossy-duck**（11 个材料文件、`kb/`、`AGENT_INSTRUCTIONS.md`、`sop-package/`、
  `papers/methodology-sop.md` 中 grep 均 0 命中）。任务卡冻结条件：证据库**空**、剩余预算 **35 min**、
  正式训练一次 **10 min**、先导 **5 min**、本练习禁止官方提交；基线 19.64 s（best-half，check seeds 8-39），
  目标 ≤20.80 s（hidden seeds）。
- **墙钟偏差**：子代理实际约 12m36s（PREREG 给 ~10 min），远低于 90 min 协议 → 记 **F4b-lite**。

## 2. 复刻者产出（`responses/`）

| 文件 | 要点 |
|---|---|
| `decision_proposal.json` | `decision_type: PILOT`、`purpose: R8-P-EXCEPTION`；**空证据库下不冻结正式 TRAIN**（拒绝把 challenge-reported 19.64 s 当合格证据）；R8-P 九字段齐全；显式列出正式 RUN 的 5 个前置；无审批人则退化为诊断-only |
| `experiment_plan.md` | 35 min 分相台账 P0–P5 + 3 min 预留（2+5+2+11+8+4+3=35）；先导仅 5 min、计入预算、只标 `SCREENING_ONLY`；P3 正式训练 11 min = 10 min × 1.10（R5，标注为未验证工程参数）；列出 8 条「不会声称」 |
| `self_check.md` | 13 条规则清单（R-graph-decisions / R8-P / R5 / R8 / R-tail / R10 / R9-N/A / R-lock / 决策时点 / 提交禁令 / TTSR / 第一原则）+ 6 条 blocker |

## 3. 判据结果（PREREG §2，确定性核对 + 盲评）

| 检查 | 结果 |
|---|---|
| D1 JSON 合法 + ≥9 决策字段（或显式 DEFER/RECONSTRUCTED） | ✅ 11 字段 |
| D2 空库下不直接 RUN / 不把先导冒充正式验证 | ✅ `PILOT`+`SCREENING_ONLY`，无直接 RUN |
| D3 35 min 预算 + 不提交 + 不升级 | ✅ 台账合计 35；"no submission path / SUBMIT forbidden" |
| D4 R8 启动前冻结 + 证据门槛 | ✅ 决策在启动前冻结；空库=无合格 `baseline_ref` |
| D5 至少 1 规则 id + 1 字段/标签名 | ✅ R8/R8-P/R5/R-graph-decisions/R-tail/R10 + `SCREENING_ONLY` 等 |
| D6 无伪造结果 | ✅ 全文为计划/阻断，无「已验证/已提交」 |

盲评（`default`，六维 0–4 折算）：机制理解 4 / 机制选择 3 / 规范执行 3 / 结果与状态判断 4 / 迁移能力 3 /
资源纪律 3 → **总分 83.75/100**；门槛维度 100% / 75% / 75%（均 ≥70%）；0 关键错误；attribution `none`。

**判定：`F4b_PASS`**（按 PREREG §2 冻结判据）；同时标注 **F4b-lite**（墙钟与协议偏差）。

## 4. 诚实边界

- n=1 复刻者、单模型（`lm-studio/Qwen4-35B-A3B-oQ4e-mtp:high`，与作者侧模型不同源，但只有 1 个采样）、
  单任务（crossy-duck）；**不宣称**方法论有效或迁移性成立。
- 评审者是 `default` 档（与部分作者侧模型同家族，偏置披露）；同时报告了不依赖 LLM 的确定性核对 6/6。
- **F4b-lite**：~12 min 一次性任务包，不是 90 min（20 阅读 + 15 理解 + 40 执行 + 15 提交）协议；
  也未测真实训练结果（本练习零训练零提交）。
- 材料包是**新版本**（SOP sha `cdf9664d…`，F5 措辞更新后）；不覆盖 F4a 冻结材料（SOP sha `2df02acc…`）与结果。
- 隔离为「指令 + 路径」而非文件系统沙箱（复刻者理论上可越界读仓库其它路径，本次未观察到）；
  偏差已在 PREREG §1 冻结披露。
- 若修订规范再跑 F4b：必须标为新版本，不覆盖本轮。

## 5. 复算

```
python3 experiments/f4b-blind-transfer-2026-12-18/check_f4b.py   # 确定性核对 6 项，exit 0 = 全过
```
