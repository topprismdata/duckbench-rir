# K115 · Brood R1 收口：A′ 提交上线 + B′ 两轮证伪归档（2026-12-22）

> 来源：`brood-r1/pstack/submit-receipt-20261222.json`、`brood-r1/pstack/result-u8872m104rom-20261222.json`、
> `brood-r1/pstack/R5-closeout-record.md`（提交前快照）、`brood-r1/runs/r19-acquire-round1.md`、
> `brood-r1/runs/r20-prereg-combo-fallgovernance.md` + `r20_g4_b1..b4.md`、`brood-r1/ACCEPTANCE.md`。
> 边界：本节点为收口记录；无新训练、无新提交。

## 0. 结论（三句话）

1. **A′ 诚实账面提交已执行并上线**：owner 批准解除 R5 两项阻断（配额未知 → 回执实测 24 条余量；
   现役替换风险 → v3 `x6wq7yg2msam` 提交前归档 `entry-v3-archive/`）后，2026-12-22 11:28 CST 提交
   `x15_seekraid_08` → entry **`u8872m104rom`（@topprism v4）**；门表如实：G1 PASS / G2 FAIL / G3 FAIL /
   G4 FAIL（合并 71/128 = 55.47%）。max_submit_calls=1 已消费，retry_authorized=false。
2. **B′ 两轮上限用尽，无臂晋级**：r19 acquire 簇 10 单变量臂全 ≤52%（acquire 直修假设 FALSIFIED）；
   r20 组合+摔倒治理回装 4 臂（b1 50% / b2 48% / b3 64% tie-at-threshold 且 G3 FAIL / b4 22%），
   预注册晋级条件「G4 ≥60% 且 **strictly >** 基线 64%」无一满足。
3. **线上表现**：rating 1512（3 场）→ 1489（4 场）→ **1452（5 场，15:18 CST 实测）**，record 1–3–1，
   败局均为 round 1「对方先食 crumb」（vs @quacker-yyc 28.1s / @emil-lio 41.8s / @scrooge 14.2s）；
   约 1 场/小时持续进行。

## 1. 提交链（时间序）

| 时点（CST） | 事件 |
|---|---|
| 12-22 02:3x | ACCEPTANCE 冻结草案：A′/B′/C′ 三选项待签字 |
| 12-22 上午 | 用户签字 A′（原文明示 G2/G3/G4 FAIL）→ pstack 五轮栈（R1-R5 全 APPROVE_WITH_CONDITIONS） |
| 12-22 11:13 | R5 出两阻断（P1-R5-01 配额未知 / P1-R5-02 现役替换）→ BLOCKED_PENDING_OWNER，单独请示 |
| 12-22 11:2x | owner 批准 → 提交执行；`submit-receipt-20261222.json`（配额回执：remaining_today 24） |
| 12-22 11:28 | commit 7c20289 入库回执 + K114 S8 |
| 12-22 下午 | r19/r20 B′ 两轮收口（commit 85a20b4） |

## 2. B′ 判定细节

- **r19**（`runs/r19-acquire-round1.md`）：acquire 簇 10 臂（fwd010/019、blind 1s/2s、raid10/30、
  wz_neg、cap105/35、exit3）G4 全 ≤52%，其中盲区直行 34-38% 更差 → acquire 假设 FALSIFIED。
- **r20**（`runs/r20-prereg-combo-fallgovernance.md`，seeds 8-39×64 rounds vs house-hard）：
  b1_v16_raid08 32-32（50%）；b2_x15_seekcmd045 31-33（48%）；b3_x15_towvx015 41-23（64%，
  **tie at threshold**——晋级条件为 strictly greater，且其 G3 52.2s > 45.5s FAIL）；b4_noraid 14-50（22%）。
- **b4_noraid 的量化价值**：无 raid 基线仅 22% 胜率 ⇒ raid 规则净贡献 ≈ +42 pct（vs x15_seekraid_08 64%）。
- 勘误（a2 臂）：意图文字 "z=0.19" 为 vx 笔误，字节冻结不改（R5-closeout-record 披露在案）。

## 3. 账本状态

- brood-r1 全套证据 12-22 入库（commits 6507784 / 85a20b4 / 7c20289）。
- `R5-closeout-record.md` 为提交前快照（其「未提交」陈述自此过期），追加 dated 追记指向本节点。
- 线：**CLOSED（A′ 已执行，B′ 上限用尽）**。后续 brood 动作仅剩 ladder 守观（无授权动作）。

## 4. 欠账披露

- K108-K113 尚未注册 KB 实体（K107 已注册）——见 K117 §登记债；本轮 K115-K117 按实体注册。
