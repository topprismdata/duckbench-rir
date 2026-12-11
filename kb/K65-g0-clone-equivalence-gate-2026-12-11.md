# K65 · G0 零训练克隆等价性门禁：工具已建成，裁决 **NOT_EVALUABLE**（2026-12-11）

> 上游：GPT R3 执行裁决 `SPRINT-GPT-R3-EXECUTION-CLOSEOUT`（G0 OPEN、LAUNCH_ONLY BLOCKED）、K59 条件放行纪律、K64。
> 结论先说：**门禁工具全部实现并通过单测（18 项）；但本 kit 无法在 sprint 上评估程序模式，故裁决是 `NOT_EVALUABLE`，不是 PASS。**

## 1. 为什么需要 G0

GPT R3 Q2 定的干预是 `CLONE_THEN_PHASE_SPECIALIZE`：先证明「三相位程序结构本身不改变已训练策略行为」，再给 launch 节点花训练预算。否则后续任何成绩变化都无法归因于训练。

## 2. 已交付（可用、可复算、可拒）

| 件 | 作用 |
|---|---|
| `tools/g0_record.py` | 逐 tick 记录 14 维动作、节点进入事件、finish_t、done 事件、动作轨迹 sha256；复用 `m0_replay.replay_one` 的 `action_filter` 钩子与 `train.node_moves()`，不改 env |
| `tools/g0_assert.py` | A1–A7 逐项断言 + Tier B 诊断；`PASS ⇔ C-strict A1..A7 全真`；seed 集合不等即 fail-closed（不做交集） |
| `tools/g0_run.py` | 一条命令跑三份记录 + 断言 + 原子写 6 个产物；退出码 0/2/3 |
| `programs/sprint-g0-c-strict.json` | C-strict 克隆：launch/drive/finish 同绑 r45 policy |
| `configs/sprint/g0_replay.py` | 门禁专用 env 配置（`RUN_PROGRAM=True`、`TRAINED_NODE=drive`） |
| `docs/specs/2026-12-11-g0-clone-equivalence-gate-design.md` | two-clones 口径（C-strict 放行 / C-stock 诊断） |

单测：初始实现 18 passed（assets/record/assert/run）；终审整改（C1/C2/I4/I5/I6/M11）后合计 **27 passed**（加 `test_g0_register` 与 `test_g0_fixes`）。

## 3. 实测裁决：NOT_EVALUABLE（诚实终态）

- sprint 的 `info` 有 `program_runtime`，**没有 `runtime`**；`duck_rl/env.py:_program_setup` 要求 `info["runtime"]`（crossy-duck、red-light 两者都有）。⇒ 训练 env 在本 kit 上跑不了 sprint 的 duckscript。
- **反向证据（假绿警报）**：不开 `RUN_PROGRAM` 时，三份记录（baseline / C-strict / C-stock）逐 seed 完全相同（均 115 tick、同一 traj hash `5251a7c7e5`）——程序根本没生效。若照此报 PASS，就是「测量器测错对象」。
- 开 `RUN_PROGRAM=True` 则抛 `ValueError: ... has no runtime block`。工具把这类错误转成 `ProgramRuntimeUnavailable`，runner 写 `g0_verdict.json: {status: NOT_EVALUABLE}` 并退出 3。

## 4. 解锁条件（未变，且更明确）

G0 要能被评估，须先满足其一：
1. sprint 的 info 导出 `runtime` 块（ts/prepare 对已移植 mechanic 的 solo Challenge 才写它）；
2. kit 让 `program_runtime` 可直接驱动 env 程序模式。

在此之前（三态分离，勿互相覆盖）：

```yaml
G0:
  gate_lifecycle: OPEN          # 门禁本身尚未关闭
  evaluation_result: NOT_EVALUABLE
  admission_granted: false
LAUNCH_ONLY: BLOCKED            # 训练预算不得用于 launch 节点
```

（GPT 最终裁决 `SPRINT-G0-CLOSEOUT`：CONFIRM / K65 `ACCEPT_WITH_MINOR_ERRATA`；原文 `r29/gpt-verdicts/gpt-g0-gate-ruling-2026-12-11.md`。）工具不需重写，条件满足后一条命令重跑。

## 5. 证据文件

| 文件 | 说明 |
|---|---|
| `duck-rl/home/evals/g0-clone-equivalence-2026-12-11/manifest.json` | 基线 r45（json+bin sha256）、两份程序 sha、seeds 8–39、kit 1.31.2 |
| `.../g0_verdict.json` | `{status: NOT_EVALUABLE, reason, detail, seeds}` |
| `duck-rl/tools/g0_*.py`, `test_g0_*.py` | 工具与测试（可复算） |
| `r29/gpt-verdicts/gpt-r3-execution-ruling-2026-12-11.md` | 上游裁决原文 |
