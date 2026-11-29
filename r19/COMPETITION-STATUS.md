# DuckBench 全赛事状态表（r19，2026-11-29）

**来源**：本地仓库证据（README.md / r18 / r20 / kb / r19/COMPETITION-FRAMEWORK-v1.1.md），经 GPT（v2 会话）核验。
**状态**：设计基准，未经 L0 独立复核；成绩冲突一律不得静默覆盖。

| 赛事 | 阶段 | 当前成绩 | 冠军 | 名次 | 证据 | 下一步 |
|---|---|---|---|---|---|---|
| Steps v4 | CHAMPION | **5.70 s**（v1bp96ckz5uw） | 5.70（我们） | #1 新纪录 | kb ACE:steps, r18, r20 | 冻结资产；不再训练 |
| Hurdles v4 | VALIDATION | **2.03 s** 或 2.83 s（冲突） | 2.03（r18/README/r20，待核对） | #1 / #3（冲突） | r18 lq71pcmbifz8 vs README/r20/kb h8fglh80dclq | P0 必须 Attempt 级复核 |
| Sprint v6 | CONTENDER | **2.41 s**（r20，隐藏成绩） | 2.17 | #4/10 | r20 本地 8–71 2.41 / 0–7 2.40；PLAN 2.59 中间成绩；KB 2.40；r18 2.99（历史） | P0 必须补齐正式 Attempt ID |
| Wheel v2 | EXPLORATION | 5.25 s | 4.60 | #4 | r18, r20, kb | K09 rim clip 无效；机制探索 |
| Saucer v1 | EXPLORATION | 55.44 rpm | 59.24 | #4 | r18, r20, kb | K04/K07；机制探索；禁穷度 w_spin/w_peak/end_s |
| Turntable v1 | CONTENDER / PROGRAM-SEARCH | **11.31 rpm**（本地）/ 10.27 rpm（提交） | 12.78 | #3 | r20 本地 11.31、20/40-min 平台 11.4；正式提交 10.27 | 程序序列搜索；不与 Steps 同训练 |

## 阻断记录（不可忽视）

- Hurdles 2.03 vs 2.83：两个 Attempt（h8fglh80dclq vs lq71pcmbifz8）的时间、策略、隐藏评价和榜单快照尚未建立对照。未复核前不得将 2.03 作为唯一有效成绩。
- Sprint 2.41/2.59/2.99/2.40：r20 明确记录「奖励修正使成绩从 2.99 改善到 2.41」，但「2.41」尚缺正式 Attempt ID。未补齐前不得更新冠军竞争表。
- Turntable 11.31/11.4 为本地成绩，正式提交为 10.27；不得混写为正式排名。

## 状态定义（GPT v1.1）

LOCAL_QUALIFIED → HIDDEN_VALIDATED → CHAMPION_CANDIDATE → CHAMPION_CONFIRMED → FROZEN_CHAMPION

未经过平台隐藏评价的成绩不得标记为 CHAMPION_CONFIRMED。

## 真相约束

原始证据不可覆盖（L0）；成绩与 Attempt 必须建立唯一对应关系（R2）；所有未验证数据必须标记 UNVERIFIED。
