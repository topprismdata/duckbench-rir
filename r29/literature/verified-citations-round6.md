# 文献笔记 L3-03：第 6 轮 GPT 引用的独立核验（2026-11-29）

核验方式：直接抓取 arXiv 摘要页/正文（存 `r29/literature/verify/*.abs.html`），逐字比对 GPT 的引用。
核验结论：**6 条引用全部真实且引用准确**；2 处需要补充语境（见下）。

| 引用 | arXiv | 核验 | 状态 |
|---|---|---|---|
| Schulman et al. 2015, GAE | 1506.02438 | 摘要原句 "reduce the variance of policy gradient estimates at the cost of some bias" | VERIFIED |
| Schulman et al. 2017, PPO | 1707.06347 | 摘要原句 "we propose a novel objective function that enables multiple epochs of minibatch updates" | VERIFIED |
| Engstrom et al. 2020, Implementation Matters | 2005.12729 | 摘要原句 "algorithm augmentations found only in implementations or described as auxiliary details to the core algorithm" | VERIFIED |
| Siekmann et al. 2021, Periodic Reward Composition | 2011.01387 | 摘要原句 "describing different gaits, via reward functions" | VERIFIED |
| Hilton, Cobbe & Schulman 2022, Batch size-invariance | 2110.00641 | 正文原句 "doubling the batch size halves the number of steps needed" | VERIFIED（语境需补，见下） |
| Margolis et al. 2022/2024, Rapid Locomotion | 2205.02824 (RSS 2022) | 摘要原句 "The two key components are (i) an adaptive curriculum on velocity commands and (ii) an online system identification strategy for sim-to-real transfer" | VERIFIED（仅摘要级；IJRR 版 §3.3.3 的细节未核） |

## 语境补充 1：Hilton 的"batch size-invariance"是**要达成的性质**，不是自然规律

原文摘要："We say an algorithm is batch size-invariant if changes to the batch size can largely be compensated for by changes to other hyperparameters. ... some policy optimization algorithms (such as PPO) do not have this property, because of how they control the size of policy updates."

→ 这条恰好**解释了我们三个实测现象的内在一致性**：
- batch 8k→16k 有收益、16k→32k 归零（Rudin 甜点在 100k+，我们够不到）；
- P1′ 用 adaptive-KL（缩小有效更新尺度）在 16k batch 上拿到 −0.019；
- 若"更大的 batch 需要配套的更新尺度补偿"成立，则 **P1′ 就是那把补偿**，且 batch 与 update-scale 必须**联合**设计，不能单独扫。

## 语境补充 2：Engstrom 的"实现细节决定成败"支持**诊断优先**

原文摘要："Seemingly of secondary importance, such optimizations turn out to have a major impact on agent behavior."

→ 与 Andrychowicz §3.3"gradient clipping 次要"并不矛盾：二者都主张**逐项审计实现细节**，只是重要性排序不同。我们当前 EV 0.926 的整体值可能掩盖起步段的 advantage 符号问题 → 零训练分段诊断（起步/加速/高速/终点/跌倒）应先于任何 critic 超参改动。

## 未核验项（不得进 L3）
- Margolis IJRR 版 §3.3.3 的具体课程公式与增量设定（我们只核到摘要级）。
- Siekmann 的周期奖励具体构造（只核到摘要级；我方目前也不打算照搬，见 GPT 建议"暂缓步频课程"）。
- Ng et al. 1999 的势函数塑形定理（本次未抓取原文；GPT 用它说明"速度课程不是严格的 potential-based shaping"——该用法保守，暂按 UNVERIFIED 处理）。
