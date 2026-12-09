# E0 验收判决 — r37_wheel_e0

- 判决:**PASS**(带 1 项观察上报,见 §4)
- 日期:2026-12-08 · 验收人:执行 agent · 数据源:`duck-rl/home/runs/r37_wheel_e0/submission.json`(权威;`summary.json` 不存在)
- 验收判据:DESIGN-E1E2.md §9 前置「E0 验收 PASS(G0 自检 + ckpt/TS 读数正常)」

## 1. Run 完整性

| 项 | 值 | 判定 |
|---|---|---|
| config | configs/wheel/baseline.py(无 curriculum/steps → patch 默认路径) | ✓ |
| init | submissions/r17_w741/ckpt.pt,sha256 `23a4c10448064c954c5b6c793ee522dba49f0fd36e1aac9912d0abff16dc411c`(验收时复验一致) | ✓ |
| seed | 741 显式 | ✓ |
| steps | 75,235,328(≈N=75M;watcher kill 于首个 ≥75M ckpt) | ✓ 1:1 达标 |
| stopped | sigterm(watcher kill,契约预期) | ✓ |
| sps / wall | 18,098 / 4,303.3 s(76.9 min + 5.22 min inherited) | ✓ |
| ckpt | 301 个 .pt(250k 网格 + overshoot) | ✓ |
| TS evals | 86 条(stage 0–85,ts_eval.jsonl 86 行一致) | ✓ |
| kit_version | 1.31.2 | 登记 |
| warm_start | mv_e55efa3c2756/policy.mlp.json(wheel-uphill-runner-opus@1,kit lineage 机制) | 登记 |

## 2. G0 自检(patch 默认路径不变 + theta 解析正确性)

`test_theta_chain.py` **87/87 PASS**(2026-12-08 复跑,exit 0):

- §1–§2 weights(frac) 边界 + reward 项解析(λ=0.9913,阶梯值,washout 全 0,解析表逐位)。
- §3–§6 泄漏防护(_stage 显式全 4 键)/ 单侧有界 / λ 乘入。
- **§7 默认路径不变**:baseline config → CURRICULUM 无 → `[]`;CHAIN_STEPS 无 → `None`;`final_curriculum = not [] = True`(现值);`ckpt_from_start = bool([]) = False`(现门控);baseline weights 任意 frac 恒 1.0 → **E0 及一切现有 config 逐位同路径**。
- §8 patch 完整性:learn.py 签名/门控、train.py curriculum/final_curriculum/steps/ckpt_from_start 接线全部在位。

结论:patch 对 E0(已运行进程与重启路径)零影响;theta 机制实现与冻结语义逐位一致。

## 3. ckpt/TS 读数

- select-best(冻结规则 rank_key=[-result],§6.5):**ckpt-51257344**(stage 58,frac 0.6799),result **5.2525 s**(best-8-of-16),sha256 `9b567985…26ef3`(与 submission.json 记录一致),onnx 已 export。
- curve:first 5.355 s → best 5.2525 s @ 68%(train_s 2919.4)→ last-third 改善 0.0525 s(1.0%)。无过峰退化形态。
- 对照候选(同 run):66256896 = 5.26(16/16)、54755328 = 5.285(16/16)、final 75005952 = 5.36(16/16)。
- 读数合理性与 r17 基线(≈5.2–5.3 s)一致,E0 作为对照基线有效。

## 4. 观察上报(非失败,送 GPT 裁决)

**select-best 选中脆弱 ckpt**:rank_key=[-result] 只取单值 result,忽略 finished/mean/worst。选中点 51257344 finished **15/16**(1 DNF,worst 15.0,mean 6.0975);而 66256896 result 仅差 0.0075 s(5.26)却 **16/16**、mean 5.4525、worst 5.92。

- DNF 普查:86 evals 中 **14 个**含 1 DNF(stage 9/11/26/32/37/47/48/52/54/58/67/78/80/81),散布全程——非晚期集中,非过峰退化。
- 冻结契约(§6.5)下 kit 规则应用**正确**,不构成验收失败;但「result 最优 vs 稳健(16/16)」的取舍影响 G2 候选质量,已列入 GPT 评审 brief 开放问题 5。

## 5. 验收结论

E0 验收 **PASS**。链发射前置剩余:本设计过审(GPT)+ dry-run PASS。E0 产物仅分析用,**榜单提交仍 BLOCKED(G2 前)**。