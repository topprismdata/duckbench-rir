# Seesaw RL P0 探针设置（2026-12-19）

## 任务与授权

- TASK:duckbench:seesaw-race:v1。所有者本会话直接授权："选a，移植开RL"（移植 RL 训练链并启动）。
- 治理状态（如实记录）：`plan-budgets.json` 未配置，formal `decide.py freeze` 不可用（approval.py 禁止代建 owner 侧状态）。
  本轮按 2026-12-16 以来的仓库实际惯例执行：kit 预算账（budget-ledger.jsonl）记账 + 本文件事前登记 + 轮后收口文档。
  授权来源 = 会话内 owner 直接指令，非代理自授。

## 本轮唯一改动

在已提交 strategy（entry `7gvk9vozvijd`，本地 TS 8-39 vs medium 0.531）的 gait（steer-walk@1 = mv_515d077e9b30）上启动 PPO：
config `configs/seesaw-race/baseline.py`，TRAINED_NODE `go`（EXTERNAL），HOST raw + RAW_COMMAND {vx 0.35, wz 0, vy 0}（忠实镜像提交件的 obs command 块），WARM_MLP = steer-walk@1，OPPONENT [house:easy, house:medium]，UNBOUND skip，GAMMA 0.995，20 分钟探针。

## 事前登记（冻结于训练前）

- **对照**：warm start 未训策略 = 提交件本体。同口径 TS 对照（kit eval，seeds 8-39 ×2 sides vs house:medium）：**0.531**（34W-30L，2026-12-19 实测）；seeds 0-3 = 0.750。
- **机制读数（预期先变）**：local W/D/L 与 ret 曲线；`fin_rate_self`（progress 项）为正且增长。
- **独立面板（TS eval）**：in-loop ts_eval（seeds 200-215 vs medium）rank_key 不低于 warm start 同面板读数。
- **最低有效改善**：本轮为探针（SCREENING 性质）：只判训练链有效性 + 奖励方向，不设提交门槛。
- **反证条件（何时停）**：(a) 探针末 local 胜率显著低于 warm start 同池对照（机制反向）；(b) unbound（落水/摔倒）率不降反升且 ret 持续 -9 附近（噪声淹没学习）；(c) TS eval 曲线单调劣化。
- **预算**：20 分钟探针 + 3 分钟冒烟（已记 ledger）。今日此前 ledger：sumo-ba120 等（12-16）；seesaw-smoke ×3 失败（RaceAdapter raise，已修复）。

## 移植与验证证据（本轮前置）

- 移植：win "race"（finish_x 线判定 + off_course 出界）、ninja 板（plank_damp 逐种子 U(0,25) 抽样入 dof_damping）、
  plank_tilt/plank_rate/plank_dx/course_y 信号（program.py Sensors）、SeesawAdapter、check_ported 放行。
  源码权威：CLI dist chunk-A3CEHNGJ.js（createNinja 3203-3238、judgeWin 8205+、duel 规则 34UWWVX3.js 3113-3165）。
- **逻辑 parity（tools/seesaw_parity.py）**：TS match run（--save-run）轨迹 replay 经 Python DuelWorld：
  seeds 0-3 与 4-7 ×2 sides、vs medium 与 hard，**16/16 集 PASS**（决策 winner/reason/t/points、逐行 node 迁移、
  node_enter 事件 t/node/via/rule、saw plank 读数、摔倒数全一致）。
- **变异负控制**（证明检查器非空转）：plank_tilt 去掉 tilt 偏置 → FAIL(16)；plank 选取改 far-end-behind → FAIL(16)；
  course_y +0.1 → PASS（预期：course_y 只走 command 路径，replay 关物理不可见，由物理分布检查覆盖）。
- **物理分布（seeds 8-39 ×2 vs medium）**：PY 0.602 vs TS 0.531（差 0.071，64 轮）；reason 形态一致
  （PY fell 19/off 3/down 6/timeout 1 vs TS fell 16/off 5/down ~4）。已知限制：native vs wasm MuJoCo 接触求解差异
  （duel.py 模块文档既有披露），轮次由 ~0.2s 级差距决定，选择一律以 TS_EVAL 为准。
- **抽样对照**：plank_damp 开（0.602）vs 关（静态 0.2，0.500），9/32 种子翻转——抽样有实物理效应；抽样流位
  经 TS 源码穷举确认（seesaw 规则下 ":match" 流仅 theta（未启用）与 3 次 uniform）。

## 停止与后续

- 探针产物只用于判方向，不提交。若方向成立：开 30-40 min 正式臂（OPPONENT 加 house:hard），TS 选带 ckpt。
- 轮后按 SOP §5 收口（GPT 收口规则），登记 knowledge.jsonl。
