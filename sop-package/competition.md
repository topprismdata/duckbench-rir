# DuckBench 比赛 SOP

适用：所有 DuckBench 赛事、所有操作本仓库的 agent，含恢复会话、续训和失败重试。由主 agent 负责一轮到底，子任务只交付证据，不代批、不代交。工作目录是带 `scripts/kb/decide.py` 和 `scripts/rl/submit.py` 的 graph-decisions 工作树。旧工作树只作资料源。

**每轮先回答**：现在差多少？哪条证据表明值得试？什么结果会让我停？三问说不清就只做诊断。用户授权、预算和发布权限分别检查，流程本身不授予任何权限。

## 1. 选赛和查重

1. 读 `kb/PLAN.md`、赛事 K 文档和上轮结算。核官方规则、版本、截止与额度、最近有效回执、榜单时间和目标。分开列本地对照、官方成绩、与目标的差距；没取到新榜不能报实时名次。
2. 在仓根运行 `python3.12 scripts/kb/query.py brief --task "$TASK" --cutoff "$(date -u +%FT%TZ)"`，用完整 ID，例如 `TASK:duckbench:wheel:v2`。检查反例、排除项、重开条件和适用范围；记录最强反例如何改变方案。查询错误、歧义、截断、历史证据冲突先解决，不能把失败当空结果。
3. 列候选路线，优先能用已有轨迹、零训练回放或最小对照区分两种解释的实验。用可缩小的差距、可证伪性和所需预算排序，本轮只选一条。已否证的路线必须给出满足重开条件的新证据；没有则 `DEFER` 或 `REJECT`。训练预算不用于找回旧结果。

## 2. 冻结本轮

先写一条因果预测：只改 X，预期机制读数 Y 先变，独立面板 Z 至少改善多少。任务目标和本轮最低有效改善分开；按该赛测量噪声决定门槛，不跨赛套用秒数。选模、筛查、确认三种样本分开；确认集只读一次，查看结果后进入历史，不能再当未见样本。

训练前由 `python3.12 scripts/rl/train_gate.py invocation` 带实际训练参数输出 `invocation`，不手改。使用 `scripts/kb/test_decide.py` 的 `proposal()` 查看完整字段示例，不能拿测试 ID 作证据。JSON 包括：

- `task_id / scope / owner / purpose / decision / invocation`；`TRAIN` 的计划与假设 ID 必须能对应预算和实验。计划上限取自所有者批准的预算表，不存在就停止。
- `statement / hypothesis / control / expected_observation / disconfirming_condition / alternatives / risk_checks / stop_condition / budget.minutes`。列明对照工件、保持不变的参数、风险上限、何时因无效或预算耗尽停止。确认用对照填实际 move pin。
- `evidence_refs / evidence_dispositions / strongest_counter`。逐条记录证据 ID、影响和处置，反例不能当正证。
- `TRAIN` 必须含 `round_plan`。以下仅为小样本格式示例，不是赛事参数或实测结论：

```json
{"baseline_ref":"OBS:wheel:example","baseline":5.15,"metric":"best_k_s",
 "direction":"lower","min_gain":0.01,"change":{"W_METRIC":[20,30]},
 "confirm_seeds":[220,221,222,223],"best_k":2,"dnf_s":15}
```

`baseline_ref` 必须在本轮证据中（先导用获批的 `baseline_reference`）；数值取自同口径对照。`change` 只有一个因子和不同的前后值。`min_gain` 是正的绝对改善量，提交时对同一确认集上的实测对照计算，不拿历史基线替代。`confirm_seeds` 不得重复或与 `effective.ts_seeds` 相交。计时用 `best_k_s/lower`，冻结 K 与未完赛罚时；转速用 rpm/higher；对战固定对手版本、阵营互换和种子，胜率与官方 rating 分报。非计时任务不得冒用秒数协议。

`python3.12 scripts/kb/decide.py freeze proposal.json` 返回决策 ID；`python3.12 scripts/kb/decide.py verify "$DEC" invocation.json` 复核。缺字段、证据变化、超预算、无授权均停，不手改冻结记录。旧许可不能补写计划，须重新决策。

## 3. 小试和训练

- 证据不足且能用小试解决前提问题时才走 [R8-P](rules/R8P-screening-pilot.yaml)：独立签批，同一假设一次，最多 15 分钟，计入预算。只记 `SCREENING_ONLY / INVALID / INCOMPLETE`，不提交、不自动放大。已有足够合格证据才可直接 `RUN`。
- 仅用 [受控训练入口](../AGENTS.md) `duck-rl/train.py --decision-id "$DEC"` 加原参数。记录 `ACT-` 号、机器、种子、起点和配置摘要。断点续训也要先结清旧段、重新签发。训练期间检查日志、预算、知识库和对照复现，不并跑抢占算力的实验。
- 发生回退、中断、污染或错工件立即止损，保存原始日志与实际步数。不因剩余时间多追加一组变量。停止时分别记录：机制是否发生、成绩是否改善、是否足以提交。

## 4. 独立评测

冻结候选文件和实际执行 pin，再看确认集。区分训练末步、选出的 checkpoint 和导出物。官方 CLI 同环境同种子跑候选与对照，保留逐种子原文，缺失、重复、版本或 pin 不符均不得比较。计时面板复算：

```sh
python3.12 scripts/rl/panel_evidence.py --protocol protocol.json \
  --panel candidate=candidate.json --panel reference=reference.json
```

必须读 JSON 的 `status` 和 `verdict`，退出码为零不代表通过。报主指标、全量配对差与区间、样本量、中位数、P90/P95、最坏值和失败率。未达最小改善、尾部越界或结论不稳则停；不得临时改阈值、换对照或反复挑种子。现有自动提交评测器只支持计时面板；其他计分规则保留原生读数，提交标 `BLOCKED`，不绕道直接发榜。

## 5. 每轮复盘与结清

出现新读数或中断都按 [GPT 收口规则](../kb/SOP-round-close-gpt-2026-12-12.md) 处理，包括零训练的独立探针。授权范围内送审脱敏事实、事前判据、旧结论变化、未解释项、下一步及停机规则。保存咨询包和裁决原文、来源与 SHA-256，登记 ART 和我方采纳/拒绝理由。评审意见不是实测。不可用或不允许外发则保留欠账，不能伪造原文或转为成功。

受控行动通过 `python3.12 scripts/kb/settle.py "$ACT" evidence.json` 回写。`SETTLED` 含实际 `readings`；中止 `VOID`、纯准备失败 `FAILED` 留 `write_off.reason` 和 `write_off.evidence_ref`。结清是账目状态，不代表成绩通过。更新 `kb/PLAN.md` 及对应 K 文档，负结果注明排除范围和重开条件。纠错追加、不得重写历史。

## 6. 提交与核回执

只接受已结清的正式训练。另冻 `purpose=SUBMIT, decision=RUN`，绑定 `basis.action_id / decision_id`、工件、协议和原始面板，先 `python3.12 scripts/rl/submit.py --decision-id "$SUBMIT_DEC"`。必须看到 `PRECHECK_OK`。确认本次提交已授权、配额与公开范围无误才可加 `--execute`；程序公开与权重公开分别获批。一次只发一次，超时或回执未知先查原 attempt，禁止盲重试。核实官方分数、版本、时间和名次后才更新战绩，未返回则明确写待确认。

**交接格式**：`任务版本 | DEC / ACT | 单变量与对照 | 门槛 vs 实测及尾部 | 预算实耗 | GPT 原文与处置 | 回执或阻塞原因 | 下一步/停止`。报告 `PASS / FAIL / INCONCLUSIVE / BLOCKED` 及依据。禁止将局部改善称为官方提升，或把一次榜位当作方法论验证。

**执行边界**：仓内训练入口、许可账本和提交预检执行机器判据；OMP 项目扩展仅在受信任项目会话拦截可识别的直接上传。研究质量、未登记的独立脚本、外部终端、文本是否真实来自 GPT 不由这些检查证明。任何无法证明的步骤明确标未验证。

### 结算证据字段

`evidence.json` 中的 `consultation` 须有非空 `summary`、`disposition`（`CONFIRM / REVISE / FALSIFY / INCONCLUSIVE` 四选一）与 `verdict_ref`。后者指向已登记的 `ART:` 实体（`type=EvidenceArtifact, origin=EXTERNAL`）；`data` 填本轮 `action_id`、仓内原文 `path`、`sha256`、`verification=VERIFIED`。用 `decide.publish` 按快照登记，不用自由文本代替。已启动即使中止也保留本段预算占用；仅确未启动的作废许可退回预算。
