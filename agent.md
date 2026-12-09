# Round 6 执行计划（持久记录）

> 本文件是 Round 6 已批准执行计划的持久副本。正文以本文件与 `local://round6-execution-plan.md` 一致；若不一致以后者为准并以 issue 报出。
> 执行采用 Superpowers `executing-plans`：同一比赛环境串行执行，复用现有 checkpoint、TS 评测和知识库；任务状态用 omp todo 维护。
> 更新时间：2026-12-02。

## 运行环境备忘（持久，勿忘）

- **browser-relay 端口是动态的，绝不硬编码 9224。** `omp browser-relay` native host 每次监听随机端口（本轮 49374；历史变过 9224、56982 等）。要驱动用户 Chrome 前，先 `lsof -nP -p <omp browser-relay 的 pid>` 找出它当前监听的 TCP 端口，再用该端口/`app:'relay'` 连接。pid 从 `ps aux | grep "omp browser-relay"` 取。
- relay 要连上 Chrome 的 CDP 才能干活。若报错 `Nothing serves the omp browser relay at http://127.0.0.1:9224: Chrome is not running with the omp extension`，说明 Chrome 没开或没装 omp 扩展——这不是端口问题，是 Chrome 端没就绪。先确认 Chrome 开着且装了 omp 扩展，再谈连接；不要反复重试同一个端口。
- 18789/18791/18792 上是 OpenClaw，不是 GPT relay，别搞混。

**目标**：向五榜冠军推进。先把已通过独立门禁的 Sprint S-N1 送上官方榜，再用固定对照和独立评价筛选新候选；不把训练池提升或本地等级估计写成官方成绩。

**环境及边界**：`/Users/guohongbin/1-Projects/duckbench-rir`；训练从 `duck-rl/` 用 `.venv/bin/python train.py … --detach` 串行跑，记录退出码、实际后端、train_s、wall_s、steps、PPO 更新和选中工件。训练期主会话只读日志、知识库和比赛资料，并与指定 GPT 会话沟通；不并跑 sim、eval、du 或另一臂。保持所有现有官方提交、不公开权重、不触碰 `FINAL-CANDIDATE-LOCK.json`。首批批准上限 160 有效训练分钟，条件上限合计 240（不是必须花完）；Raft 0。计划获执行权限后，符合下列合同的训练不再单独请示。

## P0 — 冻结事实、工件与判据

- 写 `/tmp/round6-p0-record.md`，把五轮评审、实际提交命令、选池规则和冻结阈值关联到各实验。登记 `duck-rl/submissions/` 下工件，拒用同名 `home/runs/` checkpoint 替代。保留完整 SHA-256：`r35_sumo_hard_40/ckpt.pt` `eac5f88d…`；`r35_sumo_hard/ckpt.pt` `612d915d…`；`r35_sumo_m1/ckpt.pt` `6208c0da…`；`r35_sprint_w30/ckpt.pt` `c63e2eea…`；`r35_sprint_sn1/{ckpt,last}.pt` `248b09b8…`；`r17_w741/ckpt.pt` `23a4c104…`；`r35_saucer30b/ckpt.pt` `2605e2ae…`。同时冻结真正被加载/上传的 `submission.json`、`program.json`、MLP JSON/BIN 及 resume sidecar 的哈希；checkpoint 哈希不能证明对手 MLP 身份。
- M1 局部 111.5 vs 86：+25.5 pts；87.11% 是得分率，不是胜率；TS 的 0.953 pts/round 是另一评测。105.77 min 是带血缘账面时间，不是一次 105.77 分钟的训练请求；本次 `train_s=2401.7`、11,952,128 steps、1,459 更新。BT 是模型估计，不是官榜。
- 选择池 S：Sprint 8–71；Wheel/Saucer 8–39。Sprint H6=640–703、F6=768–831 已做本地未使用检查，登记后才评价。Wheel/Saucer 使用同号但按赛事隔离，由 P0 对 run/KB 检查确未用于该赛事挑选后冻结；冲突则先按 896–959/1024–1087 顺序取首对未用池并记录，禁止根据得分换池。候选在看 H/F 前冻结，F 不能反向选 checkpoint。S-N1 的旧 H/F 仅作为已观测晋级依据，不称新候选盲测。
- Wheel v2：`home/scenes/wheel.json` 指定 `wheel_turns`；`metrics.py:208–221` 取 `max_so_far(abs(signed net turns))`；因此 `w_metric*dmetric/0.02` 奖励**任一方向的历史最远进展增量**，不是 signed delta，也不是峰值 rpm。官方以任意方向满一净圈计时。原现存 `rim` 是有方向的轮速代理；新项只能称为直接角位移增量的增量贡献实验，不能说此前没有方向性奖励。留档并把更正送 GPT；如不能证明该新项与现有 `rim` 的输入/裁剪/时间聚合确有区别或官方/TS 口径不一致，P4 训练 BLOCKED，保留诊断。

## P1 — 一次性提交 S-N1

- 从仓库根设置 `DUCKBENCH_HOME="$PWD/../.duckbench-home"`，用 `sources/dbcli/node_modules/.bin/duckbench`。先 `whoami` 确认为 `topprism`，核对 frozen bundle 与既有回执，禁止已发工件重复发。执行一次 `duckbench submit sprint duck-rl/submissions/r35_sprint_sn1/submission.json --agent-model lm-studio/Inkling-2-Mini-oQ3e-mtp --agent-harness omp --train-model lm-studio/Inkling-2-Mini-oQ3e-mtp`；不加 `--publish-weights`。`simulate`/`runs sync` 都不能代替 ranked submit。若请求结果不明，查结果或榜单，不重发；若拒绝，保存错误并用其余已放行实验推进。
- 保存 attempt ID、`result` 及 `leaderboard sprint` 输出。分开报告隐藏种子的官方 best-12/24 和当前榜位；候选不是新最佳时不改写既有最佳。

## P2 — Sumo 对手组合消融

- 直接复用 `configs/e4/sumo_hard.py` 与 `train.py --set 'OPPONENT=[…]'`，不复制奖励配置；`EVAL_OPPONENTS=["house:medium","house:hard"]` 只用于训练中 checkpoint 选择。M2 对手槽顺序 `house:medium, house:easy, submissions/r35_sumo_hard, submissions/r35_sumo_m1`；M3 只将第二槽换 `house:hard`。各槽权重 0.25，共用 seed 101、`--init submissions/r35_sumo_hard_40/ckpt.pt`、`--learner cpu`、同 worker 配置、40min 硬上限、不同新 label，先 M2 后 M3；核对 `log.jsonl:by_opponent` 为逐已结束回合计数（不写成 reset 采样总数）。
- 使用相同剂量选点评估训练配方：历史 M1 首次 MLX 更新崩溃后转 CPU，不能只看最终后端便称严格同后端。现有 `train.py` 没有可用 CLI steps 参数，保留相同环境步数网格的 checkpoint（`--ckpt-every 250000`，同 8192 batch 网格；确认训练器实际文件保留），以不超过 M1 11,952,128 步且三臂均有的最大相同固定网格点比对；另报告独立试验的选中候选与实际训练剂量。若原 M1 与 CPU 两臂无法匹配，且等剂量因果结论会改变下一轮选择，补 M1-C（同配方、100% hard、CPU、40min 上限）；未实现匹配则只报告各臂独立表现，不做因果归因。不得拿增量分钟或 fallback 后标签替代剂量。
- M-D0：冻结 M0（`r35_sumo_hard_40`）与 M1 的 TS 对局。House 档单列，medium/hard 等权。竞争池仅使用合规可运行、身份哈希固定、与训练列表和 init 不同的竞争策略，至少 2 个；首选官方公开权重、按当前榜位从高到低取前两个兼容 Sumo v3 对手，不使用私有策略、历史 A/B 或 House 冒充。固定两策略各 50%、同 seed 的两侧赛位；H 用 640–703、F 用 768–831，若 TS 本身已交换赛位不重复计数。对当前 M0 及 M1 基准分别比较；G1 竞争 H 提升 ≥0.05，G2 配对 95% CI 下界 >0，G3 House 差 CI 下界 ≥−0.05，G4 竞争 F 点估计 >0，G5 自出界与异常终止率各增加不超过 0.05（自定上限；分开计数，不丢异常回合）。按种子为簇共同重采样，保留对手与赛位配对、固定权重、10,000 次 seed=0。候选在看 F 前选定，优先 H 点差最高，通过全部门禁才晋级。无两份合规竞争工件、无自出界/异常字段或无完整同侧数据 = 对应门禁 `NOT_RUN/BLOCKED`；允许记录 House 结果，不给晋级。若官方新 duel entry 会替换现有活跃策略，则不自动提交，不能以新成绩名义绕过保留旧提交的要求。

## P3 — Sprint 真续训

- S-N2a：保持 `configs/e4/sprint_sn1.py`（`w_smooth=0.1`），新 label、seed 1202、`--resume submissions/r35_sprint_sn1/last.pt --minutes 20`。执行日志必须证明恢复了 critic、optimizer 和 LR，不是仅恢复权重；如随机/环境进程重建，明确不是逐步可复现同一轨迹。未经证明不能写成完整状态续训。
- 在 S 按 best-half 比 S-N1：点差 ≤−0.004 s、0 DNF 才允许 S-N2b 继续 20min；若 N2a 的 best 与 last 不同，用保留的 last+optimizer 续训并报告差异，不用 best 称续训。P6 只冻结一份 S 池最优有资格工件；H6/F6 均要求对 S-N1 best-half ≤−0.004 s、配对 CI 上界 <0、0 DNF。

## P4 — Wheel 定标与严格对照

- W-E0：读取已有 W-N1 和 r17_w741 的 8–39 TS 原始结果（缺原始结果时标记，勿伪造）；复算 paired best-half。10,000 次共抽同一 seed、各自排序求最快半数、再相减；轮赛 DNF=15 s，同时单列 DNF，用完整 seed ID 集和唯一性约束，不能用 `r31/paired.py` 的默认交集误判缺种子。W-N1 保持不晋级，均值 CI 不当作 best-half CI。
- W-D2：确认活跃 wheel v2、用固定 `r17_w741` 在 8–39 采训练同口径逐 tick 轨迹，冻结 trace 与策略哈希。`g=Δprop_turns`，episode 起始用 reset 时真实角度；program skip 时累计到该次 action step 末，不跨 episode。参考项是 `20*dmetric/0.02`，先按 trainer 实际 reward 积分单位核对；按 per-step 同一权重聚合计算 `c=0.2*mean(abs(r_reference))/mean(abs(g))`。验证轴符号、正转为正/反转为负、静止为零、跨 ±π 不跳、reset 不串、零系数与 W30 行为和 term totals 等价；分母 ≤1e−8 turns/step 或量纲/trace 无法验证则禁止训练。另读反转率、轮速和滑移数据；不声称其可从只有赛果的文件推出。
- 需要新增代码时，在 `duck-rl/duck_rl/env.py` 仅为启用该 Wheel 实验的 env 提供 `dprop_turns`，从 step 前后无包角位移直接差分；`duck-rl/configs/e4/wheel_signed_progress.py` 从 `wheel_w30.py` 保持所有参数，只在非零 `SIGNED_PROGRESS_COEF` 时加该项；不改变其他赛事或默认奖励。用最小定向测试验证上述行为及 program skip。两臂均 `--init submissions/r17_w741/ckpt.pt --seed 1201 --minutes 20`，后端/worker/step 网格一致，W-C2 系数 0、W-N2 冻结数值；用最大共同步数的权重做机制比较，单独登记预算上限处策略。
- 优先沿用能找到的 Wheel 历史预注册幅度；若确无历史门槛，本案自定 1% 相对 best-half 改善（减少至少冻结基准的 1%，不是根据 W-N1 的 39ms 反推），H/F 分别成立，配对 CI 上界 <0，0 DNF。对 W-C2 和相同 TS 池的现有 Wheel incumbent 均需通过；官榜 5.248 s 不可直接和 TS 诊断数比较。

## P5 — Saucer 原配方；Raft 不训

- 确认 `configs/e4/saucer_gentle.py` 与 K07 收益路径一致，证明 1204 未用；若已用改为从 1205 起首个未用并在看新结果前登记。A-N2a `--init submissions/r35_saucer30b/ckpt.pt --minutes 20`。它是从 K07 best 新开优化器，不称完整续训。先用 S 池相对 K07 的 TS 同口径峰值 rpm；实质性界值沿用已冻结门槛，如无则自定 ≥0.10 rpm，且当赛次的配对 95% CI 下界 >0，才从 A-N2a `last.pt` + 匹配 optimizer `--resume` 追加 20min。独立 H/F 晋级沿用同一幅度与 CI；每个 seed 使用官方/TS 的评分字段、按官方 best-half 聚合，不使用单次最大值冒充排行榜口径。A-N1 保留 BLOCKED/ABORTED，不提交，不增加峰值项。
- Raft 保留 1764 官方策略，0min，不换奖励、不排位。只读现有强对手比赛轨迹；证据足够时区分落水类型及分母；若没有强对手数据，记录缺口，不用 House 结果外推。

## P6 — 独立确认、回执、知识库

- 每个候选先锁 ID、实际推理模型、规则版本/world、基准与 bootstrap seed；同池一致性、DNF 或异常门禁缺证据均不可 PASS。所有 H/F 原始结果、审计、分臂 dose 和官方回执分开归档。Solo 只提交通过门禁且未提交过的新工件，遵守每日限额和已有工件保护；重复、提交超时或不明确回执一律不自动重发。
- 每个后台训练间隙，用已授权的 ChatGPT relay 会话核查知识库中的负结果与 GPT 的竞品/论文建议，重点送审 Wheel 活跃指标更正、Sumo 非 House 对手可得性和后端比较；GPT 的来源/数字先独立核验。保持已完成的五轮评审记录，不把多发几条消息当作追加批准。
- 写 `kb/K37-…` 和对应评估/关系记录，按 `scripts/kb/validate.py` 做一次校验。最终按赛事列榜位、官榜变化、local/official 区别及 PASS/FAIL/INCONCLUSIVE/BLOCKED；不承诺本轮实现五榜 #1。
