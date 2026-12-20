# PLAN-r2b（2026-12-20）— R2 裁决七条件（R2-01..R2-07）定点闭合

送审标记: **DUCKBENCH-SUMO-HE-R2b**（仍属第 2 轮，不消耗第 3 轮额度）。
上一轮裁决: NEEDS_REVISION / 文档门 NOT_PASSED / 方向 APPROVED / 路线 A APPROVED_IN_PRINCIPLE / 训练与提交 NOT_AUTHORIZED。
改动只落在定点文件，不扩张实验规模：`contracts/seed_registry.json`（重写）、`contracts/seed_exposure_roster.json`（新增）、`scripts/check_seed_registry.py`（重写，实跑 exit 0）、`contracts/gate_contract.json`（重写）、`scripts/score_panel.py`（重写）、`scripts/test_score_panel.py`（27 控制全过）、`scripts/diag_delta_d.py`（重写，真实 run 自配对验证 EVALUABLE/median 0）、`contracts/experiment_contract.json`（定点改）。

## R2-01 历史 seed 暴露 — CLOSED

承认反例成立：R1 版 registry 把 40-71 列入历史暴露（引 campaign notebook 纪律行）却同时声明 64-99 零暴露——[40,71]∩[64,99]=[64,71]，自相矛盾。评审建议区间被**原样采纳**：

| 集合 | seed | 数量 | 用途 |
|---|---|---|---|
| EXCLUDED | 8-71 | 64 | sumo 历史暴露并集 ∪ 跨挑战披露留出（保守，不做事后归属辩护） |
| DEV | 100-131 | 32 | in-loop TS + G6 诊断（自身声明暴露） |
| SELECTION | 132-167 | 36 | G1-G5 / 选臂 / CTRL-R1 研究裁决 |
| FINAL | 232-263 | 32 | 一次性 G-F |

- 历史暴露集合来自 `contracts/seed_exposure_roster.json`（逐条引文：8-31/40-63/8-63 出自 sumo-2026-12-14 RESULTS 与 K76/K77；100-115/100-131 出自 sumo-2026-12-16 RESULTS 与 board_aligned.py；40-71 出自 campaign notebook 纪律行，归属未证但保守计入；200-223 登记为 gpu-rush 专用并注明跨挑战归属——**单一出处原则**，registry 内不再有两处矛盾表述）。
- 检查器从 roster 并集做交集校验（不再用手工 EXCLUDED 反向证明），当前输出：`ok: DEV 32, SELECTION 36, FINAL 32; EXCLUDED covers 96 conservative-exposed seeds; all pools disjoint from roster unions`（exit 0）。DEV 与 roster 交集按"声明暴露"处理，不视为错误。
- CLI 高索引支持实证：`simulate sumo … --seeds 7000-7001`（池外）实跑 4 轮成功（2026-12-20），种子为挑战内 episode-stream 索引无上界。
- FINAL 消费状态机：UNOPENED→LOCKED（候选+基线哈希+冻结任务清单落盘 contracts/final_task.json）→RUNNING（首次调用即登记）→PASS/FAIL/INVALID 三终态；中断只允许续跑**同一冻结清单内未完成的 seed×side**；重算已有效结果/换臂/换 ckpt/改阈值 → INVALID，本轮不得提交。

## R2-02 路线 A 四混淆源 — CLOSED（按评审给定路径）

1. **同 seed 声明降格**：合同原句删除。新表述："same seed ⇒ 相同初始化抽样；不保证实际抽样序列相同（两宿主对共享 PRNG 流的消耗速率可能不同）"。更强配对声明需 R3 流追踪证据，本轮不做。
2. **预算对象**：选 **A2**（等墙钟）。估计对象 = 固定 60 min 预算下两个完整宿主训练配方的差异（含 sps 差异），不声称纯宿主能力差异。两臂实际 steps 从 summary.json 报告；不加预算抹平；如 kit 支持固定步数 checkpoint 可预注册等步数诊断，禁止事后选步。
3. **CTRL vs ba60**：删除"seed 方差估计/幸运种子"全部表述。新表述：仅观察历史基线在本轮复训条件下的表现偏移（n=1，不做总体推断）。
4. **后端冻结**：两臂 MLX。任一臂发生 MLX→rsl_rl 回退 ⇒ 该臂标记 `INVALID_BACKEND_DRIFT`，剔除出 CTRL-R1 配对与部署准入；不自动补预算；重启/重训需另行批准。
5. **S1 时序**：整数 S1 由 launch.sh 在**两个训练进程第一次启动之前**写入 run_record.json（含配置哈希），不再是"首次 checkpoint 前"。

## R2-03 研究裁决与部署准入分离 — CLOSED

采纳评审冻结判据，落为 `gate_contract.G_research_CTRL_vs_R1`：

- **研究裁决**（CTRL vs R1，final ckpt，共享 camper/hard SELECTION 面板按 seed×side 配对，零额外面板）：
  - NON_INFERIOR：R1 camper hp≥CTRL 且 hard hp≥CTRL；两面板 falls/round 不升；两面板 timeout 负占比不升；
  - IMPROVED = NON_INFERIOR 且预注册主指标（camper hp）严格更高；
  - 否则 MIXED_OR_DEGRADED（逐指标披露），不得表述为机制有效。
  - 边界：有限面板工程比较，非统计非劣效证明。
- **部署准入**：各臂独立过 G1-G5（vs ba60）+ G-F；两臂同绿**不**蕴含 R1≥CTRL（评审反例已纳入合同 `research_vs_deployment.independence`）。
- **登记规则**：若最终部署臂为 CTRL，本轮记录"walk-stand 复训在当前 kit 条件下的收益"，**不得**记为 H-E raw 路线成功。

## R2-04 G5 与 Δd 解耦 — CLOSED

- 合同自相矛盾已消除：`paired_deltad_diagnostic.status = PURE DIAGNOSTIC`；G5 的"Δd 替代放行"条款**删除**。
- G5 冻结算法 = 评审 pseudocode 原样（损失检查在子集检查**之前**——因此评审 6.2 表中 12/0 与 12/8 两个案例在我的实现下是 FAIL，比 INCONCLUSIVE 更严格；六案例表 + 算法序全部进入控制测试 c6a-c6i，实跑通过）。
- 任一面板 G5 = INCONCLUSIVE/INVALID ⇒ 该臂不满足全绿，**无任何诊断可救**。已声明的预注册代价：以提前获胜大幅减少自身 timeout 轮数的候选本轮无法通过 G5。
- Δd 唯一化：主统计量 = 逐配对差 (dd_cand−dd_base) 的中位数；边际分位数降为补充；配对 <10 或轨迹缺失/一致性失败 ⇒ `NOT_EVALUABLE`；终局帧 dur 与 end.t 一致性检查、跨 3 cm band 双向计数；diag_delta_d.py 已按此重写并在真实 run 自配对验证（EVALUABLE，median 0.0，19 对，无异常）。

## R2-05 G-F 合同 — CLOSED（选评审建议表 A）

`gate_contract.G_final.hard_criteria` 冻结为：camper hp≥基线 / hard hp≥基线 / **h2h hp≥64（64 轮面板满分 128 hp 的 0.50）** / falls 两面板各自≤基线 / timeout 两面板各自执行冻结 G5（基线=ba60）/ red_zone 两面板各自≤基线 / 输入完整性（seed×side 全且唯一，缺失→INVALID）/ INCONCLUSIVE 或 INVALID 不提交。评审给出的"重复 SELECTION 工程门槛"替代方案（100/108/71 hp）**已比较并拒绝**，选择在训练前冻结。

## R2-06 计分合同 — CLOSED

- `hp/(2×seeds)` 错误公式**删除**；唯一分母公式 = `hp/(2×rounds) = hp/(4×seeds)`（72 轮面板：144 分母）。
- 强制不变量进入 parser：`rounds==2×seed_count`、`hp==2w+d`、`w+l+d+inv==rounds`、`0≤hp≤2×rounds`（测试 c7/c7b）。
- 官方 invalid（判负 0 hp，计入 rounds，单独桶）与解析异常（未知 end.reason、缺字段、轮数错、schema 错）分离：后者整面板 INVALID，绝不静默记 0（测试 c8/c8b）。

## R2-07 原始数据闭合 — CLOSED

- 差异定位完成：评审复算差额（场胜 +1、丢轮 +1、timeout 负 +1）**精确对应被 R1 手工表漏排的 scrooge 一行**（m_ca99o83elz，2026-12-19，W 5–1，1 个 timeout 负轮，对手摔 3 次）。程序化复算确认 R1 §1.2 表只有 8 行（11-31-7/49 场），而脚本闭合 rated_summary.json 为 50 场/300 轮/12-31-7，五项 checks 全 true。
- 两个事实分开陈述：**原始数据无缺场**（50 个唯一 match id、300 轮复合键唯一、逐场 points 与逐轮积分 assert 零差异）；**R1 手工表未完整展示数据**（转写时漏掉 scrooge 行——这正是"禁止手工拼接"整改的动机案例）。自本轮起 PLAN 文件内的对手表一律引用 `rated_summary.json` 的 per_opponent 键（本轮 brief 附其全文）。

## 十.1 / 十.2 采纳

- 面板预算改 1328 轮（删 ba60 self-play 门禁输入；可留一次作引擎对称 QA 日志）。墙钟估计 33.5-53.5 min，45-70 min 保守余量保留。
- R3 与"R5 前无训练"的冲突按评审推荐解决：**R3 优先复用既有工件**（20261216 追迹 run、评分器、Δd 脚本、导出绑定核对）不产生新训练；如需 raw 导出格式核验的 1 min 有梯度冒烟，**在此正式申请受限冒烟授权**：label `sumo-r1-smoke`、--minutes 1、seeds 仅 0-7、checkpoint 永不复用为正式起点、不接触 SELECTION/FINAL。裁决权在评审/owner，未批不跑。

## camper 表述修正（十.1 同类）

K12 已限定的表述再修一处："同批 ba60 配对消除其系统偏差" → "**控制相同测试对手下的比较条件**；配对不能消除代理对真实对手的代表性偏差"。

## 送审轮次表

| 轮 | 重点 | 状态 |
|---|---|---|
| R2b | 本文件：七条件定点闭合 | 送审中 |
| R3 | 实现：配置 diff、导出重载核对（复用既有工件 + 受限冒烟申请）、评分器/Δd 实跑记录 | 待 R2b 通过 |
| R4 | 对抗性反例与可复现性 | 待 R3 |
| R5 | 预注册冻结与执行授权 | 待 R4 |
