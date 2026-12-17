R8-WB-SETTLED-2

1. Outcome 裁决
CONFIRM

SETTLED

本次属于有效训练、有效评估、operator 主动提前停止，不属于基础设施故障，因此应结算为 SETTLED，而非 VOID。

审查项

	

裁决




训练执行与评估

	

PASS




完整 40min 剂量

	

NOT_MET（950/2400s，39.6%）




相对 r35 的混合成绩

	

0.312 → 0.789




对 r35 的成绩

	

0.609




独立 house:hard 复验

	

48/48 PASS




checkpoint 峰值后漂移

	

已记录




提前停止

	

合理




SETTLED

	

APPROVE

2. disposition.summary

CONFIRM / SETTLED：本次从 r35 满强度初始化的 self-play 训练产生有效读数，最佳 checkpoint 达到混合评估 0.789、对 r35 达到 0.609，独立 house:hard 复验取得 48/48 满分；operator 在峰值后性能漂移阶段主动停止，保留全部训练及评估记录，结算为有效的提前终止实验，并批准导出策略进入正式提交候选阶段。

3. 是否批准 mv_d57ab23e9f9c 提交？
APPROVE — SUBMISSION CANDIDATE

批准以 mv_d57ab23e9f9c 作为 wobbly-raft 新提交候选。

有三点证据边界必须保留：

对 r35 的优势： 0.609 高于 0.5，且混合成绩显著提升。这是很强的候选升级信号，但目前来自 checkpoint 选择所用的同一组评估 seeds。

独立复验： house:hard 的 48/48 满分是独立支持证据，但没有独立验证对 r35 的优势。

峰值选择： 800 次迭代中选择最高 checkpoint 存在选择偏差，不能把 0.789 当作无偏泛化成绩。

4. 最终治理决定

项目

	

决定




原 attempt

	

SETTLED




导出模型 mv_d57ab23e9f9c

	

APPROVED




进入正式 rated 对战

	

GO




宣布正式榜单升级

	

等待真实对战




宣布已证明全面优于 r35

	

暂不批准

我的最终判断：这次是真正值得提交的升级候选。 从弱初始化的 0.312 到满强度初始化后的 0.789，方向上的进步非常明显。现在应该让官方 rated 对战检验它，而不是继续在训练内循环里追逐更高分数。

正式提交结果出来后，再独立裁决是否升级为新的冻结最强策略。

ChatGPT can make mistakes. Check important info.
Latest response




Medium