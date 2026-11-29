# K25 Windows 上 duck-rl 训练通路打通 + 零训练旋钮扫描拿到 Saucer 升名次

**日期**：2026-11-28（Windows 机器，`C:\Users\ghb\projects\duckbench-rir`）

## 1. 训练通路：kit 在 Windows 上跑通（此前只在 macOS 上验证过）

`duck-rl/train.py` 在 Windows 上有 4 处 POSIX-only 调用，逐个补齐后训练→导出→提交全链路可用：

| 位置 | 问题 | 修法 |
|---|---|---|
| `duck_rl/budget.py` `_pid_alive` | `os.kill(pid, 0)` 在 Windows 上对**任何** pid 都抛 `OSError(87)` | `os.name == "nt"` 时走 `OpenProcess`+`GetExitCodeProcess` |
| `train.py` `main()` | `os.nice(a.nice)` 不存在 | 有则用，无则打印"skipped (not available on nt)" |
| `train.py` `TSEval.eval_cmd` | 命令行前缀 `nice -n N`（POSIX 二进制） | Windows 下不拼这个前缀 |
| `lab/learn.py` | `os.getloadavg()` 不存在 | 有则取，无则 `loadavg1=None` |

**补丁留档**：`duck-rl/patches/windows-portability.patch`（仓库相对路径，`git apply --reverse --check` 验证过与工作树一致）。
kit 自己的逐 run 记录在 `duck-rl/home/runs/<label>/kit_diff.patch`，但 `duck-rl/home/` 被 gitignore——
所以另存一份进仓库，否则一次 checkout 就把移植打回原形、训练会以看不懂的报错挂掉。

依赖（`uv sync` 因 lockfile 只声明 darwin-arm64/linux 而失败，改为 `uv pip install` 直装）：
mujoco 3.14.0 / numpy 2.5.3 / numba 0.67.0 / torch 2.9.1+cpu / rsl-rl-lib 5.5.1 / tensordict 0.14.2 /
onnx 1.23.0 / onnxruntime 1.30.0。

**实测**：3 min 冒烟训练（Sprint baseline，hurdles-fast-walker@1 warm start）→ 5.68 s → 5.01 s，
导出 `policy.mlp.json (+ .bin)`，onnxruntime 复算 max|diff| 9.54e-07（容差 3.6e-04 通过），
产物 `duck-rl/submissions/omp_smoke/` 结构完整，可直接 submit。

**本机吞吐（按赛事分别实测，勿用别的事件外推）**：

| 赛事 | Mac 稳态 | 本机稳态 | 倍数 | 依据 |
|---|---|---|---|---|
| sprint | 30–35k sps | 3.7–4.5k sps | **~7.3×** | `r20/r20_sprintf.out` vs 本机冒烟 run |
| steps | ~26k sps（0.33 s/迭代） | **~4.5k sps（1.83 s/迭代）** | **~5.5×** | `r14/artifacts/train_s2b.out` vs 本机 `omp_cal`（6 min 校准 run） |

**教训 1：倍数必须按该赛事自己的日志算。**
第一次我拿 sprint 的 7.3× 去外推 steps 的链，把 30 Mac-min 估成 220 Win-min；
按实测的 5.5×，真值只有 ~166 Win-min——**高估了一倍**。
（此前 K25 里写的"steps 18.4×"同样作废：那是 1.4k sps 的单点采样，
而且那次采样时机器上还有别的任务在跑——**被自己污染的采样**。）

**教训 2：采样点必须干净，且要以"每迭代多少秒"为准，而不是瞬时 sps。**
本机 steps 的瞬时 sps 在 1.4k–4.7k 之间抖（单个采样点毫无意义）；
稳定的是**每迭代秒数**：干净机器上 1.83–1.86 s/迭代（Mac 是 0.33 s/迭代）。
kit 自己会打印 `WARNING: N steps/s with M workers (X per worker ...)`——
上一轮那条 `2324 steps/s (290 per worker)` 就是机器有并发负载的证据。
**先跑一个 6 min 的校准 run，再据此给每段分配墙钟**，不要用上一次运行的残留数字。

预算账本按**墙钟分钟**计费，所以 Mac 1 min 的训练在本机要 7.3 min(sprint)或 5.5 min(steps)。
链的总时长要按 init 链逐段数（见 §7 的"链的长度要数 init 链"）。

## 2. 零训练旋钮扫描：Saucer 从 #4 升到 #3

Saucer 的 entry 用的是**公开库 move** `saucer-spinner@1` + 我们自己的 program，所以 program 的命令旋钮可以
完全本地扫描（无需权重、无需训练）。扫描 `vy × wz`（8–39 seeds，32 seeds best-half）：

| vy \ wz | 0.03 | 0.04 | 0.05 | 0.06 | 0.07 |
|---|---|---|---|---|---|
| **-0.04** | **55.946** | 55.806 | 55.721 | 55.709 | 55.682 |
| -0.03 | 55.697 | 55.643 | 55.623（原提交值） | 55.576 | 55.380 |
| -0.02 | 55.035 | 55.017 | 55.021 | 55.034 | 54.790 |
| -0.05 | 54.441 | 54.761 | 54.390 | 54.248 | 54.202 |
| -0.01 | 53.856 | 53.924 | 53.941 | 53.782 | 53.833 |

**三集一致**（防"扫 32 seeds 过拟合"）：

| 配置 | 8–39 | 40–71（fresh） | 0–7 |
|---|---|---|---|
| 原提交 vy -0.03 / wz 0.05 | 55.623 | 55.394 | 55.459 |
| **新 vy -0.04 / wz 0.03** | **55.946** | **55.817** | **55.706** |

**提交**：`uc7jcpq9fdlx`，隐藏 24 → **55.699 rpm**，提交当时榜 **#3**（原 #4 / 55.445，第 3 名 scrooge 55.685 被超过）。
> 名次口径见 §6：收尾时榜已变为 #4 / 6（@shpq 57.82、@quacker-yyc 59.33 在前面），**成绩 55.699 rpm 不变**。

**结论**：公开库 move + 自有 program 的组合，**命令旋钮本身是零训练的名次杠杆**——比任何训练都快、且可三集验证。
Saucer 的 `vy -0.03`（库 move 的训练点）不是最优，最优在 `vy -0.04`。

**失效条件**：库 move 换版、或程序结构改变（旋钮不再是同一量纲）时需重扫。

## 3. 同样扫描在 Turntable / Wheel 上无效（记录以免重复）

- **Turntable**：`roll` 节点是纯 `stand`，rpm 由进入 `roll` 的时刻决定。`roll` 起始时刻 9.2 s 是**尖峰最优**——
  8.8→0.138、9.0→0.043、9.4→3.377、9.6→4.097，基线 10.338。
  `backpedal` 的 vx/wz、`face` 的 wz、`out` 的时长也都不能改善（全部 ≤ 基线或崩溃）。
  结论：Turntable 的 program 已在局部最优，剩余差距只能靠训练（K14/K15 的 11.4 rpm 平台 < #2 的 12.72，无名次收益）。
- **Wheel**：库最优 move `wheel-uphill-runner-opus@1` + 我们的 program，head_pitch 0.3 时最好 5.281（8–39）/ 5.275（40–71），
  但仍**差于我们已提交的私有策略 5.248**；私有权重不可从服务端取回（`/api/attempts/<id>/model` 未发布）。
  结论：Wheel 零训练无收益。

## 4. 服务端接口事实（供后续复用）

- 登录：`duckbench login --start` 打印一次性链接 → 用户在浏览器里用 Google 登录 → `duckbench login --finish`。
  凭据存 `~/.duckbench-player/credentials.json`。
- 榜：`GET /api/challenges/<id>/board` → `{entries:[{rank,handle,result,attempt_id,...}]}`。
  **duel 赛事（sumo/cliff/...）的 board entries 恒为空**——它们的成绩是**rating**，见
  `GET /api/players/<handle>` 的 `duels[].current.rating`。
- attempt 详情：`GET /api/attempts/<id>` → 含 `program`（我们的 duckscript 原文）、`moves`、`trained`。
  这条能**取回我们已提交 entry 的 program**，用于本地复现与旋钮扫描。
- 已发布权重：`GET /api/attempts/<id>/model`；未 `--publish-weights` 的（含我们自己的、
  以及所有冠军的）都返回 "published model not found"。
- 每日额度：提交 duels 时返回 `remaining_today: 24`（duel 新 entry 每日 24；ranked 每日 19）。
- `duckbench submit` 对**同一份 duckscript** 拒绝重复提交（`already_entered`）——要改内容才能再交。

## 5. 六个此前从未进入的赛事已全部参赛

账号 @topprism 本轮之前已有 **6 个 ranked 赛事的 entry**（steps `v1bp96ckz5uw`、hurdles `h8fglh80dclq`、
sprint `g9zdgr5oxnii`、wheel `j923hn213ltn`、turntable `nqqib4hc6e0a`、saucer `o09uksoaf0ws`），
**0 个 duel**。本轮用 kit 官方 start 程序（各自库内最优 move）进入全部 6 个 duel：

| 赛事 | entry | 本地/开局证据 | rating |
|---|---|---|---|
| cliff | `x6h24fbr1nwp` | `cliff-climber@1`，64/64 完赛 2.873 s | **1583** |
| wobbly-raft | `wny491ansql4` | `raft-holder@1`，0.766 分/轮（次优 0.711） | **1408** |
| sumo | `ts14q5a5vl9g` | `base-crouch@2`，0.828 分/轮（次优 0.578） | **1305** |
| egg-run | `kmo043ekkpdo` | 官方 example program | 1123 |
| seesaw-race | `g2ijlly6japv` | 官方 example program | 967 |
| mamas-brood | `kxzr0o36ldca` | 官方 example program | 705 |

sumo 的开局 placement 赛 **4½–1½ 胜 Arena medium**。
move 选择均有本地 probe 证据（32 seeds × 2 sides），非盲选。

## 6. 当前的榜位（2026-11-28，实测于收尾时从 duckbench.app 页面读出）

| 赛事 | 名次 | 成绩 | 备注 |
|---|---|---|---|
| steps v4 | **#1**（of 5） | 5.70 s | **记录保持者**（页面原文："record 5.70 s by @topprism"） |
| saucer v1 | **#4**（of 6） | 55.70 rpm | 本轮 +0.254 提升；**提交时是 #3，之后被新选手挤到 #4**（见下） |
| wheel v2 | #4（of 4） | 5.25 s | 零训练无收益（§3） |
| sprint v6 | #5（of 11） | 2.40 s | 链在预算内到不了 #4 所需的 <2.302（§7） |
| hurdles v4 | #1（of 3） | 2.03 s | **赛事已下线**（页面 404），名次为历史快照 |
| turntable v1 | #3（of 3） | 10.27 rpm | **赛事已下线**（页面 404），名次为历史快照 |

> **Saucer 名次的口径**（容易被误读，特此写清）：
> 提交 `uc7jcpq9fdlx` 的**当时**服务端判定为 **#3**（55.699 > scrooge 的 55.685），
> 本仓 §2 记的就是这个数字。但榜是活的：收尾时重新读页面，`@shpq`（57.82）与 `@quacker-yyc`（59.33，
> 新纪录）已在前面，**我们现在是 #4 / 6**。
> 所以"名次提升"只在提交那一刻成立；**稳态结论用成绩（55.699 rpm）而不是名次**。

> **12 个赛事入口 vs 平台当前的 10 个**：我们共有 12 个赛事的 entry
> （ranked 6：steps / hurdles / saucer / turntable / wheel / sprint；duel 6）。
> 但平台 `/api/challenges` 现在只列 **10** 个——**`hurdles` 与 `turntable` 已下线**：
> 它们的页面 404（"This page doesn't exist"），只在 API 里还留着元数据（`/api/challenges/hurdles` 仍 200）。
> 它们的成绩与名次（#1 / #3）仍显示在 profile 页"YOUR ATTEMPTS"里，但**已不在可参赛、可刷榜的赛事列表中**。
> 因此"record 保持者"这个说法对这两项**已过时**：Hurdles 2.03 s 曾是我们的记录，
> 但既然赛事下线，它不再是可被打破/保持的榜单记录。**当前可参赛的 10 个赛事里，
> 我们的名次是 steps #1、saucer #4/6、wheel #4/4、sprint #5/11 + 6 个 duel 的 rating。**

## 7. 两条训练链的预算算术（sprint 仍不做；steps 的在 §8b 重跑）

**Sprint**（倍数 7.3×）：我们已提交的 2.404 来自 `r20_sprintf80`，它是这条链的**第 4 段**，
完整链路（init 关系见 `r20/sprintf*.out` 的 `WARM_MLP`/`--init` 行）：

| 段 | Mac-min | 本地 8–71 | 说明 |
|---|---|---|---|
| `r13_o2_40min` | 40 | 3.00 | 起点（`base-run-forward@2` warm start） |
| `r20_sprintf20` | 20.4 | 2.59 | K19 奖励修正（fwd clip 1.0→2.5，`w_prog` 1.0→2.0） |
| `r20_sprintf50` | 30.3 | 2.46 | 续训 |
| `r20_sprintf80` | 30.3 | **2.41** | 续训 → 提交 2.404 |

合计 **121 Mac-min × 7.3 = 883 Win-min**，远超剩余的 518.6 min。
即使只跑到 K19 段（2.59 s）也要 441 Win-min，而 2.59 离 #4 所需的 < 2.3022 还差得远。
按 K12（单节点天花板 ≈3.0）与 K22（提 LR 会发散），预算内无法产生名次收益 → 不做。

**本机确实起过一条 sprint 腿**（不是"从未复现"）：`omp_sp_a` 用的是与 `r13_o2_40min` **完全相同的配方**
（`base-run-forward@2` warm start + raw host `vx 0.7` + **seed 611**，见 `.work/sp_a.log` 的 kit 头行），
45 min 预算开了 30 s 就被杀掉（ledger `omp_sp_a` = 30.4 s，`end=last heartbeat`）——
杀它的原因就是本节的算术：一旦发现倍数算错，继续烧的每一分钟都是白花。
注意 ledger 里 `r20_sprintf20/50/80`、`r21_*`、`r23_cap*` 那些条目**是 Mac 的 run**
（`.out` 里 `device M1 Max MacBook Pro` + `/Users/guohongbin/...` 路径可证），
日期落在 2026-11-28 只是因为那是 Mac 当时的本地日期，不是本机的腿。

> 记账更正：本节早先写的是"520 Win-min / 40+30 Mac-min"，那是**漏算**了 `sprintf50` 和 `sprintf80`
> 两段（把第 4 段当成了第 2 段）。结论方向不变（都装不下），但数字应当是 883 Win-min。

**Steps**（倍数 **5.5×**，§1 的实测）：提交的 5.70 来自 `r14_s2b`，它是这条链的**第 3 段**，
完整链路（init 关系见 `r14/artifacts/train_s*.out`）：

| 段 | Mac-min | 本地 8–71 | 说明 |
|---|---|---|---|
| `e21_t0_s202` | 5.19 | 6.60 | 从库里的 `steps-starter@1` 起训 5 min（head 0.6） |
| `r14_s2` | 5.34 | 6.372 | 5-min 微调，program 换 head 0.72 |
| `r14_s2b` | 20.31 | **5.71** | 20-min 续训 → 提交 5.70 |

**本节早先的结论是错的，现已作废**：当时按被污染的 18.4× 估成 567 Win-min，得出"装不进预算 → 不做"。
按 §1 的实测 5.5×，整条链只要 ~170 Win-min，**装得下**。
用户批准把 `limit_minutes` 提到 1717 后，链条已在本机跑起来（见 [K26](K26-steps-chain-rebuilt-on-windows.md)）：
t0 = **6.747**（Mac 6.60）、s2 = **6.529**（Mac 6.372）——**复现成功**，
并继续跑向仓库里从未试过的 s2c（在 5.71 之上再续训）。

> 记账更正：本节早先写的是"30 Mac-min = 552 Win-min"（标称时长）与"18.4× → 567 Win-min"（污染采样），
> 两者都作废；正确值是 ledger 实测 30.8 Mac-min 与实测 5.5× → ~170 Win-min。
> **结论方向从"不做"翻转成"做"，这就是"采样点被自己污染"会怎样改变决策。**

**结论（分赛事）**：**sprint 仍不做**——按 7.3× 需 883 Win-min，且终点 2.40–2.41 与已提交的 2.404 打平，
而 #4 需要 < 2.3022，预算内没有名次收益。**steps 已在做**（K26）。

> 写预算算术的纪律：**链的长度要数 init 链，不能数"段落叙述"**。
> 本节我曾三次报错——sprint 少算两段（520 vs 883）、steps 用标称时长而非 ledger 实测（552 vs 567）、
> steps 的步速倍数用了被自己污染的单点采样（567 vs ~170），前两次只是数字错，第三次**把结论也做反了**。
> 正确做法：读 `r20/sprintf*.out` / `r14/artifacts/train_s*.out` 里的 `WARM_MLP` 与 `--init` 行，
> 把 init 链的每一段连成一条线；每段时长取 ledger 实测；倍数取**干净机器上实测的每迭代秒数**。

**本次会话的账本支出**（`duck-rl/budget-ledger.jsonl`，标签前缀 `omp_`）：
`omp_smoke` ×3 = 4.4 min（Windows 通路冒烟）、`omp_tt` = 1.7 min（turntable，被杀）、
`omp_sp_a` = 0.5 min（sprint stage A，被杀）、`omp_st_t0` = 6.2 min（steps t0，被杀）。
合计约 **12.8 min**；预算从 768.6 → 781.4 / 1300，**余 518.6 min**。
注意：被 `Stop-Process -Force` 强杀的 run 走不到 exit handler，**账本不会自动落盘**
（`omp_st_t0` 实测如此，训练了 374 s 却查无此条）——已手工补记，并把"强杀后核对账本"列入流程纪律。

## 8. 预算决策记录（已提：1300 → 1717，链已在跑）

- **怎么提**：`budget.json` 的 `limit_minutes` 是**累计上限**，不是"再给我多少分钟"——
  要装下后续训练，必须把它提到**累计值**。
  本轮实测（steps 每迭代 1.83 s）后，真正需要的机时是：

  | 方案 | 需新增机时 | `limit_minutes` 累计至少要提到 |
  |---|---|---|
  | 只跑 Steps 链（到 5.71，打平） | ~170 | 781.4 + 170 = **951** |
  | Steps 链 + S2c 收益续训段（唯一有增益的路线） | ~300 | 781.4 + 300 = **1081** |

  用户批准了 **1717**——当时我按被污染的 18.4× 估成了 935 min，所以给得比实际需要宽裕。
  **实际用不到那么多**：链跑完预计只用掉约 300 min，**余下 ~500 min 完整保留**给用户，
  不擅自花掉（s2c 的长度按"再续 20 Mac-min 等效"定，不按剩余预算定）。
- **改配方**：找一个在**本机**就能跑的更省步数的路线（例如从更小的网络/更短的 episode 起步，
  或直接对 `steps-starter@1` 做长续训而不是重建三段链）——这是研究方向，需先定实验再烧预算。
- **换机器**：在 Mac 上跑链、把权重拿回来提交（但提交仍需服务器端策略文件）。

## 8b. Steps 链的本机重跑（2026-11-28，见 `.work/CHAIN_RUN.md`）

用户批准把 `limit_minutes` 提到 **1717** 后，按 K03/r14 的配方在**本机**重建了 Steps 链：
t0(1091 iters) → s2(971) → s2b(3631) → **s2c(3631，仓库里从未跑过的续训)**。

- 两段 config 的 `REWARD_PARAMS` 与 Mac 逐字相同，只有 program 的 head_pitch 不同（0.6 → 0.72）；
  WARM_MLP 是同一个库 move `mv_e1c851c81055`；batch 8×16 与 Mac 一致。
- 每段跑完用**与 Mac 相同**的门禁命令本地打分（`duckbench simulate steps ... --seeds 8-71`，
  best-half 口径）；门禁通路已用未经训练的库权重先验证过（9.828 s vs 仓库记录的 9.81 s）。
- 停止条件：该段不比上一段好就停链；离 Mac 的记录值 > 0.4 s 则标注并继续。
- 墙钟按**当场实测**的 1.83 s/迭代分配（不是此前被污染的 18.4×），整条链约 300 min。
- 进度逐段落盘在 `.work/chain_progress.json`，可断点续跑。

**结果（2026-11-29 收尾，详见 [K26](K26-steps-chain-rebuilt-on-windows.md) §5/§5g）**：

| 段 | 本机 8–71 | Mac 记录 | 迭代 |
|---|---|---|---|
| t0 | 6.747 | 6.60 | 1312 |
| s2 | 6.529 | 6.372 | 1240 |
| s2b | 5.867 | 5.71 | 4830 |
| **s2c** | **5.257**（盲测池 5.258） | 未跑过 | **10520** |

- 提交 attempt **`po1f7ho7z8i4`**：隐藏集 **5.234 s**，**Steps 榜 #1**（第二名 5.393；我们旧记录 5.70）。
- 本地盲测 5.258 → 隐藏 5.234，**外推误差 0.024 s**。
- 预算实际用 **1631.8 / 1717 min**。
- 结论：**"过了 5.71 之后就没收益"是假假设**——续训段又多降 0.61 s，且当时曲线仍在下降。
- 本项目随后从 `C:` 搬到 `D:`（C: 只剩 31 GB，D: 有 931 GB）。

## 9. 顺带记录：Windows 训练的七条流程纪律

> 这些纪律已经**下沉成机制**（不再只靠记）：运行时资源锁 hook
> （`~/.omp/agent/extensions/resource-guard.ts`）、算力契约校验器
> （`scripts/rl/validate_budget.py` + `run_manifest.json`）、诚实性 TTSR 规则
> （`~/.omp/agent/rules/enforce-budget-contract.md`），
> 流程与脚手架打包成 skill `~/.omp/agent/skills/long-horizon-resource-gate/`。
> 细节与验收见 [K26](K26-steps-chain-rebuilt-on-windows.md) §6。

1. **倍数按赛事算**，别外推（§1 的教训）。
2. **别并发**（本轮最贵的一条，且我反复违反）：训练期间跑 sweep/sim/eval 会直接抢走 env worker 的 CPU，
   让"每迭代秒数"失真——**实测本机 steps 训练的区间速率：干净时 2.2–2.9 s/iter，
   我一跑批量 eval 就跳到 4.0 → 5.1 → 7.7 → 10.3 → 15.1 s/iter**。
   这不只是"测量不准"：墙钟在走、迭代数在掉，段就会欠训（本轮 s2b 第一次只拿到 2960/3631 迭代）。
   **长跑证据（重要）**：本机连续满载 **9.4 小时**，稳态速率**没有随时间衰减**
   （s2b#2 平均 2.67 s/iter、s2c 平均 2.27 s/iter，后者更快）——
   **所以"机器越跑越慢"的主导项是 agent 自己的并发操作，不是散热**。
   **做法**：训练期间只做**读文件**这类零 CPU 的事；任何 sim/eval/du/powershell 查询都推到段之间做；
   机制层面已由运行时资源锁 hook 兜住（K26 §6.1）。
3. **长任务用独立进程**（`Start-Process` / `nohup`），不要挂在会被超时杀掉的 bg 作业里——
   训练主循环跑几分钟到几十分钟，bg 作业的 300–1200 s 死线会在最贵的时刻把它腰斩，
   而预算已按墙钟扣掉。
4. **强杀后核对账本**：进程被 `Stop-Process -Force` 杀掉时走不到 exit handler，
   预算条目不落盘（实测 `omp_st_t0` 训练 374 s 却查无此条）。每次中止训练后核对
   `budget-ledger.jsonl`，缺的条目手工补上，否则账本会系统性低估真实消耗。
5. **长训练前必须关掉睡眠**（本轮最险的一次）：Windows 的睡眠计时只看**输入空闲**，
   不看 CPU 占用——机器满载训练时，只要没人碰键盘鼠标，照样进待机。
   本机原值是 `standby-timeout-ac` **1200 秒（20 分钟）** 与 `hibernate-timeout-ac` 1860 秒（31 分钟），
   而 t0 一段就要跑 40 分钟：**睡眠会冻结进程但墙钟照走**，醒来时该段的 minutes 已经爆掉，
   链会带着一份没训完的 ckpt 继续往下跑——预算烧完了，配方也偏了。
   跑长训练前：`powercfg /change standby-timeout-ac 0`（笔记本再加 `-dc 0`），
   跑完按 `.work/power_original.txt` 里的原值恢复。
   ⚠️ **单位坑**：`powercfg /change` 的参数是**分钟**，而 `powercfg /q` 打印的是**秒**。
   本机原值 1200 秒 = 20 分钟，所以恢复要写 `powercfg /change standby-timeout-ac 20`；
   若照抄查询到的 1200，就会把睡眠设成 **20 小时**——比"永不睡眠"还糟。
   （本轮就踩过一次：初版恢复脚本写的是 1200，已改。）
6. **分配墙钟要用"地板速率（P90）× 1.05"，不是冷机校准值**（Gemini 裁决）：
   6 min 校准 run 量到的是**冷机速率**（本轮 1.83 s/迭代）；而实际运行里的稳态是 2.3–2.9 s/iter，
   有并发干扰时会飙到 4.5–15 s/iter。按冷机值分配 → 长训必然欠训
   （本轮 s2b 因此只拿到 2960/3631 迭代）。**要按 P90 地板速率分配，并给每段设墙钟下限。**
   ⚠️ **但别把"热墙"当成掉速的原因**（长跑数据已证伪，见第 2 条）：
   本机连续满载 9.4 小时稳态速率**没有衰减**，主导项是 agent 自己的并发操作。
   本轮在这条上错了**三次**，要分开记：
   ① **倍数用被污染的单点采样**（1.4k sps，且采样时机器上有别的任务）→ 18.4×，把 5.5 小时的链估成 15 小时；
   ② **忽略了"冷机速率 ≠ 运行速率"**（1.83 vs 2.3–4.5）；
   ③ **速率取错了日志位置**（取最后两行，而那两行在导出与最后一次 TS eval 之后，测出虚高的 3.8）。
   正确做法：**中段各间隔速率的 P90**（地板）× 1.05，并给每段设墙钟下限；机制见 K26 §6.2。
7. **这台机器上 `nohup` 出去的是 WSL2，不是 MSYS bash**：`C:/...` 与 `/c/...` 都不解析，
   Windows 盘在 **`/mnt/c/`**。所以任何"后台脚本 + Windows 绝对路径"的组合都会**静默失败**
   （本轮三个 watcher 与电源恢复脚本各栽一次：先是 `/c/`、再是 `powershell`、再是 `python`，
   最后一次是 `C:/Windows/System32/powercfg.exe`——每一次都是"在工具 shell 里单测通过、
   一放进 nohup 就 not found"）。
   **做法**：① 路径解析写成回退链（`command -v` → `/mnt/c/...` → 相对路径）；
   ② 脚本**启动时立刻自检**（把"能不能执行"变成一开始就可见，而不是两小时后的静默失败）；
   ③ 成功回执必须**读回校验**，不能只打一行 "restored"。
