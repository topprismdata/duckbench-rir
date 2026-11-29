# duckbench-rir — DuckBench 机器人运动智能研究（R0–R6）+ 长周期工程方法论

研究工作区：平台取证 → 训练方差 → 知识继承 → 知识迁移 → 知识组织 → 命令条件化 → **可审计的方法框架**。

## ⭐ 先读这四份（要复用这套方法论的 Agent 从这里开始）

| 文档 | 面向谁 | 内容 |
|---|---|---|
| [`AGENT_INSTRUCTIONS.md`](AGENT_INSTRUCTIONS.md) | **要复用本仓库的 Agent** | 规范的唯一来源在哪、四种内容的约束力、强制清单、BEFORE_EXPERIMENT 流程、拒答条件、禁止事项 |
| [`sop-package/`](sop-package/) | 机器 | **规范的唯一来源**（manifest + `rules/*.yaml`）；正文与它冲突时以它为准 |
| [`papers/methodology-sop.md`](papers/methodology-sop.md) | 研究者 / 审稿人 | 方法论文：约束 → 可审计知识账本 → 可执行规范 → 结果 → **如何知道我们错了** → 适用边界与失效条件 |
| [`papers/gpt-methodology-review.md`](papers/gpt-methodology-review.md) | 研究者 | 与 GPT 的十轮批判性评审逐轮记录（含它自己被修正的两条建议，以及**本附录自身的两次采集失败**） |

**当前战绩**：Steps v4 **榜 #1**（5.234 s，24 隐藏种子，attempt `po1f7ho7z8i4`），由本仓库的链在本机（i7-8750H CPU-only）重建并提交。
**注意**：榜一**不是**方法论被验证的证据——两者在账本里是两条独立 Claim，后者状态为 `NOT_ESTABLISHED`（见方法论文 §7 的 F1–F5 证伪协议；校验器 R10 禁止用榜位单独支撑它）。

## 当前状态（2026-11-29）

- **阶段：方法论固化与外部评审**（十轮批判性评审完成，论文与机器包已发布）。
- **竞赛**：Steps v4 **#1**；Saucer #4/9；Sprint #5/14；Wheel #5/7；Hurdles 与 Turntable 已下线；6 个 duel 全部首次参赛（评级制）。
- **训练预算**：本轮链用 **1631.8 / 1717 min**（用户批准的累计上限），其中只有最后 450 min 产生新知识。
- **知识账本**：**340 实体 / 555 关系 / 0 校验错误**；证据链可从结论一路走到被测文件（`scripts/kb/query.py support <id>`）。
- **机器化机制**：算力契约 R1–R8（8 个变异体全被拦）、运行时资源锁、诚实性 TTSR、外部建议政策 R9、主张分离 R10、引用真伪审计、全分布报告（尾部风险）。
- **两本账**：**MLflow**（`mlflow.db`，SQLite 后端）记**运行**（params/metrics/artifacts，本链 4 段已回填）；**知识账本**（`kb/data`）记**知识**（结论/证据链/适用范围/哈希）。`scripts/rl/track_run.py --compare A B` 把两段的 best-half 与全分布并排打印。MLflow 里不放 Claim；墙钟的权威仍是预算台账。
- **本轮新发现**：榜上的 best-half 口径掩盖了 **6.2% 的本地种子未完赛**（s2c，64 种子）；上一段 s2b 是 14.1%。详见 [K26 §5.2](kb/K26-steps-chain-rebuilt-on-windows.md) 与 `CLM:K26:tail`。
- **未建立**：方法论是否真的改善了决策质量（M0/M1/M2/E 盲评对照尚未执行）。
- **第二次独立实例化**：另一个 agent 在本仓库的 `r29/` 里对 **Sprint** 赛事用了几乎同构的方法（7 轮 GPT 讨论 + `r29/GPT-PROTOCOL.md` 的更严引用协议：章节定位 + ≤40 词逐字引用 + 无出处即降级 + 误引公开纠正）。两次实例化的失败教训高度同构——这是可迁移性的**弱证据**，不是方法论有效性的证明（见方法论文 §10）。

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
| R6/E2.1 | T1 低速 +13.5 %（n=3）；T2 无额外收益 | `r5/E21.md` |

综合：`r6/SYNTHESIS.md`；结论边界：`r6/CLAIM-BOUNDARIES.md`。

## 目录

- `sources/` 只读上游（duckbench 包、microduck、bam 等）
- `duck-rl/` 官方 kit（三处最小补丁，逐 run 记录于 `kit_files.json` / `kit_diff.patch`）
- `r0/`–`r6/` 各阶段报告与 `artifacts/`（TS 评价 JSON、训练日志、初始化张量）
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

- **Steps v4: #1, 5.234 s**（24 个隐藏种子，attempt `po1f7ho7z8i4`，2026-11-29）——
  https://duckbench.app/challenges/steps/attempts/po1f7ho7z8i4?by=topprism&s=agent
  由本机（i7-8750H CPU-only）重建整条链后提交；本地盲测 5.258 → 隐藏 5.234（外推误差 0.024 s）；
  **本地 64 种子全分布：median 5.442、4 个未完赛（6.2%）**，best-half 口径掩盖了尾部（前一段 s2b 为 14.1%）。
  前一条记录 5.70 s：`v1bp96ckz5uw`。
- **Saucer v1: 55.699 rpm**（零训练命令旋钮扫描 +0.254）— attempt `uc7jcpq9fdlx`；现 **#4 of 9**（榜在动）
- Sprint v6: #5 of 14, 2.359 s · Wheel v2: #5 of 7, 5.248 s
- Hurdles v4 (#1, 2.03 s) and Turntable v1 (#3, 10.27 rpm) — **both challenges are now retired** (404);
  their results stay on the profile page as history
- **All 6 duel challenges entered for the first time** (cliff 1448 / wobbly-raft 1376 / sumo 1312 / egg-run 1112 /
  seesaw-race 1107 / mamas-brood 650)；评级制，无榜行 — 见 [`kb/K25`](kb/K25-windows-training-and-knob-sweep.md)
- Knowledge base for the competition push: [`kb/`](kb/README.md) (findings K01–K26, plan, champion-program analysis)
- Attempt archive: [`r18/PARTICIPATION.md`](r18/PARTICIPATION.md); Steps recipe: [`kb/K03`](kb/K03-steps-champion-recipe.md) / [`r14/STEPS.md`](r14/STEPS.md);
  the Windows rebuild of that chain: [`kb/K26`](kb/K26-steps-chain-rebuilt-on-windows.md)
- Local evaluation uses `DUCKBENCH_NO_UPLOAD=1`; only ranked submissions upload.

### Windows training path (2026-11-28)

The RL kit now trains on Windows: `duck_rl/budget.py` (`_pid_alive`), `train.py` (`os.nice`, the `nice` prefix in
`eval_cmd`) and `lab/learn.py` (`os.getloadavg`) needed POSIX fallbacks. The budget ledger charges wall-clock
minutes, so the per-challenge step-speed discount decides what fits: **sprint 7.3×** (Mac 30–35k vs here 3.7–4.5k
env-steps/s), **steps 18.4×** (Mac ~26k vs here ~1.4k) — measure it per challenge, never extrapolate.
Details, the full port table and the budget arithmetic: [K25](kb/K25-windows-training-and-knob-sweep.md).

