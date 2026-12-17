# K79 · W1 Wheel r37 链 GPT 收口（WHEELR37-1）、append-only 勘误与 G3-F 尾部损失分解（2026-12-17）

> 依据 `kb/SOP-round-close-gpt-v2-2026-12-17.md`（v1 §1 同文，`ART:SOP-round-close-gpt-2026-12-12.md`），
> W1（2026-12-12，r37_wheel_chain + 冻结门 G2 + G3 + 代码代次审计）的 GPT 收口欠账
> `DEC:wheel:r37:gpt-round-debt` 在本篇销账。
> 咨询包：`duck-rl/docs/wheel-r37-closeout-gpt-consult-packet-v1-2026-12-17.md`
> （sha256 `e7771bc7c10b67627afb39bf8c1c23a8c58ba3c0cc6613520375fdcaec40d30b`，14,141 字节；2026-12-17 同日更正：初写 9164 B 为编辑器字符计数，非文件字节）。
> GPT 裁决原文：`duck-rl/docs/wheel-r37-closeout-gpt-verdict-v1-2026-12-17.md`
> 与 `kb/external/wheel-r37-closeout-gpt-verdict-v1-2026-12-17.raw.md`
> （同字节，sha256 `9280e377f026257e8c60b4a3596f2d6c70c48b48c991dd3bce88adb442e1e637`，19678 字符，
> 标记 `WHEELR37-1`；会话 `https://chatgpt.com/c/6b23769e-b3a4-83e9-a7ba-a84512c0351e`）。
> 本篇不改写 K75 或其已登记 sha256 锚点；所有修订以本层 errata 记录。

## 1. GPT 总裁决（WHEELR37-1）：CLOSE_WITH_OPEN_HYPOTHESIS

- 总体：**CLOSE_WITH_OPEN_HYPOTHESIS**；r37 实验链 **STOP**；不批准候选晋级；不授权新训练；θ-curriculum 机制保留 **OPEN**；GPT 总结讨论欠账**具备关闭条件**。
- 分层结论：
  - 竞技表现层：预注册终点候选 ckpt-75005952 相对历史基线 bg_212 的 **G2 PASS 成立**（CONFIRM）。
  - 干预效果层：相对匹配步数 E0，S（−0.0688 并报，未达 0.084 实质门槛）与 H 池存在改善证据；**F 池方向反转（+0.2463 FAIL），未建立泛化**。
  - 机制层：G1 未执行 ⇒ θ 惩罚机制、washout 保留假设 **OPEN**，不得称「机制有效」。
- 逐门裁决：

| 门禁 | 冻结要求 | 实际 | GPT 裁决 |
|---|---|---|---|
| 训练剂量 | 步数差 ≤0.35% | 0.306% | PASS |
| G1 机制门 | 角度/速度/工作区/保留率 | 未执行 | **NOT_RUN** |
| G2 主门 | Δ̄ ≤ −84 ms 且 paired-t CI upper < 0 | −116.88 ms，上界 −32.7 ms | **PASS**（满足合同；不等于 95% 置信证明真实改善 ≥84 ms） |
| G2 第二腿 | 匹配 E0 并报 | −68.75 ms | 并报合规，未达实质门槛 |
| G3-H | Δ̄ < 0 | −359.38 ms | PASS（t-CI 含 0 / bootstrap 不含 0 并列披露） |
| G3-F | Δ̄ < 0 | +246.25 ms | **FAIL**（F 方向门；不等于「显著变差」，CI 含 0 但不得改判） |
| TS 末测 | 开发池回归检查 | 均值/尾部更差 | 不利证据 |
| 现役晋级门 | 独立晋级合同 | 未建立 | NOT_ESTABLISHED |
| 官方提交 | 需授权 | 未提交 | 合规 |

- 命题结算：历史基线 G2 增益 CONFIRM；匹配 E0 S 池增益 CONFIRM；「当前候选通过预注册泛化合同」FALSIFY（仅针对该候选/本合同，非普遍否证）；θ 机制与 washout 保留 OPEN；「TS 选择能力被否证」与「训练算法泛化」NOT_ESTABLISHED。
- 建议规范表述（裁决 §3.1 逐字要点）：在固定初始化、seed 741 和预注册 75M 预算下，θ-curriculum 连续链终点候选通过相对历史基线的 G2 研究门，并在 S/H 池相对匹配步数 E0 获得方向性改善；但在最终保留 F 池违反方向门，未满足预注册跨面板泛化合同；G1 未执行，角度/轮缘速度机制与 washout 保留假设未验证。
- 选择治理：§6.5「稳健资格门」更名为**开发池完赛资格约束（Development-panel Completion Eligibility Gate）**；它是开发阶段完赛约束，不是泛化保证，不是完整风险优化。本轮 TS 资格门冠军 ckpt-25755648 在 S 池 +0.0281 s / worst 7.96 s 是一个有价值的**选择失效实例**，但不是对 TS 池总体选择能力的否证；旧 select-best ckpt-41500672 同样未经完整 H/F 确认，不得称其更优。
- 对照有效性：**CONFIRM 对照有效性；REVISE 对照命名**。原始 E0 有效，但应称「经运行路径等价审计与行为复现验证的匹配对照（Behaviorally Equivalent Matched Control）」，不称「同代码对照」；35 个共同步数四项全等属审计快照口径（33 共同点为运行中快照口径），两者并存保留。旧「E0 无效」判断以 errata 更正。
- 残余与混杂：F 池 40/64 更快但全量均值落后——收益/损失不对称，原因 OPEN（可能来自 DNF、尾部失速、初始状态、运动模式）；DNF 敏感性为单侧诊断不得称中性；训练随机性与评估随机性未分离；课程阶段与训练时间完全耦合；H/F 面板异质性未解释。
- 最小成本动作（GPT 裁决 §5.2）：P1 用已有 64 种子做 F 池尾部损失分解（零训练/零新评估）；P2 检查现有遥测是否足够做 G1 静态证据审计，不足保持 G1=NOT_RUN；P3 知识库更正、面板生命周期登记、GPT 欠账结算。
- 重开条件：新授权 + 新预注册（更强基线匹配对照、机制门优先、独立训练重复、冻结候选选择规则、新最终确认池、明确预算与停机条件）；不建议在原 r37 链上追加训练。

## 2. 我方处置（OBS:wheel:r37:gpt-disposition）

- 接受 WHEELR37-1：**r37 链归档 STOP**；现役 wheel 策略保持 r37 链榜面（5.08 #3，本轮未动）；不新增训练/不追加预算/不提交排位；A/B 臂与 actor/PPO 保持 BLOCKED。
- 欠账 `DEC:wheel:r37:gpt-round-debt` 由 `CLM:wheel:r37:gpt-verdict` SUPERSEDES。
- P1 已执行（零训练、零新仿真，见 §4）。
- P2 已执行静态检查：运行目录只有 `log.jsonl`（逐 iter 的奖励项均值 `angle`/`theta_*` 与 `vx`）、`ts_eval.jsonl`（每种子 result/finished/mean/worst，无逐步 θ/rim_speed 轨迹）、`stats.json` 等；原始 E0 目录同为 86 行 ts_eval + log；无逐 tick θ / rim_speed / 工作区占用 / washout 前后轨迹遥测 ⇒ **不足以补做 G1 静态审计，G1 保持 NOT_RUN**（不以替代指标拼凑 PASS）。
- 未改写任何旧 ART sha256 锚点；K75 保持原字节（sha256 `a06e56af…a76e3`），勘误以本层 §3 记录。
- 面板生命周期登记见 §5；SOP 治理扩展写入 v2 `kb/SOP-round-close-gpt-v2-2026-12-17.md` §7。

## 3. append-only 勘误（GPT §4.4 整改清单 + §3.2/§3.3）

| 原表述（K75 / 相关 Claim） | 修订表述（本层生效） |
|---|---|
| 「同代码对照 / 同代码匹配步数参照」 | **行为等价匹配对照（Behaviorally Equivalent Matched Control）**——运行时字节不同（三文件），经 manifest 审计 + 历史源码逐 hunk 惰性证明 + 重建曲线复现 + 换原始 E0 参照三腿逐 seed 相同；不等同字节一致 |
| 「§6.5 稳健资格门」冠军 | **开发池完赛资格约束（Development-panel Completion Eligibility Gate）冠军**；不是稳健/泛化保证 |
| TS 池选出的冠军在门池反向 ⇒ TS 池选择能力被否证（若被这样读） | 本轮出现一次**开发池选择优势未复现实例**；TS 池总体选择能力 NOT_ESTABLISHED；旧 select-best 未经完整 H/F 确认，不称更优 |
| 「F 池不泛化」 | **未通过本轮预注册 F 池泛化合同**（方向门 FAIL）；不等于证明策略显著变差或总体效应必为负 |
| 「剔除 DNF 后仍更差是稳健性证据」 | **单侧剔除参照 DNF** 后均值进一步恶化（+0.3813 s）是诊断，不是 DNF 中性分析（保留候选自身 2 个 DNF） |
| 「G2 PASS 证明训练方法有效」/「θ-curriculum 机制有效」 | 仅「预注册终点相对历史基线通过 G2 研究门」；机制（G1）未验证，θ-curriculum OPEN |
| 「N=35 共同步数复现」与 audit JSON 33 不一致 | 两个快照口径并存：审计 JSON 输入为运行中快照（94 行 / 33 共同点，全等）；今日归档完整重建曲线 99 行（`r37_wheel_theta/evidence/ts-curve/e0_rebuild_complete_ts_eval.jsonl`，sha256 `6f8ac362…7c6`）与原始 E0 86 行有 **35** 共同步数，35/35 全等 |
| 已发出咨询包 §1.3 注「paired_stats.json 只重算六条 legs」 | live `paired_stats.json` 实有 **8 条 legs**（`s-g2-frozen` / `s-g2-repeat` / `s-e0` / `s-e0r` / `h-e0` / `h-e0r` / `f-e0` / `f-e0r`）；咨询包为已送出文本，保持原字节不改（sha256 仍为 `e7771bc7…d30b`），以本行追记更正 |

## 4. P1：G3-F 尾部损失分解（零训练/零新评估）

产物：`r37_wheel_theta/closeout/f_pool_decomposition.json`（sha256 `001475e9…e6e`；脚本 `f_pool_decomposition.py` sha256 `e73f564c…b317`），读 `g3-panels/leg-f-e0/{candidate-e2_endpoint,reference-e0_orig}.json`，DNF=15 s。

| 分区 | n | 均值差 / 贡献 | 说明 |
|---|---|---|---|
| **全 64 种子（唯一冻结判据）** | 64 | **+246.25 ms** | 40 快 / 24 慢；中位 −90 ms；P90 +536 ms；最差 +9640 ms；最好 −8260 ms |
| 双方完赛 | 61 | 均值 +85.25 ms；对全量均值贡献 +81.25 ms | 结果条件化诊断 |
| 仅候选 DNF（seeds 287, 309） | 2 | +9640 / +9180 ms；贡献 +294.06 ms | 候选两次 DNF 主导正均值 |
| 仅参照 DNF（seed 262） | 1 | −8260 ms；贡献 −129.06 ms | 单侧剔除后 +381.3 ms |
| 双方均 DNF | 0 | — | — |

- 分解恒等：+81.25 + 294.06 − 129.06 = **+246.25 ms**（全量均值）。
- 解读约束（按 GPT §4.1）：多数种子更快（40/64，双方完赛子集也 39 快 22 慢）但平均被两个候选 DNF 与长尾（288:+4200 ms、259:+3760 ms）拉正；这是描述性分解，不替换冻结判据，不构成 DNF 中性结论。
- 对 OPEN 假设 H-θ-04「F 池反向主要由尾部失效而非普遍退化驱动」提供描述性支持（候选 DNF 2/64 vs 参照 1/64；均值由少分种子主导），保持 OPEN，不升为 claim。

## 5. 面板生命周期登记（WHEELR37-1 §6.2）

| 面板 | 本轮身份 | 后续约束 |
|---|---|---|
| 741 | 训练与标定 | 非独立验证 |
| TS 100-115 | 开发选择池 | 可作诊断，不作独立确认 |
| S 8-39 | 已使用研究验收池（G2） | 保留历史裁决，不得用于受其反馈影响的新候选独立确认 |
| H 128-191 | 已使用泛化确认池 | 保留原裁决及后续诊断用途 |
| F 256-319 | 已揭盲最终保留池 | 不得用于调整后重称独立确认 |
| 新确认池 | 尚未冻结 | 仅在新实验授权后建立 |

已揭盲不追溯破坏原有合法裁决，但限制其对未来受该结果影响的候选的独立确认资格。

## 6. 会话与产物

- 咨询包：`duck-rl/docs/wheel-r37-closeout-gpt-consult-packet-v1-2026-12-17.md`（e7771bc7…d30b）
- 裁决原文（双份同字节）：`duck-rl/docs/wheel-r37-closeout-gpt-verdict-v1-2026-12-17.md`、`kb/external/wheel-r37-closeout-gpt-verdict-v1-2026-12-17.raw.md`（9280e377…e637）
- 新证据：`r37_wheel_theta/evidence/ts-curve/e0_rebuild_complete_ts_eval.jsonl`（6f8ac362…97c6，99 行）；`r37_wheel_theta/closeout/f_pool_decomposition.json`（001475e9…ee6e）
- SOP v2：`kb/SOP-round-close-gpt-v2-2026-12-17.md`（v1 原件未动）
- 知识库新增：`ART:wheelr37-consult-packet-v1-2026-12-17`、`ART:wheelr37-gpt-verdict-v1-2026-12-17`、`ART:K79-2026-12-17-wheel-r37-closeout`、`ART:wheelr37-fpool-decomposition-2026-12-17`、`ART:wheelr37-e0-rebuild-complete-curve-2026-12-17`、`ART:SOP-round-close-gpt-v2-2026-12-17.md`、`LR:wheelr37-gpt-verdict-v1`、`CLM:wheel:r37:gpt-verdict`、`OBS:wheel:r37:gpt-disposition`、`CLM:sop:v2-governance-rules`。
- K75 与本篇：K75 登记锚点 sha 未变；`kb/PLAN.md` 轮次台账 W1 行于 2026-12-17 就地更新为已收口（同 K78 对 12-16 行的做法），理性由本篇入册承接。
