R8-WB-SETTLED-3

1. Outcome 裁决
CONFIRM — SETTLED

批准结算为 SETTLED（有效实验，operator 提前停止），不属于 VOID。

理由：

训练正常执行，产出有效评估。

实际完成 353 秒、2.42M steps，约为计划剂量的 14.7%。

早停原因是峰值已过，不是基础设施故障。

未见 seeds 8–31 的对照结果应完整保留，不能因为结果不支持新策略而剔除。

2. disposition.summary

CONFIRM / SETTLED：本次 antifall 训练正常完成有效阶段性评估，operator 在性能峰值过后于 353 秒主动停止；未见 seeds 对照显示 r64 未能超越 r63，且 house:hard 尾部表现退化，保留全部读数及实际预算消耗，结算为有效的提前终止实验，不批准 r64 替换线上策略。

3. 线上策略选择
KEEP

r63 保持线上提交，不换 r64

指标

	

r63

	

r64

	

判断




house:hard 未见 seeds

	

48/48

	

47/48

	

r63 胜




最差 seed

	

1.00

	

0.50

	

r63 胜




对 r35 未见 seeds

	

0.375

	

0.417

	

r64 略高




是否升级候选

	

保持

	

不批准

	

r63 留任

我认可你的两项结论：

1. r63 保持为线上提交，不换 r64。 r64 提高摔落惩罚后表现得更保守，但没有形成整体升级，尤其损失了 house:hard 的尾部稳定性。r63 已有线上 1848 rating、6-0-0 的实战记录，也不应轻易替换。

2. 承认 unseen-seed 上 r63/r64 都与 r35 近平，真榜 rating 才是裁判。 对 r35 的 0.375 和 0.417 都不足以证明具有稳定、显著的优势。不能把 house:hard 的满分表现直接外推为对强对手的统治力。

最终登记

Attempt：DEC:graph:b628916a266ee371

Outcome：SETTLED

r64：实验候选，不升级

r63：维持线上提交

下一次策略升级：等待新的独立证据及官方 rated 对战

最终裁决：结账 r64，保留 r63。线上实战成绩优先于训练内评估成绩。

ChatGPT can make mistakes. Check important info.
Latest response




Medium