# Wheel P1 — push-phase specialist 预注册（冻结于 2026-12-26，发射前）

**Owner 授权**："授权 P1 发射"（2026-12-26 chat）。**预算授权**：union 对账 8260.45 min > 6000 后，
owner 选 "raise_and_go"：cap 提至 **8400**（duck-rl/budget.json 本次提交），P1 剂量 60 min 训练 +
~20 min 评测；治理修复（合并两账、统一 cap）为 owner 批准的 KB 跟进项。
**依据**：P0 取证（`experiments/wheel-p0-2026-12-26/P0-RESULTS.md`，24/24 官方 finish_t 交叉验证）
——纪录 0.55 s 优势全在 push 段（0.799 vs 0.646；纪录冲线仍爬 +0.039/s，我方衰减到 0.577；
launch 两边相同）；纪录程序即 run→drive→push 分相结构，meta 自述在迭代 push 步态。
**重开条款**：MIN/WANG closure TOTAL 的例外通道 "officially valid program/gait representation
change"——分节点专项化 + 真实入口分布训练，不在已关闭的六轴（奖励加权/feed 嫁接/raw-host/高角
restart/命令分布/血统挖掘）之内。**判据冻结后不得就地改写**；修订另写 errata 段。

## 1. 假设

**H-P1**：把「维持高角」从单策略不可解问题改为分相问题——在纪录式 3 节点程序
（run 1.2 s → drive 0.5 s → push；run 由冠军 move 驱动，无 feed）中，**只训 drive+push 节点**、
训练 episode 从冠军的真实 drive 入口状态分布出发（handoff bank，handoff_share=1.0），
60 min 暖启冠军（weights-only），能在 fresh 池上把 push 段 rim 抬过冠军并更快完赛。

## 2. 臂的字节级身份（发射前冻结）

| 项 | 值 |
|---|---|
| config | `duck-rl/configs/wheel/p1_push.py` |
| program | `duck-rl/programs/wheel-p1-drivepush.json`（run 节点 move = champion `policy.mlp.json`，绝对路径；无 feed——P0 A1' 已证 wz feed 对 wz=0 冠军 OOD、CLI 拒绝 walk 节点吃 body feed） |
| TRAINED_NODE | `["drive","push"]`（kit：list 首节点从 episode 起点训练 = drive，导出绑双节点） |
| SCHEDULE | `[(0.5, "push")]`（episode 从 drive 入口起，0.5 s 后切 push，= 纪录时序） |
| ENV | `start="handoff"`, `bank=banks/wheel-p1-drive-entry-champ.json`, `handoff_share=1.0`, `fall="tilt45"`, `end_on_finish=True`, `act_rand=False` |
| bank | `make_bank.py --challenge wheel --program programs/wheel-p1-drivepush.json --nodes drive --policy run=champion --seeds 1000-1255` → **256/256 states**（champion 驱动 run；charged 12 s，已入账） |
| warm | `WARM_MLP = submissions/r37_wheel_chain_champ/policy.mlp.json`（mv_d1c7ce1fb098，bin sha `d1c7ce1fb098…` 已核）；无 `--init`（K123 同式，fresh optimizer） |
| reward | baseline 逐字（w_rim=20, w_ang=8, w_metric=20, w_finish=5, w_time=0.5, fall_pen=6, w_smooth=0.05, w_y=20, y_free=0.05）；**无新增奖励项** |
| learner | MLX，INIT_STD 0.05，LR 1e-4 自适应，WARMUP_ITERS 30（kit 默认 knobs） |
| seed / 剂量 | `--seed 1214`（fresh：wheel 历史 741/833/1201/1210-1213/1220/1221/1230），`--minutes 60`，不追加 |
| TS 选带 | seeds 100-115，every_s=50，select="best"，final=True（开发带，K123/K125 同式；K75 教训已记录：TS 选择不是泛化保证，只作机械选择） |

## 3. 池与判据（先写死；顺序纪律）

- **开发选择**：TS 100-115（kit 机械选 ckpt；不在门池择优）。
- **S 门（主判据）**：fresh seeds **1360–1487**（128，MIN 预注册预留、从未消费），官方 CLI
  （隔离 `DUCKBENCH_HOME` + `DUCKBENCH_NO_UPLOAD=1`）候选 vs 参照同池配对：
  **mean Δ ≤ −0.084 s 且 paired-t 95% CI upper < 0**（Δ = 候选 − 参照，负 = 更快）。
  参照 = 现役 5.08 冠军 `mv_d1c7ce1fb098` 现役提交件同池重跑。
- **机制门（与成绩分开裁，K79/SOP v2 §7）**：Python env 回放组装程序（同 12-23 capture 口径）
  于门池 seed 子集：**push 窗（1.7 s→完赛）rim 均值 > 0.646 m/s**（冠军 Py-env 值）**且
  rim@finish 斜率 > 0**（冠军为 +0.006 ≈ 平）；同时记录稳态 θ。成绩过门 + 机制不过 →
  如实报 discrepancy，不晋级、不提交。
- **C 确认池**：seeds **1488–1615**（128），仅 S 门过**且**机制方向成立后访问：方向门 mean Δ < 0。
- 报告同时披露 t-CI / bootstrap-CI、DNF 计数、per-seed 分布。

## 4. 预设停止 / 无效条件

- 训练崩溃或剂量 < 55 min → 无效，不评估。
- 导出 pin == 冠军 pin（`mv_d1c7ce1fb098`，未学到东西）→ 无效。
- 训练内 TS 曲线全程 15 s（0/16 完赛）→ 停，记 FAIL（handoff 起点不兼容）。
- 零提交：即使全门通过，晋级/上传需 owner **再**单独授权。

## 5. 预算与治理披露

- Union 台账对账（本次提交前完成）：main 329 + worktree 510 行，去重 262 → **577 唯一行，
  per-label union = 8260.45 min**，超 6000 cap 2260 min（worktree cap 自 df0bf802 12-04 起 null
  无授权记录）。Owner 裁决：cap → **8400**，P1 授权剂量 60+20 min，治理修复（合并两账、统一
  cap、K57 追记）为 KB 跟进项。**本 PREREG 即治理披露记录。**

## 6. 与已关闭轴的关系（预答评审）

| 已关闭轴 | 本轮是否触碰 |
|---|---|
| 奖励加权（K09/K33b/W-N1/W-N2/WANG） | 否——reward 逐字 baseline |
| feed 嫁接/训练（K102/K123/K124） | 否——全程无 feed |
| raw host / 新命令空间（K122/L3） | 否——walk-stand + 冠军 run |
| 高角 restart / bank 挑选（K134/L4） | 否——bank 是**入口分布**不是高角态挑选（drive entry，θ≈launch 回落后的常态分布） |
| 命令分布（K125/L2） | 否——vx 固定 0.19 |
| 血统挖掘（MIN） | 否——新训练 |
| **新增机制类** | 分节点专项化 + 真实 handoff 入口分布 + 纪录式分相结构（KIT 原生：TRAINED_NODE list / SCHEDULE / start=handoff；sprint K74/K92、turntable 先例） |
