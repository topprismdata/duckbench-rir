# K76 · Sumo：策略对对手全盲（架构事实）+ 中心 camper 原型与程序杠杆证伪（2026-12-16）

> 证据等级：**MEASURED**（obs 构成读自 `duck_rl/duel_env.py` 模块头注；112 轮面板读自官方 CLI
> `simulate sumo` 的 brief 输出；败局末帧距离读自 TS 对局回放）。基准：submissions/sumo-ba60
> （entry pvl1vjvewbyn，rating 1576，rank 5；榜首 rosclaw 1797）。

## 0. 本篇回答什么

1. 训练策略能看见对手吗？→ **不能**。这是从代码直接确认的架构事实，决定全部后续杠杆的可行域。
2. 为什么输给占中心的 camper 型对手？→ 程序层 `outward` 门在对手占中心时恒假，push 永不触发。
3. 三个程序级修补有效吗？→ **全部证伪**（112 轮 camper 面板逐一给数）。

## 1. 架构事实：策略 obs 不含对手（OPPONENT-BLIND）

`duck_rl/duel_env.py` 模块头注原文：

> obs: the learner's own 61-dim policy obs (the TS runner's; **nothing of the opponent**: the
> duckscript's steering on target_* / goal_* reaches the policy through the command block);

- 61 维 = 48 lab（自机 nb_state：heading/spawn frames/joints/actions/command/t）+ 13 command 槽。
- 对手信息只经两条路到达策略：① duckscript 节点路由（哪个节点在跑）② 节点 feed 写 command
  槽（obs[48:61]，如 push 的 `wz = clamp(2*ob)`）。**critic** 才拿到双方离中心距离（sumo.py priv 6 extras）。
- 推论：**"训练策略反 camper"不可行**（obs 里没有对手）。可行域 = 程序层（路由/feed）+ 接触分布层
  （训练场放入 camper，改变接触物理分布：静锚 vs 移动靶）+ 奖励层（用 priv 距离整形，策略经
  自机位置间接学）。

## 2. ba60 程序的 camper 败因链（读 program.json + 回放）

- `outward = od > cd + 0.03 and (cd < 0.08 or abs(wrap(ob - cb - π)) < 3.2)`：
  第二括号**恒真**（wrap 值域 ±π < 3.2）——本意"对手在本机远侧才推"的子句是死代码。
- 入 push 的边有且仅有两条（home、face 各一条），**都要求 outward**。前 ~8 s 对手尚在走位，
  outward 瞬时为真 → push 确实会进（seed 8 轨迹：0.9/2.2/4.8/7.8s 四次 push，多为 touching=True），
  但靶是移动中的 camper，**不转化**；camper 一旦锚定中心（t≳8，其 hold 有 max_time 会短暂离开再回），
  od≈0.02–0.04 < cd ⇒ outward 永假 ⇒ **锚定相 phase 无 push 入边**，只剩 home 以 vx 0.19 挤压，
  touching 连续 7–13 s 无节点切换，僵持到超时按距离判负。
- ba60 vs camper 112 轮（重跑取证，seed 确定性复现 78/26/8，points 0.732）。**26 败分解
  （run.json 逐局 end 理由，权威口径）= 17 超时（末节点 home 12 / face 2 / spin_l 2 / spin_r 1）
  + 6 掉台 fell_off + 2 red_zone + 1 down 摔倒**；另 14/26 败局中我们至少中盘摔过一次
  （含摔后仍拖到超时判负）。112 轮 vs hard：92/16/4（points 0.839）。中盘摔的代价 =
  摔倒 + recover ≈2–3 s + 让出位置。**注意**：CLI --brief 的 lost 桶是"全局首摔发生在我方
  哪个节点"口径（含对手先摔的局），不能按字面当"我方摔先"——两版文本解读（15/26 或 14/26）
  均已被 JSON 记录推翻。
- TS 正赛 11 场超时败：末帧全部 d_self > d_opp（此前"6/11 更近"是 swapped 侧向读反，已更正）。

## 3. 程序杠杆证伪（112 轮 8-63 面板，全部 points=(W+0.5·D)/112 口径；基准 ba60：camper 0.732 / hard 0.839 / vs ba60 0.500 定义）

| 变体 | 机制 | camper pts | hard pts | vs ba60 pts | 判定 |
|---|---|---|---|---|---|
| prog1 | 去掉 outward 门（随时可 push） | 0.596 | 0.82* | 0.528* | **否决**（乱推致摔） |
| prog2 | 晚段 push（t<19 + outward or cd<ring−0.15） | 0.679 | 0.839 | 0.549 | **否决** |
| prog3 | face→home 死区 0.12→0.09 | 0.705 | 0.830 | 0.540 | **否决** |
| prog4 | 抢中心冲刺（open→cd<0.07，settle 0.12，home 远距 0.5） | 0.630 | **0.857** | 0.607 | **否决**（camper 恶化） |
| prog5 | 相持节奏破拆（home.vx 后撤脱接触） | 0.732 | 0.835 | 0.500 | **null**（逐项同 ba60） |
| pu1 | w_up 0.2 + w_push 4.0（20min --init 臂） | 0.736 | 0.799 | 0.531 | **否决**（预注册三腿全挂） |

\* prog1 的 hard/vs-ba60 为早期记录的胜率换算近似，points 精确值未留档。sp1/sp2（20min --init
自博弈场 ± endgame 奖励）在 TS 同场均值低于 ba60 基线、头对头 ≈0.52，同判否决。

教训：**20 分钟 --init 臂在这个任务上不产生增益**（sp1/sp2/pu1 三例，峰值≈init 来回漂移）；
程序微调在 0.70–0.73 pts 的 camper 面板上波动，达不到"实质改善"。

## 4. 状态

- **sumo-pu1**：已收口——预注册三腿全挂（camper 0.736<0.78、hard 0.799<0.82、vs ba60 0.531<0.55），
  连同 TS best 0.9023 < ba60 同场 0.9297，**否决**。
- **sumo-fc1**（已备，pu1 失败即发）：`configs/sumo/fresh_camper.py` — **从 stock 全新 60 min**
  （复刻 ba60 唯一被证明有效的配方），场 = medium 0.4 + hard 0.4 + **camper 0.2**（接触分布层），
  reward = board_aligned + w_up 0.2 + w_endgame 2.0（t≥15 比较距离项）。TS seeds 100-115。
  **归因边界**：w_endgame 用 priv 距离，policy obs 无对手 ⇒ 只能经 advantage 偏置平均步态
  （更贴中心的行为分布），学不出"按对手位置条件化"的策略；fc1 若有增益，应归因于 camper
  入场的接触步态泛化，比较中心性的状态条件目标若要做必须写在 program 层（cd/od 表达式）。

## 5. 未测的开放假设（按优先级）

- H-A（到场速度）：超时败局里谁先到中心？若是 camper 先到，`open` 冲刺段有改进空间
  （vx 0.7 → 更高/更早转 home）——待从 camper 面板败局轨迹取证。
- H-B（绕行）：对手占中心时绕行弧（切向 walk + 逐圈收半径），以 cd < od−ε 为目标——
  未测；风险是绕行期间持续处于距离劣势，且 20s 环收缩（ring=0.5−0.04·max(t−15,0)，20s=0.30）。
- H-C（姿态）：推挤僵持改 stand+低姿态 brace 换静摩擦优势——**判负**：双方 brace 到超时
  仍按距离判负（我们更远），brace 无收益；除非配合 H-B。
- H-D（配对下注）：camper 在 rated 对手池里的真实占比未知；若占比低，把工程全押 camper
  原型是错配——待 rated 回放统计对手类型分布后再定优先级。

## 追记（同日）：胜负机制取证 + 程序杠杆 5 连否决收口

带轨迹 32 轮 run（20261216-100203-34fe4e）的事件流取证：

- **胜（21）**= 11 局把 camper 推下台（home 慢走挤压 7 / push 4）+ 10 局超时赢（对手全程未摔）——
  慢速到场挤压把 camper 物理挡在中心外，按距离赢。**ba60 的挤压博弈是局部最优。**
- **败（9）**= 7 超时（输抢中心后相持：touching 连续 7–13 s 无切换）+ 1 red_zone + 1 摔。
- prog4（抢中心冲刺：open 冲到 cd<0.07 + settle 0.12 + home 远距 0.5）：camper **0.630 恶化**
  （66/37/9）——冲刺到场后 face 旋转基座不稳被推出，超时败 14→25。**赢抢中心≠赢在持守。**
- prog5（相持节奏破拆：home.vx 后撤脱接触再压）：camper 78/26/8 **与 ba60 逐项相同**（0.732）、
  vs ba60 46/46/20 完全平——null。
- 程序杠杆终局：prog1(56%)/prog2(63%)/prog3(68%)/prog4(59%)/prog5(70%=null) 全部不优于 ba60
  ⇒ **约束在步态（训练策略的接触质量），不在节点路由/门控**。此结论直接支持 fc1（策略层
  整体重训 + camper 入场）为正确的下一层。
- ba60 曲线 60 min 末段未平台（0.89→0.93）⇒ 加时臂（120 min）留作后手。
- pu1（w_up 0.2+w_push 4.0，20min --init）门禁 FAIL：camper 0.736（<0.78）、h2h 51%（<55%）
  ——第 3 个 "--init 20min 臂无增益" 实例。

## 追记二（同日晚）：pu1 hard 面板补齐 + 口径统一修正

- pu1 hard（8-63）= 84/17/11 = **0.799 pts**（<0.82 门，也 < ba60 0.839）——pu1 预注册三腿全挂，
  加上 TS best 0.9023 < 0.9297，否决坐实。注意 TS 的 vs hard 0.820 是 128 轮（100-131）池，
  与 8-63 池不可互换（预注册口径以 8-63 为准）。
- 口径修正：prog4 hard = (92+4)/112 = **0.857**（实际优于 ba60 0.839，但 camper 0.630 恶化，
  判决不变）；prog5 hard = (92+1.5)/112 = **0.835**（略差，此前误记"0.830 vs 0.821 方向反"）。
- ba60 camper 26 败真实分解（**run.json 逐局 end 理由，第三版定案**）：17 超时（末节点
  home 12 / face 2 / spin_l 2 / spin_r 1）+ 6 掉台 + 2 red_zone + 1 down——**最大败桶是
  超时（17/26），其中 12 局末在 home 相持**；14/26 败局中我们至少中盘摔过一次（摔后仍
  判负）。此前两版文本行解读（"10 摔先+8 超时"与"15 摔先+10 超时"）都是把 --brief 的
  "全局首摔节点"桶误当"我方摔先"，已被 JSON 记录推翻。优先级结论不变：减少 home 相持
  超时（占位/撬动）是主项，中盘摔（w_up 步态稳定性）是次项。
- prog5 的 camper 败局分解与 ba60 逐桶相同 ⇒ 节奏后撤未改变任何行为轨迹，null 坐实。
- 口径警告：--brief 的 lost 桶（"fell first in X"/"no fall, ended in X"）是**全局首摔发生
  在我方 X 节点**的口径，不是"我方在 X 摔先"——同面板的 JSON episodes（end 理由）才是
  权威分解。以后面板判定用 JSON，不用文本桶。

## 追记三（同日夜）：fc1 判决 REJECT + ba120 发射

- fc1（60 min 从 stock，场 medium 0.4 + hard 0.4 + camper 0.2，reward +w_up 0.2 +w_endgame 2.0）：
  TS best 0.8646（末点并列）；camper 0.754（76/19/17，优于 ba60 0.732 但 <0.78 门，改善靠 17 平局）
  ；hard 0.830；vs ba60 **0.419**（61 败中 49 局 home 摔先）——四腿三挂，**REJECT**。
- 机理：稳定性（w_up）+ endgame 偏置把策略练"稳/钝"——摔少了、败局少了，但挤压对抗性崩坏，
  被母本 ba60 慢压直接头杀。camper 入场假设部分有效、配方失衡；"训练场加对手原型"不是
  免费的：**对手混合改变了挤压-占位的权衡点**。
- 导出物身份**实测**：policy.mlp.json.source_onnx_sha256 == run 根 policy.onnx sha256
  （a050e6d2…，MATCH），summary.steps=24936448 ⇒ = 最终 ckpt（TS 0.8646 = best 并列）；
  三门禁面板口径 = "final ckpt"。
- 双 ckpt 交叉：TS-best ckpt-10002432 面板 camper 0.679 / vs ba60 0.277（比 final 更差）——
  **REJECT 与选点无关**。TS 开发池给两 ckpt 同分 0.8646 而门禁池差 0.075/0.142：
  开发池同分 ≠ 门禁池同水平（与 K75 TS-pool-winner-reversed 同型），训练臂收尾须对并列
  best 两端各跑门禁面板。
- 已发 sumo-ba120（同 seed 1201，原 board_aligned 配方 ×2 时长，fresh stock）——曲线末段
  未平台（0.89→0.93）的直接外推。预注册：TS>0.93 且 camper≥0.78 且 hard≥0.839 且 vs ba60≥0.55。


## ba120 判决（2026-12-16 晚，预注册四腿门禁）
- 54.67M steps / 120 min / seed 1201；TS best 0.9375（贴线过），hard 0.844（house:hard 8-63，过），
  h2h vs ba60 0.554（过），**camper 0.705（FAIL，<0.78；低于同池 ba60 基线 0.732 = 78W/26L/8D）** ⇒ **REJECT**。
  （0.781 是 ba60 的 32 轮 TS 池 camper 口径，非 112 轮面板同口径，勿混比。）
- 机理：长训对齐 board 对手池（medium+hard），camper 盲区退化（同池 0.732→0.705，降 0.027）；TS 池无 camper，
  0.938 再次掩盖缺陷——第三例「pool 缺类 ⇒ TS 过估」（前两例：K75 TS-pool-winner-reversed、fc1 TS 并列 best 门禁池分差）。
- 处置：sumo 转保守模式（ba60 现役 + rated 轮换），sumo 训练线收口。

## 失效条件

- fc1 若 60 min 后 camper 面板 < 0.73 pts（不高于 ba60），则"接触分布层"假设证伪，
  sumo 转向 H-A/H-B 程序重构或接受 ba60 消耗 rated 场次等对手池轮换。
