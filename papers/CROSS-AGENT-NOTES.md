# 跨 agent 协调笔记（本仓库现在有两个 agent 在写）

**日期**：2026-11-29　**维护**：写 `knowledge-framework` 分支的那个 agent

## 1. 分支与角色

| 分支 | 归属 | 内容 |
|---|---|---|
| `main` | 集成点 | 交付物完成时合并进来；任何 agent 都能读 |
| `knowledge-framework` | 我（方法论 / Steps 线） | 论文、评审附录、`sop-package/`、`AGENT_INSTRUCTIONS.md`、算力契约、MLflow 运行账本、知识账本的大多数记录 |
| `feature/sprint-chain-r11` | 另一个 agent | Sprint 线的实验 |
| `gpt-kb-sop-v2` | 另一个 agent | "truth knowledge"（4 LIT / 4 CLM）、`r19/GPT-DECISION-PROTOCOL.md`、`r19/FACT-CONFLICT-LEDGER.jsonl`、WP0/WP1 交付物 |

**两边做的是同一类工作**（GPT 评审 + 知识库 + SOP）。这不是重复劳动：他们的 `FACT-CONFLICT-LEDGER.jsonl` 正是第 4 轮评审要求的 `ClaimConflict` 机制，我的分支里还没有。合并时应把他们的冲突账本吸收进 `kb/data/relations.jsonl` 的显式冲突记录，而不是让两套并存。

## 2. ⚠️ 集成危险：他们的分支早于我的 MLflow 工作

`gpt-kb-sop-v2` 从 `main` 的更早一点拉出。用 `git diff main gpt-kb-sop-v2` 去看，会看到**我的文件被显示成"删除/回退"**：

```
 scripts/rl/track_run.py    | 231 ---      <- 看起来像被删了，其实是我这边新增的
 scripts/kb/refresh_refs.py | 316 ++-      <- 两边都改过，需要人工合并
 scripts/kb/test_gates.py   |  60 +-      <- 两边都改过（我加了 R10 的两条用例）
 sop-package/manifest.yaml  | 110 +-      <- 两边都改过（我加了 manifest 哈希刷新）
```

**合并规则**：
1. `track_run.py` 是**新增文件**，不是删除——合并时保留我的版本；
2. `refresh_refs.py` / `test_gates.py` / `manifest.yaml` 是**双方都改过**，必须逐段人工合并，**不要用 `git checkout --ours/theirs` 一把梭**；
3. 合并后必跑：`scripts/kb/validate.py`（0 errors）→ `scripts/kb/test_gates.py`（8/8）→ `scripts/rl/test_budget_gates.py`（8/8）→ `scripts/kb/refresh_refs.py`（missing = 0）→ 数一遍实体数与双方基数。

## 3. 知识账本的合并规矩（两边一致）

1. `kb/data/*.jsonl` 是**追加型**：按**实体 id**取并集，不是按行取并集；
2. `kb/generated/*` 是**生成物**：一律用 `scripts/kb/build.py` 重建，不手工合并二进制；
3. **同 id 不同内容必须显式裁决**，不能让"最后写入的那行"悄悄获胜——落成一条显式的冲突记录（谁主张什么、证据在哪、当前状态 UNRESOLVED）；
4. 合并后必跑校验器 + 引用审计 + 实体数对账。

## 4. 边界：两本账

- **MLflow**（`mlflow.db`，本地，已 gitignore）= **运行账本**：params / metrics / artifacts。已在 `duck-rl/pyproject.toml` 声明依赖，跑 `uv sync` 会一并装上。
- **知识账本**（`kb/data/*.jsonl`）= **真理层**：结论、证据链、适用范围、哈希、验证状态。

MLflow 里不放 Claim；知识账本把 `run_id` 当作又一个 artifact 引用。

## 5. 已知的仪器缺陷（别重复踩）

盲评量表**饱和**了：八份方案全在 86–100，六份满分 → 量表没有区分力。以后预注册实验时必须加一条：**量表先证明它有区分力**（拿一份故意写坏的样本试判，确认拿不到 4 分）。详见 `papers/experiments/m0m1m2e/RESULTS.md`。
