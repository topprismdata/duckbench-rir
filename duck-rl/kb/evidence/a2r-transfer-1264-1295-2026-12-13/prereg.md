# A2R 跨带迁移验证（零训练）— 预注册

日期：2026-12-13（**写在本批面板运行之前**）
议题：GPT R5 裁决给出的 GO 项——「零训练迁移验证（+18 ms 是否换带迁移）」。

## 1. 问题

比较带 8-39 上，A2R 装配（drive=r48 → finish=A2R 权重）比同结构对照（drive=r48 → finish=r48）
快 **+18.0 ms**（gain 尺度 CI [+17.7, +23.3] ms，32/32 rank 全胜，dwell 短 20 ms），
但未到 DG-1 的 20 ms 门，判定器给 **NOT CONFIRMED**（差 2 ms）。

问题：该 +18 ms 是**分布级位移**（换带仍成立），还是 **8-39 这一带上的尾部/噪声事件**（换带即消失）？

## 2. 零训练约束

本验证**不训练、不改权重、不改 program、不改 checkpoint 选择**。
候选权重 = 已冻结的 `ckpt-23003136`（sha256 `010b68e3…`），与 8-39 那次逐字节相同。
因此这是一次**纯评测**（零训练剂量=0 s）。

## 3. 迁移带的选择规则（机械，先于结果冻结）

规则：`experiments/sprint-r6-v6-freeze-2026-12-13/seed-bands.tsv` 中**用途角色为
"cross-band robustness only"** 的那一行 —— 即 **1264-1295**（32 颗连续 seed）。

排除项与理由（逐条可审计）：
- `0-7` practice、P1 use = no —— 仅作冒烟，不作测量。
- `8-39` —— 已被本次问题的原测量占用（spent）。
- `40-71` "spent fresh panel"、**P1 use = no** —— 冻结登记表**明确禁止** P1 使用；
  且它在 T1-E07 中已被预声明为中间 ckpt 的探索性 VAL 池。**本验证不用它**。
- `64-95` rejected、已被 40-71 与 72-871 覆盖 —— 不用。
- `72-871` 历史评估池（800 颗全读），且 **TS 选带 100-115 落在其内** → 不用。
- `100-115` TS 选择带（INSIDE 72-871，16/16 已读）→ 对 A2R 属 in-sample，**不用**。
- `2002-2385` **确认带 SEALED（未读）** → **不得触碰**（本验证不解封，不构成确认）。
- `1264-1295` 角色即 "cross-band robustness only"，与上述四带**零重叠**（0 颗）→ **选中**。

**禁止事后换带**：若 1264-1295 上不成立，答案是「不迁移」，不是「再试一条带」。

## 4. 冻结判据（与 DG-1 合取完全一致，逐字沿用 `duck-rl/tools/a2r_assembly_verdict.py`）

统计量：CLI 自己的 headline（32 颗上的 best half of 32，DNF 计 30 s），绝不自行重算。

| 判据 | 阈值 |
|---|---|
| gain | `(ctrl_result − cand_result) × 1000 ≥ 20.0 ms` |
| CI | gain 尺度配对 bootstrap 95% 下界 `≥ −20.0 ms`（即 cand−ctrl 尺度上界 `≤ +20.0 ms`） |
| dwell | 候选 finish dwell（中位 finish_t − 1.8 s）**更短** |
| shift | 逐 seed 差（cand−ctrl）的**中位数 < 0**（不得是尾部伪影） |

四项**合取**：全过 ⇒ `TRANSFER SUPPORTED (cross-band robustness)`；
任一不过 ⇒ `TRANSFER NOT SUPPORTED`。

同时报告（描述性，不参与判定）：全 rank 更快数、逐 seed 中位位移、dwell 差、跌倒数、完赛数。

## 5. 对照（判读前置条件）

- **C1 管线复现**：同席重跑对照臂 @8-39，与已入册面板（2.2730 s）比对；
  差异须在跨机/引擎噪声量级（历史同席复核差 1 ms）。
- **C2 引擎确定性**：对照臂 @1264-1295 **独立重跑两次**；两次 headline 差须为 0（否则
  harness 噪声须先量化再判读）。
- **C3 比较器负控**：向对照面板副本的**隔颗种子注入 +30 ms**，比较器必须报出该位移，
  且 best-half 口径的压缩符合已知经验（约 0.4×）；只过正控的比较器视为空转。

## 6. 判读纪律（预先声明）

- 本结果**只**称「跨带稳健性」，**不**称「独立复验」或「确认」（确认带 2002-2385 仍 SEALED）。
- 本结果**不**修改五门判据、**不**解封确认带、**不**改变 v6 裁决的
  「18 ms 即上限 = NOT_ESTABLISHED」（无论正负）。
- 迁移成立 ⇒ 追加证据：+18 ms 是分布级位移，P1 值得按 v6 §战略序继续（加剂量/两实例专业化）。
  迁移不成立 ⇒ 追加证据：+18 ms 属比较带事件，P1 的收益上限被进一步压低，按裁决次序
  优先转向**新 donor 主线**。
- 披露：本验证与 8-39 那次**同席、同 CLI、同 program、同权重**，故差值只反映种子带。

## 7. 固定装置（字节在跑前钉住）

| 角色 | 文件 | sha256 |
|---|---|---|
| program（两臂同一份） | `program.json` | `61543689a3d3a168321119085ab639f51fbd25053df1fc416cd34e057c03aa64` |
| 候选 finish 权重 | `policy.mlp.json` | `010b68e3a763026ecf0ed06c48ae0b24c4ba90dfe8cbaf0c8bc13c60b0757da9` |
| 对照/驱动权重 | `base-0.mlp.json` | `22b448ec4b20b642fb0767ed3446a8ec6c0126608f4669fdc0f8bc532985412b` |
| 候选策略 | `submission.json` | `aebf6d48561407ef611fbd0d06cd4682f4ef01610da980eee846adbce407bb22` |
| 对照策略 | `submission.json` | `90df1e58ebe5e517b8284852939e81601e2b983b3346b3d5f6d9acdb88f24923` |

调用式（与 8-39 那次同款）：
`(cd <arm dir> && HOME=<iso>/home DUCKBENCH_HOME=<iso>/ddbhome node <cli> simulate sprint submission.json --seeds <band> --json)`

CLI：`/Users/guohongbin/1-Projects/duckbench-rir/sources/dbcli/node_modules/duckbench/dist/main.js`（0.3.87），
node `/Users/guohongbin/.local/bin/node`，kit 1.31.2，seat = macOS arm64（M1 Max，本机）。
