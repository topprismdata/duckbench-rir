# Sprint R10 prereg 合同补丁（GPT R3/R4 闭合件，2026-12-15）

依据：GPT R3 验收轮收口指示（不再写 v5，交最终 prereg 补丁+核查回执）与 **R4 终审**
（REVISE → 6 项最终整改：两个符号错误、判据闭合、校准治理、仪表非零路径、resolved
config）。本补丁叠加在 `PROPOSAL-draft.md`（v4）之上，冻结时与本文件合并为最终
prereg。R4 治理状态：DESIGN_APPROVED / PREREG_HOLD / TRAINING_HOLD；本补丁即
解除 HOLD 的送审件。

## 0. R4 六项整改落位索引

| R4 项 | 落位 | 状态 |
|---|---|---|
| 1 完成数差符号 | §1 P0-3：ΔN = N_B − N_A | 已修 + 单测 |
| 2 官方聚合符号 | §1 P0-4：Δt_agg = S(t_inc) − S(t_B)；确认带补聚合门；判词优先级 | 已修 + 单测 |
| 3 暴露/运动收益判据闭合 | §1 P0-1：E_B 分母=全部有效 transition；§1 P0-6：护栏失败判词表 | 已修 |
| 4 校准治理 | 独立 `CALIBRATION-PREREG.md`（已冻结）+ §2.4 执行记录 | 已冻结，执行中 |
| 5 仪表非零路径 | §2.2：合成 transition 单测 20/20 PASS（含真实 Δr 与跨 update 归属） | 已完成 |
| 6 配置冻结 | §2.3：seed 锁定 1201 + resolved config diff（唯一差异=clip_upper） | 已完成 |

## 1. 合同补丁

### P0-1 暴露强度门（R4 修正：E_B 分母）

在 v4 §2.2 三条暴露门（累计暴露 transition ≥10⁴、≥25% updates 含 ≥1 暴露样本、
暴露 episode 占比 ≥20%）之外，新增**实际干预强度门**：

- **干预强度 E_B（R4 修正：分母 = B 臂全部有效训练 transition，含未触发干预的）**：
  `E_B = Σ Δr_i / N_B`，其中 Δr_i = 同 state 下 r_B − r_A 的**真实奖励差**（含
  progress 项权重与 DT 折算，从 learner 实际计算的 r 提取，非几何代理）。
  E_B ≥ 0.01 reward 单位/step（设计值；标定治理见 §1 P0-1b 与 `CALIBRATION-PREREG.md`）。
  几何 clip 差 sumd 仍记录（暴露几何指标），E_B 只由真实奖励差计算。

### P0-1b 校准治理（R4 item 4）

校准 run 属于数据驱动的实验标定：**独立冻结** `CALIBRATION-PREREG.md`（配置/seed/
剂量/阈值生成规则），执行记录见 §2.4。规则：校准产物不得成为正式 A/B 臂初始权重、
不参与候选选择；若零暴露则**保留设计值并声明未经经验标定**，不得把暴露门降到接近零；
校准时间单列于 120 min 正式预算之外，计入资源账本。

### P0-2 判决树（三态互斥，v4 §2.3 固化）

- 训练未完成 30 min / 后端身份不符 / 日志或评估缺失 → **VOID**（技术或剂量执行无效）
- 训练完成但暴露门任一不满足 → **INCONCLUSIVE_AT_DOSE**（有效运行、信息量不足）
- 训练完成、暴露充分、但效应 CI 上界 < MDE → **FALSIFY_AT_DOSE**

### P0-3 统计合同闭合（R4 修正符号）

1. **+5 pp 佐证无否决权**：主指标唯一。高速占比未达 +5 pp 时记录
   `SUPPORT_NOT_CONFIRMED`，不改变主指标判词，不事后二选一。
2. **falls 分母写死**：跌倒率 = 发生 ≥1 次跌倒事件的 episode 数 / 32（episode 级占比；
   事件总数另行披露）。非劣效：跌倒率差 95% CI 上界 ≤ +3 pp。
   注：32 seed 下 1 seed = 3.125 pp，+3 pp 边界严于 1 个 seed——**有意识的设计选择**
   （保守），冻结时不再放宽。
3. **完成数差（R4 修正符号）**：**ΔN = N_B − N_A**（正 = B 完成更多）；非劣效：
   95% CI 下界(ΔN) ≥ −1。单测正反例见 §2.2。
4. finish_t 符号（v4 已修正）：Δt = t̄_A − t̄_B，正 = B 更快。

### P0-4 竞技合同（R4 修正聚合符号与判词优先级）

1. **Δt_BA 口径 = 装配对装配**（B 装配 vs A 装配，臂绑 drive、r7 finish、program 字节
   一致）；单节点读数只作诊断，不作竞技判据。
2. **配对均值与官方聚合分离定义（R4 修正聚合符号）**：
   - Δt_pair = mean(t̄_I − t̄_B)（逐 seed 配对，8-39 面板）
   - **Δt_agg = S(t_inc) − S(t_B)**（S = 冻结的官方兼容计分函数，best-16/32 聚合；
     成绩越低越好，故现任减候选，正数 = B 改善）。单测正反例见 §2.2。
   - EXPLOIT 要求 Δt_pair ≥ 10 ms **且** Δt_agg ≥ 10 ms **且** Δt_pair CI 下界 > 0。
3. **独立确认门（64-95）写明**：与主面板同判据（**含 Δt_agg ≥ 10 ms**）、CI 下界 > 0、
   非劣效同 §P0-3，不只看「同向」。
4. **竞技判决函数（R5 修正：恢复 BA_PASS 必要条件，三独立布尔判据）**：

| 判据 | 定义 |
|---|---|
| `BA_PASS` | B 装配相对 A 装配改善 ≥10 ms（Δt_BA 配对，装配对装配口径） |
| `INC_PASS` | B 相对现任：配对改善 ≥10 ms **且** 聚合改善 ≥10 ms **且** 配对 CI 下界 >0 |
| `CONFIRM_PASS` | 独立确认带（64-95）达到预注册确认要求（含 Δt_agg ≥ 10 ms、CI 下界 >0、非劣效） |

```python
def competition_verdict(evaluation_complete, safety_pass, ba_pass, inc_pass, confirm_pass):
    if not evaluation_complete:
        return "UNRESOLVED"          # 统计量不可计算/评估未完成：缺失值≠门槛失败
    if not safety_pass:
        return "FAIL_SAFE"           # 禁止替代现任，记录原因（非劣效未证实≠安全性恶化）
    if ba_pass and inc_pass and confirm_pass:
        return "EXPLOIT"
    if ba_pass or inc_pass:
        return "EXPLORE_ONLY"        # 必须记录未通过的具体门及原因，
                                     # 区分干预改善 / 现任替代潜力 / 确认不足
    return "NO_GAIN"
```

`INCOMPLETE_BUDGET` 继续作为**独立预算状态**记录，不进竞技判决函数。真值表测试
（全部 32 组合 + R5 反例：B 胜现任 21 ms 但比 A 退化 10 ms → EXPLORE_ONLY 非
EXPLOIT）见 `test_competition_verdict.py`。

### P0-5 运行冻结（v4 §2.1 补充两条）

- 等墙钟设计接受；结论限定为**固定墙钟预算下的干预效果**；两臂实际
  transitions/updates 差异披露，不事后归因。
- MLX 设备身份：stats.json `learner.name`/`fallback` 字段 + 运行时后端记录
  （冒烟已验证字段存在且 fallback=None）。

### P0-6 全 episode 护栏（R4 要求接入判决函数）

- 条件巡航速度的配对样本 = **两臂均进入 1.0–1.8 s 窗的共同有效 seed 集**。
- 全 episode 运动收益护栏：固定分母 32、固定时间窗 0–1.8 s 累计前进距离；
  B − A 距离差 95% CI 下界 ≥ −0.05 m（设计值，冻结前标定）；窗口前跌倒 episode
  跌倒后**增量位移记 0**（保留跌倒前已取得的累计位移），不静默排除。
- **护栏失败判词表**：

| 条件 | 处理 |
|---|---|
| 共同有效 seed < 24 | INCONCLUSIVE，原因码 **INSUFFICIENT_COVERAGE** |
| 条件速度过门，但运动收益非劣效未建立 | INCONCLUSIVE，保留条件速度正向读数 |
| 条件速度过门，运动收益护栏通过 | MECHANISM_POSITIVE |
| 暴露充分、覆盖充分、效应上界排除 MDE | FALSIFY_AT_DOSE |

### P1-08 追加合同（v4 §3 修正三条）

1. **追加从各臂真实 30 min 终点 checkpoint 恢复完整训练状态**（含优化器状态；
   不从 TS select-best checkpoint 重新开始）。
2. **独立确认面板只在最终候选确定后开启**：若已查看 30 min 的 64-95 结果，
   60 min 追加实验不得再称该面板为未见确认面板（改用新 seed 带或降级为历史复用）。
3. 预算耗尽/墙钟超时导致评估未完成 → 记录 **INCOMPLETE_BUDGET**，不归入 NO_GAIN。

## 2. 冻结前核查结果（2026-12-15）

### 2.1 面板历史审计：64-95 从未使用 ✓

历史面板登记扫描（experiments/ + submissions/ 全部 seed 范围）：
用过 0-7 / 0-31 / 8-31 / 8-39 / 32-39 / 32-63 / 40-63 / 8-63 / 100-115 / 200-215 /
400-423 / 472-855 / 1264。**64-95 未出现在任何面板、策略或实验记录中**。

### 2.2 暴露仪表：合成单测 20/20 PASS（R4 item 5 非零路径）

`test_exp_step.py`（duck-rl venv 实跑，20/20）：
- 区间计数边界值 2.4/2.5/2.6/2.8/3.0：gt24=4、gt25=3、b25_28=1、ge28=2、steps=3
  （严格不等号语义全部正确）
- **真实奖励差（生产系数路径，blocker 修复后）**：config 的 reward() 在项内已乘
  REWARD_PARAMS["w_prog"]=3.0，learner 的 curriculum 权重为 1.0/项（spec.py weights()
  默认）——真实差 = **DT · curriculum_w(1.0) · prog_coef(3.0) · up · d_geo**。
  train.py 在 DUCK_R10_EXPOSURE 下导出 DUCK_R10_PROG_COEF=REWARD_PARAMS["w_prog"]，
  exp_step 同时使用两因子。单测驱动生产路径：curriculum 1.0 × coef 3.0 → sum_dr=0.042；
  负对照（无导出，默认 1.0）→ 0.014（证明修复改变数值 3×）。E_B = sum_dr/n 入 rec.exp
- **跨 update episode 归属**：exposed 行跨 update 保留 flag、ended 时计数并清 flag、
  未暴露 ended 行不计数——正反两例均 PASS
- **两个符号错误正反例**：ΔN = N_B − N_A（30,32→+2 / 30,30→0 / 30,28→−2，非劣效
  边界 −2 正确拒绝）；Δt_agg = S(t_inc) − S(t_B)（2.221 vs 2.201→+0.020，
  2.241→−0.020）

实现：`lab/learn.py` 模块级 `exp_step()`（诊断-only，无奖励/PPO/权重/pool 改动；
kit_files.json 变更跟踪机制覆盖），`DUCK_R10_EXPOSURE=1` 门控；逐 update 记录
exp{steps, gt24, gt25, b25_28, ge28, sumd（几何差）, **sum_dr（真实奖励差 =
DT·curriculum_w·prog_coef·up·d_geo，prog_coef 由 train.py 从 REWARD_PARAMS 导出）**,
first_step, eps_ended, eps_exposed, frac_gt25, **E_B**}；episode 归属用持久 per-row
暴露标志 + term|tout 边界精确计数。
**生产系数路径 blocker（冻结前自查发现并修复）**：初版 exp_step 只用 curriculum
权重（1.0）漏掉 config 项内 w_prog=3.0，真实 Δr 低计 3×；已修复（train.py 导出
DUCK_R10_PROG_COEF + exp_step 两因子），单测 21/21 + 判决函数 36/36 重跑通过，
短冒烟 r10-smoke-coef 无异常。修复后哈希：`lab/learn.py`
`5dbcb2cc5ff40232804cb8b91f9edfe09997071a5c38007306d13be79ebca524`，
`train.py` `0d08bdd780770fb70e62539acc6dc1900b73b5b40082d0adbf1b98dee2611237`。

冒烟（r10-smoke-instr，1.76 min，已披露）：290/290 updates 带 exp 字段；episode
归属正常；MLX fallback=None；零暴露（0.75 m/s 起步未触及 2.5 m/s——信息量护栏的
预期形态）。

### 2.3 双配置 + resolved config（R4 item 6）

- `configs/sprint/r10_clip25f.py` sha256 `8db77230fafafb470ab633082f91a37ba7d8a0a0df1a9a561807da830e5c8221`
- `configs/sprint/r10_clip28f.py` sha256 `8bba1724bc9503dce9d5aae90be1d4833a2d159a1127400ad7fa326885608bb2`
- **resolved config（运行时展开）**：`resolved_config_A.json` / `resolved_config_B.json`
  （config sha、warm card id+sha、REWARD_PARAMS、ENV、TS_EVAL、**seed=1201 锁定**、
  仪表开关）。机器 diff：白名单外**唯一差异 = clip_upper（2.5/2.8）**；
  config_file/config_sha256 为身份字段（白名单内）。
- 源码 auto-diff（`ab_config_diff.txt`）：docstring 措辞 + clip 行 + 校验常量（白名单三类）。
- 两臂 self-check 均 PASS（warm card sha 65074cfb… = stock walker mv_f37c68365a05）。
- **配方修正**：v4 §2.1 误写 w_smooth=0.1；r9 臂配方实际 **w_smooth=0.05**，两配置
  已用 0.05，以配置为准。
- 初始权重：warm card = 65074cfb255366eda825540931ae0e7c874aa311d6152dc012c8b9835a395d88；
  fresh 优化器/归一化统计。**训练 seed 锁定：1201**（A/B 同 seed；不复用 r9 的 1209）。

### 2.4 校准 run 执行记录（COMPLETED，2026-12-15）

`r10-calib-1999`（config r10_clip28f / seed 1999 / 5.27 min / MLX fallback=None /
DUCK_R10_EXPOSURE=1）：**零暴露**——6.96M transitions、30,764 episodes、exposed=0、
E_B=0、850/850 updates 无暴露。按 `CALIBRATION-PREREG.md` 规则 2：**保留 v4 设计值
（10⁴ / 25% / 20% / E_B≥0.01），声明未经经验标定**，不降低暴露门。校准 run 单列
+5.27 min 于 120 min 正式预算之外（资源账本已记）。

## 3. 剩余开放项（R5 归档修正已落实）

1. ~~校准执行结果回填~~ → COMPLETED（§2.4；GPT R5 §三正式接受四道暴露门为
   **预先指定、未经经验标定的设计值**：≥10⁴ / ≥25% / ≥20% / E_B≥0.01，不再校准、
   不降门）。
2. 非劣效/运动收益边界（+3 pp / −1 seed / −0.05 m）：**保守设计值**（来源：评审
   建议 + 32-seed 分辨率 + K70 差距量级），标注未经经验标定，冻结后不调整。
3. 追加资格已按 GPT R4 专项裁决 **APPROVED_FINAL** 冻结：仅 INCONCLUSIVE_AT_DOSE
   触发一次，MECHANISM_POSITIVE+NO_GAIN 不触发，90 min 及以上 NOT_AUTHORIZED。
4. 奖励折算口径（修正）：真实 Δr = `DT · curriculum_w · REWARD_PARAMS["w_prog"] · up · d_geo`
   （两因子缺一不可；§2.2 生产路径单测 + 负对照为证）。此前「DT·w_prog 单因子」
   表述作废——单因子在 curriculum=1.0 时低计 3×。
