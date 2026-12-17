# 夜间自主迭代报告 — 2026-12-14（用户睡觉期间）

## 一句话结论

**今晚无法合法开新训练轮**：r7-donor 训练预算 60/60 分钟耗尽，GOV-1 禁止代理代 owner 写预算表。
已把下一轮（r8 = dg12，w_smooth=0.0）**完整预备到"落盘预算即可发射"**的状态，并冻结预注册判据。

## 1. 为什么不能训练（证据）

| 事实 | 证据 |
|---|---|
| 预算表 | `~/.local/state/duckbench-rir/graph-decisions/plan-budgets.json` = `{"plans":{"r7-donor":{"budget_minutes":60}}}` |
| 已用量 | ACT-e1fbd（30 min，VOID 但 HANDOFF\|STARTED 计入）+ ACT-7d33（30 min，PENDING_SETTLEMENT 计入）= **60/60，余 0** |
| 治理红线 | GOV-1：预算表是 owner 落盘件，代理代写 = 请求方自批 = forge，且会写进永不重写的 `registry.jsonl` 锚 |
| 授权链 | owner 落盘预算 → `decide.freeze`（绑 plan_id+hypothesis_id，写锚）→ `scripts/rl/train_gate.py` → action_store 事务内 re-check balance |

## 2. 冠军缺口与杠杆图谱（已全部查清）

- 现状：sprint 官方最佳 **2.233 s**（#4/12，DG-11R）；记录 2.17 s @quacker-yyc；**缺口 63.8 ms**。
- **DG-14 black-box ES = 死路**：150 代 4774 评估只找到 +4.25 ms，0/4774 过 10 ms 门（SEARCH_NEGATIVE_AT_BUDGET）。推理期调参无效，策略已在局部最优。
- **装配（A2R finish）= 小杠杆**：+17 ms，NOT CONFIRMED（<20 ms 门）。
- **w_smooth 剂量-反应梯 = 训练层唯一活杠杆**：0.2 → 0.1（S-N1，-0.009 s，24/32 seeds 改善）→ 0.05（dg11r，现任最佳）→ **0.0（dg12，从未训练）**。

## 3. 今晚已完成的事

1. **r8 预注册冻结**：`experiments/sprint-r8-dg12-2026-12-14/prereg.md`
   - 臂：`dg12_smooth_zero.py`（config sha `a590be1b…`），w_smooth=0.0，warm start r48（`22b448ec…`），单 run 节点。
   - 主对照 dg11r（隔离 0.05→0.0 单变量）；次参照 r48solo（0.1→0.0）。
   - 判据（先冻结后测量）：EXPLOIT ≥10 ms 且配对中位<0；EXPLORE 一段中位≤−15 ms 且 32/32 完赛；HOLD 其余，DNF 直接 HOLD；falls_per_1k 必报；机制读出 3.17→≥3.30 Hz 且步数不变。
   - 测量带 8-39；确认带 2002-2385 继续 SEALED。
2. **修正 dg12 config 过期头注释**（原写 0.1→0.05，实为 0.1→0.0；仅注释，实际值未动；该文件无哈希登记，安全）。
3. **notebook / todo 全部对齐现状**。

## 4. 醒后解锁路径（按顺序）

1. 落盘 r8 预算：在 `plan-budgets.json` 的 `plans` 里加 `"r8-dg12": {"budget_minutes": 30}`。
2. 告诉我"发射 r8"：我走 decide.freeze → train_gate → 30 min 训练 → 8-39 面板配对 → 按冻结判据出 verdict。
3. 期望管理（已写死在 prereg）：剂量梯每步 ~10 ms，dg12 单臂不指望补齐 63.8 ms；EXPLOIT 则成为新基座，HOLD 则训练层单旋钮空间关闭，下一杠杆（奖励面重设计/装配确认）需 GPT 评审收口。

## 5. 遗留待办

- **R7 settle**：ACT-7d33 仍 PENDING_SETTLEMENT，收口需绑定 EXTERNAL GPT verdict（decide.require_round_review）→ 需 ChatGPT relay 可用。今晚未动（见下条）。
- 每轮 SOP：decisions.tsv + KB + GPT 收口。
## 6. 冠军程序分析（Sprint）

| 排名 | 玩家 | head_pitch (drive) | head_pitch (finish) | 结构 | 成绩 |
|------|------|-------------------|---------------------|------|------|
| #1 | quacker-yyc | policy-driven | policy-driven | 19 nodes, 复杂条件 | 2.169s |
| #2 | bonuck | 0.72 | 0.8 | launch(0.3s) → drive → finish | 2.171s |
| #3 | **我们** | 0.6 | 0.6 | drive → finish → recover | 2.217s |

**洞察**: bonuck 用更高 head_pitch (0.72/0.8) + launch 阶段达到 2.171s，说明程序结构不是瓶颈，策略质量才是。我们的 head_pitch=0.6 可能不是最优。

## 7. r7 settle 状态更新

✅ **已完成**: ACT-7d33 已 SETTLED/FALSIFY（settle_r7.py 运行确认，digest 43aea8f3...）

原报告第 5 条"遗留待办"中的 r7 settle 已完成。

## 8. 醒后优先事项

1. **Sprint r8 发射**（最高优先）：落盘预算 → freeze_decision_r8.py → 30 min 训练 → 8-39 面板配对
2. **Wobbly-raft 优化**（次高优先）：#2，缺口 107 rating，可能有快速优化空间
3. **程序级参数扫描**：测试 head_pitch 0.65/0.7/0.75 是否有改进（无需训练）

## 9. 期望管理（写死在 prereg）

- 剂量梯每步量级 ~10 ms，r8 单臂**不指望**一步补齐 48 ms
- EXPLOIT → dg12 成为新基座，下一轮转向装配确认或奖励面新项
- HOLD → 训练层单旋钮空间关闭，冠军路径重估（换奖励面/换机构假设）
