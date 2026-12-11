# sprint-dg11r-official-2026-12-12 — 证据包

Sprint DG-11R（`w_smooth 0.05`，r48 热启动，MLX，60.37 min）官方提交回执 **+ 本地↔官方换算**的证据包。

## 包内文件

| 文件 | 内容 | 来源 |
|---|---|---|
| `base_472_855.json` | **r48 分母**：384 种子（472–855）逐种子 `{t, fin, falls}`。move `mv_309871ec9f73`（= 官方 attempt `dk3btg8dotam` 所用策略的同一份权重字节） | ghb-win 面板，16 个 24 种子 chunk |
| `dg11r_58753024.map.json` | **DG-11R 候选**：同一 384 种子、同一台机、同一 chunk 划分下 `ckpt-58753024.onnx`（导出点）的逐种子 `{t, fin, falls}` | 同上，同一台 ghb-win |
| `tools/tomap.py` | chunk JSON → `{seed: {t, fin, falls}}` 映射 | 本机 |
| `tools/panelcmp.py` | 配对比较器：board（16 chunk × best-12/24 的均值）、逐 chunk bootstrap CI、逐种子中位差/IQR、跌倒与未完赛计数 | 本机 |
| `tools/pull_panels.sh` | 从 ghb-win 拉回 chunk 产物 | 本机 |

`MANIFEST.sha256` 覆盖以上全部文件（不列自身）。

## 复算

```bash
# 逐 chunk board + 配对 CI + 逐种子中位差
python3 tools/panelcmp.py base_472_855.json dg11r_58753024=./dg11r_58753024.map.json
```

实测输出（2026-12-12）：

```
reference: base_472_855.json n=384 board=2.244
  dg11r_58753024  board 2.213 (ref 2.244) d=-37.9ms mean=-38.3ms CI[-41.0,-35.6] SIG
                 | per-seed med -41.0ms IQR[-51.0,-28.7] | chunks better 16/16
                 | falls 424 (ref 273) | unfinished 0
```

## 口径（不可省略）

- **board** = 16 个 chunk 的 best-12-of-24 均值的均值（官方 best-12/24 同构）；**逐种子中位差**才是检出统计量
  （best-half 截尾会把整体平移压到约 0.4×，见 `docs/decisions/2026-12-11-sprint-post-A3-gates.md` 附录）。
- **falls** = 384 个种子上跌倒**事件总数**（不是 DNF 数）；`unfinished` = 未完赛种子数，DG-11R 为 0。
- 面板机器 = **ghb-win**（192.168.31.187）；与 Mac 本地 TS 数值不可跨机比较（跨机规则：候选与分母必须同机）。
- 472–855 是**确认带**：DG-11R 的 in-loop 选点在 seeds 100–115，与本带不相交 ⇒ 面板读数不含同种子选择泄漏。
