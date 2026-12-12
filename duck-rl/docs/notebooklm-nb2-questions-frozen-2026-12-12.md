# NB2 问题冻结（2026-12-12，先于提问冻结；源集 = nb1 的 22 源白名单，排除金融 10 源）

来源：GPT NBPLAN-1 裁决 Q3（duck-rl/docs/notebooklm-plan-gpt-verdict-v1-2026-12-12.md）
每问统一追加：For every material claim, provide the exact source title, citation, and supporting passage. Separate directly supported facts, cross-source inferences, and hypotheses. Identify conflicting or superseded evidence. If evidence is absent, state NOT ESTABLISHED. Do not treat a plausible connection as a demonstrated mechanism.

- P01 （搜索预算与提前剪枝）Compare duckbatch's documented kill-order and early-pruning rules with our DG search protocol. Which rules are transferable without increasing the risk of eliminating a superior candidate? Identify the assumptions, required measurements, and counterexamples.
- P02 （竞赛协议与评测口径）Compare the official DuckBench skill.md and competition documentation with our development and confirmation panel definitions. Identify explicit conflicts, undocumented assumptions, and potential selection bias.
- P03 （执行器物理约束）Cross-reference Awesome-MicroDuck, Microduck Studio documentation, and K71. What additional evidence constrains actuator current, torque, saturation, or startup acceleration? Distinguish physical hardware specifications from simulator behavior.
- P04 （局部搜索盆地）Compare external policy-training and optimization practices with our internal evidence in K68–K73. Is there evidence supporting or contradicting the local-basin hypothesis? Distinguish observed search stagnation from an established basin.
- P05 （训练目标与竞赛目标）Compare the documented training termination, recovery, and scoring semantics against our recorded observations. Identify objective mismatches that could explain policy-ranking reversals, without assuming causality.
- P06 （未覆盖的优化空间）Based on both external and internal sources, identify at most three optimization mechanisms that have not already been tested or falsified in our campaign. For each, propose a discriminating zero-training or low-cost experiment.

产出物：logs/nb2-probes/P01..P06.json；随后候选假设验证队列（逐条核原文/判别实验），不直接入册。
冠军背景（用户 2026-12-12 指令）：目标 Sprint ≤2.1692 s（当前官方 2.233 s，差 63 ms）；已知结构差在多相位多节点（K63/K70），P06 判定须对该账。
