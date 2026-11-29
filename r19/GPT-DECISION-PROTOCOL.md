# GPT 决策记录协议（r19/R1–R5 支撑）

**来源**：GPT v1.0/v1.1（r19/COMPETITION-FRAMEWORK-v1.0.md / v1.1.md）。
**原则**：GPT 是研究裁决者，不是训练执行者。GPT 的判断不是实验事实。

## 实体类型

| 前缀 | 用途 | 示例 |
|---|---|---|
| DEC | GPT 的正式决策 | DEC:CT-XX |
| HYP | 可证伪研究假设 | HYP:SPRINT-XX |
| EXP | 实验设计 | EXP:SPRINT-XX |
| OBS | 原始观察 | OBS:SPRINT-XX |
| CLM | 得到证据支持的主张 | CLM:SPRINT-XX |
| CEX | 反例 | CEX:SPRINT-XX |
| EXC | 被排除的研究路径 | EXC:SPRINT-XX |
| BUD | 预算授权 | BUD:SPRINT-XX |

## DEC 必含字段

- decision_id：DEC:CT-XX
- date
- 依据的证据（来源 + SHA256/记录）
- 所讨论的竞争性解释
- 接受或拒绝的理由
- 结论的适用范围
- 不确定性
- 下一步动作
- 授权预算
- 重启条件

## 证据认证纪律（R1–R5）

- 事实（L0/L1 数据）与 GPT 裁决（DEC）分开存储
- 文献（LITERATURE 主张）与实验主张（empirical CLM）分开存储
- 推断必须标注 INFERENCE
- 不得直接修改历史事实，只能新增 DEC 和关系边
- 文献不等于真理：文献为 CANDIDATE 直至独立核验

## 决策流程（每轮）

① Agent 观察 → ② GPT 研究判断 → ③ GPT+Agent 实验设计 → ④ Agent 执行 → ⑤ GPT 证据裁决（PASS/FAIL/INCONCLUSIVE/RETEST）→ ⑥ Agent KB 入库 → ⑦ GPT 阶段复盘
