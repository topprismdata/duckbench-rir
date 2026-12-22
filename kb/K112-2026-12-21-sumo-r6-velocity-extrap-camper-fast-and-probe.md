# K112 · Sumo R6 追测：对手速度外推、camper_fast、库 raw move probe 与 v12 败局轨迹取证（2026-12-21）

> 来源：`experiments/sumo-2026-12-21-r6/screens/results_pred_588_619.json`、
> `results_camper_fast_620_651.json`、官方 CLI `probe sumo`（2026-12-21 05:30）、
> 官方 `match m_6mp53p71x3 --round 1..6 --json` 的 edge 时间序列（公开回放，非节点切换）。
> 边界：零训练（bc1 训练中）、零提交；全部 exploratory，未改任何冻结裁决。

## 0. 结论（三句话）

1. **对手速度外推（cam_duck 估计 + delta 项）方向正、未过门**：fresh 池 588-619，`pred_q`（K=0.25）
   camper 0.750（Δ+0.117 P=0.958）/ hard 0.836（Δ+0.039 P=0.73）；对 camduck_est 同池隔离：
   camper +0.062（P=0.825）/ hard −0.031（P=0.21）→ **单面板、不提交**。
2. **快 camper（camper_fast：raw run-forward 冲中心 + hold）不是答案**：vs camper 0.539 / vs hard 0.547 /
   vs ba60 **0.211**（falls 46）→ 关。
3. **库 raw move 绑到 home/push 节点（probe）全部劣于 stock**：steer-walk@1 0.289、stock 0.258、
   low-charge 0.109、sprint-raw 0.016 vs hard 8-39 → 关（不做「直接换库 move」）。
4. **v12 败局轨迹取证**：对 quacker/lenant/motherducker 的 3 场 timeout 负局，官方 edge 序列显示
   **对手 t≈1s 就到中心（d_opp 0.02-0.04 m）并在 0-20s 保持**；我方 t=0.42 open 就结束（cd<0.13），
   settle 0.3s 后 home 0.19 m/s 走 1.1s 到 cd<0.07（t=1.82s），全程 d_self 0.07-0.15 m。
   → 中心占位是「先到者赢」；ba60 的 open 到 cd<0.13 就刹车，是慢半秒的结构原因。

## 1. 对手速度外推屏（588-619 fresh，64 rounds/面板）

| 候选 | camper | Δ vs ba60 (P) | hard | Δ vs ba60 (P) | vs camduck_est 同池 |
|---|---:|---|---:|---|---|
| base_ba60 | 0.6328 | — | 0.7969 | — | — |
| camduck_est | 0.6875 | +0.055 (0.77) | 0.8672 | +0.070 (0.885) | — |
| pred_q (K=0.25) | 0.7500 | +0.117 (0.958) | 0.8359 | +0.039 (0.73) | camper +0.062(0.825) / hard −0.031(0.21) |
| pred_half (K=0.5) | 0.7188 | +0.086 (0.881) | 0.8203 | +0.023 (0.64) | — |
| pred_full (K=1.0) | 0.7500 | +0.117 (0.966) | 0.7656 | −0.031 (0.34) | — |

读法：外推相对 camduck_est 的增量只盖住 camper 单面板、hard 中性偏负；与 K110 camduck_est 的
camper/hard 失衡同型。**不开训练、不提交**。

## 2. camper_fast（620-651 fresh）

| 对局 | pts | W-L-D | falls |
|---|---:|---|---:|
| camper_plain vs hard | 0.6641 | 31-10-23 | 3 |
| camper_fast vs camper | 0.5391 | 17-12-35 | 1 |
| camper_fast vs hard | 0.5469 | 25-19-20 | 10 |
| camper_fast vs ba60 | 0.2109 | 11-48-5 | 46 |
| ba60 vs camper_fast | 0.7891 | 48-11-5 | 12 |

读法：raw run-forward 冲刺 0.4s 然后 stand-still hold，接触期一推就摔（falls 46）。**快 camper 否决。**

## 3. 官方 probe：库 raw move 绑 home,push（stock=0.258 vs hard 8-39）

| 候选 | pts/round vs hard | W-L-D | falls |
|---|---:|---|---:|
| steer-walk@1 | 0.289 | 13-40-11 | — |
| stock（ba60 现绑定） | 0.258 | 8-39-17 | — |
| base-low-charge@1 | 0.109 | 6-56-2 | — |
| sprint-raw@1 | 0.016 | 1-63-0 | 70 |

注：probe 把 feed 的 vx/wz 映射到 move 的 knob 槽（非 m/s），且 raw host 不 clamp 到 card 范围
（speed −0.16 警告）；该 probe 是「零训练直接换库 move」的上界测试。**否决。**

## 4. v12 官方败局 edge 序列（m_6mp53p71x3 R1/R3/R5 负，R6 胜；edge=0.5−d_self）

- R1: t=1 a=0.33/ b=0.48（d 0.17/0.02）… t=5 a=0.42 b=0.26（赢一次挤出后对方回中心）… t=12-20 b=0.45-0.49（d_opp 0.01-0.02）a=0.19-0.36。
- R3/R5 同型：对手 t=1 已 d=0.02-0.04，全程贴中心；我方 0.07-0.15。
- 我方节点时序（a 侧可见）：`0 open, 0.42 settle, 0.72 home, 1.82 face`：open 在 0.42s 即因
  cd<0.13 刹车，settle 0.3s 静止，home 0.19 m/s 再走 1.1s。
- 推论（新假设，未测）：把 open 的刹车阈值 cd<0.13 改到更接近中心（如 <0.05）+ 去掉/缩短 settle，
  可能把到达中心的时刻从 1.8s 提前到 ~0.8s。但 K76 prog4「抢中心冲刺」曾 0.630 恶化（当场 face 旋转
  被推出）——须以单变量重测（含 settle 保留/去掉两臂）。

## 5. 状态

- sumo-bc1 训练中（05:12–06:12，已见 TS best 0.615：medium 0.844 / hard 0.555 / camper 0.445）。
- 种子暴露：588-619（pred 屏）、620-651（camper_fast 屏）、652-683 预留。

## 6. 追加：open/settle 屏（652-683）+ 确认池（684-715）→ settle_short 反转 NULL

| 候选 | 652-683 camper Δ(P) | 652-683 hard Δ(P) | 684-715 camper Δ(P) | 684-715 hard Δ(P) |
|---|---:|---:|---:|---:|
| base_ba60 | 0.656 / 0.828 | — | 0.758 / 0.773 | — |
| open_cd07 | +0.031 (0.64) | +0.031 (0.69) | — | — |
| open_cd05 | +0.016 (0.56) | −0.047 (0.22) | — | — |
| **settle_short** (settle 0.3→0.1s) | **+0.125 (0.970)** | +0.023 (0.64) | **−0.047 (0.21)** | +0.070 (0.85) |
| open_cd07+settle01 | −0.016 (0.41) | +0.023 (0.63) | — | — |
| camduck_est (复测) | — | — | **−0.211 (0.0006)** | +0.078 (0.87) |
| settle_short+camduck | — | — | −0.063 (0.16) | +0.070 (0.84) |

读法：settle 缩到 0.1/0.05s 在发现池 camper 大幅正、确认池 camper 反向 → **NULL 关闭**；
camduck_est 在 684-715 复测 camper 大幅负（与 300-331 的 +0.117 相反）→ v12 的 camper 正信号
是池噪声（已上线，保持，不做进一步组合）。**R6 程序层至此再无任何候选**。

## 7. 种子暴露追加

684-715 已消费（confirm）。后续 fresh 池 716+。

## 8. 追加：face 节点前移屏（732-763）+ fast_walk 对手构建

| 候选 | camper | Δ(P) | hard | Δ(P) |
|---|---:|---|---:|---|
| base_ba60 | 0.7578 | — | 0.9062 | — |
| face_fwd (|ob|<0.4 & fresh<1 → vx 0.19) | 0.6250 | −0.133 (0.009) | 0.8125 | −0.094 (0.042) |
| face_fwd_touch (touching & |ob|<0.5 → vx 0.19) | 0.7109 | −0.047 (0.19) | 0.9062 | 0.0 (0.46) |
| face_fwd_push (+touching 旁路 outward 进 push) | 0.7031 | −0.055 (0.16) | 0.7891 | −0.117 (0.012) |

**全部负。关。**「face 相持时向前迈」不是杠杆（对 camper 反而更差）。

- fast_walk 对手（steer-walk@1 raw 绑 home/push，speed 0.6/0.7）：vs hard 0.188、vs ba60 0.047、
  vs camper 0.109 → 太弱，**不能用作训练场对手**（不进入下一臂）。
- 种子暴露追加：716-731（fast_walk）、732-763（face 屏）。后续 fresh 池 764+。

## 9. 追加：文献复核（用户要求多查论文）

- **William Chang robot-sumo**（williamc.me/projects/robot-sumo/how-it-works）：ES + PFSP 自博弈池
  （历史快照按 (1-wr)^2 采样）+ domain randomization（mu/mass/tau/noise/delay），**tie penalty**
  （L4 首跑因纯 win/loss/tie 学会了躲/拖时间：对 charger 从 99% 胜掉到 5% 胜 90% 平，加 tie penalty 后修复）；
  「learned bots 互相对局 100% 平局，贴中心谁也不让」——与我们 camper/hard 的超时平局分布一致。
- **AutomataLeague sumo**（README，已见 K108/`/tmp/al-sumo.md`）：win10 + push3（对手半径 delta，
  telescoping 不可 farm）+ alive2 − centre 贴边罚，RewardConfig 拒绝 shaping 超 win；
  「self-play win rate 恒 0.5 不携带信息，round-robin 是唯一绝对度量」「last ckpt 常非 best」。
- **榜面败局模式（API 实测）**：rosclaw/quacker/lenant 的近期败局**过半是 timeout 距离负**
  （rosclaw 4/12、quacker 6/12、lenant 10/12 的 recent losses），说明顶层对局也普遍被
  timeout 距离判定主宰——占中心/推出去不是「某一种对手」的问题，是全局计分结构。
- **缺口**：ba60 的 `home` 节点在 cd<0.07 即转 face（原地转），**从不进入 cd<0.07 的中心圈**；
  而 camper/强势对手 d_opp 0.01–0.04。晚段 red_zone 在 15s 后收缩到 ring=0.3 m，占中心者
  在 20s 判定里赢。

## 10. 追加：steer-walk@1 raw 单位 feed 屏（764-795）+ R1 配方缺陷取证

- `steerwalk_units`（home/face/push/find 绑 steer-walk@1 raw，feed 按 card 的 raw 单位：speed 0.55/0.6，
  wz ±1.2，face/find ±0.75）：camper **0.172**（falls 38）/ hard **0.328**（falls 59）vs base 0.719/0.844
  → **大幅负**（raw move 在接触推力下摔）。**关。**
- **R1 配方缺陷取证（R5 R1.final raw host）**：`submissions/sumo-r1/submission.json` 的 moves command
  `{"home":{},"face":{},"push":{},"find":{}}` 为空对象；`home/push` 的 feed 只有 `vx`（home）或 `wz`（push），
  raw host 命令槽**不会回退到 params**（program.py feed(): `if base is None or not values: return`；raw host 的
  `c[:] = fed if fed_now else move.command`，未 feed 槽=0）。⇒ R1 训练/部署时 `push` 节点 vx=0（不前进），
  `face`/`find` 的 wz 用 walk 单位 0.6 rad/s 写给 raw 单位槽（steer 类约 0.5→1.23 rad/s 的标度不同）。
  这解释了 R1 退化（K104/K106），且 **raw host 路线从未被公平测试**。
- 种子暴露追加：764-795（steerwalk_units）。后续 fresh 池 796+。

## 11. 追加：raw host 正确配方的零训练上界测试（待做）

- 若重启 raw host 臂：RAW_COMMAND 每节点给完整 13 槽（vx/wz 用 raw 卡单位），或 feed 同时给 vx+wz。
  R5 R1 的失败不能归因于 raw host 本身。

## 12. 追加：raw-host 权重/命令探针（796-827）→ 显著负

| 候选 | camper | hard | falls |
|---|---:|---:|---:|
| base_ba60 (walk-stand) | 0.680 | 0.820 | 24/14 |
| rawhost_same（ba60 权重，raw host，vx=0.4） | 0.266 | 0.234 | 4/21 |
| rawhost_fast（vx=0.6） | 0.266 | 0.391 | 9/16 |

读法：ba60 权重是 walk-stand 命令空间训练的，直接换 raw host 不可行（预期）。raw host 必须重新训练，
且 R5 R1 的配方缺陷（空 raw_command + push 无 vx）意味着 raw host 从未被公平测试。

## 13. 追加：bc1 判决 REJECT + CTRL.final 四池 pooled（524-555 新池）

- 524-555（fresh，64 rounds/panel）：
  | 臂 | camper | hard |
  |---|---:|---:|
  | bc1 | 0.4688 | 0.7344 |
  | base_ba60 | 0.6172 | 0.8359 |
  | CTRL.final | **0.8438** | 0.7344 |
  配对：bc1−ba60 camper **−0.148 (P=0.028)**、hard **−0.102 (P=0.033)** → **bc1 REJECT**（双面板负）。
  CTRL.final−ba60 camper **+0.227 (P=0.999)**、hard −0.102 (P=0.084)。
  bc1−CTRL camper −0.375 (P=0.000)、hard 0.000。
- **CTRL.final 四池 pooled（300-331、364-395、396-427、524-555，共 256 rounds / 128 seeds）**：
  camper **+0.098 CI P(>0)=0.9987**（四池全正：+0.039/+0.086/+0.039/+0.227）；
  hard −0.043 P=0.075（四池全微负）。→ **camper 强正、hard 中性偏负**（与 v12 同生态位但更强）。
- camduck_est (v12) 四池：camper +0.117/+0.086/+0.055/−0.211（第四池显著负），hard −0.039/−0.023/+0.070/+0.078；
  两池 pooled camper +0.102 P=0.978；不稳定。
- 种子暴露追加：524-555（bc1 确认）、796-827（rawhost 屏）。后续 fresh 池 828+。
- 环心航位推算误差实测（sense world.jsonl，用真实 forward_speed/heading 积分 vs true_x/y）：
  t=1..19 误差 **0.0000 m**（ba60 的 wx/wy 环心估计完全精确；K109 的 0.011–0.023 是另一口径）。

## 14. v13 提交（CTRL.final → entry daf6gtwlixh1）

- 提交命令：`duckbench submit sumo experiments/sumo-2026-12-20/exports/CTRL.final/submission.json
  --parent 1cww0t4tbr9w`（pin mv_9270b2009a3b = sumo-ctrl final ckpt steps 28,516,352；程序同 ba60）。
- 首赛：rating **1544**，1–2–0：L 2–4 vs @quacker-yyc、L 1–5 vs @shpq、W 6–0 vs Arena bot medium。
  （同日 v12 先例：首赛 1658，6 场后 1643→1599；rating 需 ≥3 场稳定。）
- 配额：剩余 20 条新 sumo entry/天（提交时间 2026-12-20T22:20Z）。
- CTRL.final vs ba60 四池 pooled camper +0.098 P=0.9987 / hard −0.043 P=0.075；
  camduck_est(v12) camper 四池不稳（+0.117/+0.086/+0.055/−0.211）。

## 15. 追加：house-hard 的 lean 终局节点移植到 ba60（828-859 fresh）→ 负

| 候选 | camper | Δ(P) | hard | Δ(P) |
|---|---:|---|---:|---|
| base_ba60 | 0.7109 | — | 0.8906 | — |
| lean14（t≥14 贴脸 home vx0.19） | 0.6328 | −0.078 (0.021) | 0.8281 | −0.063 (0.000) |
| lean10（t≥10） | 0.6172 | −0.094 (0.005) | 0.8281 | −0.063 (0.000) |

**关。** 结论：house-hard 的 lean 节点是它自己权重定制的，移植到 ba60 权重负。

## 16. 更正：R1 raw host 缺陷 = 单位错（不是空 command）

- 复核 program.py feed() 与 train.py host_config：`RAW_COMMAND` 缺省 → 每节点 command_vector({}) = 全 0 向量；
  program 的 feed 每 program tick 覆盖指定槽（`self.fed[:] = base; for i,v in values: self.fed[i]=v`），
  未 feed 的槽保留 raw_command 的 0。
- R1 的 program（sumo-roles.json）里：`home` feed vx="0.19"（这是 m/s，写进 raw 槽等价于 walk_command 0.19
  → 0.4 m/s? 不：`_interp(_FWD, 0.19)` = 0.4（command），所以 raw 槽 0.19 只给了 0.19/0.4 的加速度级），
  `push` feed 只有 wz → vx 槽 = 0（raw_command.home={} → vx=0）→ **push 节点永不前进**；
  `face`/`find` feed wz 0.6（raw 槽 ~0.6 rad/s，勉强可用）。
- 数值：walk_command_vx(0.19 m/s)=0.4（command 槽）；walk_command_vx(-0.16)= -0.3（BACK 插值）；
  `home` 的 vx feed 0.19 在 raw 槽直接给 0.19（约半速），`push` 0 → 站着。
- ⇒ **raw host 从未被公平测试**。修复臂（raw_host_fixed）：PROGRAM 用 raw 单位（home vx 0.4/-0.3、push vx 0.4），
  RAW_COMMAND={"home":{"vx":0.4},"push":{"vx":0.4},"face":{},"find":{}}，HOST="raw"，warm start alpha_walking。

## 17. 追加：v13（CTRL.final）败局 own-nodes 取证

- vs quacker (L 2–4): own nodes `0 open, 0.42 settle, 0.72 home, 3.82 face, 6.42 push, 7.22 home, 7.52 push, 8.12 home, …` → push 只持续 0.8/0.6 s；
  vs shpq (L 1–5): push 3.62→4.42（0.8 s）；
  vs emillio: 无 push 入边（home→face→spin_r），5.32 home→11.82 face；
  vs lenant: push 7.62→10.22（2.6 s）、11.22→13.52（2.3 s）。
  edge 序列显示对手 d_opp 0.01–0.06 持续贴中心，我方 0.05–0.15。
- 初判：push 被 `cd > min(0.3, ring − 0.14)` 过早退出（或 `not outward and cd>0.1`），未完成推下台。

## 18. 追加：push 退出阈值屏（892-923）→ 全部 null/负

| 候选 | camper | Δ(P) | hard | Δ(P) |
|---|---:|---|---:|---:|
| base_ba60 | 0.6719 | — | 0.8516 | — |
| push_room30（退出 cd>min(0.38,ring−0.1)） | 0.6875 | +0.016 (0.61) | 0.8516 | 0.0 |
| push_long（max_time 3→5 s） | 0.6719 | 0.0 | 0.8516 | 0.0 |
| push_exit_outward（删 not outward 退出） | 0.6328 | −0.039 (0.26) | 0.8047 | −0.047 (0.22) |

**关**（push_long 与基线逐项相同：push 的退出由别的条件先触发，max_time 不是瓶颈）。
种子暴露追加：828-859（lean 屏）、860-891（R1 feed 修复屏）、892-923（push 屏）。后续 fresh 924+。

## 19. 追加：R1.final 权重 + 修正 feed（860-891）→ 负（已训练在错误 feed 下）

- R1_original（原样）camper 0.5234 / hard 0.7266。
- R1_fixedfeed（home vx 0.4/-0.3、push vx 0.4）：camper 0.3516（falls 56）/ hard 0.5（falls 58）→ 更差。
  结论：R1 权重就是在旧（错单位）feed 下训练的，不能靠部署端修 feed 救回；raw host 须重训。

## 20. 发射：sumo-rawfix（raw host FIXED，60 min，seed 1203）

- 配置 `configs/sumo/raw_host_fixed.py`：PROGRAM=`programs/sumo-roles-raw.json`（home vx 0.4/-0.3，push vx 0.4）；
  HOST="raw"；RAW_COMMAND={"home":{"vx":0.4},"face":{},"push":{"vx":0.4},"find":{}}；其余同 board_aligned。
- 1 min smoke（sumo-rawfix-smoke）通过：训练 286k steps，导出 OK。正式运行 pid 74753，06:30 启动，预计 07:30 结束。
- 判据：fresh 池（924-955）paired vs ba60 与 CTRL.final（K110 口径）。
