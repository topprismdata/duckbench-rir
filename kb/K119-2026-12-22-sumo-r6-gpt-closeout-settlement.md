# K119 · sumo R6 GPT 收口结算（SUMO-R6-CLOSE-1，2026-12-22）

> SOP v2 §1 收口讨论产物。裁决原文逐字落盘：
> `duck-rl/docs/sumo-r6-closeout-gpt-verdict-v1-2026-12-22.raw.txt`（sha256 `4b60218b33cf776b…`）
> + 整理 md `…verdict-v1-2026-12-22.md`（sha256 `6e8e35dd95d998d6…`）；咨询包
> `sumo-r6-closeout-gpt-consult-packet-v1-2026-12-22.md`（sha256 `ec7d47a194d662a0…`，按发送字节冻结，后文更正以本篇 errata 为准）。
> 会话 chatgpt.com/c/6b2a3adb-004c-83e8-ac38-ed089657d436（gpt-6-2）；我方 R2 回执已投递同会话。
> 证据级 **CROSS_MODEL_CHALLENGED**；归档冻结 REPORTED_FROZEN；独立审计 **PENDING**——三态分列不互写。

## 0. 裁决摘要

**CLOSED_WITH_OPEN_HYPOTHESES**：R6 执行 CLOSED、不 RETAKE；ba60-sense 维持 FAIL（0/3 条件）；
fresh 池不追加（仲裁屏 NOT_AUTHORIZED，1148+ 保护）；v13 `daf6gtwlixh1` RETAIN_INCUMBENT；
ba60-sense 权重阴性归档；新训练/新屏/fresh 消费/官方提交全部 NOT_AUTHORIZED。
推荐终态：实验执行 CLOSED / 科学机制 OPEN_HYPOTHESES_RETAINED / 治理闭环 PENDING_REGISTRATION_AND_ERRATA（本轮 T4 执行）/ 独立审计 PENDING。

## 1. 裁决独立复算（GPT 侧，采纳进档案）

- 积分复算：camper ba60 0.750000 → sense 0.679688（**−0.0703125**）；hard 0.890625 → 0.859375（**−0.0312500**）。
- **hard 精确越界 = 0.00125**（非 0.0012）；最小可达积分差格点 q=0.5/64=0.0078125，越界=0.16q，
  **−0.03 非可达观测值**，最近可通过格点 −0.0234375 → 登记 `PROTOCOL_NOTE: DISCRETE_SCORE_THRESHOLD`
  （方法论附注，不改判）。反事实豁免 hard 后 camper 仍两项独立失败——hard 非停机决定条件。
- **Q2 同意维持 FAIL**，并修正我方引用：SOP §7.1「均值方向为正不得改判」与本轮 camper 方向为负不完全对应，
  最直接依据是冻结三条件合取规则本身（采纳）。

## 2. p_delta_gt_0 统计语义声明（归档身份）

来源 `screen_r6_promote.py::paired_bootstrap`：**seed 级配对 bootstrap**，n=10000，rng 显式固定 20261221；
CI95=2.5/97.5 百分位；`p_delta_gt_0`=重采样中 Δ>0 的比例。**是 bootstrap 尾概率，不是经典显著性检验 p 值，
也不是贝叶斯后验**。字段名与估计方法随本节归档保留。

## 3. 结论收窄（R6-C03/C04 采纳）与身份说明（R6-C05）

- 「微调层已无正效应候选」→「在 R6 已登记候选集合、对手面板、预算与冻结准入规则下，无候选获晋级资格」；
  push-release 弱正向读数与未测交互保留，关闭是资源配置决策非数学否证。
- holdout →「所报有限 holdout（seeds 200-201）上的离线预测改善」，不作跨分布泛化证明；
  补充声明：外部 holdout 由本轮新增 QC 工具事后构建、未参与参数/外推规则选择（QC 证据，非开发集）。
  0.07m/0.03m 记 `NOISE_MARGIN_MISMATCH: PLAUSIBLE_NOT_IDENTIFIED`（跨量纲比较，不作失败机理）。
- **ba60 与 v13 为不同权重身份**：ba60 = `duck-rl/submissions/sumo-ba60/program.json` + 权重 mv_3e3da6044667
  （K76 主体、R6 内部参照）；v13 = CTRL.final 权重 mv_9270b2009a3b（K104 §pins）、线上 entry daf6gtwlixh1。
  策略等价性 NOT_ESTABLISHED。本屏结论范围严格限定「ba60-sense 未过相对 ba60 的准入门」，不外推线上 v13。

## 4. 路线计数勘误（R6-C01）与 K117 errata（R6-C07）

- **K117 §4「K108-K113 五个」为计数笔误，实为六个**（K108/109/110/111/112/113 文件均在案）。
  K117 字节不改，以本节为准（append-only errata，SOP §7.5）。
- 包文「六路线」系摘要分组少计。权威名册（route_family_id，随本节冻结）：

| route_family_id | 条目 | 类别 | 终态 |
|---|---|---|---|
| sumo-r6-infra-scoring-erratum | K110 评分勘误+修正屏 | 基建勘误 | CLOSED(纠正性) |
| sumo-r6-goalclause-variants | 程序层 20+ 变体族（K111 goal-clause 屏） | 研究 | CLOSED |
| sumo-r6-rawfix | K113 rawfix | 研究 | CLOSED |
| sumo-r6-eg1 | eg1 | 研究 | CLOSED |
| sumo-r6-league1 | league1 | 研究 | CLOSED |
| sumo-r6-bc1 | bc1 | 研究 | CLOSED |
| sumo-r6-push-release | push-release（P=0.938 差线） | 研究 | CLOSED |
| sumo-r6-ba60sense | ba60-sense 绑定 | 研究 | CLOSED(FAIL 屏) |

（基建 1 + 研究 7；与 K117 §1 条目清单一一对应。）

## 5. 未解释残余与开放假设（Q3：UNRESOLVED，仅既有产物可核查）

离线预测改善→在线积分无单调蕴含；五竞争解释全部 OPEN：H1 训练/对战状态分布移位、H2 平均 MAE 改善但
关键状态误差恶化、H3 新感知致原策略动作失配、H4 噪声放大致闭环抖动、H5 面板负向部分抽样波动。
无对应数据即 UNKNOWN，不为补分析而重跑。push-release×sense 联合 = `UNTESTED_INTERACTION`
（重开需可证伪交互机制，拼接失败模块不构成新假设）。

## 6. SOP 扩展条款（Q4：APPROVE_WITH_AMENDMENTS，全部冻结进本节）

**预算上限**：同一机制探索屏 ≤1；同机制失败补屏 0；临界差线追加样本禁止；改阈值复判禁止；重命名/微参重开屏禁止；
fresh seed 必须未消费；**单屏候选臂数/对手/样本量/算力预算事前冻结**；晋级后独立确认另行预注册授权；官方提交单独授权。
**窄例外**：可证明执行无效（评分实现错误/冻结载荷不符/运行不完整）→ 登记 `INVALID_RUN` 并**单独申请**重授权，执行方不得自行重跑。
**机制新颖性门（重启前必修，R6-C08）**：新机制须回答①改变旧候选哪个具体瓶颈②改变观测/动作/目标函数/训练分布/闭环哪一层③相对已关闭机制给出什么不同可证伪预测④预测不成立时的不可事后修改退出条件。
**冷却状态机**：R6 CLOSED → 守擂观察（v13 维持）→ 有效重评事件（持续且有实际意义的榜位/积分退化、赛事规则或环境改变、新可验证机制证据、用户主动要求）→ **仅允许重评不启动实验** → 新机制+新预注册+新池 → 用户明确授权 → 一次性预算探索屏（失败即关闭）。触发重评≠授权研发≠授权训练≠授权提交；窗口与退化阈值须在观察规则中事前定义（本次不擅自设数）。

## 7. 门禁层级与面板角色点名（SOP §7.8-2）

ba60sense 屏为**晋级门形（paired screen）**，基线=内部参照 ba60（非线上现役 v13，见 §3 身份说明）；
无机制门（holdout 仅离线预测层）；camper/hard 双面板 = 研究验收池一次性消费（1116-1147）；
fresh 池 1148+ = 独立确认池未触碰，予以保护。低层不传递：holdout 正向（离线）不传递为对战积分层 PASS。

## 8. 欠账与自检

- K108–K113 六节点本轮补注册（见注册脚本）；K117 勘误已由 §4 承载。
- validate 基线 20/63 先存零新增；不得写为全绿；本篇引用裁决原文 ART+sha256 ✓（SOP §6）；
  过强措辞已按 §1/§3 降级（SOP §7.8-1）✓。
