# K78 · 2026-12-15/16 五轮收口 GPT 总结讨论（CAMPAIGN1216-1）与 append-only 勘误

> 依据 `kb/SOP-round-close-gpt-2026-12-12.md`，上一轮 K77 登记的
> `CLM:campaign:2026-12-16-rounds-gpt-debt` 欠账在本篇销账。
> 咨询包：`duck-rl/docs/campaign-2026-12-16-rounds-gpt-consult-packet-v1-2026-12-17.md`
> （sha256 `cb1e65168b87bada04085002…`，全文 6873 字符）。
> GPT 裁决原文：`duck-rl/docs/campaign-2026-12-16-rounds-gpt-verdict-v1-2026-12-17.md`
> 与 `kb/external/campaign-2026-12-16-rounds-gpt-verdict-v1-2026-12-17.raw.md`
> （同字节，sha256 `9d37087e0ece93129c78e678…`，19539 字符，标记 `CAMPAIGN1216-1`；
> 会话 `https://chatgpt.com/c/6b2368c2-7720-83ea-b415-5360d2e5d657`）。
> 本篇不改写 K77 或其已登记 sha256 锚点；所有修订以本层 errata 记录。

## 1. GPT 总裁决（CAMPAIGN1216-1）：CLOSE_WITH_OPEN_HYPOTHESIS

| 轮次 | GPT 裁决 | 要点 |
|---|---|---|
| cliff 自博弈链 | **CONFIRM** | 确认 final5（2539）冻结、final6 不提交；final6 停机合理但「模板极限」表述过强，改记 `TEMPLATE_BOUNDARY_OBSERVED`；final2 事后放行保留为过程不合规 |
| wobbly-raft sp1..sp4 | **REVISE** | 接受竞技成绩（2090 provisional），保留门禁阈值漂移（hard 47/48→46/48 足以改变验收结果）：ORIGINAL_GATE FAIL / REVISED_GATE PASS / PROTOCOL_DEVIATION THRESHOLD_DRIFT；面板反复用于选择已非独立最终验证 |
| wheel-r37c | **CONFIRM** | 确认相对历史基线 bg_212 的 G2 PASS；不确认现役晋级（vs 现役 CI 跨零、hidden 5.15 未刷榜）；研究门与晋级门分离 |
| sumo fc1 / ba120 | **FALSIFY** | 同意双 REJECT；同意转保守模式（ba60 RETAIN、fc1/ba120 ARCHIVE_REJECTED、训练 HOLD、camper 机制 OPEN）；「训练剂量不是目标函数正确性的替代品」 |
| gpu-rush 探针 | **CLOSE_WITH_OPEN_HYPOTHESIS** | 资产阻断、有效训练剂量 0，不是训练配方失败；竞技能力假设 UNTESTED |

总体：五轮总结讨论义务已履行；不新增训练授权、不要求任何赛道立即回退。

## 2. append-only 勘误（GPT §8 整改清单）

| 原表述（K77 / 相关 Claim） | 修订表述 |
|---|---|
| final6 达到「模板极限」 | `TEMPLATE_BOUNDARY_OBSERVED`：当前自博弈递推 + 固定奖励参数与预算下触及稳定性约束边界；全局性能上限 OPEN |
| 自博弈头对头 gate 有「Arena 预测力」 | 在本轮世代链中显示增量筛选价值；单独使用不足以保证稳定性或官方竞技改善，跨世代预测效度未独立验证 |
| wobbly sp4「过门禁」完整预注册 PASS | 原预注册门 FAIL（40-63 hard 46/48 < 47/48）；修订门 PASS；ARENA_INITIAL_RESULT POSITIVE；PROTOCOL_DEVIATION THRESHOLD_DRIFT |
| wobbly「榜一」 | Provisional 榜一（3-0-0，继续排位） |
| Wheel 本地改善「落在 hidden 池 ~0.1 s 跨池差/噪声内」 | 本地改善未在本次官方 hidden 见证复现；~0.1 s 噪声尺度未建立，保持 OPEN；best-16-of-32 与全量配对均值不可混用 |
| sumo「长训导致 camper 退化」 | 本次单 seed 长训候选出现退化；不足以证明延长训练普遍致使退化 |
| sumo「约束在步态，不在节点门」 | 已测试的五种程序变体未解决问题；不能排除其他程序/协同修改 |
| gpu-rush「不可训练」 | 当前运行环境（CLI 0.3.87 / kit 1.31.2）资产阻断；其他版本保持 OPEN |

其他 GPT 提示（不要求修数据）：sumo 平局计分语义（fc1 0.754 改善来自负局减少/平局增加，纯胜率 67.9% < ba60 69.6%）应同时披露纯胜率与双负率；面板生命周期纳入 SOP；TS 开发池同分 ≠ 门禁池同水平。

## 3. 我方处置（OBS:campaign:2026-12-16-rounds-gpt-disposition）

- 五赛道现役保持：cliff final5（2539）、wobbly sp4（2090 provisional）、wheel r37 链（5.08 #3）、sumo ba60（1569）、gpu-rush 无提交。
- 不新增训练预算；cliff 不机械递推 final7；wobbly 停止当前训练链；wheel 保留 r37；sumo 保守模式；gpu-rush 仅在资产/版本变化后重新预检。
- 欠账 `CLM:campaign:2026-12-16-rounds-gpt-debt` 由本裁决 Claim `CLM:campaign:2026-12-16-rounds-gpt-verdict` SUPERSEDES。
- 未改写任何旧 ART sha256 锚点（append-only；K77 §6 已披露 refresh_refs 漂移不静默愈合）。

## 4. 会话与产物

- 咨询包：`duck-rl/docs/campaign-2026-12-16-rounds-gpt-consult-packet-v1-2026-12-17.md`
- 裁决原文（双份同字节）：`duck-rl/docs/campaign-2026-12-16-rounds-gpt-verdict-v1-2026-12-17.md`、`kb/external/campaign-2026-12-16-rounds-gpt-verdict-v1-2026-12-17.raw.md`
- 知识库新增：`ART:campaign1216-consult-packet-v1-2026-12-17`、`ART:campaign1216-gpt-verdict-v1-2026-12-17`、`LR:campaign1216-gpt-verdict-v1`、`CLM:campaign:2026-12-16-rounds-gpt-verdict`、`OBS:campaign:2026-12-16-rounds-gpt-disposition`、`ART:K78-2026-12-17-rounds-gpt-closeout-errata`。
