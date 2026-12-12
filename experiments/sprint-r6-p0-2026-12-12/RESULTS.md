# Sprint R6 P0 · 2026-12-12 · 仅零训练诊断

**撤回 K74 §1b 的 38 ms 切换归因：历史对照权重不相同（INVALID_CONTROL）。** 冻结版 v4 的数值分支为 `REPRODUCTION_FAILED`，原因是原始比较失效，而非发现随机不稳定。Z0-4 未执行，无候选、未验收 G-Z0-3，P3 仍 HOLD。未开 P1/P2、未提交、未读 2002–2385。

## 冻结与实测

- `freeze/MANIFEST.sha256` 覆盖本地方案 §7 的 16 项、决策、逐带登记、程序集、输入及 CLI 清单；本目录 `MANIFEST.sha256` 覆盖全部 P0 产物（含该内层摘要）。macOS arm64，Node v22.23.1，官方 CLI 0.3.87，Sprint v6。`preflight.txt` 记录 Z0-PRE；首轮检查把 1.70 与程序里的 1.7 作字符串比较而误报，改为格式化比较后通过，冻结输入未改。20 分钟上限内完成：06:45:47 起，06:48:25 前跑完正式 4 次模拟；后续 6 次为异常诊断。全程零训练。

## 一、冻结主比较（同 pin、同 program、同时点）

逐颗 `timeline` 均为 0 run → 1.8 finish；比较 `milestones.finish_t` 未舍入值。首带要求 +28 至 +48 ms，实测 0；第二带要求 ≥20 ms，实测 0，不能宣称泛化。1264 曾用于 r48 接受性探针，非盲测。

| 种子带（每臂 n=32） | B=C 最快半数均值 s | 全均值 | 中位 | p90 | p95 | 最大 | DNF | C−B ms，配对 95% CI |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 32–63 | 2.230599 | 2.246333 | 2.245699 | 2.271435 | 2.280939 | 2.287775 | 0 | 0 [0,0] |
| 1264–1295 | 2.232553 | 2.246399 | 2.243656 | 2.263119 | 2.284528 | 2.312418 | 0 | 0 [0,0] |

两臂逐种子记录完全一致（32/32 相同）。区间为同种子配对 bootstrap 10,000 次、每次分别重排取最快 16 个。零宽只描述所测样本，不证明任意策略或时点都无代价。`results.json` 含全精度逐对数据与各臂完整分布。

## 二、异常诊断：38 ms 的真实来源

`diagnostic/receipts.jsonl` 摘自 `duck-rl/fleet/fleet-ledger.jsonl`，按完整 SHA-256 关联 `freeze/R5-B.json`（10:12:43）与 `diagnostic/legacy-C.json`（10:27:07）。历史 B 执行 DG-11R `mv_1eb43cdeffba`，历史 C 的 `moves` 字段回报两个节点都是 r48 `mv_309871ec9f73`。**两臂权重不同，不是同一权重拆条目。**

原决策日志指向的 `F_dg11r_sc60.json` 是 8–39、drive=r48/finish=DG-11R 的伪证器面板（2.270 s），不能证明该 C 读数；已取回的 C 策略声明文件与执行回执互相矛盾（声明 dg11r_sc60，回执 pin 为 r48），错配发生在传输、加载还是文件后改的哪一个环节仍未定。

三条独立路线闭合：

| 检验 | 输入 | C−B | 换权重 |
|---|---|---:|---:|
| 申报输入重放 `replay-as-declared-{B,C}.json` | 取回的 C 策略原样（两条目同绑 dg11r_sc60） | **0.0 ms**（两臂均 2.231 s，逐颗一致） | — |
| 冻结 pin 锁定重放（`check-DG11R-*`） | 原 BACK 图，DG-11R，32–63 与 1264–1295 | **0.0 ms** | r48 同图亦 0.0 ms |
| 历史回执 `legacy` | B=DG-11R 2.230599 / C=r48 2.269371 | —（不可比） | **+38.7725 ms** |

只换权重的差值（DG-11R → r48，同为拆分条目）= **+38.773 ms**，与历史 +38.7725 ms 吻合。⇒ 38 ms 是权重差。冻结主图沿用了 DG-11R 的 `recover→run`，取回的历史源程序是 `recover→BACK`；两者结论一致（BACK 图同权重拆分仍为 0 ms）。未做阈值搜索，不可把这 38 ms 当成可追回的冲冠收益。

## 三、实例语义与边界

- S1、S2 ESTABLISHED（限定此 CLI）：接受共享声明，回报正确的 `moves`，全部实跑种子都有节点切换记录；权重阳性对照改变成绩，排除「策略被完全忽略」的解释。
- S3、S4 NOT_ESTABLISHED：未记录运行时对象标识、内部状态或逐 tick 动作。冻结 CLI `chunk-A3CEHNGJ.js:1359–1376` 按绑定分派 runner，`:1325–1343` 有缓存；`:936–939` 节点入口可触发 reset，而该回调只在循环记忆存在时挂上（`:1364–1365`），DG-11R 的 `policy.mlp.json` 不含 memory/camera。不能从两条声明推断两个独立有状态实例，也不能用同分证明状态连续。追踪器 NOT_READY，未用 Python 单节点回放替代。
- 首四次 `simulate` 提示借用本机登录、原始 JSON 标 `on_site=pending`，未核实最终同步；这不是榜单提交。后续六次诊断在隔离 `HOME` + `DUCKBENCH_HOME` 下运行，返回 `on_site=no`。
- 账本表示：原 `OBS:sprint:phase-switch-policy-instance-cost` 保留原文并标 `superseded_by`/`correction`，新增 `CEX:sprint:phase-switch-instance-cost-is-weight` 以 `REFUTES` 反证；原先由该 OBS 发出的 `REVISES → OBS:sprint:finish-phase-handoff-free-same-weight` 边已移除，§1「同实例交接免费」恢复为原始记录。

## 四、复核

在本目录执行：

```sh
(cd freeze && shasum -a 256 -c MANIFEST.sha256) && shasum -a 256 -c MANIFEST.sha256
../../duck-rl/.venv/bin/python analyze.py | cmp - results.json            # 复算一致
../../duck-rl/.venv/bin/python analyze.py --selftest                      # 四个负向控制
```

负向控制覆盖错 pin、错种子带、错臂标签，以及把确认带种子混入带定义时的封锁路径，全部按预期拒绝。`freeze/inputs.sha256` 相对 `duck-rl/`，`freeze/cli.sha256` 相对 kit 所指 CLI 的 `dist/`。复算只需本目录文件，不需网络或新模拟。重跑模拟须用隔离 `HOME` 与 `DUCKBENCH_HOME`、kit 指定的 Node 与 `main.js`，参数 `simulate sprint <策略路径> --seeds <带> --json`；不得覆盖冻结件或原始回执。
