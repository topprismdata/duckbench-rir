# K109 · Sumo R6 升格屏 NULL（锚定关闭）+ rival_* 勘误 + cam_duck 感知栈更正（2026-12-21）

> 来源：`experiments/sumo-2026-12-21-r6/screens/results_promote_264_295.json`（新池 264-295，
> paired bootstrap 10k）、`results_confirm_8_39.json`、`results_anchor.json`（200-235）、
> `results_gate_8_39.json` + `gate2_screen.log`、官方 CLI `get-challenge sumo --json`
> （28 信号 schema 实测）、ba60 program.json 全量。边界：零训练、零提交；冻结裁决不变。

## 0. 结论（三句话）

1. **锚定阶梯关闭（NULL）**：end_crouch14 / end_crouch10 在全新池 264-295 paired vs ba60
   四个 Δ 全为负（camper −0.008/−0.031，hard −0.016/−0.047），CI 均含 0。K108 的
   「首正向信号」（200-235 +0.035/+0.021）**未复现**——8-39 与 200-235 两池都在变体
   设计期被查看过，正向 cell 属选择偏差。
2. **rival_bearing/rival_dist 在官方 CLI 不存在**（勘误 E6/E8）：编译器拒绝 + get-challenge
   28 信号 schema 均无此二名。官方对手感知栈 = `cam_duck_seen/bearing/dist`（头相机射线，
   文档无噪声，3 m）+ `target_*`（±3% 距、±0.03 rad 噪，2 m、±40° 锥）+ `touching/
   touch_bearing`（全向接触）。K108 L2 前提错误，但**修订版 L2'（cam_duck 手术）未测**。
3. **新池败因结构**：own fell_off 是最大败因（camper 14/28 败局，hard 23/30），timeout 次之
   （camper 12，hard 3）；锚定不改变 falls（22→21/22，28→28/28）。ba60 在 hard 上 42/64
   回合以 fell_off 收场——双方高频掉台，赢下掉台回合即赢局。

## 1. 升格屏（新池 264-295，32 seeds × 2 sides = 64 rounds/面板）

| 候选 | camper pts | hard pts | paired Δ camper | paired Δ hard |
|---|---:|---:|---:|---:|
| base_ba60 | 0.5000 | 0.5156 | — | — |
| end_crouch14 | 0.4922 | 0.5000 | **−0.0078** CI[−0.117,+0.102] P(>0)=0.42 | **−0.0156** CI[−0.063,+0.031] P(>0)=0.21 |
| end_crouch10 | 0.4688 | 0.4688 | **−0.0312** CI[−0.141,+0.078] P(>0)=0.27 | **−0.0469** CI[−0.141,+0.039] P(>0)=0.13 |

判读：无正信号；crouch10 的 P(>0)≤0.27 连「可能正」都撑不起。**不提交，锚定阶梯关闭。**

## 2. 三池交叉表（paired Δ vs ba60，camper/hard）

| 候选 | 8-39（已查看） | 200-235（已查看） | 264-295（fresh，未查看） |
|---|---:|---:|---:|
| end_crouch14 | +0.172 / +0.070 | +0.007 / −0.007 | −0.008 / −0.016 |
| end_crouch10 | +0.164 / +0.008 | +0.035 / +0.021 | −0.031 / −0.047 |
| end_stand14 | +0.164 / +0.070 | +0.021 / −0.035 | 未跑（阶梯已关闭） |

模式：两个「已查看」池的幅度（+0.16~+0.17 camper）远大于 fresh 池（≈0 或负）——典型的
selection-bias 衰减曲线。教训（stuck-retrospective skill 的 mutation/holdout 纪律）：**任何
变体阶梯必须在设计期未查看的池上做 paired 裁决**，本仓此前所有屏（含 K108 锚定屏）都违反
了这一点；R6 起升格屏一律 fresh 池。

## 3. 勘误记录（用户指令：错了要记录）

- **E6**：K108 §4 L2「rival_bearing/rival_dist 干净全向」前提错误——官方 CLI 信号表（28 名）
  无此二名，编译器显式拒绝（screen_r6_rival.py rc=2，unknown name 'ob' 级联错误实为
  rival_dist/rival_bearing 未解析）。**修订**：L2 改写为 L2'（cam_duck_* 手术，见 §5）。
- **E7**：K108 §0.1「R6 出现第一个正向信号：end_crouch10 …」撤回——fresh 池未复现
  （§1），正向 cell 属选择偏差（§2）。锚定阶梯（stand/crouch @10/14）整体关闭。
- **E8**：notebook「rival_bearing=wrap(atan2(dy,dx)−heading) … opt-in」的来源是 RL kit 训练
  环境（program.py RIVAL_SIGNALS），**不是官方 CLI**；训练-提交信号面不一致风险登记：任何
  用 rival_* 训练的 MLP 在官方 CLI 下无此输入，提交前必须做信号面 diff。
- K108 E4（「程序层已穷尽」被锚定屏证伪）现再修订：锚定关闭后，程序层在**未测杠杆**上
  仍开放（L2' cam_duck、gate 语义 fresh 池复测），但已测杠杆（fc1、t3prog、锚定阶梯）全灭。

## 4. 新池败因结构（ends/losses by reason，64 rounds/面板）

| 面板 | 候选 | timeout | fell_off | down | red_zone | 败局分布 |
|---|---|---:|---:|---:|---:|---|
| camper | base_ba60 | 37 | 23 | 1 | 3 | fell 14 / timeout 12 / red 2 |
| camper | end_crouch14 | 38 | 23 | 1 | 2 | fell 14 / timeout 14 / red 1 |
| camper | end_crouch10 | 39 | 22 | 3 | 0 | timeout 15 / fell 13 / down 1 |
| hard | base_ba60 | 16 | 42 | 3 | 3 | fell 23 / down 3 / timeout 3 / red 1 |
| hard | end_crouch14 | 16 | 42 | 3 | 3 | timeout 2 / fell 23 / down 3 / red 1 |
| hard | end_crouch10 | 20 | 40 | 3 | 1 | fell 23 / timeout 3 / down 3 / red 1 |

读法：hard 上掉台是主节奏（66% 回合 fell_off 收场）；camper 上僵持（58% timeout）但败局
里掉台略多于 timeout。锚定对两者都无结构影响。

## 5. 修订杠杆（R6 下半场）

| # | 杠杆 | 依据 | 下一步 |
|---|---|---|---|
| L2' | **cam_duck 感知手术**：ox/oy 改用 cam_duck_dist/bearing（无文档噪声、3 m）替代 target_*（±3%/±0.03 rad、2 m）；wx/wy 航位推算漂移可试 touching 修正 | ba60 对手估计全走噪声 target_* + last() 保持；cam_duck_* 是官方栈里唯一更干净的对手通道 | fresh 池（300-331，新）paired vs ba60；单变量阶梯 |
| L3 | 奖励层训练（AutomataLeague 配方：telescoping push delta + centre 罚 + balance 审计） | 程序层已测杠杆全灭；K108 §1 配方 | 仅 L2' 失败后投入；先核对 R5 sumo 训练设施状态 |
| — | gate 语义（touch/center/both） | 8-39 全被支配/中性，且组合伙伴（锚定）已关闭 | 不再投入，除非 L2' 改变估计质量后复测 |

## 6. 种子暴露登记（新增披露）

- 264-295：本屏已消费（exploratory，升格裁决用）→ 后续池避开。
- 200-235：K108 屏已暴露（旧记录补披露）。
- 232-235：与 FINAL 池 232-263 重叠 → **FINAL 池部分污染**，任何 G-F 单次消费前须先处理
  （换池或披露降级）。
- 下一个 fresh 池：300-331（未触碰）。

## 7. 板面语境（官方评级语义，get-challenge 实测）

- 官方 metric = match_points 评级：medium Arena bot 固定 1200，「a rating from every round
  of your duck's rated matches」；ranked match = 3 个 secret seeds × 双侧 = 6 回合。
- 当前 sumo 1404（rank 8）≈ 高于 medium bot 204 分；目标 >1524 需对玩家池（「another
  player's duck」）多赢。本地面板（camper/house:hard）只是代理，服务器对局才是裁决。
- rivals/ 目录的对手 attempt 记录 program=null（public:false 隐藏程序体）→ 强对手复现
  受阻，除非 API 暴露程序体（未验证）。