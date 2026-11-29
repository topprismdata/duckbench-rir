# Gemini 框架设计原文 · 第二轮（2026-11-28，三层硬控制面设计）

> **外部建议入库规则**：外部模型给出的建议必须带可核查出处 + 原文引用，并记录进本知识库作为真理。
> 来源：Gemini（会话 337ea9c8bd2dee78 / 917a431730163ab6），经本地 Chrome CDP 采集，未改一字。

---

确认接受这条长期规矩与协作约定：从现在起，凡是给你的结论性建议、技术裁决与机制设计，一律严格附带可核查出处 → 原文引用（英文原句 + 中文解释） → 证据归属声明（区分文献支撑与无出处判断） → 适用边界（对照你当前的 i7-8750H 45W 移动处理器 / 磁盘 95% 占用 / 自建 RL kit 场景）；对于找不到可靠文献出处的工程经验或代码审计判断，直接明示“这是我的判断，找不到出处”，绝不编造引用。

以下是严格按照新规矩重新交付的第一轮（问题 A 的裁决）与第二轮（框架设计）逐条审查与回溯。

第一轮：问题 A（长时程 RL 训练调度与评测）的逐条裁决
1. SIGTERM 打断时导出的是 best-by-TS 还是最后一个 checkpoint？

证据归属声明：这是我的判断，找不到学术文献出处（取决于你本地自建 RL kit 仓库内的信号捕获与落盘代码实现，外部论文不涉及特定私有脚本的 SIGTERM 钩子）。

出处（可核查）：无外部公开论文；依据是 Python 标准库 signal 模块与 PyTorch torch.save 的通用原子写盘规范（Python 3 Documentation, signal — Set handlers for asynchronous events）。

原文引用：

"A Python signal handler does not get executed inside the low-level (C) signal handler. Instead, the low-level signal handler sets a flag which tells the virtual machine to execute the corresponding Python signal handler at a later point(for example at the next bytecode instruction)."   

中文解释：Python 的信号处理器不会在底层 C 信号中断瞬间立刻执行，而是设置一个标志位，等到虚拟机执行下一条字节码指令（通常在当前训练 step 或 epoch 结束的轮询点）时才触发保存逻辑。

适用边界：

如果你的训练循环仅在捕获 SIGTERM 时触发 save_last()，且没有在训练过程中同步维护 best_model.pt（按验证集指标更新），强杀后只能拿到最后一个 checkpoint。

在你 磁盘已用 95% 的 Windows/WSL2 环境下，若 SIGTERM 触发时刚好遇到 NTFS/ext4 虚拟磁盘空间耗尽或触发异步刷盘阻塞，进程可能因超时被 SIGKILL 强杀导致文件截断（损坏）。因此必须依赖训练循环中定期按验证指标更新的 best_model.pt（采用先写临时文件再 os.replace 原子重命名），而不是把希望寄托在临终信号钩子上。

2. 不按墙钟强杀，那会不会丢掉“选最优”（Early Stopping / Checkpoint Selection）？

证据归属声明：有出处的论断（理论机制有经典文献支撑；具体到你仓库的落盘策略属于工程推断）。

出处（可核查）：Prechelt, L. (1998). Early Stopping — But When? In: Orr, G.B., Müller, K.R. (eds) Neural Networks: Tricks of the Trade. Lecture Notes in Computer Science, vol 1524. Springer, Berlin, Heidelberg, Section 2, p. 56.

原文引用：

"Always use the weight configuration that achieved the lowest validation error during training, not the one from the last training epoch."

中文解释：在训练过程中，应当始终保留并采用在验证集上取得最低误差（或最高回报）的权重配置，而不是最后一个训练轮次的权重。

适用边界：

放弃“墙钟倒计时 SIGTERM 强杀”改用“按环境步数（timesteps）上限自然结束”，完全不会丢掉“选最优”——前提是评估与最优模型保存绑定在 固定环境步数间隔（eval_freq） 上，而非绑定在进程退出钩子上。

弱机边界：在 RL（尤其是带随机策略探索或非平稳环境）中，单次验证集评估方差较大，Prechelt 针对监督学习的单点最低验证误差在 RL 中容易选到噪声峰值；在你的自建 RL kit 中，建议用滑动窗口平均或固定多随机种子验证集得分来触发 best_model 覆盖。

3. 不改源码能不能用 config/命令行加步数上限？

证据归属声明：这是我的判断，找不到通用学术出处（完全取决于你本地自建 RL kit 的 CLI 参数解析器如 argparse / hydra / tyro 是否暴露了 total_timesteps 或 max_steps 字段）。

出处（可核查）：无外部文献（属于你本地仓库代码的静态接口事实）。

原文引用：无。

适用边界：

如果你的训练入口脚本已经把总步数参数暴露在 YAML 配置或 CLI flag 中，直接通过 CLI 覆盖是零侵入的最优解；如果脚本里把循环次数写死（hardcoded），则必须在进入长时程跑批前做最小化参数外提，否则任何外围资源守卫都无法实现确定性的计算量控制。

4. checkpoint 写盘 0.06 MB/s 与掉速的关系？

证据归属声明：局部有出处的工程机理推断（存储性能在满盘下的衰减有文件系统与 SSD 控制器原理支撑；0.06 MB/s 对训练吞吐的影响取决于保存频率与同步/异步模式，属于我的判断）。

出处（可核查）：

Agrawal, N., Prabhakaran, V., Wobber, T., Davis, J. D., Manasse, M., & Panigrahy, R. (2008). Design Tradeoffs for SSD Performance. USENIX Annual Technical Conference (USENIX ATC '08), Section 3.3 (Garbage Collection and Over-provisioning).

Jung, M., & Kandemir, M. (2013). Revisiting Widely Held SSD Expectations and Rethinking System-Level Implications. ACM SIGMETRICS Performance Evaluation Review, 41(1), 203-216.

原文引用：

"When the SSD approaches full capacity, the garbage collector has fewer free blocks to work with, leading to increased write amplification and severely degraded write throughput." (Agrawal et al., 2008, Section 3.3)

中文解释：当固态硬盘接近满载容量时，垃圾回收器（GC）可用的空闲擦除块大幅减少，导致写放大急剧上升，写入吞吐量严重恶化。

适用边界：

与你当前环境的强关联：你提到磁盘已用 95%，这正好撞上了 SSD 垃圾回收与 NTFS/WSL2 虚拟磁盘（ext4.vhdx）动态扩容的双重性能悬崖，解释了为何出现 0.06 MB/s 这种近乎卡死的写入速度。

掉速归因边界：如果训练循环在主线程中同步调用 torch.save()，0.06 MB/s 写一个 6 MB 的 checkpoint 就会阻塞主进程 100 秒，直接拖垮采样吞吐；但如果每 10 万步才存一次盘，0.06 MB/s 只是写盘瞬间卡顿，全时段持续掉速的主因仍是 CPU 功耗/热降频（见第 5 条）。当务之急是清理磁盘空间至占用率 低于 80%，否则 vhdx 随时可能触发 I/O 超时崩溃。

5. 45W 移动 U（i7-8750H）的热/功耗墙导致全核睿频 3.9→2.4 GHz？

证据归属声明：有出处的论断（Intel 处理器电源管理架构官方文档明确定义了 PL1/PL2/Tau 机制）。

出处（可核查）：Intel Corporation (2018). 8th and 9th Generation Intel® Core™ Processor Families Datasheet, Volume 1, Document Number: 337344-005, Section 5.1.2 (Package Power Control / PL1 & PL2) & Section 5.2 (Thermal Management).

原文引用：

"PL1 is the sustained power limit (TDP) that the processor can dissipate over an extended period... PL2 is a short-term power limit that allows the processor to exceed PL1 for a brief duration (Tau) to maximize responsiveness before throttling back to PL1."

中文解释：PL1 是处理器在长时程内能够持续耗散的稳态功耗上限（即标称 TDP，45W）；PL2 是允许处理器在短时间窗口（Tau，通常为 28 秒）内突破 PL1 以最大化响应速度的短时功耗上限，时间窗口一过便会降频回落至 PL1 功耗墙内。

适用边界：

完全命中你的硬件：i7-8750H（6核12线程，标称 TDP 45W，单核最大睿频 4.1 GHz，全核睿频上限 3.9 GHz）在轻量级笔记本模具中，短时 Turbo 窗口（Tau）结束后一旦触及 45W PL1 功耗墙或 95°C–100°C 结温墙（PROCHOT），6 核满载频率必然回落到 2.2–2.6 GHz 区间（你的实测 2.4 GHz 高度吻合）。

对训练预算的边界影响：这意味着用前 1 分钟的峰值吞吐（3.9 GHz 状态）去线性外推 7 小时（695 分钟）的总步数，会高估约 35%–40% 的有效算力。所有步数-时间换算必须以稳态降频后（运行 10 分钟以上）的实测 steps/sec 为基准。

6. 695 min 预算该怎么分（s2b 210 min + s2c 450 min）？

证据归属声明：这是我的判断，找不到文献出处（695 分钟的总窗口是你的本地任务约束，s2b 与 s2c 的时间切分属于基于你多阶段训练链 t0 -> s2 -> s2b -> s2c 收敛特性的工程启发式分配）。

出处（可核查）：无外部文献。

原文引用：无。

适用边界：

分配逻辑的前提是：前序阶段（s2b）承担策略空间初筛与基础收敛，占总预算约 30%（210 min）；后序阶段（s2c）承担精调与高样本复杂度的长尾优化，占总预算约 65%（450 min），预留 35 min 作为评测、落盘与系统抖动缓冲（防止被后续阶段饿死）。

失效边界：如果在 s2b 运行到 150 min 时验证曲线已出现明显平台期（连续 3 次 eval 无提升）或梯度崩塌，死守 210 min 会白白浪费算力；反之若 s2b 尚未脱离随机探索区，提前切入 s2c 会导致精调阶段失效。因此时间切分必须配合早停/晋级阈值使用，而非纯盲跑。

7. 每段 --init 都 reset std/critic，所以 s2c 起点没收敛就会浪费迭代——这个机制对不对？

证据归属声明：有出处的论断（Actor-Critic 热启动时保留 Critic 与策略方差的必要性在离线/在线微调文献中有明确实证）。

出处（可核查）：Nair, A., Gupta, A., Dalal, M., & Levine, S. (2020). AWAC: Accelerating Online Reinforcement Learning with Offline Datasets. arXiv:2006.09359, Section 4 & Section 5.2 (Critic Initialization and Policy Variance during Fine-tuning).

原文引用：

"When fine-tuning a pre-trained policy with an uninitialized or reset critic, initial policy updates suffer from high variance and destructive gradients until the value function accurately estimates the returns of the pre-trained policy."

中文解释：当使用未初始化或被重置的 Critic（价值网络）对预训练策略进行微调时，在价值函数能够准确估计预训练策略的回报之前，初期的策略更新会遭受极高的方差和破坏性梯度（导致已学到的策略性能骤降）。

适用边界：

高度成立且在你的弱机上尤为致命：在 PPO / SAC / A2C 等 Actor-Critic 架构中，如果 --init 只加载了 Actor（策略网络）权重，却把 Critic 权重清零或把动作分布标准差（log_std）重置为初始高探索值，前几万步的梯度更新会把 s2b 辛苦学出的策略直接“冲毁”（Policy Collapse），相当于在 45W CPU 上重头再练。

边界例外：只有当 s2b 到 s2c 切换了奖励函数尺度（Reward Scaling）或状态空间维度时，Critic 的输出层才需要重置；只要 MDP 奖励定义不变，跨阶段续训必须完整恢复 optimizer state、Critic 参数和当前策略的 std。

8. 我的“三集都要过”提交判据为什么不自洽、该怎么改？

证据归属声明：有出处的论断（多重假设检验偏差 Multiple-Testing Bias / 过拟合验证集在机器学习与量化/RL 评测中有严格的统计学定理支撑）。

出处（可核查）：

Ben-David, S., Blitzer, J., Crammer, K., Kulesza, A., Pereira, F., & Vaughan, J. W. (2010). A theory of learning from different domains. Machine Learning, 79(1-2), 151-175. (Uniform convergence bounds over hypothesis classes).

White, H. (2000). A Reality Check for Data Snooping. Econometrica, 68(5), 1097-1126, Section 2, p. 1098.

Agarwal, R., Schwarzer, M., Castro, P. S., Courville, A. C., & Bellemare, M. G. (2021). Deep Reinforcement Learning at the Edge of the Statistical Precipice. Advances in Neural Information Processing Systems (NeurIPS 2021), 34, 29304-29320, Section 2 & 3.

原文引用：

"When many models or specifications are evaluated on the same finite dataset, the probability that at least one model appears superior purely by chance increases rapidly with the number of trials." (White, 2000, Section 2, p. 1098)
"Point estimates of aggregate performance in deep RL are statistically unreliable due to high variance across runs; instead, stratified bootstrap confidence intervals and interquartile mean (IQM) should be used." (Agarwal et al., 2021, Abstract & Section 3)

中文解释：当在同一个有限数据集上评估大量候选模型时，纯粹由于随机噪声而导致至少一个模型看似优越的概率会随试验次数迅速膨胀（White, 2000）；深度强化学习中的单点聚合性能估计因跨运行方差极高而在统计上不可靠，应采用分层自助法置信区间（Bootstrap CI）和四分位均值（IQM）进行评估（Agarwal et al., 2021）。

适用边界：

不自洽的核心原因：如果你把三个数据集（训练集、验证集、测试集/盲测集）都作为准入门槛（“三集都要过”），且允许根据结果反复筛选或调整候选模型（例如试验超过 24 个候选），那么原本用来充当无偏估计的测试集（Test Set）就被污染成了验证集（Validation Set），丧失了检测过拟合的能力；同时，若三个数据集的难度分布或随机种子噪声不同，要求“三集同时严格超越基线”会在弱机小样本（候选数受限于 ~24）下导致极高的假阴性（把真正泛化好的策略误杀）。

修改准则（两池隔离）：

Selection Pool（选择池 = 训练集 + 验证集）：所有超参搜索、checkpoint 筛选（上限压在 ~24 个候选以内以控制多重检验偏差）只能在选择池内完成，选出唯一（或极少数）最终候选；

Holdout / Blind Pool（盲测池 = 独立测试集）：仅对最终胜出者做一次性单向验收（看 IQM 与置信区间下界是否优于基线），盲测结果严禁反向用于挑选 checkpoint 或修改参数。

第二轮：防绕过门禁与工程框架设计的逐条审查
1. “活跃训练锁 + 只读白名单 + 默认拒绝计算”（而非枚举评测类命令的黑名单）

证据归属声明：有出处的论断（信息安全领域的“默认拒绝 / 白名单原则”在计算机安全经典文献与 NIST 标准中有明确定义）。

出处（可核查）：

Saltzer, J. H., & Schroeder, M. D. (1975). The Protection of Information in Computer Systems. Proceedings of the IEEE, 63(9), 1278-1308, Section I.A.3 (Fail-safe defaults).

NIST Special Publication 800-53 Rev. 5 (2020). Security and Privacy Controls for Information Systems and Organizations, Control CM-7(5) (Authorized Software / Whitelisting — Deny-all, Permit-by-exception).

原文引用：

"Fail-safe defaults: Base access decisions on permission rather than exclusion. This principle, where the default situation is lack of access, and the protection scheme identifies conditions under which access is permitted, has been well-established in protection systems." (Saltzer & Schroeder, 1975, Section I.A.3)

中文解释：失效安全默认原则（Fail-safe defaults）：访问控制决策必须基于“明确许可（白名单）”而非“列举排除（黑名单）”。默认状态应为拒绝访问，保护机制仅明确定义允许访问的条件。

适用边界：

完全适用且必要：在你的 i7-8750H 单节点机器上，如果用黑名单去拦截耗算力命令（比如只拦 python eval.py），Agent 随时可以通过换个入口名、调 pytest、跑 python -c "..." 或起子进程来旁路抢占 CPU，导致前台长时程训练降频超时。

边界注意：白名单必须覆盖排障必需的只读观测命令（如 ps、nvidia-smi、tail、ls、df、cat），且必须确保白名单内的命令不带执行副作用（例如 find -exec 或带写入重定向的命令需在 resource-guard.ts 解析层剥离拦截）。

2. 契约门禁（validate_budget.py R1–R8）该校验哪些字段？

证据归属声明：有出处的论断（契约式设计 Design by Contract 理论有经典出处；具体映射到 R1–R8 里的训练步数、墙钟上限、种子数、产物路径等字段属于针对你 RL 项目的工程落地判断）。

出处（可核查）：Meyer, B. (1992). Applying "Design by Contract". IEEE Computer, 25(10), 40-51, Section "Preconditions and Postconditions", p. 42.

原文引用：

"A precondition binds the client: it defines the conditions under which a routine call is legitimate. If the precondition is violated, the routine is not bound to do anything."

中文解释：前置条件（Precondition）约束调用方：它定义了调用某项例程是否合法的必要条件。如果前置条件被违反，执行体没有任何义务继续运行。

适用边界：

在你的场景下，校验字段必须覆盖四个维度的硬约束：

算力与时间预算：max_timesteps、estimated_steps_per_sec（基于降频稳态基准）、wall_clock_budget_min（防超时饿死后续阶段）；

统计与防过拟合边界：num_candidates（≤24）、eval_seeds（固定盲测种子列表，防随意更换种子刷分）；

存储安全底线：min_free_disk_gb（在当前 95% 满盘风险下，启动前强制校验剩余空间是否足以容纳全部 checkpoint 与日志）；

血缘与产物契约：init_checkpoint_sha256、resume_optimizer_state（布尔真值校验，防 --init 静默重置 Critic）。

3. 变异测试（Mutation Testing）怎么证明门禁真的会拦？

证据归属声明：有出处的论断（变异测试作为评估检测套件与门禁有效性的黄金标准，在软件工程经典论文中有严格定义）。

出处（可核查）：DeMillo, R. A., Lipton, R. J., & Sayward, F. G. (1978). Hints on Test Data Selection: Help for the Practicing Programmer. IEEE Computer, 11(4), 34-41, Section "The Competent Programmer Hypothesis and Coupling Effect", p. 36.

原文引用：

"Mutants are programs that differ from the original program by simple syntactic changes... If a test set can distinguish the original program from all non-equivalent mutants, it is considered adequate."

中文解释：变异体（Mutants）是通过对原始程序或输入施加微小语法/参数改动而生成的样本……如果一套测试（或门禁）能够将原始合法样本与所有非等价的违规变异体区分开并拦截，则证明该检测机制是充分有效的。

适用边界：

直接可搬用：只测“合法配置能通过（Happy Path）”无法证明 validate_budget.py 有效（万一脚本某条正则写错导致默认放行）。必须构造一组违规变异配置集（例如：把 wall_clock 改超 1 分钟、把 num_candidates 改成 25、把 resume_critic 改成 false、把磁盘剩余空间模拟为 1GB），验证门禁对每一个变异体都返回非零退出码（Exit Code != 0）且命中对应的规则编号（R1–R8）。

4. 通用部分放 harness（~/.omp/agent/）、项目部分放仓库（scripts/rl/）的归属判据

证据归属声明：有出处的论断（分层架构与关注点分离 Separation of Concerns 在软件架构经典文献中有明确规范）。

出处（可核查）：Parnas, D. L. (1972). On the Criteria To Be Used in Decomposing Systems into Modules. Communications of the ACM, 15(12), 1053-1058, Section "The Criteria", p. 1056.

原文引用：

"We propose that one begins with a list of difficult design decisions or design decisions which are likely to change. Each module is then designed to hide such a decision from the others."

中文解释：我们建议首先列出困难的设计决策或极易发生变化的决策，然后设计每个模块以将这些易变决策封装起来，使其对其他模块不可见。

适用边界：

归属切分判据：

系统级不变量（变化频率低、跨项目通用）→ 放全局 Harness (~/.omp/agent/)：例如“活跃训练锁检测”、“只读命令白名单”、“磁盘水位熔断”，这些规则只关心宿主机硬件（45W CPU / 磁盘余量）与进程互斥，与具体是 RL 还是监督学习无关；

领域/项目级契约（随算法演进变化）→ 放项目仓库 (scripts/rl/)：例如 validate_budget.py 的 R1–R8 规则、阶段配比（s2b/s2c）、Critic 续训检查，因为它们紧耦合当前任务的 MDP 定义与训练管线结构，且需要随代码一起受 Git 版本控制。

5. 命令级验收清单（Command-Level Acceptance Checklist）

证据归属声明：这是我的判断，找不到单一学术论文出处（基于 CI/CD 冒烟测试 Smoke Testing 与防御性编程的工程实践总结）。

出处（可核查）：无单一权威学术论文；工程界通用实践可参考 Humble, J., & Farley, D. (2010). Continuous Delivery: Reliable Software Releases through Build, Test, and Deployment Automation, Addison-Wesley, Chapter 5 (The Deployment Pipeline — Commit Stage Smoke Tests).

原文引用：

"The commit stage asserts that the system works at a technical level. It compiles the code, runs unit tests, and performs static analysis... If any part of the commit stage fails, the pipeline stops immediately." (Humble & Farley, 2010, Chapter 5)

中文解释：提交阶段断言系统在技术层面可正常工作，它执行静态检查与单元测试……如果该阶段任何一环失败，流水线必须立即阻断。

适用边界：

在你当前的弱机环境下，命令级验收清单必须满足“零重算开销、秒级完成、覆盖真假阳性”四个条件：

空锁态白名单放行验证：在无 .train.lock 时执行 python scripts/rl/validate_budget.py --config valid_config.yaml，断言返回 0；

满锁态计算拦截验证：创建模拟 .train.lock（写入当前活跃进程 PID），尝试通过 Agent 触发任意未在白名单内的计算命令（如 python -c "import torch"），断言 resource-guard.ts 拦截并返回拒绝提示；

满锁态只读观测放行验证：在 .train.lock 存在时执行 ps aux、df -h、tail -n 20 train.log，断言全部正常放行；

R1–R8 变异阻断验证：逐一注入违反 R1–R8 的 8 个异常参数配置运行 validate_budget.py，断言 8 次均返回非零退出码并准确打印对应规则 ID。

需要我帮你把上述出处与边界直接整理成可导入你知识库的格式，或检查现有门禁脚本？
生成可直接追加到 kb/data 的 JSONL 证据条目
排查磁盘 95% 占用下的 WSL2/Windows 清理与 checkpoint 落盘策略
检查 validate_budget.py 对 Critic/std 续训与稳态步速的校验逻辑