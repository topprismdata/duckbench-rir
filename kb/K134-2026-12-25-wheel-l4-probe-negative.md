# K134 — Wheel L4 零训练探针：冠军无 θ≥26° 准稳态 bank（全 6 带 FELL_BACK），L4 保持关闭

- 日期：2026-12-25 · 类型：EXPERIMENT_NEGATIVE（零训练、零提交、零官方预算）
- 预注册：`experiments/wheel-l4-probe-2026-12-25/PREREG_L4.md`（57f19e62，发射前冻结）
- 结果：`experiments/wheel-l4-probe-2026-12-25/probe-l4-bank-full.json`（探针脚本 `probe_l4_bank.py`）

## 问题
K125 的 L4 重开条款：「不重开：除非有 bank 在 θ≥26° 稳态的零训练证据」。现役冠军
（r37_wheel_chain_champ，mv_d1c7ce1fb098，5.08 s）是否存在 θ≥26° 的准稳态（rim ≈ v_eq(θ)）
状态——即 high-angle 起始状态 bank，零训练就能维持？

## 方法（同 r37_wheel_theta/probe_high_angle.py 机制，策略换成现役冠军）
- 捕获 48 episodes（seeds 8-39 + 1000-1015），每 tick 全状态（qpos/qvel/prev_action/lag/head/ctrl/
  frictionloss/warmstart/bam 四元组/draws）；θ 分布 p50 24.1°、p95 35.5°、max 40.2°，
  25.7% tick ≥26°（瞬态峰值段仍有大量高角 tick）。
- 6 带 {26.0,26.5,27.0,28.0,29.0,30.5}±0.75°，选准稳态候选（min |rim−v_eq(θ)|）。
- 保真门：bank_state 恢复 + 原动作 replay，6 带全 PASS，max|Δqpos|=max|Δqvel|=0.0（bit-exact）。
- 自由跑臂 500 ticks（10 s）：HELD = 全程 θ≥band−0.75；否则 FELL_BACK/TIPPED/FINISHED。

## 结果（一次读数）
| 带 b | 候选 θ | 候选 rim (v_eq) | 臂 | 最低 θ | 回落用时 |
|---:|---:|---|---|---:|---:|
| 26.0 | 25.60° | 0.719 (0.719) | FELL_BACK | 25.15° | 0.44 s |
| 26.5 | 26.39° | 0.742 (0.741) | FELL_BACK | 25.73° | 0.26 s |
| 27.0 | 26.39° | 0.742 (0.741) | FELL_BACK | 26.17° | 0.14 s |
| 28.0 | 27.55° | 0.774 (0.774) | FELL_BACK | 27.21° | 0.06 s |
| 29.0 | 29.24° | 0.770 (0.800) | FELL_BACK | 28.14° | 0.12 s |
| 30.5 | 30.32° | 0.743 (0.800) | FELL_BACK | 29.74° | 0.08 s |

held_bands=[] → **l4_reopen_evidence=False**。冠军轨迹中虽有 θ=26.3–30.3° 的准稳态候选
（部分 err=0.000，平衡线上），但从这些状态自由跑全部在 0.06–0.44 s 内掉回 < b−0.75°——
盆地（~23.4°）对冠军策略是严格吸引子，高角准稳态只是瞬态过路。

## 判词
L4 保持关闭：**冠军不存在 θ≥26° 稳态的零训练 bank 证据**。要重开 L4 须换成「训练出高角盆地」
的新机制证据（新预注册），不是零训练 bank 挑选。与 r37 旧探针（r17 策略，同款全 FELL_BACK，
2026-12-07）一致：跨两代策略同一结论。Wheel 剩余杠杆（按 K125）：L3 raw-host 两阶段（需
L3-G01..07）、或 L4 训练路线的新机制证据。
