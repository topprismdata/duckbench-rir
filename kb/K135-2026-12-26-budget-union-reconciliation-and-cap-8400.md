# K135 · 预算台账 union 对账与 cap 8400（DEC:P1-budget-raise-8400，2026-12-26）

**类型**：治理记录 + owner 裁决登记。**触发**：wheel P1 发射前的预算红线对账（advisory 提醒 +
K57/R12 + 11-29 "自抬 3100 被否决"先例）。

## 1. 对账事实（可复算）

| 台账 | 行数 | raw 合计 |
|---|---|---|
| main（`duck-rl/budget-ledger.jsonl`，cap 6000 所在） | 329 | 5,272.93 min |
| worktree graph-decisions（同文件分支副本） | 510 | 7,031.90 min |
| **合并去重 262 行 → 577 唯一行** | — | **8,267.09 raw** |
| **per-label 区间并集（K26/K57 官方口径）** | — | **8,260.45 min** |

- 算法：行键 (kind,label,start,seconds,run) 去重 → 按 (kind,label) 分组 → 区间排序合并重叠 →
  求和。零缺失时间戳。
- **6000 cap（d9ab2644，12-26 main，owner 决策）被 union 击穿 2,260.45 min**。
- 超支主体：graph-decisions 分支 12-12 以来的战役（sumo r5-r6 / egg-run E0-E9 / brood /
  mamas-brood / wheel L1-L4·WANG·MIN / sprint p 系），每场各有 chat 授权，但全局 cap 无人对账。

## 2. null cap 来源（追责线索，非本次修复对象）

worktree `duck-rl/budget.json` 于 **df0bf802（12-04，"整理仓库"提交）从 3100 改为
`limit_minutes: null`，无授权注记**——此前 6682f16a（11-29）"自抬 3100"已被 owner 否决
（K57 记录：owner 实批 2050）。该分支从未合入 owner 12-26 在 main 上定的 6000。

## 3. Owner 裁决（2026-12-26 chat，真实数字在桌面后）

选项 (a)/(b)/(c) 呈报（追加授权+发射 / 只批 P1 / 暂停对账）→ owner 选 **(a)：
cap 提至 8400**（覆盖 8,260.45 union + wheel P1 ~80 min + 余量），P1 立即发射；
治理修复（本文件 §4）作为 owner 批准的跟进项。已写入 worktree `duck-rl/budget.json`
（limit_minutes 8400.0，raise_reason 全文记录）；**非 agent 自抬**。

## 4. Backlog（owner 批准，未执行）

1. 合并两账为单一权威台账（577 唯一行为起点）。
2. 跨分支统一 cap 语义（消灭分支级 budget.json 分叉；cap 变更只走 owner 决策 + DEC 登记）。
3. K57 追记：6000→8400（DEC:P1-budget-raise-8400）与 df0bf802 null 事件。
4. worktree 与 main 的 kb/ 分叉合并评估（main 缺 K75-K135，worktree 缺 audit v2）。

## 5. 关联

- wheel P1 结果：`experiments/wheel-p1-push-2026-12-26/P1-RESULTS.md`（S 门 +0.446 FAIL /
  机制 FAIL，见 K136）；P0 取证：`experiments/wheel-p0-2026-12-26/`。
- 账本行：P1 train 3624 s（kit 自动）+ P0/gate eval 行（手工追加）。

## 6. 追记（2026-12-26 晚，治理修复执行后）

- **§4 的 "未执行" 状态已被 K137 取代**：四项 backlog 均已执行（K137：两账合并 582 行 / 两侧同字节
  sha `e1709a90…`、cap 8400 两侧统一 + 两份 KB 登记 `DEC:P1-budget-raise-8400` + worktree 补回 R11/R12、
  main `K57-ADDENDUM-1`、kb 分叉评估）。§4 原文保留为历史。
- 合并后现状：per-label union **8,409.37 min**（raw 8,416.00）、cap 8400、**超 9.37 min**；超支增量来自
  P1 的三次运行（第 1 次 3624.0 s 为 owner 批准剂量；第 2/3 次 3621.7 s + 1520.2 s 为遗留 launchd KeepAlive
  越权重启），已停止并 reap。R11 现拒绝任何新增训练段；下一次提额须 owner 决策 + 新 DEC。
- 第三 worktree `/Users/guohongbin/1-Projects/duckbench-rir-e09-launch`（g0-clone-equivalence）工作树台账
  另有 346 行（含未提交 84 行，raw 690.68 min，2026-12-10..12-12）不在 582 行合并台账内；未并入（待 owner 裁决），
  若并入 union 为 9,099.99 min。见 K137 §6。
