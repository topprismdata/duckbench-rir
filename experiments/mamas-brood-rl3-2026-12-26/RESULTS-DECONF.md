# 去混杂补跑结果（C0-3tier，2026-12-27）

预注册：`PREREG-DECONF.md`（含 06:50 addendum）｜门禁：官方 CLI simulate winrate，cal seeds 400–431 (64r) + confirm seeds 116–179 (128r)｜配对 CI = seed 簇 bootstrap 10000，rng=20261227，脚本 `deconf-analysis.py`

## 0. 训练执行核验

- `mamas-brood-c0-3tier`：`c0_control.py`（baseline 原 reward + 3 档对手 easy/medium/hard），seed 1301，120 min，init formal1 ckpt-10002432，**carry-init 显式 unset**（启动日志无 `[carry-init]` 行，`duel:` 确证 3 档）。
- learner=mlx（无 fallback）；end steps **40,017,920**（train_s 7201.3，wall 122.2 min）；best-by-TS = ckpt-20004864（ts_eval 0.469 @20.0M，96r）；末态 40.0M ts_eval 0.125 —— **崩缩第三次复现**（C0/C1/C0-3tier 全部先逼近后崩；门禁导出的是峰值 ckpt）。崩缩轨迹：0.469 峰值（20.0M）→ 0.021（35.0M）→ 0.125（末态）。
- C1 与 C0-3tier 同 ts_eval 协议（n=96，16 seeds × 2 sides × 3 档，c1 导入 c0_control），峰值可比：C0-3tier 0.469 @20.0M vs C1 0.229 @4.75M，与门禁 CI 方向一致（RESULTS-C §3 的"峰值不可比"只针对 n=64 的 C0）。
- launchd `com.duckbench.mamas-c0-3tier`，裸环境；门禁段显式 export 隔离 DUCKBENCH_HOME + NO_UPLOAD=1。无 decision permit（授权 = owner 2026-12-27 指令）。

## 1. 门禁（四格胜率）

| 臂 | easy cal | easy confirm | hard cal | hard confirm | end steps |
|---|---|---|---|---|---|
| d0 | 53.1% | 57.8% | 18.8% | 8.6% | — |
| d1 (formal1) | 20.3% | 20.3% | 3.1% | 5.5% | — |
| c0 as-run（2 档） | 68.8% | 73.4% | 9.4% | 5.5% | 37.64M |
| **c0-3tier（去混杂）** | **68.8%** | **71.9%** | 7.8% | 11.7% | 40.02M |
| c1（+carry-init 2 只） | 43.8% | 45.3% | 6.2% | 8.6% | 49.58M |
| r2（PBRS reward，3 档） | 43.8% | 51.6% | 6.2% | 5.5% | 24.24M |

聚合值与原记录逐项复算一致（d0/d1/c0/c1 来自 `/tmp/gate-iso-home/runs/<run_id>/run.json` 的 `match.episodes`，未重跑门禁）；c0-3tier/r2 来自 `deconf-gates/subject-*.json` / `r2-*.json`。

## 2. 主检验：carry-init 隔离（C1 − C0-3tier，唯一 delta = carry-init）

| 档 | 池 | Δ | 95% CI | 判定 |
|---|---|---|---|---|
| easy | confirm | **−26.6pp** | [−35.2, −18.0] | **显著，有害** |
| easy | cal | −25.0pp | [−39.1, −10.9] | 显著，有害 |
| hard | confirm | −3.1pp | [−10.2, +3.9] | ns |
| hard | cal | −1.6pp | [−10.9, +7.8] | ns |

C0-3tier（71.9%）≈ C0 as-run（73.4%）：3 档池本身不降 easy（见 §3）。故 C1 的 45.3% **不能**归因于对手池；唯一剩余 delta = carry-init 2 只。**carry-init 在 easy 上有害（隔离确认）**。hard 两臂均在 STOP 线下，carry-init 的 hard 效应未测出。

附：C1 步数（49.6M）多于 C0-3tier（40.0M）——步数优势未转化为胜率，削弱"步数混杂"的替代解释（但步数是干预的结果而非控制变量，故仅作佐证）。

## 3. 次检验：对手池隔离（C0-3tier − C0 as-run）

| 档 | 池 | Δ | 95% CI | 判定 |
|---|---|---|---|---|
| easy | confirm | −1.6pp | [−10.9, +7.8] | ns |
| easy | cal | +0.0pp | [−10.9, +10.9] | ns |
| hard | confirm | +6.2pp | [−0.8, +13.3] | ns |
| hard | cal | −1.6pp | [−10.9, +7.8] | ns |

加 hard 档（1/3 回合）**不影响** easy/hard 门禁胜率（与 wall-clock 步数差 40.0M vs 37.6M 共同构成第三混杂维，但方向上无信号）。

## 4. Reward 单 delta（C0-3tier − R2，同 3 档池）

| 档 | 池 | Δ | 95% CI | 判定 |
|---|---|---|---|---|
| easy | confirm | **+20.3pp** | [+10.9, +30.5] | **显著**：baseline reward > PBRS |
| easy | cal | +25.0pp | [+12.5, +37.5] | 显著 |
| hard | confirm | +6.2pp | [+0.00, +12.50] | **边界**：下界恰为 0.00（bootstrap 分布在 0 处有质量点），不可判定，视为 ns 但不排除弱正向 |
| hard | cal | +1.6pp | [−6.2, +9.4] | ns |

R2 的导出策略 = warm 阶段 ckpt-0253952（≈init+ε），其门禁数字为本池新测（原 RL2 门禁只在 seeds 0-31/8-39 跑过）。结论：**PBRS reward 在 easy 上显著弱于 baseline**；hard 无差异（全在 STOP 线下）。

## 5. 锚点对照（C0-3tier − d0/d1，confirm）

- easy：vs d0 **+14.1pp** [+3.1, +25.0] 显著；vs d1 **+51.6pp** [+42.2, +60.9] 显著
- hard：vs d0 +3.1pp [−4.7, +10.9] ns；vs d1 +6.2pp [−0.8, +12.5] ns

## 6. 裁决（G-COMP，门槛 easy≥70% / hard≥55%）

- easy：C0-3tier 71.9% **≥70%** ✓（cal 68.8% / confirm 71.9%）
- hard：C0-3tier 11.7%（confirm）**≪55%**，且 <15% STOP 线 ⇒ **G-COMP 不通过**
- **裁决：C 层去混杂完成，carry-init 有害（easy，隔离确认）；但 hard 全军覆没 ⇒ 无可晋级候选，C 层维持 HOLD。**
- HOLDOUT 零消耗；不上报、不提交。单 seed 对（seed 1301）+ 两臂均崩缩（best-by-TS 选择）——结论为单 seed 对证据，**不得升级为因果定论**，仅支持"carry-init 在本配方下有害"的操作性判断。

## 7. 遗留

- hard 全臂 ≤11.7%（confirm）是 C 层真正的瓶颈：问题不在 reward/carry-init/对手池，而在 hard 对手下的能力缺口；后续杠杆应转向 hard 能力（curriculum / hard 专训 / 程序设计），而非继续在 easy 侧调 reward。
- 三臂崩缩共性（先逼近后崩，best-by-TS 峰值导出）仍未解决：稳定性训练（KL/熵正则、early-stop 规则）是独立议题。
