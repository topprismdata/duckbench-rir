# PLAN-r2（2026-12-20）— R1 裁决 17 项整改闭合版

前置: `PLAN.md`（字节保留，作为 R1 送审原稿）；本轮裁决: `kb/external/` 将归档 GPT R1 原文（verdict APPROVE_WITH_CONDITIONS / training NOT_AUTHORIZED）。
本文件逐项关闭 R1-01..R1-12（P1）与 R1-13..R1-17（P2）。配套工件（全部脚本生成、可复算）:

| 工件 | 关闭项 |
|---|---|
| `evidence/build_stats.py` → `evidence/rated_summary.json` | R1-01, R1-02 |
| `evidence/deltad_decode_check.json` | R1-06（P1 可测性） |
| `contracts/experiment_contract.json` | R1-04, R1-14, R1-15, R1-16, R1-17 |
| `contracts/gate_contract.json` | R1-06, R1-07, R1-09, R1-10, R1-11 |
| `contracts/seed_registry.json` + `scripts/check_seed_registry.py`（exit 0 实跑） | R1-08 |
| `contracts/camper_frozen.json`（sha256 30e379d9…） | R1-12 |
| `scripts/score_panel.py` + `scripts/test_score_panel.py`（12 控制全过） | R1-07, R1-09, R1-10 |

## 逐项闭合

### R1-01 数据闭合 — 已关闭
- 全部统计由 `build_stats.py` 从 50 个原始 API match JSON 生成，`checks` 五项全 true：matches=50、rounds=300、round W/L/D=114/160/26、match W/L/D=12/31/7、逐场 points 与逐轮积分零差异、每场 episodes=6（程序 assert）。
- 评审复算的 49/294 系对 §1.2 手工表的加总出入；脚本闭合后确认原始数据无缺失场。整改"禁止手工拼接"已落实：本文件此后所有数字引用 rated_summary.json 键值。
- 窗口区分：本分析 = entry pvl1vjvewbyn 的 API recent-50（84 场生涯中的最近 50 场，窗口起点 2026-12-19）；生涯累计 40–31–13 单独陈述，不混用。

### R1-02 43% 口径 — 已关闭
- 全终止原因 × W/L/D 矩阵（300 轮）：
  | end.reason | W | L | D | 合计 |
  |---|---|---|---|---|
  | timeout | 47 | 103 | 26 | **176（58.7%）** |
  | fell_off | 43 | 25 | 0 | 68 |
  | down | 16 | 21 | 0 | 37 |
  | red_zone | 8 | 11 | 0 | 19 |
- timeout 内胜率 26.7%、负率 58.5%、平率 14.8%；timeout 负占全部轮次 **34.3%**（替换原 43% 表述：43% 是"负+平"合计占比，不再作为失败归因使用）。
- 平局重述：26 平只证明双方终局距离差 ≤3 cm（势均），**不**推导"改善 3 cm 即胜"。距离差分布（P10..P90）列入 Δd 诊断（见 R1-06），区分"双近中心"与"双远中心"两象限一并报告。

### R1-03 因果识别 — 已关闭（假设降格）
- H-E 降格为 **动机级假设**（experiment_contract.causal_claim_limit）："在冻结程序与训练场分布的条件下，raw 宿主可能提供更大的接触步态控制自由度；rated 数据仅支持实验动机，不支持因果归因。"
- 四个竞争解释（接触稳定性 / 非接触占位 / 接触后回中 / 对手长期占心）登记为待检验替代，rosclaw 14 timeout 轮不再用作"接触阶段问题"的证据。
- 179 次摔倒 ≠ 179 个摔倒轮次——falls/round 已按轮次口径重述（0.597，rated_summary.falls_per_round）。
- 直接机制诊断（preregistered diagnostic，不替代官方门禁）：
  1. timeout 轮终局 Δd 配对分布（P10/P25/P50/P75/P90 + 样本量）；
  2. 接触窗口（躯干 xy 间距 < 阈值）内向外径向位移与失稳率；
  3. 接触解除后回中恢复时间；
  4. push 节点接触/非接触分解。
  数据源 = 本地 run traj（DUCKTRJ2 已验证可解，见 deltad_decode_check.json：episode-0 终帧 side_a d=0.135 / side_b d=0.050，Δd=+0.085，与记录胜者 b 一致）；1 由 traj 终帧直接计算，2–4 用躯干 xy 间距作接触代理（touching 旗标不在帧内，登记为几何代理口径）。若 2–4 的代理口径经 R3 实现评审认定不足，则本轮只主张 raw 方案的工程收益，不主张机制验证（评审认可的降级路径）。

### R1-04 实验路线 — 已关闭（选方案 A）
- **选 A（机制验证）**：臂集 = **CTRL（walk-stand，同配方全新复训）+ R1（raw host，同配方，唯一 HOST 差异）**，同 `--seed S1`。R2 混合臂（BASE_STRATEGY + 权重迁移）本轮**取消**（其 R1-05 冒烟义务随之消解；如 raw 路线胜出，另立工程轮再议）。
- "干净单变量/分离宿主效应"表述删除；结论边界改为"固定条件下的宿主效果估计 + 配方种子方差估计（CTRL vs ba60 历史值，诊断 ba60 是否幸运种子）"。
- 披露：同 seed 保证同抽样流，等墙钟不等步数；两臂实际 steps 从 summary.json 记录并披露，不加预算抹平。

### R1-05 R2 实现风险 — 消解（臂取消）
- R2 臂取消后无权重迁移/混合绑定。R1 臂自身的导出兼容性（host:"raw"+command 进 duck-strategy/1、TS 端与官方 sim 端 command feed 一致）列入 R3 实现评审送审件：1 min 冒烟跑完整导出，比对 node-moves.json / submission.json moves 节 / 重载绑定表，归档哈希。

### R1-06 P1 与 G5 不一致 — 已关闭
- 三指标拆分（gate_contract）：G5a = timeout 负轮占比（分面板）；G5b = timeout 集内 pts（分面板）；Δd 配对诊断 = 终局 d_self−d_opp（同 seed×side 双方均 timeout 判定的配对轮），报告分位数+样本量+跨 3 cm band 配对计数。
- P1 预测改写为可测形态："候选的配对 timeout 轮 Δd 中位数 ≤ ba60 同批"（traj 实测；不可测即撤 P1——现可测，见 R1-03）。
- 条件集合漂移风险披露：候选改变终止方式会改变 timeout 子集构成；配对子集分析明示为条件性诊断，不作总体因果结论。

### R1-07 t≥19.5 口径 — 已关闭
- G5 子集 = 官方 JSON `end.reason == 'timeout'` 枚举筛选；end.t 只作一致性检查（timeout 行 t<19.5 → parse violation，门禁判 FAIL）。
- 负向控制：`test_score_panel.py` c1（19.8s fell_off 不入 timeout 集）、c2（18s timeout 行 = violation）通过。
- 空分母：timeout 子集 <10 轮 → G5b = INCONCLUSIVE（永不 PASS），G5 可经 G5a+Δd 诊断通过（合同明文）。
- 评分合同落为 `gate_contract.json` 的 scoring_semantics_frozen + parser 实现，不再停留文字描述。

### R1-08 门禁/留出重叠 — 已关闭
- 三集合互斥（check_seed_registry.py 实跑 exit 0）：DEV=100-131（训练期 in-loop，仅诊断）、SELECTION=64-99（G1-G5 与选臂，历史零暴露——grep 复核：sumo 历史只用 8-31/8-39/8-63/40-63/40-71/100-115/100-131）、FINAL=200-231（一次性冻结复核，sumo 零暴露）。
- 8-63（含 8-39/40-71）本轮**全程禁用**（任何角色）。
- "两臂同绿取优"改为**SELECTION 集的合法用途**（其登记角色即为选臂），选择规则 lexicographic 预冻结：camper pts → falls/round → hard pts → 仍平则不提交。
- FINAL 失败 = 不提交且**不得**换臂重用该池（合同 deployment_rule_frozen.no_repick）。
- seed_registry 登记各池用途、历史暴露状态与冻结时间（frozen_before_first_training: true）。

### R1-09 非退化合同 — 已关闭
- G1/G2 = **固定 bar AND ba60 同批同池非退化**（两者同时要求，半点精确）；G4 falls 分面板各自 ≤ 同批基线（禁止合并抵消）；G5 分面板。
- 非劣效容差：**0**（不得回退；如需容差须训练前冻结——本轮冻结为 0，不走事后解释路径）。

### R1-10 计分合同 — 已关闭
- 单位 = 半点整数（win=2/draw=1/loss=0）；面板 pts = hp/(2×轮数)；阈值全部半点整数：
  | 门 | 池 | 轮数 | 阈值 | 等值 pts |
  |---|---|---|---|---|
  | G1 camper | 64-99 | 72 | ≥113 hp | 0.78472 |
  | G2 hard | 64-99 | 72 | ≥121 hp | 0.84028 |
  | G3 h2h | 64-99 | 72 | ≥80 hp | 0.55556 |
  | G-F 非劣效 | 200-231 | 64 | ≥ ba60 配对 hp（逐项） | — |
- 重采样单位 = seed（双侧合一单元）；候选 vs ba60 逐 seed 配对差 + bootstrap 95% CI（10k）作为诊断披露；不设显著性门，禁止把单面板全绿解释为 rating 显著提高。
- h2h 0.55 明示为**工程准入阈值**，非统计优越性证明。

### R1-11 checkpoint 生命周期 — 已关闭
- final ckpt = 60 min 固定停点；TS-best = kit select=best（DEV 100-131 均值 pts，并列取最早，导出时登记）。
- 准入 = final 与 TS-best **都**过 G1-G5（SELECTION）；部署优先级预冻结 = final（两 ckpt 均绿时）；G6 = 仅诊断非门。
- 禁止在看到 SELECTION/FINAL 结果后改选或加测 checkpoint。

### R1-12 camper 代理有效性 — 已关闭
- `contracts/camper_frozen.json`：文件+sha256 冻结（30e379d99c05e8014030f23f17db2d4064bf9994bcf952cf2c79b5a71e05876d），对手工件无 trained move。
- 角色声明：**本地锚占压力测试代理，非 motherducker 行为复刻、非已验证代理**。motherducker 0.78 摔/轮 vs camper 代理的侵略性差异未标定，camper≥0.78 是**预注册工程改善目标**，不推导真实榜单收益。
- 可观测对比（诚实口径）：camper（本地，静态锚占）与我方对局摔倒率/ aggression 指标未测；本轮不宣称代理效度，仅作固定压力参照（同批 ba60 配对消除其系统偏差）。

## P2 闭合

- **R1-13**：0.19 m/s 重述为"stock walk 的**指令范围**上限"，原文 = CLI probe 帮助文本"a feed of vx, vy, wz … steers the stock walk in m/s, clamped to the walk's ranges (vx at most 0.19)"；不称物理天花板，不宣称接触受力下的实际速度差（列 R3 实测项：track_check 式对比 CTRL/R1 实际可达速度与接触推力代理）。
- **R1-14**：版本冻结在 experiment_contract.fixed_environment（kit 1.31.2 / CLI 0.3.87 / world sumo v3 / M1 Max MLX+rsl_rl 回退披露）。
- **R1-15**：训练 seed 在**发射前**冻结：launch 命令写死 `--seed S1`，S1 于 run_record.json（发射同一 commit 登记）留痕，配置哈希同记。
- **R1-16**：证伪范围改写（experiment_contract.falsification_scope）：两臂失败 = "该配方/预算/门禁下 raw 路线不可部署 + 止损回保守模式"，非"raw 步态机制无潜力"。
- **R1-17**：面板预算显式算术：4 exports × 216 轮（SELECTION）+ ba60 同批 216 + FINAL 384 ≈ 1464 轮；实测速率 32 轮/17.7 s cpu（20261216 run），~40 次调用 × 启动开销 → 45-70 min 墙钟。预算 120 min 训练不变。

## 送审轮次表（沿用评审建议）

| 轮 | 重点 | 状态 |
|---|---|---|
| R2 | 本文件：整改闭合与实验合同 | 送审中 |
| R3 | 实现：CTRL/R1 配置 diff、R1 导出冒烟证据、评分器实跑、Δd 诊断实现 | 待 R2 通过 |
| R4 | 对抗性反例与可复现性（变异测试、复算路径） | 待 R3 |
| R5 | 预注册冻结与执行授权（训练 + 提交授权） | 待 R4 |

训练仍未授权：本轮不开跑。R2 通过后按 R3 清单准备实现件，R5 前无训练。
