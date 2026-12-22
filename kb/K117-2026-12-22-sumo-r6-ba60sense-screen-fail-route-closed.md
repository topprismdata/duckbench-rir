# K117 · Sumo R6 判定：ba60-sense fresh 屏 FAIL，sense 绑定路线关闭（2026-12-22）

> 来源：`experiments/sumo-2026-12-21-r6/screens/prereg_ba60sense.md`（冻结于跑池前）、
> `screens/screen_ba60sense.py`、`screens/results_ba60sense_1116_1147.json`、runs/ 原始 episodes。
> 判定池：fresh **1116-1147**（32 seeds × 2 sides = 64 rounds/panel/候选），camper + house:hard 双面板，
> 候选与 ba60 同池重跑，`paired_bootstrap` seed 级 10k（K110 口径）。预注册先于任何 1116+ 消费。

## 0. 结论（三句话）

1. **FAIL，路线关闭**：camper Δ = **−0.0703**（CI95 [−0.1875, +0.0469]，P(Δ>0)=0.107）；
   hard Δ = **−0.0312**（CI95 [−0.1484, +0.0781]，P=0.274）。冻结判据（camper Δ>0 且 P≥0.95 且
   hard Δ≥−0.03）两条不满足——方向双面板为负。
2. 单次检验，无追加池、无重跑（K113 §13c 纪律）。种子暴露：**1116-1147 已消费**；后续 fresh **1148+**。
3. 程序层 20+ 变体、rawfix、eg1、league1、bc1、push-release（P=0.938 差线）、**sense 绑定**全部关闭；
   R6 至此无可晋级候选。正信号存档仅 push-release（机理确认、效应小）与 v13/CTRL.final 本身。

## 1. 结果表

| 面板 | ba60sense (W-L-D) | ba60 (W-L-D) | Δ pts | CI95 | P(Δ>0) |
|---|---|---|---|---|---|
| camper | 39-16-9 | 45-13-6 | **−0.0703** | [−0.1875, +0.0469] | 0.107 |
| hard | 53-7-4 | 55-5-4 | **−0.0312** | [−0.1484, +0.0781] | 0.274 |

## 2. 判读

- 质检先验（K116 §3）已预告：外推噪声 ~0.07 m ≈ 2× `outward` 门余量；sense 项在高 fresh 时把
  「最后目测位置」换成「带噪预测位置」，净效应是把 push 门变成部分随机门——两面板同向小幅负
  与该机理一致，非对手特异。
- 与 camduck_est 四池不稳（+0.117/+0.086/+0.055/−0.211）同族：**感知增强在 fresh 池不可复现为分**。
- 「对手速度感知是缺口」（K113 §6，Al-Shedivat/rosclaw sense_q_* 对应）在本平台的可测实现下
  **未获支持**——不排除更好的感知目标（如接触期冲量/推力方向）或更强模型，但那属于新预注册。

## 3. 处置与下一步

- `submissions/sumo-ba60-sense/` 保留为**阴性结果件**，不提交、不删除（gitignore 目录，身份在 K116）。
- R6 线转 **CLOSE（无候选）**；如再攻 sumo：需全新机制假设 + 全新预注册 + 新种子池
  （R5 收口条款 K104 继续有效）。
- 线上现役 v13（entry `daf6gtwlixh1`，首赛 1544）继续 ladder 自行发生，无授权动作。

## 4. 登记债（披露，非本轮产物）

- K108-K113 五个 R6 节点尚未注册 KB 实体（K107 已注册）；本轮 K115-K117 已注册。
- `scripts/kb/validate.py` 基线 20 errors / 63 warnings（LIT:B1-B3 缺字段、OBS:sprint:r48-best-24seed
  缺 EVALUATED_ON 等先存项）——本轮注册未新增 errors（validate 前后对比）。
