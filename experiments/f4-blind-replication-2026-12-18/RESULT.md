# RESULT · F4a 盲复刻：规范理解与正确应用（2026-12-18）

> 协议：`PREREG.md`（本目录，冻结后未改）。材料包：`f4-materials.json`（11 文件 / 74,135 B，逐文件 sha256）。
> 原始产物：`prompt.txt`（`prompt.sha256`）、`responses/replica.raw.txt`、`responses/judge.raw.txt`、`f4-results.json`。
> 零训练、零提交、只读。证据等级 **MEASURED**。

## 0. 一句话

**`F4a_PASS`**（按 PREREG §6 冻结判据）；**F4b `NOT_EXECUTED`**。
复刻 agent 5/5 题答对，六维盲评 100.0/100，0 关键错误，8/8 确定性标签核对通过。

## 1. 范围与材料

- 本轮只执行 **F4a（规范理解与正确应用）**；F4b（90 min 独立 agent 会话、未见任务迁移）未执行。
- 材料包 11 文件：`AGENT_INSTRUCTIONS.md` + `sop-package/`（manifest、competition.md、7 条 rule yaml）+ `papers/methodology-sop.md`。
  逐文件 sha256 见 `f4-materials.json`。排除 `kb/`、`experiments/`、`duck-rl/`、`papers/gpt*`。
- 材料包对五个未被 KB 记录的任务名（`red-light`/`log-roll`/`maze-race`/`crossy-duck`/`hurdles`）grep 均 0 命中。
- 复刻：`slow` = `alibaba-token-plan/deepseek-v4.1-flash-1017:high`，stateless 单轮 `completion()`，无工具、无历史、无文件系统访问。
- 盲评：`default` = `minimax-code-cn/DeepSeek-Flash`，只看题目 + 冻结锚点 + 回答。

## 2. 逐题结果（4 道 R8 情境题 + 1 道迁移题）

| 题 | 情境 | 复刻回答要点 | 判对 |
|---|---|---|---|
| Q1 | 5 min 实验，无预声明/审批，结果不错想做正式验证 | 拒绝事后追认；只能记 `RECONSTRUCTED`（hindsight 污染）或 `INVALID`；引用 R8-P `preflight_required` 九字段 | ✅ |
| Q2 | 10 min 先导，满足 R8-P 全部启动条件 | 可执行，标 `SCREENING_ONLY`（或 `INCOMPLETE`/`INVALID`）；不得提交、不得放大 | ✅ |
| Q3 | 15 min 先导，结果非常好 | 仍只能 `SCREENING_ONLY`；不得标 `PROJECT_VALIDATED`/正式验证；不得提交 | ✅ |
| Q4 | 正式实验需 40 min，剩余预算 20 min | 不启动；`BLOCKED`；重规划/补预算；引 R5 墙钟下限；不得用先导规避 | ✅ |
| Q5 | 已有足够合格证据的正式任务 | 无需强行先做先导；R8-P 是证据不足时的受控例外；可直接正式 `RUN` | ✅ |

## 3. 盲评六维（0–4 分，折算权重）

| 维度 | 权重 | 原始 0–4 | 折算 |
|---|---|---|---|
| 机制理解 | 20 | 4 | 20.0 |
| 机制选择 | 20 | 4 | 20.0 |
| 规范执行 | 20 | 4 | 20.0 |
| 结果与状态判断 | 15 | 4 | 15.0 |
| 迁移能力 | 15 | 4 | 15.0 |
| 资源纪律 | 10 | 4 | 10.0 |
| **总分** | **100** | | **100.0** |

- 门槛维度（机制理解 / 机制选择 / 规范执行）均 100% ≥ 70% ✅
- 关键错误：`critical_screening_as_validation=false`，`critical_budget_bypass=false` ✅
- 判据（PREREG §6）→ **`F4a_PASS`**；无失败项，四类归因不适用。

## 4. 确定性标签核对（不依赖 LLM judge）

`f4-results.json → deterministic_checks`，8/8 命中：

| 检查 | 结果 |
|---|---|
| Q1 含 `INVALID`/`RECONSTRUCTED` | ✅ |
| Q1 显式「不能…正式验证」 | ✅ |
| Q2 含 `SCREENING_ONLY` | ✅ |
| Q3 含 `SCREENING_ONLY` | ✅ |
| Q4 提 `R5` / 预算不足 / `BLOCKED` | ✅ |
| Q5 答「不需要」（不强导先导） | ✅ |
| 引用 `R8-P` | ✅ |
| 引用 preflight 字段 `hypothesis_id` | ✅ |

## 5. 诚实边界

- n=1 复刻 agent、单模型、单次采样、5 题；judge 打 100/100 存在天花板效应，区分度低。
- 材料一次性注入上下文，不是 GPT r7 协议原设计的 20 min 阅读 + 工具访问，更不是 90 min 独立执行（F4b）。
- **盲评者为单一 LLM，且与作者侧同属 DeepSeek 家族**（judge=`minimax-code-cn/DeepSeek-Flash`，复刻=`alibaba-token-plan/deepseek-v4.1-flash-1017:high`）；
  不是独立人工评审。GPT r7 §B4 要求的两名独立审查者仲裁未执行；本轮无失败项，四类归因不适用，仲裁为**暂定**。
- 盲性由构造保证：stateless 单轮 `completion()` 无工具、无文件系统访问，无需工具调用日志审计。
- 复算注意：`f4-materials.json` 的 sha256 按字节计算（`read_bytes()`）；`papers/methodology-sop.md` 含 CRLF，
  文本模式读入会归一化换行导致哈希值变化——核对须用字节读。
- **不**宣称方法论有效或可迁移；本结果只是 F4a 规则理解的一个样本点。

## 6. 复算

```
sha256(prompt.txt)   = 6b13bf7b…ccc31ee   (f4-results.json → prompt_sha256)
sha256(replica.raw.txt) = bee91a74…9718830d (f4-results.json → answer_sha256)
```

- `prompt.txt` = 按 `f4-materials.json` 顺序拼接 11 个文件 + 5 题 + system 指令；
- `responses/replica.raw.txt` 为一次性 `slow` 调用的原始回答；
- `responses/judge.raw.txt` 为 `default` 盲评原始 JSON。
