# R66 A1 形补完剂量 — 预注册结果（2026-12-14，诚实判 FAIL）

冻结决策 DEC:graph:42d41d7d43678072 · 假设 HYP:wobbly:a1-dose-completion
单变量：程序 r63 形 → A1 形（seek wz 0.05），从 r63 last.pt（mv_bfbd81dde303 @6,504,448 步）续训补完 40 min 剂量。

## 执行有效性
- 停止原因：`stopped: minutes`（计划到期，非 SIGTERM）→ 有效（对照 r63 950s / r64 353s 截断）
- 步数：14,909,440（新增 ~8.4M），sps 中位 6297，budget 计 2685 s
- 导出：`duck-rl/submissions/r66_wb_a1prog`；曲线首 ckpt 0.672 → 最佳 0.844 pts（10:54，占全程 27%），后 2/3 无改进

## 冻结判据（DEC 原文核对，unseen seeds 8–31，48 轮）
- expected_observation: "unseen 8-31 vs r35 **> 31/48** paired, hard **>= 47/48**"
- disconfirming_condition: "**below 31/48** AND **below 47/48** => FALSIFY; sigterm again => INVALID"

| 判据 | 门槛（单位=match_points） | 实测 | 判定 |
|---|---|---|---|
| vs r35 头对头 | >31/48 | **25.5 pts**（25W 22L 1D×0.5；胜率 52%） | **未达**（25.5 < 31） |
| vs house:hard | ≥47/48 | **48 pts**（48–0） | 达 |
| 有效性 | 非 SIGTERM | minutes | PASS |

（单位更正 12:1xZ：门槛 "31/48" 是 match_points 口径（DEC metric=match_points, baseline=31）；评估输出 "25½–9½" 即 25.5 分。r63 恰 0 平所以胜数=分数，不可外推。）

## 判读（更正 12:0xZ，判据按 DEC 原文核对后）
- expected 是合取、r66 不满足 → 假设**未获支持**（not confirmed）
- disconfirming 也是合取：r66 vs r35 低于 31 但 hard 守住 48/48，**不落入字面 FALSIFY 区** → 结论记 **negative / not-confirmed**，不写 FALSIFIED
- **更强的事实**：A1 程序的零训练在榜变体已读 31/48 vs r35——r66 训练后 25/48 **低于 A1 程序自身已登记读数**；补完剂量把组件拉离了目标

## 对照（同面板；更正归属措辞）
- 活体对照（r63 权重×r63 形，prereg 指定的 control）：**18 pts**（18W 30L 0D）/48（0.375）→ r66（A1 形+补完剂量）：**25.5 pts**（25W 22L 1D）/48（0.531）
- 该 +7.5 pts 差值是**组合变化**（形状+剂量）相对对照的差值，prereg 本即测组合；**不拆分单因子归因**（无同形状只补剂量的对照臂）

## 处置
- 不提交 ladder（expected 未满足）；A1（entry er10ycl5woty）继续在榜打 rated
- 评估产物：r66-vs-r35-8-31.txt / r66-vs-hard-8-31.txt（--brief 全文）；结算被 review_required 拒（需外部判决实体，dot 暂停中）→ PENDING_SETTLEMENT 待恢复
- 阻塞范围：同 task_id 的下一个 wobbly 训练臂被 preflight 拒；sprint/gpu-rush（不同 task）与 A1 ladder 对局不受影响
- 评估器：duckbench simulate wobbly-raft --opponent <file|house:hard> --seeds 8-31（与 r63 评估同一命令形态）

## 结算状态（追记 11:5xZ）
settle.py 首次提交被 REFUSED（review_required）：SOP 硬性要求登记 origin=EXTERNAL、绑定本 action、字节一致的 GPT 判决实体后方可结算。
操作员已暂停全部 dot/GPT 调用 → 结算保持 PENDING_SETTLEMENT（幂等，恢复后凭判决登记重试即闭合）。不上榜决定不受影响（门判据已 FAIL）。
