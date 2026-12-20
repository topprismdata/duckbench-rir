# REQUIRED_GATES 与冻结合同的逐项对应（R3c 版：两套名册，不再混写）

## 名册一：SELECTION 准入（final_task_guard.REQUIRED_GATES，12 项）

全部来自 gate_contract G1-G5 的 SELECTION 门（8-63 禁用、池 132-167、72 轮/面板）；由 score_panel.gate_verdicts 生成，arm_admission.ckpt_green 聚合。G_research / G6 / Δd **不在名册**（结构上无法进入：它们不产出 pass_ 字段）。

| 名册项 | 冻结来源 | 生成点 |
|---|---|---|
| camper.fixed_bar | G1 ≥113 hp（0.78472） | gate_verdicts('camper') |
| camper.non_degradation_pts | G1 AND ba60 同批 hp | 同上 |
| camper.non_degradation_falls | G4（camper 桶） | 同上 |
| camper.G5 | G5_timeout 冻结算法（camper） | g5(cand, base) |
| camper.parse_integrity | R1-07/R2-06 枚举+一致性（含 provisional 标志） | score_run/gate_verdicts |
| hard.* 五项 | G2 ≥121 hp（0.84028）+ 同上四项（hard 面） | 同上 |
| h2h.fixed_bar | G3 ≥80 hp（0.55556，工程准入） | gate_verdicts('h2h') |
| h2h.parse_integrity | 同 parse 契约 | 同上 |

## 名册二：FINAL 部署（arm_admission.gf_verdicts，12 行）

来自 gate_contract.G_final 表 A（池 232-263、64 轮/面板、与 ba60 配对）——**不复用 SELECTION 固定阈值**（113/121/80 hp 明确不搬）：

| FINAL 行 | 判据 |
|---|---|
| G_F_input_integrity | camper/hard 两面 rounds 与基线完全配对（缺失→整体 False） |
| G_F.camper.hp_noninferior | cand hp ≥ ba60 配对 hp |
| G_F.camper.falls_noninferior | falls/round ≤ ba60 |
| G_F.camper.red_zone_noninferior | red_zone 负轮 ≤ ba60（**R3c 显式补上**） |
| G_F.camper.G5_timeout | 冻结 G5 算法（base=ba60 配对） |
| G_F.hard.*（同上四行） | 同上（hard 面） |
| G_F.h2h_hp_min | h2h hp ≥ 64（128 hp 满分的 0.50） |

gf_green(rows) = 全部 pass_ 且无 provisional/inconclusive；submit_allowed 只消费 gf_green（FINAL）+ REQUIRED_GATES（SELECTION）两组结果。

## R4-01 附录（2026-12-20）：正式阶段的记录路径锁定

launch.sh 在 stage-ctrl/stage-r1 上拒绝任何 SUMO_RUN_RECORD 覆盖（路径必须 = run_record.json，
P1-R4-01 的重复发射绕过已封死）；只有 --dry-run 允许 preview 重定向。实跑证据：
dry-run 正常（override 生效于 preview）；stage-ctrl 带 override → exit 2。

## R4b 附录（2026-12-20）：三组整改机制（A/B/C）

- **A（P1-R4-02/03）**：`scripts/attempt_claim.py` 每臂一次性消费：UNUSED→CLAIMED→LAUNCHED→TERMINAL。
  CLAIMED = `attempts/<arm>.json` 的 O_EXCL 原子创建，绑定 run_record 全量 sha256、arm、seed、config sha、attempt_id、label；
  CLAIMED 之后任何失败/崩溃/status 缺失/删除均不回退 UNUSED。launch.sh 在 `uv` 之前 claim、发射后 mark-launched（记录 pid/train.pid）、
  stage-r1 中 `verify-terminal` 把 status.started_at ≥ claimed_at + pid 绑定到本次 attempt，并登记 status/summary 全量 sha256
  （重验证时其中任一变化即拒）。`wait_terminal` 对 status 缺失（3 次轮询后报 missing）和 stale-running（pid 已死）快速返回，不再挂满预算。
- **B（P1-R4-04/05/06）**：`scripts/final_task_guard.py` 统一任务状态机 + 事务：
  每次状态更新 flock 排他 + 读旧状态校验 + 同目录 tmp + fsync + os.replace（无直接覆写；并发完成不丢更新；截断/非对象文件干净拒绝）。
  `complete-entry` 要求 `--key` ∈ 冻结 320 键（规范形 panel|role|opponent|seed:side）且 `--result` 指向真实终局记录（含该 key），
  登记 result 全量 sha256（result_files）。`terminal PASS` 仅当恰为冻结 320 键全集（唯一）+ 执行实例绑定（run_dir 存在）才允许，
  否则拒（0/319/重复/外来键均拒）。LOCK 时绑定 baseline_path + final_inputs_sha256；submit_allowed 对称重算候选+基线+全部 FINAL 输入，
  并逐 key 重算 result 文件 sha256。
- **C（P1-R4-07）**：`submit_executor.py` 的 R5 授权必须绑定（r5_bound：run_record sha256 + experiment_contract sha256 +
  gate_contract sha256 + round + approved_arm==locked arm），缺一拒绝；SELECTION 资格由 `selection_result` 独立重算
  （select_arm(arms) 导出 selected 必须 == admission.selected_arm 且该臂 eligible==True），不依赖 admission 自述；
  `selected_arm == task.arm` 强制等值。真实提交前 O_EXCL 一次性 `submission_claim.json`（绑定 export sha、final state、terminal_at、
  selection sha、r5 sha）；状态不确定（异常/回执前崩溃）→ UNKNOWN_MANUAL_VERIFY，不自动重试。
- 验收矩阵 T01-T16 全绿（evidence/r4b_t01_t16_results.json，22 例；脚本 evidence/r4b_t01_t16_battery.py.txt；全部 mock 沙箱，零真实训练/提交）。

## R4c 附录（2026-12-20）：三组整改（A/B/C 收口）

- **A 终态证据完整性（P1-R4-03）**：`attempt_claim.verify_terminal` 重验证对 status.json 与 summary.json 两者都要求 expected sha 非 None 且实际非 None 且相等（缺失 = 拒，T17）；终态登记要求 summary.json 必须存在；登记了 launch pid（status.json 实测必带 pid，见 duck_rl/status.py 与 sumo-ba120/status.json）时 status.pid 必须存在且相等（T18/T18b）。
- **B FINAL 结果身份与终态评分统一验证（P1-R4-04/05）**：新增共享入口 `validate_final_evidence(task, require_complete, recompute_gf)`，terminal PASS 与 submit_allowed 共用。
  - 冻结名册身份：final_tasks.json 的 pinned 全量 sha256（fc2db3ff…）+ 规范成员集合（panel|role|opponent|seed:side 精确 320 键）——不只数数量；
  - 结果内容身份：complete-entry 要求 --result 为真实终局记录：task_identity 侧车（panel/role/opponent/export_sha256/baseline_sha256/opponent_sha256）+ 每 episode 必须有 winner/end/reason/t/fell_count/ordinal/seed/swapped + seed:side 集合==该组冻结 64 键（空壳 64 行拒 T19；跨面板/跨角色复用拒 T22）；
  - 结果字节复核 + 闭包：completed==result_files==冻结 320 键、逐文件重算 sha（T23/T25）；
  - 执行实例：execution_instance 需 id + 存在 run_dir + export_sha 一致，且结果文件必须位于该 run_dir 内；
  - 独立重算 G-F：从 manifest.final_runs（必须 == 已登记结果文件）经 score_run/gf_verdicts/gf_green 重算，非全绿 → PASS 拒（T24）；terminal_based_on 记录 completed_unique 与 gf_green。
- **C SELECTION 与授权来源闭包（P1-R4-07）**：
  - executor 先 pop admission 自带 selection_result/selection_result_error/selection_result_sha256；从磁盘权威文件读取，缺失/损坏/非对象 → 立即拒（T20/T21，不回退自述）；
  - LOCK 时锁定选择产物身份：selection_result_path/sha256、selected_arm（= select_arm 推导结果，必须==manifest.arm）、selected_final_export_sha256、selection_scoring_inputs_sha256；submit_allowed 校验 admission 的 selection sha == LOCK 记录（LOCK 后替换拒 T26）；
  - R5 = 执行授权（approved_candidate_set，不预测 selected arm）；post-selection derived authorization：derived_selected_arm==selected_arm、derived_selected_export_sha256==export_sha、selected arm ∈ approved_candidate_set（T14/T15 语义）；
  - 授权来源证明（T27）：R5 记录须带 receipt_sha256，且 contracts/authorization_anchor.json 的 approvals 中有 round==R5 且 receipt 匹配且 authorized is True 的登记；缺锚/不匹配 → 拒（自制布尔+正确 SHA 无获批来源拒 T27/T27b）；
  - 提交前 O_EXCL submission_claim.json 一次性消费；回执删除后重复调用被 claim 拒（T28c/T16：calls=1）。
- 验收：T17–T28 全绿（evidence/r4c_t17_t28_results.json，24 例）+ T01–T04 回归 + 全套件（guard 55 例/submit_executor 9/admission_deltad 48/score_panel/feed_expressions）；全部 mock 沙箱，零真实训练/提交。
