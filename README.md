# duckbench-rir — DuckBench 机器人运动智能研究（R0–R6）+ 长周期工程方法论

研究工作区：**平台取证 → 训练方差 → 知识继承 → 知识迁移 → 知识组织 → 命令条件化 → 可审计的方法框架**。

## 📖 毫无保留开放（这是我们成立的前提）

**本仓库全部内容——方法论、代码、知识库、全部比赛与实验结果、逐轮设计史——全部公开，零保留。** 没有任何被隐藏的内容，供任何人自由复现、再提交、审计。

| 开放范围 | 内容 | 在哪 |
|---|---|---|
| **方法论** | 全 52 份 kb 文档（K01–K53，编号有缺口）、知识本体、10 轮批判性评审记录 | [`kb/`](kb/)、[`papers/methodology-sop.md`](papers/methodology-sop.md) |
| **代码** | DuckBench RL kit（三处最小补丁）、训练器、门禁脚本、知识库查询/校验 | [`duck-rl/`](duck-rl/)、[`scripts/`](scripts/) |
| **结果** | 每一轮的官方比赛成绩、训练产物、失败与证伪记录 | [`r0/`](r0/)–[`r35/`](r35/)、[`kb/`](kb/) |
| **许可** | **Apache-2.0** — 可商用、可再分发、可修改 | [`LICENSE`](LICENSE) |

**被 `.gitignore` 忽略的东西，不是被隐藏——是"可再生"：** 47G 训练产物（`home/`）、`submissions/`、`.venv/`、CLI 包（`sources/`）都是运行时状态，**方法论本身不依赖它们**——任何人按下方「复现要点」`duckbench` 一行命令就能重建。它们留在本地只是为了本地训练快、本地复现准；公开仓库里只需方法论与代码。

如果你想审计我们，不必提问、不必索要：**直接 `git clone`，`scripts/kb/query.py support <CLM>` 从任何一条结论顺着证据链走到被测的 JSON 文件。** 这就是"毫无保留"——可信度由你可复现性决定，不由我们的声明决定。

## ⭐ 先读这四份（要复用这套方法论的 Agent 从这里开始）

| 文档 | 面向谁 | 内容 |
|---|---|---|
| [`AGENT_INSTRUCTIONS.md`](AGENT_INSTRUCTIONS.md) | **要复用本仓库的 Agent** | 规范的唯一来源在哪、四种内容的约束力、强制清单、BEFORE_EXPERIMENT 流程、拒答条件、禁止事项 |
| [`sop-package/`](sop-package/) | 机器 | **规范的唯一来源**（manifest + `rules/*.yaml`）；正文与它冲突时以它为准 |
| [`papers/methodology-sop.md`](papers/methodology-sop.md) | 研究者 / 审稿人 | 方法论文：约束 → 可审计知识账本 → 可执行规范 → 结果 → **如何知道我们错了** → 适用边界与失效条件 |
| [`papers/gpt-methodology-review.md`](papers/gpt-methodology-review.md) | 研究者 | 与 GPT 的十轮批判性评审逐轮记录（含它自己被修正的两条建议，以及**本附录自身的两次采集失败**） |

**当前战绩**：Steps **#2**（4.667 s，record 4.106；11-29 曾以 5.234 s 登顶，attempt `po1f7ho7z8i4`），Saucer **官方 #1 冠军**（65.36 rpm，attempt `ibsyzm3swq0w`）——两条榜单均由本仓库的链在本机（i7-8750H CPU-only）重建并提交；榜位相对其他选手的实时提交，非相对自身历史。
**注意**：榜一**不是**方法论被验证的证据——两者在账本里是两条独立 Claim，后者状态为 `NOT_ESTABLISHED`（见方法论文 §7 的 F1–F5 证伪协议；校验器 R10 禁止用榜位单独支撑它）。

## 当前状态（2026-12-04）

- **竞赛**（8 项全上榜）：**Steps #2**（4.667 s，record 4.106；11-29 曾以 5.234 s 登顶）、**Saucer #1 官方冠军**（65.36 rpm，K43）；WC #3、Sumo #8、Wheel #5、Wobbly-raft #4。
- **方法论**：约束 → 可审计知识账本 → 可执行规范 → 结果 → 如何知道我们错了。
- **知识账本**：**516 实体 / 449 关系 / 0 校验错误**（2026-12-26 合并 3 对大小写重复 LIT + D8 候选入库 4 条（TRPO / Isaac Gym / MuJoCo Playground / Eureka）+ 预算治理 DEC:P1-budget-raise-8400 后 validate）；证据链可从结论一路走到被测文件（`scripts/kb/query.py support <id>`）；全库审计框架见 [K58](kb/K58-audit-protocol.md)（`python3 scripts/kb/audit.py`）。在线核验/漏论文探测：`python3 scripts/kb/lit_audit.py`（需 `OPENALEX_API_KEY`；设计 docs/specs/2026-12-26-kb-audit-v2-online-design.md，计划 docs/plans/2026-12-26-kb-audit-v2-online.md）。
- **信念层（2026-12-26）**：每条 Claim 附二项主观意见 ω=(b,d,u,a) 与投影概率 p（`scripts/kb/belief.py` →
  `kb/generated/belief.json`，GRAPH.md 内联 p/u；模型与文献依据见 [K33 §11](kb/K33-robot-simulation-knowledge-system.md)）；
  「知道不确定」本身可查询——`known_unknowns` 给出最高不确定 Claim 排名；谦逊地板 u≥0.2（永不宣布 100% 确定）；负向门禁 13 → 17 条。
- **两本账**：**MLflow**（`mlflow.db`，SQLite 后端）记**运行**（params/metrics/artifacts，本链 4 段已回填）；**知识账本**（`kb/data`）记**知识**（结论/证据链/适用范围/哈希）。MLflow 里不放 Claim；墙钟的权威仍是预算台账。
- **机器化机制**：算力契约 R1–R8（8 个变异体全被拦）、运行时资源锁、诚实性 TTSR、外部建议政策 R9、主张分离 R10、引用真伪审计、全分布报告（尾部风险）。
- **最新三篇**：
  - [K43](kb/K43-saucer-a5-official-champion-2026-12-04.md)：Saucer a5 以官方 65.36 rpm **登顶**（rank 1 of 6，反超前榜 quacker-yyc +0.94 rpm）——冻结基线、配对 bootstrap、双侧 95% CI。
  - [K41](kb/K41-round6-gate-results-2026-12-03.md)：Round 6 全部门禁结果（Steps 0.72 head_pitch vs 0.6、Saucer 峰值增量、Wheel w15→w30、Sumo M1、Wobbly-raft）。
  - [K40](kb/K40-steps-abstract-mechanism-2026-12-03.md)：Steps 抽象机制。
- **未建立**：方法论是否真的改善了决策质量（M0/M1/M2/E 盲评对照尚未执行）。

## 历史阶段（R0–R6 研究档案，2026-11-27 冻结）

- 已完成：R0、R1/E1、R2、R3/E3、R4/E4、R5（E2）、R6/E2.1。
- 累计纯训练：**205 分钟**（kit 预算账本 224.38 min，含 preflight/探针）。

## 时间线

| 阶段 | 结论 | 报告 |
|---|---|---|
| R0 | 平台纠正（duckbench.app）、执行器 XL330、头命令 EMA、BAM pin | `r0/` |
| R1/E1 | sprint 5×5 min：3.77–4.36 s，sd 0.234 s | `r1/E1.md` |
| R2 | 三项门禁 PASS（限工况） | `r2/G01.md`–`G03.md` |
| R3/E3 | warm-start 192/192 vs scratch 0/192 | `r3/E3.md`、`r3/R31.md` |
| R4/E4 | run-forward 3.31 s 最优；sidestep 部分迁移 vs scratch 0 | `r4/E4.md`、`r4/RECIPE-CHECK.md` |
| R5/E2 | 跨步态拼接退化；节点拆分非中性 | `r5/R51.md` |
| R6/E2.1 | T1 低速 +13.5%（n=3）；T2 无额外收益；**Saucer 登顶 65.36 rpm** | `r5/E21.md`、`kb/K43` |

综合：`r6/SYNTHESIS.md`；结论边界：`r6/CLAIM-BOUNDARIES.md`。

## 目录

- `sources/` 只读上游（duckbench 包、microduck、bam 等——已 gitignore，可按需重建）
- `duck-rl/` 官方 kit（三处最小补丁，逐 run 记录于 `kit_files.json` / `kit_diff.patch`）
- `r0/`–`r35/` 各阶段报告与 `artifacts/`（TS 评价 JSON、训练日志、初始化张量）
- 清单：`PACKAGE-SHA256.txt`（根，覆盖全部登记文件）、`r1/SOURCE-REGISTRY.md`（外部来源）

## 复现要点

```bash
export DUCKBENCH_HOME=$PWD/.duckbench-home
export PATH="$PWD/sources/dbcli/node_modules/.bin:$PATH"
duckbench simulate sprint <strategy.json> --seeds 8-39 --json   # 评价
cd duck-rl && uv run python train.py --config configs/e21/t1.py --label x --minutes 5 --seed 201
```

## 未做

- E4-S2、T2 扩样、fresh seeds 40–71；**M0/M1/M2/E 盲评对照**（方法论有效性的直接检验，见方法论文 §7）；
  Decision 完整类型、EnvSnapshot 采集、Attestation/会签、ClaimConflict 仲裁、ActiveView 物化（均已设计未实现）。
- 下一阶段不自动启动：需要先决定方向（续训 Steps / Saucer 接触机理 / Wheel 接触连续性）。

## Competition track

- **Steps: #2, 4.667 s**（record 4.106，attempt `x7e9ktpbcgk2`，2026-12-04）——榜为外部实时榜：榜位相对其他选手，非相对自身历史；
  11-29 曾以 5.234 s 登顶（24 个隐藏种子，attempt `po1f7ho7z8i4`，
  https://duckbench.app/challenges/steps/attempts/po1f7ho7z8i4?by=topprism&s=agent），
  由本机（i7-8750H CPU-only）重建整条链后提交；本地盲测 5.258 → 隐藏 5.234（外推误差 0.024 s）；
  **本地 64 种子全分布：median 5.442、4 个未完赛（6.2%）**，best-half 口径掩盖了尾部（前一段 s2b 为 14.1%）。
  前一条记录 5.70 s：`v1bp96ckz5uw`。
- **Saucer: #1 官方冠军, 65.36 rpm**（attempt `ibsyzm3swq0w`，2026-12-04，**K43**）——rank 1 of 6，better than 95% of 22 attempts。
  冻结基线配对、双侧 95% CI 通过，非 rank-gate。反超前榜 quacker-yyc（64.42）+0.94 rpm。
- **WC: #3 · Sumo: #8 · Wheel: #5（7 进）· Wobbly-raft: #4**（Round 6 其余赛事，K41）。
- Hurdles v4（#1, 2.03 s）和 Turntable v1（#3, 10.27 rpm）——**both challenges are now retired**（404）；
  their results stay on the profile page as history.
- **All 6 duel challenges entered for the first time**（cliff 1448 / wobbly-raft 1376 / sumo 1312 / egg-run 1112 /
  seesaw-race 1107 / mamas-brood 650）；评级制，无榜行 — 见 [`kb/K25`](kb/K25-windows-training-and-knob-sweep.md)
- Knowledge base for the competition push: [`kb/`](kb/README.md) (findings K01–K53, plan, champion-program analysis)
- Attempt archive: [`r18/PARTICIPATION.md`](r18/PARTICIPATION.md); Steps recipe: [`kb/K03`](kb/K03-steps-champion-recipe.md) / [`r14/STEPS.md`](r14/STEPS.md);
  the Windows rebuild of that chain: [`kb/K26`](kb/K26-steps-chain-rebuilt-on-windows.md);
  the Saucer championship: [`kb/K43`](kb/K43-saucer-a5-official-champion-2026-12-04.md).
- Local evaluation uses `DUCKBENCH_NO_UPLOAD=1`; only ranked submissions upload.

### Windows training path (2026-11-28)

The RL kit now trains on Windows: `duck_rl/budget.py` (`_pid_alive`), `train.py` (`os.nice`, the `nice` prefix in
`eval_cmd`) and `lab/learn.py` (`os.getloadavg`) needed POSIX fallbacks. The budget ledger charges wall-clock
minutes, so the per-challenge step-speed discount decides what fits: **sprint 7.3×**（Mac 30–35k vs here 3.7–4.5k
env-steps/s）、**steps 18.4×**（Mac ~26k vs here ~1.4k）——measure it per challenge, never extrapolate.
Details, the full port table and the budget arithmetic: [K25](kb/K25-windows-training-and-knob-sweep.md).
