# Wheel L2（冠军暖启 + wz feed + 训练期命令分布 vx{0.10,0.19}）— 结果（2026-12-24）

预注册：`PREREG.md`（发射前冻结，判据不得改）。设计：`docs/specs/2026-12-24-wheel-cmd-design.md`。
GPT 五轮独立评审（发射日）：`docs/specs/2026-12-24-wheel-cmd-gpt-review.txt`（总裁决 REVISE：
允许按冻结方案完成、不追加预算、不自动授权 L3；成绩门与 θ 停线规则 CONFIRM）。
**零提交；C5 704-767 未访问；按 PREREG 杀伤判据 + GPT §5.4，wheel 训练线关闭。**

## 1. 训练

| 项 | 值 |
|---|---|
| run | `wheel-cmd1`，seed 1214，60.02 min（train_s 3601.2），56,418,304 步，state=done，exit 0 |
| config / program | `configs/wheel/wheel_cmd.py`（= wheel_wbf.py 唯一差异 `CMD_SCHEDULE={"mode":"episode","values":[0.10,0.19]}`）/ `programs/wheel-run-wzfeed.json`（不变） |
| 暖启 | `submissions/r37_wheel_chain_champ/policy.mlp.json` → mv_d1c7ce1fb098（5.08 冠军权重） |
| 导出 | pin `mv_485b1a28f147`（ckpt best-by-TS），`train.stopped=="minutes"`，`train.choice` = select best（best 8/16 **5.31 s**，mean 5.54，16/16，worst 6.28）；有效性门（state=done、train_s ≥ 3300、pin ≠ mv_d1c7ce1fb098）全部满足 |
| 训练内 TS 曲线 | 暖启 5.44 s → 训练内 best 5.31 s（第三轮重复「训练内小幅改善」形态） |
| CMD_SCHEDULE 生效证据 | 发射时 ChallengeEnv 直接探针（seed 1214）：训练路径 8 次 episode draw = [0.1,0.19,0.1,0.19,0.19,0.19,0.19,0.1]，每 episode `ctrl.vx == _cmd`；eval 路径钉 `vals[-1]`=0.19；离线 `env_config` 断言 `cmd_schedule` 注入。`[cmd] episode done` 曝光打印在 worker stdout，未进 train.log（诚实限制：全量曝光统计不可得，以探针为准） |
| R2-04（GPT） | **已关闭**：`lab/fastenv.py:59-60` 把 `cmd[0:3]`（vx,vy,wz）写入 obs 槽 48-50，策略每 tick 观测实际命令 → L2 是真命令条件化训练，非隐变量扰动 |
| R2-05（GPT） | eval 全程固定 0.19（探针证实），与官方程序 run 节点 params.vx 一致，无训练/评测配置串扰 |
| R2-06（GPT） | updates/steps/吞吐：56,418,304 步 / train_s 3601.2（log.jsonl 全程记录） |

## 2. S5 门（608-639，官方 CLI，隔离 `DUCKBENCH_HOME` + `DUCKBENCH_NO_UPLOAD=1`）

| 臂 | pin / 程序 | best-16-of-32 | 完赛 | worst |
|---|---|---|---|---|
| 参照（5.08 冠军现役提交件） | mv_d1c7ce1fb098 / `wheel-run.json`（wz=0，无 feed，vx 单点） | **5.1125 s** | 31/32 | 15.00 |
| 候选（wheel-cmd1） | mv_485b1a28f147 / `wheel-run-wzfeed.json` | **5.1650 s** | 31/32 | 15.00 |

配对（候选 − 参照，n=32，DNF=15 s）：mean **+0.2919 s**，sd 2.4090，paired-t 95% CI **[−0.5769, +1.1606]**，faster 9 / slower 23。

- S5 门（mean Δ ≤ −0.084 s 且 CI upper < 0）：**FAIL**
- 方向门（mean < 0）：**FAIL**

## 3. 机制读数（Python env 回放，同池 S5 608-639，train=False → vx 0.19）

| 臂 | finished | finish_mean | 稳态 θ | 稳态 θ 范围 | 稳态 rim |
|---|---|---|---|---|---|
| 参照 | 31 | 5.685 s | **23.80°** | [18.68°, 26.03°] | 0.671 |
| 候选 | 31 | 5.770 s | **23.35°** | [17.45°, 25.80°] | 0.659 |

- 同池配对：候选 θ 低 **0.45°**、rim 低 0.012——**盆地未抬**。
- 杀伤判据（PREREG §3：θ 未高于冠军 23.4° 即停线）：**触发**（23.35 < 23.4，且 23.35 < 同池冠军 23.80，任一口径均触发）。
- **测量合同披露（GPT R3-REVISE 预警命中）**：23.4° 阈值源自冠军早池读数，冠军自身 θ 池敏感（S4 512-543 读 22.97°，S5 608-639 读 23.80°）；同池配对是较稳口径，两种读法结论一致。θ/rim 窗口 t∈[2s, finish]、θ 均值仅含 finished seeds（DNF 计 15 s 入 finish_mean、不入 θ 均值）——口径与 W-B/L1 逐字相同，未为 L2 改动。

## 4. 零训练轨迹分解（GPT §5.4 建议，已消费池 S4，冠军件，`stage_decomp.py`）

冠军 finish 5.567 s（Python 口径）= **起步段 1.43 s（26.1%）+ 巡航段 4.13 s（73.9%）**；巡航速率 0.2317 turns/s ≈ θ 平衡方程值（θ 23° → 0.216）——巡航段时间由 θ 决定，起步段是第二来源。工件：`stage-decomp-champ-S4-512-543.json`。

## 5. 解释、勘误与边界

- **三连负**：W-B（S3，+0.2819）→ L1 KS 锚（S4，+0.3737）→ L2 命令分布（S5，+0.2919）。「feed+冠军暖启」家族的三个单变量扩展（无、+KL 锚、+命令分布）在 fresh 池全部慢于冠军；训练内 TS 小幅改善的形态三轮一致，fresh 池均不成立。
- **勘误（GPT R1，更正 K124 §4 措辞）**：K124 曾写「两轮同配方、不同 seed」——不严谨：L1 相对 W-B 另加 KL 锚（seed/池亦不同），两轮是同技术家族的连续失败，不是同一 treatment 的重复验证。本层更正，不改已提交字节。
- **不否证**：θ 阈值池敏感（±0.4°）说明 23.4° 名义阈值精度不足以区分小幅盆地位移；CI 宽（±0.9 s）仍不排除小幅真实收益。但按 GPT R5：单纯「再训两小时看看」不构成复开依据。
- **停线（GPT §5.4 + PREREG §3）**：wheel 训练线关闭。L3（raw-host 两阶段 ≥2h）复开需满足 L3-G01..07（新机制证据、两阶段可证伪预测、等价性核对、独立池冻结、预注册关闭规则、owner 单独授权）；增量算力转投其他赛事，且以新增机制证据为准入。已交付的零训练分解（§4）为后续任何复开提供阶段归因基线。

## 6. 预算与工件

smoke 129 s + 正式 3601 s（`budget-ledger.jsonl` 已自动记账）。无追加。
工件：`PREREG.md`、本文件、`panel-base-S5-608-639.json`、`panel-cand-S5-608-639.json`、
`mechanism-S5-base-608-639.json`、`mechanism-S5-cand-608-639.json`、`stage_decomp.py`、
`stage-decomp-champ-S4-512-543.json`。实现：`duck-rl/configs/wheel/wheel_cmd.py`（零代码改动）。
评测复用 `experiments/wheel-raw-feed-2026-12-24/{eval_gate.py,mechanism_capture.py}`（未改动）。
