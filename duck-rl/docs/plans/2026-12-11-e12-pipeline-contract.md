# E12 管线契约 — 实施计划（PLAN v2）

上游：`docs/specs/2026-12-11-e12-pipeline-contract-design.md`（含 §9 环节①、§10 环节②③④ 外部确认）。
**顺序 = 按成本从 0 到贵**：零训练脚本 → 代码+闸门 → 失败测试 → 验收 → 登记。
**每个闸门恰好一个任务，每个任务一条可跑的验证命令。** 未过前序波次，不得开后续波次。

**全局禁令**：不跑训练、不提交参赛、不跑竞赛 episode、不改物理（MuJoCo / actuator / action bounds / 冻结初始状态）。

---

## 波次 0 — T0-B 双口径重计分（**BLOCKED_ON_EVIDENCE — 未解除前不得签字**）

> **算力说明（修正此前的错误表述）**：W0 **不是**完全零算力。W0-T0 / W0-T-1 / 若选模式 (i) 的后处理 = **零 sim 运行**；
> 模式 **(ii)** = 本地诊断重放（训练物理，不提交、不耗榜单配额）；模式 **(iii)** = 需跑 TS eval 并持久化逐行，
> **须单独授权**（本地 sim eval，非榜单尝试）。三者都**不训练、不提交参赛**。

**可行性核查结论（2026-12-11 实测）**：
- `duck-rl/home/evals/t1-sn3-ref/` 只有 `summary.json`（17,456 B）；`per_seed` 字段 = `seed/score/result/finished/finish_t/falls/upright/out_t/out_before_limit/trained_share/flags/invalid/challenge/traj_sha256/done`。
- **`traj_sha256` 是哈希不是行**；全仓无 `rows/steps/ticks/transitions` 字段；eval CLI 无 per-transition dump 选项。
- ⇒ **「同轨迹双口径」在现有产物上不可执行**。按回顾技能口径：per-episode 聚合**不可重算**，只有 per-transition rows 可重算。

三个可选解除方式（需用户择一授权；**都不提交参赛**）：

| 方案 | 内容 | 证据强度 | 成本 | 是否越「不跑比赛」 |
|---|---|---|---|---|
| **(i) 降级为 3-arm 排序对照** | 训练口径排序（由 `m0_replay` 重放 sn3/A1/B1 现算）vs 竞赛口径排序（读已有 TS `result`）。**注意两者不是同一轨迹、也不是同一 env** | **弱**：GPT §10.3(ii) 明确，这类对照只能排除「严格排序反转」，不能排除并列/折扣后反转/未采样冲突 | 极低（`m0_replay` 8 种子 ≈6 s） | 否（只重放训练 env） |
| **(ii) 无终止重放 harness（推荐）** | 用同一 MuJoCo 物理，自建不自终止的循环（不经 `replay_one` 的 `term` 截断），在 `on_substep` 里按**45° 规则自行判定跌倒**；对同一批轨迹同时算：①竞赛口径（finish_t + best-half）②训练口径（首个**赛前**跌倒处截断 + −17）。这才是真正的**同轨迹**双口径 | **强**：直接给出「同一条轨迹在两套规则下的排序是否相反」 | 中（~40 行 + 变异测试） | 否（本地诊断重放，**非**榜单尝试；不耗提交配额） |
| **(iii) 给 TS eval 加 per-transition dump** | 改造 eval 使其持久化 rows | 强 | 高（改 kit）+ 需跑一次 TS eval | **需明确授权**：这是 sim eval，不是榜单尝试 |

| ID | 任务 | 文件 | 验证 |
|---|---|---|---|
| **W0-T0** | **特征化测试（必须绿，不是故意红）**：`assert has_per_transition_rows(pack) is False` —— 记录「现有聚合不可重算」这一现状；**能力上线那天它会自动翻红**，提醒改成强口径 | `duck-rl/tools/test_e12_evidence_precondition.py` | `-m unittest tools.test_e12_evidence_precondition` ⇒ **OK**（今天通过；将来加了 row dump 会 FAIL，即提醒升级） |
| **W0-T-1** | **噪声地板（零 sim 运行）**：对**既有** `per_seed` 结果做 **best-half 的配对/分层 bootstrap**，得出 `δ_min`。**不需要重复评估**——本仓 111 条 `ts_eval` 无任何重复 ckpt，且 sim 对同种子是确定性的（重复噪声 ≈ 0，不是瓶颈）；真正的噪声是 **best-half 的种子抽样**。可选：如需确认确定性，再单独授权 1 次本地 sim eval（**明确标注：本地 sim eval ×1，不提交、不耗榜单配额**） | `duck-rl/tools/e12_noise_floor.py` | `--pack t1-sn3-ref` ⇒ 打印 `J, CI, delta_min_ms`（**已预跑：J=2.28216 s, 95% CI [2.27370, 2.29197], δ_min≈9.13 ms**） |
| **W0-T1** | 按用户选定方案实现。默认 (ii) | `duck-rl/tools/e12_dual_scoring.py` | 打印 `inversions=N, truncated_fastest=K/M, mode=<i|ii|iii>, noise_floor=<s>` |
| **W0-T2** | **变异检验**：构造必出反转的合成样例，脚本必须报 `inversions>0` | `duck-rl/tools/test_e12_dual_scoring.py` | 全部 OK（含合成反转） |

**闸门（按所选方案写死，避免事后改口径）**：
- 选 (ii)/(iii)：`inversions>0` ⇒ Objective-Alignment 成立，进 W4；`=0` ⇒ 仅排除严格反转，**不**放弃。
- 选 (i)：**必须**在结论里同时写「本对照非同一轨迹、非同一 env，只排除严格排序反转」；不得升级为因果结论。

## 波次 1 — KB-G01..G04 证据写入闸门（零训练，可对既有日志跑）

| ID | 任务 | 文件 | 验证 |
|---|---|---|---|
| **W1-T1** | **KB-G01 事件时序**：机制结论若涉「赛前事件」，须 `recover_t < finish_t` 才计数 | `duck-rl/tools/e12_kb_evidence_gate.py` | 对 K61 现有证据跑 ⇒ 报 `pre_race_events=0` |
| **W1-T2** | **KB-G02 非空证据**：`support_count>0` 才可写「实测支持的结论」 | 同上 | 喂 0 样本 ⇒ `FAIL_UNSUPPORTED_INFERENCE` |
| **W1-T3** | **KB-G03 适用域**：禁用赛后事件证明赛前机制 | 同上 | 喂赛后样本作赛前证据 ⇒ 拒判 |
| **W1-T4** | **KB-G04 负对照（变异检验）**：注入「全部赛后跌倒」样本，闸门必须拒判 | `duck-rl/tools/test_e12_kb_evidence_gate.py` | 3 个变异（去掉时序检查/去掉 support_count/去掉适用域）逐个必须 FAIL |
| **W1-T5** | **KB-G05 证据可追溯性**（GPT 复核新增）：轨迹 / seed / 事件定义 / **统一时钟** / 来源 五要素齐备才可入库 | `duck-rl/tools/e12_kb_evidence_gate.py` | 缺任一项 ⇒ 拒判 |
| **W1-T6** | **历史 K 记录定向回填**（GPT 复核强制）：错误事实 → `INVALID`；依赖它的机制推论 → `STALE_PENDING_REVIEW`；**沿依赖图传播**；**保留原记录 + 追加勘误段，禁止改写原文**。<br>**必须附重锚序列**（K61 是 digest 钉住的：`CLM:e09:fall-semantics:env-mismatch` 的 `source_refs` 指向 `duck-rl/kb/K61-h-r2-fall-stratum-first-run-2026-12-10.md`，摘要 `8016d1fa…`；**任何追加都会破钉**）：①冻结文档 → ②重算其摘要 → ③**手工**改 KG `source_refs`（保留 `verification: VERIFIED`）→ ④`refresh_refs --dry` → ⑤`e09_closeout_selfcheck.py` | `duck-rl/kb/K61-h-r2-fall-stratum-first-run-2026-12-10.md`（勘误段）+ `kb/data/knowledge.jsonl` | **不是**「字节不变」——而是：追加后按上述序列重锚，**self-check 127/127 且 `refresh_refs --dry` exit 0**；传播清单可打印 |

**闸门**：五道全绿 + `fall_onset_t` 替换 `recover_t` + K61 那条结论被改判为 `FAIL_UNSUPPORTED_INFERENCE` 或 `UNKNOWN`（缺事件级证据时**不得**判「不存在」）。

## 波次 2 — 两个零训练机制鉴别

| ID | 任务 | 文件 | 验证 |
|---|---|---|---|
| **W2-T1** | **T0-A 初始速度反事实**：冻结 sn3/物理/32 种子，只改初始 vx ∈ {0,0.2,0.4,0.6}；报首米时间、1 m 处速度、剩余 3.5 m 时间、跌倒、best-half | `duck-rl/tools/e12_initial_velocity.py` | 4 档各 32 种子跑完，输出四判据表 |
| **W2-T2** | **J− 拆分**：①`J−`(free rollout) ②`J−`(动作冻结只走物理) ③指令制动份额 = ①−②；**分列** commanded-braking / collision share | 复用 `tools/m0_replay.py` 的 `on_substep` + `duck_contact_forces` | 三列同时打印，且 ①≥②（否则报 `UNRESOLVED`） |
| **W2-T3** | **U1 转测量**：冠军权重若可下载 ⇒ 回放其分区账；不可 ⇒ KB 记 `UNVERIFIED_CHAMPION_TRACE` | `duck-rl/kb/K62-…md` | 分支明确，且「首米=86%」不再被当作实测 |

**闸门**：W2-T2 若显示 collision share 占主导 ⇒ 「减少制动」**不是策略杠杆**，从 W4 候选中删除该分支。

## 波次 3 — GEG-01..05 前置梯度闸（零训练，代码+变异测试）

| ID | 任务 | 文件 | 验证 |
|---|---|---|---|
| **W3-T1** | **GEG-01 接线**：参数零值 sham + 正对照，证明参数确实进入生产计算路径 | `duck-rl/tools/e12_geg.py` | sham ⇒ 输出不变；正对照 ⇒ 输出变 |
| **W3-T2** | **GEG-02 目标敏感性**：同净位移、不同速度的反事实；对 launch-bonus 变体必须报 `STRUCTURALLY_NULL` | 同上 | `--candidate launch_bonus` ⇒ `STRUCTURALLY_NULL` |
| **W3-T3** | **GEG-03 行为区分度**：配对轨迹的 return / reward-to-go 对账 | 同上 | 快慢配对必须可区分，否则 `SIGNAL_UNOBSERVABLE` |
| **W3-T4** | **GEG-04 PPO 梯度传递**：冻结 ckpt，跑生产 GAE + backward（**不 step**），固定报 4 量：①终止步 value target（跌倒/完赛分别）②优势归一化前后分布（用生产批次均值/标准差）③**`γ`、`λ`、`γ^41`、`(γλ)^41`** ④actor 梯度范数/夹角/差向量/跨种子方向稳定性（**排除 critic 与 entropy**） | 同上 | 4 量全部打印；任一缺失 ⇒ `UNRESOLVED_TELEMETRY` |
| **W3-T5** | **GEG-05 方向与可观测性** + 变异检验（去掉 sham/去掉符号检查/把敏感性写死） | `duck-rl/tools/test_e12_geg.py` | 三处变异全被杀 |
| **W3-T6** | **P0 credit-assignment 审计**（GPT 复核 P0，零训练）：查 ①非终止 rollout 边界的 **value bootstrap** 是否正确执行 ②**终止掩码**（跌倒/完赛分别）③**critic 的分区预测误差**（首米 vs 赛程） | `duck-rl/tools/e12_credit_audit.py` | 三量各打印；bootstrap 若在非终止边界为 0 ⇒ `CREDIT_BROKEN` |
| **W3-T7** | P1（`rollout 64→128`、`λ 0.95→0.98`）**只登记、不执行**——属训练改动，须另立 spec | — | 记入设计 §11 的待判项 |

**闸门**：`WRONG_DIRECTION` / `GRADIENT_EXTINGUISHED` / `STRUCTURALLY_NULL` 任一 ⇒ **禁止进入 W4**。
注意：W3-T4 的 ③ 是判定「未折扣无梯度 ≠ PPO 无梯度」的唯一凭据（设计 §10.2）；**W3-T6 是判定「远期信用是否真的断」的唯一凭据**（设计 §13 L1）——GPT 复核明确：`(γλ)^95≈0.005` 只说明**直接残差加权**小，**不**说明 bootstrap 后仍不通。

## 波次 4 — 奖励修复（仅当 W0–W3 全绿；仍不训练）

| ID | 任务 | 文件 | 验证（先 RED） |
|---|---|---|---|
| **W4-T1** | **G1 失败测试**：「首米快 0.162 s」轨迹的额外回报 ≥ 一次跌倒代价的 10%（今天 0.5% ⇒ RED） | `duck-rl/tools/test_e12_reward_gradient.py` | 现跑 ⇒ **FAIL** |
| **W4-T2** | **G2 语义对齐测试**：训练 env 与 TS 的终止/恢复/计时对照用例 | `duck-rl/tools/test_e12_semantics_parity.py` | 现状 ⇒ **RED**（作为基线） |
| **W4-T3** | 真速度梯度项（起步区**截止期罚**，线性于**时间**；**禁止**任何按 v 线性付的项） | `duck-rl/configs/sprint/sprint_e12.py` | W4-T1 转绿 |
| **W4-T4** | 跌倒重定价（单次固定扣、**锁存只触发一次**、去掉 `w_time·(RACE_S−t)`）；**不得**定价到 ≈0（U4 未补齐） | 同上 | 单测：t=0 与 t=2 代价相同；不重复扣 |
| **W4-T5** | `metric` upright 门（闭合 D5） | 同上 | 爬行轨迹 `metric` 收益 = 0 |

## 波次 5 — G3 验收口径

| ID | 任务 | 文件 | 验证 |
|---|---|---|---|
| **W5-T1** | best-half **两臂各自重排** + 配对 bootstrap 95% CI + **同时报下尾离散度**（B13） | `duck-rl/tools/e12_acceptance.py` | 合成：同一分布两臂 ⇒ CI 跨 0；人为加速 30 ms ⇒ CI 上界 <0 |
| **W5-T2** | 断言**无零跌倒硬门**；诊断指标不得升格；**评估种子与选择种子不相交** | 同上 | 三例单测（0 跌倒但更慢 ⇒ FAIL；种子重叠 ⇒ 抛错） |
| **W5-T3** | **20 ms 阈值标定**：同一 checkpoint 重复评估测噪声（RLiable 口径） | 同上 | 输出噪声带；阈值 = f(噪声)，写回设计 |

## 波次 6 — G4 登记（提交后读闸）

| ID | 任务 | 文件 | 验证 |
|---|---|---|---|
| **W6-T1** | KG 四环节实体（DEC/SCP/EPR/HYP）+ 关系 | `kb/data/knowledge.jsonl`、`relations.jsonl` | `python3 scripts/kb/validate.py` ⇒ 0 errors |
| **W6-T2** | 每个新文件登记进 closeout §7.1/§7.2 | `duck-rl/docs/E09-launch-timing-closeout-v1-2026-12-10.md` | 提交后 `e09_closeout_selfcheck.py` ⇒ 127/127 |
| **W6-T3** | 重锚 digest（先文书→重算摘要→人工重锚 KG→refresh→自检） | — | `refresh_refs --dry` exit 0 |

---

## 明确不在本计划内

- **不跑训练 / 不提交 / 不跑竞赛**（用户令）。FALL-SEMANTICS-01 需另签、另批预算。
- 不改物理；不重跑已否证族群；冠军权重下载需单独授权。

## 任务→闸门对照（一个闸门一个任务，便于逐条签署）

| 闸门 | 任务 |
|---|---|
| T0-B 双口径反转 | W0-T1（+变异 W0-T2） |
| KB-G01 / G02 / G03 / G04 | W1-T1 / W1-T2 / W1-T3 / W1-T4 |
| T0-A 初始速度 | W2-T1 |
| J− 拆分（commanded vs collision） | W2-T2 |
| U1 冠军轨迹 | W2-T3 |
| GEG-01..05 | W3-T1..W3-T5 |
| G1 梯度失败测试 | W4-T1 |
| G2 语义对齐 | W4-T2 |
| D1/D2/D5 奖励修复 | W4-T3/T4/T5 |
| G3 验收（含 B13 下尾离散度、噪声标定） | W5-T1/T2/T3 |
| G4 登记 | W6-T1/T2/T3 |