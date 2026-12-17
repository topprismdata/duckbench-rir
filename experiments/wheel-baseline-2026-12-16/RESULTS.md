# wheel 赛道（2026-12-16）— wheel-r37c 续训，G2 过门，提交

## 轨迹
- 初发 wheel-base16（baseline warm start）→ 2.5min 停（advisory：应从 standing best 续训）
- **wheel-r37c**：configs/wheel/baseline.py + `--init r37_wheel_chain/ckpt-41500672.pt`（r37 best 5.1475），
  20 min，seed 1201
  - TS 100-115：choice best 8/16 = 5.21 s（mean 5.35，worst 5.60，16/16 完赛）；全程未破 5.21

## 冻结 G2 门（seeds 8-39，32 配对，best-16-of-32，参照 bg_212 = r17_w741）
| 臂 | best-16-of-32 | 完赛 | 配对 Δ̄ vs bg_212 | t95CI | 裁决 |
|---|---|---|---|---|---|
| bg_212（参照） | 5.2812 | 32/32 | — | — | — |
| **wheel-r37c**（ckpt.pt） | **5.138** | 32/32 | **−0.1756** | [−0.2193, −0.1319] | **PASS** |
- vs r37 链 ckpt-75005952（现役榜面权重，5.08 s）：Δ̄ −0.059，CI [−0.1287, +0.0112] 未过门但
  best-16 改善 **−0.074 s**（5.138 vs 5.2112）；26 快 5 慢
- 对账：榜面 5.08 条目 lko98p6zbtvt（"1 h 22 min"）= r37 链（train_s 82.2 min ✓，权重未公开 pull 不了）

## 提交
- `duckbench submit wheel duck-rl/submissions/wheel-r37c/submission.json`
- 预期：榜面 best-12-of-24 hidden 从 5.08 改善 ~0.07s（仍落后 #1 4.53/#2 4.60）

## 提交回执（wheel-r37c，attempt h6yclfb3kvkv）
- **hidden 24 seeds：5.15 s**（24/24 完赛，worst test run 23 = 5.94 s）——best-12-of-24
- **"rank: not your best attempt on this challenge, so not on the board"**
  → 我们的最佳仍是 r37 链 5.08 s（榜 #3）；本轮未上板
- 余 19 ranked submissions/日 on wheel
- **教训**：本地 S 池 best-16 改善 −0.074 s（5.138 vs 5.2112）未转化到 hidden 池（5.15 vs 5.08）——
  两池差 ~0.1s 量级，单次 20 min 续训的小改善在 hidden 噪声内

## 口径勘误（2026-12-16）
- 前述「TS 100-115 全程未破 5.21」是**开发/选择池**读数，不是 decision metric
- 按 K75：decision metric = 冻结门 G2（seeds 8-39, best-16-of-32, 参照 bg_212）
  → wheel-r37c **5.138**（Δ̄ −0.176, CI 上界 −0.132, 31/32 faster）**PASS**，
  优于 r37 的 G2 候选 5.2112（Δ̄ −0.117）——**本地决策口径是真实改善**
- 榜面实测否定了该改善的转化：hidden 24 = **5.15**（> 现役 5.08）→ not on the board
  → 结论：本地 G2 改善（−0.07~−0.14s）落在 hidden 池 ~0.1s 的跨池差/噪声内；
    最终裁决以官方 hidden 回执为准，榜面保持 r37 链 5.08（#3）
