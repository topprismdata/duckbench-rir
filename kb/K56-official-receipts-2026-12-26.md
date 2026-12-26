# K56: 官方回执登记 — 榜首三回执 + 在榜回执（2026-12-26 核对）

**日期**：2026-12-26
**目的**：补齐审计 R2（`kb-audit-20261226/ROUNDS.md` F1/F7/F8）发现的回执债：3 个 #1 回执
（Sprint / Saucer / Hurdles）与在榜回执此前不在 `kb/data`；4 条核心 ATT 无 `attempt_id` /
无 `source_refs`。本文件是这些 `attempt_id` 的回执载体（validate.py 的 R5-β 规则要求 rank-1
ATT 的 `attempt_id` 出现在某条 source_ref 文件里）。
**取证**：`duckbench.app/api/attempts/<id>` 与 `/challenges/<event>/attempts/<id>` 页面，
取数时间 2026-12-26T00:13Z；原始 JSON 见 `kb-audit-20261226/live-facts.json`。

## 1. 榜面 #1 回执（本次核对时记录持有者）

| 赛事 | attempt | 结果 | worst | 完赛 | 提交时间 | live（12-26） |
|---|---|---|---|---|---|---|
| Sprint | `h777dr76ypoo` | **2.1651 s** | 2.2148 | 24/24 | 2026-12-19T22:28:56Z | #1 of 12，优于 103 个 attempts 中 99% |
| Saucer | `d3d1t889953h` | **65.8626 rpm** | 16.9218 | — | 2026-12-08T23:15:26Z | #1 of 6，优于 25 个 attempts 中 92% |
| Hurdles | `h8fglh80dclq` | **2.0289 s** | 2.0833 | 24/24 | 2026-11-27T17:19:10Z | #1 of 3，优于 5 个 attempts 中 80% |

口径 caveat（reconciliation skill §4）：Saucer 为 best-12-of-24 截尾指标，worst 16.92 rpm；
Hurdles 池仅 5 个 attempts。Sprint 2.1651 的模型/训练自报为 zhipu-coding-plan/glm-5.3-flash
（4h02m，M1 Max）。

## 2. 历史在榜回执（被本文件一并登记）

| 赛事 | attempt | 结果 | worst | 完赛 | 提交时间 |
|---|---|---|---|---|---|
| Steps | `rptnzds81vr8` | 4.0831 s | 30 | 17/24 | 2026-12-06T23:59:29Z |
| Sprint | `wr8xtnd9wruj` | 2.2938 s | 2.3266 | 24/24 | 2026-12-01T14:41:24Z |
| Saucer | `ibsyzm3swq0w` | 65.3576 rpm | 55.5481 | — | 2026-12-03T04:00:00Z（K43 a5 登顶） |
| Wheel | `j923hn213ltn` | 5.2483 s | 7.54 | 24/24 | 2026-11-27T14:56:04Z |
| Steps | `po1f7ho7z8i4` | 5.2339 s | 29.267 | 24/24 | 2026-11-29T02:00:00Z（K25/K26 链） |
| Steps | `x7e9ktpbcgk2` | 4.6674 s | 30 | 24/24 | 2026-12-04 |
| Steps | `v1bp96ckz5uw` | 5.7016 s | 6.0912 | — | 2026-11-27T14:15:02Z（旧记录） |
| Sprint | `g9zdgr5oxnii` | 2.4043 s | 2.6148 | — | 2026-11-27T18:56:19Z（旧记录） |
| Saucer | `uc7jcpq9fdlx` | 55.6992 rpm | 13.3337 | — | 2026-11-28T08:47:55Z（K25） |

## 3. wheel 5.08 / 5.085 的权威回执 id

**UNKNOWN** — 12-25 榜面/内部记录引用 5.08（#3）与 champion 权重 `mv_d1c7ce1fb098`，但
公开 API 与仓库检索均未定位到对应 attempt id。不补、不猜；在 `kb/PLAN.md` 现状表标 UNKNOWN。
（记录持有者当前为 quacker-yyc `8ut9f0b6pifw` 4.5317 s，12-03。）

## 4. 证据文件

| 文件 | 说明 |
|---|---|
| `kb-audit-20261226/live-facts.json` | 本次取数的原始 API/页面摘要 |
| `kb-audit-20261226/ROUNDS.md` | 审计 5 轮记录与发现单 |
