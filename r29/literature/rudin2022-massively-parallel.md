# 文献笔记 L3-02：Rudin et al. 2022（大规模并行 PPO 的 batch 规律）

- **标题**：Learning to Walk in Minutes Using Massively Parallel Deep Reinforcement Learning
- **作者**：Nikita Rudin, David Hoeller, Philipp Reist, Marco Hutter（ETH Zurich / NVIDIA）
- **出处**：CoRL 2022, PMLR v164；arXiv:2109.11978v3
- **链接**：https://arxiv.org/abs/2109.11978
- **我方核验**：已抓取全文（本地缓存），下列为逐字原文

## 逐字引用与对我们的含义

### §2.2.1 超参修改（batch 与 n_steps）
> "In an on-policy algorithm such as PPO, a fixed policy collects a selected amount of data before doing each policy update. This batch size, B, is a crucial hyper-parameter for successful learning. With too little data, the gradients will be too noisy, and the algorithm will not learn effectively. With too much data, the samples become repetitive, and the algorithm cannot extract more information from them."

> "the algorithm struggles when we provide fewer than 25 consecutive steps, corresponding to 0.5 s of simulated time."

- 对应我方：我们 rollout=64 步（1.28 s），在安全区；batch 从 8k→16k 有收益、16k→32k 无收益——正是 "too much data ... samples become repetitive" 的机制。

### §4.1 并行度与 batch 的权衡
> "Using 2048 to 4096 robots with a batch size of ≈100k or ≈200k provides the best trade-off for this specific task."

> "increasing the number of robots is beneficial for both final performance and training time, but there is an upper limit of this number after which an on-policy algorithm cannot learn effectively."

> "the algorithm fails to converge to the optimal solution below a certain threshold"（n_steps < 25）

- 对应我方：论文的"甜点" batch ≈100k–200k（2048–4096 robots × 50 步）。我们受 CPU 限制只有 256 envs × 64 = 16k，**比论文甜点小 6–12×**——这提示：我们观察到的"batch 16k 饱和"可能不是 PPO 规律本身，而是**我们够不到 100k**；在 512 envs × 64 = 32k 仍饱和（r25_b64k 2.42），说明 32k 仍不够。
- 可操作推论（待测）：rollout length 64→128（batch 32k，envs 不变）或 envs 512+rollout 128（batch 64k），或直接换更高吞吐的学习器（我们只有 MLX CPU）。

### §2.2.2 Reset 处理
> "The solution is to distinguish the two termination modes and augment the reward with the expected infinite sum of discounted future rewards in a time-out case."

- 对应我方：我们的 kit 由官方实现，terminations 与 timeouts 语义未验证；这是 R2-G01/G03 类门禁的候选点（执行器与终止语义），本轮不做。

## 可迁移性限制
- ANYmal 四足 + Isaac Gym GPU（20k robots，batch 1M），我方 duck 双足/双足步行、MLX CPU（35k steps/s）；"sweet spot batch 100k" 在 GPU 上可达，在我们这里需要 ~5-10 倍墙钟，属于**结构性算力差距**，不是配方差距。
- 论文的速度结论（4 分钟平地）与我们 sprint 的绝对时间无可比性，只有"batch/步数/终止语义"的规律可迁移。
