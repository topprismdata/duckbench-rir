# Wheel r37 θ-curriculum 链 · GPT 总结讨论咨询包 v1（2026-12-17）

标记：**WHEELR37-1**（请在回复开头回显此标记）

> 依据 SOP `kb/SOP-round-close-gpt-2026-12-12.md`：每轮有新读数的实验收口须以一轮 GPT 总结讨论收尾。
> 本轮（W1，2026-12-12，链 r37_wheel_chain + 冻结门 G2 + G3 三腿 + 代码代次审计）
> 当时未发起 GPT 讨论，按 §4 记显式欠账（`DEC:wheel:r37:gpt-round-debt`）；本包即补做。
> 所有数字来自仓内 artifact，不要求独立复算原始 JSON；P0-FREEZE 与配对统计的满足关系已按产物逐条核对。

## 0. 要你回答的问题（一句话版）

请按 SOP §2 五项（本轮事实 / 预注册判据对照 / 对既有结论影响 / 未解释残余 / 下一步与停机规则），
对本轮（θ-curriculum 连续链 E1/E2、冻结门 G2、双参照第二腿、G3-H/F、E0 对照有效性更正、§6.5 稳健资格门与 select-best 选择偏置）给出收口裁决
（CONFIRM / REVISE / FALSIFY / INCONCLUSIVE / CLOSE_WITH_OPEN_HYPOTHESIS），指出任何过度声明、遗漏的混杂或应保留 OPEN 的假设，
并判断「G2 PASS 但 G3-F 方向门 FAIL」应当如何定性与收口（例如是否可称 θ-curriculum 机制有效、是否允许任何晋级/新训练）。

## 1. 本轮事实（全部来自仓内 artifact）

### 1.1 预注册设计（P0-FREEZE v0.2.5 + DESIGN-E1E2.md）

- 机制：单侧惩罚 `r_new = r_base − λ·g(t)·min[ ((θ*−θ)₊/5°)², 1 ]`，θ=`s["rim_angle_deg"]`（轮缘角 deg）；g(t)≡1；时间单位=环境步；λ=0.9913（θ*=30.5° 标定点）。
- 链日程（一条连续链 0→N，N=75,000,000；init = r17_w741/ckpt.pt；--seed 741 显式）：
  E1-a θ*=26° (0–0.2N) / E1-b 27.5° (0.2N–0.4N) / E1-c 29° (0.4N–0.6N) / E1-d 30.5° (0.6N–0.8N) /
  E2 λ 衰减 30.5° (0.8N–0.9N，λ 线性→0) / E2 washout λ=0 (0.9N–N，原始 reward)。
- 选择规则（§6.5 v0.2.5，E1/E2 裁决 Q5 AMEND_APPROVED）：稳健资格门 `eligible = finished==16` 然后 `min(result, mean, worst, trained_steps)`；
  无合格候选→`NO_ELIGIBLE_CANDIDATE`；主候选 = **75M 终点 checkpoint**（预注册 washout 预算后）；TS select-best 仅作开发诊断；旧规则 select-best 并列登记；select-best 禁 last.pt。
- 池：训练/标定 741；TS 100-115（开发/候选选择，末测=回归检查非独立泛化）；S 8-39（G2 最终冻结门）；
  H 128-191（泛化确认，H FAIL 则停不访问 F）；F 256-319（最终保留）；DNF=15 s。
- 判据：G2 = seeds 8-39 全 32 配对，Δ̄ ≤ −0.084 s 且 paired-t 95% CI upper < 0（Δ 必须为负）；best-16 单报；双参照并报（E2 vs E0 匹配步数 + E2 vs 历史 baseline r17_w741 bg_212 best-16=5.281 s）；禁见 S 结果后选参照；
  G3-H/F = 方向门 Δ̄ < 0（配对 vs E0 匹配步数参照）+ DNF 全披露；F 结果禁用于调整后重称独立确认；TS 末测=回归检查。
- G1（机制门：稳态角度提升 ≥3°、rim_speed ≥ +0.070 m/s、工作区 27–28°、ρ_θ 分母 ≥ +3°、washout 后角度保留率 ≥70%）未跑（本轮未做）。
- A/B 臂 NOT_AUTHORIZED；actor/PPO BLOCKED；榜位提交 BLOCKED（G2 前）。

### 1.2 链完成与选择（r37_wheel_chain，2026-12-12）

- 训练：config `configs/wheel/theta_chain.py`；init r17_w741 ckpt；seed 741；steps 75,005,952 = 9156×8192 精确；stopped_by="steps"；train_s 4930.7 s（15,212 sps，带内 13.2k–21.1k）；exit 0；TS evals 99 条；kit 1.31.2 / CLI 0.3.87；充电 4980.3 s。
- 1:1 步数：E0=75,235,328 vs 链=75,005,952，差 0.306% ≤ 0.35% PASS。
- 导出身份：ckpt.pt sha256 b989e2a5… == ckpt-41500672.pt（TS-best）；last.pt sha256 4416e0ad… == ckpt-75005952.pt（last.pt 禁用）；pin mv_77d03d9cbfbc。
- TS select-best（仅排序用，禁报 best-half）：**ckpt-41500672**（stage 57，c θ*=29°）：result 5.1475（best-8-of-16）、mean 5.9675、15/16（DNF=seed 104）、worst 15.0。
- 稳健资格门（仅 16/16）：eligible 72/99；冠军 **ckpt-25755648** result 5.1825 / mean 5.3575 / worst 5.86 / 16/16（Δ vs 基线 r17_w741 TS 5.32 = −0.1375）。
- 边界登记（6 边界，300 ckpts，overshoot ≤8192）：15M 5.42 / 30M 5.2225 / 45M 5.2525 / 60M 无 TS eval（缺口）/ 67.5M 5.2775 / 75M 5.3575（15/16，mean 6.3013）。
- CLI TS eval（seeds 100-115）：result 5.147（best-8-of-16）、15/16、worst seed 104（0.634 turns，2 falls）；per-seed 与训练内 ts_eval 逐一相同。
- 同 CLI 匹配评测（seeds 100-115）：基线 r17_w741 5.32/16-16；资格门冠军 ckpt-25755648 5.183/16-16（配对 result −0.1370）；链导出件 ckpt-41500672 对基线 result −0.1730 但 mean +0.5113。

### 1.3 冻结门 G2（seeds 8-39，32 配对，best-16-of-32，DNF=15 s，参照 bg_212）

| 候选 | 选出来源 | best-16-of-32 | 完赛 | worst | 配对 Δ̄ | paired-t 95% CI | bootstrap 95% CI | 更快/慢 | 门 |
|---|---|---|---|---|---|---|---|---|---|
| **ckpt-75005952**（G2 主候选，75M 终点） | §6.5 预注册 | **5.2112** | 32/32 | 5.98 (s14) | **−0.11688** | **[−0.2010, −0.0327]** | [−0.2044, −0.0481] | 27 快 / 4 慢 / 1 平 | **PASS** |
| ckpt-41500672（旧规则 select-best） | TS 池 kit select-best | 5.1113 | 32/32 | 6.66 (s14) | −0.12313 | [−0.1983, −0.0480] | [−0.1925, −0.0494] | 26 快 / 5 慢 / 1 平 | 并列登记（不换候选） |
| ckpt-25755648（§6.5 稳健资格门冠军） | TS 池 | 5.1787 | 32/32 | **7.96 (s28)** | **+0.02813** | [−0.1637, +0.2200] | [−0.1306, +0.2325] | 21 快 / 11 慢 / 0 平 | **未过**（选择偏置实证） |

- 参照 bg_212（r17_w741 ckpt）best-16-of-32 **5.2812** / 32-32 / worst 7.12 (s14)，与冻结标定逐位一致；同一候选两次独立 CLI 会话逐种子完全相同（评测确定性）。
- 选择偏置：TS 池选出的资格门冠军在门池更慢（+0.028 s）且尾部更差（7.96 vs 7.12）；旧规则 select-best 在门池 Δ̄ −0.1231（CI 不含 0）。
- 需注意：三行的快/慢/平计数由 `cli-eval-*.json` 的 `seeds[]` 对 baseline 逐 seed 实算（DNF 记 15 s）：主候选 27 快/4 慢/1 平、select-best 26 快/5 慢/1 平、资格门冠军 21 快/11 慢/0 平；paired_stats.json 只重算六条 legs，未含慢/平列。

### 1.4 双参照第二腿（E2 vs 匹配步数 E0，同池并报，不作门判据）

- 参照 = 原始 E0 的 ckpt-75005952.pt（步数 75,005,952，与链终点逐位同步）；E0 自己的 kit select-best 是另一个 ckpt（51257344，5.2525 s，15/16）。
- 读数：8-39（32）Δ̄ **−0.06875**，t95CI [−0.1238, −0.0137]，boot [−0.1200, −0.0175]，更快 24/32，双方无 DNF；方向对、两法 CI 排除 0，但 |Δ̄| 0.0688 < 0.084 s 实质门槛 ⇒ 未达门槛、并报不作判据。

### 1.5 G3 泛化（H → F，参照 = E0 匹配步数件，方向门 Δ̄ < 0）

| 腿 | 池 | n | Δ̄ | paired-t 95% CI | bootstrap 95% CI | 更快/慢 | DNF | 方向门 |
|---|---|---|---|---|---|---|---|---|
| G3-H | 128-191 | 64 | **−0.35938** | [−0.7681, +0.0494] | [−0.8144, −0.0456] | 47/15 | 参照 DNF@130（贡献 −0.1528；剔除后 −0.2098） | **PASS** |
| G3-F | 256-319 | 64 | **+0.24625** | [−0.2783, +0.7708] | [−0.2400, +0.7887] | 40/24 | 候选 DNF@287,@309；参照 DNF@262（剔除后 +0.3813） | **FAIL** |

- TS 末测（回归检查，非独立泛化）：E2 终点 5.3575 / 15-16（mean 6.3013，worst 15.0）vs E0 终点 5.36 / 16-16（mean 5.4975，worst 5.92）；名义快 0.0025 s，但均值差 0.80 s、尾部多 1 DNF，与 F 同向。
- 协议：H PASS 后合法访问 F；F FAIL ⇒ 该链在 F 池不泛化，不得用 F 结果回头调参后重称独立确认。

### 1.6 E0 对照有效性更正（推翻前一版结论，三条独立证据）

- 前一版：E0 与链运行时源码字节不同 ⇒ 原始 E0 非「同代码对照」⇒ 只能旁证。
- 更正（`evidence/runtime_drift_audit.py` + 重建 run `r37_wheel_e0_rebuild`）：
  - Q1：两次 run 的 kit_files.json 共 66 个共有键，63 逐位相同，3 个不同：`duck_rl/env.py`（0530cd4e→dfb93e35）、`lab/learn.py`（553dbb09→c9ca0382）、`train.py`（549b412d→78bb2bf9）；另 55 个 `tools/*` 只在链的 manifest 登记（新增非漂移）。
  - Q2：E0 运行期字节可从 git 历史恢复（commit b802e37ffc / c7dffa9db6 / df0bf80236），与 E0 manifest 逐位一致；逐 hunk diff 证明三处差异对 baseline 路径惰性（新增 `_substep_hook=None` 默认惰性；`ckpt_from_start`/`curriculum`/`CHAIN_STEPS` 在无 curriculum 时等价原路径）。
  - Q3：重建（同配方 config baseline.py、seed 741、init r17_w741）与原 E0 的两条 ts_eval.jsonl 在重叠步数点上 result/finished/mean/worst 全等（max|Δresult|=0.0；重建另产出 ckpt-75005952；训练态序列化字节不同、曲线才是行为判据），select-best 同为 ckpt-51257344 result 5.2525 15/16。注意快照口径：audit JSON 的输入是运行中快照（`e0_rebuild_ts_eval.jsonl` 94 行 / 33 共同点）；今日归档完整 run 曲线 99 行（`e0_rebuild_complete_ts_eval.jsonl`），与原始 E0 86 行有 **35** 共同步数，35/35 四项全等——两个口径都全等，只有共同步数计数不同（33 vs 35）。
  - 换回原始 E0 参照时三条腿数字逐 seed 相同 ⇒ 两个 E0 在评分口径等价；原始 E0 是有效对照。

### 1.7 先例与治理关联（同日早先已收口的五轮，K78 / CAMPAIGN1216-1，供一致性判断）

- CAMPAIGN1216-1（同日早先对 12-15/16 五轮的 GPT 裁决，K78）已给出治理原则：研究门（Research Gate，vs 冻结历史基线）与晋级门（Promotion Gate，vs 当前现役）分离；评估面板生命周期管理（训练池/开发选择池/晋级验收池/最终确认池；反复用于选择的面板不再是独立验证）；阈值/口径事前冻结、事后变更须登记 ORIGINAL_GATE/REVISED_GATE/THRESHOLD_DRIFT；
- 对 wheel-r37c 的裁决：CONFIRM 相对历史基线 bg_212 的 G2 PASS，但不确认现役晋级（vs 现役 CI 跨零、hidden 5.15 未刷榜）。

### 1.8 其他附件事实

- `r37_wheel_theta/g3-panels/paired_stats.json`：脚本 g3_stats.py 从 P0-FREEZE.md 读入判据常数并记录文件摘要（P0-FREEZE sha256 ea7d1226…）；t 分位数用二分法实现并与 scipy 交叉核对（差异 5.5e-17）。
- `g3_panels` 与 `g3_stats` 两条独立路径给出一致数字；DNF 在冻结口径计 15 s。
- 已登记但未动的门：G1（机制/角度/washout 保留率）未跑；无排位提交（未消耗官方额度）。

## 2. 要你评审的具体问题

1. **本轮收口裁决**：按 SOP §2 五项逐项给出；对「G2 PASS（主候选 vs bg_212）+ 第二腿并报 −0.0688（<0.084 门槛）+ G3-H PASS（t-CI 含 0 / boot 不含 0 并列）+ G3-F FAIL（+0.2463；剔除参照 DNF 后 +0.3813）+ TS 末测均值/尾部更差」给出总体定性（θ-curriculum 是否可称机制有效？是否只是一个在 S/H 池有优势、F 池不泛化的局部结果？）。
2. **预注册判据对照**：G2 主候选 PASS 是否成立？第二腿「未达实质门槛、并报」是否正确？G3 顺序（H→F）与「F FAIL 停止」是否被正确执行？有无被忽略的混杂（如 DNF 处理、best-16 与全量配对均值混用、washout 终局回退与 G1 未跑）？
3. **选择规则与选择偏置**：§6.5 稳健资格门冠军（TS 池选出，门池 +0.028 s、尾部更差）未过 G2；旧规则 select-best Δ̄ −0.1231 过门但未采用（未换预注册主候选）。对「预注册主候选 vs 事后选点」的处置是否正确？「TS 池选出的冠军在门池反向」是否构成对 TS 池选择能力的否证（或仅单例）？
4. **E0 对照更正**：Q1/Q2/Q3 三条证据是否足以认定原始 E0 为有效对照？「重建曲线逐位复现 + 三处差异对 baseline 路径惰性 + 换原始 E0 参照三腿逐 seed 相同」是否达到同代码对照强度？有无残留风险（例如训练态序列化非确定、60M eval 缺口、重建只覆盖到共同步数）？
5. **过度声明检查**：请指出本轮任何应修订的措辞（如「G2 PASS」「机制有效」「同代码对照」等），并给出应保留 OPEN 的假设。
6. **下一步与停机规则**：G3-F FAIL 之后，是否应停止 r37 链/θ-curriculum 推进、是否禁止任何新训练（目前授权状态：无新训练预算），下一步最小成本动作是什么（补 G1？只在更强基线/新 prereg 下重开？）？
7. **与 CAMPAIGN1216-1 的一致性**：本轮结论与同日 K78 的治理原则（Research Gate vs Promotion Gate、面板生命周期、G2 仅相对历史基线）是否一致？有无需要补充登记到 SOP 的规则？

## 3. 所引成品与哈希（仓内，供锚定）

- `r37_wheel_theta/P0-FREEZE.md` (sha256 ea7d12260f400b6d0fb07d8b98c414653639d5cf30d401f87ae94f956d6a11f4)
- `r37_wheel_theta/DESIGN-E1E2.md` (7176c8c019c7c3fda959a14adc5c008189a75af930e7b31ae4083691aadf1511)
- `r37_wheel_theta/E1E2-CHAIN-RESULT.md` (0d7a89537f9fdaff3fef48be3fc7034c6ef70f86023eee9e75cdf6b7c184a5e2)
- `r37_wheel_theta/g3-panels/paired_stats.json` (4886ff5f44cbf655e8d97e6baa48d192b73a8bd6585c39a665fd81e9f90d18ce)
- `r37_wheel_theta/evidence/runtime_drift_audit.json` (b53bc2e569c066e889d40c26eb1531520ff14d75ce07574233d69e4cdb58106d)
- `r37_wheel_theta/evidence/ts-curve/e0_rebuild_complete_ts_eval.jsonl` (6f8ac3629a07bdecec4677af4e21ad553d941a8042257934a6e2558a181497c6, 99 行完整重建曲线)
- `r37_wheel_theta/evidence/ts-curve/e0_original_ts_eval.jsonl` (51e489cbb952c3098f9086c8d0fe48ab59a7e30e3ddcbe49aed97cbd8fc51f9a, 86 行)
- `kb/K75-wheel-r37-chain-frozen-gate-pass-and-dual-reference-2026-12-12.md` (a06e56af9af71571259b66db8b5d17873ae277ac0be5b55a8c8851518b9a76e3)
- `kb/K78-2026-12-17-rounds-gpt-closeout-and-errata.md`（同日 CAMPAIGN1216-1 收口）
- `kb/SOP-round-close-gpt-2026-12-12.md` (d33df95774424dda278ca4bd00bf4c838b16d28c1855c277c0fc33a999174cea)
