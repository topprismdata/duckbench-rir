# GPT E1/E2 链设计评审裁决归档 — 2026-12-08

**会话**: chatgpt.com/c/6b16de93-369c-83e9-a5da-fc66c5b38c9e
**原文**: `gpt-e1e2-verdict-raw.txt`（331 行，backend-api 取回）
**送审材料**: `gpt-e1e2-part1.md` + `gpt-e1e2-materials.md`（brief: `gpt-review-brief-e1e2.md`）
**总判决**: **CONDITIONAL** — D′ 选型通过，限定整改后执行 dry-run；dry-run PASS → GO 正式发射（无须重审架构）。

---

## 1. 六问裁决

| 问 | 裁决 | 要点 |
|----|------|------|
| Q1 K=20 阶梯 | **PASS** | K=20 冻结（λ 粒度 5%×λ/档，端点精确） |
| Q2 预算容差 | **PASS** | 链终局 75,005,952 vs E0 ≈75.0–75.3M，BUDGET_TOLERANCE=0.35%，实测登记 |
| Q3 事后 state 录制 | **AMEND** | 验收终点 67.5M→**75M**（67.5M 是零塑形起点非 washout 完成点）；冻结确切种子清单/共同完成集合/第一圈末 3 秒窗口；同报固定 spawn 时间窗口与全部 DNF；seed 741 pool = 开发机制诊断池非独立泛化池；接触力/实际力矩/理论推导力矩/代理量**分级登记**不得混称实测 |
| Q4 dry-run | **AMEND** | 改两层：**DR-A** 调度模拟（75M 全预算，真实 weights 函数，不跑 PPO，ckpt_every 模拟 250k）+ **DR-B** 真短训（200k / ckpt_every=**16384** / minutes 2）。200k 下每 λ 档仅 1000 步 < 8192 rollout，**不得声称短训覆盖全部 20 档** |
| Q5 select-best 稳健资格门 | **AMEND_APPROVED** | 见 §2 规范伪代码；E0 实证支撑（7.5ms result 代价换 mean −645ms / worst −9.08s） |
| Q6 weights(0.45) 笔误 | **PASS** | 正确语义 theta_29=0.9913（其余三 theta 项 0）；config 正确，仅文档修正 |

### ρ_θ 冻结公式（Q3）

```
ρ_θ = (θ̄_chain,75M − θ̄_E0,75M) / (θ̄_chain,60M − θ̄_E0,60M) ≥ 70%
```

WASHOUT_ACCEPTANCE_ENDPOINT = **75M**。

---

## 2. 稳健资格门（Q5 批准的规范伪代码，非 kit 实现补丁）

```python
eligible = [
    c for c in candidates
    if c.finished == 16
    and c.valid_eval
    and c.valid_checkpoint
]

selected = min(
    eligible,
    key=lambda c: (
        c.result,
        c.mean,
        c.worst,
        c.trained_steps,
    ),
) if eligible else None
```

同时冻结：
- 无 16/16 合格候选 → `NO_ELIGIBLE_CANDIDATE`，不得临时放宽。
- 全链 TS best 仅作为开发诊断。
- 正式 G2 候选须完成预注册 washout 预算；主候选 = **75M 终点 checkpoint**。
- E0 历史选中记录**不追溯改判**；新规则回顾性结果并列登记（原规则 ckpt-51257344：5.2525s 15/16 mean 6.0975 worst 15.00；稳健回顾 ckpt-66256896：5.26s 16/16 mean 5.4525 worst 5.92）。
- G1 固定步数分析不受 select-best 修订影响。
- G2 原有判据（84ms、95% CI、全 32 配对种子）**完全不变**。
- 「仅 result 平票时比较 mean/worst」方案**不批准**（无法解决 7.5ms 非平票问题）。

---

## 3. 附件审查额外发现

| ID | 发现 | 处置 | 整改状态 |
|----|------|------|---------|
| PATCH-01 | `ckpt_from_start` 插入签名中间，位置参数调用者可能错位 | 查全部调用点或移末尾 | ✅ 已查（仅 train.py:2463 全 kwargs）+ 已移签名末尾 + kit_diff.patch 重生成 + 87/87 测试 PASS |
| PATCH-02 | 0.9N 前撞 minutes cap 无 final_from → 无 final ckpt/export | 修订异常停止契约，提前退出记 INCOMPLETE_CHAIN | ✅ DESIGN §5/§9/§10 已写入分档契约 |
| DOC-01 | 8192 步占 75M 比例非 0.055% | 修正为 0.01092%；0.055% 对应 15M 边界相对误差 | ✅ DESIGN §4.1.2/§10 已修正（复算 8192/75M=0.01092%，8192/15M=0.0546%） |

另：87/87 单测通过可接受为执行方报告，但**不能替代真实接线 dry-run**（→ DR-B 必要性）。

---

## 4. 正式裁决块（原文摘录）

```
VERDICT: CONDITIONAL
E0_ACCEPTANCE: ACCEPTED_AS_REPORTED
D_PRIME_ARCHITECTURE: APPROVED
Q1_K20: PASS
Q2_BUDGET_TOLERANCE: PASS
Q3_STATE_CAPTURE: AMEND
Q4_DRY_RUN: AMEND
Q5_ROBUST_SELECTION: AMEND_APPROVED
Q6_DOCUMENTATION_TYPO: PASS
LAMBDA: 0.9913
K: 20
CHAIN_STEPS: 75000000
BUDGET_TOLERANCE: 0.35%
WASHOUT_ACCEPTANCE_ENDPOINT: 75M
ROBUST_TS_ELIGIBILITY: 16/16
DRY_RUN: GO_AFTER_DESIGN_AMENDMENTS
PRODUCTION_LAUNCH: GO_AFTER_DRY_RUN_PASS
E0_RERUN: NOT_REQUIRED
PPO_TUNING: BLOCKED
ACTOR_INPUT_CHANGE: BLOCKED
G2_THRESHOLD: UNCHANGED
LEADERBOARD_SUBMISSION: BLOCKED
CAUSAL_STATUS: OPEN
```

**证据边界**（裁决原文）：已审阅附件 A/B/C 全文并复算关键数值；未实际运行 kit、未核查完整仓库调用点及 E0 原始日志。稳健资格门、两层 dry-run 和 75M 正式候选限制属于本次明确批准的设计修订。

---

## 5. 发射前验收门（8 项）

| 门 | 内容 | 状态（2026-12-08） |
|----|------|--------------------|
| D'-01 | G1b 改 75M 终点，冻结共同种子及窗口 | ✅ DESIGN §7 已修订（ρ_θ 公式 + 录制协议冻结） |
| D'-02 | DR-A 全调度模拟通过 | ✅ dr_a_report.txt：9156 iters 模拟，全部阶段边界落在单 iter 内，250k 档 300 ckpt 末位=75,005,952 |
| D'-03 | DR-B 200k、ckpt_every=16384，验证早期周期保存 | ✅ run r37_chain_drb：12 个周期 ckpt（ckpt-0016384…0196608，ckpt_from_start 命名生效）+ 终局 0204800 |
| D'-04 | P0 §6.5 稳健资格门版本化冻结 | ✅ P0-FREEZE v0.2.5 §6.5 |
| D'-05 | 新增参数调用兼容性检查通过 | ✅ 调用点全查 + 签名移末尾 + 测试 PASS |
| D'-06 | 提前停止及 export 契约更正 | ✅ DESIGN §5/§9/§10 INCOMPLETE_CHAIN 分档契约 |
| D'-07 | 文档笔误修正，正式 config/hash 复验 | ✅ DESIGN/materials 修正；init sha256=23a4c104…411c 复验一致；theta_chain.py sha256=9601a7ca614e38b7bf824418fd04eed4e32727f2b5c9c257caf8a9bd2c77a4f8（首次登记） |
| D'-08 | Dry-run stopped_by=steps，终局产物完整且零塑形实际更新 | ✅ stopped_by=steps（204,800≥200,000 自停，24.6s<2min 预算）；stage 1→2→3→4→8→17→25 全切换在 log.jsonl；**运行时 weights 字段直接观测（2026-12-08 补证，升级自 stage 索引推断）**：stage1 θ₂₆=0.991(λ)/其余 θ=0（单密钥无泄漏）；stage2 θ₂₇₅=0.991 且 θ₂₆=0.0（键切换无残留）；stage8 θ₃₀₅=0.843=λ·0.85（衰减步 i=3）；stage17 θ₃₀₅=0.397=λ·0.40（i=12）；stage25 全部 θ=0.0（washout 键置零直接证据，terms 仍记录）；正式 run r37_wheel_chain log.jsonl 同样逐 iter 记录 weights（stage1 θ₂₆=0.991 已观测）；actor/critic 权重实更（Δ≤5.5e-3/0.20，normalizer count=204,800 与步数一致）；policy.onnx vs torch Δ=1.9e-06。规模伪影登记：8192 步/iter 下衰减阶梯 i=0..2 坍缩进单 iter（stage 4→8），75M 正式档每衰减步≈46 iter 全分辨；全程处于 warmup（30 iters>25）——仅验接线，非质量证据 |

**8/8 全绿 → PRODUCTION_LAUNCH 条件（GO_AFTER_DRY_RUN_PASS）已满足，可进入正式 75M 发射。**（2026-12-08 DR-B 完成时更新）

---

## 6. 整改落点索引

| 修订 | 文件 | 位置 |
|------|------|------|
| 签名移末尾 | duck-rl/lab/learn.py | train() 签名最后一参数；kit_diff.patch 重生成（66 行） |
| 测试断言更新 | r37_wheel_theta/test_theta_chain.py | L189（LAST param 断言）；87/87 ALL PASS |
| 停止语义/ρ_θ/笔误/开放问题裁决 | r37_wheel_theta/DESIGN-E1E2.md | §3.1a/§5/§7/§8.1.4/§9/§10/§11 |
| 稳健资格门 v0.2.5 | r37_wheel_theta/P0-FREEZE.md | 头部版本行 + §6.5 + §10 changelog |
| materials 笔误 | r37_wheel_theta/gpt-e1e2-materials.md | §8.1.4 |