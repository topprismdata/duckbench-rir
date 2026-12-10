# E09 起步时序干预 · screen 证据包（2026-12-10）

本目录是 `campaign_id = e09-launch-timing-2026-12-10` 的 **冻结证据包**。它是本仓内该次
screen 的唯一权威字节来源；`duck-rl/home/evals/e09-launch-timing/` 只是当时的运行工作目录，
**不是**证据来源。

## 结论摘要（机器可核，见 `closeout.json`）

- 终态 `NO_SIGNAL_IN_GRID`：冻结网格 8 个调度**无一**满足 screen 判据。
- 8/8 调度**每个 seed 都跌倒**（64/64），无一 seed 完赛；跌倒发生在 0.18–0.86 s。
- 干预有效性 L1+L2 对每个 seed 成立（`scheduled_ticks>0`、`applied_target_changed_ticks>0`、
  `off_target_changed_ticks==0`、`post_release_filter_changed_ticks==0`）⇒ 不是 no-op。
- episode 账：历史三臂重放 24 + 网格 64 = **88 / 136 上限**；复核池 16–39 **未消费**，
  新训练 **0** 步，无冻结记录，无权重提交。

## 文件与生成器（三件套：产物 / 生成器 / 复现证明）

| 文件 | 是什么 | 谁生成 | 怎么复算 |
|---|---|---|---|
| `screen_evidence.json` | screen 运行的原始 per-seed 记录（含未惩罚的原始门值） | `tools/e09_launch_timing.py --mode screen` | **重跑会再消费 88 episode，超 136 上限 ⇒ 不可重跑**；本包字节为准 |
| `screen_evidence_v2_scored.json` | DNF 惩罚后的门值（spec line 18） | `tools/e09_rescore_evidence.py --emit` | `python tools/e09_rescore_evidence.py --package <dir> --check`（**0 episode**） |
| `reproof.json` | 复现证明：输入/产物/代码 sha256 + 逐字节相等 | `tools/e09_rescore_evidence.py --check` | 同上；`byte_identical=true` |
| `baseline_reconciliation.json` | 基线逐 seed 对账（24/24 bit-exact） | `tools/e09_baseline_reconciliation.py` | `python tools/e09_baseline_reconciliation.py --package <dir> --check`（**0 episode**） |
| `closeout.json` | 收口事实（阶段/预算/门值/哈希/登记） | `tools/e09_closeout_pack.py` | `python tools/e09_closeout_pack.py --package <dir> --check`（**0 episode**） |
| `screen_verdict.json` | screen 裁决原文 | `tools/e09_launch_timing.py --mode screen` | 随 `closeout.json` 引用 |
| `golden/{sn3,a1,b1}_m0.json` | 认证 M0 历史记录（对账基准） | 认证 M0 产物（主仓 `home/evals/`） | 本包字节为准；`baseline_reconciliation.json` 引用其 sha256 |
| `MANIFEST.sha256` | 本包逐文件摘要（不含自身） | 本包重建 | `sha256sum -c MANIFEST.sha256` |

## 已知溯源缺口（诚实声明）

- 64 个调度 seed 的**跌倒几何**（x 坐标/距离）与**直立计数**在运行时控制台可见，但
  **未**进入本包（screen 的 per-seed 记录只存跌倒**次数**与 episode 总时）。
  ⇒ 本包支撑的结论只用已归档事实：跌倒次数、未完赛、跌倒时刻（= 记录总时）、
  L1/L2 干预取证。**不得**在收口文书里把跌倒几何/直立计数当作已归档实测。
- `screen_evidence.json` 的原始 `diffs_ms.total` 记录的是**未惩罚**差值（跌倒使 episode
  提前结束 ⇒ 记录总时偏小）。`screen_evidence_v2_scored.json` 才是 spec line 18 口径下的
  门值；两者对比见 `closeout.json` 的 `total_gate_before_vs_after`。

## 预算

本包所有再计算脚本**消费 0 episode**。screen 本体的 88 episode 已计入 136 上限，
不得为补证而重跑。
