# K80 · Live 对账（2026-12-17）：PLAN 现状表过期、duel 榜位已取得、gpu-rush 赛事已下线

> 证据等级：**MEASURED**（live CLI/HTTP 读数，2026-12-17；账号 `@topprism`；CLI 0.3.87 / kit 1.31.2）。
> 原始捕获：`experiments/live-reconciliation-2026-12-17/`
> - `cli-live-capture-2026-12-17.txt`（whoami / challenges / 10 条 leaderboard / 8 条 result；sha256 `0ff56d35…c930fd`）
> - `web-challenge-meta-2026-12-17.txt`（8 个 challenge 页 meta；sha256 `621f1cea…e035d3`）
> - `official-skill-version-2026-12-17.txt`（官方 skill.md `version: 0.3.87`；sha256 `2b650bf7…a2992`）
> - `SHA256SUMS`（三文件校验和）
>
> 本篇为 append-only 追记：不改 K77/K78 原字节；K77 的 2539/2090/1569 为提交时读数，本篇记录同 entry 的 live 漂移。

## 1. 榜面（2026-12-17 live，来源 `cli-live-capture-2026-12-17.txt`）

| 赛事 | 我方 entry/attempt | live 读数 | 榜位 | 记录（#1） | 相对 K77/PLAN 的变化 |
|---|---|---|---|---|---|
| Cliff (v1) | `2l2va58de560` | **2473**，28–0–0 | **#1** of 4 | —（rb 榜） | 2539（4–0–0 provisional）→ 2473（已收敛，28 场） |
| Wobbly Raft (v5) | `bfro33g9ckxd` | **1943**，24–0–4 | **#1** of 7 | — | 2090（3–0–0 provisional）→ 1943（已非 provisional，28 场） |
| Sumo (v3) | `pvl1vjvewbyn` | **1530**，13–11–3 | **#5** of 10 | @rosclaw 1794 | 1569（1–2–0）→ 1530（27 场，#5） |
| Wheel (v2) | `lko98p6zbtvt` | **5.08 s**（23/24 完赛） | **#3** of 5 | @quacker-yyc 4.53 s | PLAN 仍写 `j923hn213ltn` 5.2483；现役为 `lko98p6zbtvt`（5.08 s）；`h6yclfb3kvkv` 5.15 未上板 |
| Sprint (v6) | `4kbudvner71w` | **2.22 s**（24/24，worst 2.27） | **#3** of 12 | @quacker-yyc 2.17 s | PLAN 仍写 2.233 #4 of 12 |
| Saucer (v1) | `d3d1t889953h` | **65.86 rpm** | **#1** of 6 | @topprism 65.86 | 无 |
| Steps (v4) | `rptnzds81vr8` | **4.08 s**（17/24） | **#1** of 6 | @topprism 4.08 | 无 |
| Egg Run (v1) | @topprism v3 | **1170**，3–388–11 | **#4** of 4 | @quacker-yyc 1665 | PLAN「未取到账号评级」→ 已取得 |
| Mama's Brood (v2) | @topprism v3 | **1408**，42–304–55 | **#4** of 4 | @quacker-yyc 1661 | 同上 |
| Seesaw Race (v1) | @topprism v2 | **1218**，6–252–11 | **#3** of 3 | @quacker-yyc 1511 | 同上 |

- 取数路径：`duckbench leaderboard <challenge>`；duel 我方 entry 读数用 `duckbench result <entry_id>`（Cliff/Wobbly/Sumo 的 entry id 已验证：`2l2va58de560`→cliff、`bfro33g9ckxd`→wobbly-raft、`pvl1vjvewbyn`→sumo）。注意：`/challenges/<c>/attempts/<entry>` 页面 URL 对 duel entry 不适用（返回通用 profile 页），duel 以 CLI `result` 为准。
- Sprint/Saucer/Steps 的 `duckbench result` 回执与 K77/PLAN 一致（2.22 s 24/24、65.86 rpm、4.08 s 17/24）。

## 2. gpu-rush 下线（2026-12-17 观察）

- `duckbench challenges` 列出 **10** 个赛事，无 `gpu-rush`；`https://duckbench.app/challenges/gpu-rush` 返回 **404**（metadata 为站点通用描述）。
- 官方 `skill.md` version 行仍为 `0.3.87`，与本地 CLI 0.3.87 / kit 1.31.2 一致 → 自 2026-12-15 探针（资产阻断）以来**未见版本变化**；gpu-rush 当前不在官方赛事列表，K78 的「版本变化后重查 baselines」前提未出现，且赛事本身不可达。
- 结论：gpu-rush 保持 CLOSE（资产/赛事不可达），不计训练失败次数。

## 3. 对 PLAN 的影响

- 更新 `kb/PLAN.md` 现状表：Wheel 行改 `lko98p6zbtvt` 5.08 #3；Sprint 行更新 2.22 #3（12-17 live）；新增 duel 行（Cliff/Wobbly #1、Sumo #5、Egg-run #4、Mama's Brood #4、Seesaw #3）；gpu-rush 行标注已不在官方赛事列表（404）。
- 训练/提交授权状态不变：`new_training_authorization: NONE`；本轮零训练、零提交。
