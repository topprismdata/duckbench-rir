# DESIGN — Sumo 复开轮 H-E（raw contact gait）

日期: 2026-12-20 ｜ 状态: **用户已签字**（route=A，提交授权=门禁全绿自动，S1=1201）
方法论: superpowers（brainstorming → 设计签字 → 计划 → 执行）；外部评审: GPT 五轮（kb/external/sumo-he-gpt-r*.md）

## 意图与为什么

sprint 已 #1（2.169058），冲击 sumo。现役 entry ba60（rating 1532 #5）近 50 场 12-31-7 在掉分。
脚本闭合的 rated 证据（`evidence/rated_summary.json`，50 场/300 轮）：**103 轮 timeout 判负 + 26 平**（平 = 终局距离差 ≤3cm），摔倒 0.6 次/轮；对 rosclaw、quacker、lenant 的失利以 timeout 距离判负为主（rosclaw 14/14、quacker 8/9、lenant 4/4），其中 quacker 另有 1 个 fell_off 负轮。假设 H-E：walk-stand 宿主把接触步态封死在 stock walk（本程序相关节点的指令范围上限 vx≤0.19，program.py walk_ranges；非宿主物理能力上限；且 push 节点在 raw 宿主下 params.vx 不进命令块，见 evidence/raw_command_trace.md），raw 宿主可解锁姿态/发力。榜面旁证：rosclaw 绑 7 个 raw move、quacker 绑 crouch+stand+2 raw。

## 目标 / 非目标 / 反目标

- 目标：回答"raw 宿主接触步态在本配方下是否更好"；若更好且过全部门禁 → 部署为新 entry。
- 非目标：不改程序路由（prog 线 5 连否保持冻结）；不加 camper 进训练场（fc1 教训）；不做 sense/视觉线。
- 反目标：用未过门禁的候选换掉 1532 的在榜位；把有限面板的全绿讲成"机制被证明"。

## 已选路线（用户签字）

**Route A（机制验证）**：CTRL（walk-stand 同配方复训）+ R1（raw host，唯一 HOST 差异），同整数 seed S1=**1201**，各 60 分钟，串行。
- 落选 B（只跑 R1 工程筛选）：省 60 min 但宿主效应与配方漂移混淆，GPT 要求降级结论且多一轮复审。
- 落选 C（保守观望）：零风险零进展，ba60 持续被消耗。

## 约束（全部已冻结成合同，字段级出处）

- `contracts/experiment_contract.json`：A2 等墙钟、MLX 后端（回退=INVALID_BACKEND_DRIFT）、S1 于双进程启动前写入 run_record、CTRL-vs-ba60 仅复训漂移观察。
- `contracts/gate_contract.json`：六门 G1-G6 + G_research + G-F；hp 半点整数、分母 hp/(2×rounds)、互斥结果桶、G5 冻结算法、Δd 纯诊断（NOT_EVALUABLE 语义）。
- `contracts/seed_registry.json`：DEV 100-131 / SELECTION 132-167 / FINAL 232-263 / EXCLUDED 8-71；FINAL 单次消费状态机。
- 部署真值表：每臂独立资格；两臂同绿走冻结字典序（camper pts → falls → hard pts → 平手不提交）。

## 用户决定（本设计的"他们怎么定的"部分）

1. 路线 A。
2. **提交授权 = 门禁全绿自动提交**（单签；GPT 循环继续作为质量门，但不再阻塞提交动作）。
3. S1 = 1201。

## 交给执行者的剩余工作

1. R2c 送审（四项残留闭合 + 冒烟证据）→ R3 实现评审 → R4 对抗复审 → R5 执行授权。
2. `bash launch.sh`（串行 CTRL → R1，--seed 1201）。
3. 面板：score_panel.py + diag_delta_d.py，JSON 口径；G-F 状态机落盘。
4. 全绿 → 自动提交新 entry；否则入册 KB、不提交。
5. 官方 invalid "双方 0 分" 语义在 R3 用真实样例核验（评审 caveat）。

## 已完成的前置验证

- 评分器 29 控制全过（含评审六案例表、不变量、invalid/解析异常分离）。
- seed 检查器对 roster 并集 exit 0；CLI 高索引种子支持实测（7000-7001）。
- SMOKE-01 授权冒烟完成：raw 导出 → 官方 CLI 重载 8 轮全节点进路径无错（evidence/smoke/）。
- Δd 脚本真实 run 自配对 EVALUABLE（19 对 median 0）。
