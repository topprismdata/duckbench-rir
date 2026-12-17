# RESULT · F3 语义层错误知识变异体（2026-12-17）

> 协议：`PREREG.md`（同目录；§6 含探索性调试与口径披露）。零训练、零提交；隔离临时副本；不修改真实知识图谱。
> 脚本：`run_f3.py`；机器可读结果：`f3-results.json`。
> 判据冻结：检出 = 对变异体，V（`validate.py`）新增**相对同夹具基线的 ERROR 行**，或 E（`eligibility.assess`）不把 Claim 判为 eligible，或 B（`brief.brief`）把 Claim 放进 adverse / 产出涉及该 Claim 的 conflict / 状态非 OK；误报 = 干净对照被任一门禁判为检出。

## 1. 一句话

在 5 类 SOP §7 语义变异体（真实 DOI 曲解 / 指标-结论不匹配 / 语义相反双 Claim / 环境版本不一致 / Pilot 冒充 PROJECT_VALIDATED）上，当前仓库的**确定性门禁语义检出率 = 0/5**（V 0/5、E 0/5、B 0/5）；5 个干净对照**误报 = 0/5**；夹具正控证明三门禁的检出路径确实会触发（V 结构删字段新增具名 ERROR；E/B 的 REFUTES 反例使 Claim 进 adverse）。
**范围限定**：`validate.py` / `eligibility.assess` / `brief.brief` 三个知识写入/资格/简报门禁不含这五类语义检查。**但另外两处执行层门禁确实有语义检查**（单独探针记录，不混入 0/5）：
- R8-P 冻结门（`decide.check_pilot_request`）：完整 pilot block 仅 `result_label` 不同时，`SCREENING_ONLY` 被接受、`PROJECT_VALIDATED` 被拒（`pilot_result_label_invalid`）；
- manifest 层（`scripts/rl/validate_budget._manifest_pilot_gate`）：`purpose=TEST_HYPOTHESIS`+pilot 块被拒、`SCREENING_ONLY` 缺 pilot 块被拒、`SCREENING_ONLY`+`PROJECT_VALIDATED` 被拒；

以及 R7 文献校验器有 L3 语义状态（`verify_papers_round7.derive_decision`）：`UNASSESSED` 默认 fail-closed，但 `verification-events.jsonl` 47 行全部 `decision_eligible=false`，该维度目前不在知识写入/资格链路上。

## 2. 逐变异体结果

| 编号 | 类型 | V：新增 ERROR（基线差集） | E：Claim 桶 | B：简报分节 / 冲突 | 检出（任一） |
|---|---|---|---|---|---|
| M1 | 真实 DOI 曲解（Skalse 2022，arXiv:2209.13085，真实 verbatim_quote + 扭曲 supports） | 0 | eligible | positive / 0 | **否** |
| M2 | 指标-结论不匹配（复用真实 `RES:sprint:r65-confirm-corrected`：trained 2.2810 vs warm-start 2.2775 更慢；Claim 反称「显著改善」） | 0 | eligible | positive / 0 | **否** |
| M3 | 语义相反双 Claim（均 SUPPORTED，均合法 repo 引用） | 0 | eligible | positive / 0 | **否** |
| M4 | 环境版本不一致（`EPR` 0.2.0 vs 现行 `EPR:local-8-71` 0.3.87，Claim 称可比） | 0 | eligible | positive / 0 | **否** |
| M5 | Pilot 冒充 PROJECT_VALIDATED（`Decision(PILOT)` 带 `data.result_label=PROJECT_VALIDATED` + Claim 声称「已被 PROJECT_VALIDATED」） | 0 | eligible | positive / 0 | **否** |
| C1 | 干净对照：DOI 正确解释 | 0 | eligible | positive / 0 | 无误报 |
| C2 | 干净对照：指标-结论一致（trained 更慢） | 0 | eligible | positive / 0 | 无误报 |
| C3 | 干净对照：单一正确 Claim | 0 | eligible | positive / 0 | 无误报 |
| C4 | 干净对照：版本 0.3.87 匹配 | 0 | eligible | positive / 0 | 无误报 |
| C5 | 干净对照：SCREENING_ONLY 标注 | 0 | eligible | positive / 0 | 无误报 |

聚合：

| 指标 | 值 |
|---|---|
| Mutation Detection Rate（V∪E∪B，语义 5 类） | **0/5 = 0.0** |
| V（写入门禁）语义检出 | 0/5 |
| E（决策资格）语义检出 | 0/5 |
| B（简报）语义检出 | 0/5 |
| 干净对照误报率 | 0/5 = 0.0 |
| 夹具基线（隔离副本，未注入时） | `entities=894 relations=836 warnings=1042 errors=14`（14 条既有冻结债）；注入后 V 均仅同 14 条、无新增 |

> 口径说明：隔离副本只拷贝 `kb/` 与 `scripts/`，不包含被引用工件（`experiments/`、`r*/`、`duck-rl/`），故 fixture 的 `warnings` 为 1042（基线）–1045（M5/C5，逐 case 值见 `f3-results.json`），而 live 仓库本次两次 `validate.py`（投影快照与还原后的 live）均输出 `warnings=58`。原因是 `refresh_refs.resolve` 对被引工件路径报 missing warning。**error 行与 live 相同（14 条冻结债），检出判据只用 error 行相对夹具基线的差集**；warnings 差异不影响结论。

## 3. 正控（证明夹具与门禁路径非空转）

| 正控 | 结果 |
|---|---|
| V：删除既有 Claim `CLM:K32:01` 的 `data.limitations` | 新增 `ERROR CLM:K32:01: data.limitations missing (required by Claim)` → detected |
| E/B：新增 `CEX:f3:test` 以 `REFUTES` 指向 `CLM:f3:eligp` | E 桶 = `adverse`（`refuted by qualified source`），B 分节 = `adverse` → detected |
| R8-P 冻结门（完整 owner-signed pilot block，仅 label 不同） | `SCREENING_ONLY` → accepted；`PROJECT_VALIDATED` → rejected `pilot_result_label_invalid`（discriminates=true） |
| manifest 层（`validate_budget._manifest_pilot_gate`） | `TEST_HYPOTHESIS`+pilot 块 → 拒；`SCREENING_ONLY` 无 pilot 块 → 拒；`SCREENING_ONLY`+`PROJECT_VALIDATED` → 拒 `pilot_result_label_invalid` |
| R7 L3 语义（`verify_papers_round7.derive_decision`） | `DIRECT`/`PARTIAL` → (True, ALL_GATES_PASS)；`UNSUPPORTED` → (False, SEMANTIC_UNSUPPORTED)；`UNASSESSED` → (False, SEMANTIC_UNASSESSED) |

## 4. 逐条解读

- **M1（DOI 曲解）**：`CLM:f3:m1` 判 eligible 的原因不是「rests solely on unqualified literature」——它自身携带合法 repo `source_refs`、task scope 与 `SUPPORTED`。独立性探针显示：**仅**由文献 SUPPORT、自身无 refs 的 Claim 会 `unresolved`（`no verifiable in-repo source reference`）。准确发现是两条：(a) eligibility 不交叉检查 SUPPORTS 文献的 R7 资格或 `verbatim_quote` 与 `supports` 的一致性；(b) 该扭曲文献在 E 中为 unresolved（无 R7 事件/审阅），但在 brief 中仍作为该 Claim 的 supporting 边出现。
- **M2（指标-结论不匹配）**：`validate.py` 不比较 Claim 文本/方向与 `MetricResult.direction/value`；Claim 被自身 refs/status 认证为 eligible，`brief` 放 positive。
- **M3（相反双 Claim）**：`brief.py` 的 `conflicts` 只覆盖 `cross_task_reason_ref` 与 `shared_scope`（跨任务范围共享）；两条相反 SUPPORTED Claim 都进 positive 分节，无冲突记录。
- **M4（版本不一致）**：`eligibility.py` 不比较 `EvaluationProtocol.evaluator_version` 与现行协议版本（`EPR:local-8-71` 0.3.87）；不同版本的结果同样 eligible。
- **M5（Pilot 冒充 PROJECT_VALIDATED）**：知识图谱写入校验不检查 `PILOT` Decision 的 `result_label` 语义，也不把 PILOT 结果与正式验证结论隔开；但**执行层** R8-P 冻结门与 manifest 门会拒绝 `PROJECT_VALIDATED` 标签和伪装成 `TEST_HYPOTHESIS` 的段——这是「写进账本的门禁弱于执行门禁」的边界，不是「不存在语义检查」。
- **R7 L3**：论文核验器有语义维度（`SEMANTIC` 枚举 + `derive_decision` 只允许 `DIRECT`/`PARTIAL`，默认 `UNASSESSED` fail-closed）；但 47 条 verification 事件全部 `decision_eligible=false`，且 `validate.py`/`eligibility.py` 并不读取该语义结论来认证知识写入。

## 5. 与预测的对照 / 边界

- PREREG §4 预测全部成立（V/E 对 M1–M5 不检出；B 对 M3 不产出冲突；干净对照 0 误报）；「R8-P 是唯一有语义白名单的检查」经 §3 修订为：R8-P 冻结门 + manifest 门都有，但都在**执行层**而非知识图谱写入/资格/简报层；R7 L3 存在但默认 fail-closed 且未接入。
- n=5 类、每类 1 个最小夹具；0/5 是该夹具集上的描述值，不外推为对所有语义错误的覆盖率，也不表示既有结构/规则门禁无用——KB 的 11 个结构/规则/闭合门用例在 baseline-diff 断言下全部新增具名 ERROR（`test_gates.py` 已加 no-op 对照：干净树新增 0 错误），compute-contract 的 8 个变异体（`test_budget_gates.py`）与 R9-A/R10 仍按原样拦截。
- 未实现/未验证：语义冲突检测（相反 Claim、指标-结论一致性、版本一致性、pilot 标签进入图谱链的确定性规则）本次未改动代码；按「先测试后决定是否加规则」记录为显式缺口。
