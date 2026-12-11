# sprint-dg11r-official-2026-12-12 — 证据包

Sprint DG-11R（`w_smooth 0.05`，r48 热启动，MLX，60.37 min）官方提交回执 **+ 本地↔官方换算**的证据包。

## 包内文件

| 文件 | 内容 |
|---|---|
| `base_472_855.json` | **r48 分母**：384 种子（472–855）逐种子 `{t, fin, falls}`，move `mv_309871ec9f73`（= 官方 attempt `dk3btg8dotam` 所用策略的同一份权重字节） |
| `dg11r_58753024.map.json` | **DG-11R 候选**：同一 384 种子、同一台机、同一 chunk 划分下 `ckpt-58753024.onnx`（导出点）的逐种子 `{t, fin, falls}` |
| `tools/boardstats.py` | **统计量明确的比较器**：同时给出官方同形统计与 pooled 统计、配对逐种子统计、16 panel bootstrap CI |
| `tools/panelcmp.py` | 战役原比较器（保留供对照；**其 `board()` 是 pooled 统计，见 §口径**） |
| `tools/tomap.py` | chunk JSON → `{seed: {t, fin, falls}}` 映射 |
| `tools/pull_panels.sh` | 从 ghb-win 拉回 chunk 产物 |
| `boardstats_output.txt` | 上面命令的实测输出 |

`MANIFEST.sha256` 覆盖以上全部文件（不列自身）。

## 口径（关键：两种“板分”不是一回事）

- **shaped（官方同形）**：16 个 panel 各自的 best-12-of-24 均值的均值。**这是官方指标的估计量**
  （一次提交 = 24 个隐藏种子，分数 = 最快 12 个的均值）。**local→official 换算只能用这个。**
- **pooled**：384 个种子里**最快 12 个**的均值。**不是官方指标**，也不无偏：它在 384 个种子里挑 12 个，
  读数偏快，并把整体平移压到 0.78×（DG-11R 实测 −30.3 ms，正确的 shaped 值是 −38.3 ms）。
  战役原比较器 `panelcmp.py` 的 `board()` 打印的就是这一支 ⇒ **它的绝对板分数不能拿去换算**
  （但它的 per-panel 差、bootstrap CI、逐种子中位差是对的）。

## 复算

```bash
python3 tools/boardstats.py base_472_855.json dg11r_58753024=./dg11r_58753024.map.json
```

实测输出（`boardstats_output.txt`）：

```
reference: base_472_855.json  n=384
  shaped board (official-shaped) 2.2701   pooled best-12-of-384 2.2437
  dg11r_58753024
    shaped board 2.2318  (ref 2.2701)  delta -38.3 ms (median per-panel -37.9)
    bootstrap 95% CI over 16 panels [-41.0, -35.6] ms   panels better 16/16
    paired per-seed: median -41.0 ms  mean -40.2 ms  IQR [-51.0, -28.7]  better 376/384
    pooled best-12-of-384 2.2134 (ref 2.2437)  <- NOT the official metric
    falls 424 (ref 273)   unfinished 0
```

## 换算（同一策略字节两侧都有数）

| 策略 | 本地 shaped（384 种子） | 官方（24 隐藏种子） | 官方 − 本地 |
|---|---|---|---|
| r48 锚点 `mv_309871ec9f73` | 2.2701 | 2.270 | **−0.1 ms** |
| DG-11R `mv_1eb43cdeffba` | 2.2318 | 2.233 | **+1.2 ms** |

⇒ **本地 384 种子面板对官方分数无偏（|offset| ≤ 1.2 ms）**。按 r48 锚点外推 2.2317，实测 2.233（误差 1.3 ms）。

## 其它口径

- **falls** = 384 个种子上的跌倒**事件总数**（不是 DNF 数）；`unfinished` = 未完赛种子数，两臂均为 0。
- 面板机器 = **ghb-win**（192.168.31.187）；与 Mac 本地 TS 数值不可跨机比较。
  （已核：Mac 与 ghb-win 对 seeds 472–495 的 r48 逐种子逐位一致，两边 panel 分数都是 2.271。）
- 472–855 是**确认带**：DG-11R 的 in-loop 选点在 seeds 100–115，与本带不相交 ⇒ 面板读数不含同种子选择泄漏。
- **部分平移会被指标压缩**（注入 +30 ms 到每 panel 的 12/24 个种子：shaped 板分只 +10.0 ms ≈ 0.33×；
  24/24 全体注入则 +30.0 ms 不压缩）⇒ 面板板分回答“能不能赢榜”，逐种子中位差回答“到底快了多少”。
