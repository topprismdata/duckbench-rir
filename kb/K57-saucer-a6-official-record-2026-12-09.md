# K57: Saucer a6 官方登顶 65.86 rpm（2026-12-09）——新工件（不是 a5 重投），但尾部风险被 best-12/24 口径截断

> 追记 2026-12-10：本条**补登记**一次此前只存在于 `r29/decisions.tsv` 与 `r29/saucer-gate-a6/`
> 的官方提交（世界纪录级）。KB 与 KG 此前均无该回执 ⇒ `kb/PLAN.md` 的 Saucer 行一度写成
> 「65.3576 rpm，曾第 1，现第 2」（a5 的旧口径），与 live 榜位矛盾。2026-12-10 核对 live：
> 记录持有者 = @topprism 65.86 rpm。

## 1. 官方回执

| 项 | 值 |
|---|---|
| attempt | `d3d1t889953h`（move `mv_c2c27f5d7b3a`） |
| 官方结果 | **65.86 rpm**（best 12 of 24 runs） |
| 榜位 | **#1 of 6**，better than 92% of 25 attempts（live 页面写明 "set a new record"） |
| 提交时点 | 2026-12-09T00:39:18Z（`r29/decisions.tsv` closeout 行） |
| 模型 / 工时 | lm-studio/Qwen4-35B-A3B-oQ4e-mtp · 6 h 49 min · M1 Max MacBook Pro |
| 榜 #2 | @quacker-yyc 65.45 rpm（attempt `wo3irn6n1phs`，better than 88% of 25 attempts） |

同一工件的重复提交 `2uhyzi9x4z92` 与前一条平局，按早提交者胜 ⇒ 落榜（not on board）。
`kb/PLAN.md` 的 Sprint / Wheel 行也补了 live 口径：名次是**提交时**的名次（Sprint 当时 11 个
attempts，现 84 个，我的提交优于其中 45%；Wheel 优于 12 个中的 16%），当前记录分别是
2.17 s @quacker-yyc 与 4.53 s @quacker-yyc。

## 2. 前置门（预注册，双池 PASS）

配对 bootstrap vs **冻结** a5（K43 口径：best_half Δ ≥ 0.10 rpm 且 95% CI 下界 > 0，两池都过）：

| 池 | a6 | a5 | Δ | CI95 | wins | 判定 |
|---|---|---|---|---|---|---|
| S (8–39) | 65.924 | 65.408 | +0.516 | [0.156, 0.859] | 25/32 | PASS |
| H/F (640–703, 768–831) | 66.003 | 65.437 | +0.566 | [0.414, 0.717] | 97/128 | PASS |

门槛取 K43 预注册的 best_half + CI（K53：不事后移动门柱）；K43 更严的 mean ≥ 0.10 一行在 H/F
池会 FAIL —— 这一点在门判定前就已写明，不是事后追认。

## 3. 工件身份与预测

- 工件 = `r37_saucer_a6` 导出的 ckpt-395796480（sha `14cab44b…`，**≠ a5 的 `f7fd7fc8…`**）⇒
  是新工件，不是 a5 重投（PLAN P0：不重新提交相同工件）。
- 本地 TS（144 次评估）best = **65.881**；in-loop TS 65.402 → 65.881。
- 提交前预测：官方 ≈ **65.87–65.92 rpm**（按 K43 的乐观偏差 0.05–0.08 折算）⇒ 实际 **65.86**，
  **略低于预测带下沿 0.01**。预测与实测的偏差记在这里，不改写预测。

## 4. 尾部风险（口径依赖，必须随记录一起读）

a6 在 H/F 池**更两极**：mean Δ = **−0.557**（a6 62.537 < a5 63.094），原因是低分簇更多
——30 rpm 以下 6 个（a5 4 个）、50 rpm 以下 9 个（a5 4 个），底四分位均值 53.23 vs 57.13
（−3.90）；但**该尾部之上**百分位 10–100 全部 +0.40…+0.84，top-half 均值 +0.57、中位数 +0.415，
且跌倒更少（81 vs 82）、单次最差更高（14.58 vs 14.12）⇒ 退化是低分簇，不是极端尾部跌倒。
官方 best-12/24 口径**截断下尾**，所以 a6 更强的上半分决定分数。⇒ **该纪录在截尾口径下成立，
在含全部 24 次运行的均分口径下 a6 弱于 a5**（K43 的 mean 门在 H/F 池 FAIL 即此意）。

归因caveat：a6 代码态相对 a5 唯一 Saucer 路径变更是 `ACT_CLIP=5.0` 动作钳制（`kb/K47` 的 Steps
泄漏），评估为对 Saucer 惰性（动作有界、a5 去掉后稳定、a6 曲线在 90% 处平滑），门结论带此caveat。

## 5. 证据

| 文件 | sha256 | 用途 |
|---|---|---|
| `r29/saucer-gate-a6/gate-S.json` | `0fc4e4485d4271ae128bc2420348dca9ba8858c84c66a0ecfb319c2aa4860656` | S 池门结果（含 bootstrap B=20000、seed 42） |
| `r29/saucer-gate-a6/gate-HF.json` | `0eaa7eda00c405d13e7e0edeb66df55019412cd146b2bb934b80b7ca9ee6306a` | H/F 池门结果 |
| `r29/saucer-gate-a6/README.md` | `16f543a038dafc485c1b1e3a963951598d42a8d92fbce104072920ccaef3d56f` | a6 结果、预测带、尾部逐种子分布 |
| `r29/decisions.tsv` | `b75dccba55bc9e679cd29ca08a43f5cf94cd468cda51fb163a1408b7053c4418` | 提交回执行（attempt id、move id、重复件） |

## 6. 失效条件

1. 该纪录会被后续提交取代（live 核对时点 2026-12-10；榜位是快照，不是永久事实）。
2. 若官方口径从 best-12/24 改为含全部 24 次的均分，a6 在 H/F 池**弱于** a5 ⇒ 本条的
   「更强」结论按口径失效（见 §4）。
3. 若 `ACT_CLIP=5.0` 的惰性评估被推翻，a6-vs-a5 的门比较（以及据此的提交决策）需重做。
4. 权重未发布（未加 `--publish-weights`）⇒ 隐藏种子无法复算，官方分数不可独立下载核对。
