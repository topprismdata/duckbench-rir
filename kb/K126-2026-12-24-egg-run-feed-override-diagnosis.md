# K126 — Egg Run 零训练诊断：R1 单变量被 `feed.vx` 覆盖；修正后零训练 hard 12.5/32 → 29/32（2026-12-24）

**条目类型**：零训练诊断 + 根因订正。**依据**：`experiments/egg-run-2026-12-24/DIAGNOSIS.md`（含 16 份 eval summary 与 4 个候选副本）；
上一手记录 `4a50e264`（kit port + CTRL/R1 60 min + 提交 `2pwuitaczs52`）。**诊断阶段零训练、零提交**；其后 owner 授权两次零训练提交（候选 B feed038、候选 A dyn），见下「提交记录」。

## 结论

1. **R1 的单变量未到策略**。`configs/egg-run/r1_vx45.py` 声称唯一变量是 `RAW_COMMAND go vx 0.3 → 0.45`，但
   `programs/egg-run.json` 的 `go.feed.vx = "0.3"` 经 `SkillLayer.feed`（`duck_rl/program.py:459-461`，`fed_now=True`，
   `program.py:504` `c[:] = self.fed if self.fed_now else move.command`）**无条件覆盖** raw host 的 `command`；
   策略观测 `obs[48]` 恒为 0.30。把 `submission.json` 的 `command.vx` 在 0.30/0.50/0.55/0.60/0.65 间改，
   对 hard（200-215）全部 12.5/32，**32/32 局 traj_sha256 逐字节相同**。R1 与 CTRL 的训练/观测同构 →
   `2pwuitaczs52` 是 0.30 档的基准策略，R1 的「速度上限」假设**未被检验**（不是被证伪）。
2. **修正 feed 后速度上限假设方向成立（零训练、权重不变）**。对 `house:hard`（seed 池 200-215，各 32 局）：

   | 变体 | hard 200-215 | hard 0-31（fresh） | 备注 |
   |---|---|---|---|
   | 原提交（feed 0.30 / command 0.45） | 12.5/32 (0.391) | — | easy/medium 均 1.000 |
   | `feed.vx="0.15"` | 2/32 | — | 太慢，30 局 rival_finished |
   | `feed.vx="0.38"` | **29/32 (0.906)** | **58.5/64 (0.914)** | 峰；easy 0.906 / medium 0.906 |
   | `feed.vx="0.42"` | 26/32 | — | |
   | `feed.vx="0.45"` | 25/32 | — | 与 R1 原意图同值 |
   | `feed.vx="0.48"` | 22/32 | — | |
   | `feed.vx="0.52"` | 9/32 | — | 崩 |
   | `feed.vx="0.56"` | 7/32 | — | |
   | `feed.vx="0.65"` | 0/32 | — | 32/32 cracked |
   | 删 `feed.vx`，`command.vx=0.38` | 29/32 | — | 与 feed 0.38 相同 → 根因确认 |
   | 删 `feed.vx`，`command.vx=0.45` | 25/32 | — | 同 feed 0.45 |
   | 动态 `clamp(0.60-0.5*egg_off,0.28,0.60)` | **26/32 (0.812)** | **60/64 (0.938)** | easy 0.938 / medium 0.922 |

3. **TS 1.000/64 与 ladder 1–24–2 的落差来源**：训练 eval 只打 easy+medium（`EVAL_OPPONENTS=None` 继承二档 OPPONENT），
   两档对 0.30 档已满分；ladder 对手强度≈`house:hard`（sprint-raw@1，vx 0.65 + `0.65-0.6*egg_off` 护蛋），
   原提交对 hard 0.391 与 ladder 1–24–2 一致。
4. **config/program 文档的前提是错的**：`baseline.py` / `r1_vx45.py` docstring 都写「the go feed … is inert on a raw move
   (the command block pins it)」——实际相反（feed 覆盖 raw command）。同样问题影响所有 raw-host + program feed 的配置。

## 提交记录（2026-12-24，owner 授权；零训练）

- **候选 B（feed038，`go.feed.vx="0.38"`，权重不变）** → `duck-rl/submissions/egg-feed038/submission.json` 提交，entry `j1n4jo4rzuwq`（@topprism v5），首 4 局 rating **1397**（1–3–0：胜 Arena medium 5–1；负 @emil-lio 2–4、@quacker-yyc 0–6、@scrooge 2½–3½）。回执 `experiments/egg-run-2026-12-24/submit-receipt-feed038-20261224.json`。
- **候选 A（dyn，`go.feed.vx="clamp(0.60 - 0.5 * egg_off, 0.28, 0.60)"`，权重不变）** → `duck-rl/submissions/egg-dyn/submission.json` 提交，entry `zujkg2v9sifx`（@topprism v6），首 4 局 rating **1382**（1–3–0：胜 Arena medium 5–1；负 @scrooge 1–5、@emil-lio 2–4、@quacker-yyc 1–5）。回执 `experiments/egg-run-2026-12-24/submit-receipt-dyn-20261224.json`。
- **平台状态异常（2026-12-24 12:1x UTC 复核 `/api/entries/*` 与 `/api/pvp/egg-run/leaderboard`）**：`zujkg2v9sifx`（dyn）与 `j1n4jo4rzuwq`（feed038）均为 `retired`（status_note: replaced by a newer entry），而榜单与被 /api/players/topprism 标为 `current` 的却是旧 entry **`njz57x89dwxu`（@topprism v3，sprint-raw@1，rating 1239，3–525–15，543 场）**，它自 08:46 UTC 起恢复每小时 daily 对局（08:46/09:46/10:46/11:46）。两次提交的 placement（4 场各）已入 rating，但当前无活跃新 entry；无公开 API 可把 v5/v6 重新置为 current（activate/promote 路由 404）。**未第三次提交**（避免盲重试；如需强制新 active entry，再提交一次会生成新 version，但是否又被 v3 回退未知，需 owner 决定）。
## 建议（诊断阶段；候选 B 其后已由 owner 授权提交）

- **立即可用的零训练候选**（仅 owner 授权 C9 + 新 entry 替换 `2pwuitaczs52`）：
  - 候选 A（dyn）：`program.json` `go.feed.vx = "clamp(0.60 - 0.5 * egg_off, 0.28, 0.60)"`，权重不变。0-31 hard 60/64、200-215 hard 26/32，easy/medium ~0.93。
  - 候选 B（feed038）：`go.feed.vx = "0.38"`。0-31 hard 58.5/64、200-215 hard 29/32。
  - 风险：`house:hard` 是本地代理，官方 ladder 对手池未知；提交即替换 entry。
- **若开训练**：先修 feed/command 语义（避免空变量），`EVAL_OPPONENTS` 加 `house:hard`（否则选带测不出好坏），
  以修正后的 program 为基做单臂 60 min（预注册门，fresh 池三档），过门再提。
- 诊断阶段未改 `2pwuitaczs52`；其后按 owner 授权仅提候选 B（`feed.vx=0.38`），候选 A（dyn）未提。

## 局限

- 仅本地 TS eval；未做官方 ladder 实测（需提交）。
- 零训练结果只针对已训权重（steer-walk@1 暖启 + R1 60 min）。若真正按 vx 0.38/护蛋 feed 训练，最优值可能不同，
  且训练奖励尺度（`fin_rate_self` 项）会改变。修复后的训练交互未测。
- CTRL 与 R1 训练步数不同（14.19M vs 30.37M），只确认了「策略输入命令相同」这一关键等价性，未逐 episode 核账。
- `house:hard` 为本地代理；ladder 对手行为可能偏离。
