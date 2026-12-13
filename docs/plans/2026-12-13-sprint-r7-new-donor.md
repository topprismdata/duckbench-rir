# Sprint R7 新 donor 主线 实施计划

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 零训练筛出三个候选 donor 的新机制/速度证据，再对一个胜出者做满剂量 finish 专业化训练，判定新 donor 能否带来可装配的更快基础运动能力。

**Architecture:** 两阶段。Phase A 全部零训练（官方 CLI 面板 3 s/个 + `.traj` 50 Hz 分段），先花几分钱买信息；Phase B 只投一个臂的 30 min 满剂量训练，事前授权、bank 按 donor 重建、判定复用既有五项合取。Phase C 仅在 B 过门后做 P3b 两实例装配。

**Tech Stack:** Python 3.12（duck-rl venv）、官方 CLI 0.3.87（Node）、kit 1.31.2、`.traj` 二进制（DUCKTRJ1，50 Hz）、KB 登记脚本（`scripts/kb/`）

**Spec:** `docs/specs/2026-12-13-sprint-r7-new-donor-design.md`

## Global Constraints

- 引擎只许官方 CLI：`/Users/guohongbin/1-Projects/duckbench-rir/sources/dbcli/node_modules/duckbench/dist/main.js`（0.3.87）；node `/Users/guohongbin/.local/bin/node`；kit 1.31.2。
- 评测一律隔离：`HOME=<iso>/home DUCKBENCH_HOME=<iso>/ddbhome`，并在面板里确认 `on_site=no`。
- 种子带：TS 选择 `100-115`；测量 `8-39`；跨带稳健性 `1264-1295`；**`2002-2385` 禁止触碰**；bank 采样用 `1000-1255`。
- 训练门：`1740 ≤ train_s ≤ 1920`，MLX 失败数必须 0，否则登记 `EXPLORATORY_PILOT`/`INCOMPLETE`。
- 训练前必须有 decision：kind `RUN`、purpose `TRAIN`、`budget_minutes=30`，经 `scripts/rl/train_gate.py` 放行。
- `duck-rl/home/` 被 gitignore：任何进入结论的字节必须复制到 `duck-rl/kb/evidence/sprint-r7-donor-2026-12-13/` 并由 `MANIFEST.sha256` 覆盖。
- 判定器 `duck-rl/tools/a2r_assembly_verdict.py` **逐字不改**。
- reward 逐字不改：`w_metric=2.0, w_prog=3.0, w_finish=5.0, w_time=0.5, fall_pen=2.0, w_head=0.5, w_smooth=0.1, w_fast=40.0, fast_q=2.35`。
- 任何结论不得称"确认"，不得解除确认带。

## Review Focus

- **`.traj` 解码遇到非 21 自由度或截断文件**：合理预期是拒绝该 seed 并记录，**不是**用 `(len-16)//(4*n)` 蒙出一个行宽。测试必须覆盖 `nq≠21`。
- **分段阈值穿越恰好落在两帧之间**：合理预期是线性插值到 20 ms 网格；直接取"第一个 x≥阈值的帧"会系统性偏移 ≤20 ms，足以吃掉 15 ms 门。
- **donor 的 strategy move 结构与 program 节点不匹配**：合理预期是拒绝装配并登记 HOLD，不是让 CLI 静默丢件。
- **面板 headline 是 16 个最好 seed 的均值**：合理预期是同时报逐 seed 中位位移；只看 headline 会把尾部伪影当进步。
- **训练配置换了 donor 却漏换 bank**：合理预期是配置自检拒绝启动（bank 的 `policies[0].id` 必须等于本臂 donor 的 pin）。

---

### Task 1: 冻结预注册与证据骨架

**Files:**
- Create: `experiments/sprint-r7-donor-2026-12-13/prereg.md`
- Create: `experiments/sprint-r7-donor-2026-12-13/program_sprint-a2-deploy.json`（从 `duck-rl/submissions/a3drv_r48_1101/program.json` 复制，字节必须与 `61543689…` 相同；**勘误**：本节原写"从 v6 包复制"，但 v6 包的同名文件是 `d50512c6…`，与 `61543689` 只差一个行尾换行、JSON 相同；`61543689` 才是 a3drv 与 A2R 证据包 `program_a2r_deploy.json` 的字节）。
- Create: `experiments/sprint-r7-donor-2026-12-13/inputs.sha256`
- Create: `duck-rl/kb/evidence/sprint-r7-donor-2026-12-13/MANIFEST.sha256`（先留空文件，Task 4 填）

**Interfaces:**
- Produces: `r7_prereg` 常量块（donor 集、双入口门、分段定义、band 映射），后续任务全部引用它；`inputs.sha256` 覆盖三 donor 的 policy/program/submission 与 CLI/kit 版本文件。

- [ ] **Step 1: 写 prereg.md**，必须含：三个 donor 的目录路径与三件套文件名；双入口阈值（EXPLOIT：CLI headline ≥10 ms **且** 逐 seed 配对中位 < 0；EXPLORE：某段逐 seed 配对中位 ≤ −15 ms **且** `t_finish` 配对中位 < 0 **且** 32/32 完赛；其余为 HOLD）；三段定义（0→1.0 m、1.0→3.2 m、3.2 m→线，按 `tail[0]`＝torso_reach 线性插值到 20 ms）；band 映射；"本轮不产生确认性数字"的声明。
- [ ] **Step 2: 复制部署 program 进本轮包并生成 inputs.sha256**（复制而不是跨包相对跳转：一旦 v6 包被移动/清理，bank 配方与训练配置就断了。**源是 a3drv 的 program，不是 v6 包的同名文件**——见 Task 1 Files 的勘误）

```bash
cd /Users/guohongbin/.omp/wt/graph-decisions-duckbench-rir-e09-launch/experiments/sprint-r7-donor-2026-12-13
cp ../../duck-rl/submissions/a3drv_r48_1101/program.json program_sprint-a2-deploy.json
shasum -a 256 program_sprint-a2-deploy.json   # 必须是 61543689a3d3…，否则停下查
sha256sum ../../duck-rl/submissions/{dg11r_sc60,a3drv_r48_1101,dg10_latslip}/{policy.mlp.json,program.json,submission.json} \
          ../../duck-rl/submissions/r48_sprint_hinge_long/policy.mlp.json \
          ../sprint-r6-v6-freeze-2026-12-13/{cli.sha256,duckbench-kit.json} \
          program_sprint-a2-deploy.json > inputs.sha256
```
- [ ] **Step 3: 验证** `sha256sum -c inputs.sha256` 全 OK，`wc -l` = 13，且 `program_sprint-a2-deploy.json` 的摘要是 `61543689a3d3a168321119085ab639f51fbd25053df1fc416cd34e057c03aa64`。
- [ ] **Step 4: Commit**（`commit.draft()` → `only("experiments/sprint-r7-donor-2026-12-13/**")`）

---

### Task 2: `.traj` 分段工具

**Files:**
- Create: `duck-rl/tools/segment_times.py`
- Test: `duck-rl/tools/test_segment_times.py`

**Interfaces:**
- Consumes: `experiments/sprint-champion-compare/decode.py` 的 `load(path) -> (nq, frames, rows)`（**复用，不重写**；已在真实冠军轨迹上验证；`nq+3` 行宽，`tail = row[nq:] = [torso_reach, feet_on_ground, y]`）。
- Produces: `crossing_time(rows, level) -> float|None`（在 `tail[0]`＝torso_reach 上找首次越阈，**线性插值到 20 ms 网格**）；`segments(rows) -> dict`（键 `t_1m, t_32m, t_finish, seg_start, seg_mid, seg_finish`）；`check_against_panel(seg, finish_t) -> bool`（≤1 帧＝20 ms）。

- [ ] **Step 1: 写失败测试** —— 用 `struct` 合成一个真 `DUCKTRJ1` 临时文件：8 字节 magic + `<II`(nq=21, n) + `n×24 float32`，其中 `tail[0] = 0.5*t`（其余列填 0），断言 `crossing_time(rows,1.0) == 2.0 ± 0.02`、`crossing_time(rows,3.2) == 6.4 ± 0.02`；再断言 `check_against_panel` 在差 0.04 s 时返回 False。
  **另加一条 `nq != 21` 的拒绝测试，但必须打在本工具自己的守卫上**——`decode.load` 只校验 magic，会照 `stride=nq+3` 把 `nq=20` 的文件解出来，所以**不能**断言"`decode.load` 会拒绝"。正确做法：`segment_times` 里包一层 `load_checked(path)`，先 `nq, frames, rows = decode.load(path)`、再 `assert nq == 21, f"unexpected nq={nq}"`，测试断言 `load_checked` 对 `nq=20` 抛 `ValueError/AssertionError`。
- [ ] **Step 2: 运行确认失败**：`duck-rl/.venv/bin/python -m pytest duck-rl/tools/test_segment_times.py -v` → ImportError。
- [ ] **Step 3: 实现** `load_checked`/`crossing_time`/`segments`/`check_against_panel`：**阈值一律作用在 `tail[0]`（torso_reach）**，不是 `q[:,0]`（root x）——两者恒差 4.5–5.2 cm ≈ 18–21 ms，足以吃掉 15 ms 门（设计 §5.5）。`t = 0.02*arange(frames)`。`nq != 21` 必须显式拒绝（`decode.load` 不替你拒绝）。
- [ ] **Step 4: 运行确认通过**；再用真实 `.traj` 冒烟（`/tmp/a2r_iso/ddbhome/runs/20261213-081201-d64add/seed-10.traj`），断言 `0 < t_1m < t_32m < t_finish` 且 `t_finish` 与该 seed 的 `milestones.finish_t`（**未取整**；row 级 `finish_t` 只作次级核对）相差 ≤ 20 ms。
- [ ] **Step 5: Commit**

---

### Task 3: 筛选面板（@8-39，四个臂）

**Files:**
- Create: `duck-rl/kb/evidence/sprint-r7-donor-2026-12-13/panel_{r48solo,dg11r,a3drv,dg10}_8-39.json`

**Interfaces:**
- Consumes: 各臂自己的 `submission.json`（按它自带的 move 结构，不改造它）。
- Produces: 四份面板 JSON + 每份的 `run_id` 与 `$ISO/ddbhome/runs/<run_id>/` 路径（Task 4 要解 `.traj`）。

**结构对齐（设计 §5.6，硬性）**：`r48solo`（`r48_sprint_hinge_long`，单 `run`）是 DG-11R 与 DG-10 的对手；已入册的两实例对照 2.2730 是 A3 的对手。**不得**拿两实例对照去比 DG-11R/DG-10。

- [ ] **Step 1: 建隔离 scratch**：`ISO=/tmp/r7_iso`，`mkdir -p $ISO/{home,ddbhome,panels}`，每个臂一个 `arms/<name>/`，把 `policy.mlp.json`、**所有 `*.mlp.bin`**、`program.json`、`submission.json` 整体复制（缺 `.bin` 会报 `move ref missing`；A3 需要 `base-0.mlp.*` 与 `policy.mlp.*` 两套）。
- [ ] **Step 2: 冒烟**：每个臂先跑 `--seeds 0-1`，断言 `valid: true`、`on_site: "no"`、`finished` 计数；任何臂冒烟失败立即停并登记，不得"跳过继续跑"。
- [ ] **Step 3: 跑四个面板**

```bash
cd $ISO/arms/<arm> && HOME=$ISO/home DUCKBENCH_HOME=$ISO/ddbhome \
  node <CLI> simulate sprint submission.json --seeds 8-39 --json > $ISO/panels/<arm>_8-39.json
```
- [ ] **Step 4: 复制面板进证据目录；对每份记录 `run_id`、`moves`（从 `submission.json` 取，面板 JSON 不带 moves）、以及 run 目录路径。**
- [ ] **Step 5: 抽检**：每份 `len(seeds)==32`、`invalid==0`、`finished` 与 DNF 如实记录（DG-10 可能不完赛，照实记，不掩盖）。
- [ ] **Step 6: Commit**（四份面板 + 记录文件）

---

### Task 4: 分段 + 双入口判定 + 证据包封

**Files:**
- Create: `duck-rl/kb/evidence/sprint-r7-donor-2026-12-13/segments.tsv`
- Create: `duck-rl/kb/evidence/sprint-r7-donor-2026-12-13/dual_entry_verdict.txt`
- Modify: `duck-rl/kb/evidence/sprint-r7-donor-2026-12-13/MANIFEST.sha256`

**Interfaces:**
- Consumes: Task 2 的 `segments()`、Task 3 的四份面板与 run 目录；**仅作 A3 的对手**：已入册两实例对照 `duck-rl/kb/evidence/a2r-assembly-2026-12-13/panel_control_r48r48_8-39.json`（2.2730）。DG-11R/DG-10 的对手是 Task 3 新跑的 `r48solo`，**不得**用这一份。
- Produces: 每臂 × 每 seed 的三段用时 + 与**其结构对齐对手**的配对差分；`EXPLOIT`/`EXPLORE`/`HOLD` 判定文字。

- [ ] **Step 1: 逐臂解 32 个 `.traj`**，写 `segments.tsv`（表头 `arm seed t_1m t_32m t_finish seg_start seg_mid seg_finish status`）；解码失败的 seed 写 `status=REJECT` 并在判定文字里报数。
- [ ] **Step 2: 配对差分，对手按结构选取**（设计 §5.6）：`dg11r`、`dg10` 对 `r48solo`；`a3drv` 对已入册两实例对照。对每段算逐 seed 差，报中位数与 bootstrap 95% CI（既有约定 `seed=1204`、20000 次）。**禁止**把 `r48solo` 与两实例对照混成一个基线池。
- [ ] **Step 3: 写 dual_entry_verdict.txt**，逐臂一行结论 + 依据（写明"对的是哪个对手"）；同时报：CLI headline、逐 seed 中位位移、完赛数、DNF 数、`D_pi: NOT RUN` 的披露。
- [ ] **Step 4: 生成 MANIFEST**：`cd <ev> && sha256sum $(ls | grep -v MANIFEST) > MANIFEST.sha256 && sha256sum -c MANIFEST.sha256`
- [ ] **Step 5: Commit**

---

### Task 5: Phase B 事前授权

**Files:**
- Create: `experiments/sprint-r7-donor-2026-12-13/decision.json`
- Modify: `kb/data/knowledge.jsonl`（经 `scripts/kb/register_r7_donor.py`）

**Interfaces:**
- Consumes: Task 4 的胜出 donor 名；**所有者批准的预算表** `~/.local/state/duckbench-rir/graph-decisions/plan-budgets.json`（`plan_id=r7-donor`，上限 ≥ 30 min）。
- Produces: 可被 `train_gate.py` 验证的 decision（`kind=RUN`、`purpose=TRAIN`、`budget_minutes=30`、`plan_id`、`hypothesis_id`、11 个 `DECISION_FIELDS`、`evidence_refs`、`round_plan.change` **恰一个键**）。

- [ ] **Step 1: 先写配置**（Task 7 Step 1），以便取 `config_sha256`/`config_effective_sha256`；顺序不能反——decision 冻结的是内容摘要。
- [ ] **Step 2: 检查预算表是否存在**：`ls ~/.local/state/duckbench-rir/graph-decisions/plan-budgets.json`。**不存在则停**：把"需要所有者批准 `plan_id=r7-donor`、上限 30 min"写成收口说明，不写 decision、不启动训练。
- [ ] **Step 3: 写 `round_plan.change` 为单因子**：`{"DONOR_ARM": ["submissions/r48_sprint_hinge_long", "submissions/<胜出 donor>"]}`——一个键、两个标量（配置由它派生 `PROGRAM`/`BASE_STRATEGY`/`WARM_MLP`/`ENV.bank`，见 Task 7）。不要把 PROGRAM/BASE_STRATEGY/bank 写成三个键：`decide._round_plan` 要求恰一个键、值为两个标量。
- [ ] **Step 4: 写 decision.json**，逐字段填真实摘要（`sha256sum` 现算，不抄）；`confirm_seeds` 与 `ts_seeds` 必须不相交（`ts_seeds=100-115`、`confirm_seeds=8-39`）。
- [ ] **Step 5: 跑 `scripts/rl/train_gate.py` 的校验/help 路径**，确认通过；**此时仍不启动训练**。
- [ ] **Step 6: 若 Task 4 全 HOLD** → 不写 decision，登记"本轮无训练"，跳到 Task 10。
- [ ] **Step 7: Commit**

**Review:** per-task — 授权/预算

---

### Task 6: 重建 donor 专用 handoff bank

**Review:** per-task — 数据生成

**Files:**
- Create: `duck-rl/home/banks/r7-<donor>-finish-handoff.json`（gitignored）
- Create: `duck-rl/kb/evidence/sprint-r7-donor-2026-12-13/bank_manifest.txt`（摘要 + 关键字段）

**Interfaces:**
- Produces: bank 的 `policies[0].id` == 本臂 donor 的 pin；`bank_nodes == ["finish"]`；`states` 数量 256。

- [ ] **Step 1: 生成**（`--nodes` 是**采集触发**，`--policy drive=` 是**前 1.8 s 由谁跑**；两个参数不可混用）

```bash
cd duck-rl && .venv/bin/python make_bank.py --challenge sprint \
  --program ../experiments/sprint-r7-donor-2026-12-13/program_sprint-a2-deploy.json \
  --nodes finish \
  --policy drive=<donor 的 policy.mlp.json> \
  --seeds 1000-1255 --out home/banks/r7-<donor>-finish-handoff.json
```
- [ ] **Step 2: 验证**：读回 JSON，断言 `format=="duck-rl-bank/1"`、`bank_nodes==["finish"]`、`len(states)==256`、`policies[0].nodes==["drive"]`、`policies[0].id` 等于 donor pin；把这几项与 `sha256sum` 写进 `bank_manifest.txt`。**`policies[0].nodes` 必须断言**：若写成 `finish=`，1.8 s 之前跑的是 stock `walk`，采到的就不是 donor 的交接分布。
- [ ] **Step 3: Commit**（仅 `bank_manifest.txt`；bank 本体在 gitignored 目录）

---

### Task 7: 满剂量训练 + 导出校验

**Review:** per-task — 授权/预算

**Files:**
- Create: `duck-rl/configs/sprint/r7_<donor>_finish.py`
- Create: `duck-rl/kb/evidence/sprint-r7-donor-2026-12-13/run_facts.txt`

**Interfaces:**
- Consumes: Task 5 的 decision、Task 6 的 bank。
- Produces: 训练 run 的 `train_s`、MLX 失败数、导出权重 sha256（必须等于 `ts_eval/ckpt-<best>` 的 `policy.mlp.json`）。

- [ ] **Step 1: 复制 A2R 配置**为 `r7_<donor>_finish.py`，并把三处硬编码替换成**从单一键派生**：

```python
DONOR_ARM = "submissions/<donor>"                 # 唯一可变的键（授权记录里的单因子）
PROGRAM = f"../experiments/sprint-r7-donor-2026-12-13/program_sprint-a2-deploy.json"  # 统一 deploy，本轮包内的钉住副本（设计 §5.4）
BASE_STRATEGY = DONOR_ARM
WARM_MLP = f"../{DONOR_ARM}/policy.mlp.json"      # 从 donor 自身热启，不从 r48（设计 §6.2）
ENV = dict(..., bank=f"home/banks/r7-<donor>-finish-handoff.json", ...)
```
reward、`DESIRED_KL`、`LR`、`TS_EVAL` 逐字不变。
- [ ] **Step 2: 自检（三条，任一不符 raise）**：① `ENV.bank` 的 `policies[0].id` == donor pin 且 `policies[0].nodes == ["drive"]`；② `TS_EVAL["seeds"]=="100-115"`、`select=="best"`；③ `WARM_MLP` 解析到的文件 sha256 == donor 的 `policy.mlp.json`（不是 r48 的 `22b448ec…`）。
- [ ] **Step 3: 经 gate 启动训练**（30 min，`--detach` 按 gate 要求），记录 pid 与会话 id。
- [ ] **Step 4: 训练结束后核对** `train_s ∈ [1740,1920]`、`mlx_fallback is null`、`stopped_by=="minutes"`；不满足则登记 `INCOMPLETE`/`EXPLORATORY_PILOT`，**并停止后续装配判定**。
- [ ] **Step 5: 导出校验**：`sha256(submissions/<arm>/policy.mlp.json) == sha256(home/runs/<arm>/ts_eval/ckpt-<best>/policy.mlp.json)`。
- [ ] **Step 6: 写 run_facts.txt** 并 Commit。

---

### Task 8: 装配判定（复用冻结判定器）

**Files:**
- Create: `duck-rl/kb/evidence/sprint-r7-donor-2026-12-13/panel_{cand,ctrl}_<donor>_8-39.json`
- Create: `duck-rl/kb/evidence/sprint-r7-donor-2026-12-13/verdict_assembly.txt`

**Interfaces:**
- Consumes: `duck-rl/tools/a2r_assembly_verdict.py`（不改）、Task 7 的导出权重与 donor 原始权重。
- Produces: 五项合取判定（gain/CI/dwell/shift）+ 对照校准结论。

- [ ] **Step 1: 两臂各跑 32 seed @8-39**：候选 `donor(drive) → r7_finish`，对照 `donor(drive) → donor(finish)`；**同一 program 字节**，只换 finish 权重（照 A2R 的做法）。
- [ ] **Step 2: 跑判定器**：`python tools/a2r_assembly_verdict.py <cand> <ctrl> "R7-<donor>"`，原文落盘。
- [ ] **Step 3: 校准纪律**：若判定器给出的 `gain` 与 `ctrl_result − cand_result` 不一致、或两臂 seed 集合不等，停下来先查，**不改判据**。
- [ ] **Step 4: Commit**

---

### Task 9: P3b 两实例装配

**Files:**
- Create: `duck-rl/kb/evidence/sprint-r7-donor-2026-12-13/panel_p3b_8-39.json`
- Create: `duck-rl/kb/evidence/sprint-r7-donor-2026-12-13/verdict_p3b.txt`

**Interfaces:**
- Consumes: 新 donor 的 drive 权重、已冻结的 A2R finish 权重（`010b68e3…`）、Task 8 的单实例结果作基线。
- Produces: `≥10 ms` 且"无新增 DNF"的判定。

**要回答的问题（先写进 `verdict_p3b.txt` 的方法段）**：把**在 r48 交接分布上训练出来的 finish**（A2R `010b68e3…`）接到**新 donor** 的 drive 上，finish 专业化的收益是否**跨 donor 可迁移**？预期可能为负（分布不匹配），负结果同样有信息量。

- [ ] **Step 1: 只在 Task 8 过门后执行**；否则本任务登记 `SKIPPED (Phase B did not pass)` 并 Commit。
- [ ] **Step 2: 跑 P3b 装配 panel @8-39**：`donor(drive, 原权重) → finish(A2R 010b68e3)` 两 move 条目，program 用统一 deploy（设计 §5.4）。
- [ ] **Step 3: 判定**：与 Task 8 的 Phase-B 装配结果比，报逐 seed 中位位移、DNF 差、以及"同权重双实例拆分成本 = 0"的既有事实（P0 已测，32-63 与 1264-1295 都是 0）——所以差异只能归给权重，不能归给结构。
- [ ] **Step 4: Commit**

---

### Task 10: 收口与登记

**Files:**
- Create: `scripts/kb/register_r7_donor.py`
- Modify: `kb/data/knowledge.jsonl`, `kb/data/relations.jsonl`
- Create: `experiments/sprint-r7-donor-2026-12-13/{plan.md,decision.json,MANIFEST.sha256}`

**Interfaces:**
- Produces: KB 记录（1 ART + 1~3 OBS + 1 HYP + 可选 1 DEC）与关系；`validate.py` exit 0 / errors 0；`sweep.py` PASS。

- [ ] **Step 1: 写 register_r7_donor.py**（幂等；摘要运行时算；已存在则替换同 id），照 `scripts/kb/register_r6_v6_transfer.py` 的结构。
- [ ] **Step 2: 运行登记**，然后 `scripts/kb/validate.py` 必须 `errors=0`，`scripts/kb/sweep.py` 必须 PASS。
- [ ] **Step 3: 封包**：`experiments/sprint-r7-donor-2026-12-13/` 生成 `MANIFEST.sha256` 并 `sha256sum -c` 全 OK。
- [ ] **Step 4: 复算校验**：`cd duck-rl/kb/evidence/sprint-r7-donor-2026-12-13 && sha256sum -c MANIFEST.sha256` 全 OK。
- [ ] **Step 5: Commit**，并在提交信息里列出：胜出 donor、双入口判定、是否训练、`train_s`、装配判定、P3b 展开与否。

---

## 自审记录

- **Spec 覆盖**：设计 §7 Phase A → Task 1/3/4；§5.1/§5.2 分段 → Task 2/4；**§5.6 结构对齐基准 → Task 3 Step 3–5 与 Task 4 Step 2**；§5.3 bank → Task 6；§6.2 判定 → Task 8；§6.3 P3b → Task 9；§3 授权 → Task 5；§8 交付物 → Task 10。
- **口径复核**：`r48_sprint_hinge_long` 是单 `run`（`mv_309871ec9f73`），`dg11r_sc60`/`dg10_latslip` 同为单 `run`，`a3drv_r48_1101` 是 drive+finish 两节点（`mv_7f6a91570f4e` + `mv_309871ec9f73`）；8-39 上无 r48 单节点面板 ⇒ Task 3 必须补跑。
- **Step 粒度**：每步一条动作 + 可检查结果；无"处理边界情况"类空步。
- **类型一致**：`segments()` 的键名在 Task 2 定义、Task 4 使用，一致；`policies[0].id` 在 Task 6 断言、Task 7 Step 2 复验，一致。
- **Review Focus 对应**：解码边界 → Task 2 Step 1/3；插值 → Task 2 Step 1；move 结构不匹配 → Task 3 Step 2 + Task 9 Step 1；headline vs 中位 → Task 4 Step 3；bank 漏换 → Task 7 Step 2。
- **比例**：计划约 3 倍于设计，未到"转录程序"的程度（代码块只有签名与命令）。
- **Review 标记**：Task 5/7 涉及**授权与训练**（不可回滚的资源支出），标 `**Review:** per-task — 授权/预算`；Task 6 涉及**训练数据生成**（bank 决定整臂分布），标 `**Review:** per-task — 数据生成`。

## Builder check 处置（独立实施者读设计后提的 10 问）

| # | 问题 | 处置 |
|---|---|---|
| 1 | DG-11R/DG-10 的 program 没有 finish 节点，Phase B 怎么训 finish？ | **已定**：全体统一用 `program_sprint-a2-deploy.json`（设计 §5.4）。依据=四个 program 的 walk 参数完全相同（`vx 0.19, head_pitch 0.6` 已核），节点名只是标签。 |
| 2 | 授权走不通：`plan-budgets.json` 不存在、`round_plan.change` 要单因子 | **已定**：Phase B 默认**不启动**，等所有者批 `plan_id=r7-donor`（设计 §7 前置）；单因子 = `DONOR_ARM` 一个键（Task 5 Step 3 / Task 7 Step 1）。 |
| 3 | Phase A 的 r48 基线到底是单节点还是两实例？ | **已定**：两个都要（设计 §5.6）。r48 单节点是 DG-11R/DG-10 的对手（须补跑 3 s），两实例 2.2730 是 A3 的对手（已入册）。 |
| 4 | bank 把 donor 挂 `drive` 还是 `finish`？设计与计划互相矛盾 | **已定**：`--nodes finish`（采集触发）+ `--policy drive=<donor>`（前 1.8 s 由 donor 跑），并断言 `policies[0].nodes==["drive"]`（Task 6）。计划此前的 `finish=` 是错的，已改。 |
| 5 | "线"取哪一列？torso_reach 与 root x 差 18–21 ms | **已定**：一律用 `tail[0]`=torso_reach（设计 §5.5），并要求与面板 `milestones.finish_t`（未取整）对账 ≤1 帧（Task 2 Step 3–4）。 |
| 6 | r48 的 `.traj` 只在 `/tmp`，证据包里没有 | **已定**：Task 3 补跑 r48 单节点，轨迹同席同批产生；证据包收 gzip + 逐文件摘要（设计 §10）。 |
| 7 | warm start 用 r48 还是 donor？ | **已定**：用 donor 自己（设计 §6.2），并由 `DONOR_ARM` 派生，避免从后门灌入 r48 步态。 |
| 8 | EXPLOIT 只看 headline 会放过尾部伪影 | **已定**：headline ≥10 ms **且** 逐 seed 中位位移 < 0（设计 §6.1）。 |
| 9 | EXPLORE 的"某段 ≥15 ms"方向/统计量未定 | **已定**：至少一段的**逐 seed 配对抗差中位数** ≤ −15 ms（更快）、总时间不退化、32/32 完赛（设计 §6.1）。 |
| 10 | A3 的结论范围、P3b 跟谁比 | **已定**：A3 只称"drive 节点的改进"（设计 §8b）；P3b 问的是"r48 分布上训出的 finish 能否迁移到新 donor"，对照 = Phase B 装配结果（Task 9）。 |

顺带修正的口径错误（复核时发现）：设计 §1 把「DG-11R 快 41 ms」「冠军差距 ~100 ms」当可判定差值——两者都是**跨带/跨统计量**，已就地加警告，只作量级参考。
