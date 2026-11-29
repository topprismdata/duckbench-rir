# 文献笔记 L3-01：Andrychowicz et al. 2020（PPO 实现细节的 25 万 agent 实证）

- **标题**：What Matters In On-Policy Reinforcement Learning? A Large-Scale Empirical Study
- **作者**：Marcin Andrychowicz, Anton Raichuk, Piotr Stańczyk, Manu Orsini, Sertan Girgin, Raphael Marinier, Léonard Hussenot, Matthieu Geist, Olivier Pietquin, Marcin Michalski, Sylvain Gelly, Olivier Bachem（Google Research）
- **出处**：arXiv:2006.05990v1 [cs.LG]，2020-06-10
- **链接**：https://arxiv.org/abs/2006.05990
- **规模**：>50 个实现级"选择"，训练 >250,000 个 agent，5 个连续控制环境
- **我方核验**：已抓取 arXiv HTML 全文（本地缓存 local://33.log，3502 行），下列引用为**逐字原文**（LaTeXML 渲染，含少量标签，已转纯文本）

## 逐字引用与对我们的含义

### §3.1 Policy losses
> "Recommendation. Use the PPO policy loss. Start with the clipping threshold set to 0.25 but also try lower and higher values if possible."

- 对应我方：kit 的 `clip_param` 默认 0.2（我们未改）。我们在 P0 臂测得 **clip_frac 0.393**（三分之一样本落在裁剪区外）。论文建议显式扫 clip 阈值——这是我们**未测过**的一维，与 P1′(adaptive KL) 是**两种不同的"缩小更新"手段**（前者改截断硬边界，后者改步长）。

### §3.3 Normalization and clipping
> "Recommendation. Always use observation normalization and check if value function normalization improves performance. Gradient clipping might slightly help but is of secondary importance."

- 对应我方：**纠正 GPT 的侧重**。GPT 在第 2 轮把 `gn_actor ≈ 10`（裁剪前梯度范数、上限 1.0）当作值得重点解释的"第二层约束"；本论文 25 万 agent 实证把 **gradient clipping 定为次要**，主因是 clip 阈值 / batch / epochs / 学习率等。我们的 clip 阈值 0.2 偏论文推荐的 0.25 以下，且 clip_frac 偏高——**下一轮应显式扫 clip 阈值（0.1/0.2/0.25）**，而不是继续纠缠梯度范数。

### §3.5 Training setup（batch / epochs）
> "Recommendation. Go over experience multiple times. Shuffle individual transitions before assigning them to minibatches and recompute advantages once per data pass. For faster wall-clock time training use many parallel environments and increase the batch size (both might hurt the sample complexity). Tune the number of transitions in each iteration if possible."

- 对应我方：与我们的实测**互相印证**：batch 8k→16k 提升 0.035，16k→32k 零增益——正是论文所说的 "increase the batch size ... might hurt the sample complexity"；且它建议 "tune the number of transitions in each iteration"，即 rollout length（我们固定 64，从未调）。
- 论文的 "Go over experience multiple times" ≈ PPO epochs（我们 5）。

### §3.2 Networks architecture（初始动作 std）
> "Recommendation. Initialize the last policy layer with 100× smaller weights. Use softplus to transform network output into action standard deviation and add a (negative) offset to its input to decrease the initial standard deviation of actions. Tune this offset if possible."

> "Fig. 2 shows that the performance is very sensitive to the initial action standard deviation with 0.5 performing best on all environments except Hopper where higher values perform better."

- 对应我方：论文的 0.5 是**从零初始化**的推荐（我们的 INIT_STD 0.1、实测收敛到 0.08）；**不能**直接搬来当 warm-start 的 std 干预值——这支持我们 P2 选择温和的 0.12（方差 1.8×）而非 0.3（11.2×），也说明 std 干预若要继续，应作为**独立一维**做剂量-反应（0.08 / 0.12 / 0.2）。


### §5 Conclusions
> "Based on more than 250'000 experiments in five continuous control environments, we evaluate the impact of different choices and provide practical recommendations. One of the surprising insights is that the initial action distribution plays an important role in agent performance. We expect this to be a fruitful avenue for future research."

- 对应我方：论文把"初始动作分布"列为最意外的发现——这与我们在 P2 上观察到的"std 恢复只给 -0.010"形成对照：我们是在**已收敛的 warm-start 策略上**改 std（分布已定型），而论文讲的是**从零初始化时**的分布形状。两者不矛盾，但提示：std/初始分布应作为**从零分支的配方维度**（我们从零分支 r25_scratch165 用的也是 INIT_STD 0.1），而不是 warm-start 微调的补丁。

## 可迁移性限制（我方标注）
- 论文环境：MuJoCo 连续控制（HalfCheetah/Hopper/Ant/Walker/Humanoid），连续动作箱 [-1,1]，与 duck 的 50Hz 位置控制、14 关节、MLX/CPU 训练不同；其"batch/epochs/clip/LR"的绝对最优值不可直接搬用，只能搬**"哪些维度值得扫"**。
- 论文未涉及多节点 duckscript 结构、node 切换语义、头命令 EMA；这些仍是我们自己的 L0 实测领域。
