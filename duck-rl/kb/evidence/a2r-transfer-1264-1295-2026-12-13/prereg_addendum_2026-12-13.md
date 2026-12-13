# 预注册追记（post-run addendum）— 2026-12-13

**`prereg.md` 保持原样**（它是跑前那一份，逐字节未改；本文件是**跑后**追记，不回填预注册）。
追记内容：预注册里**已写明但未逐字登记**的三项事实，以及一次实测的用带清单。

## 1. 迁移带 1264-1295 的登记表原文（含两处需要如实登记的限定）

`experiments/sprint-r6-v6-freeze-2026-12-13/seed-bands.tsv` 该行原文：

```
1264	1295	cross-band robustness only (r48 probe 1264 disclosed)	P0 only
```

两处限定如实登记：

1. **P1 列写的是 "P0 only"** —— 该带在 v6 里被留给 P0 的跨带稳健性工作，P1 无权直接使用。
   本次使用**依据 `amendment-v6.1-band-assignment.md`**（本地冻结修订 v6.1）指派给 P1：
   修订只改「谁用哪条带」，**不动**五门判据、阈值、剂量、选择带与封存确认带。
2. **"r48 probe 1264 disclosed"** —— 该带**不是未读带**：seed 1264 上已有一次已披露的 r48 探针。
   因此本验证只能称**跨带稳健性**，不能称独立复验、不能称确认；该带也不进入任何确认性数字。

预注册的选带规则本身（「取用途角色为 cross-band robustness only 的那一行」）**不依赖**这两处限定，
所以带的选择未受它们影响；此处补登记是为了让记录完整、可被外部复核。

## 2. 实测用带清单（读各证据目录面板 JSON 的 seed_set / 逐 seed seeds）

先前一次扫描（`kb/evidence/*/*.json`）**输出为空**，是一次静默失败（路径展开错误），
因此「40-71 未被本仓证据面板使用」这一结论**不挂在那次空扫描上**。重扫（读取每个面板 JSON 的
逐 seed 列表，跨 `duck-rl/kb/evidence/` 全部子目录）实测：

| 带 | 面板数 | 面板文件 |
|---|---|---|
| 8-39 (n=32) | 5 | `panel_candidate_a2r_8-39.json`、`panel_control_r48r48_8-39.json`、`aux_panel_candidate_launchvariant_8-39.json`、`aux_panel_control_launchvariant_8-39.json`、`panel_control_r48r48_8-39_repro.json` |
| 1264-1295 (n=32) | 3 | `panel_candidate_a2r_1264-1295.json`、`panel_control_r48r48_1264-1295.json`、`panel_control_r48r48_1264-1295_repeat.json` |

**本仓证据树内没有任何覆盖 40-71 的面板**。这与冻结登记表的记载（40-71 = "spent fresh panel"、
P1 use = no）一致，但两者是不同来源：登记表说它已被别处消耗，证据树说它没在本仓留下面板。
两条并列为据，40-71 依旧排除。

## 3. 两处对照结论的措辞修正（实测，非推断）

- C1：把新跑的 ctrl@8-39 与已入册面板做**逐叶子 diff**（全部 JSON 叶子），
  实测**只有 4 个叶子不同**：`/run_id`、`/viewer_url`（内嵌 run id）、以及两个计时字段
  `/cpu_s`、`/wall_s`；所有承载结果的字段（result、result_text、summary、worst_result、
  worst_seed 与 32 条 seed 行的 result/finish_t/falls/first_fall_t/trace/timeline）**完全相同**。
  原表述「bytes differ only in run_id」不准确，已按实测改写。
- C2：ctrl@1264-1295 两次独立调用的逐叶子 diff **同样是这 4 个叶子**，结果字段全同。
- C3 负控：实测到的 headline 位移为 2.274 → 2.300 s（+26 ms，约 0.87× 注入量），
  与面板校准笔记里那次 ~0.4× 的压缩**不一致**；原因是 best-half 的成员资格效应
  （隔颗注入使 16 颗未注入种子全部排在 16 颗注入种子之前，新的第 16 小值＝未注入种子的最大值），
  压缩比随总体与成员资格而变。负控的目的是**检出**，检出了一致；本记录不断言压缩比。
