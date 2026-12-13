# Sprint R7 新 donor 主线 — Phase B 授权待所有者落盘（收口说明）

登记时刻：2026-12-13。本文件是 `docs/plans/2026-12-13-sprint-r7-new-donor.md` Task 5 Step 2 的**停止分支**交付物：预算表不存在 ⇒ 不写 decision、不启动训练。

## 1. 已完成（Phase A，零训练筛选）

- 胜出 donor：**`dg11r_sc60`**（`duck-rl/submissions/dg11r_sc60`）。
  - 判定 **EXPLOIT + EXPLORE**：`t_finish` 逐 seed 配对中位 **−37.4 ms**（<0），最快段中位 **−21.3 ms**（≤ −15 ms），32/32 完赛。
  - `a3drv`（+26.1 ms）、`dg10`（+7.9 ms）均 **HOLD**。
- 产物：`experiments/sprint-r7-donor-2026-12-13/{prereg.md, phase_a_screen.py, program_sprint-a2-deploy.json, inputs.sha256}`；证据目录 `duck-rl/kb/evidence/sprint-r7-donor-2026-12-13/`。
- 判据冻结于 `prereg.md`（§4/§7b），测量前写定，未就地改写。

## 2. 阻塞点（GOV-1 治理闸，非工程障碍）

`scripts/rl/train_gate.py` → `decide.freeze` → `decide._plan_ceiling` → `approval.plan_budget` 读取的是**所有者侧**预算表
`~/.local/state/duckbench-rir/graph-decisions/plan-budgets.json`。

本机现状（已核实）：

- `~/.local/state/duckbench-rir/graph-decisions/` **目录不存在**；`plan-budgets.json`、`trusted-signers.json` 均缺。
- 设计文档 `docs/specs/2026-12-13-sprint-r7-new-donor-design.md:187-192`（GOV-1 整改）明写：**「在所有者写入该预算表之前，Phase B 不可启动」**，默认交付是 Phase A 全部 + Phase B 预注册材料（可 dry-run 校验、不启动）。
- `sop-package/competition.md:21`：计划上限取自所有者批准的预算表，**不存在就停止**。

这是治理设计，不是我能绕过的：`approval.py` 明确该状态目录「this module never creates it — the owner must provision it」，且计划上限「a request cannot choose its own ceiling」。代理替所有者写这个文件等于**请求方自批预算**（forge 授权闸），而 `decide.freeze` 会把它写进**永不重写**的锚 `kb/decision-policy/registry.jsonl`，不可恢复。因此本步**停**在此，等所有者落盘。

## 3. 需要所有者放置的唯一工件

本轮 decision 为 `RUN`（非 PILOT）。已核实 `decide._plan_ceiling`(L1070) 对 RUN/PILOT 都只读 `plan_budget(plan_id)`；`verify_signature`/`trusted-signers` 仅在 **PILOT** 的独立审批人路径（L935-978）。⇒ **不需要** `trusted-signers.json`、不需要签名；阻塞项就这一个文件。

所有者执行（上限 30 min = Phase B 训练；P3b 的 30 min 过门后另行申请，本轮不预支）：

```bash
mkdir -p ~/.local/state/duckbench-rir/graph-decisions
printf '%s\n' '{"plans": {"r7-donor": {"budget_minutes": 30}}}' \
  > ~/.local/state/duckbench-rir/graph-decisions/plan-budgets.json
```

schema 依据：`scripts/kb/test_decide.py:585`、`scripts/rl/test_budget_gates.py:133` 一致用 `{"plans": {"<plan_id>": {"budget_minutes": N}}}`；`approval.plan_budgets` 也接受扁平 `{"<plan_id>": {...}}`。

## 4. 落盘之后我会做什么（Task 5 → 7）

1. **Task 5**：先写配置取 `config_sha256`/`config_effective_sha256`（顺序不可反）→ 写 `decision.json`（`kind=RUN`、`purpose=TRAIN`、`budget_minutes=30`、`plan_id=r7-donor`、`round_plan.change` 恰一键 `{"DONOR_ARM": [...]}`、`ts_seeds=100-115` 与 `confirm_seeds=8-39` 不相交）→ `train_gate.py` 校验放行（此时不启动）。
2. **Task 6**：`make_bank.py --nodes finish --policy drive=<dg11r policy>` 重建 donor 专用 handoff bank（断言 `policies[0].id`==donor pin、`nodes==["drive"]`、256 states）。
3. **Task 7**：复制 A2R 配置为 `r7_dg11r_sc60_finish.py`（`WARM_MLP` 从 donor 自身热启 `dd1af460…`，**不是** r48 的 `22b448ec…`）→ 经 gate `--detach` 启动 30 min → 核对 `train_s∈[1740,1920]`、`mlx_fallback is null`、`stopped_by=="minutes"` → 导出权重 sha256 校验。
4. **Task 8/9/10**：装配判定（复用冻结 `a2r_assembly_verdict.py`）、P3b（仅过门后）、收口登记。

## 5. 诚实边界

- 本文件不产生任何确认性数字；`2002-2385` 确认带保持 SEALED。
- 「批准训练」已记录为**内容层面**的所有者决策；但 GOV-1 要求预算表以所有者侧文件落盘后方可启动。二者不冲突：文件落盘即视为该批准的执行。