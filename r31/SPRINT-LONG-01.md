# Sprint-LONG-01 预注册协议（2026-11-29，r31/）

依据：GPT 第 10 轮裁决（R10 CONDITIONAL PASS，唯一训练任务 Sprint-LONG-01），及另一条线的 Steps 链 SOP（K25/K26）。

## 0. 研究问题（唯一）

> 在已观察到有效改善的 adaptive LR 机制下（DESIRED_KL=0.01），给予成熟 Sprint 策略此前未获得的**充分续训时间**，能否继续突破其经验性性能平台？

**不改**：结构、reward、std、batch、GAE、clip、DKL 数值。**只加长续训。**

## 1. 门禁关闭记录

| 门禁 | 证据 | 结论 |
|---|---|---|
| G01 checkpoint/optimizer 恢复语义 | kit 日志：`--resume <ckpt>` 仅在存在同名 `opt-<steps>.pt` 时恢复 Adam；否则 "Adam starts fresh; no critic in it: the critic warm-up runs"。r28_P1 中唯一带配对的是 `ckpt-28033024.pt` + `opt-28033024.pt` | **CLOSED**：续训起点固定为 `home/runs/r28_P1/ckpt-28033024.pt`；`ckpt.pt`（非最新）禁用 |
| G02 种子池隔离与历史使用审计 | 8–39、8–71、40–71 均已用作开发/评价 → 不能再称留出。CLI 实测支持任意 ≤64 seeds 的区间（128–191 可跑，结果 2.361/64-64）；`--seeds 256-383` 被拒（>64） | **CLOSED**：S=8–71（段间排序）；H=128–191（64 seeds，链末一次性留出；基准 P1′ 在 H 已测得 **2.361/64-64**）；F=256–319（64 seeds，提交前独立验证） |
| G03 kit 导出规则与候选数冻结 | kit 每个 checkpoint 做 TS eval 并导出 best-by-TS（`best 8 of 16`）；候选数由 `--ckpt-every` 控制 | **CLOSED**：每段 `--ckpt-every 1200000`（≈24 个内部候选，上限内）；进入 S 池排序的段级导出 = 1；进入 H 的候选 = 1；进入 F 的候选 = 1；官方提交 = 1 |
| G04 干净环境吞吐校准 | 空闲机器校准臂：it 138 / 69 s → **120 outer it/min**（≈34k steps/s） | **CLOSED**：段时长按 120 it/min × 目标迭代 × 1.20 余量计；**训练期间禁止并发任何 simulate/eval**（K25 §9：并发会污染 s/iter） |
| G05 评分脚本与 best-half 聚合冻结 | `duckbench simulate sprint <submission.json> --seeds <pool> --json`；取 `result` 字段（= best 16/32 的均值，官方同口径）；同时记录 `finished` 与 `worst_result` | **CLOSED** |
| G06 预算授权 | L0 已批上限 **3100 分钟**（此前已用 2061.4，上限 1717 → 已超 344） | **CLOSED** |

## 2. 链设计

- 起点：`r28_P1`（P1′：adaptive DKL 0.01，5 min，8-39 2.361 / 8-71 2.359 / H 2.361）
- 段长：**2,460 outer iteration**（GPT 建议 L1），按 120 it/min + 20% 余量 → **每段 --minutes 24**
- 段数：最多 3 段（累计 7,380 it ≈ 60 min 净训练）
- 每段配置：`configs/e4/capP1.py`（LR=1e-4, LR_FIXED=None, DESIRED_KL=0.01），256 envs（8×32），seed 921，`--ckpt-every 1200000`
- 续训链：段 N 的 `--resume` 指向段 N-1 **带 opt 配对的最后一个 checkpoint**（`ckpt-<steps>.pt`）
- 评价链：**每段结束后**（不在训练中）用段级 kit 导出 `policy.onnx` 在 **S 池 8–71** 打分

## 3. 预注册判据

- **推进**：段级导出在 S 池 best-half 比上一段**改善 ≥ 0.004 s**（64 seeds 噪声约 0.002；阈值属工程设计）
- **停止**：不满足推进条件 → 停链，并只允许形成结论"在 P1′ 起点、DKL 0.01、冻结结构、最多 +7,380 iteration 的预算下未检出实质收益"
- 里程碑（工程目标，非论文）：M1 ≤2.355 / M2 ≤2.340 / M3 ≤2.300 / M4 ≤2.170
- **禁止**：因单段结果好看而回 S 池重挑 checkpoint 再评 H/F；禁止在 H/F 上做选择

## 4. H / F 与提交

- H 池（128–191）：链末对**锁定候选**评一次，与基准 P1′（H=2.361）同种子配对比较。通过条件：完赛 100%；best-half 改善 ≥0.006 s；配对 bootstrap 95% CI 下界 > 0
- F 池（256–319）：同一候选（不再选择）再评一次，同类门禁，且不得劣于现有官方提交策略（官方 2.36）
- 官方：只提交 1 个锁定策略到隐藏 24 seeds；官方成绩独立登记
- 本地成绩不得直接外推官方成绩

## 5. 不成立声明（先写好，防止事后美化）

- 不得由本链推出"Sprint 的能力上限是 2.36"或"更长训练无效"；
- 不得把"分段治理"写成方法优势——若长链有效，只能说"在该预算下继续训练有收益"；分段是否优于等预算连续训练是**另一个未测问题**；
- 单一训练种子、单链 → 不得升级为通用训练方法。
