# SUMO 复开轮计划（2026-12-20）— H-E 原始宿主接触步态（raw contact gait）

状态: DRAFT → 待 GPT 五轮评审（复开三条件：新机制假设 ✓ / 评分语义冻结 ✓ / 含 camper 的验收合同 ✓）
现役 entry: pvl1vjvewbyn（@topprism v8, ba60, rating 1532, 40–31–13）。**本轮不到门禁全绿不提交。**

---

## 1. 新证据（2026-12-20 实测，官方 API 50 场 / 300 轮全量）

数据: `evidence/matches/*.json`（50 场 rated 全量逐轮），`evidence/rated_summary.json`。

### 1.1 逐轮败因分类（300 轮）

| 我方丢轮原因 | 轮数 | 占比（160 丢轮） |
|---|---|---|
| **timeout（20s 距离判定负）** | **103** | **64%** |
| fell_off（被推/自摔出台） | 25 | 16% |
| down（倒地 3s 判负） | 21 | 13% |
| red_zone（15s 后出安全圈） | 11 | 7% |
| 平局轮（全部 timeout 判定，|Δd|≤3cm） | 26 | — |

- 判定规则（官方 info 实读）：timeout = closer_to_centre 胜，**draw_band_m = 0.03**；ring 15→20s 收缩 0.5→0.3；down_loses_s=3；fell_off_drop_m=0.05。
- **129/300 轮（43%）由 20s 距离判定决定**（103 负 + 26 平）。26 平局 = 与对手终局距离差 ≤3 cm —— 极小边际。
- 我方摔倒频率（对手致/自摔合计）：**179 次摔 / 300 轮 = 0.60 次/轮**。

### 1.2 逐对手档案（50 场，W-L-D 为场次）

| 对手 | W-L-D | pts/场 | rating | 训练分钟 | 我摔/轮 | 对摔/轮 | 我丢轮原因分布 |
|---|---|---|---|---|---|---|---|
| motherducker | 4-14-2 | 0.250 | 1522 | 16.0 | 0.78 | 0.13 | **timeout 39** / fell 11 / down 9 / red 5 |
| emillio | 4-5-2 | 0.455 | 1491 | 102 | 0.62 | 1.14 | timeout 15 / down 8 / fell 4 / red 3 |
| deepsolution-robotics | 3-2-1 | 0.583 | 1487 | ? | 0.25 | 0.47 | timeout 13 / red 1 / fell 1 |
| shpq | 0-3-2 | 0.200 | 1645 | ? | 0.53 | 0.93 | fell 7 / timeout 9 / red 2 / down 1 |
| rosclaw | 0-3-0 | 0.000 | 1797 | ? | 0.44 | 0.33 | **timeout 14（纯距离判定）** |
| quacker-yyc | 0-2-0 | 0.000 | 1772 | 56.6 | 0.33 | 0.08 | timeout 8 / fell 1 |
| lenant | 0-1-0 | 0.000 | 1691 | 61.7 | 0.17 | 0.33 | timeout 4 |
| romashio | 0-1-0 | 0.000 | 1218 | ? | 1.00 | 0.67 | down 3 / fell 1 |

读法：
- **timeout 距离判定负 vs 所有强对手都是第一败因**（rosclaw 14/14、quacker 8/9、lenant 4/4 纯 timeout）。
- 对激进推挤型（motherducker/shpq/emillio/romashio）：我摔 0.5–1.0/轮，摔后失位 → timeout/red_zone/fell 连锁。
- vs emillio 我们把对手摔 1.14/轮 仍输 15 个 timeout 轮 —— **摔不是充分条件，终局占位才是**。
- H-D 修正（K76 §5）：rated 池不是"camper 占比未知"的单问——是**两类败因叠加**：终局距离负（所有对手）+ 接触中摔倒失位（激进型）。

### 1.3 结构事实（本仓已冻结知识）

- 策略 obs 无对手（K76，架构事实）；可行域 = 程序层 + 接触分布层 + **步态本身**。
- K76 终局结论：prog1-5 全否 → "**约束在步态（接触质量），不在节点路由/门控**"。
- fc1/ba120：训练场加 camper / 加时长都不解决（camper 面板 0.705–0.754 < 0.78，且挤压对抗崩坏）。
- walk-stand 宿主天花板：指令驱动 stock walk，**vx ≤ 0.19 m/s**、无姿态控制（CLI probe 文档原文）。
- **宿主原文事实**（train.py / duel_env.py，kit 1.15.0/1.17.0）：
  - duel 支持 HOST="raw"：训练节点绑 raw move，duckscript feed 每 tick 覆写 command 槽（训练=提交一致）。
  - BASE_STRATEGY：其余节点绑既有策略（ba60），被训练节点条目自动剔除，导出携带全部 move。
  - raw move 输出直接驱动身体（无 stock walk 速度天花板，姿态可控）；obs 61 维不变。
- 榜面旁证：头部 entry 绑大量 raw move（rosclaw 7 个 raw、quacker 含 base-crouch@2 + base-stand-still@2 + 2 raw、shpq 2 raw）；我方 v8 仅 1 个 walk-stand move + 4 库 raw。
- **未试过**：raw 宿主**训练**的接触步态（12-14 只试过库 move 换绑 swap，全部更差/不可迁移——那不是训练）。

## 2. 机制假设 H-E（可证伪）

**H-E：walk-stand 指令宿主封顶接触相步态质量（0.19 m/s 速度上限、无低姿态/发力控制）；rating 场 43% 轮次的 20s 距离判定负 + 0.6/轮摔倒，主要由接触相步态劣势造成。把接触节点换成 raw 宿主训练的 move（同场地、同奖励、同程序语义），可在不改变程序路由的前提下提高终局占位与抗推稳定性。**

可证伪预测（若 R1/R2 门禁面板不优于 ba60 同批基线，H-E 证伪，sumo 回到保守模式且 raw 线关闭）：
- P1：timeout 轮的终局距离差（d_self − d_opp @ t=20）分布改善；
- P2： camper/hard 面板摔倒次数/轮 ≤ ba60 同批；
- P3： camper 面板 pts ≥ 0.78（camper 是 motherducker 型锚占对手的本地代理）。

评分语义冻结（官方 info 原文，面板一律走官方 CLI `simulate sumo`，不用 Python reward 作门禁数）：
timeout= closer_to_centre / draw_band_m=0.03 / ring 0.5→0.3 @15-20s / down_loses_s=3 / fell_off_drop_m=0.05 / 6 轮每场（3 hidden seeds × 双 side）。

## 3. 实验臂（两臂串行，各 60 min，seed 由 run 抽取后冻结登记）

| 臂 | config | 变量 | 其余 |
|---|---|---|---|
| **R1** | `configs/sumo/raw_host.py` | **仅 HOST=raw**（board_aligned 原配方逐字，节点 [home,face,push,find] 全 raw，WARM alpha_walking） | 场 medium .5+hard .5、奖励、LR、TS_EVAL 全同 ba60 |
| **R2** | `configs/sumo/raw_contact.py` | HOST=raw + **TRAINED_NODE=[home,push]** + BASE_STRATEGY=sumo-ba60（face/find 冻结 ba60）+ WARM_MLP=ba60 权重 | 同上 |

R1 分离"宿主效应"（干净单变量）；R2 是低风险混合（保留被 12-14 证明重要的 face 与冻结基线）。两臂共享同一门禁合同，只有全绿者可提交；两臂同绿取 camper+timeout 指标优者。

预算：R1+R2 各 ~70 min wall（60 min 训练 + TS 开销）+ 面板 ~40 min。smoke 已耗 175 s（已证实 raw duel 可编译可训练，sps ~3.2k）。

## 4. 预注册门禁（对 final ckpt 与 TS-best ckpt **都**测；K76 教训：TS 并列 best 可在门禁池分叉）

开发池 = TS 100-131（同 ba60 口径，禁用于选点，只作 dev 记录）。门禁面板（官方 CLI，同日同环境串行测，8-63 seeds × 双 side = 112 轮/面板）：

| 门 | 面板 | 阈值 | ba60 同批参照 |
|---|---|---|---|
| G1 | camper 112 轮（`evidence/camper.json` 程序） | pts ≥ 0.78 | ba60 同批重测（K76 记录 0.732） |
| G2 | house:hard 112 轮 | pts ≥ 0.839 | ba60 0.839 |
| G3 | h2h vs ba60 112 轮 | pts ≥ 0.55 | 定义 0.500 |
| G4 | 摔倒率（G1+G2 合并 224 轮） | falls/round ≤ ba60 同批 | 当日实测 |
| G5 | timeout 轮 pts（G1+G2 中 t≥19.5s 决出的轮） | ≥ ba60 同批 | 当日实测 |
| G6 | TS dev 100-131 | ≥ 0.92（记录用，不选点） | ba60 best 0.9297 |

提交规则：六门全过（两 ckpt 皆过）→ 用户签署后提交（entry 替换不可逆，每日新 entry 限 10）；任一门挂 → 不提交，结果入册 KB。面板 JSON（含逐轮 end 理由与 fell_count）归档 `evidence/`，判定用 JSON 不用 --brief 文本桶（K76 口径教训）。

## 5. 本轮不做（防扩散）

- 不改 program 路由/常量（prog 线已 5 连否，保持冻结）。
- 不加 camper 进训练场（fc1 已证配方失衡；本轮场配置与 ba60 逐字同）。
- 不做 sense/视觉对手感知（H-B 轨道、sense 线留作后手，本轮不动）。
- 不在 8-39/40-71 留出池做任何选点；留出池只用于最终冻结复核。
