# Steps v4 链重跑记录（2026-11-28，Windows 本机）

## 为什么重跑

仓库里 `submissions/r13_o2_40min` 等中间权重的 `.mlp.bin` 被 gitignore，
所以 r14 那条打出 5.70 s 记录的链（`r14/STEPS.md`、kb/K03）在本机**没有权重可用**，
只能从库里的 `steps-starter@1` 重建。

## 配方（逐段核对过 Mac 的原始 run）

Mac 的原始链（`r5/artifacts/train_e21_t0_s202.out`、`r14/artifacts/train_s2.out`、`train_s2b.out` 的 kit 头行）：

| 段 | config | seed | init | Mac 迭代 | Mac 8–71 | 本机标签 |
|---|---|---|---|---|---|---|
| t0 | `configs/e21/t0.py`（head 0.6） | 202 | 库里的 `steps-starter@1` | 1091 | 6.60 | `omp_st_t0` |
| s2 | `configs/e4/steps072.py`（head 0.72） | 702 | t0 的 ckpt | 971 | 6.372 | `omp_st_s2` |
| s2b | `configs/e4/steps072.py` | 711 | s2 的 ckpt | 3631 | 5.71 | `omp_st_s2b` |
| s2c | `configs/e4/steps072.py` | 721 | s2b 的 ckpt | 3631 | （未跑过） | `omp_st_s2c` |

核对过的等价性：
- 两个 config 的 `REWARD_PARAMS` **逐字相同**（只有 `PROGRAM` 不同：head 0.6 vs 0.72）；
- `terms ['fall','finish','heading','lag','lateral','progress','smooth']` 与 Mac 一致；
- `episode 20.0 s`、`8x16 envs`（batch 128，与 Mac 的 8 性能核一致）、`nice 10` 一致；
- WARM_MLP 是同一个库 move `mv_e1c851c81055`（本机 cache 里已有）。

**s2c 是这次真正的新东西**：K03 记的是"20-min 续训是跃升点"，但**仓库里从未跑过 5.71 之后的续训**。
s2c 就是那个未试的杠杆（kb/K25 §7 也把它列为唯一有增益的路线）。

## 墙钟怎么分配的（本轮踩的坑）

一开始我按 **18.4×** 给链分配预算（说 steps 链要 567 Win-min）。**那个倍数是错的**：
它来自一个 1.4k sps 的单点采样，而且采样时机器上还有别的任务在跑——**被自己污染的采样**。
6 min 校准 run（`omp_cal`，干净机器）实测 **1.83 s/迭代**（Mac 是 0.33 s/迭代，即 **5.5×**），
于是整条链只要 ~300 min，不是 920 min。

**规则**（已写进 kb/K25 §9）：每段的分钟数用**当场实测的每迭代秒数**算，
外加 1.20 的余量（让机器慢 20% 也仍能跑够迭代数）。

## 门禁

每段跑完用本机 CLI 打分（**与 Mac 当时用的是同一条命令**）：

```
duckbench simulate steps duck-rl/submissions/<label>/submission.json --seeds 8-71 --json
```

报告 best-half（Mac 的 r14 门禁脚本 `r14/scripts/gate_eval.sh` 也是这个口径）。
**门禁通路已先验证过**：用库里未经训练的 `steps-starter@1` 在 8–39 上测得 9.828 s / 26 完赛，
与仓库记录的 9.81 s / 25 完赛（`configs/e21/t0.py` 的 docstring）一致。

> **坑（踩过一次）**：提交产物在 **`duck-rl/submissions/<label>/`**（program.json + policy.mlp.json +
> submission.json 三件套），**不在** `duck-rl/home/runs/<label>/`（那里只有 ckpt）。
> CLI 按 submission.json 的**同目录**找 program.json，指错目录会报
> "the strategy's program ... is missing"——而训练其实已经成功，链却因为门禁 rc=1 停了。
> 教训：**门禁命令的路径要单独验一次**，别想当然以为 run 目录就是 submission 目录。

停止条件：
- 该段不比上一段好（本地 8–71 没有改善）→ **停链**，配方的前提没了；
- 本地值离 Mac 的记录值 > 0.4 s → 标注但继续（本机是 CPU torch learner，Mac 是 MLX，
  同样的迭代数不必给出同样的策略）。

## 各段实测结果

| 段 | 本机本地 8–71 | Mac 记录 | 差 | 状态 |
|---|---|---|---|---|
| t0 | **6.747**（8–39 6.742 / 0–7 6.756，62/64 完赛） | 6.60 | +0.15 | ✓ 复现成功 |
| s2 | 进行中 | 6.372 | | |
| s2b | | 5.71 | | |
| s2c | | 未跑过 | | |

t0 用 1312 迭代（Mac 是 1091，多了 20%——这是 1.20 的余量带来的），
本机仍比 Mac 慢 0.15 s，属可接受范围（CPU torch learner vs MLX 的差别）。

## 可恢复

进度写在 `.work/chain_progress.json`（每段跑完落盘），含每段的本地成绩、
三组种子的门禁值、实测迭代数与每迭代秒数。已跑完且 ckpt 在的段会跳过，中断后可直接续跑。

## 收尾清单（跑完照着做，别凭记忆）

1. **门禁复核**：对最好的那段用 `duckbench simulate steps duck-rl/submissions/<label>/submission.json
   --seeds {8-71, 8-39, 0-7}` 各打一次，确认三集一致（仓库自己的教训：三集一致才能预测隐藏成绩，
   误差 <0.1 s）。
2. **提交判据（预注册，先定再看结果；已按 Gemini 裁决改过）**：
   - **授权（2026-11-29，用户）**："你自己提交"——达标即提交，**不再事前请示**；
     判据不变（预注册在先），提交后如实报告 attempt id 与新榜位。
   - 要破的记录是 **5.70 s**（attempt `v1bp96ckz5uw`，隐藏 24）。
   - **锚点是 Mac 的 s2b：本地 8–71 5.71 → 隐藏 5.70（偏移 −0.01）**；
     仓库 K05 给的一般界是"本地与隐藏误差 < 0.1 s"。
   - **原判据（三集都要 ≤5.70/5.68）逻辑上有问题，Gemini 判定为"过严且不自洽"**：
     实测各集难度本来就不同（8-39 比 8-71 **难 +0.027 s**、0-7 比 8-71 **易 −0.101 s** 且只有 8 个样本），
     却对最难和最易的集要求同一个绝对阈值——最易的 0-7 会被 8 个样本的长尾拖死。
   - **改为两池隔离**（`.work/batch_eval.py` 实现）：
     | 池 | 种子数 | 用途 | 阈值 |
     |---|---|---|---|
     | 选择池 8–71 | 64 | **只在这里排序**，从候选 ckpt 里挑 Top-3 | **≤ 5.69** |
     | 留出池 8–39 | 32 | **全程不参与排序**，盲测 | **≤ 5.71** |
     | 0–7 | 8 | 只报告，**不设阈值**（样本太少） | — |
   - 之所以要隔离：kit 导出的是"best-by-TS"（在 seeds 100-115 上选），我若再在 8-71 上从多个候选里挑，
     8-71 就不再是留出集了；用 104 个种子（8-71 + 8-39）比隐藏集的 24 个种子大 4.3 倍，
     破 5.70 的本地成绩在隐藏集上破 5.70 的概率很高。
   - ⚠️ **不要用 8-71 去从单个 checkpoint 里挑**（实测发现）：在 omp_st_s2 上，
     kit 自己导出的策略在 8-71 上得 **6.529**，而我用 `.work/batch_eval.py` 从候选里按 8-71 挑出的
     三个最好是 6.563 / 6.606 / 6.632——**按 8-71 挑反而挑到了更差的策略**。
     所以候选就取 **kit 的导出**（它在 100-115 上选，我一个种子都不用），
     8-71 只用来在"段与段之间"排序（至多两个候选，偏差可忽略），8-39 才是纯盲测。
   - 候选数也要压：kit 在 N 个带方差的候选里挑 best-by-TS，N 越大越容易挑中运气王
     （multiple-testing bias）。Mac 自己每段约 24 个候选，本机也按 ~24 配（`--ckpt-every`）。
   - 若 s2c **不比 s2b 好** → 不提交，链的结论就是"续训到 5.71 之上没有增益"（这本身是有价值的结论）。
   - 只提交**一段**（最好的那段），不连交。
3. **恢复电源设置**（最容易忘，忘了用户的机器就一直不睡）：
   ```
   powercfg /change standby-timeout-ac 1200
   powercfg /change hibernate-timeout-ac 1860
   powercfg /change hibernate-timeout-dc 1800
   ```
   （`standby-timeout-dc` 本来就是 0，不用动；原值见 `.work/power_original.txt`）
4. **更新记录**：K25 §6 榜位表、K26 §5 结果表、`kb/data/*.jsonl`（新段的 RUN/EV/RES/ART）、
   `kb/SESSION-LOG.md`、README 竞赛段；`scripts/kb/validate.py` 必须 0 errors，`build.py` 重建图。
5. **不要动剩余预算**：链跑完余下约 500 min 是留给用户的，除非用户另行批准。

## 环境注意

- **睡眠已关**（本轮最险的一次）：原值 `standby-timeout-ac 1200`（20 分钟），
  而 t0 一段就要 40 分钟；Windows 的睡眠计时只看输入空闲，满载训练也会进待机，
  睡眠冻结进程但墙钟照走。已 `powercfg /change standby-timeout-ac 0`（DC 也关），
  原值记在 `.work/power_original.txt`，跑完恢复。
- 训练期间不要并跑 sweep/sim：会拖慢吞吐，也会让"每迭代秒数"失真。
- 本地 `duckbench simulate` **不计预算**（账本里只有 `kind=train`），只有 `train.py` 计费。
