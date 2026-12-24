# Wheel L2（冠军暖启 + wz feed + 训练期命令分布 vx{0.10,0.19}）— 预注册

冻结于 2026-12-24（发射前）。依据：`docs/specs/2026-12-24-wheel-cmd-design.md`（= 冻结杠杆排序
`2026-12-24-wheel-next-lever-literature-synthesis.md` §4 的 L2）；
K123（W-B FAIL：S3 +0.2819）、K124（L1 KS FAIL：S4 +0.3737）。
判据发射后不得改；本文件与实现一并提交后冻结。

## 1. 假设

**H-CMD**：在 W-B 配方（walk-stand host、冠军暖启、训练期 wz feed、baseline reward）上把训练期
命令分布从单点 vx=0.19 扩到 **每 episode 等概率抽签 vx ∈ {0.10, 0.19}**（`CMD_SCHEDULE
{"mode":"episode","values":[0.10,0.19]}`；eval 固定 `vals[-1]`=0.19，官方评测分布不变），
能（a）抬机制盆地：S5 同池稳态 θ 高于冠军 23.4°，且（b）过 fresh 池成绩门。
本轮唯一变量 = CMD_SCHEDULE；其余与 `configs/wheel/wheel_wbf.py` 逐字相同。

## 2. 冻结配方

| 项 | 值 |
|---|---|
| config | `duck-rl/configs/wheel/wheel_cmd.py`（= wheel_wbf.py + CMD_SCHEDULE，无 KS 键） |
| program | `duck-rl/programs/wheel-run-wzfeed.json`（不变） |
| 暖启 | `submissions/r37_wheel_chain_champ/policy.mlp.json` → mv_d1c7ce1fb098（5.08 冠军） |
| 剂量 / seed | `--seed 1214`，`--minutes 60`，MLX，不追加 |
| TS 选带 | seeds 100-115，every_s=50，select=best，final=True（与 W-B/L1 相同） |
| smoke | 2 min exit 0（seed 1214）：`WARM_MLP -> mv_d1c7ce1fb098`、feed 存在、`[cmd] episode done ... exposure=` 打印且两个值都有命中 |
| 预算口径 | 单臂 60 min + smoke 2 min（墙钟定剂量，`budget-ledger.jsonl` 记实际）；非 scripts/rl steps 契约（该契约面向声明步数链，wheel 先例 W-B/L1 同口径） |

## 3. 池与判据（顺序纪律）

- **S5 初筛池**：fresh seeds **608–639**（32）。wheel 命名空间已消费：≤351（含 8-39/TS 开发带
  100-115）、S3 416-447（W-B）、S4 512-543（L1）；C3 448-511、C4 544-607 随 W-B/L1 关线封存，
  本轮不复用，避免与已决确认池混淆。
- **C5 确认池**：fresh seeds **704–767**（64），仅 S5 过门**且机制盆地抬升**后访问；与 sprint
  H6 640-703 数字完全错开。
- **参照**：5.08 冠军 `mv_d1c7ce1fb098` 现役提交件原样（`experiments/wheel-raw-feed-2026-12-24/
  base/submission.json`，程序 `wheel-run.json`、wz=0、无 feed），同池同官方 CLI（隔离
  `DUCKBENCH_HOME` + `DUCKBENCH_NO_UPLOAD=1`）重跑配对。
- **S5 门**：32 配对（候选−参照，DNF=15 s），mean Δ ≤ −0.084 s 且 paired-t 95% CI upper < 0。
- **机制杀伤（杠杆级停线规则）**：S5 同池 Python env 回放（train=False，vx=0.19）稳态 θ 未高于
  冠军 23.4° → 盆地未抬 → **记阴性并停线**：不进 C5、不提交、不再追加同杠杆训练（即使成绩门
  偶然 PASS 也必须披露机制未抬并停线）。θ ≥ 23.4° 且 S5 PASS → 才开 C5（64 配对 mean Δ < 0
  方向门，披露 CI / DNF）。
- **有效性**：state=done 且 stopped=="minutes" 且 train_s ≥ 3300 且导出 pin ≠ mv_d1c7ce1fb098。
  不满足 → 无效，不评。
- S5 FAIL → 记阴性、按杠杆排序评估后续（L3 raw-host 两阶段或停线）、不追加池。零提交
  （过门后仍需 owner 再批准）。

## 4. 诊断（不改判据）

- TS 曲线前 1/3 是否跌破暖启（5.44 s）且不恢复 → 遗忘签名，RESULTS 披露。
- 训练日志 exposure 统计（vx=0.10 / 0.19 各自命中数）作为分布覆盖证据；若一个值 0 命中 →
  feed/cmd 未生效，判无效并停止。
- 机制读数 rim/θ 与成绩分开裁决（同 W-B/L1 口径）。

## 5. 工件

`PREREG.md`（本文件）、`RESULTS.md`（发射后）、`panel-base-S5-608-639.json`、
`panel-cand-S5-608-639.json`、`mechanism-S5-base-608-639.json`、`mechanism-S5-cand-608-639.json`
（均在本目录）。实现：`duck-rl/configs/wheel/wheel_cmd.py`（零代码改动；kit 支持点
`duck_rl/env.py:536-547,661-676`、`train.py:821-822`）。
