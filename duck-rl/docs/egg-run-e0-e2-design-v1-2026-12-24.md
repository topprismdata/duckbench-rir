# Egg Run E0–E2 零训练标定设计 + 预算（待 owner 审批 v1，2026-12-24）

**状态**：待审批（未执行）。**授权前提**：SOP v2 收口 `EGG-RUN-CLOSE-1`（K127，`duck-rl/docs/egg-run-closeout-gpt-verdict-v1-2026-12-24.md`）R4/R5：
暂缓单臂训练，先零训练 E0–E2；新训练与第三次官方提交均 `NOT_AUTHORIZED`；`maximum_training_minutes=0`，`max_submit_calls=0`。
本设计只申请**零训练**的 E0→E1→E2（TS 本地 eval/simulate、Python 零训练回放/探针、零训练代码改动与文档/工件落盘）。
**任何训练（train.py）与任何官方 API 提交均不在本授权内**；通过 E0–E2 后若拟开训，另按 `TRAIN-ADMISSION-GATE` G0–G6 + 预注册 + owner 单独批准。

---

## 0. 审批包摘要（一页）

| 项 | 内容 |
|---|---|
| 阶段 | E0 输入合同修复/冻结 → E1 机制诊断与密集扫描 → E2 竞技代理标定与一次确认 |
| 行为 | 零训练、零提交；仅本地计算 + 代码/文档改动 |
| 新种子池（全仓 egg-run 未观测，现有 egg-run 已观测仅 0-31、200-215） | DISCOVERY **5000-5063**（64）· SELECTION **5064-5127**（64）· CONFIRMATION **5128-5255**（128） |
| 固定权重 | R1 导出 `mv_6e559ee516b8`（不改权重；无训练） |
| 预算（Mac 计费墙钟，`budget.py` ledger 口径） | 目标 ~30 min；**硬上限 90 min**（E0 ≤15 + E1 ≤45 + E2 ≤25 + 5 缓冲）；零训练分钟、零提交调用 |
| 审批请求 | ①批准 E0–E2 设计与 90 min 计费上限；②批准 E0 的零训练代码改动（含 Python runtime 补 `egg_off` 信号，见 §2/E0-2）；③未过阶段门不进入下一阶段，超预算先回报不自动扩张 |

---

## 1. 决策依据与既有事实（不再重测的事实）

1. **R1 无效干预**：`go.feed.vx="0.3"` 在 `duck_rl/program.py:459-461,504` 覆盖 raw host `command.vx`；R1 `RAW_COMMAND vx 0.45` 未到达策略。R1 改记 `INVALID_INTERVENTION`，速度训练假设 `UNTESTED`。
2. **零训练扫描现状**（K126，历史池 200-215/0-31，已观测、不得再作 fresh）：固定 `feed.vx` 0.15→2/32、0.30→12.5/32、0.38→29/32、0.42→26/32、0.45→25/32、0.48→22/32、0.52→9/32、0.56→7/32、0.65→0/32（32/32 cracked）；dyn `clamp(0.60-0.5*egg_off,0.28,0.60)`：0-31 60/64、200-215 26/32。
3. **等价路径轨迹身份已有局部证据**：`experiments/egg-run-2026-12-24/evals/egg-feed0.38-hard.json` vs `duck-rl/home/evals/egg-nofeed0.38/summary.json` 32/32 `traj_sha256` 相同；0.45 同样 32/32；`feed.vx=0.3` 下改 `command.vx` 32/32 相同（K126）。
4. **代理已饱和/失效**：训练 eval 只打 easy+medium（1.000），`house:hard` 对 feed038 29/32 且 0 次 rival finish——`house:hard` 取消独立训练晋级/提交门资格，仅保留回归/诊断。官方 ladder 两候选各 24 ep：29 负中 28 为对手先到（`rival_finished`）。
5. **平台状态差异未清**：v5/v6 已受理并产生 rating，但复核均 `retired`，current 回到 v3；`PLATFORM_STATE_DISCREPANCY`，根因 UNKNOWN，`deployment_gate=BLOCKED`，v3 daily 不计入新候选证据。
6. **新发现（本轮设计前核对代码/探针）——Python 训练/回放 runtime 缺 egg 信号**：
   - `duck_rl/program.py:60-63` 的 `KNOWN_SIGNALS` 不含 `egg_dx/egg_dy/egg_off`（只有 `course_y`）。实测 `DuelEnv`（`/tmp/egg_diag.py` 路径）在对手 `house:hard`（其 feed 读 `egg_off`）构造时直接报：
     `ValueError: house:hard: reads signal(s) egg_off, which the kit's match runtime does not compute`。
   - 含义：**零训练回放 dyn / house:hard 与未来任何带 `egg_off` 动态 feed 的训练，在 Python runtime 侧目前结构性不可运行**；E0 必须先补这个信号通路（TS CLI 侧正常，是 Python runtime 缺口）。
7. **未观测的新种子池（含全局保留区间核查）**：
   - egg-run 本地 eval/artifacts 扫描（`experiments/`、`duck-rl/home/`、`submissions/`、`kb/`、`docs/`，读 `per_seed[].seed` 与 `seeds[]` 数组，非文本 grep）仅发现 egg-run 已观测 `0-31`、`200-215`。
   - 全局保留/已用种子带（`kb/PLAN.md`、`duck-rl/docs/`）：0–31、32–63、72–871（含 472–855、856–879）、100–115、128–191、256–319、320–415、1116–1147、1148+、**2002–2385（sprint 预留，未启用）**、1000–1255（历史记录）。本设计选 `5000-5255`，与以上全部无交集；且不假定其跨挑战共享——seed 是各 Challenge 的索引，但即使按全局保守口径也不冲突。
   - 数值 grep 命中的 `5208/5139/5234/5041/5113` 等均为 KB 内比率/计数/迭代数，不是种子池（已逐条核对上下文）。

---

## 2. E0：输入合同修复与冻结（零训练代码改动 + 验证；≤15 min）

### 目标
明确并强制**单一权威速度输入源**，消除 `feed.vx` 覆盖 `command.vx` 的静默双源；训练路径与评估路径都输出**实际进入策略的速度观测量**统计，而不是配置文本；`EVAL_OPPONENTS` 显式化。

### 设计

**E0-1 声明式合同（唯一权威模式，二选一）**
在 `configs/egg-run/*.py` 增显式字段：
```python
SPEED_INPUT_CONTRACT = {
    "mode": "FEED_AUTHORITATIVE",   # or "COMMAND_AUTHORITATIVE"
    "variable": "feed.vx",          # 阶段实验唯一变量（喂给程序的属性名）
    "command_vx_pinned": 0.45,      # 当 mode=FEED_AUTHORITATIVE 时必须固定且不得随实验臂变化
}
```
- `FEED_AUTHORITATIVE`：程序 `go.feed.vx` 是策略观测 `obs[48]` 的唯一速度来源；`RAW_COMMAND go vx` 固定为 `command_vx_pinned`，实验臂只改 `feed.vx`。**本次 Egg Run 全部 E1/E2 采用此模式**（dyn 需要动态 `egg_off`）。
- `COMMAND_AUTHORITATIVE`：程序 `go.feed` 不得含 `vx`；速度只由 `RAW_COMMAND.vx` 控制（备选合法模式，本次不用，但 validator 支持）。
- 校验器 `tools/egg_e0_contract.py`（新增，fail-closed）：
  1. 声明缺失/非法/两模式混用 → 非零退出；
  2. `FEED_AUTHORITATIVE` 下：`go.feed.vx` 必须存在且非空表达式；`command_vx_pinned` 必须存在且数值有限；若发现 config/arm 改动 `command.vx` 与 pinned 不同 → 拒绝；
  3. `COMMAND_AUTHORITATIVE` 下：`go.feed` 出现键 `vx` → 拒绝；
  4. 静态扫 `train.py` / `eval_ts.py` 解析路径中 `EVAL_OPPONENTS`：对 egg-run duel 配置，`EVAL_OPPONENTS` 必须是显式非空列表（禁止 `None` 隐式继承 `OPPONENT`；当前 `baseline.py/r1_vx45.py` 为 `None`，按 E0 改为显式列表）。
- 文档同步：修正 `configs/egg-run/baseline.py`/`r1_vx45.py` docstring 中「go feed is inert on a raw move」的**错误声明**（代码实际相反）。

**E0-2 Python runtime 补 egg 信号（零训练，修 §1.6 的阻塞）**
- 文件与位置：`duck_rl/program.py` 的 `KNOWN_SIGNALS`（~L60-63）加入 `egg_dx`,`egg_dy`,`egg_off`；在 `Sensors`/match runtime 的 program tick 处从 `metrics.MatchPoints` 的同一判据状态（`judge.egg_sense[slot]`，已冻结/四舍五入到 4 位小数，`duck_rl/metrics.py:775-786`）填入信号字典，语义与 TS `match.ts eggField` 一致；不改变 `egg_spilled` 以外任何既有列/行为。
- 接线点：`duck_rl/duel.py` 的 `DuelWorld._observe`/`programs[slot].step(k, d)`（当前未把 judge 的 egg 状态传入 Sensors）；仅 duel egg-run 需要，其他挑战零行为变化（无 egg 配置时不启用）。
- 验收（不训练）：
  - 单测/探针：对固定 4 seeds（历史池 200-203，仅作回归）用 dyn 策略与 house:hard，TS `duckbench simulate` 存轨迹 → 现有 `tools/egg_parity.py` 检查 1–5 全 PASS（含 check 4 egg sense 与 TS `saw` 一致），且 Python `DuelEnv` 能构造并运行 `house:hard`（不再抛 `does not compute`）；
  - Python program tick 的 `egg_off` 与同一行 judge 值/TS 值逐行一致（容差 ≤1e-3，沿用 parity check 4 口径）。

**E0-3 实际有效输入统计（训练路径 + 评估路径都输出）**
- 新增探针/工具 `tools/egg_e0_probe.py`（零训练，`DuelEnv` 手工迭代或从保存轨迹回放）：
  - 训练路径：构造 `DuelEnv`（config 指向待测 program + 固定 RAW_COMMAND），对给定 seed 跑 ≤1 episode，对每个 learner `go` 节点 tick 记录 `obs[48]`（策略观测到的 vx）、`obs[50]`（wz）与 `program.command` 值；输出 `{seed, slot, n_ticks, effective_vx:{min,max,mean,p50,distinct:[...]}, design_vx, max_abs_err, within_tol}`。
  - 评估路径：读取 TS 保存的轨迹（见 E2/E1 `simulate` 产出）用 Python `DuelWorld.replay` 在同一 program 下重算每行有效 `vx`，输出同结构 JSON；TS 侧实际命令以 transition 的 `saw.egg_off`/TS 判定作锚（parity）。
- 验收：三档固定输入 **0.30 / 0.38 / 0.45**（各 8 seeds = 16 ep 或复用历史 summary + probe）：`max_abs_err ≤ 1e-6` 且 distinct 集合等于设计值；动态 `dyn` 模式逐 tick 以实际 `egg_off` 重算期望 `clamp(0.60-0.5*egg_off,0.28,0.60)` 与观测 `obs[48]` 比较，100% tick 在 1e-6 内；统计摘要无论训练/评估 CLI 都落盘到 JSON 并在日志打印。

**E0-4 同值等价路径 traj 身份**
- 既有证据（已核）：`feed.vx=0.38` vs 删 `feed.vx` 改 `command.vx=0.38`（200-215）32/32 `traj_sha256` 相同；0.45 同样 32/32。
- E0 验收动作：用新合同声明重新生成/比对一次（同一 16 seeds × 双侧，共 32 局；若复用已有 summary 则记录源文件 sha256 与逐 slot hash 相等清单）。同样验证 `FEED_AUTHORITATIVE` 下改 `command.vx`（0.30→0.65，feed 固定 0.38）不得改变轨迹（证明 command 不再是隐式速度源：32/32 相同或按合同直接拒绝该改动——两者取其更严格：validator 静态拒绝 + 运行时等价）。

**E0 退出条件（全过才进 E1；任一失败 = STOP 回报 owner）**
1. validator 对 `configs/egg-run/` 与 E1 臂配置全绿，`EVAL_OPPONENTS` 全部显式非空；
2. 固定 0.30/0.38/0.45 观测=设计（≤1e-6），dyn 逐 tick 重算 100% 一致；
3. 同值等价路径 32/32 traj 身份成立；
4. Python runtime 能运行 dyn/house:hard，`egg_parity.py` 1–5 全 PASS（4 seeds）；
5. 训练/评估有效输入统计 JSON 已落盘（含 sha256）且日志可见。

**E0 预算**：固定值/等价路径 TS eval ≈ 160–200 局（~30–60 s）；Python probe/parity 4 seeds + 3 固定值 ×8 seeds ≈ 5–8 个进程（含 mj 启动 ~3–10 s/进程）≈ 2–4 min；代码改动+验证 ≤15 min 计费墙钟。**上限 15 min**（不计 `train.py`：零训练）。

---

## 3. E1：机制诊断与密集扫描（≤45 min）

### 目标
在**完整、无对手先到截尾**的条件下刻画「有效速度—蛋裂风险—完赛时间」前沿，回答 H-E01..H-E04，并产出 E2 的 Tier2 计时压力代理标定。**不训练、不提交**。

### 3.1 固定设置（发射前冻结）
- 权重：`mv_6e559ee516b8`（R1 导出；不变）。
- `FEED_AUTHORITATIVE` + `go.feed.wz = clamp(2 * (choose(course_y > 0, 0.17, -0.17) - heading), -0.6, 0.6)`（与现有候选一致）。
- **臂数组**（11 臂，按裁决 §4.3）：
  - 历史对照：`feed.vx=0.30`
  - 参考基线：`feed.vx=0.38`
  - 局部细扫：`0.34, 0.36, 0.40, 0.42, 0.44, 0.46, 0.48`
  - 失稳参照：`0.52`
  - 动态参照：`clamp(0.60 - 0.5 * egg_off, 0.28, 0.60)`（下称 dyn）
- **对手（两个正交任务）**：
  1. **Tier2 完整测量对手：冻结 stand-still challenger**（自建合法 duckscript，零权重）：
     `experiments/egg-run-e0-e2-2026-12-24/opponents/stand-still.json` = `duck-program/2` 单节点 `stand`，**以绝对路径 file opponent 传入 `--opponent`**（egg-run 没有内置 `stand.json`；不得写 `--opponent stand`，`duel_env.opponent_spec("stand")` 会因缺文件报错）。
     用于消除「对手先到」截尾：只有我方到线/蛋裂/25 s 超时才结束；**冻结前必须验证**它 25 s 内不移动、蛋不裂、不与学习方接触（seeds 5000-5063 子样本；若蛋裂/接触则记录并按预设处置：该局标记 invalid_solo 并排除，若 >5% 则停下重设计，不得默默当完整完赛）；并做 **对手身份/确定性检查**：同一 seed 重复 2 次，对手轨迹/位置与 TS 侧 `run.json` 对手 move 卡一致、无权重（合法 duckscript 校验通过）；该文件必须在 E1 首跑前落盘并 SHA256 登记。
  2. **Tier1 回归对照：`house:hard`**（本地 Arena bot；不再承担独立晋级/提交门，仅诊断/回归）。逐局仅记录点数/结束原因，不用于 Pareto 主轴。
- **池**：E1 全部使用 **DISCOVERY 5000-5063**（64 seeds × 双方位 = 128 局/臂/对手）。SELECTION/CONFIRMATION **不接触**。
- **运行方式**：`duckbench simulate egg-run <strategy.json> --seeds 5000-5063 --opponent <stand-still.json 绝对路径>`（`duckbench simulate` 本身保存逐局 `episode-N.traj` 和 `run.json` 到隔离 `DUCKBENCH_HOME`/`DUCKBENCH_RUNS_DIR`；**不带 `--json`**；不提交、不上传）；`house:hard` 用 `tools/eval_ts.py`（`--opponent house:hard --seeds 5000-5063`）拿官方 CLI summary。**`eval_ts.py` 只产出 summary 级字段（per_seed 的 slot/points/winner/reason/t/falls/traj_sha256），不含 `t_25/egg_off/crack_position` 等逐 tick 遥测**——E1 的全部细粒度指标必须由**新建离线工具 `tools/egg_e1_metrics.py`**（零训练，读取 `episode-N.traj` + `run.json`，按 `tools/egg_parity.py` 的 `read_traj`/`DuelWorld.replay` 同一路径重算 program 命令、`egg_off`、分段计时、蛋裂位置、对手先到时我方剩余距离）计算；该工具开发+校验（用历史 200-215 的既有 `egg-feed0.38-hard.json` 对照 32 局身份）已计入 E0 预算，不按 10.5 s/32 局线性外推。TS 结果只读一次，原样落盘；所有派生指标由该脚本输出 JSON（含输入文件 sha256），可复算。

### 3.2 测量口径（逐指标定义写明，防口径漂移）
从每局 TS 轨迹（`episode-N.traj` 的 `qpos` 行）+ TS `run.json` 的 `end`/`reason` + Python judge 回放（`egg_parity` 同法读同一行）得到：

| 指标 | 定义 |
|---|---|
| `effective_vx` | 每 learner `go` tick 的策略输入 `obs[48]`（由回放 program 得到；E0 合同验收后有效）；报 mean/min/max/distinct |
| `actual_forward_velocity` | 每 tick 的 `Δx/Δt`（trunk x；赛道沿 +x），报全程与分区均值；另报 `speed` 信号对照（避免把指令速度当实际速度） |
| `t_25/t_50/t_75` | 首次 `(x - x_start)/(x_finish - x_start) ≥ 0.25/0.50/0.75` 的行时间（线 x=2.3，取 judge `finish_x`）；未达该进度的局标 `censored`，不填值 |
| `t_finish` | TS 判定 `finished_first`（我方赢且原因为对手未先到/我方越线）的事件时间；仅当实际发生；未发生 = 右删失（报 `> t_end`） |
| `egg_off P50/P95/max` | 每局从首个 `go` tick 到 decision 前一行的 `egg_off`（judge 四舍五入口径）；汇总按局 P50/P95/max 的分布；蛋裂局另记裂点值（latched） |
| `crack_time/position` | 蛋裂判定行的时间 `t` 与该行 trunk 的 `x,y` 及 `distance_remaining = finish_x - x`；区分 `cracked` 与 `both_out`/`off_course` |
| `distance_remaining_at_rival_finish` | 仅在 `house:hard` 对手先到的局：decision 行我方 `finish_x - x_self`（m）；并报我方先到时的对手剩余距离作对照 |
| `termination_reason` | TS judge 原样 reason（`finished_first` / `cracked` / `both_out` / `timeout_both_lose` / `off_course` / `invalid` / 其它），按局与按侧计数 |
| `finish_by_deadline` | 布尔：25 s 内我方到线且未蛋裂（stand 对手下等价于赢；house:hard 下也独立于对手先到统计）；**截尾** = 无 `finished_first` 且非 `finished` 事件的局 |
| 聚合统计 | 主单位=seed（同 seed 双侧作为组内配对观测）；每臂 n=64 seeds（128 episodes）；给出点位、seed 级 bootstrap 均值 CI（10,000 次，RNG seed 固定 `20261224`），并明示截尾计数 |

### 3.3 预注册判读（在 E1 开工前随 PREREG 冻结）
- **Pareto 前沿**：横轴 = 成功速度（`S(τ)` 网格 4.80/4.65/4.55/4.45/4.30 及 `finish_by_deadline` 率），纵轴 = `egg_crack_rate`（未蛋裂率反向）；同时报 `t_finish` 分布（中位/P75/最小）与分区段 `t_25/t_50/t_75`。臂 A 支配臂 B 当且仅当两指标不劣且至少一优；前沿=非支配臂集合。不把 `house:hard` 分数当主轴。
- **机制假设检验（描述性+方向门，不训练）**：
  - **H-E01**（指令速度仍有未利用潜力）：在 DISCOVERY 上存在 `effective_vx > 0.38` 的臂，其 `finish_by_deadline` 不低于 0.38 参考且 `t_finish` 中位数更小（配对 seed bootstrap CI 判断方向）；若全部高速臂变慢/蛋裂增 → H-E01 在该固定权重下 FALSIFIED（记录，不改史）。
  - **H-E02**（高速失稳来自蛋偏移控制）：蛋裂率随 `vx` 上升；且蛋裂局在裂前 0.25 s 的 `egg_off` 峰值显著高于同臂完赛局（报告分布与裂点位置）；不满足则 H-E02 不获支持。
  - **H-E03**（差距主要来自起步）：`t_25`（起步段）在臂间差异占总 `t_finish` 差异份额 > 50%（或 0.30→0.38 改善中 `t_25` 差 > 其余段之和）；不满足则 H-E03 不获支持。
  - **H-E04**（dyn 改善前沿）：dyn 的 `(finish_by_deadline, egg_crack_rate)` 非支配且相对等速固定臂在相同 `finish_by_deadline` 下蛋裂率更低（或相同蛋裂率下成功更快）→ 支持；否则不支持。
- **E1 失败/停止**：stand-still 对手在 seed 检查中接触或蛋裂（处理见 §3.1）；任何 TS run 失败/无效 >0 局未解释；超预算（E1 实际 >45 min 或总 >90 min）→ 立即停并回报；不得自行切 CONFIRMATION。

### 3.4 E1 预算（计费墙钟）
- 轨迹保存跑：11 臂 × 64 seeds × 2 侧 = **1408 局**（stand 对手，`simulate` 含traj落盘）；
- house:hard 回归对照：11 臂 × 64 × 2 = **1408 局**（`eval_ts`，无 traj）；
- 合计 2816 局。按 ledger 现有 `eval_ts` 实测 32 局≈10.5 s（含进程启动；`egg-feed0.38-hard.json` 32 局 wall 8.69 s，增量约 0.15–0.30 s/局）→ 估计 ~10–15 min；轨迹保存另含磁盘 I/O，按试点实测（E0 末尾 1 seed×1 臂=2 局校准），若每局 >0.8 s 则 2816 局 >37 min，触发上限前停。
- Python judge 回放/指标聚合：1408 局 × ~500 行 ≈ 70 万行，预计 1–5 min CPU（单进程离线，无训练）。
- 临时轨迹磁盘：约 1408 × ≤0.3 MB ≈ ≤0.5 GB（隔离目录 `/tmp/egg-e0-e2-runs`），提取指标后删除原始 `.traj`，保留 `run.json`、逐局指标 JSON 与 sha256 清单。
- **E1 计费上限：45 min**（含 TS + Python 回放 + 任何重试）；估计目标 15–25 min。

---

## 4. E2：竞技代理标定与一次性确认（≤25 min）

### 4.1 三级代理结构（按裁决 §4.4）
- **Tier 1｜工程回归**：`house:easy` / `house:medium` / `house:hard`；easy/medium 已知饱和（历史 1.000），只作 smoke/回归——SELECTION 上对 shortlist 跑 3 档，主报 `house:hard` 点数/局与结束原因（独立晋级/提交门已取消，不拿它单独裁决）。
- **Tier 2｜计时压力代理（主候选指标）**：
  \[
  S(\tau)=\frac{1}{n}\sum_{s\in seeds} \mathbb{1}[T_{\text{finish}}(s)\le \tau \land \neg \text{cracked}(s)]
  \]
  τ 网格 `{4.80, 4.65, 4.55, 4.45, 4.30}`；**第一版主候选 τ\*=4.55**（按裁决），但**先在 DISCOVERY 检查地板/天花板**（见 4.2）；时间来自 stand-still 完整测量（无对手先到截尾；蛋裂/超时记 0，不填未观测完赛时间）。
- **Tier 3｜竞技对手代理**：合法快速对手 = `house:hard`（随挑战发布的 Arena bot）；加一个**冻结自建挑战者** `submissions/egg-feed038`（当前参考基线策略，作为冻结 sparring partner），仅用于竞技交互检查；若 shortlist 含 feed038 本身则它与自身对局只作基线记录、不进配对门。官方 ladder 对手不可通过公开 API 获取；部署/提交在平台差异澄清前 `BLOCKED`。

### 4.2 候选筛选与冻结（顺序纪律，防确认池污染）
- E1 在 DISCOVERY 上产出非支配候选集，按预注册规则取 **≤3 个 shortlist**：先按 `S(4.55)`（若须重冻见下）与蛋裂率 Pareto；并列时依次用 `house:hard` 点数、程序更简（臂少/表达式短）、更小 `vx` 失真优先。**唯一主候选**在 SELECTION 上确定，不得回看 CONFIRMATION。
- **τ 重新冻结规则（预先写死）**：在 DISCOVERY 上算参考 `feed038` 的 `S(4.55)`；若 ∈[0.10,0.90] 则 τ*=4.55；否则按固定顺序 `[4.65, 4.45, 4.80, 4.30]` 取第一个使参考 `S(τ)∈[0.10,0.90]` 的 τ 作为 τ*；若全部越界 → **G2 FAIL（代理无区分性）**，停止 E2、回报 owner，不触碰 CONFIRMATION。重新冻结必须在接触 SELECTION/CONFIRMATION 前记录到 PREREG addendum（时间戳+原因+数值；不改写原 4.55 候选）。
- **SELECTION（5064-5127，64 seeds）**：对 shortlist ≤3 + 参考 feed038 每个跑：
  - Tier2 stand 对手（轨迹），Tier1/3 `house:hard` + `house:easy`/`house:medium`（可用 eval_ts 合并 opponents）与 feed038 挑战者（仅对非自身候选）。
  - 选择规则：总序按 `ΔS(τ*)`（候选−参考）点估计最大；若候选间差值 < 0.02 或 CI 跨 0，则 INCONCLUSIVE，不硬选（回报 owner）。
- **CONFIRMATION（5128-5255，128 seeds × 双方 = 256 局/对局；**一次性**）**：
  - 冻结后只用一次；比较 主候选 vs 冻结参考 feed038；对手/条件：Tier2 stand 测 `S(τ*)`（主终点）+ Tier1/3 `house:hard` 点数/局（次终点）+ feed038 sparring（若候选不是 feed038）。
  - 统计：seed 级配对差（同 seed 双方位先取内均值再作差），10,000 次配对 bootstrap（RNG seed `20261224`）求 95% CI；同时报各臂 n、截尾数、蛋裂率。
  - **预注册裁决**：`SUPPORTED` 当 ΔS 点估计 >0 且 CI95 下界 >0；`REFUTED` 当 CI95 上界 <0；否则 `INCONCLUSIVE`。此为代理效度确认（G2/G3 输入）；**不授权训练/提交**，不自动开 E3。

### 4.3 E2 预算（计费墙钟）
| 块 | 局数 | 估计 |
|---|---:|---|
| SELECTION：≤4 策略（≤3 候选+参考）× (stand 64×2 = 128 + house:easy/medium/hard 3×128 = 384 + feed038 sparring 128) | ≤4×640 = 2560 | ~5–9 min（stand 带 traj 较慢） |
| CONFIRMATION：2 策略（主候选+参考）× (stand 128×2 = 256 + house:hard 128×2 = 256 + easy/medium 256×2) | ≤2×1280 = 2560 | ~4–8 min |
| CONFIRMATION feed038 sparring（仅当候选≠feed038，512 局，可并入上列 eval_ts 多对手） | ≤512 | ~1–2 min |
| Bootstrap/聚合（CPU 秒级） | — | <1 min |
- **E2 上限：25 min**；不占用 CONFIRMATION 以外的池做选择；未过 E1/E0 不进 E2。

---

## 5. 总预算与停止条件

| 阶段 | 内容 | 预算上限（计费 Mac 墙钟） | 目标估计 |
|---|---|---:|---:|
| E0 | 合同 validator + Python egg 信号 port + 探针/parity + 固定值/等价路径 hash + `tools/egg_e1_metrics.py` 开发与历史 200-215 复算校验（32 局对照） | 15 min | 5–8 min |
| E1 | 11 臂 × DISCOVERY 64 × 2 侧 × (stand traj + house:hard) + Python 回放 | 45 min | 15–25 min |
| E2 | SELECTION 64 + CONFIRMATION 128 一次确认 + bootstrap | 25 min | 8–15 min |
| 缓冲 | 重试/试点校准/磁盘清理 | 5 min | 0–5 min |
| **合计** | **零训练、零提交** | **90 min 硬上限** | **~30–50 min** |

- 测量边界：`train.py` 调用次数 **0**（零训练分钟）；官方 API 提交调用 **0**；不访问/不写入任何 hidden seeds；所有 TS 运行 `DUCKBENCH_NO_UPLOAD=1`（隔离 home/runs）。
- 沉默扩张禁止：任一阶段达上限 80% 尚未完成、或单阶段估算将超其上限 → 停止并回报，待 owner 追加批准后才继续；不得改阈值、不得事后改判。
- 数据隔离：DISCOVERY 只用于扫描/机制/τ 校准；SELECTION 只用于唯一候选选择；CONFIRMATION 一次性且只在候选/τ/判据冻结并写入 PREREG 后触碰；历史池（0-31、200-215）仅作回归/复现，不称 fresh。

---

## 6. 交付物（均在审批后创建/提交）

- 设计：本文件 `duck-rl/docs/egg-run-e0-e2-design-v1-2026-12-24.md`
- 预注册（审批后冻结）：`experiments/egg-run-e0-e2-2026-12-24/PREREG.md`（含上述阈值/池/τ 规则/bootstrap seed/停止条款；SHA256 记录）
- E0：`duck-rl/tools/egg_e0_contract.py`、`tools/egg_e0_probe.py`；`duck_rl/program.py`（KNOWN_SIGNALS/Sensors egg 信号）、`duck_rl/duel.py` 接线；`configs/egg-run/` 显式合同与 `EVAL_OPPONENTS`；E0 JSON（固定值观测、eq-path hash 对比、dyn 重算、parity）与日志
- E1：`experiments/egg-run-e0-e2-2026-12-24/E1/`（11 臂 × DISCOVERY stand/hard summaries、逐局指标 JSON、Pareto 表、机制判读）；临时原始轨迹用后删除，保留 sha256 与 run_id
- E2：`experiments/egg-run-e0-e2-2026-12-24/E2/`（SELECTION/CONFIRMATION summaries、配对 bootstrap 输出、代理确认裁决）
- 结果收口：一轮实测读数后按 SOP v2 §1 另做 GPT 总结讨论并登记 K 文档（**不属于本审批执行范围，结果返回时另起**）

---

## 7. 不做什么（anti-goals）
- 不运行 `train.py`、不导出新权重、不改 `mv_6e559ee516b8`；
- 不调用任何官方提交/激活/排行榜写 API；不重试第三次提交；
- 不在该轮内扩大臂数/种子池/τ 网格；不触碰 CONFIRMATION 做选择；不把 `house:hard` 当独立晋级门；
- 不将 `200-215`/`0-31` 重新标注为 fresh；不对截尾局填造完赛时间。

## 8. 待 owner 裁决（批准即可执行 E0）
1. 批准本设计与 **90 min 计费上限**（零训练、零提交）？
2. 批准 E0 的零训练代码改动（`duck_rl/program.py`/`duel.py` 补 egg 信号 + 合同 validator + `configs/egg-run` 显式 `EVAL_OPPONENTS`/合同字段）？
3. `DISCOVERY 5000-5063 / SELECTION 5064-5127 / CONFIRMATION 5128-5255` 新池命名是否认可？（如需改用其他未观测池，请在批准时给出区间。）
