# K56: sprint E09 起步时序干预 screen → NO_SIGNAL_IN_GRID — 干预先杀死步态，故「无信号」而非「首米杠杆被否证」

- **日期**: 2026-12-10
- **campaign_id**: `e09-launch-timing-2026-12-10` · **experiment_id**: `e09-launch-timing-screen-v1`
- **背景**: K55 把 Sprint 战役从「PPO 超参扫描」转向「E09 — Launch Dynamics & Stable Operating Point」，
  并把主 lever 定为起步区（首米占时间赤字 86%）。本条记录该转向下**第一个零训练诊断 campaign**
  的终态：冻结的单腿动作相位偏移网格**没有产生任何可用信号**。
- **关联**: K55（方向转向与主 lever）、K53（分层冻结门禁）、
  冻结 spec `duck-rl/docs/specs/2026-12-10-e09-sprint-launch-design.md`（P0–P7、line 18 DNF 口径、
  line 66–78 判决原因码、line 78 零方差、line 82 复核冻结状态机）、评审裁决
  `duck-rl/docs/E09-launch-timing-gpt-review-verdict-v1-2026-12-10.md`（89/100，REVISE → CONDITIONAL GO）、
  收口文书 `duck-rl/docs/E09-launch-timing-closeout-v1-2026-12-10.md`、证据包
  `duck-rl/kb/evidence/e09-launch-timing-2026-12-10/`

## 1. 终态与阶段账

- screen 阶段裁决 **`NO_SIGNAL_IN_GRID`**（spec line 71 的判决原因码：*8 个开发调度有效完成，但无一满足筛选条件*）。
  流程停在 **`SCREEN_COMPLETED`**：P5 FREEZE 未到达 ⇒ 无冻结记录 ⇒ **复核池 16–39 未消费**、
  P6 CONFIRM 未运行 ⇒ spec line 82 的三个复核终态（`LOCAL_SIGNAL` / `CONFIRM_FAIL` / `UNRESOLVED`）
  **一个都没有产生**；**无权重提交**。
- episode 账：历史三臂重放 24 + 网格 64 = **88 / 136 硬上限**；新增训练步数 **0**。

## 2. 实测（证据包，可零 episode 复算）

- **8/8 调度的每个 seed 都跌倒**（64/64 调度 seed 跌倒），**0/8** 调度有任一 seed 完赛。
- 跌倒发生在 **0.18–0.86 s**；首个 1 m 边界从未越过（首米读数未定义 ⇒ 首米门与尾段门 **fail-closed**）。
- 干预有效性 L1+L2 对**每个** seed 成立（`scheduled_ticks>0`、`applied_target_changed_ticks>0`、
  `off_target_changed_ticks=0`、`post_release_filter_changed_ticks=0`）⇒ 结论**不是 no-op 造成的**。
- 失败的门：8/8 调度均为 `first_meter` + `tail` + `total`；`degenerate_gates` 全空（无退化区间被宣称高置信）。
- 历史三臂逐 seed 对账 vs 认证 M0：**24/24 bit-exact**。

## 3. 机制裁决（解释层，非实测）

冲刺步态对**单腿 20–40 ms 动作相位偏移**零容差：干预在 0.18–0.86 s 内即把鸭子打倒，
**在任何可测的速度差出现之前**就已致命 ⇒ 本网格给出的是**无信号**，不是「时序干预无效」的负结果。
混淆项：左右腿身份、延迟档 {1,2} tick、作用窗 {10,20} tick 三者绑在同一次 screen 内，未正交分解。

## 4. 未被检验（不得当作已否证）

**首米杠杆仍然开放**（K55 §1：86% 赤字在第一个 1 米）。本 screen 只检验了「时序偏移」这一个干预族，
而它先被机制杀死 ⇒ **本次结果不构成对首米杠杆的否证**。检验它需新的 spec 版本 + 新预算 + 重新评审。

## 5. 证据登记（产物 / 生成器 / 复现证明 三件套）

| 产物 | 生成器 | 复现证明 |
|---|---|---|
| `screen_evidence_v2_scored.json`（DNF 惩罚后门值，权威） | `tools/e09_rescore_evidence.py --emit` | `reproof.json`：`byte_identical = true`，**0 episode** |
| `baseline_reconciliation.json`（24/24 对账） | `tools/e09_baseline_reconciliation.py` | `--check` 逐字节复算，**0 episode** |
| `closeout.json`（收口事实） | `tools/e09_closeout_pack.py` | `--check` 逐字节复算，**0 episode** |
| `screen_evidence.json`（原始 per-seed 记录） | `tools/e09_launch_timing.py --mode screen` | **不可重跑**（会再消费 88 episode，超 136 上限） |

`MANIFEST.sha256` 覆盖包内**其余 10 个文件**（清单不列自身）；包内共 **11 个文件**，
双向自校验由 `tools/e09_closeout_selfcheck.py` 执行。
`screen_evidence.json` 的**原始** `diffs_ms.total` 是未惩罚差值（跌倒使 episode 提前结束 ⇒ 总时偏小），
权威门值以 v2 为准。

## 6. 判据口径修正（外部评审 advisory，已修）

跌倒使 episode 提前结束 ⇒ 记录总时偏小 ⇒ total 门把一次跌倒读成大幅改善。本包数据上的对比：
修正前 8/8 调度 total 门读 **−1700.0 … −2132.5 ms 且 PASS**，修正后读 **+27675.0 ms 且 FAIL**。
screen 路径另有两道硬判据（`all_finish`、`zero_pre_finish_falls`）挡在门之前 ⇒ **本次终态未变**；
但 confirm 路径的 total 门**确实暴露**（对照侧若 DNF 会放大差值）。修法见 commit `fbdd161`。

## 7. 结论

1. E09 时序干预网格**关闭**：该路线排除（`EXC:e09:launch-timing:timing-grid`）。
2. 「单腿相位偏移」被 64/64 seed 的跌倒**证伪**（`CEX:e09:launch-timing:phase-shift-lethal`）：
   步态对该干预零容差，且干预**先于**测量生效。
3. 首米杠杆**未证伪**，保持开放（`HYP:e09:launch-timing:first-meter-lever` 状态 OPEN）。
4. 本次**未提交新权重**，Sprint 榜位不变（官方回执 2.2938 s、第 4，见 `kb/PLAN.md` 的 Sprint 行；
   `AGENTS.md` 顶部的「Sprint #5/14」是过期快照，以回执为准）。

## 8. 失效条件

1. 网格重开需**新 spec 版本 + 新 episode 预算 + 重新评审**；重开条件 = 一个*不会先杀死步态*的干预。
2. 若 spec line 18 的 DNF 口径被改写，门值须由 `tools/e09_rescore_evidence.py` 从原始记录零 episode 重算。
3. 若将来某次 screen 把 per-seed 跌倒事件（x/距离/直立计数）写入证据，§3 的「零容差」解释可被重新检验；
   在此之前 §3 只是解释。
4. 证据包任何字节被改动 ⇒ `MANIFEST.sha256` 失效，须重建并重跑 `tools/e09_closeout_selfcheck.py`。
5. 溯源缺口（已知）：64 个调度 seed 的跌倒几何与直立计数**未归档**，任何文书不得当作已归档实测引用。
6. JSON 非有限值有两套表示：**派生件**（v2 / closeout / 对账 / reproof / verdict）写 `null`，
   严格解析器可读；**生产者原样产物**（`screen_evidence.json` 与 `golden/*_m0.json`）保留裸 `NaN`
   （逐字节未改，因为 136 episode 上限内无法重新生成，改写即销毁唯一原样副本）。
