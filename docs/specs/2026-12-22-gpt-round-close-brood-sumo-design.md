# DESIGN · brood R1 + sumo R6 的 GPT 轮次收口（SOP v2，2026-12-22）

## 意图与依据

SOP v2 §1：**每轮有新实测读数的实验，收口必须做一轮 GPT 总结讨论并逐字入册**。
brood R1（K114/K115：r19 acquire FALSIFIED、r20 组合臂、A′ 提交 `u8872m104rom` 上线、门表 G2/G3/G4 FAIL）
与 sumo R6（K110-K113/K116/K117：六路线全关、ba60sense 屏预注册三条件全不满足 → FAIL 关闭）
均已收口登记，**GPT 讨论未做** —— 属 SOP 规定的必做欠账，本轮补做。

## 已定决策（用户 2026-12-22 签字）

| 决策 | 选择 |
|---|---|
| 形态 | **双包双会话**：brood R1、sumo R6 各一份 packet、各一个新 ChatGPT 会话 |
| 轮数 | **SOP 标准**：单会话多轮自然收敛（GPT 挑战→我回证据→终裁决），不硬凑 5 轮 |
| 裁决粒度 | **按线裁决**：各包请求一条线裁决 + 各自尾附方法论问句 |

## 包内容（SOP §2 五要素，缺一不可）

每包：①本轮事实（读数原样：官方 JSON/面板统计/回执；训练侧与部署侧分列）②预注册判据逐条对照
（CONFIRM/REVISE/FALSIFY/INCONCLUSIVE 取档+理由）③对既有结论的影响（supersession 不改史）
④未解释残余 ⑤下一步与停机规则。

- **brood 包**：v13→r18(B: 摔倒治理+旋钮，G4 best honest 55.5% 选臂偏差实证)→r19(acquire 簇 10 臂
  全≤52% FALSIFIED，prereg sha 75a74351)→r20(b1 50%/b2 48%/b3 64% tie-at-threshold 且 G3 FAIL/b4 22%)
  →按预注册转 A′ 提交 `x15_seekraid_08`（sha f07e4b94…，max_submit_calls=1）→ entry `u8872m104rom`；
  门表如实 G1 PASS/G2 FAIL(39.62>36.7s)/G3 FAIL(54.66>45.5s)/G4 FAIL(合并 71/128=55.47%；探索 64.06%/校验 46.88%)；
  部署侧：rating 1452、record 1–3–1（败局均 round-1 对方先食）。判据对照：晋级条件「G4≥60% 且 strictly>基线 64%」
  无一满足 → B′ 上限用尽；A′ 为 owner 两项授权（配额/现役替换）后的合同执行。残余：HYP:B2 偷取未观测
  （R2 M2 NOT_EVALUABLE）、摔倒只做降速未做结构、rating 未定终值。停机：线 CLOSED，仅 ladder 守观。
- **sumo 包**：R6 六路线（rawfix/eg1/league1/bc1/push-release P=0.938 差线/sense 绑定）→ ba60sense 屏
  预注册冻结（07:53:38Z < run 07:53:59Z；判据 camper Δ>0 且 P≥0.95 且 hard Δ≥−0.03）→ 实测
  camper Δ−0.0703 P=0.107 / hard Δ−0.0312（越界 0.0012）**三条件全不满足** → FAIL 关闭、无追加池；
  QC：holdout 组内 +6%/+2.4%、外部(seeds 200-201) +13.4%/+9.8%——信号真实但弱；run 溯源 4×run_id
  （单次检验、1116-1147 首次消费）；fresh 池推至 1148+。部署侧：v13 `daf6gtwlixh1` 现役 1544。
  残余：holdout 正向 vs 面板负向的背离未解释；hard 越界 0.0012 按 SOP 7.1 不得改判。
  停机：再攻需全新机制假设+新预注册+新池（K104 条款）。
- **两包共同披露**：K108-K113 实体注册债状态；validate 20 先存 errors/63 warnings（零新增）；
  **三态分列**——本轮裁决=CROSS_MODEL_CHALLENGED 证据级，独立审计仍 PENDING，不互写。

## 会话与落盘纪律

- 每包新会话投递；投递前 composer 清空校验；限流/不可达按 SOP §4 记录等待、不得跳过；
  同线程失败两次换线程，再失败记 `GPT_ROUND_UNAVAILABLE` 显式欠账。
- 裁决**逐字**落盘 `duck-rl/docs/<topic>-gpt-verdict-v1-2026-12-22.md` + `.raw.txt`，sha256 登记 `ART:`
  （origin=EXTERNAL）；引用只引原文。

## 非目标

不新训练、不新提交、不改任何已冻结门值/判据、不把 GPT 裁决当独立审计签核、不动 v13/u8872m104rom 现役。

## 验收（可测）

1. 2 份 consult-packet + 2 份 verdict（md+raw）+ 4 个 sha256 全部 `ART:` 在册；
2. K118（brood）/K119（sumo）结算各引用对应裁决原文 ART+sha256（SOP §6 自检通过）；
3. PLAN.md 台账两行；KB validate errors=20 基线零新增；
4. SOP §7.8 两项自检：过强措辞 errata 检查 + 门禁层级/面板角色点名。

## 风险

- relay 限流（429）→ SOP §4 处置，记录后等待，不静默跳过。
- GPT 索要原件全文 → 包内附关键 JSON 原文（results/回执），不足则按需补投。
