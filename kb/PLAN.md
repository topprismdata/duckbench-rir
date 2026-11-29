# 全赛事夺冠计划（KB 驱动）

原则：先诊断再训练；每个结论入库；**预算要花在假设上，不是花在重新推导已知数字上**（K26 §5e，契约门禁 R8）。

## 现状与判断（2026-11-29）

| 赛事 | 我们 | 冠军/榜首 | 差距 | 诊断 | 下一步 | 预算已用 |
|---|---|---|---|---|---|---|
| Steps | **5.234（榜 #1）** | 5.234（我们） | — | 链在本机复现并续训：t0 6.747 / s2 6.529 / s2b 5.867 / **s2c 5.257**（10520 iters，Mac 同段 2.9×）；"过了 5.71 之后就没收益"是**假假设**，续训又降 0.61 s（K26 §5/§5g） | 守住 #1；下一轮把机时全押在假设段 | 见下 |
| Saucer | **55.699** | 59.33（@quacker-yyc） | −6.1% | 零训练旋钮扫描有效：vy −0.04 / wz 0.03（K25 §2）；提交时 #3，现被 @shpq、@quacker-yyc 超到 #4 | 接触/角动量（CLM:A2:01）；不再训 | — |
| Sprint | **2.40**（#5/11） | 2.17（@bonuck） | −9.7% | 链到 2.40–2.41 即打平；要 #4 需 < 2.302 | **不做**：按 7.3× 需 883 min，终点也只是打平（K25 §7） | — |
| Wheel | 5.25（#4/4） | 4.60（@shpq） | −12.4% | gentle 30-min 平台（K09）；轮缘加速被减速抵消（CLM:W1:02） | 接触连续性 | — |
| Turntable | 10.27（#3/3） | 12.78 | +24% | 仅零训练基线 | 训练 + 命令序列搜索 | — |
| Hurdles | **2.03** | — | — | 奖励修正夺冠（K17/K18）；**赛事已下线（页面 404）** | 冻结 | — |
| 6 个 duel | cliff 1583 / wobbly-raft 1408 / sumo 1305 / egg-run 1123 / seesaw-race 967 / mamas-brood 705 | 评级制，无排名 | — | 首次参赛（CLM:K26:02）；move 由本地 probe 选出 | 评级随每日对局变化 | — |

## 已排除的做法（勿重复）

- 名义命令扫描（K04）；库内强策略短微调（K02）；`--init` 改 INIT_STD（K01）；多节点同/异权重拼接（K06）；跨任务起点迁移（K10）。
- **Sprint 链**（K25 §7）：终点打平、预算装不下 → 不做。
- **用 8-71 从候选里挑策略**（CLM:K26:select）：实测比 kit 自己的导出更差 → 候选只取 kit 的导出，8-71 只排段次、8-39 才是盲测。
- **checkpoint 写盘当掉速主因**（CLM:K25:iowrite 被 CEX:K26:iowrite 推翻）：0.06 MB/s，均摊 <0.002 s/iter。
- **单点瞬时 sps 当步速倍数**（CLM:K25:rate 被 CEX:K26:rate 推翻）：干净校准 1.83 s/iter；长跑 9.4 h 稳态 2.27–2.67 无衰减 → 掉速主导项是 **agent 自己的并发 eval**。

## 当前实验

- **Steps 链（Windows 本机重建）**：s2c 进行中，450 min 预算，--ckpt-every 2.75M、--ts-every-s 1200（候选数 ≈24，与 Mac 同量级）。in-loop 评估 5.24–5.29。
- 门禁与判据见 `.work/CHAIN_RUN.md`「收尾清单」；契约见 `scripts/rl/run_manifest.json`（`validate_budget.py` 必须 exit 0）。

## 预算纪律

- **每段先声明用途**（TEST_HYPOTHESIS / REPRODUCE_BASELINE），假设段的墙钟不得少于基线段（契约 R8）。
- **墙钟按 P90 地板速率 × 1.05 分配**（K26 §5c），每段设墙钟下限；启动前过 `validate_budget.py`。
- **训练期间只读文件**：不跑 sim/eval/du/powershell（会抢 CPU，速率可从 2.3 掉到 15 s/iter）。
- 连续两个 5-min 窗口无改善 → 停（已用于 hurdles）。
- 冠军门禁：**领先 3% 且完赛达标**；提交前用**选择池 + 盲测留出池**两池验证（8-71 排段次、8-39 盲测、0-7 只报告）。
- 提交前 `query.py support <CLM>` 必须能列出到 ATT/LB/EV 的证据链（KB 纪律 4）。

## 机制（别再靠记）

| 机制 | 位置 | 拦什么 |
|---|---|---|
| 运行时资源锁 hook | `~/.omp/agent/extensions/resource-guard.ts` | 训练存活时的并发计算 |
| 算力契约门禁（R1–R8） | `scripts/rl/validate_budget.py` | 用坏速率定时 / 欠分配 / 饿死假设 |
| 诚实性 TTSR 规则 | `~/.omp/agent/rules/enforce-budget-contract.md` | 未验证的耗时估算与并发评测意图 |
| 流程与脚手架 | `~/.omp/agent/skills/long-horizon-resource-gate/` | 触发条件 + 六步流程 + 验收 |
| **外部建议必须有出处与原文**（政策 DEC:KB-POLICY-01） | 校验器 R9 + `~/.omp/agent/rules/external-advice-sourcing.md` + `kb/external/` | 没有原文引用/入库的外部建议 |
| **出处反幻觉闸** | `scripts/kb/verify_citations.py` | 出处不存在、标识符解析不了、只查标题不查作者 |
| **产物引用真伪审计** | `scripts/kb/refresh_refs.py` | KB 里的文件路径指不到东西、哈希没记、"说文件没了"却其实在 |
