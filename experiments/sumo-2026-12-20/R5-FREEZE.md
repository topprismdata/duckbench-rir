# R5 — 最终冻结与执行授权送审包（DUCKBENCH-SUMO-HE-R5，REVISION 1）

日期: 2026-12-20 ｜ 前序: R4g APPROVE_WITH_SCOPE_LIMITATIONS（7/7 CLOSED，R4 PASSED，r5_admission=APPROVED，r5_authorization=NOT_GRANTED）
裁决来源: `kb/external/sumo-he-gpt-r4g-raw-2026-12-20.md`（sha256 `26e131cf…`，commit `ef1adff`）
**R5 首轮裁决**: NEEDS_REVISION（`kb/external/sumo-he-gpt-r5-raw-2026-12-20.md`，sha256 `a9f363d5…`，commit `bc22fabf`）。
**本修订（REVISION 1）** 只补裁决要求的证据闭包，不改实验设计/阈值/冻结身份：
- **P0-R5-OWNER-PROVENANCE**：新增 `evidence/r5_owner_provenance/`（从 session transcript 逐字节复制的 4 条原始记录 + ask 表单 HTML `ask_form.html` + `PROVENANCE.json`）与独立验证器 `scripts/r5_owner_provenance_verify.py`（`evidence/r5_owner_provenance_verification.json`）。验证器**不读**派生 JSON，直接从原始记录解析 route/submit_auth/seed_s1、核字节 sha256 与 ask→event→answer→confirmation 链、并确认表单默认 gated→回答 auto。
- **P1-R5-UNAUTHORIZED-SMOKE**：新增 `contracts/r5_deviation_disposition_r1_smoke.json`（R5-DEV-01：承认 r1-smoke 未获 SMOKE-01；保留 ledger 原始记录；DEV 暴露历史；无 checkpoint 复用；无 SELECTION/FINAL 消费）。
- **P2-R5-VERIFIER-WRITE-SEMANTICS**：`scripts/r5_freeze_verify.py` 改为**默认只读不写**，仅 `--write`/`--out-dir` 才生成 evidence。
- **P2-R5-EXTERNAL-DEPENDENCIES**：`evidence/r5_r4g_payload_correspondence.json` 新增 `external_dependencies` 披露 R4g ZIP `/tmp/SUMO-HE-R4g.zip` 与生产路径为外部依赖（未打入包内）。
本包纪律: 零训练、零正式池消费、零真实提交；全部证据由 `scripts/r5_freeze_verify.py`（重建时 `--write`）生成（exit 0 = 全部冻结身份成立）。

## R5 最低送审内容逐项对应

| 编号 | 对象 | 证据文件 | 结果 |
|---|---|---|---|
| R5-01 | R4g 批准载荷 + 生产脚本对应 | `evidence/r5_r4g_payload_correspondence.json` | ZIP `5011bc2c…` 96 成员（95 payload + MANIFEST）；95 个成员与 live tree 逐字节一致（0 mismatch）；MANIFEST 与 live 相同；R4g 裁决 raw 已归档 |
| R5-02 | 实验合同 | `evidence/r5_contract_identity.json` | experiment/gate/seed/FINAL 名册/opponents/camper/roster/runtime 哈希全部登记；run_record S1=1201 七项哈希与 live 一致；FINAL 320 唯一键；check_identity `identity_ok=true`；check_seed_registry exit 0 |
| R5-03 | 生产运行环境 | `evidence/r5_runtime_environment.json` | kit 1.31.2 / CLI 0.3.87（main.js `9558b9dc…`）/ node v22.23.1 / world sumo v3（`sha256:53340ff…`，登记于冻结 ba60 submission.json，CLI 运行时 createHash 计算）/ plant microduck-legs-bam-v1（mujoco 3.14.0）/ 8 个 runtime 源哈希不变 / 冻结补丁 `7a931cfc…` == `git diff 08542a7..HEAD`（seesaw 改动已提交于 `4d89bf0`）/ **覆盖边界**：`4d89bf0` 另触 `challenges/__init__.py`（`dc4893ce…`）与 `budget-ledger.jsonl`，均在 8 源之外；__init__ 仅注册 SeesawAdapter（+1 import +1 注册项），sumo 适配器注册（`from .sumo import SumoAdapter`、`"sumo": SumoAdapter`）未动；pinned `challenges/sumo.py` 在 `08542a7..HEAD` 无任何提交触碰 / MLX 身份 python 3.12.12 + mlx 0.32.2 + torch 2.9.1 + mujoco 3.14.0 + numpy 2.5.3（M1 Max） |
| R5-04 | 正式运行记录 | `evidence/r5_formal_run_record.json` | run_record.json（S1=1201，frozen_at 2026-12-20T00:13:26Z）与已提交原件（`de6ec9f`）**逐字节一致**（`e0271d04…`）；live mtime 晚于 frozen_at，但内容零字节变化（R3h 控制测试窗口的同内容文件系统操作，`r3h_control_runs.txt` 同 mtime、F11 只读既有记录），frozen_at 仍为权威冻结时点；CTRL/R1 配置哈希与 live 一致；基线导出身份 = ba60 export_dir canonical `47077ffa…` + 4 成员；CTRL/R1 正式导出尚不存在（零训练） |
| R5-05 | 生产初始状态 | `evidence/r5_initial_state.json` + `contracts/r5_deviation_disposition_r1_smoke.json` | 无 attempts/、无 sumo-ctrl/sumo-r1 run、无 final_task/selection_result/r5_authorization/authorization_anchor/submission_claim；本轮（start≥2026-12-20）budget ledger **两条 sumo 冒烟均披露**：`r1-smoke` 175.1s（config `raw_host.py`，TS_EVAL 开 DEV 100-131，run 目录已删、无导出，**SMOKE-01 未覆盖**、早于 23:26Z owner 签字）＋ `sumo-r1-smoke` 164.1s（config `raw_host_smoke.py`，TS 关、seeds 0-7，SMOKE-01 受权，导出保留）；同轮 `p15-finish-cont` 2722.9s 为 sprint 梯次、非 sumo；无正式臂（sumo-ctrl/sumo-r1）；12-16 历史条目已披露。**P1 正式 deviation disposition（R5-DEV-01）**：承认 r1-smoke 未获 SMOKE-01、保留 ledger 原始记录、归类为 DEV 暴露历史、确认无 checkpoint 用于正式 CTRL/R1 起点、确认无 SELECTION/FINAL 消费、不重跑不删除 |
| R5-06 | 真实资产身份 | `evidence/r5_asset_identity.json` | camper `30e379d9…`、house:hard `398d3aba…`、ba60 canonical `47077ffa…`（4 成员）全部与冻结契约一致 |
| R5-07 | Owner 授权来源 | `contracts/owner_authorization_source.json` + `evidence/r5_owner_authorization.json` + **`evidence/r5_owner_provenance/`（原始记录）+ `scripts/r5_owner_provenance_verify.py`** | **原始来源载荷（P0 证据闭包）**：`evidence/r5_owner_provenance/01_ask_message_record.jsonl`（ask 记录 `1efd749d`，含 925 字符原表单 HTML）、`02_ask_event.jsonl`（`bb3fa81b`）、`03_user_answer_record.jsonl`（用户回答 `5c9e1473`，parent `bb3fa81b`，toolCallId `call_19a43353077b44dea6bc975d`）、`04_assistant_confirmation.jsonl`（`6c9d4894`）+ `ask_form.html`（1307 bytes，sha `6f1b5dce…`）+ `PROVENANCE.json`（逐条字节 sha256，transcript sha `d66ec12c…`）。**独立验证器**（不读派生 JSON）：解析原始表单 checked 默认 route=A / submit_auth=gated / seed=1201，解析原始回答 route=A / submit_auth=auto / seed=1201，确认**默认 gated → 回答 auto 的主动改选**、route/seed 未变、链路与字节哈希闭合（`evidence/r5_owner_provenance_verification.json`）。owner_auto_submit=true、候选集 {CTRL,R1}、scope `CTRL_and_R1_60min_each_then_auto_submit_if_all_gates_green`；**r5_execution_authorized=false，未预造批准** |
| R5-08 | 最终执行合同 | `contracts/r5_execution_contract.json` + `evidence/r5_execution_contract.json` | 2×60min 串行、S1=1201、MLX、1328 轮（SELECTION+对照 1008 + FINAL 320）；失败终止语义；FINAL 单次消费/禁止改选；不可逆提交条件（全部门禁 + R5 授权 + 锚点回执 + 一次性 claim） |

## 待填写回执模板（按裁决 §七：允许模板，禁止预造批准）

- `contracts/r5_authorization.template.json` → 裁决后落盘 `contracts/r5_authorization.json`
- `contracts/r5_approval_receipt.template.json` → 裁决后落盘 `contracts/r5_approval_receipt.json`
- `contracts/authorization_anchor.template.json` → 裁决后落盘 `contracts/authorization_anchor.json`
- 绑定机制（既有，T27/T32）：回执字节 sha256 重算 == 锚点条目（round=R5, authorized=true, approval_id）；r5 记录绑定 run_record/experiment/gate 合同 sha + round + 候选集；`scripts/submit_executor.py` 强制。

## 冻结参数表（与已批准方案一致，未改动）

| 参数 | 冻结值 |
|---|---|
| 实验路线 | A2_FIXED_WALL_CLOCK |
| 正式训练臂 | CTRL、R1 |
| 正式训练预算 | 各 60 分钟，串行 |
| 训练 seed | 1201 |
| 后端 | MLX |
| DEV / SELECTION / FINAL | 100–131 / 132–167 / 232–263 |
| SELECTION 与对照 | 1,008 轮 |
| FINAL 最大任务数 | 320 轮 |
| 正式评估总预算 | 1,328 轮 |
| 新增冒烟训练额度 | 0 |
| 部署 checkpoint | 入选臂 final |
| FINAL 失败后改选 | 禁止 |

## 运行环境对账说明（R5-03 关键）

`contracts/runtime_identity.json` 冻结于 2026-12-20T07:56（HEAD=`08542a7`，工作树带未提交的 seesaw 补丁）。该补丁随后被 `4d89bf0` 原样提交，因此：
- 记录的 `tracked_patch_sha256=7a931cfc…` 精确等于 `git diff 08542a7..HEAD -- <8 个 runtime 源>`；
- **读取语义更正（P2）**：`r5_freeze_verify.py` 现为「默认只读、`--write` 才落 evidence」——只读核验与证据生成分离；
- 8 个 runtime 源文件哈希全部不变（与冻结一致）；
- 后续实验提交（`de6ec9f`..`ef1adff`）不触碰这些源；
- kit 工作树的未跟踪文件（seesaw/sprint 配置等）不在 runtime 源集合内。
- **覆盖边界**：`4d89bf0` 是 `08542a7..HEAD` 唯一触碰 runtime 源的提交，但它除 8 源中的 `duel.py`/`metrics.py`/`program.py` 外，还改了集合外的 `challenges/__init__.py`（仅注册 SeesawAdapter；sumo 注册未动，`dc4893ce…`）与 `budget-ledger.jsonl`（记账，非源）。pinned 的 `challenges/sumo.py` 全程未被触碰。冻结清单绑定且仅绑定 8 个源；集合外文件如实披露。
结论：运行环境内容身份完整可复现；`git_head`/`dirty_worktree` 字段记录的是冻结时点状态。

## 包成员

R4g 全部 95 个成员（逐字节不变）+ 本 R5 修订版新增 25 个文件：首轮 16 个（R5-FREEZE.md、owner_authorization_source、r5_execution_contract、3 个待填写模板、r5_freeze_verify.py、9 个 evidence/r5_*）+ 修订版新增 9 个（contracts/r5_deviation_disposition_r1_smoke.json、evidence/r5_owner_provenance/{01,02,03,04,PROVENANCE.json,ask_form.html}、evidence/r5_owner_provenance_verification.json、scripts/r5_owner_provenance_verify.py）。MANIFEST 格式 `SUMO-HE-R5-manifest/1`（120 成员）；ZIP 121 成员（120 payload + MANIFEST.json），双向闭包 0 mismatch。
**外部依赖披露（P2）**：`scripts/r5_freeze_verify.py` 的 exit 0 是生产主机上的结果；它依赖外部绝对路径（R4g ZIP `/tmp/SUMO-HE-R4g.zip` sha `5011bc2c…`、CLI、venv python、session transcript），这些不在 R5 ZIP 内，已写入 `evidence/r5_r4g_payload_correspondence.json` 的 `external_dependencies`。R4g 原始 ZIP 未随本包再次提供。

## 追记（2026-12-22，REVISION 1 入库时复算记录）

入库前用 `scripts/r5_freeze_verify.py`（默认只读）复算一次，逐条输出原样落盘为可复算凭据：
**`evidence/r5_reverify_2026-12-22.txt`**（含命令、UTC 时间戳、全部 PASS/FAIL 行、exit code）。

实测 **53 PASS / 4 FAIL，exit 2**，逐项分布：

| 项 | PASS/总 | FAIL 条目 |
|---|---|---|
| R5-01 | 9/9 | — |
| R5-02 | 8/8 | — |
| R5-03 | 8/9 | frozen tracked patch reproduces as diff(freeze_head..HEAD) 哈希不匹配 |
| R5-04 | 3/4 | no formal CTRL/R1 export exists yet |
| R5-05 | 9/11 | no consumed attempt/claim/selection artifacts；no formal sumo-ctrl/sumo-r1 run dirs |
| R5-06 | 3/3 | — |
| R5-07 | 10/10 | — |
| R5-08 | 3/3 | — |

四条 FAIL 均为**时点性断言的预期漂移**，非冻结内容损坏：R5-03 的 FAIL 按构造随 HEAD 前进失效
（R5 冻结后 R6 各 commit 使 `diff(freeze_head..HEAD)` 增长），而冻结内容本身完好——R5-01 payload
逐字节一致、R4g manifest 哈希全 match、R5-03 runtime sources 哈希 match frozen 全部 PASS；
R5-04/05 三条「尚无正式导出/attempt/run 目录」写于 R5 时点，R6 已产生 exports/（含 v13 提交源
CTRL.final）、panel_runs/、attempts/，缺席前提不再成立。
（初版追记曾写「R5-01..03 全 PASS」，与落盘实测不符，已按输出修正——2026-12-22 advisory。）
