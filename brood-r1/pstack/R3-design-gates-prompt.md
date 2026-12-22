【BROOD-PSTACK-R3】5 轮审查第 3 轮：设计门禁（DESIGN_ONLY）。本轮只审门禁设计/提交口径，不碰实质执行，不预设后两轮结论。

你的 R2 裁决（APPROVE_WITH_CONDITIONS）已归档并落实（R2-M1M4-diagnostics.md，零训练、仅已有日志）：
- M1 暴露：v15→x15，raid 进入 109→140 次（1.70→2.19/轮），首次 raid 中位 11.6→9.2 s；raid 时长 3.65→4.68 s/轮。
- M2 转化：NOT_EVALUABLE（事件流无偷取事件字段；按你的规则不以 raid 停留替代成功偷取）。
- M3 代价：fell_count 8→20；摔在 raid 内 2→3 次；raid 进入后 1s 内 0→0；单位 raid 暴露摔倒率 1.8% vs 2.1%（点估计持平，未做 CI）；先摔致败 1→8。
- M4 配对：64 对 (seed×swapped)，v15 胜→x15 负 3，v15 负→x15 胜 11（净 +8）；seed 级 9 改善/2 退化/21 持平；摔倒配对差 sum +12；11 场负→胜全是 ate_three 4-home 胜；x15 胜局 41 场中 40 ate_three + 1 超时 more_crumbs(seed 17, 60s)。
- 叙述已降级：偷取收益机制 OPEN；B 稳定性机制 OPEN；保留 A 防摔解释。
- 尚未做：R3 门禁设计；后续 R4 设计修订；R5 close-out。

用户已签字选 B′（acquire 簇再迭代 ≤2 轮→否则 A′ 诚实账面提交）；B′ 第 1 轮 acquire 10 臂全 ≤52%（a3/a4 盲区直行更差）→ 按预注册转 A′：候选 x15_seekraid_08 走 pstack 五轮栈后提交。
用户签字原文允许：ACCEPTANCE.md 的 A′ 定义 = 「用 x15_seekraid_08（合并 55.5%）走 pstack 五轮栈后提交；门表如实写 G1 PASS / G2 FAIL / G3 FAIL / G4 FAIL（55.5%）」。

提交会消耗官方尝试次数（每赛道每版本/日有上限，具体以平台为准）；我方 mamas-brood 历史零提交（1407 baseline 是旧 entry/被别人放血）；本地最强候选即 x15_sr08。

请回答（中文约 600 字）：
1. 诚实账面提交前，必须冻结哪些「提交门禁/回执合同」（例如：提交文件 sha 冻结、提交后核对 attempt id 与排行榜分数、门表写 FAIL 的模板、不追认达标、同代码不重复提交）？列出最少必要集。
2. 「门表如实写 FAIL 仍提交」这一动作本身是否构成改弱门禁/违规？在什么条件下是可辩护的（例如：明文标注“未达标候选的首次官方评价”，不声称验收通过，不事后改门槛）？
3. 请指出提交决策的任何剩余风险与缓解（如配额消耗、若官方分远低于 local、候选在 board 上的定位）。
4. 给 R3 裁决（APPROVE / APPROVE_WITH_CONDITIONS / REJECT），列出你要求 R4/R5 必须确认的事项。最后独立一行写 BROOD-PSTACK-R3-DONE。
