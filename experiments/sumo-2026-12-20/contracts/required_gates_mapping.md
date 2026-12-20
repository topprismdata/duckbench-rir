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
