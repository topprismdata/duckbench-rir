# Sprint R6 · P1 准入检查（G01–G10）· 2026-12-12

**结论：8 PASS / 2 BLOCKED ⇒ 不满足「10/10 PASS 才启动训练」，P1 训练不得启动。** 本轮只做准入核对，未启动训练、未提交、未读确认带 2002–2385。

阻塞项：**G05（断开终端存活测试）** 与 **G06（Mac→Linux 环境等价登记）**。两者同源：冻结方案把 P1 训练放在 ghb-dell（Linux，systemd-run transient service），但该机当前 ssh 不可达（`Connection closed by 198.18.3.109 port 22`），`192.168.31.191` 主机 down，`ghbstudio`（192.168.10.2）ssh banner 超时。可达的 fleet 机器只有 win187 / dell58（Windows，192.168.31.187 / .58，ping+22 端口开），二者是面板评测机，不是训练机。

已核对的字节与读数（本机 macOS 27.2.1 / Apple M1 Max / Node v22.23.1 / 官方 CLI 0.3.87 / kit 1.31.2 / mlx 0.32.2 / torch 2.9.1 / numpy 2.5.3 / mujoco 3.14.0）：

| # | 项 | 判据 | 实测 | 结论 |
|---|---|---|---|---|
| G01 | donor r48 SHA256 | 与登记值一致 | `submissions/r48_sprint_hinge_long/policy.mlp.bin` = `309871ec9f730b0ec83d99dbf280715ef935427a2c9a5cf66d9e6bfc395ef038`；`.mlp.json` = `22b448ec4b20b642fb0767ed3446a8ec6c0126608f4669fdc0f8bc532985412b`；pin `mv_309871ec9f73`（与 K72 锚点同一字节） | PASS |
| G02 | 配置+继承项 hash | `dg1_a2r_hinge.py` 及继承项逐字 hash 登记 | 配置工作树 `762009b2e9b4bef55f33e2a249f64fefd27d29bef74d766282a99a63f95e42e5`（HEAD 为 `ab7b8929…`，工作树含 TS 选带 100-115 与 `LR_FIXED=None` 的 DG-1 修正）；继承项 `sn_chain_hinge.py` = `e2d58acc…`；AST 实读 `DESIRED_KL=0.01`、`LR_FIXED=None`、`REWARD_PARAMS` 与 r48 配方逐项相同 | PASS |
| G03 | handoff bank hash+采样语义 | hash + t=1.8/x≈3.2–3.37 m | `home/banks/a2-finish-handoff.json` = `e18a70e81114c5727a9ea06f4b689a5f4bc622dc91a258d7647c693f837c33e4`；256 条状态，seed 1000–1255，全部 `t=1.8`、`tick=90`、`node=finish`，x∈[3.1945, 3.3712] m；`bank_nodes=["finish"]`，policy `mv_309871ec9f73` 绑定 `["drive","finish"]` | PASS |
| G04 | 1800s 时钟定义 | train_s 语义源码核验 + MLX 守卫 + 调用式钉死 | 已核验并冻结于 `freeze/plan.md` §2.2：`train_s` 自 learner t0 计（learn.py:509）、`setup_s` 单列；停训三路=elapsed 达标 / `dl−reserve`（train.py:2443-2450，标 `"deadline"`）/ SIGTERM（`stopped="sigterm"`，train.py:2480）；MLX 死亡回退 CPU 不 abort，执法为 `summary.mlx_fallback` 非空即 INVALID；调用式 `--minutes 30 --reserve-s 0 --ts-select last`，出带边界=启动开销+reserve>60 s | PASS |
| G05 | 断开终端存活测试 | systemd-run transient service 实测存活 | **BLOCKED**：ghb-dell ssh `Connection closed by 198.18.3.109:22`；`192.168.31.191` 主机 down；`ghbstudio` banner 超时。Mac 无 `systemd-run`（`setsid` 可用，探针实测子进程 PGID=SID=自身、与启动器 PGID 不同 ⇒ 进程组隔离成立，但这不是 systemd-run 等价物）。替代机 win187/dell58 是 Windows 面板机（ssh 22 开，ping 通），无 kit 训练环境 | **BLOCKED** |
| G06 | 后端+版本+精度+配置已登记 | Mac→Linux 换后端/精度/并行数逐项登记 | **BLOCKED**：目标机不可达，无法登记 Linux 侧 learner/精度/并行数，也未做 Mac→Linux 等价核对。可登记的只有 Mac 侧：mlx 0.32.2 / torch 2.9.1 / numpy 2.5.3 / mujoco 3.14.0 / kit 1.31.2 / CLI 0.3.87 / `--learner mlx` | **BLOCKED** |
| G07 | TS+比较+确认带权限 | TS 100–115 / 比较带 / 确认带 2002–2385 封存 | TS 选带 = 配置内 `TS_EVAL seeds="100-115"`；比较带 8–39（与 dev 32–63 重叠 8 颗、属既有比较带，非确认）；确认带 2002–2385 全仓无读取命中（仅声明为封存），P0 的 `analyze.py` 内置「读确认带即抛错」的负向控制 | PASS |
| G08 | 判定器+五项合取未改 | `a2r_assembly_verdict.py` 逐条 | 工作树 `4cf9d70b576fb9667dd79a50df16ff521c973326fd4a068b2b11d2ea7c92f7e0`；五项判定点在源码中仍是 `ok_gain`（≥20 ms）、`ok_ci`（增益尺度下界 ≥ −20 ms）、`ok_dwell`、`ok_shift`（逐 seed 中位数改善）+ 全 rank 配对报告，PASS 条件为四项合取且 tail-only 触发 SHAPE ARTIFACT 警告；`tools/test_a2r_assembly_verdict.py` 7 项单测全过；另加了对不完整/异种子面板的 fail-closed 拒绝（收紧而非放宽） | PASS |
| G09 | 停止规则+checkpoint 选择冻结 | first_normal_budget_stop；禁 best-checkpoint 挑选；停训类型 ∈ {minutes, deadline} | 冻结调用式带 `--ts-select last`（覆盖配置默认 `TS_EVAL select="best"`，train.py:2324-2326 以 CLI 覆盖配置）⇒ 导出末次权重而非择优 checkpoint；learner 侧 `stopped_by="minutes"`（elapsed 达标）或 `"steps"`（步数达标），外层 `deadline` 为绝对预算路径；`sigterm`/`error` 均判 INVALID | PASS |
| G10 | 异常终止+日志+重试规则冻结 | SIGTERM 处置、日志落点、重试上限 | SIGTERM 处置已冻结（`stopped="sigterm"` ⇒ INVALID，从已有 checkpoint 导出但不作为有效剂量）；日志落点 `home/runs/<label>/train.log` + `train.pid` + `log.jsonl`/`ts_eval.jsonl`/`stats.json`；标签守卫实测存在（同名 label 仍在跑时 exit 2，train.py:264-269）⇒ 重发须换 label | PASS |

## 补充实测

- **warm start 路径实测可用**：配置 `WARM_MLP = "../submissions/r48_sprint_hinge_long/policy.mlp.json"` 经 `train.resolve()`（相对 kit 根）解析为 `duck-rl/submissions/r48_sprint_hinge_long/policy.mlp.json`，`resolve_warm_mlp()` 得 `mv_309871ec9f73` = 登记的 r48。先前一次 `moves.resolve_move` 失败是入口用错（该函数走 CLI move ref 解析），不是配置缺陷。
- **bank 与部署 program 不同**：bank 内 `program` 字段指向 `programs/sprint-a2-cloneC.json`（finish 节点无 `until` 守卫），而配置 `PROGRAM` 为 `programs/sprint-a2-deploy.json`（finish 带 `fallen→recover` 守卫）。bank 只提供 `states`（`load_bank` 只读 `["states"]`），故不改变训练分布；但两者不一致应在开训前登记，避免日后误读。
- **setsid 隔离探针**（Mac 上唯一的进程组生存证据）：`setsid nohup sh -c 'sleep 120…'` 的子进程 PGID=SID=自身（73817），与启动器 PGID（91116）不同 ⇒ 进程组信号不会命中该子树。它证明「脱离终端的进程组隔离」在本机成立，**不**等价于 systemd-run 的断连存活 + 发送者审计。

## 解锁条件（两个 BLOCKED 的最小补充验证）

1. **G05**：让 ghb-dell（或另一台 Linux 训练机）ssh 可达后，实测一次 systemd-run transient service：断开 SSH 后进程仍存活；同时查外层 supervisor/timeout/systemd 时限，并用 auditd/eBPF 记录 SIGTERM 发送者 PID。信号来源未查明前**不得**写「已根因修复」。若改在 Mac 上跑，须把 G05 的判据改写为 setsid 隔离 + 断连存活实测（本次探针只覆盖隔离，未覆盖断连），并重新冻结该判据——这属于改门，须重新审批。
2. **G06**：在目标机登记 learner 后端（MLX/CPU torch）、版本、精度（fp 位宽）、并行数、env 步数速率，并声明「环境变化 ≠ 原配置重跑」，任何不可等价项在收口标注。

两项都不通过 ⇒ P1 训练不得启动（P0 已确认 38 ms 归因无效，A2R 仍是当前唯一在册的终段训练臂，但剂量与准入门未过之前不投训练算力）。

## 复核

```sh
cd duck-rl
shasum -a 256 submissions/r48_sprint_hinge_long/policy.mlp.bin configs/sprint/dg1_a2r_hinge.py \
  configs/sprint/sn_chain_hinge.py home/banks/a2-finish-handoff.json tools/a2r_assembly_verdict.py
.venv/bin/python -m pytest tools/test_a2r_assembly_verdict.py -q
```

本目录 `MANIFEST.sha256` 覆盖本记录与准入证据 JSON。
