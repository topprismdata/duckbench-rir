# SUMO P0 源码审计合同 (SUMO_P0_CONTRACT.md)

日期: 2026-12-08 ｜ 方法: 源码级审计（未启动训练、未跑 sim）｜ 对应 GPT 第 1 轮裁决 APPROVE_WITH_CONDITIONS (kb/external/sumo-gpt-ruling-r1-2026-12-08.md)

范围: 只回答 GPT 指定的八个检查问题 + UNBOUND 五问 + H01–H10 裁决 + K-S01..S07 证据状态。不扩展为知识图谱。

---

## A. M1 工件冻结（全部 sha256 为本次实测，非转录）

| 工件 | 路径 | sha256 |
|---|---|---|
| program (训练=提交) | home/runs/r35_sumo_m1/program.plain.json ≡ submissions/r35_sumo_m1/program.json | `d844c1d2ad5edb6c4bc2bc995bc53a9529b5c07fce26907911f099585f3694b1` (cmp 逐字节同) |
| 训练 policy 元数据 | submissions/r35_sumo_m1/policy.mlp.json | `bdfed4e51e74ce6898b4f93764d346333a323826fe12b429592e163cc1b9cfae` |
| 训练 policy 权重 | submissions/r35_sumo_m1/policy.mlp.bin | `2cf99b04f14e6134801c7a628fd4b7546e55213dab7063d33069d2d50237714c`（前 12 hex = 提交 moves 里 trained pin `mv_2cf99b04f14e`，自洽 ✓） |
| 导出 checkpoint | submissions/r35_sumo_m1/ckpt.pt | `6208c0da57c7eab8064ccc039315c3c922abd96f45856fcb2590321b8f16c857` |
| 提交合同 | submissions/r35_sumo_m1/submission.json ≡ home/runs/r35_sumo_m1/submission.json | `828e63de6ea3379293f6241b3b8b37e613c33e004a6e7269d52412e98b37523b` (cmp 同) |
| 起点策略 | submissions/r35_sumo_m1/warm_start.json | `6ba03c08001da0f46a2557be4774cbdb8d169966d93e16ef6c6bdba6cb8cbb64` |
| 节点参数快照 | home/runs/r35_sumo_m1/compiled.json | `17866849c9bded9381a45655b871a16e9ef717af80b2e2af94921e1a827b156d` |
| ONNX | home/runs/r35_sumo_m1/policy.onnx | `d66c1b0ff0311f94e4fa52fa2bba9089dc0f70081354bc5f0ef373882495b783` |
| 训练配置 | home/runs/r35_sumo_m1/config.py ≡ configs/e4/sumo_hard.py | `d41c97b95e36bc0be707fb657a847116e1cfcee31c6dcd8c763e47cb1863690c` (同源) |
| 源程序 | programs/sumo-roles.json | `5662d8ad6a2e512bedbf26e45d58af648c597e755ba7065ef553345a44fc3fab` |
| medium 参照 | programs/sumo-medium.json | `b9eed9358352971bb2f78b627e019833669ad285e0d7f5189163b50e2f952a6e` |
| 训练期绑定记录 | home/runs/r35_sumo_m1/node-moves.json | （H09 直接证据，见 §C-8） |

submission.json train 节: kit 1.31.2, config configs/e4/sumo_hard.py, seed 101, 105.77 min (+63.64 继承), session r35_sumo_m1-20261201-124829。

## B. 训练配置冻结（configs/e4/sumo_hard.py，run 目录快照同源）

- PROGRAM=sumo-roles.json; TRAINED_NODE=[home, face, push, find]; WARM_START=alpha_walking; INIT_STD=0.1; LR=1e-4; LR_FIXED=5e-5; WARMUP=10
- GAMMA=0.995（@50Hz → 有效视野 ~4s/200 步；比赛 20s=1000 步）
- STAGGER_START=True; OPPONENT=house:hard; EVAL=[house:medium, house:hard]; UNBOUND="skip"
- REWARD: w_win=10, w_loss=10, **w_draw=0**, w_unbound=10, w_push=2 (gap 0.25), w_centre=0.5, w_up=0.1, w_smooth=0.05
- TS_EVAL: seeds 100–131, every 60s, select=best, final=True
- 未训练 stock 基线 (check seeds 8–39): vs easy 0.82 / medium 0.84 / hard 0.42 pts/round

## C. 八检查项结论（GPT 表逐项）

### C-1 GUIDE.md — 提交与节点绑定合同
- 规则 1: 只有官方 sim 算数（服务器 hidden seeds 重跑=结果），本地全是估计。
- 规则 3: trained move = duck-mlp/1, 61 入 14 出; ≤16 moves/提交; ≤8 MiB 权重; ≤1M MAC/tick; ≤16 层 ≤4096 单位; 权重 ±1e6; ELU α≤10; move 只能挂在 walk/stand 节点。
- 规则 5: 1 attempt in flight; 每 challenge 日限 20 ranked; duel 每日新 entry 10; 00:00 UTC 重置。
- ranked match = 3 secret seeds × 双 side = 6 轮; submit 创建 entry 或**替换**前一个; 服务器排 placement（对 Arena bots）→ rated（对 neighbours）。
- duck-program/2: 节点可带 `"move"` + 可选 `"host"`（默认 card 的）+ `"command"`（raw moves；**默认 = card 的 trained command**）+ `"done"`。
- duck-strategy/1: duckscript + `moves: [{nodes, move, host?, command?, done?}]`；kit 导出与 pull 用此格式。
- ⚠️ **未决（GPT 平台三规则）**: 新版本是否继承旧评级 / 榜单保留最佳还是仅最新 / 评级需多少对局稳定 — GUIDE 未明说。**提交前必须查平台实际行为**；不批准任何"先占位即可保 Rating"假设。

### C-2 programs/sumo-roles.json — 全部状态转换及优先顺序（9 节点全读）
start→open(run-forward 冲刺, cd<0.13 或 touching 或 0.8s→settle)→settle(stand 0.3s→home)→home(walk vx0.19+head_pitch0.5; feed: cb<0.8 前进 / cb>2.2 后退, wz 朝中心转向 clamp±0.6; until: cd<0.07→face / t<14 且 fresh<0.5 且 |ob|<0.5 且 outward 且 cd<min(0.22, ring−0.2)→push)→face(原地转 wz0.6 或 fresh<3 时朝 ob 转; cd>0.12→home / push 条件同上→push / |ob|>0.9→spin)→push(walk vx0.19, feed wz=clamp(2·ob); cd>min(0.3, ring−0.14)→home / fresh>1.0→find / |ob|>1.0 或 (!outward 且 cd>0.1)→home / 3s→home)→find(原地转朝对手; fresh<0.2 或 cd>0.15→home / 3s→home)→recover(get_up, done→home); spin_l/r(turn move; ob 回 0.3 内→face / cd>0.17→home / 2.5s→face)。
- let 块: 航位推算中心 (cx,cy from h0 朝向), outward, ring=0.5−0.04·max(t−15,0), fresh=目标新鲜度, ob=对手方位角, cb=中心方位。
- 战术含义: T1 中心防守 = home 节点保持 cd<0.07 + outward 推; push 是主动进攻（3s 上限）; 15s 后 ring 收缩至 0.3 → push/home 阈值 min(0.22, ring−0.2) 自动收紧（与 H04 联动）。

### C-3 programs/sumo-medium.json — 与 stock 策略的实际区别
- 官方 house medium bot 程序（kit<1.29.0 起点）。10 节点全 stock walk skill，**无 move 绑定**: seek(中心 chasing)→left/right/shove(1s→back)/back(1s→find)/find/home/home_left/home_right/recover(get_up→find)。
- GUIDE L154: sumo 官方 kit config = configs/sumo/baseline.py = medium bot duckscript + walk 节点训练 move 对 easy; 未训练 = 镜像 medium 得半分。
- M1 用的是 e4 变体（sumo-roles + house:hard），**非官方 baseline 路线**。S5 实验（medium program × M1 policy）须先查 observation/动作节点/policy 绑定/模型输入兼容性（GPT 条件）。

### C-4 configs/e4/sumo_hard.py — 当前配置与实际生效参数
见 §B。生效路径补充: node_moves (kit 1.19.0+) 把源程序的 move 字段经 TS loader 绑定（raw move 的 command 从 card knob 默认填充），产出 program.plain.json 成为 cfg_mod.PROGRAM；`env_moves` = _FIXED_MOVES + base_moves，一个节点只能有其中一种（train.py main 有硬检查）。run 目录 node-moves.json 即该绑定的落盘记录。

### C-5 Environment reward — 胜负、超时、平局判定
- 支付: w_win=+10 / w_loss=−10 / w_draw=0（**平局无信号**）; w_unbound=−10（跌倒截断罚）; 过程项 w_push/w_centre/w_up/w_smooth。
- 终局规则 (challenges/sumo.py L5-9): 20s 回合; 坠落 = trunk 低于 platform.height−fell_off_drop_m; 15s 起安全圈 0.5m→20s 0.3m 线性收缩，圈外 = lost (red_zone); down (tilt>60° 持续 0.5s 至复原) >3s = lost; 20s 判定 = trunk 离中心近者胜，draw_band_m 内 = draw; 双方超时都 lose = lost。
- MatchPoints (metrics.py): win 1 / draw 0.5 / loss/invalid 0；points 在 decision 行 = 1/0.5/0。
- K-S05 映射: +10/0/−10 ↔ 1/0.5/0 线性对应成立；但 w_draw=0 使平局在训练目标里不可见（ HOLD 项，GPT P2-#5）。

### C-6 UNBOUND 实现 — 终止、截断、价值传递（五问逐答）
源码: duel_env.py 模块 docstring L21-26 + step() L193-224; lab/learn.py:347; env.py:869-871。
1. **真 terminated 还是可 bootstrap 的 truncated?** — UNBOUND="skip" 模式下，跌倒 → get_up（未训练节点）= episode **终止**（end_reason="unbound"，−10 罚，无结果支付，**无 bootstrap**）→ 真 terminated。其余未训练节点 (open/settle/spin_l/spin_r) **不是终止**: step 内由 duckscript 自带 move 透明跑完 (w.advance)，该行即 step 的行，decided 时结果照常支付。
2. **离开训练节点时是否有 reward?** — 有: 决策结果支付 (+10/−10/0)，含 20s 超时判定（离中心近者胜，draw_band 内平局）→ 超时是 **decision，非截断**。跌倒路径付 −10 unbound 罚。
3. **后续完整比赛胜负是否回传?** — 20s 判定完整支付（全 horizon 决策已付）; 跌倒截断路径**不回传**终局（episode 提前结束）。
4. **再次进入训练节点是否开始全新 episode?** — 是（跌倒即 episode 结束，下一 episode 全新 reset）。
5. **Value function 能否跨节点边界估计后续收益?** — rsl_rl PPO 内部已折叠 timeout bootstrap (learn.py:347); 跌倒截断是真 terminated + −10，policy 永远看不到 recover 之后的终局 → **跌倒处信用分配确实断裂**（H01/K-S03 机制证实）。
- STAGGER_START 只切每 env 第一个 episode 的随机 tick，是 bootstrapped timeout; 其余 episode 无 cut（_cut_k 每 reset 清 None）。
- **结论**: 训练任务 ≠ 完整比赛**仅在于跌倒截断**这一处；决策结果（含 20s 判定）完整支付。比 GPT 假设温和，但 H01 机制真实存在。

### C-7 Observation schema — 变量单位、方向、坐标系
- 61 维 stock policy obs（平台固定，**不含对手**；duckscript 经 command 块 target_*/goal_* 传 steering）; critic 另加 6 维（heading 系速度/双距离/间隙/t/duration）。
- 坐标系: ring 中心 (0,0) 世界系; platform.height=0.625m 高于地板; z_self = trunk 高于台面 (m)。
- 速度 m/s 径向（+ 向外）; ob = 对手方位角 rad ∈ [−π, π]，+ 左。

### C-8 Submission exporter — 修改后的 program 是否完整进入提交物
- **H09 全闭环（三层证据）**:
  1. program.plain.json ≡ submissions/program.json（cmp 逐字节同，哈希 d844c1d2…）;
  2. submission.json moves 节 pins 与官方 baselines/sumo/house-hard.json 完全一致（同 4 pins）→ 库 move 即官方库 move;
  3. node-moves.json（训练期 TS 绑定落盘记录）: open→base-run-forward@3 pin mv_73b46082d686 host raw cmd {vx:0.7}; settle→base-stand-still@2 pin mv_1ecfe3edffcb cmd {}; spin_l→base-turn-left@2 pin mv_e3ef50da734f cmd {wz:1.5}; spin_r→base-turn-right@2 pin mv_f4a8b352378d cmd {wz:−1.5} — **与提交打标的 command 逐字一致**。
- card 默认值 CLI 实测: base-turn-left@2 wz default 1.5 (range 0..2.1); base-turn-right@2 wz default −1.5 (range −2.1..0); base-run-forward@3 vx default 0.7 (range 0.6..0.7); base-stand-still@2 vx default 0。训练时 command 由 card knob 默认填充（node_moves docstring + GUIDE duck-program/2 "command 默认 = card 的 trained command"）→ **训练行为 = 提交行为**。
- recover (get_up) 无 move 绑定 = stock skill ✓（GUIDE: move 只能跑 walk/stand 节点）。
- compiled.json 本质: train.py:863 `prepare --compiled` 的**节点参数快照**（仅 start+nodes.skill+params，验证用）；sim 实际运行的是 duel.py:205 `--program-full` 完整编译（duel_config 内编译 → DuelWorld.set_side）。两者同源 program.plain.json。plain 程序保留 feed/until/max_time（状态机完整），仅 move 字段被剥离。
- warm_start.json = duck-strategy/1: program.json + 同 4 库 move（同 pins/commands）; 训练节点 [home,face,push,find] 起点 = alpha_walking 权重。
- **未来战术编辑的验收程序**（P1 起每次改 duckscript 后执行）: 重训练/导出后 cmp program.plain.json vs 源程序语义 diff + 重算哈希 + 核对 submission.json moves 节 pins 不变（库 move 不动）+ policy.mlp.bin 哈希前缀 == trained pin。

## D. H01–H10 逐条裁决

| ID | 坑 | 裁决 | 依据 |
|---|---|---|---|
| H01 | 训练 episode ≠ 完整比赛 | **部分证实，比假设温和** | 仅跌倒→recover 路径截断（真 terminated、无 bootstrap、−10）; 20s 超时是已支付 decision; 其余节点切换不截断（§C-6） |
| H02 | Stock program 与 policy 共适应 | **成立（结构事实）** | M1 在 sumo-roles 特定状态分布训练（§C-2/C-4）; T* 改变进入 push 的状态分布 → 必须 2×2 消融（P2） |
| H03 | 多 checkpoint 实属同一战术族 | **部分可验** | 单 run 单导出 policy（§A）; run 目录有 ~50 个 ckpt-*.pt/onnx（同一战术族内进度点）; 跨战术族多样性待 P1 对手池实验 |
| H04 | 红圈收缩改变状态转换有效范围 | **证实（双侧一致）** | challenges/sumo.py: 15s 起 ring 0.5→0.3; duckscript ring=0.5−0.04·max(t−15,0) 与之一致; push/home 阈值 min(0.22, ring−0.2) 动态收紧（§C-2/C-5）。动态安全余量 m_pred 的 DSL 支持待查（P1） |
| H05 | 状态转换频繁抖动 | **待实测** | 状态机有阈值+时限结构（push 3s 上限、find 3s、spin 2.5s）; 驻留时间/切换次数须轨迹日志（P1 screening 测分布再决定 hysteresis） |
| H06 | 场地换边及出生方向不对称 | **部分审计** | duckscript 用航位推算（cx,cy from h0 朝向）+ 相对量（ob/cb/outward）设计，对朝向对称; spawn 侧实验留 P1 |
| H07 | 对手倒地信号被误当胜利 | **规则层已审** | 对手坠落 = 对手 lost = 我方 +10（规则正确，非误读）; 行为层风险（policy 学会"等对手倒"）留 P1 轨迹验证 |
| H08 | 本地 BT 与官方 Elo 混用 | **实证在案** | K35b: M1 本地 house:hard 84% 胜率 / +25½ pts，官方 rating 1353 < baseline 1384 → 迁移缺口真实存在; 纪律: 只有官方 sim 算数（GUIDE 规则 1） |
| H09 | 导出 program 与训练 program 不一致 | **排除（三层证据闭环）** | §C-8: 逐字节 cmp + pins 对官方库 + node-moves 绑定记录 = card 默认值 |
| H10 | 缺少独立战术族留出池 | **未建（P1-04 待做）** | 计划: 领先两个战术候选进独立留出评估（固定种子池，与 screening 池不重叠） |

## E. K-S01..S07 证据状态更新

| ID | 主题 | 原状态 | 现状态 |
|---|---|---|---|
| K-S01 | House 指标存在 player-board 迁移缺口 | OBSERVED | **OBSERVED（数字在案）**: K35b 本地 84% vs 官方 rating 低于 baseline |
| K-S02 | Duckscript 战术层属于可优化提交物 | DECLARED，待原件绑定 | **已绑定原件**: sumo-roles.json 哈希 d844c1d2…（plain）/ 5662d8ad…（源）进提交物（§C-8） |
| K-S03 | 节点切换可能截断终局信用分配 | HYPOTHESIS | **源码证实机制，轨迹验证待做**: 仅跌倒→recover 截断（§C-6）; 按 GPT 纪律，根因声称须待 P1 轨迹证据 |
| K-S04 | Gamma 与完整比赛视野的关系 | DERIVED，频率待核验 | **配置级证实**: GAMMA=0.995 @50Hz → ~4s/200 步视野 vs 20s/1000 步比赛; 叠加跌倒截断 → 长视野价值传递受限 |
| K-S05 | +10/0/−10 与 1/0.5/0 的收益映射 | DERIVED | **证实**: 线性映射成立（§C-5）; w_draw=0 → 平局训练不可见 |
| K-S06 | 对手行为多样性 ≠ checkpoint 多样性 | RESEARCH_PRINCIPLE | 不变（P1-01 原生对手收益矩阵验证） |
| K-S07 | 本地竞技代理不等价于 M-D0 | CONSTRAINT | **强化**: K35b 迁移缺口 + K51（官方=24 隐藏种子 best-12，check seeds 是弱代理） |

## F. 未决项（进入 P1 前不阻塞，提交前必须关闭）

1. **平台三规则**（评级继承/最佳 vs 最新/稳定对局数）— GUIDE 未明说; 第一次提交前查平台实际行为（GPT: 不批准占位保 Rating 假设）。
2. **轨迹证据**（H05 抖动分布、H07 行为层、K-S03 根因）— P1 screening 产出。
3. **spawn 不对称实验**（H06）— P1。
4. **m_pred 动态安全余量的 DSL 支持**（H04 建议）— P1 查 duckscript DSL。
5. **S5 兼容性四查**（medium program × M1 policy: observation/动作节点/policy 绑定/模型输入）— GPT 条件，S5 前置。

## G. P1 进入条件（本合同交付即满足）

- [x] M1 工件冻结 + 哈希（§A）
- [x] UNBOUND/bootstrap 语义（§C-6）
- [x] 状态机 + 终局规则（§C-2/C-5）
- [x] 提交合同 + H09（§C-1/C-8）
- [x] obs schema（§C-7）
- [ ] S0–S5 战术方案 + G-SUMO-PROXY 门 G0–G6（下一步交付）
- [ ] GPT relay 5 轮评审（standing 纪律）

## H. 纪律（standing，沿自 K53/K54 + GPT 裁决）

- ≤3 次正式提交（退化也计，唯一官方回执对账）; 三类合同: 战术突破 / 联合优化 / 最终候选，不平均分配、不占位。
- 预注册阈值看完结果不得改（K53）; 勿信 kit 自动 select; 训练期不跑 sim/eval; best-half 口径; 勿 --publish-weights。
- P2 2×2 消融: Δ_tactic=B−A, Δ_policy=C−A, Δ_interaction=D−B−C+A，同对手池同评估条件。
- P3 每轮单一改变（R0 边界语义 / R1 对手分布 / R2 Gamma / R3 PBRS / R4 新训练节点），禁止同轮多改。
- GPT 免责沿录: 第 1 轮未审本地源码; 本合同即源码级回答。