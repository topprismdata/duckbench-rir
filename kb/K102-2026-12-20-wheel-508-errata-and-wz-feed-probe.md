# K102 · Wheel 5.08 归属 errata、零训练 wz-feed 单变量探针与 5.08 权重 S 池诊断（2026-12-20）

> 来源实验目录：`experiments/wheel-wz-feed-probe-2026-12-20/`（结果 `RESULTS.md`、原始 panel JSON、
> 程序/提交件、`audit/` 下五步自审脚本与证据）。
> 本轮纪律：零训练、零提交、零预算；探针用隔离 `DUCKBENCH_HOME` + `DUCKBENCH_NO_UPLOAD=1`，不写仓库 home；
> 不改任何已登记文件的字节（所有更正以本层 append-only errata 记录，SOP v2 §7.5）。

## 0. 结论（三句话）

1. **5.08 榜面权重归属此前多处写错**：榜面 `lko98p6zbtvt` 5.085 s 的权重是 **`r37_wheel_chain_champ`**
   （`ckpt-44007424`，`mv_d1c7ce1fb098`，2026-12-08 session，minutes 81.85），**不是** `ckpt-75005952`，
   **也不是** 12-12 链提交的 `mv_77d03d9cbfbc` / `ckpt-41500672`（minutes 82.91，从未上板）。
   当前树可由 `ckpt-44007424.onnx` 确定性地重建出同一 `policy.mlp.bin`（`d1c7ce1fb098…`）。
2. **0.5 s 差距不能靠结构性/feed 移植免费补上**：把 quacker 的 `wz` 航向保持 feed 单变量贴到 5.08 权重
   的 `run` 节点上，在 0–7 / 8–39 / 40–71 三面板一致变慢（8–39 5.159→5.326；40–71 5.130→5.268），
   且完赛率下降（8–39 31→27，40–71 32→27）。该假设针对「贴到本 move 上」被否证；
   feed 是否有益需 move 训练时就带 feed（OOD 混杂，K A2b 同型）。
3. **5.08 权重在 S 8–39 的诊断再测**（此前 NOT_MEASURED）：best-16-of-32 = **5.15875**，31/32 完赛
   （seed 20 DNF）。与既有 S 面板并排：r37c 5.1375（双方完赛 Δ −0.040 s，CI 跨 0）、
   `ckpt-75005952` 5.21125、bg_212 5.28125。**诊断用途**：S 池已按 K79 生命周期登记为已使用研究验收池，
   不用于独立确认。

## 1. append-only errata：5.08 榜面归属（取代旧表述）

被取代的原文（字节未动，sha256 均为已登记值）：

| 文件 | 行 | 原表述（摘要） |
|---|---|---|
| `experiments/wheel-baseline-2026-12-16/RESULTS.md`（sha `79c1dd87…`） | L14、L16、L37 | 「vs r37 链 ckpt-75005952（现役榜面权重，5.08 s）」「5.08 = r37 链」「榜面保持 r37 链 5.08」 |
| `kb/K77-…-campaign-results-cliff-wobbly-wheel-sumo.md`（sha `3247bc55…`） | L34、L36 | 「ckpt-75005952（榜面权重 5.08）」「榜面保持 r37 链 5.08」 |
| `kb/K78-…-rounds-gpt-closeout-and-errata.md`（sha `bb597844…`） | L42 | 「wheel r37 链（5.08 #3）」 |
| `kb/K79-…-wheel-r37-gpt-closeout-errata-and-fpool-decomposition.md`（sha `292ae955…`） | L45 | 「现役 wheel 策略保持 r37 链榜面（5.08 #3）」 |
| `duck-rl/docs/campaign-2026-12-16-rounds-gpt-consult-packet-v1-2026-12-17.md`（sha `cb1e6516…`） | L74、L76 | 同上两条 |

**修订归属（本层生效）**：5.08 榜面尝试 `lko98p6zbtvt` = 旧仓 `submissions/r37_wheel_chain_champ/`
（`submission.json` sha `c0c51714…`，`moves[0].pin = mv_d1c7ce1fb098`，`policy.mlp.bin` sha `d1c7ce1f…`，
`policy.mlp.json` sha `e0fd3963…`，`train.onnx = ckpt-44007424.onnx`，`train.minutes = 81.85`，
`train.session = r37_wheel_chain-20261208-103313`）。`ckpt-44007424.onnx`（新旧两仓同字节，sha
`a09804e9…`）经 `duck-rl/tools/to_mlp.py` 在当前树重建 → `policy.mlp.bin` `d1c7ce1f…` / `policy.mlp.json`
`e0fd3963…`，与旧 champ 件逐字节相同（`.pt` 哈希新旧不同 `aa0ac746…` vs `55201c47…`；行为身份以 ONNX/
重建输出为准，同 K102 §5 的 R2 审计要点）。

三枚候选互不相同，不得混用：

| 候选 | 来源 | pin | S 8–39 best-16 | 官方 hidden | 是否上板 |
|---|---|---|---|---|---|
| 5.08 champ（本层修订归属） | 12-08 `r37_wheel_chain_champ`，ckpt-44007424，81.85 min | `mv_d1c7ce1fb098` | 5.15875（31/32，本轮诊断） | 5.085（best-12/24） | 是（#3） |
| 12-12 链提交 `r37_wheel_chain` | 12-12 session `r37_wheel_chain-20261212-181031`，ckpt-41500672，82.91 min | `mv_77d03d9cbfbc` | 5.1113（K75 旧规则 select-best，同权重） | — | 否 |
| `ckpt-75005952`（12-16 面板参照） | 12-12 链 75M 终点（K75 G2 主候选） | `mv_00d88cc78b80` | 5.21125* | — | 否 |
| wheel-r37c | 12-16 续训，init ckpt-41500672，+20 min | `mv_338fb2270396` | 5.1375 | 5.15（未上板） | 否 |

*`r37_wheel_chain` 面板（`experiments/wheel-baseline-2026-12-16/g2-vs-r37/panel-r37chain-S-20261216-040732-2824cb.json`）
实际评估的是 `sub-r37chain/policy.mlp.bin`（sha `00d88cc7…`，`source_onnx_sha256` = `4416e0ad…` =
`ckpt-75005952.pt`），即 **ckpt-75005952**，不是 12-12 提交件 `mv_77d03d9cbfbc`，也不是榜面 5.08 权重。

**次级 errata（元数据拷贝残留，不影响评估结论）**：`experiments/wheel-baseline-2026-12-16/` 下
`sub-r37chain`、`sub-wheel-r37c`、`g2/sub-bg_212` 三个 `submission.json` 的 `train.onnx` 都写成
`<local>/r37_wheel_chain/ckpt-41500672.onnx`、`label=r37_wheel_chain`；实际评估权重由各自
`policy.mlp.bin` 的 pin 决定（`00d88cc78b80` / `338fb2270396` / `4dbd502349ee`）。这三个文件是已登记
sha256 的 panel 输入，**不改字节**，以此行记录。同理 r37 链 S 面板 best-16 = 5.21125（旧的「vs r37 链
ckpt-75005952」比较实际是 vs 此件）。

**不改变的结论**：r37c 的公开回执（hidden 5.15 s、not on board）、K78/K79 的治理裁决（r37 链 STOP、
不新训/不提交）、wheel-r37c G2 vs bg_212 的门读数（−0.1756 s，CI 不含 0）均不受影响；被更正的是
「哪枚权重在板上」的归属与「面板参照物 = 榜面权重」的标签。

## 2. 零训练 wz-feed 单变量探针（本轮新测量）

**设计**：基线与处理共用同一重建的 5.08 权重（`policy.mlp.json`/`policy.mlp.bin` 逐字节相同，
pin `mv_d1c7ce1fb098`）与同一 program（`run` + `recover`，`vx 0.19`）。唯一变化 = `run` 节点加
quacker 的 `set.launch_heading = heading` + `feed.wz = clamp(1.5*wrap(launch_heading - heading), -0.45, 0.45)`
与 `vars.launch_heading = 0`（quacker duckscript 的 wz 行原样；未加 body_0..4，我们的 move 是
walk-stand 不能收）。`program-base.json` sha `afc33d44…`，`program-treatment.json` sha `b7bc3b0c…`。
隔离运行：`DUCKBENCH_NO_UPLOAD=1 DUCKBENCH_HOME=/tmp/wheel_wz_probe/home2`（官方 CLI `simulate wheel`，
零训练零提交）。

**三面板读数**（best-half-of-n 时间；`Δ` = treatment − base；配对 95% CI = 逐种子差 t 区间）：

| 面板 | base | treatment | Δ̄（全种子，含 DNF=15） | 双方完赛 Δ̄（n） | 完赛 base→trt | falls base→trt |
|---|---|---|---|---|---|---|
| 0–7（练习） | 5.155 | 5.505 | +1.560 [−0.988, +4.108] | +0.494 [+0.047, +0.942]（7） | 8→7 | 8→4 |
| 8–39（S） | 5.159 | 5.326 | +1.409 [−0.004, +2.823] | +0.245 [+0.101, +0.390]（26） | 31→27 | 16→20 |
| 40–71 | 5.130 | 5.268 | +1.576 [+0.388, +2.765] | +0.381 [−0.272, +1.034]（27） | 32→27 | 16→21 |

- 三个面板方向一致：treatment 更慢、更多 DNF（S：DNF 1→5；40–71：0→5）。双方完赛配对在 S 上仍显著更慢
  （+0.245 s，CI 不含 0）。
- 确定性复跑（S 8–39 两臂各重复一次）：逐种子结果完全相同。
- 解释边界：该策略以 `wz = 0` 训练（OOD 控制信号），且库 move 卡实测该 walk-stand move `wz≠0` 平地
  4/4 摔——结果是「**把 wz 航向保持贴到现役 5.08 move 上**」被否证，不否证「move 带 feed 训练」的收益。

## 3. 5.08 权重的 S 8–39 诊断（此前 NOT_MEASURED）

base 面板（同一重建 5.08 权重，无 feed）：best-16-of-32 = **5.15875**（显示 5.159），31/32 完赛，
seed 20 DNF（worst 15.00）。与既有 S 面板并排（同一 32 种子；Δ = candidate − base_508）：

| 候选 | best-16 | 完赛 | 双方完赛 Δ̄（31 种子） | CI |
|---|---|---|---|---|
| base（5.08 champ 重建） | 5.15875 | 31/32 | — | — |
| wheel-r37c | 5.1375 | 32/32 | −0.040 | [−0.123, +0.043] |
| ckpt-75005952（12-16 面板参照） | 5.21125 | 32/32 | +0.017 | [−0.048, +0.082] |
| bg_212（r17_w741） | 5.28125 | 32/32 | +0.130 | [+0.034, +0.225] |

（全种子口径含 base 的 seed 20 DNF：Δ 分别 −0.334 / −0.275 / −0.158，CI 均跨 0——DNF 让均值差被单种子主导。）
**用途限定**：S 8–39 已在 K79 §5 登记为已使用研究验收池，本轮仅作诊断，不构成任何独立确认；
「r37c 相对真实 5.08 权重的增益」在双方完赛上不显著（n=31）。

## 4. 对下一步的含义（非授权）

- 同 move 多节点（A1 原提案）已于 2026-12-20 R4 自审撤回；wz-feed 贴装（本层）亦被否证。
- 真正剩余杠杆需要**新训练 move**（不同命令空间/带 feed 训练），而 K79 的 r37 链 STOP / 无新训练授权
  仍生效：新训练须新授权 + 新预注册。`EXC:multinode`（节点拆分/异权重拼接）要求重开条件
  「有状态分布训练支持」，不得默认开训。
- 5.08 权重 `mv_d1c7ce1fb098` 现在可由当前树确定性重建（`ckpt-44007424.onnx` → `to_mlp.py`），
  重建副本已归档于本实验目录 `policy/`（`.bin` 被 gitignore，sha256 见 RESULTS 与 `policy/policy.mlp.json`）。

## 5. 自审摘要（同实现者自审，非独立复核）

- R1 数字：`audit/audit_r1.py` 45/45、`audit/audit_r2.py` 38/38 通过（含 5.08 attempt 的 best-12-of-24
  重算、四候选 pin/bytes 核对、三面板种子带扫描 320–383 = 0、quacker/shpq 结构）。
- R2 代码/工件：F2-1 5.08 权重可由当前树重建（已证）；F2-2 .pt 跨 run 哈希不同但 .onnx 相同（行为身份
  以 ONNX/输出为准）；F2-3 panel submission 元数据残留（记录于 §1，不改已登记件）；F2-4 自审脚本恒真断言
  已修正。
- R3 口径：F3-1/F3-3 5.08 归属错（本层 §1 更正）；F3-2 「40–71 未暴露」错误（K25/旧 home 证已消费；
  本轮 40–71 为诊断复测，不用于确认）。
- R4 结论强度：A1 同 move 多节点探针撤回；wz-feed 探针（本层 §2）结果为负。
- R5 可复现：探针逐种子确定性复跑一致；S 池 baseline 与 R2 脚本重跑一致；仓库既有改动未触碰。

## 6. 产物与验证

- 实验目录：`experiments/wheel-wz-feed-probe-2026-12-20/`（`RESULTS.md`、`panel-*.json` 8 个、
  `program-*.json`、`submission-*.json`、`policy/`、`audit/`）。
- 探针 run_id：base 0–7 `20261220-112349-63fa84` / trt `20261220-112351-b45619`；
  S base `20261220-112354-8913a7` / trt `20261220-112357-992498`；
  40–71 base `20261220-112401-b7e406` / trt `20261220-112404-5a59bb`；
  S 复跑 base `20261220-112407-262de7` / trt `20261220-112410-09c382`。
- 自审脚本：`audit/audit_r1.py`、`audit/audit_r2.py`（路径已 rebase 到实验目录）。
- 本层不改 K75/K77/K78/K79/RESULTS/consult packet 字节；勘误以本篇 + KB `REVISES` 边生效。
