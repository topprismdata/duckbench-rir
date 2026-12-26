# Phase 0 补遗 — D 层三臂轨迹对照 + 终局映射验证（2026-12-27）

方法：`duckbench run <id> --round N` 官方轨迹阅读器（0.5s 分辨率位置表 + 节点时间线 + 逐局终局），D0/D1/D2-W 三臂同 seed 400 同对手（house:easy）同出生点对照。DUCKTRJ2 二进制解析**不再必需**——0.5s 位置表 + 节点时间线已覆盖诊断需求。

## 1. 三臂对照（seed 400, round 1, vs house:easy）

| 臂 | seek 阶段（空载 0–3.2s） | 拾取转 home 后（携带态） | 结局 |
|---|---|---|---|
| **D0 stock walk** | 正常行走 0.923→0.476m | **持续移动**，13.4s settle **交付 1 只**，14.3s re-seek | L 3–4（对手 32.1s 先完成，我 3 只在手/已送 1） |
| **D1 formal1** | 正常行走 0.923→0.476m | **t=6s 起位置完全冻结**（0.463m，高度 0.045 vs 正常 0.12 = 掉离台面或卡死），僵至 34s 终局，无 recover 触发 | L 0–4 |
| **D2-W rl2 warm** | 正常行走 | **4.1s 转 home 后冻结**，无后续节点变化、零位移，终局 ducklings home **0–3**（一只未送回） | L 0–1 |

round 2（换边）追加：D0 打出 **3–3 level timeout（both lose 0 分）**——与 scoring.how "level at the time-out: 0 for both" 完全一致（实测验证 P0-CAL D/BL 映射 ✓）。

## 2. D 层判定（按 PREREG §1.2 四类合同）
- 指令到达 move：**是**（move 在 seek 空载段正常行走 = 指令链通）。
- 动作裁剪/缩放/维度：无硬错误迹象（空载段运动正常）。
- **判定：合同正确、携带态运动能力缺陷**——"合同正确但实际运动能力差 ⇒ 记录能力缺陷，不冒充接口故障"。
- 精确定位：**RL move 在 brood≥1 携带态下运动输出塌缩**（位置冻结/零位移），空载态正常。stock walk 携带态正常。
- 分流：DX-05 家族（携带态异常）⇒ **C 层立项依据成立**（携带态初始化/课程 C1–C3）；同时 A 层以 stock walk 运行的决策被本数据强化。

## 3. 遥测合同更新（P1-04 终版）
| 类别 | 状态 | 载体 |
|---|---|---|
| 状态机 | AVAILABLE | `duckbench run --round` 节点时间线（含转移时刻） |
| 携带/交付 | AVAILABLE | 节点时间线（settle/drop）+ end 的 ducklings home 计数 |
| 运动（actual vx） | AVAILABLE（0.5s 粗粒度） | 位置表差分；cmd vx=程序常量已知 |
| 捕获 | PARTIAL | 拾取时刻=seek→home 转移时刻；进入捕获范围次数需 DUCKTRJ2 |
| 导航（bearing 误差） | PARTIAL | 位置表 + 巢位几何可推；target_id 需 DUCKTRJ2 |
| 对抗 | AVAILABLE | 对手节点时间线 + end 计数 |
| DUCKTRJ2 二进制解析 | **不再必需**（0.5s 分辨率满足 Phase 0/D 层诊断） | 保留为后续精分析选项 |

## 4. P0-CAL 度量合同补全（终局映射，有源可据）
官方 scoring.how（get-challenge 实测引用）："a win 1, a loss 0, and 0 for both when level at the time-out"。
| 终局 reason | 映射 | 实测验证 |
|---|---|---|
| 我方先 ate_three / 对手超时 more_crumbs 我方多 | win 1 | ✓（34W/13W 等） |
| 对手先 ate_three / 我方 more_crumbs 少 | loss 0 | ✓ |
| timeout **level**（`timeout_both_lose`） | **双方皆 0**（非 ½ 平） | ✓ D0 round2 3–3 → 0–0 |
- D/BL 映射核验完成（mamas-brood v2 无 ½ 平局态；BL 仅存在于理论上平局，实测 0 例）。finished_fraction 定义冻结：**winrate 即完成度口径**（该挑战无部分完成积分——partial credit 不存在，TS pts/round 的 easy 0.656 为混合三档对手下的 pts/round，含 medium/hard 子集，与 easy-winrate 不可比结论维持）。

## 5. 遗留
- 携带态冻结的机制层解释（训练 env 携带物理 vs CLI 差异 / obs 分布漂移）→ C 层 C1–C3 立项后的第一个诊断问题。
- D1/D2-W 的空载段响应曲线（固定转向序列）仍可做（更精细），但携带态塌缩已是主导失效模式，优先级降低。
