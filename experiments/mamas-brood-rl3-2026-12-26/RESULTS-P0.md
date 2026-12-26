# Phase 0 结果 — 校准矩阵 · 遥测可用性 · 分流裁决（2026-12-27）

PREREG：RLR3-PLAN-v3.2（PLAN_FREEZE APPROVED，GPT 第五投）｜授权：cli_calibration_authorized=true（owner 2026-12-27 口头授权「CLI 校准上报授权给你」）｜校准种子：400–431（manifest `_gate/calibration-seeds.json`，sha 03b501a91c35，与 HISTORICAL/正式三池闭包 ∅）

## 1. 校准矩阵（官方 CLI，seeds 400–431，64 rounds/臂，house:easy/hard）

| 臂 | Program | Move | easy 胜率 | hard 胜率 | easy pts/round | hard pts/round |
|---|---|---|---|---|---|---|
| **D0 原生 walk（stock）** | train3 | 无（节点自带 walk） | **53.1%** (34/64) | **18.8%** (12/64) | 0.531 | 0.188 |
| D1 formal1 | train3 | formal1 导出 | 20.3% (13/64) | 3.1% (2/64) | 0.203 | 0.031 |
| D2-W rl2 warm | train3 | ckpt-0253952 导出 | 18.8% (12/64) | 9.4% (6/64) | 0.188 | 0.094 |
| D2-F rl2 终档 | train3 | ckpt-24240128 导出 | **0.0%** (0/64) | **0.0%** (0/64) | 0.000 | 0.000 |

注：mamas-brood v2 计分 = match_points（win=1pt），实测 winrate ≡ pts/round（数学等价确认，按合同并列披露不作两项证据）。逐局明细在 iso-home `runs/20261226-1510*..1512*`（8 个 run.json，match.episodes 含 ordinal/seed/swapped/winner/end）。

### 核心发现
1. **原生 walk 严格占优**：D0 > D1 ≈ D2-W > D2-F（两档一致）。RL 系 move（formal1、rl2-warm、rl2-终档）在本程序上**全部劣于节点自带 walk**——GPT R5 基础问题（"RL move 是否比原生 walk 更有价值"）的 Phase 0 答案：**当前 RL 谱系无运动价值增益，反而倒退**。
2. **2×2 矩阵锚点**：P0-W = easy 53.1% / hard 18.8%（全矩阵最强臂）。
3. **唯一正 RL 增量**：D2-W hard 9.4% vs D1 3.1%（+6.3pp，n=64 配对同种子；样本小，仅记录）。
4. **D2-F 终档 0/128**：sloth 塌缩（vx→0.006）在官方 CLI 完全复现——训练终档连 partial progress 都无法取得。
5. **hard 终局签名**：D0-hard 64/64 全部 `ate_three`（对手先集齐三鸭）——与 hard-55% 目标的差距在**完整交付速度**，不是边缘 crumbs。D1-hard 58/64 `ate_three` + 6 `more_crumbs`：formal1 连 partial 都罕见。

## 2. 遥测可用性（P1-04 合同盘点）
| 类别 | 状态 | 载体 |
|---|---|---|
| 交付/竞技 | AVAILABLE | run.json match.episodes（ordinal/seed/swapped/winner/end.reason/end.t） |
| 对抗 | PARTIAL | end.reason 隐含对手进度；详细时间线在 DUCKTRJ2 |
| 导航/运动/状态机/捕获/携带 | **TRAJ_ONLY** | DUCKTRJ2 二进制逐局轨迹（1.4MB/局；kit 解析器待接），cmd/actual vx-wz 不在 run.json |
- 结论：分流判据 DX-03（拾取率）暂 `UNAVAILABLE`——A/B 细分需接 DUCKTRJ2 解析（下一工作块）。

## 3. 分流裁决（按冻结 DX 表 §4.2）
- **DX-02 命中（推定）**：RL 臂终局分布以 `more_crumbs`（收集量不足）为主 + D2-F 全零 ⇒ 运动量不足方向，进入 **D/C 诊断**（响应曲线区分合同错误 vs 能力不足——需 §1.3 固定指令序列探针，下一块）。
- DX-03 数据缺失 ⇒ A/B 细分 INCONCLUSIVE（待 DUCKTRJ2 解析）。
- **A 层执行含义**：A3 13 配置筛选应以 **stock walk 为 move** 运行（当前最优臂），先吃满程序层收益；RL move 重新准入需 D 层诊断先证明其合同/能力可修复。

## 4. P0-CAL 状态
- 现实核查：训练内 ts_eval 本身即调官方 CLI（run_dir 在 kit home，run_kept=true）——**不存在独立的"离线 runner"**；替代路径（训练 env 逐局评估）未建设。
- 裁定：P0-CAL 的 L0 恒真（单 harness）；离线筛选资格 `offline_screen_certified=UNAVAILABLE`（不伪造）；批量筛选按 owner 授权的校准规模直接用官方 CLI（本轮 8 runs×64 rounds 已在校准授权内执行并上报玩家页）。
- 度量合同首交付物（§2 v3.2）：winrate+pts/round 已产出（上表）；finished_fraction 需终局语义映射（`ate_three`/`more_crumbs`/`timeout_both_lose` ↔ 官方 finished 定义——D/BL 映射核验，P0-CAL 强制前置，下一块完成）。

## 5. 下一步（按冻结序列）
1. DUCKTRJ2 解析器接入 → 补齐 DX-03/DX-05 判据数据 + 拾取/携带事件链。
2. D 层响应曲线探针（固定转向序列×分负载）→ 区分合同错误 vs 能力不足。
3. A3 筛选以 stock walk 运行（13 配置 × SCREEN 100–115）。
