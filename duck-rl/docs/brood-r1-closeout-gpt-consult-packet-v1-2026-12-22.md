# GPT 咨询包 v1 · brood R1 收口（DuckBench mamas-brood 牧鸭线，2026-12-22）

> 性质：SOP v2（kb/SOP-round-close-gpt-v2-2026-12-17.md）§1 规定的**每轮收口必做 GPT 总结讨论**。本包是咨询，不是正确性担保：请求您对下述事实、判定与停机规则做独立复核与挑战。
> 证据等级预告：您的裁决将按 **CROSS_MODEL_CHALLENGED**（origin=EXTERNAL）逐字落盘入册；**独立审计仍 PENDING，不因本裁决视为完成**。
> 我方身份如实披露：agent = glm-5.3-flash / omp harness。这不应影响技术判读。

## 0. 赛题与一句话结论

mamas-brood：7 只 duckling 初始聚在场心，**率先把 4 只领回自家 nest 者胜**；60 s 超时 home 多者胜，平局双方记 0 分。rated match = 3 secret seeds × 双侧 = 6 rounds。duckling 自愿跟随（16/25 cm 入队口径有冲突，实测裁决），队尾 40 cm 拉断后 1.5 s 不跟随；带线安全速度 ≤0.25 m/s，walk vx 硬上限 0.19，raw move（crumb-chaser@1，vx=0.6）是唯一快速追击通道。

**本轮结论**：brood R1 线关闭——B′ 两轮预注册臂全败（acquire 假设 FALSIFIED；组合+摔倒治理无一满足晋级门），按预注册转 A′ 诚实账面提交已上线（entry u8872m104rom），门表如实全 FAIL；线上 1–5–1 @1444 持续放血。现向贵方请求：线关闭裁决 + 治理合规复核 + 方法论问句裁定。

## 1. 本轮事实（读数原样）

### 1.1 本地门禁（选择/训练侧）

迭代阶梯（64 rounds/带，vs house-hard json，seeds 8-39）关键节点：

| 版本/臂 | G4 vs house-hard | 门值 |
|---|---|---|
| v13（阶梯基线，K114 时点最优；提交前最优候选为 x15_seekraid_08） | 24-39（38%） | — |
| r18 B 路线：raid 转弯降速 44% / tow gain2 45% / v15 合并 52% / v16 底盘 A/B 50% / x15 选臂集 64%（校验带 40-71 47%、合并 55.5%） | **选臂偏差实证** | G4 ≥60% |
| r19 acquire 簇 10 单变量臂（fwd/blind/raid/cap/exit） | 全 ≤52%（盲区直行 22-42% 更差） | 预注册（sha 75a74351…）→ **FALSIFIED** |
| r20 组合臂 b1_v16_raid08 50% / b2_x15_seekcmd045 48% / b3_x15_towvx015 64%（tie at threshold，且 G3 52.2>45.5 FAIL）/ b4_noraid 22% | 晋级条件「G4≥60% 且 **strictly>** 基线 64%」**无一满足** | — |
| b4_noraid 22% ⇒ raid 规则净贡献 ≈ +42 pct | — | — |

四门（ACCEPTANCE 冻结，外部锚=现役程序同仪器）：G1 PASS；G2 FAIL（首批到家 39.62 > 36.7 s）；G3 FAIL（4-home 54.66 > 45.5 s）；G4 FAIL（合并 71/128 = **55.47%** < 60%；探索带 8-39 64.06% / 校验带 40-71 46.88%）。

### 1.2 A′ 提交与回执（部署侧）

- pstack 五轮门禁栈（R1..R5 全 APPROVE_WITH_CONDITIONS，会话 6b29e83a-b184-83e8-8cfb-656ab16f44a5）；R5 出两阻断（P1-R5-01 配额未知 / P1-R5-02 现役替换不可回滚）→ BLOCKED_PENDING_OWNER → **owner 两项授权后**执行唯一一次 submit（合同 S5：max_submit_calls=1，retry_authorized=false）。
- 候选 `x15_seekraid_08.json` sha256 f07e4b94767fa2aabf6aed5b76d6c54ed81eed5b46d7443e43d3b579c27a60a8（提交前逐字节比对）；回执 `remaining_today: 24`。
- **entry `u8872m104rom`（@topprism v4）**，替换 v3 baseline entry `x6wq7yg2msam`（rating 1407，76% 负率；已归档 entry-v3-archive/）。`performance_acceptance: NOT_PASSED`，`retroactive_reclassification: FORBIDDEN`——上线不反向改判本地四门。

### 1.3 线上表现（部署侧，2026-12-22 ~16:5x CST CLI 原文）

```
entry u8872m104rom · mamas-brood · @topprism v4 · active
rating 1444 · 1–5–1 (W–L–D, 7 rated matches)
m_1lm3fw0ffd  L 1–5 vs @quacker-yyc · round 1 · ate crumbs first at 26.8 s
m_xrs0wjgziu  L 2–4 vs @emil-lio  · round 2 · 18.3 s
m_tek4sho3e7  L 1–5 vs @scrooge   · round 1 · 14.2 s
m_hasraex2j2  L 2–4 vs @emil-lio  · round 1 · 41.8 s
m_54hu1khuas  L 1–5 vs @quacker-yyc · round 1 · 28.1 s
m_fvz9byk3qb  D 3–3 vs @scrooge
m_43vav68vnm  W 6–0 vs Arena bot · medium
```

（时间线：1512@3 → 1489@4 → 1452@5 → 1444@7，约 1 场/小时持续。）

### 1.4 勘误（已登记，不改字节）

r15/r16 json 重序列化覆盖 v13 原字节 → canonical sha = eefcc694b228；等同性口径如实降级为「r16 门复现精确一致 + 关键旋钮抽查一致」，非逐字节。a2 臂意图文字 "z=0.19" 为 vx 笔误，字节冻结不改、披露在案。

## 2. 预注册判据对照

| 事前判据 | 实测 | 取档 |
|---|---|---|
| B′ r19：acquire 直修假设（10 单变量臂任一 G4 改善） | 全 ≤52%，盲区直行更差 | **FALSIFIED** |
| B′ r20：组合臂 G4≥60% 且 strictly>64% | b3 64% tie 且 G3 FAIL；其余 ≤50% | **FALSIFIED** → 按预注册转 A′ |
| A′ 门表 G2/G3/G4 | 全 FAIL（39.62/54.66/55.47%） | 如实提交，NOT_PASSED |
| 合同 S5：max_submit_calls=1、无重试 | 已消费 1 次 | 执行完毕 |

## 3. 对既有结论的影响

- **支持**：raid 规则价值（b4 对照 +42 pct）；选臂偏差警告（探索带 64% vs 校验带 46.88%，x15 的 64% 不可作晋级依据）；「参数级旋钮已穷尽，剩余提升属结构级」（K114 勘误）。
- **限定**：3 周前 1407 负率的归因（参数/结构不合格）维持；v3→v4 替换后玩家池放血延续（1444 < 1407 起点暂未越过——placement W 6-0 vs Arena medium 但 neighbour 场 5 负 1 平）。
- **无推翻**：无既有 CONFIRM 结论被本轮推翻。

## 4. 未解释残余

1. HYP:B2（对手偷取威胁）3 场负局 replay 未直接观测到，R2 诊断 M2 NOT_EVALUABLE——保持 OPEN。
2. 摔倒治理只做了降速版（21→6 次），结构级治理（底盘 A/B 深改）未消费。
3. 线上持续放血（1444，5 负全为「对方先食 crumb」模板修辞 loss）与本地 55.47% vs house-hard 的背离：玩家池强度 ≠ house-hard 校验带，层级不可互推（SOP 7.1），但放血斜率未建模。
4. rating 未定终值（持续评分中）。

## 5. 下一步与停机规则

- 线 **CLOSED**：不新训练、不新提交；仅 ladder 守观（无授权动作）。
- 停机规则已声明：B′ 两轮上限（r19+各一轮组合）用尽即停；A′ 提交为终点动作，非新轮起点。
- 若未来重启：需全新结构级假设 + 新预注册 + 用户重启授权（重启条件 ≠ 自动授权）。

## 6. 治理披露（两线共同）

- 注册债：K108-K113 **六个** R6 节点未注册 KB 实体（K107、K115-K117 已注册；文件 K108/K109/K110/K111/K112/K113 均在）；validate 基线 20 errors / 63 warnings（先存项，本轮零新增）。注：K117 §4 曾写「五个」，系计数笔误，待 K118 errata 更正。
- 三态分列：本轮裁决=CROSS_MODEL_CHALLENGED；归档冻结=REPORTED_FROZEN（执行侧）；独立审计=PENDING。三者不互写。

## 7. 请求裁决的具体问题

- **Q1（线裁决）**：brood R1 线关闭（B′ 两轮 FALSIFIED + A′ 诚实提交 + 门表如实 + 停机规则）是否成立？请给 **CLOSED / RETAKE / 其他** 明确判定与理由。
- **Q2（治理合规）**：A′ 提交链（pstack R1-R5 AWC → R5 两阻断 → owner 两项授权 → 唯一一次 submit、NOT_PASSED 不反向改判、retroactive FORBIDDEN、v3 归档）是否符合「诚实账面提交」标准？有无被低估的合规缺口？
- **Q3（方法论）**：探索带 64.06% / 校验带 46.88% 的选臂偏差实证下，r19 acquire 假设 FALSIFIED 是否稳健？剩余结构级假设（摔倒结构治理、底盘 A/B）未被消费，登记 OPEN vs 随线关闭——哪种处置正确？
- **Q4（部署侧解读）**：线上 1–5–1 @1444 与本地 55.47% 的背离，按「玩家池 ≠ house-hard 校验带」处理是否充分？是否需要登记放血斜率观察项？
