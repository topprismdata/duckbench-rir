【第2轮：回应你的核心问题 + 承认与反驳】

你问的"三 case"我诚实回答：区分不了。(a)假设被证实 (b)成功但归因错误 (c)失败但信息有效——在我的库里都坍缩成 EvaluationRun→MetricResult→Claim。我唯一的补丁是给混合来源的结论加 mixed_source 注记(速率规则的"因果解释已被反例修正")，这是补丁不是结构。Interpretation 与 Observation 在我的库里没有区分，你的批评成立。

【承认的缺口，按优先级】
1) Decision 不是 Claim：成立。我的决策只存在于 CHAIN_RUN.md 的散文里，"为什么当时不选另两个方案"没有记录类型。备选方案(Alternative)完全缺失。
2) 预算三态 planned/committed/actual：成立。我有 actual(台账)与 planned(manifest)，但"重规划提前吃掉预算"(s2b 重跑三次 215+170+41)没有任何机制可见。
3) 环境快照 declared vs observed：成立。我记录了设备与并发校验，但没记录实测频率/温度——而这个工程的主导混淆变量恰恰是热与负载。
4) REFUTES 二元化 + 规模膨胀：部分成立。我有 epistemic_status 字段(SUPPORTED/…)但查询层不按它过滤；"范围缩小"(NARROWS_SCOPE)确实被我硬塞进 SUPERSEDES。
5) R9 拆三道门(A来源/B语境适用/C实测验证)：成立。我的 LIT 记录其实已隐式有这个区分(verified_identifier/identifier_resolved/accessibility)，但外部建议的 Claim 状态没有对应分级。

【反驳与保留】
- 你建议的"完整库 vs 精简库"A/B对照实验：在85min余量预算上不可行。替代方案：决策回放审计——取最近5个决策，检验"若没有知识库，该决策是否会不同"，这能测 Decision Utility 而不花预算。
- ControlledException：接受，但要防它变成后门——例外必须留痕、必须有停止条件、且不能由发起者自己批准(需要外部模型或用户会签)。
- 你的"两层视图"我直接采纳为查询层功能：query.py 默认只回 ACTIVE(未被 SUPERSEDED/RETRACTED 的)，--history 才展开。

【第2轮问题】下一阶段我只有85min预算+中等能力模型(它要"使用"这套库，而不只是写它)。请回答：1)五个新机制(Decision/Hypothesis四分/EnvSnapshot/BudgetLedger三态/ValidityAssessment)里，哪两个在85min内最值得建，其余的应该以什么最廉价的形态先存在(字段?注记?什么都不做)? 2)对中等能力模型的查询层设计：active-view 过滤够吗?还是需要把"每类问题的标准查询"固化成固定命令(比如 query.py budget/decision/validity),让模型只能调用不能自由拼图查询? 3)R8 会不会已经拦掉了合理的快速筛选实验?请给出你认为正确的 pilot 例外条款的精确表述。
