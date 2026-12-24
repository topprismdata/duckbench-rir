# Wheel L1（冠军暖启 + 训练期 wz feed + Kickstarting KL 锚）— 预注册

冻结于 2026-12-24（发射前）。依据：`docs/specs/2026-12-24-wheel-next-lever-literature-synthesis.md`；
K123（W-B 无锚 FAIL：S3 416-447 候选 5.2538 vs 冠军 5.1362，配对 +0.2819）；
Wołczyk et al. 2024（arXiv:2402.02868，微调遗忘 → Kickstarting KL 保留）。
判据发射后不得改；本文件与实现一并提交后冻结。

## 1. 假设

**H-KS**：在 W-B 配方（walk-stand host、冠军暖启、训练期 wz feed、baseline reward）上叠加
Kickstarting KL 锚（冻结教师 = 初始冠军 actor，`ks_coef * E[D_KL(pi_teacher || pi_current)]`，
系数 1.0 线性衰减到 0、覆盖前 2000 次更新），能在 fresh 池上超过冠军 ≥ 0.084 s 且 CI upper < 0。
W-B 的 FAIL 与「无保留微调遗忘」诊断一致；本轮只改锚一项，其余与 W-B 逐字相同。

## 2. 冻结配方

| 项 | 值 |
|---|---|
| config | `duck-rl/configs/wheel/wheel_ks.py`（与 `wheel_wbf.py` 唯一差异：KS_COEF=1.0、KS_DECAY_UPDATES=2000） |
| program | `duck-rl/programs/wheel-run-wzfeed.json`（与 K102 treatment / W-B 逐字相同） |
| 暖启 | `submissions/r37_wheel_chain_champ/policy.mlp.json` → mv_d1c7ce1fb098（5.08 冠军） |
| 锚 | MLX learner 初始 actor 快照为冻结教师；critic 不锚；`ks_kl` 每迭代记入 log.jsonl |
| 剂量 / seed | `--seed 1213`，`--minutes 60`，MLX，不追加 |
| TS 选带 | seeds 100-115，every_s=50，select=best，final=True（与 W-B 相同） |
| smoke | 2 min exit 0（seed 1213）：导出 pin `mv_f6cfed9ed9b0` ≠ 冠军；`ks_kl` 首现 0.0（warmup actor 冻结）、峰值 0.171、末 0.055；无 fallback |

## 3. 池与判据（顺序纪律）

- **S4 初筛池**：fresh seeds **512–543**（32）。fresh 按赛事隔离口径核对：wheel 已用最大 447；
  C3（448–511）为 W-B 未开确认池，本轮不复用，避免与未决确认池混淆。
- **C4 确认池**：fresh seeds **544–607**（64），仅 S4 过门后访问。
- **参照**：5.08 冠军 `mv_d1c7ce1fb098` 现役提交件原样（`experiments/wheel-raw-feed-2026-12-24/base/submission.json`，
  程序 `wheel-run.json`、wz=0、无 feed），同池同官方 CLI（隔离 `DUCKBENCH_HOME` + `DUCKBENCH_NO_UPLOAD=1`）重跑配对。
- **S4 门**：32 配对（候选−参照，DNF=15 s），mean Δ ≤ −0.084 s 且 paired-t 95% CI upper < 0。
- **C4 腿**：64 配对 mean Δ < 0（方向门），披露 CI / DNF。
- **机制读数（S4）**：Python env 回放稳态 θ / rim（同 W-B 口径），与成绩分开裁决；θ 未高于冠军 23.4° 即记盆地未抬。
- **有效性**：state=done 且 stopped=="minutes" 且 train_s ≥ 3300 且导出 pin ≠ mv_d1c7ce1fb098。不满足 → 无效，不评。
- S4 FAIL → 记阴性、关线、不追加池、不提交。零提交（过门后仍需 owner 再批准）。

## 4. 遗忘签名（诊断，不改判据）

若 TS 曲线前 1/3 跌破 warm start（5.44 s）且不恢复，记为遗忘签名并在 RESULTS 披露；
`ks_kl` 轨迹与之并列报告。判据仍以 S4/C4 配对为准。

## 5. 工件

`PREREG.md`（本文件）、`RESULTS.md`（发射后）、`panel-base-S4-512-543.json`、`panel-cand-S4-512-543.json`、
`mechanism-S4-base-512-543.json`、`mechanism-S4-cand-512-543.json`（均在本目录）。
实现：`duck-rl/lab/mlx_ppo.py`（锚损失）、`duck-rl/lab/learn.py`、`duck-rl/lab/overlap.py`、`duck-rl/train.py`、
`duck-rl/configs/wheel/wheel_ks.py`。
