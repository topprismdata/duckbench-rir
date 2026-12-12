# Sprint R6 · P1 准入检查（G01–G10）· 2026-12-12

**结论：7 PASS / 2 BLOCKED / 1 CONFLICT ⇒ 不满足「10/10 PASS 才启动训练」，P1 训练不得启动。** 本轮只做准入核对，未启动训练、未提交、未读确认带 2002–2385。

- **BLOCKED G05**（断开终端存活测试）与 **G06**（Mac→Linux 环境等价登记）：同源——冻结方案把 P1 训练放在 Linux 训练机，但当前没有可达的 Linux 训练机（详见 §二）。
- **CONFLICT G09**（停止规则与 checkpoint 选择规则）：冻结版 v4 调用式里的 `--ts-select last` 与 DG-1 预注册的「TS_EVAL as the baseline recipe」（= 基线配方的 `select="best"`、选带 100-115）**冲突**，等于把相对预注册多改了一个变量——与 11:0x 臂因 `LR_FIXED` 双变量被作废属同一类缺陷。**该项不记 PASS，记待决**（解法见 §四）。

## 一、逐项结论

本机环境：macOS 27.2.1 / Apple M1 Max / Node v22.23.1 / 官方 CLI 0.3.87 / kit 1.31.2 / mlx 0.32.2 / torch 2.9.1 / numpy 2.5.3 / mujoco 3.14.0。

| # | 项 | 判据 | 实测 | 结论 |
|---|---|---|---|---|
| G01 | donor r48 SHA256 | 与登记值一致 | `submissions/r48_sprint_hinge_long/policy.mlp.bin` = `309871ec9f730b0ec83d99dbf280715ef935427a2c9a5cf66d9e6bfc395ef038`；`.mlp.json` = `22b448ec4b20b642fb0767ed3446a8ec6c0126608f4669fdc0f8bc532985412b`；pin `mv_309871ec9f73`（与 K72 锚点同一字节） | PASS |
| G02 | 配置+继承项 hash | `dg1_a2r_hinge.py` 及继承项逐字 hash 登记 | 配置字节 `762009b2e9b4bef55f33e2a249f64fefd27d29bef74d766282a99a63f95e42e5`；继承项 `sn_chain_hinge.py` = `e2d58acc85819e0d83e0f022760b370794311c7722a0f6edf4b379294d1250f6`；AST 实读 `DESIRED_KL=0.01`、`LR_FIXED=None`、`REWARD_PARAMS` 与 r48 配方逐项相同。**冻结字节 = HEAD 字节**（本次按路径提交后成立；提交前 HEAD 为 `ab7b8929…`，即一次 checkout/stash 就会让 P1 实际起跑的文件与登记值失配） | PASS |
| G03 | handoff bank hash+采样语义 | hash + t=1.8/x≈3.2–3.37 m | `home/banks/a2-finish-handoff.json` = `e18a70e81114c5727a9ea06f4b689a5f4bc622dc91a258d7647c693f837c33e4`；256 条状态，seed 1000–1255，全部 `t=1.8`、`tick=90`、`node=finish`，x∈[3.1945, 3.3712] m；`bank_nodes=["finish"]`，policy `mv_309871ec9f73` 绑定 `["drive","finish"]`。该文件在 gitignored 存储 `duck-rl/home/`（`duck-rl/.gitignore:3`），非 git 跟踪 ⇒ 以 sha256 校验，不以克隆可见性校验；`freeze/inputs.sha256` 已钉 | PASS |
| G04 | 1800s 时钟定义 | train_s 语义源码核验 + MLX 守卫 + 调用式钉死 | 已核验并冻结于 `freeze/plan.md` §2.2：`train_s` 自 learner t0 计（learn.py:509）、`setup_s` 单列；停训三路=elapsed 达标 / `dl−reserve`（train.py:2443-2450，标 `"deadline"`）/ SIGTERM（`stopped="sigterm"`，train.py:2480）；MLX 死亡回退 CPU 不 abort，执法为 `summary.mlx_fallback` 非空即 INVALID；调用式 `--minutes 30 --reserve-s 0`（**选择旗标见 G09 待决**）；出带边界=启动开销+reserve>60 s | PASS |
| **G05** | **断开终端存活测试** | systemd-run transient service 实测存活 | **BLOCKED**：没有可达的 Linux 训练机。`~/.ssh/config` 里只有 `ghbstudio`(192.168.10.2) 与 `192.168.31.191`（注释「WSL训练服务器 - 保持连接」，专用 key `id_ed25519_191`）；实测 `192.168.31.191` ping down / ssh closed，`ghbstudio` banner 超时。`ssh ghb-dell` 不是别名——它落到 DNS 兜底 198.18.3.109 并被 `Connection closed`（冻结方案 §2.4/§2.5 写的「ghb-dell」因此不是可解析的机器名）。Mac 无 `systemd-run`（`setsid` 可用：探针实测子进程 PGID=SID=自身、与启动器 PGID 不同 ⇒ 进程组隔离成立，但这不是 systemd-run 等价物，也未覆盖断连存活） | **BLOCKED** |
| **G06** | **后端+版本+精度+配置已登记** | Mac→Linux 换后端/精度/并行数逐项登记 | **BLOCKED**：目标机不可达，无法登记 Linux 侧 learner/精度/并行数，也未做 Mac→Linux 等价核对。Mac 侧可登记：mlx 0.32.2 / torch 2.9.1 / numpy 2.5.3 / mujoco 3.14.0 / kit 1.31.2 / CLI 0.3.87 / `--learner mlx` | **BLOCKED** |
| G07 | TS+比较+确认带权限 | TS 100–115 / 比较带 / 确认带 2002–2385 封存 | TS 选带 = 配置内 `TS_EVAL seeds="100-115"`（与比较带 8–39、确认带 2002–2385 三者互不相交：100-115 ∩ 8-39 = ∅，∩ 2002-2385 = ∅）；比较带 8–39（与 dev 32–63 重叠 8 颗，属既有比较带，非确认）；确认带 2002–2385 全仓无读取命中（仅声明为封存），P0 的 `analyze.py` 内置「读确认带即抛错」的负向控制 | PASS |
| G08 | 判定器+五项合取未改 | `a2r_assembly_verdict.py` 逐条 | 字节 `4cf9d70b576fb9667dd79a50df16ff521c973326fd4a068b2b11d2ea7c92f7e0`（**已按路径提交，冻结字节 = HEAD 字节**；配套测试 `tools/test_a2r_assembly_verdict.py` 亦已入库）；五项判定点在源码中仍是 `ok_gain`（≥20 ms）、`ok_ci`（增益尺度下界 ≥ −20 ms）、`ok_dwell`、`ok_shift`（逐 seed 中位数改善）+ 全 rank 配对报告，PASS 条件为四项合取且 tail-only 触发 SHAPE ARTIFACT 警告；单测 7 项全过；另加了对不完整/异种子面板的 fail-closed 拒绝（收紧而非放宽） | PASS |
| **G09** | **停止规则+checkpoint 选择规则冻结** | first_normal_budget_stop；禁 best-checkpoint 挑选；停训类型 ∈ {minutes, deadline} | 停训类型侧 PASS：`stopped_by="minutes"`（elapsed 达标）或 `"steps"`（步数达标），外层 `deadline` 为绝对预算路径；`sigterm`/`error` 均判 INVALID；first_normal_budget_stop 已冻结。**选择规则侧 CONFLICT**：DG-1 预注册原文要求「reward = r48's OWN recipe … **with LR / STD / TS_EVAL as the baseline recipe**」（`docs/decisions/2026-12-11-sprint-post-A3-gates.md:37-40`），而基线配方 `configs/sprint/sn_chain_hinge.py:59` 是 `TS_EVAL = dict(..., select="best", ...)`；冻结版 v4 调用式加了 `--ts-select last`，而 `train.py:2324-2326` 会让 CLI 旗标覆盖配置 ⇒ 导出权重由「基线规则的 best-by-TS（选带 100-115）」变成「末次 checkpoint」。这是相对 DG-1 预注册的第二变量，与 11:0x 臂作废同属一类缺陷。**该项不记 PASS** | **CONFLICT** |
| G10 | 异常终止+日志+重试规则冻结 | SIGTERM 处置、日志落点、重试上限 | SIGTERM 处置已冻结（`stopped="sigterm"` ⇒ INVALID，从已有 checkpoint 导出但不作为有效剂量）；日志落点 `home/runs/<label>/train.log` + `train.pid` + `log.jsonl`/`ts_eval.jsonl`/`stats.json`；标签守卫实测存在（同名 label 仍在跑时 exit 2，train.py:264-269）⇒ 重发须换 label | PASS |

## 二、为什么没有可达的 Linux 训练机（可核查，非定性判断）

| 主机 | 登记来源 | 实测（2026-12-12） | 能否跑 kit 训练 |
|---|---|---|---|
| `192.168.31.191` | `~/.ssh/config`（注释「WSL训练服务器 - 保持连接」，key `id_ed25519_191`） | ping down / ssh closed | **是**（Linux），但当前不可达 ⇒ G05/G06 的对象 |
| `ghbstudio` = 192.168.10.2 | `~/.ssh/config` | ping down / ssh banner 超时 | 是（Linux），不可达 |
| `ghb-dell` | 仅见于冻结方案 §2.4/§2.5 与 K74 正文 | `ssh ghb-dell` 落到 DNS 兜底 198.18.3.109 → `Connection closed` | **名称不可解析**（非 ssh 别名、非 fleet 登记名） |
| win187 = 192.168.31.187 | `duck-rl/fleet/machines.json` | ping 通 / ssh 22 开 | **否**：kit 是 uv 工程，`duck-rl/pyproject.toml:26` 只声明 `sys_platform == 'darwin' and platform_machine == 'arm64'` 与 `sys_platform == 'linux'` 两个训练环境，Windows 不在其中 ⇒ `uv sync` 不建环境，`train.py`（依赖 mujoco/numba/rsl_rl）无法在此运行。machines.json 里 win187 的「CUDA training arms (RTX 3080 Ti)」属 **DG-14 黑盒 ES 旧工作流**（`tools/dg14_es.py` 只依赖 numpy + 官方 CLI，不 import mujoco/mlx/rsl_rl），与本轮 kit 训练无关 |
| dell58 = 192.168.31.58 | `duck-rl/fleet/machines.json` | ping 通 / ssh 22 开 | 同上（Windows，且 1050 Ti 4GB），只做面板评测与零训练探针 |
| mac | `duck-rl/fleet/machines.json`（controller） | 本机 | 是，但 MLX 路径 ≠ 冻结方案的 Linux 路径；且 Mac 无 systemd-run |

fleet 台账（`duck-rl/fleet/fleet-ledger.jsonl`）里出现过的机器只有 dell58（110 次）与 win187（2 次），任务类型均为 `panel`——没有任何一台 Windows 机承担过 kit 训练。

## 三、补充实测

- **warm start 路径可用，但依赖 HOME 基**：`train.resolve()`（train.py:534-543）依次试 kit 根（`HERE`）、`duck_rl.REPO`（本 clone 为 None）、`duck_rl.HOME`（= `KIT/home`）。`WARM_MLP = "../submissions/r48_sprint_hinge_long/policy.mlp.json"` 命中的是 **HOME 基**：`HOME/../submissions/...` = `duck-rl/submissions/r48_sprint_hinge_long/policy.mlp.json`（kit 根基与 repo 基均不命中）。`resolve_warm_mlp()` 得 `mv_309871ec9f73` = 登记的 r48。**换机或改 `DUCK_RL_HOME` 时必须重验**（`HOME` 由 `DUCK_RL_HOME` 或 `KIT/home` 决定，duck_rl/__init__.py:31）。此前一次「解析失败」是入口用错（`moves.resolve_move` 走 CLI move-ref 路径），不是配置缺陷。
- **bank 与部署 program 不同**：bank 内 `program` 字段指向 `programs/sprint-a2-cloneC.json`（finish 节点无 `until` 守卫），而配置 `PROGRAM` 为 `programs/sprint-a2-deploy.json`（finish 带 `fallen→recover` 守卫）。`duck_rl/env.py:178-181` 的 `load_bank` 只取 `["states"]`，故不改变训练分布；两者不一致已登记以免日后误读。
- **setsid 隔离探针**（Mac 上唯一的进程组生存证据）：`setsid nohup sh -c 'sleep 120…'` 的子进程 PGID=SID=自身（73817），与启动器 PGID（91116）不同 ⇒ 进程组信号不会命中该子树。它证明「脱离终端的进程组隔离」在本机成立，**不**等价于 systemd-run 的断连存活 + 发送者审计。

## 四、待决项（解法与代价）

### 待决 1：G09 选择规则 —— 需要 v5 修订（改门须重新审批）

推荐解法：**删掉 `--ts-select last`**，并把 G09 的「禁 best-checkpoint 挑选」改写为可判定的版本——
「选择只允许用**预注册的 TS 选带 100-115** 与**基线配方的机械规则**（best-by-TS）；禁止在比较带 8–39 或确认带 2002–2385 上择优；禁止在看到装配结果后回头重选或改选」。依据：DG-1 预注册明文继承基线 TS_EVAL（= `select="best"`），而 100-115 与两个测量带互不相交，选择带不泄漏进测量带；同时恢复「单变量 = 被训练节点 + bank」的原始设计。代价：导出的是 best-by-TS checkpoint（与 r48 自身导出规则一致，可比），但不再满足「末次权重」这一更强口径。

备选：保留 `--ts-select last` 并在 v5 中**明写**这是相对 DG-1 的刻意第二变量（则该臂不能声称是「继承 r48 全部配方」，与 11:0x 一样需要单列说明）。代价：可比性下降、结论强度下降。

不接受的第三条路：不改 `--ts-select last`、也不在 v5 写明——那等于把已知缺陷带进训练。

### 待决 2：配置 docstring 仍写着 P0 已推翻的 38 ms 归因

`duck-rl/configs/sprint/dg1_a2r_hinge.py:14-15,22-23` 仍写「binding the finish node to another instance costs ~38 ms」「variant C … PAYS the 38 ms」，而 P0 已证明该对照权重不同源、38 ms 是权重差（`../experiments/sprint-r6-p0-2026-12-12/RESULTS.md` §二）。**本轮不改**：该文件字节 `762009b2…` 同时被 KB 记录、`freeze/inputs.sha256` 与 `freeze/dg1_a2r_hinge.py` 副本钉住，改一处即与冻结输入失配，P1 实际起跑的文件不再是冻结件。修法与待决 1 合并进同一次 v5：改 docstring → 重算 `inputs.sha256`/`freeze/MANIFEST.sha256`/外层 `MANIFEST.sha256` → 重锚 KB 引用（`scripts/kb/refresh_refs.py` 不静默愈合，须人工确认后重锚）→ 重新冻结。

### 待决 3：冻结方案里的机器名不可解析

§2.4/§2.5 写「ghb-dell（Linux）」，但该名既非 ssh 别名也非 fleet 登记名（实测落到 DNS 兜底并被拒）。v5 应改为写实的登记名（`192.168.31.191` 或新登记的 Linux 训练机），否则准入记录指向一个不可达的名字。

## 五、解锁条件

1. **G05**：`192.168.31.191`（或新登记的 Linux 训练机）ssh 可达后，实测一次 systemd-run transient service：断开 SSH 后进程仍存活；同时查外层 supervisor/timeout/systemd 时限，并用 auditd 或 eBPF 记录 SIGTERM 发送者 PID。信号来源未查明前**不得**写「已根因修复」。若改在 Mac 上跑，须把 G05 判据改写为 setsid 隔离 + 断连存活实测（本次探针只覆盖隔离，未覆盖断连），并重新冻结该判据。
2. **G06**：在目标机登记 learner 后端（MLX/CPU torch）、版本、精度（fp 位宽）、并行数、env 步数速率，并声明「环境变化 ≠ 原配置重跑」，任何不可等价项在收口标注。
3. **G09 + 待决 1/2/3**：一次 v5 修订（选择规则、docstring 更正并重锚、机器名写实）后重新冻结。
4. 上述全部通过前 ⇒ P1 训练不得启动。P0 已确认 38 ms 归因无效，A2R 仍是当前唯一在册的终段训练臂，但剂量与准入门未过之前不投训练算力。

## 六、复核

```sh
cd duck-rl
shasum -a 256 submissions/r48_sprint_hinge_long/policy.mlp.bin configs/sprint/dg1_a2r_hinge.py \
  configs/sprint/sn_chain_hinge.py home/banks/a2-finish-handoff.json tools/a2r_assembly_verdict.py
.venv/bin/python -m pytest tools/test_a2r_assembly_verdict.py -q
```

本目录 `MANIFEST.sha256` 覆盖本记录与准入证据 JSON；`admission.json` 是机器可读的门禁状态。
