# H-R2 资产盘点证据包（2026-12-10，只读）

本目录是 H-R2（奖励反事实审计的跌倒分层）**资产盘点的留档**：把唯一的**认证真实跌倒**
从 gitignored 的资产库里取出来，落到**可从克隆核验**的字节上。

## 为什么需要这个包

P0 优先序要求"可重新计分的原始数据优先于汇总日志"。盘点结论是：**全仓不存在任何 Sprint 的
逐步（per-transition）轨迹文件**，因此 P0 侧**没有任何记录可被重新计分**；唯一被认证的跌倒
只存在于主检出的 gitignored eval 包里。本包把那条记录**抽取出来**并登记源文件摘要，使结论
可核。

## 文件

| 文件 | 是什么 | 来源 | 怎么复核 |
|---|---|---|---|
| `p0_a1_seed30_fall.json` | A1 在种子 30 的**完整 episode 记录**（含唯一一次真实跌倒：`{"t": 1.96, "dist": 3.589, "x": 3.551, "y": -0.246}`，`splits.finished=false`，`splits.total_t=1.96`）＋同包种子 31 的干净对照＋两臂跌倒普查 | 主检出 `duck-rl/home/evals/t1-a1/m0.json`（**gitignored**；sha256 `a62fe1b7360aa58a9356c956b1a0f41db9829a0e9cb29d7b67022811d081e1fa`） | 包内记录了抽取命令；源字节按登记的 sha256 核对 |
| `MANIFEST.sha256` | 包内每个文件的 sha256 | `sha256sum` | `sha256sum -c MANIFEST.sha256` |

## 两条必须随记录读的口径

1. **该记录不可重新计分**：`p0_a1_seed30_fall.json` 只有每 episode 的聚合量
   （`falls`/`stall`/`speeds`/`splits`/`atlim`/`copper`/`mech`/`bob`），**没有逐步行** ⇒
   `tools/e09_reward_probe.py` 无法对它重算奖励 ⇒ 它是**存在性与落点证据**，**不是**奖励配对输入。
2. **该跌倒不可进入 H-R2 的排序配对**：它发生在 **finish 区**（t=1.96 s、距离 3.589 m；
   分区轴 start 0–1 m / accel 1–2 m / cruise 2–3.5 m / finish 3.5–4.5 m；cruise 的 `t_at`=1.92 s，
   `finish.t_at`=NaN ⇒ 4.5 m 从未到达，跌倒越过 3.5 m 边界），且 `finished=false` ⇒ 是 **DNF**，**没有有效完赛时间** ⇒ 按冻结 plan
   的规则不得用它凑 H-R2 配对，也**不得**用任意惩罚时间填补缺失的首米/终点时间。
