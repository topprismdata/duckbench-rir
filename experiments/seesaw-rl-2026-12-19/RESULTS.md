# Seesaw RL P0 结果与收口（2026-12-19）

## 结果（candidate = `duck-rl/submissions/seesaw-p0`，TS select best ckpt）

| 池 | 对手 | mean | W-D-L |
|---|---|---|---|
| 8-39（choose） | house:medium | **1.000** | 64-0-0（warm start 0.531） |
| 8-39（choose） | house:hard | **0.781** | 50-0-14（v5 提交件 0.445） |
| 40-71（confirm，首读） | house:medium | **0.938** | 60-0-4 |
| 40-71（confirm，首读） | house:hard | **0.945** | 60-1-3 |
| 200-215（in-loop TS panel） | house:medium | 峰 0.922 | 曲线 0.55→0.922→0.36 |

- 未训基线复核：`warm_start.json`（提交件镜像）8-39 vs medium = **0.531**，与提交件实测逐位一致 ✓
- 训练曲线：start 0.562 → 峰 0.922（6:29，32% 处）→ 后段劣化到 0.36（std 0.1 探索侵蚀精细步态的典型形态）；
  select=best 锁定峰值 ckpt，导出物 = 峰值权重（numpy vs onnxruntime 1.9e-6 通过）

## 提交与榜位

- entry：**`@topprism v4`，rating 1552，榜 #1**（provisional 2-1-0）；替换 v5（`7gvk9vozvijd`，1222）
- 首战：**W 5–1 vs @scrooge**（当时 #2）、W 6–0 vs Arena medium、L 1–5 vs @quacker-yyc（1544，现 #2）
- 提交回执：23 entries 剩余；--author agent，train 标注如实（glm-5.3-flash+duck-rl PPO · 21 min · M1 Max）

## 探针判决（对照 PROBE-SETUP.md 的事前登记）

- 机制发生：是（fin_rate/prog 项起作用，local W/D/L 由负转正）
- 成绩改善：是（全部池、全部对手大幅超过 warm start）
- 反证条件：均未触发（未出现"劣化于对照"的终态；TS 面板峰值远超起点）
- 结论：**RL 方向成立**；后段劣化提示下一臂收敛措施（低 INIT_STD、低 LR、best-ckpt 续训）

## 治理记录

- 本轮训练/提交按 2026-12-16 以来仓库实际惯例执行（kit ledger 记账：train charged 1251 s + 冒烟 190 s；
  本文件事前登记 + 轮后收口）；formal `decide.py freeze` 不可用（owner 侧 `plan-budgets.json` 未配置，
  approval.py 禁止代理自建）；授权 = 会话内 owner 直接指令（"选a，移植开RL"）+ 既定比赛目标（拿冠军）。
- 提交替换的是自己的 entry（平台规则允许，v5 停打但比赛留在 rating 历史），非不可逆发布；权重未 publish。

## 移植验证（本轮前置，摘要）

16/16 replay parity（决策/迁移/事件/saw 读数/摔倒数）+ 变异负控制 2/3 抓到（course_y 走 command 路径属预期盲区，
由物理分布覆盖）+ plank_damp 抽样物理对照（开 0.602 / 关 0.500）+ 未训基线 0.531 精确复现。

## 后续（p1 守擂臂）

configs/seesaw-race/p1.py：--init p0 best、INIT_STD 0.05、LR_FIXED 5e-5、OPPONENT [easy 0.5 / medium 1 / hard 2]、
30 min。理由：榜位差 8 分且 provisional，quacker/scrooge 持续打分；hard 池 14 负是主要丢分面。

## 追记（2026-12-19，收口审计）

1. **种子池记账**：8-39（choose）与 40-71（confirm）均已对 p0 首读消耗，进入历史。p1 及后续臂的盲选池改用
   **未读段 72-103**（本地任意种子可仿；官方 24 隐种子在服务端不可本地读）。200-215 仍是 select 面板（不作确认池）。
2. **提交链**：`scripts/rl/submit.py` 正式链（--decision-id + PRECHECK_OK）因 owner 侧预算注册表缺失不可用；
   本次经平台 CLI `duckbench submit` 直接提交（owner 会话内授权 + 12-16 以来惯例）。**owner 已于同日追认**。
   下轮提交前仍先向 owner 报明范围再动手。
3. **权重公开范围**：duel challenge 的 entry 权重私有（服务端只用于打赛，不可下载；未传 --publish-weights），
   不触发 SOP §6 的"权重公开"审批面。程序（duckscript）公开可见，与 v5 同口径。
4. **导出物 = best ckpt 复核**：p0 导出在 8-39 实测 1.000/0.781；若是 `last` ckpt（末段 0.367 面板）不可能达到
   ——select=best 生效，无 winner's-curse 独占解释，但 0.922 峰值面板（σ≈0.09）仍以 8-39/40-71 两独立池佐证。
5. p0 的 64/64 逐局健康检查（p1 结束后已补，8-39 vs medium 官方 eval 重跑）：64 W · 0 falls · 0 flags ·
   全部 reason=finished_first；完赛 t min/med/max = 11.6/14.3/20.0 s（sd 1.35，无毛刺离群）。复跑 mean 仍 1.000，
   结果可复现。64/64 是干净稳健过线，非故障收割。产物 experiments/seesaw-rl-2026-12-19/p0_health_8-39.json
   （per_seed + rounds 逐局，/tmp 易失已归档）。

## p1 结果（2026-12-19，回归，不提交）

- p1 跑满 30 min（1894 s，exit 0，10.9M env steps）。TS 面板口径：best-by-TS **0.812/round**（78W-1D-17L of 96 =
  16 种子 × 2 边 × 3 对手加权池，BT ~1394，worst seed 0.000），出现在开跑 2% 处（= init + ~262k 步的 0:30 ckpt）；
  末段面板 0.625。**分对手：easy 0.781 / medium 0.844 / hard 0.812。**
- **判定为回归而非平台**：导出物 vs medium 0.844，低于 p0 best ckpt 的 medium 0.938（同口径，p0 的 train.log
  原文 [easy 0.906 / medium 0.938]，0.922 为两对手 pooled 均值）与 40-71 确认带 0.938——续训把 medium 面打弱了。
  未过复提门，导出物弃用，**提交位保持 p0 导出物不变**。
- 结论：从 p0 best 出发，lr 5e-5 + hard 加权池 + std 0.1（--init 强制继承 ckpt std，config INIT_STD 无效）为负杠杆；
  与 p0 同型的后段侵蚀从更高起点更快出现。
- p2 杠杆 (a) 已启动（侵蚀信号触发：对 scrooge 首现 2-4 败局、rating 峰 1581 回落 1565）：
  p0 ckpt 的 actor `distribution.log_std_param` 烘成 ln(0.05)（其余张量零改动，断言验证），从该 ckpt --init，
  沿用 p1 config（加权池 + lr 5e-5）——对 p1 单变量 = std。30 min，log 实证 std 0.050 生效。
  判据：TS 面板 vs medium ≥ p0 的 0.922 才复提；再出零改善/回归即停止追臂。
  候选 (b) lr 消融、(c) pure-hard 池保留待用。
- 榜位追记（同日）：峰值 1581（6W-3L-1D，含对 quacker 首胜 4-2）→ 1565（新败 scrooge 2-4，m_y5zpaqfs1x）。
  对 scrooge 累计 3W-2L、对 quacker 1W-1D-1L。quacker 1545 / scrooge 1521。

## p2 结果（2026-12-19，回归，判停）

- p2（std 0.05 烘入 init ckpt，对 p1 单变量）跑满 30 min。best-by-TS **0.786**（75W-1D-20L of 96，BT ~1346，
  worst seed 0.000）；分对手 **easy 0.781 / medium 0.750 / hard 0.828**。std 全程 0.050 无漂移（杠杆确实生效）。
- **medium 0.750 < p1 的 0.844 < p0 的 0.938（同口径）**：低噪声没有救回 medium，反而更差；easy 也两臂连续
  回归（p0 0.906 → 两臂均 0.781）。std 被排除。
- **【假设而非实测】回归的领先解释是"从 p0 最优点出发的梯度步伤害 medium 面"，但两臂共享 --init 混杂**
  （--init 重置 optimizer 且 critic 重新 warm-up，早期 actor 更新对着未收敛的 critic ——train.py help 原文），
  因此不能区分"梯度伤害"与"warmup 瞬态"。若未来重开臂（跌出 #1），**--resume（保留 Adam moments、无 critic
  warm-up）或 warmup/LR-ramp 控制是机制上不同的杠杆**，优先于 std/lr 网格（已被排除）。
- **按事前判停条款停止追臂**（两臂连续回归，冻结条款触发）。lr 消融与 pure-hard 池的先验已转为负
  （最低合理 lr 5e-5 仍回归）；若未来重开：优先序 = (i) --resume / warmup 控制臂（排除 --init 混杂）、
  (ii) 全新奖励项设计（如完赛时间差项）、(iii) pure-hard 池；std/lr 微调不再单独开臂。
- **提交位保持 p0（1565 #1）**。守擂策略：watcher 续跑；若跌出 #1（quacker 反超）再议新探针，否则不动。

## 多赛事复勘（2026-12-19，wheel 误判纠正）

- **wheel θ 链已完整执行过**：r37_wheel_chain 跑满 75,005,952 步（self-stop @ frac≥1，sps 15031，82.91 min）
  并已提交——**榜上 5.08s entry 就是它的导出物**（board 自报 "1 h 22 min" 与 82.91 min 逐分吻合）。
  我曾误判"θ 链未试过"并发了同配方重跑臂（wheel-theta-r37），**发现后已杀**（约省 65 min @ 15-19k sps）。
- θ 链（GPT 净角位移杠杆）的设计答案已记录：**5.08s，rank #3，worst 15.00 DNF**——θ 课程没能消除 DNF。
  计分口径 best-12-of-24：DNF（计 15s）只在 DNF>12 时才进均值；0.55s 缺口在 best-12 的完赛时间里，
  **真正的杠杆是完赛速度，不是防摔**。wheel 在"同一 move + PPO"路线上已饱和（r37/r37c/e0_rebuild/w50/w30
  全部落 5.08-5.31）；再开臂只应是新奖励结构设计（速度项），且需新登记。
- **wheel-r37c**（baseline config 续训实验，22.3M 步，103.11 min，state=done）：policy.onnx 转 mlp 后已配对评分
  （seeds 8-39，与现役 r37 同种子）：**mean 5.494 vs r37 5.363——更慢，不提交**。wheel 的"同 move+PPO"路线
  正式关闭：θ 链（已提交）与 baseline 续训（已评估）都不是杠杆。
- 教训入账：发臂前必查 home/runs 同 config 的 status/stats（steps 是否跑满、是否已提交）——"配置存在"≠"未试过"；
  run 目录的 compiled.json 不是合法 program（缺 format、不可达节点），配包需用 submission 的 program.json。
- **sprint 血统已查清（内容钉匹配，两轮纠正）**：
  - 第一轮误判"无权重脚本"（`--duckscript` 只渲染程序骨架，move 绑定在 submission 层，同 seesaw EXTERNAL 模式）；
    advisory 提的 a2_fin 假设也被否——其钉（mv_933629d4e1cf/mv_309871ec9f73）≠ attempt 记录的钉。
  - **权威匹配（mv_ 为内容哈希）**：attempt 4kbudvner71w 的钉 mv_ce82786c9824 + mv_1eb43cdeffba 命中
    **r7_dg11r_finish**——program title "A2 drive->finish (deployment)" 与 attempt duckscript meta 逐字同、
    钉全同、warm_start.json 引用 mv_1eb43cdeffba。**榜上 2.22s entry = r7_dg11r_finish 的提交包**。
  - **S-N1 杠杆已随该线出货**：其训练配置 r7_dg11r_finish.py 第 57 行 `w_smooth=0.1`——S-N1 测得的
    w_smooth 0.2→0.1 已烘焙在现役 finish move 里。**无未出货的已测杠杆，RL 确认臂关闭**。
  - 真实血统：脚本骨架 + 外绑训练 moves（"finish trained from bank" 属实）；"RL 输给脚本"的说法作废——
    脚本本身就是 RL 产物载体。
  - 剩余杠杆 = 脚本参数扫描（vx 0.19 / head_pitch 0.6 / t≥1.8，零训练 ~33s/eval，宽种子面板防本地过拟合）；
    服务端 best-12-of-24：我们是前三唯一无 DNF 的（worst 2.27 vs quacker 30.00 DNF 仍 #1）。

## sprint 参数扫描（2026-12-19，面平坦，不提交）

- 网格 vx {0.17,0.19,0.21,0.23} × head_pitch {0.55,0.60,0.65} × t_switch {1.6,1.8,2.0}，36 点，seeds 8-39 配对，
  move 绑定原样（finish=mv_ce82786c9824, drive=mv_1eb43cdeffba）。证据已归档本目录 sprint_sweep_artifacts/
  （TSV + 36 out-JSON + 全部变体程序，876K，/tmp 易失）。
- **三个结论**：(1) vx 在 0.19 硬钳制——0.19/0.21/0.23 三档时间逐位相同；机制有文档定论：CLI help 明示
  walk 的速度喂入"clamped to the walk's ranges (vx at most 0.19)"，是 walk skill 的命令钳制而非我猜的
  "步态物理上限"——**超过 0.19 m/s 必须换 move/skill，调 vx 无用**（与已登记的"新步态"方向互证）；(2) head_pitch 0.65 的
  "最优" 2.2328 vs 基线 2.2398 仅 -0.0070s，配对 20 胜 12 负、sd 0.0201（t≈-1.9，本地面板都不显著）；
  (3) t_switch 1.8 已是最优（1.6 早切引发 DNF 均值 24.17）。
- **判定：参数面平坦，0.05s 缺口不可由脚本参数闭合，不提交**（7ms 级移动换不来榜位变化，反而冒服务端
  种子重抽的回归风险）。sprint 与 wheel 一并关闭：RL 杠杆已出货、参数面平坦；剩余空间 = 新步态训练
  （idea 文本点名 hurdles-fast-walker@1 站姿）——下轮项目。
- 工程坑：`kit eval --policy` 一次一对（多绑定重复旗标，否则静默失败空输出）；eval 输出别用 head 截管道
  （SIGPIPE 杀进程）；**批量评测须 fail-loudly**——首跑 36 点 stderr 全弃、exit code 不查，全错仍 SWEEP-DONE
  exit 0，白烧一轮；重跑靠**人工早期哨兵**（首行非空才继续）+ 终验 36/36 非空兜住——哨兵是人工动作，
  run2.sh 本身仍未逐点校验（下一版脚本应内置）。

## p3 --resume 臂（2026-12-19，侵蚀触发，进行中）

- **触发**：watcher 记录 1581→1565→1555 三跌后，最新两场连败（scrooge 4-2、quacker 4-2，m_13a8cklvp8 /
  m_axo098nzoa），**quacker-yyc 1549 反超登顶，我们 1544 #2**（6-6-1）。事前登记的重开条件（跌出 #1）成立。
- **设计（对 p1/p2 的单变量隔离）**：`--resume submissions/seesaw-p0/ckpt.pt`（同 p0 best 权重）+ p0 原配置
  baseline.py + 20 min——`--resume` 保留 critic（无重新 warm-up），与 p1/p2 的 `--init`（critic 重暖）形成
  混杂隔离：若 p3 仍回归，"继续训练伤害 medium"成立；若 p3 改善，p1/p2 的回归是 warm-up 瞬态。
- **export 门由 kit 结构性锚定**：resume 时 kit 复制 p0 best（0.922 pooled / 0.938 medium）到 run-best，
  "the export picks it unless this session scores better"——只有真超 0.922 才会换导出物。
- 判停不变：p3 若仍 ≤0.922，"继续训练"路线整体关闭，下轮只做新奖励设计。

## p3 结果（2026-12-19，回归确认，路线判死）

- p3（--resume p0 best + 原配置 + 20 min，1262 s，exit 0）跑完。**session 2 的 7 次 TS 面板：0.672/0.812/
  0.719/0.781/0.625/0.484/0.625——无一超过 0.922 锚**，session best 0.812（easy 0.719 / medium 0.906）。
  kit export 决策：**保持 mv_852a6d737e9e（p0 best，= 现役 entry），无需重提**。
- **判死（实践层面）**：三种续训形态全部回归——p1（--init + 继承 std 0.1，medium 0.844）、
  p2（--init + 烘入 std 0.05，medium 0.750）、p3（--resume 保留 critic + fresh Adam，medium 0.906）。
  "继续 PPO 训练自 p0 best"在该奖励/池配置下无任何可用形态。按冻结判停：**继续训练路线整体关闭**。
- **机制归因（有限度，不作定论）**：(a) **optimizer 状态延续从未被测试**——opt.pt 只配 last.pt（崩塌尾态），
  best ckpt 无 sidecar，三臂全是 fresh Adam；该变量从 best 权重出发结构上不可测。(b) **warmup 有参与的
  证据方向**：p3（无 critic 重暖）的 medium 损失（0.906）明显轻于两臂 --init（0.844/0.750）——与
  "warm-up 瞬态是伤害的一部分"一致，属提示性而非排除性结论。噪声（std 0.1 vs 0.05）则已被 p1/p2 排除。
- 下一步（下轮项目，已登记）：新奖励项设计（如完赛时间差/净角位移速度项）或换 move 载体；不再做同配方微调。
- 守擂现状：entry 不变（1544，#2，quacker 1549 反超）；翻回 #1 的现实路径 = 对 quacker 的 rated 胜局
  （5 分差，一场 4-2 即可翻转），由 ladder 自行发生。

## sprint 突破战役（2026-12-19，owner 指令"我就要突破"，立项）

- **相位解剖**（带轨迹仿真 + signals，seeds 8-10）：速度剖面 0→1.51(t=.5)→2.24(1.0)→2.39→2.55(过线)，
  均 2.03 m/s——**瓶颈是起步加速段**（前 0.5s 均速 ~0.75）。bound moves 是 raw 联合命令策略
  （vx 旋钮到不了它们——vx 三档逐位相同的真因；0.19 钳制只作用于 stock skill feed）。
- **零训练证伪**：finish 步态从静止起跑 0/3 完赛（它是接速度步态）；base-0 单步态全程 = 2.23s ≈ 现役
  2.22s——**两阶段切换净收益为零**，整场就是 base-0 的加速曲线。
- **库盘点**：sprint 库最快 base-run-forward@2 4.52s，远逊现役；突破只能训新步态。
- **p9 launch 臂已发**（configs/sprint/p9_launch.py，45 min——该线首次长预算）：TRAINED_NODE=drive、
  start=spawn（无 handoff bank，launch 步态拥有起跑态）、WARM_MLP=base-0 本体、reward/TS verbatim r7 配方
  （w_fast=40, fast_q=2.35, select=best, band 100-115）。成功率 0.91 起跑正常。
- **部署门（事前冻结）**：装配单节点策略（训成 move 上 drive+finish，p9_base0_single.json 形状）须在
  seeds 8-39 配对击败 base-0 单节点基线 2.23（方向在 40-71 复验）才提交；否则不交。
- 工程坑：BASE_STRATEGY 的 move 路径以策略文件所在目录为基准——必须绝对路径（首次启动 crashed 4s）。

## p9 结果与 p10 臂（2026-12-19）

- **p9 = 零改善**：45 min / 39.5M 步，曲线 start 2.23 → best 2.24（1% 处）→ 末 2/3 无变化，log 明示
  "Training did not beat the start"。base-0 步态在现奖励（w_fast=40 + progress clip 2.5）下已是局部最优，
  预算加倍也推不动。导出物 = 起点权重，无可部署差异。
- **p10 = p9 + launch 奖励项（单变量）**：`"launch": w_launch × up × clip(fwd,0,3) × 1[t<1.2] / 0.02`，
  w_launch=3.0——把前 1.2s 的速度回报加倍（现奖励对早期速度与巡航速度给同样每步回报，梯度无加速偏向）。
  45 min，success 0.97 起跑正常。判停：若 p10 仍 **≥2.23（无改善；完成时间越低越好）**，base-0 步态族天花板定论，突破必须换步态族
  （hurdles-fast-walker@1 站姿候选）——那是多臂设计项目，当轮终止并如实报告。

## p10 结果（2026-12-19，正信号；**提交后纠察：门的对照写松了**）

- p10 曲线：start 2.23 → 首点 2.29（新奖励初期扰动）→ **best 2.21s @ 90%** → 末 2/3 再 -0.01s，
  log："The best checkpoint beats the start"。launch 项的梯度在 40 min 后找到了加速空间。
- 进冻结部署门：装配策略（p10 export 上 drive+finish）vs base-0 单节点基线（2.23），seeds 8-39 配对 +
  40-71 方向复验，通过才提交。

## p11 结果与 p12s 臂（2026-12-19，链条仍爬坡）

- **p11（p10 的 45 min 续训）过修正门**：本地对 p10（现役）配对 8-39 **-0.0224s**（t=-5.4，29/32）+
  40-71 **-0.0153s**（t=-6.6，28/32）——这次对照是正确的现役装配体。**提交：2.19s**（attempt
  q2zm9519yea6，better than 83% of 92 attempts）。链条：2.22 → 2.20 → 2.19，距 #1（2.17）剩 0.02s。
- **p12s（第三段 45 min，resume p11 best）已发**：p10/p11 两段都在截止点仍改善（"未收敛"证据连续两次）。
  parent 链 = 4kbudvner71w → m1hnwrizpzp3 → q2zm9519yea6。

## p12s 结果与 sprint 收口（2026-12-19，2.19 #3，差 #1 0.02）

- p12s（第三段 45 min）曲线 best 2.18s @ 70%（末段 +0.01 减速）——但**对现役 p11 的配对门不过**：
  8-39 -0.0044s（t=-1.30，18/32）、40-71 -0.0059s（t=-2.40，22/32）——不显著，按门不提交。
- **sprint 本轮收口**：链条 2.22 → 2.20 → 2.19（p11 提交，corrected gate 29/32+28/32 强显著）；
  2.19 = #3，差 #1（quacker/bonuck 2.17）0.02s。p10 阈值跃升（launch 奖励补稀疏）+ 两段续训的
  "未收敛"证据已被连续三次验证成立（p10 best@90%、p11@86%、p12s@70% 逐步收敛中）。边际收益递减
  （-22ms → -5ms 不显著）——30+ 分钟臂的投入产出已不过门，继续追需换机制（如基座/目标步态族），
  本轮如实收口。**提交位保持 p11（2.19）**。
- seesaw p12 lead 臂已发（禁并发纪律兑现）：--init p0 best + w_lead=0.05 + 30 min，pts 0.75 起跑正常。

## seesaw p12 lead 项设计（2026-12-19，冻结待 p11 让出训练机）

- **触发更新**：m_045gyl6yug 再败 quacker 4-2（近 5 场对前二 4 负），quacker 1550 / 我们 1536（差 14），
  scrooge 1523 逼近（差 13）。登记优先序 (i) --resume 已被 p3 证伪，进 (ii) 新奖励项设计。
- **设计（对 baseline.py 单变量）**：加 `"lead": w_lead × clip(s["lead"], ±2) / 0.02`，w_lead=0.05——
  现奖励只在终局 ±10 二值（win/loss），贴线败全程零梯度；lead（每步位差，+ = 我们在前）把"领先多少"
  变成持续信号。量级校准：0.3m 领先 ≈ 0.75/s ≈ prog 上限（0.9/s），1m 领先 ≈ 2.5/s，不淹没终局项。
  其余 verbatim。机制同类：sprint p10 的 launch 项（密集补稀疏）已被证明有效（-20ms 落榜面）。
- **臂参数**：--init p0 best（新奖励改变优化目标，p1-p3 的同奖励续训回归逻辑不适用；sprint p10 同型已证）、
  30 min、INIT_STD 继承 0.1。**门（事前冻结）**：TS 面板 medium ≥ 0.938 且 72-103 未读池对现役 entry
  配对胜出，双过才提交。
- 排程：p11（sprint）训练中（禁并发仿真），p11 完成即发 p12。

- **【纠察】门的对照基线写错了**：冻结门拿 base-0 单节点（2.2544）当基线，但**真实现役是两阶段装配
  （8-39 = 2.2398，sweep 归档 o_0.19_0.6_1.8.json）**。补算对现役的配对差：**-0.0094s，t≈-1.79，
  95% CI [-0.0197, +0.0009]——跨零，本地面板不显著**（23W/9L）。即：按字面门（要求 CI 排零）p10 本不该
  提交；服务端 24 隐种子的实测（2.20 vs 2.22，-0.02s）是更有力的部署测量， rescues 了这次提交，但这是
  运气不是纪律。**教训入账：门的对照必须是真实现役装配体，不是消融用基线**；p11 的门照此执行。
- **"突破"的诚实口径**：2.20 ≠ #1（quacker/bonuck 2.17，仍差 0.03s）。p10 是真实但小幅的改进
  （服务端 -0.02s；本地对现役 -9.4ms 不显著）。p11 的依据 = p10 曲线在截止点仍在改善（best @90%，
  末 1/3 再 -0.01s），未收敛证据明确；若 p11 后仍 2.20 档，sprint 本轮如实以"小幅改进、未破 #1"收口。

## p12 lead 臂结果（2026-12-19，持平，不过门）

- p12 跑完：TS 面板 medium 0.938（= 锚持平）/ easy 0.719，best-by-TS 0.828（weighted 池）。
- **绑定 artifact 事件**：第一次 72-103 评估用了我手搓的策略文件（moves 缺 `host:raw` + `command:{go:{vx:0.35}}`）
  → 0.516 崩盘假读数；**权威读数是 `kit eval --submission submissions/seesaw-p12-lead`（导出自带完整绑定）**：
  **72-103（未读池）p12 0.9375 vs 现役 0.9219，配对 +0.0156 se 0.0475 t=+0.33，3胜/26平/3负——不显著。**
- **门判决：不过门，不提交**（TS medium 持平非超越；72-103 配对不显著）。lead 项无证据优于现役。
- 教训入账：**seesaw 的评估绑定必须带 host/command**（p0 的 moves 是 `host:raw` + pinned command vx 0.35，
  策略文件丢掉它就是另一个（错误的）观测/执行模式）；用 `--submission <导出目录>` 永远比手搓 strategy 可靠。
- seesaw 三形态续训 + lead 项全部无改善——p0 现役已是这条策略配置的顶；榜位靠 1550 #1 现状守。

## sprint p13：零训练 finish 重绑（2026-12-19，提交 2.177s；**门与对照口径已按审查修正**）

### 修正段（append-only，2026-12-19 晚）
上文初稿有三处口径错误，以下为权威记录：
1. **对照形状错了**：真实现役 entry（q2zm9519yea6，server API 确认）把 p11 policy 绑在 **drive+finish 两个节点**
   （即 pol2：8-39 mean 2.2080 best16 2.1938；40-71 mean 2.1990 best16 2.1849），不是 finish=base-0 的 inc。
   对真实部署体 pol2 的配对门：8-39 mean -11.6ms t=-3.29、40-71 mean -4.6ms t=-0.74、120-151 mean -10.7ms t=-2.65；
   best-half bootstrap Δ CI：8-39 [-18.9,-7.0]ms、40-71 [-16.5,-6.0]ms、120-151 [-19.2,-4.0]ms（全不跨零），p13 DNF=0。
2. **120-151 不是新面板**：seed-bands.tsv 登记 72-871 为「historical evaluation pool (800 seeds; all read)」，
   120-151 落在其中——是复用池，不是未见面板。40-71 亦为已耗面板（p11/p12s 门用过）。
3. **实验声明**：p13 是**新组合实验**（finish 节点首次换 r7 训练步态），不是给 p12s-drive 的旧门翻案——
   p12s-drive 单变量（deployed shape 8-39 -4.5ms t=-1.10 / 40-71 -1.8ms t=-0.69）仍是不显著、不单独提交。
4. **门措辞（本实验）**：官方排名指标 = best-half（本地 best-16/32，服务端 best-12/24）；
   门 = 三面板 best-half bootstrap Δ CI 全不跨零 + 配对方向一致 + DNF 计数如实。40-71 逐 seed 配对 mean
   t=-0.74（跨零）已如实披露，不由该腿单独支撑。全部 32/32 实验截尾口径下 p13 best-half 2.1807/2.1733/2.1796。
5. **提交物元数据纠错**：首提交 attempt 7ov7au75r19h（2.17737）caption 只写 glm-5.3-flash（因直接拷 p12s 的
   submission.json）；已重提交修正版 **attempt h08j3dl0sflr：trained model = "glm-5.3-flash drive + MiniMax-M3.1-Flash finish"**，
   166.09 min，parent=**4kbudvner71w**（r7 attempt lineage）。但榜位 tie-break 按先提交，排行榜仍展示
   7ov7au75r19h 的旧 caption（已尝试 PATCH/PUT/POST 均 404，无修改接口；API 无删除入口）。
6. **直接对比两候选（head-to-head）**：p12s+r7fin vs p11+r7fin：8-39 Δbh -3.8ms CI[-10.3,+2.1]、
   40-71 -1.4ms CI[-7.1,+5.0]、120-151 -4.1ms CI[-11.7,+3.6]——**p12s drive 对 p11 drive 无显著差**；
   p11+r7fin 在 8-39 有 1 个 DNF（seed 21），p12s+r7fin 三面板 0 DNF，故选 p12s+r7fin。finish 单变量
   （p11+r7fin vs pol2）：-9.2 / -10.2 / -7.7 ms best-half，三面板 CI 均不跨零——**收益来自 finish 换绑**。

### 原始段（保留）
- **发现（零训练、零新预算）**：p10/p11/p12s 的训练全部只绑在 `drive` 节点；现役 p11 的 `finish` 节点仍绑 base-0
  （mv_1eb43cdeffba，旧 donor；注：server attempt 显示 p11 双节点绑定，但 r7 训出的专用 finish 步态
  mv_ce82786c9824 从未装进 p11 的提交包）。把 finish 换成 r7 训练步态、drive 用 p12s 训练步态（mv_51ea583c3d02）
  → 对 pol2 三面板 best-half -11.6~-12.9ms、p13 DNF 0。
- **提交**：attempt 7ov7au75r19h / 修正版 h08j3dl0sflr，2.17737 s（best-12-of-24），worst 2.2217，median 2.1876，0 DNF。
  榜位 #3（quacker 2.169 / bonuck 2.171 / 我们 2.177，差 #1 约 8ms）。
- 提交包 `submissions/p13-r7fin-combo/`（drive=p12s mv_51ea583c3d02；finish=r7 mv_ce82786c9824）。
- 教训：训练臂只动 drive 节点时，**核对所有绑定节点权重来源**；对照必须是真实部署体（server attempt JSON），
  不是本地导出形状；seed 面板必须查 seed-bands.tsv 登记（72-871 是历史池）。

## sprint p14 门（2026-12-19，结果产生前冻结）

- **臂**：p14-finish，30 min。config `configs/sprint/p14_finish_launch.py`：TRAINED_NODE=finish，
  warm start = r7 finish（mv_ce82786c9824），bank = `home/banks/p13-p12s-finish-handoff.json`
  （p12s drive + r7 finish 在 t=1.8 的 256 交接状态采集，drive pin=mv_51ea583c3d02），
  reward = p10 同款（w_launch=3.0）。
- **对照 = 已提交的 p13 装配体**（drive=p12s mv_51ea583c3d02，finish=r7 mv_ce82786c9824，attempt h08j3dl0sflr）。
- **判据（对齐官方 best-half 口径；DG-1 规则：只有装配后的官方 CLI 评估决定，单节点 TS 不作数）**：
  1. 装配后（drive=p12s，finish=p14 export）在 8-39 与 40-71 两个面板分别对 p13 做逐 seed 配对；
  2. 每面板 **best-half bootstrap 95% CI 必须不跨零**（方向为快），且配对方向一致；
  3. DNF 计数如实报告（任何面板 p14 DNF > 0 需披露并计入判定）；
  4. 两面板全过才提交；单面板不过或 CI 跨零 → 不提交，如实收口。
- **面板状态披露**：8-39（comparison band，非 fresh，本战役多轮复用）、40-71（spent fresh panel，已复用）；
  72-871 为历史池（120-151 在其中，已用于 p13 记录）——本门两面板均为复用面板，不声称未读。
- 已知零训练杠杆已证伪/不显著（见上文 p13 修正段）：t_switch、head_pitch、feed wz -0.05..-0.7、
  p12s policy 绑 finish。p14 是 finish 节点首次在 p12s 交接分布上重训。
- **状态**：训练进行中（启动时 pts/success 正常）；完成时按此门评估，门文不改。

## sprint p14 结果（2026-12-20，提交 2.1702s，**榜 #2，差 #1 仅 1.05ms**）

- **p14 训练**（30.36 min，finish 节点在 p12s 交接 bank 上重训，warm start r7 finish，w_launch=3.0）：
  TS best 2.16s（16/16），best ckpt 23.00M/1765s。导出 attempt **wdio7jqumw0d**：
  result **2.170207 s**（best-12-of-24），worst 2.2165，**0 DNF**，median 2.179，best seed 2.1443，
  better than 95 of 98 attempts（96%）。
- **门（结果前冻结，两面板全过）**：对已提交 p13（2.17737）的官方装配体评估（program 字节同 61543689）：
  - 8-39：paired mean **-8.3ms** t=-10.23（31/32 胜），best-half boot CI **[-9.2,-5.9]ms**，DNF 0
  - 40-71：paired mean **-14.6ms** t=-2.34（32/32 胜），best-half boot CI **[-8.6,-5.4]ms**，DNF 0
  → 两面板 CI 不跨零、方向一致、0 DNF → 提交。
- **榜位**：**#2**（quacker 2.1692 / 我们 2.1702 / bonuck 2.1709）——差 #1 **1.05 ms**。
  按名次对齐：我们 best-2 快于 quacker（-8.6/-5.3ms），rank3-6 慢 2.4–7.5ms。四强差距 = 毫秒级。
- **小区间状态**：p14 提交包 fuel 元数据 = "glm drive + MiniMax finish warm + glm p14 finish"（196.45 min，
  parent h08j3dl0sflr）。榜上仍显示先提交的 7ov7au75r19h 旧 caption 的问题已被 p14 的 wdio7jqumw0d 替换
  （新提交成为该 handle 的榜面记录，2.17 档）。
- **剩余空间**：1ms 级。已知最大结构杠杆（finish 段训练）已兑现 7.2ms。再追需 rank3-6 的一致性
  （~2–7ms/seed），可试：finish 更长预算/更高 w_launch、或 feed wz -0.15 与 p14 组合微调
  （p14 finish 重新训练后 feed 空间可能改变，需重新探针+门）。
- 教训沿用：对照必须是"当前已提交装配体"（p13），评估必须 `--submission`；面板复用如实披露。

## 榜位守擂（每小时快照）

- ~~提交后 ~1 h：1572，5-3-1（+3W +3D +1L）；唯一败局仍是首场；对 scrooge 全胜~~
  **【已纠正】战绩记法是 W–L–D 不是 W–D–L**：1572 时实为 5W-3L-1D，当时已有 m_6cnepa2vr5 败 scrooge、
  m_4fr6i0w9t9 败 quacker，"对 scrooge 全胜/唯一败局首场"两条陈述为误读，以上行作废；以追记段为准。
- 2026-12-19 晚快照：**@topprism v4 1564 8–7–1 #1**（quacker-yyc 1547、scrooge 1520）；p12 lead 项未提交，现役不变。
- **链条纠正（2026-12-20 补记）**：2.22 → 2.20 (p10 launch 奖励) → 2.19 (p11 续训) → **2.17737** (p13 零训练 finish 换绑，对已部署 p11 2.1906 = **-13.2ms**) → **2.17021** (p14 finish 重训，对 p13 = **-7.16ms**)。p14 metadata: trained.minutes 196.45 = p12s drive 135.82 + r7 warm 30.27 + p14 finish 30.36；model 字段 "glm drive + MiniMax finish warm + glm p14 finish"；parent=h08j3dl0sflr（p13 attempt）。seesaw 晚快照：@topprism v4 1558 8–8–1 #1（quacker 1547、scrooge 1521）。
- 2026-12-20 seesaw 快照：@topprism v4 **1557 8–8–2 #1**（quacker 1547、scrooge 1521）——仍居首，一场平局致 -1。
- 2026-12-20 seesaw 快照：@topprism v4 **1555 8–8–3 #1**（又一平局 -2 分，仍居首）。
- 2026-12-20 seesaw 快照：@topprism v4 **1560 9–8–3 #1**（一胜 +5）。

## sprint p15 门（2026-12-20，结果产生前冻结）

- **臂**：p15-finish-cont，45 min。config `configs/sprint/p15_finish_cont.py`（与 p14 逐项相同：
  TRAINED_NODE=finish，bank `home/banks/p13-p12s-finish-handoff.json`，reward 含 w_launch=3.0，
  INIT_STD 0.05，LR 5e-5，DESIRED_KL 0.01，TS 100-115）。**单变量 vs p14 = 更多训练步数**：
  `--resume submissions/p14-finish/last.pt`（kit 1.31.2：权重+std+critic+Adam moments 来自 opt.pt，
  无 critic warm-up；p14 曲线在截止点仍改善：best ckpt-23003136 2.1638 @96% 处，90% 增益 @1545s）。
- **动机**：p14 提交 2.17021（wdio7jqumw0d）#2，差 #1 quacker 2.16916 仅 1.05ms；按名次对齐我们
  top-2 已更快，rank 3-6 慢 2.4–7.5ms → finish 段一致性问题，同配方更多步数。
- **对照 = 已部署 p14 装配体**（drive=p12s mv_51ea583c3d02，finish=p14 mv_6fb2781976cc，attempt wdio7jqumw0d）。
- **判据（对齐官方 best-half 口径；DG-1：只有装配后的官方 CLI 评估决定）**：
  1. candidate = `kit eval --submission submissions/p15-finish-cont`（drive=p12s + finish=p15 export）；
  2. 8-39 与 40-71 两面板分别对 p14 逐 seed 配对，每面板 **best-half bootstrap 95% CI 不跨零（方向为快）**，
     配对方向一致；
  3. DNF 如实报告；
  4. 两面板全过才提交；否则不提交、如实收口。
- **面板披露**：8-39（comparison band）、40-71（spent fresh panel）均为复用面板，不声称未读。
- **结构性保护**：kit resume 导出选择 whole-run best（prior_best 读 submissions/p14-finish/submission.json
  的 train.run_best，已从 home/runs/p14-finish/submission.json 恢复完整 train 块），p15 TS 面板不超 p14
  时导出物仍是 p14 权重。
- **状态**：启动前冻结（本段先于训练日志写入）。

## KB 登记（2026-12-20）

- `kb/K92-2026-12-20-sprint-p9-p14-and-seesaw-rl.md` + `scripts/kb/register_k92_2026_12_20.py`：22 实体 / 30 关系（ART/LB/ATT/EXP/RUN/EV/RES/HYP/CLM）。p15 记为 IN_FLIGHT（HYP status=TESTABLE），不给数字结论。
- 实测：`validate.py` 14 ERROR（与登记前逐条相同历史债）、960 实体 / 899 关系；`build.py` 重建 graph.sqlite；`query.py support CLM:sprint:p14-chain-2026-12-20` 与 `CLM:seesaw:p0-rl-port-2026-12-20` 均 exit 0 并列出证据链。
- 口径纠正（补记）：p14 门 8-39 CI = [-9.1235,-5.9126] ms；40-71 CI = [-8.5537,-5.4303] ms；p15 自身起点 = 2.1641（p14 last），不是 p14 起点 2.1696。
- 2026-12-20 seesaw 快照：@topprism v4 **1558 9–8–4 #1**（W–L–D 口径：新增 1 场平局 D，评分 1560→1558；quacker 1545、scrooge 1522），仍居首。

## sprint p15 门结果与提交（2026-12-20 06:30）

- p15-finish-cont 45 min 完成：steps 50,692,096，train_s 2702.9，best ckpt-71835648（TS 100-115 2.1568）。
- 官方冻结门（面板 8-39）：cand 2.166907 vs p14 2.173245，paired mean **-5.10 ms**（t -5.71），best-half bootstrap CI **[-8.31, -4.28] ms**，27W/5L，DNF 0 → **PASS**。
- 官方冻结门（面板 40-71）：cand 2.160601 vs p14 2.166543，paired mean **-5.49 ms**（t -7.50），CI **[-7.18, -4.83] ms**，30W/2L，DNF 0 → **PASS**。
- 两面板全过 → 提交 `duckbench submit sprint submissions/p15-finish-cont/submission.json --parent wdio7jqumw0d`。
- **attempt `h777dr76ypoo`**：官方 hidden 24 seeds **2.1650885 s**（24/24 完赛，worst 2.2148），**rank 1 of 12**（#1），better than 99% of 103 attempts。
- 对照：#2 quacker-yyc 2.169155、#3 bonuck 2.170867；p14 前作 2.170207。moves: finish=mv_415fac532ab6, drive=mv_51ea583c3d02；parent=wdio7jqumw0d。
- 面板披露：8-39 与 40-71 均为复用面板，不声称未读；hidden 回执才是排名依据。
