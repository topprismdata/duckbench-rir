R8-WB-SETTLED-1

1. Outcome 裁决

CONFIRM / SETTLED（保留有效读数，标记提前终止）

本次与前两次 VOID 有本质区别：训练基础设施正常，产生了有效评估读数，operator 根据实验表现主动终止。若将其结算为 VOID，反而会引入选择性剔除阴性结果的偏差。

审阅项

	

裁决




训练及评估有效性

	

PASS




完整实验剂量

	

NOT_MET（393s/2400s，16.4%）




观察到学习增益

	

YES（描述性证据）




超越 r35

	

NOT_DEMONSTRATED




40min 内无法超越 r35

	

NOT_ESTABLISHED




不作为提交候选

	

APPROVE




结算为 SETTLED

	

APPROVE

2. disposition.summary

CONFIRM / SETTLED：本次 self-play 训练产生有效评估读数，观察到对 r35 的描述性性能增益，但未达到提交候选要求，operator 基于阶段性表现于 393 秒主动终止；保留全部读数及实际预算消耗，标记为提前终止的部分阴性实验，不对完整 40min 剂量下的算法有效性作否定判词。

3. 是否认可部分阴性入册

认可，但建议收紧判词。

可以认定：当前起点与已执行剂量下观察到学习增益，但未达到候选要求。

不可认定：self-play 方向已经证实可行，或者完整训练 40min 也无法超越 r35。

必须区分：ckpt-2007040 的选中依据与 ckpt-0753664 的全程最高混合得分依据，不能混称 best；另需核对起步对 r35 的 0.062 与正式读数 0.000 的口径差异。

4. 下一轮裁决

GO — 支持从 r35 满强度权重起步开展 self-play。

但这不是基础设施修复或原实验重跑，而是改变初始化条件的新实验臂，须以新 DEC 独立登记，并冻结起点基线、checkpoint 选择规则及提前终止规则。

建议入册分类：

SETTLED / PARTIAL_NEGATIVE / OPERATOR_EARLY_STOP

审阅边界：基于提交读数进行方法论裁决，未独立复算；重复使用 in-loop seeds 取得的最高成绩不构成独立确认性证据。

ChatGPT can make mistakes. Check important info.
Latest response




Medium