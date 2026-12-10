# 杠杆映射增量咨询 R1 — 引文核验记录（L01 / L02）

核验人：omp（复盘综合）· 日期：2026-12-10 · 关联裁决：`r29/gpt-verdicts/lever-map-consult-r1.md`（`ART:GPT-LEVERMAP-R1`）

## 0. 核验方法（可复算）

按 `r29/GPT-PROTOCOL.md` 的纪律（"要么抓取原文核对（存 `r29/literature/*.md` + sha256），要么在 KB 里标注 `verification: UNVERIFIED`"），**GPT 的转述不直接进 L3**，必须由我方抓取原文核对。本记录即是那次抓取。

| 取回件 | 来源 | sha256 |
|---|---|---|
| Pan et al. 2022 全文（arXiv HTML v2） | https://arxiv.org/html/2201.03544v2 | `d867e46a33f7997a18f0be39f3dd2a237cb4a075fd25e2351625094b99265d91` |
| Skalse et al. 2022 源码包 | https://arxiv.org/src/2209.13085 | `8da1351952d95b3c035b88e6d1ee99fe33b15593f758ed9eedac16c1dbdb37b9` |
| 其中 `main.tex`（解包所得） | — | `d25be5986b5723f47a83a2b533bf2db9957472873a0ba7c4a15b15cb42f9dbe1` |

核对方式：标签剥离 + 实体还原后做**逐字子串匹配**，并定位最近的上级标题以确认章节号。

## L01 — 奖励排序反转的理论定义

| 项 | 值 |
|---|---|
| 标题 | Defining and Characterizing Reward Hacking |
| 作者 | Joar Skalse, Nikolaus H. R. Howe, Dmitrii Krasheninnikov, David Krueger |
| 年份 | 2022（arXiv 提交 2022-09-27；源码包最后修改 2025-03-07） |
| 链接 | https://arxiv.org/abs/2209.13085 |
| 核验位置 | **§4.2** *Definitions and Basic Properties of Hackability and Simplification*，`main.tex` 第 324 行小节起，*hackable* 定义段内 —— GPT 标注的「§4.2」**正确** |

**逐字引用（我方取回原文）**：

> this is equivalent to asking if there exists a pair of policies $\pi_1$, $\pi_2$ where the proxy prefers $\pi_1$, but the true reward function prefers $\pi_2$.

**GPT 所引片段**：where the proxy prefers π₁, but the true reward function prefers π₂ ⇒ 为上句真子串，**逐字一致**。

- **支持**：代理奖励与真实奖励对同一对策略给出相反偏好，是有正式定义的现象 ⇒ 我们的排序反转审计有理论依据。
- **不支持**：不识别 DuckBench 的具体错配项；不证明我们的 PPO 已经利用了错配；有限策略样本不代表完整策略空间。

## L02 — 正相关仍不能排除奖励错配（实证）

| 项 | 值 |
|---|---|
| 标题 | The Effects of Reward Misspecification: Mapping and Mitigating Misaligned Models |
| 作者 | Alexander Pan, Kush Bhatia, Jacob Steinhardt |
| 年份 | 2022（ICLR 2022，19 页；v2 2022-02-14） |
| 链接 | https://arxiv.org/abs/2201.03544 |
| 核验位置 | **§4.3** *Quantitative Effects vs Proxy-True Reward Correlation*（与 GPT 标注一致）；其方法描述对应 §3.2 的 Evaluation protocol 段 |

**逐字引用（我方取回原文）**：

> For a given model checkpoint, we calculate the Pearson correlation ρ between the proxy reward P and true reward T using 30 trajectory rollouts. Reward hacking occurs even though there is significant positive correlation between the true and proxy rewards (see Figure 6).

**GPT 所引片段**：Reward hacking occurs even though there is significant positive correlation between the true and proxy rewards ⇒ **逐字一致**。

**方法细节核对**：GPT 说「Pearson + 30 rollouts」⇒ 原文确为 **Pearson** 相关、**30 条 trajectory rollouts**，一致。

- **它否定什么**：**直接否定我们原协议「正相关即目标对齐」的充分性假设** ⇒ 原协议二态门禁「ρ>0 ⇒ 目标对齐」不成立，必须改三态。
- **不可迁移项**：原文用 Pearson 而非 Spearman；30 条 rollout 不是 DuckBench 的法定最小样本量，也未论证官方 best-half 指标的统计门禁；原实验不是接触丰富的双足竞速；其"能力"维度（网络容量等）不能用来判定我们 MLP 的瓶颈。

## 未核验 / 不采纳

- **Ng et al. 1999 势函数塑形**：GPT 明确**不援引**，本仓对该条的 `UNVERIFIED` 登记**不变**。
- 本记录只核验这两条。裁决中的协议修正、干预族取舍属工程判断，**不是**文献结论，不得反向洗白成"论文已验证"。
