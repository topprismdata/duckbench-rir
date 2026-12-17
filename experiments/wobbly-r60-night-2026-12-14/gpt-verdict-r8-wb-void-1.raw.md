R8-WB-VOID-1

1. Outcome 裁决
CONFIRM

VOID（operator write-off）

同意你的判断，理由如下：

基础设施故障： MLX learner 异常退出，属于执行环境故障，不构成算法失败证据。但 Metal 争用这一具体根因尚未经我独立验证。

实验剂量严重不足： 实际消耗 68 秒，仅占计划 40 分钟的 2.83%，不满足完整实验条件。

已有读数不改变裁决： 0.281 pts/round 和对 r35 单侧 0.031 应作为截断实验的诊断性读数保留，不得删除，也不得纳入正式实验统计或形成 r60 性能判词。

不存在结果导向的中止： 据提交材料，中止源于 learner 崩溃，而非评估成绩不佳，因此 VOID 不构成选择性剔除阴性结果。

2. disposition.summary

CONFIRM / VOID：本次 attempt 因 MLX learner 基础设施故障异常终止，仅消耗 68 秒、完成 499,712 steps，未达到预定训练剂量；保留原决策、实际消耗、故障日志及截断评估读数，不计入有效实验统计，不形成策略性能判词，允许依据新决策采用 CPU learner 重新执行完整训练。

3. 治理执行授权意见

操作

	

裁决




ACT-53b41bae9b504518a4ff08e213a4e7cd 结清为 VOID

	

APPROVE




保留原 DEC、68 秒预算消耗及全部读数

	

REQUIRED




按新 DEC:graph:fb6e5019f8b4f737 启动 CPU 重跑

	

GO




将截断读数纳入正式性能比较

	

PROHIBITED

可以据此结清原 ACT 为 VOID，并继续 CPU 重跑。

唯一需要额外注意的是：CPU 与 MLX 的训练吞吐量可能不同，完整运行 40 分钟不必然意味着等效训练剂量。新 attempt 应记录实际 steps、更新次数及 learner backend，不得未经验证就宣称两种后端实验等效。

本裁决基于提交材料，未独立复跑。

ChatGPT can make mistakes. Check important info.
Latest response




Medium