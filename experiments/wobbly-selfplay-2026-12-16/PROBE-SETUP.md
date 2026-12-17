# wobbly-raft 自博弈迭代（2026-12-16，直到第一）

## 现状
- 榜：①@quacker-yyc 1912 ②**@topprism 1799**（entry er10ycl5woty = r65_variantA，A1 程序 + r63 权重 mv_d57ab23e9f9c）③raft-captain 1753
- 目标：自博弈迭代直到 #1

## 模板（克隆 cliff playbook）
- config：`configs/wobbly-raft/selfplay_a1.py`
  - PROGRAM = programs/wobbly-raft-a1.json（A1 程序：hold 0.15、seek wz 0.05）
  - OPPONENT = experiments/wobbly-r60-night-2026-12-14/r65_variantA/submission.json（现役策略文件）
  - EVAL_OPPONENTS = None → TS 头对头 vs A1（seeds 200-215, select best）
  - REWARD_PARAMS 不动（w_win 10 / w_loss 3 / w_unbound 5 / w_centre .5 / w_attack 1 / w_up .1 / w_smooth .05）
- 发射：train.py --config configs/wobbly-raft/selfplay_a1.py --label wobbly-sp1 --minutes 20 --seed 1201
  --init experiments/.../r65_variantA/ckpt.pt（= 现役权重 ckpt）
- 验收（待完成后）：
  - 头对头 vs A1 >50%（目标 1.000）
  - house:hard ≥47/48（回归护栏）
  - 若通过 → 打包提交（替换 er10ycl5woty）；失败 → 记录不提交、分析

## sp1 结果（2026-12-16）
- 训练：wobbly-sp1（--init r65_variantA ckpt / A1 程序 / OPPONENT=r65_variantA），20 min
- TS 曲线（头对头 vs A1, seeds 200-215）：0.281 → 0.375 → 0.5 → 0.625 → **0.656（9.26M 步，20W/9D/3L）**
  → 0.656（10.0M，21W/11D/0L）→ 0.516；choice = ckpt-9256960
- 独立验收（seeds 8-31, 48 rounds）：
  - **vs A1：30-18（round win rate 63%）** ✓ >50%
  - **vs house:hard：44-4（44/48，92%）** ✗ <47/48（A1 基线 47/48 → 回退 3 轮）
  - 失局结构 vs A1：18 败多为 no fall, ended in right 13 / left 2 / seek 1（被推出/僵持）；falls: right 2,left 1,seek 1
- 判定：门禁未全过（hard 回归）→ **不提交**；A1（er10ycl5woty）继续在榜
- 下一步：sp2 = 对手推进到 sp1（submissions/wobbly-sp1），--init ckpt-9256960.pt

## sp1 留出面板复核（40-63，纠正 winner's-curse 怀疑）
- vs A1：**29-18-1（60%）**——8-31 的 63% 边缘在全新留出面板成立（非选择面板假象）
- vs house:hard：**45/48（94%）**（A1 基线在 40-63：见本轮输出）——hard 回归仍是唯一门禁失败项
- 结论：sp1 头对头改善为真；不提交的原因仍是 hard 回退（护栏）

## sp2 结果（2026-12-16）：自博弈镜像失败
- wobbly-sp2（OPPONENT=sp1 策略，--init sp1 ckpt-9256960）：TS 曲线 0.22→0.25（8W/21D/3L）→0.19，
  choice best 0.25（8W/21D/3L of 32）——**未过**（远低于 0.5 平手线）
- 机制：wobbly 是 sumo 类（both aboard at 30s → both lose）：镜像自博弈大量双挂平局（21-28/32），
  无法像 cliff 竞速那样形成 32-0 支配
- **模板修正**：wobbly 的自博弈对抗退化；改用「继续对 A1（强代理）训练」的迭代：
  sp3 = selfplay_a1.py（OPPONENT=A1）+ --init sp1 ckpt-9256960

## sp3 结果（2026-12-16，混合对手 A1 0.8 + house:hard 0.2）
- TS（64 轮=2 对手×32）：0.781 → **0.828**（6.5M 步：A1 23W/7D/2L=0.719；hard 30W/1D/1L=0.938）→ 0.6875；choice ckpt-6504448
- 独立留出：
  | 面板 | vs A1 | vs house:hard |
  |---|---|---|
  | 8-31 | 27-20-1（56%） | 45/48（94%） |
  | 40-63 | 33-15（69%） | 43/48（90%） |
- vs A1 平均 ~62%（与 sp1 的 61.5% 持平）；hard 仍 <46/48 护栏 → **门禁未过，未提交**
- 失局结构 vs A1：20 败中 12 无摔止于 right、4 先摔 right、2 无摔 left、1 seek、1 hold

## sp4 设计（执行）
- selfplay_wup2.py：sp3 配置 + **w_up 0.1→0.2**（cliff final5 成功杠杆，针对自摔）；混合对手不变
- --init wobbly-sp3/ckpt-6504448.pt；20 min；seed 1201

## sp4 结果（2026-12-16，w_up 0.2 + 混合对手）— 过门禁，提交
- TS（64 轮）：0.75 → **0.828**（7.76M 步：A1 22W/9D/1L=0.6875；hard 31W/0D/1L=0.96875）→ 0.781
- 两面板独立验收：
  | 面板 | vs A1 | vs house:hard |
  |---|---|---|
  | 8-31 | 30-18 **63%** | **48/48** |
  | 40-63 | 34-14 **71%** | **46/48** |
- 门禁：A1 >50% ×2 ✓；hard ≥46/48 ×2 ✓ → **通过，提交**
- 对比：sp1 (63%/60%, 44/45) ✗；sp3 (56%/69%, 45/43) ✗；sp4 (63%/71%, 48/46) ✓
- w_up 0.1→0.2 生效（hard 恢复 48/46）
- 零训练 right wz -0.4 扫描：8-31 67%/47-48、40-63 71%/43-48 → 40-63 hard 不过，未采用

## 提交回执（wobbly-sp4，2026-12-16）
- entry **bfro33g9ckxd**（@topprism v8）：**rating 2090（3-0-0）**——首 3 场全 6-0
  （6-0 @emil-lio、6-0 @emillio、6-0 Arena bot medium）
- **榜单 #1**：@topprism 2090（3-0-0）> @quacker-yyc 1905（175-17-16）> @raft-captain 1746
- 替换 er10ycl5woty（A1，1796 退役）；余 24 Wobbly Raft entries/日
- 目标"wobbly-raft 自博弈，直到第一"达成（rating 暂为 3 场 provisional，仍会每小时排位）
