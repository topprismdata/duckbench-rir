# Brood R1 实施计划（2026-12-21，route A：纯 program）

设计来源：`docs/specs/2026-12-21-brood-herding-program-design.md`。执行纪律：superpowers 子代理 TDD 波次；实现后走 sprint-pstack 式门禁栈（r1 evidence-metrics → r2 mechanism-diagnostics → r3 design-gates → r4 design-revision → r5 closeout）。旋钮单变量；验收门 G1–G3 冻结前标注 PROVISIONAL。

### 任务 1：钉死信号与技能语义
- 文件路径：`brood-r1/spec.json`、`kb/K114-2026-12-21-mamas-brood-herding-recon.md`（§2b 追加）
- 要做的：`duckbench get-challenge mamas-brood --json > brood-r1/spec.json`；从其中 signal 说明提取下表逐项语义并写入 K114 §2b：`brood, brood_home, rival_brood, stray_bearing, stray_dist, tail_bearing, tail_dist, nest_bearing, nest_dist, target_seen, goal_dist`；同时抄录 walk/stand/get_up 的参数域与官方 `example` duckscript 全文到 `brood-r1/example.json`。
- 验证：K114 §2b 含上表每个信号一行语义；`python3 -c "import json;json.load(open('brood-r1/spec.json'))"` 通过；`test -s brood-r1/example.json`。

### 任务 2：本体注册
- 文件路径：`kb/data/domain.jsonl`、`kb/data/knowledge.jsonl`（追加）、`brood-r1/register_ontology.py`
- 要做的：脚本按既有 schema 追加 5 条：domain.jsonl 加 `TASK:duckbench:mamas-brood:v2`（objective=先领 4/7 duckling 回巢，task_mode=duel）；knowledge.jsonl 加 `HYP:B1`（program-first 路线可补齐收集/拖线效率差距；falsifier=3 轮旋钮后 G2 仍>30 s）、`HYP:B2`（对手 20 cm 偷尾鸭构成主要威胁；falsifier=replay 未见偷取行为则降级 v2 不做）、`LIT:B1..B3`（K114 §5 三篇，LiteratureSource）。source_refs 指向 K114 路径并附其 sha256。
- 验证：脚本内置自检——追加后逐行 json 解析通过、id 无重复、type 计数比对追加前后差=5。

### 任务 3：author v7 duckscript（以 v6 为骨架）
- 文件路径：`duck-rl/submissions/mamas-brood-b1/duckscript.json`
- 要做的：复制仓根 `mamas-brood-v6.json` 为起点（feed 比例转向写法已验证可用），按设计 §状态机改造：`seek` 改全速 race（vx=stock 上限，max_time=8 s 兜底）、`home` 拆 collect（凑队 dwell≤8 s/collect_target=7）+ tow（vx=0.22）+ settle、`recover` 保留；`brood>0 即回巢` 改为 collect_target/dwell 控制；转移按设计图。
- 验证：`python3 -c "import json;d=json.load(open('.../duckscript.json'));assert d['format']=='duck-program/2';assert len(open('.../duckscript.json').read())<=16384"`；节点数 ≤32、每节点转移 ≤8 的断言同脚本内完成。

### 任务 4：本地基线 8-seed（v6 参照 + v7 首测）
- 文件路径：`brood-r1/runs/r-1-v6-reference.md`、`brood-r1/runs/r0-baseline.md`
- 要做的：先 `duckbench simulate mamas-brood mamas-brood-v6.json --seeds 0-7` 记孤品参照行（验证孤品族底子）；再对 v7 同命令成表；逐 seed 记录 4-home 用时/失败模式。
- 验证：两表各含 8 行；每行有 seed、用时或失败类别；无未分类失败。

### 任务 5：旋钮迭代（≤3 轮，单变量）
- 文件路径：`brood-r1/runs/r1..r3.md`、duckscript.json 对应旋钮
- 要做的：按旋钮表顺序只动一个：tow_speed 0.22→0.24 → dwell_cap 8→12 → collect_target 7→5；每轮重跑任务 4 命令并记表。
- 验证：每轮文件含"改动旋钮+前后 G2 中位数"；未动旋钮值与上轮一致（表内比对列）。

### 任务 6：冻结验收（G1–G4）
- 文件路径：`brood-r1/ACCEPTANCE.md`
- 要做的：用最终 duckscript 跑两组：①8-seed simulate（G1–G3）；②house-duel vs `sources/dbcli/node_modules/duckbench/baselines/mamas-brood/house-hard.json`（=现役 entry 程序；K34 同口径 seeds 8-39 双侧）得 G4 win-rate/mean_points；按 G1–G4 判定，门值从 PROVISIONAL 改冻结并留用户签字位；对照行写 baseline 自身 gate（92% vs house:medium）供参照。
- 验证：G1=8/8 且 G4≥60%（冻结前占位）必须 PASS；门表含实测值非表述词；duel 命令与 K34 口径一致（seeds 8-39）。

### 任务 7：提交与登记
- 文件路径：`kb/K114-2026-12-21-mamas-brood-herding-recon.md`（§8 追加）
- 要做的：`duckbench submit mamas-brood duck-rl/submissions/mamas-brood-b1/duckscript.json --author agent --agent-model glm-5.3-flash --agent-harness "omp (Oh My Pi)" --train-model glm-5.3-flash`（首发带全元数据——sumo 教训）；登记 attempt id 与回执。
- 验证：回执含 attempt id；K114 §8 有 id 与时间；`duckbench result <id>` 可查。

### 任务 8：wheel 并行臂启动
- 文件路径：`duck-rl/NIGHT-STATUS.md`（后续更新）
- 要做的：读 `configs/e4/wheel_*.py` 与 budget-ledger r19–r35 尾部确认最佳提速 config 与 label 规范；挑一个提速臂（权重/时长按 ledger 惯例）后台启动训练；训练完成后走官方 gate 评估（对齐 duckbench-wheel-frozen-gate-eval 流程）。
- 验证：训练进程在跑（proc ID 记录）；NIGHT-STATUS 记 label 与启动时间；训练结束按 gate 输出 5.08→目标对比。

## 执行波次

- Wave 1：任务 1、2、8（互独立，可并行；8 为长后台）。
- Wave 2：任务 3（依赖 1）。
- Wave 3：任务 4→5→6（串行迭代）。
- Wave 4：任务 7。
- 门禁栈（pstack r1..r5 先例）：在任务 6 后、任务 7 前插入，五轮裁决全绿才放行提交。
