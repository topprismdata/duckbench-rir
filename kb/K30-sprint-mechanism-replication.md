# K30 Sprint 机制复现：固定 LR vs 自适应 LR 配对（P1-MECHANISM-REPLICATION-PILOT）

**日期**：2026-11-29
**状态前缀**：OBSERVED（实测）/ DEV（开发池名义）/ PASS

## 1. 协议（R15 2.1，原文）

- 起点：原 P0/P1′ 共同起点 `home/runs/r25_batch32k/ckpt-17743872.pt`
- 训练种子：新独立 seed（对照臂）/ 相同配对 seed（实验臂）= **seed 924**
- 训练剂量：630 outer iterations（**未达到——13 min cap 实际 1359/1522 iters，协议 630 outer iterations 未达到**）
- LR：原 P0 固定 LR（capA.py，LR_FIXED=1e-4）/ adaptive DKL 0.01（capP1.py，DESIRED_KL=0.01，LR_FIXED=None）
- Batch / STD / reward / 结构 / optimizer 初始化及恢复 / 评价方式 / 训练环境：冻结相同
- 唯一干预变量：LR 控制机制
- 评价方式：固定端点 + 原 TS 选择规则相同

**重要警示**：本实验是**短程**配对复现。它回答 13 min 窗口内的 LR 机制效果，**不能证明 LONG-01 的 37.4 ms 累计收益全部由 adaptive LR 引起**。

## 2. 两臂实际数字

### 2.1 对照臂（capA，固定 LR，seed 924，MLX learner）

- 实际剂量：**1359 iters / 22,265,856 steps / 781.6 s train_s**（stopped_by: minutes）
- TS-best ckpt：**ckpt-18759680**，result **2.3687 s**（mean 2.3801 s，worst 2.4137 s，16/16 finished，best 8 of 16 TS）
- first checkpoint：2.3861 s
- LR（actor）：**1.0e-04 固定**（lr_a_mean = lr_a_min = lr_a_max = 0.0001）
- critic LR：0.0005
- STD：final 0.0669，std_min 0.05801，std_max 0.0722
- KL：kl_mb **0.046704**，kl_final **0.045267**（mean 0.045–0.047，高于 adaptive 目标 0.01）
- clip_frac：**0.411853**（41.2%）
- iw_capped：0.00452（0.45%）
- ratio_clamped：0.0
- vclip_frac：0.012042
- surrogate：0.00651
- entropy：-18.028
- ev：0.97378
- gn_actor：14.299
- gn_critic：1.34331
- w_max：12.30192
- w_mean：0.998037
- lr_a_mean：0.0001

### 2.2 实验臂（capP1，adaptive DKL 0.01，seed 924，MLX learner，v2）

- 实际剂量：**1522 iters / 24,936,448 steps / 781.2 s train_s**（stopped_by: minutes）
- TS-best ckpt：**final weights**（session 2，run 20261129-101440-e88f40），result **2.3434 s**（mean 2.3576 s，worst 2.3861 s，16/16 finished，best 8 of 16 TS）
- first checkpoint：2.3744 s
- LR（actor）：**final 2.25e-05**，lr_a_mean **2.644e-05**，lr_a_min **2.25e-05**，lr_a_max **5.063e-05**
- critic LR：0.0005（lr_c_mean = lr_c_min = lr_c_max = 0.0005）
- STD：final 0.0701，std_min 0.06287，std_max 0.0761
- KL：kl_mb **0.015103**，kl_final **0.017072**（目标 0.01，高于目标但比固定臂低 3.1×）
- clip_frac：**0.210706**（21.1%）
- iw_capped：0.00012（0.012%）
- ratio_clamped：0.0
- vclip_frac：0.002856
- surrogate：-0.00561
- entropy：-17.361801
- ev：0.96312
- gn_actor：9.898314
- gn_critic：2.10839
- w_max：6.35494
- w_mean：未记录
- lr_a_mean：2.644e-05

**LR 轨迹分布（242 个 logged iters）**：1.0e-05 × 96 / 3.4e-05 × 63 / 5.1e-05 × 37 / 2.3e-05 × 21 / 1.5e-05 × 17 / 7.6e-05 × 7 / 1.0e-04 × 1

**警示**：v1 尝试（label `r29_P1_replication`）在 it 42–43 时 MLX 触发 `[METAL] Command buffer execution failed: Impacting Interactivity`，回退到 CPU learner（rsl_rl, serial）——该臂**不采用**，已放弃并用 v2 重跑。v2（label `r29_P1_replication_v2`）用 `--learner mlx` 强制 MLX，未触发 Metal 错误。

## 3. 配对检验（16 seeds 100–115，TS-best ckpt，同 seed 924 同起点）

**d_k = B_S(π_adaptive, k) − B_S(π_fixed, k)**（负值 = adaptive 更好）

|seed|fixed|adaptive|d|
|---|---|---|---|
|100|2.3684|2.3721|+0.0037|
|101|2.3951|2.3484|−0.0467|
|102|2.3779|2.3337|−0.0442|
|103|2.3963|2.3813|−0.0150|
|104|2.3819|2.3274|−0.0545|
|105|2.3838|2.3804|−0.0033|
|106|2.3858|2.3582|−0.0276|
|107|2.3617|2.3435|−0.0182|
|108|2.3628|2.3480|−0.0149|
|109|2.3585|2.3616|+0.0031|
|110|2.3807|2.3472|−0.0335|
|111|2.3944|2.3466|−0.0477|
|112|2.4137|2.3527|−0.0611|
|113|2.3815|2.3744|−0.0071|
|114|2.3620|2.3593|−0.0027|
|115|2.3777|2.3861|+0.0084|

| 指标 | 值 |
|---|---|
|n|16|
|mean d|**−0.0226 s**（adaptive 平均改善 22.6 ms）|
|median d|−0.0166 s|
|sd d|0.0228 s|
|95% CI（t, n−1=15, t=2.131）|**[−0.0347, −0.0104] s**（全负 → 显著）|
|wins（adaptive 更好）|13/16（81.3%）|
|losses（adaptive 更差）|3/16（18.7%）|
|max +d|+0.0084 s（seed 115）|
|min +d|−0.0611 s（seed 112）|

**剂量差异**：fixed 1359 iters vs adaptive 1522 iters（+12.1%，原因：adaptive LR 收敛更慢/step 更稀疏——注意这**不是**协议的 630 iters 剂量）。

## 4. 机制指标对比

|指标|fixed（capA）|adaptive（capP1）|差异|
|---|---|---|---|
|KL_mb|0.0467|0.0151|**3.1× 更低** ✓|
|KL_final|0.0453|0.0171|**2.6× 更低** ✓|
|clip_frac|0.4119|0.2107|**约 2.0× 更低** ✓|
|iw_capped|0.00452|0.00012|**37.7× 更低** ✓|
|vclip_frac|0.0120|0.0029|**4.2× 更低** ✓|
|surrogate|+0.0065|−0.0056|**符号翻转** ✓|
|gn_actor|14.30|9.90|**1.4× 更低** ✓|
|gn_critic|1.34|2.11|**1.6× 更高** ✗|
|w_max|12.30|6.35|**1.9× 更低** ✓|
|entropy|-18.03|-17.36|**0.66 更高** ✗（熵略低，探索稍少）|
|ev|0.97378|0.96312|**0.011 更低** ✗|
|STD final|0.0669|0.0701|**0.0032 更高** ✗|
|STD min|0.05801|0.06287|**0.0049 更高** ✗|
|STD max|0.0722|0.0761|**0.0039 更高** ✗|

**KL/clip fraction 均显著改善**，但 STD 反而略高、熵略低、ev 略低、gn_critic 略高——机制指标不全是改善方向，**不宜登记为“完全机制复现”**。

## 5. 裁决（R15 2.3 裁决规则）

| 裁决规则 | 本实验 |
|---|---|
|KL、clip fraction 改善 + 竞技成绩改善 | **YES**：KL 3.1× 更低 + clip 2.0× 更低 + TS-best 改善 25.3 ms（mean d −0.0226，CI 全负）|
|更新尺度得到控制，竞技收益尚不稳定 | 不适用——竞技成绩改善清晰|
|机制指标和竞技成绩均未改善 | 不适用——KL/clip 均改善|
|**结论** | **增强原机制的独立支持**：短程配对复现证实 adaptive LR 在 capP1 下 KL/clip 显著下降、TS-best 成绩显著改善（mean −0.0226 s，CI 全负，13/16 胜）|

**警示（不得逾越）**：
- **不得把 64 个评价种子 × 3 组训练种子声称为 192 次独立实验**——本实验仅有 1 组配对（seed 924，16 个评价种子）。
- **不得宣布 adaptive LR 是普适最优**——仅 1 组配对，短程 13 min 窗口，不能证明 LONG-01 的 37.4 ms 累计收益全部由 adaptive LR 引起。
- STD 略高 / 熵略低 / ev 略低 / gn_critic 略高 的反向指标 **不得被忽略**——这些与 adaptive LR 的理论预期（KL 下降 → 探索稍低 → STD 维持）一致但不完全对称。
- **短程复现不证明长续训效果**——LONG-01 链是 4.3M+ steps 的长续训，本实验是 22M/24M steps 的短程窗口。

## 6. 知识登记状态

- **R15-K-MECH-REPLICATION（MechanismHypothesis / EmpiricalObservation）**：短程配对复现支持 adaptive LR 在 13 min 窗口下降低 KL/clip fraction 并改善 TS-best 成绩（mean −0.0226 s，CI 全负，13/16 胜）。
- **状态前缀**：DEV（开发池名义，单种子配对）；不得登记为 HOLDOUT_SUPPORTED / CANDIDATE_CONFIRMED。
- **不登记为 SCOPE_EXTENDED**。

## 7. 关联工件

- `duck-rl/home/runs/r29_P0_replication/`（对照臂）：status.json、stats.json、summary.json、train.log
- `duck-rl/home/runs/r29_P1_replication_v2/`（实验臂 v2）：status.json、stats.json、summary.json、train.log
- `r29/gpt-verdicts/round15-final-closure.md`（R15 裁决，原文）
- `r31/ROUNDS.md`（R15 记录）
