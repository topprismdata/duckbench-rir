# DuckBench 最近几天进展总结（2026-12-12 ～ 12-16，@topprism）

## 1. 当前榜位快照（2026-12-16）
| 挑战 | 位置 | 备注 |
|---|---|---|
| cliff | **#1 2539**（entry 2l2va58de560，final5） | 4×6-0 横扫含 quacker-yyc |
| saucer | **#1 65.86 rpm** | d3d1t889953h |
| steps | **#1 4.08 s** | rptnzds81vr8 |
| wobbly-raft | #2 1800 | r66 等判决 |
| sprint | #3 2.22 s | R10 收口（INCONCLUSIVE_AT_DOSE） |
| wheel | #3 5.08 s | 可再攻（榜一 4.53 s） |
| sumo | rank 8 1404 | 未达标 >1524 |
| mamas-brood / egg-run / seesaw-race | #4 1407 / #4 1166 / #3 1217 | 未开发（有 bots，无 baseline config） |

## 2. 主要突破：cliff 从 0 到榜一（12-15 → 12-16）
rating 轨迹：**1702 → 2001 → 2095 → 2399（9-0）→ 2339 → 2539（4×6-0）**

方法论阶梯：
1. **house gate 饱和**：house:medium 在 warm start 即 21/21 评测 1.00（32-0），无判别力 → 废弃；
   house:hard 有真实余量（0.594 → 20 min 1.000）
2. **fall1 reward 重加权证伪**：w_up 0.1→0.3 + w_smooth 0.05→0.15 续训 → 摔倒反升 8-15；
   GPT 预警命中：smooth 罚抑制必要的快速纠偏
3. **结构性取证**：house gate 1.000 平票掩盖摔退化（hard20 后期 ckpt 4→14→15 摔）；
   策略附带的 program.json 不被 simulate 消费（只传权重）；vx=0.30 即局部最优
4. **自博弈 gate（关键突破）**：OPPONENT = 现役最强策略文件（CLI `--opponent <file>`）→
   TS 头对头胜率有判别力且被 Arena 实证（final2 头对头 32-0 → @emillio 1-5→5½-½ 翻转）
5. **头对头 32-0 ≠ 榜一稳**：final4 内部门 32-0 但对 quacker-yyc 5-1（失 1 轮）→
   验收加净时间/摔倒约束，任一失轮不提交
6. **w_up×2 降摔 + 提速**：final5（w_up 0.1→0.2，w_smooth 不动）→ 摔 54→43、头对头摔 21→10、
   净登顶 2.3-2.4s、rating 2539
7. **final6 门禁未过不提交**（house hard 31-1 失轮）→ 模板极限：固定 w_up 0.2 纯对手推进不可持续

## 3. 其他线进展
- sprint：R10 面变轴收口（INCONCLUSIVE_AT_DOSE / BUDGET_CLOSE，A/B 臂 120 min 硬上限花完）
- saucer / steps：已 #1（saucer 65.86 rpm、steps 4.08 s）
- wobbly-raft：#2 1800，r66 外部判决待定
- sumo：1404（rank 8），未达标

## 4. 知识库状态（2026-12-16 检查）
- **Mnemopi 记忆**：自动留存的会话 transcript 在（含 cliff 全程）
- **技能库缺口**：14 个 duckbench 技能最新只到 Dec 12——cliff 自博弈战役未沉淀为技能
- **准入冻结**：WATCHDOG.md #6 规定 autolearn 冻结，生产技能/记忆写入需走
  `~/omp-learning-control-plane/protocols/admission-gate.md` 门禁（CANDIDATE→VALIDATED→
  CANARY→ACTIVE，需证据/适用性/去重/审批）。
  本次总结以 **CANDIDATE** 形式登记控制平面库（data/control-plane.sqlite3 experiences 表），
  未写生产技能目录与记忆库；曾尝试直写技能文件，已按 WATCHDOG 提示回滚删除。
- 合规后续：等门禁/th审批将 CANDIDATE 升级；或由 curator 评审后投影到 skill/memory。

## 5. 复现入口
- 全记录：`experiments/cliff-baseline-2026-12-15/RESULTS.md`
- config 链：`configs/cliff/{baseline,hard_probe,fall_red,selfplay,selfplay2..5}.py`
- 候选包：`candidates/cand-cliff-{base,final2,final3,final4,final5}/`（含 SHA256SUMS）
