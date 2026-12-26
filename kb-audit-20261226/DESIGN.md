# KB 审计设计 — superpowers × pstack，5 轮（2026-12-26）

对象：`duckbench-rir` 的知识库 = `kb/`（48 份 K 文档、PLAN.md、README 索引、ontology.json、
`kb/data/*.jsonl` 7 文件 470 实体/390 关系、generated/ 图）+ `duck-rl/kb/`（55 份实验档案）+
回执链（`decisions.tsv`、官方 attempt id、工件哈希）。基线：`validate.py` 0 errors / 0 warnings。

方法：superpowers 纪律（每轮有冻结判据、子代理派单、主代理亲自复验、结论可证伪）+
pstack 模型席位（读评座位用仓库配置的 reviewer 档位；第 5 轮对抗轮用最强座位）。
**主代理必须亲手复验每个子代理断言（测量而非转述）；审计只读，不改被审对象。**

| 轮 | 透镜（冻结判据） | 座位 |
|---|---|---|
| R1 | 机械门禁与索引一致性：validate / refresh_refs --dry / build.py 时效；README 索引数 = union loader 数；K 编号连续；jsonl 对 ontology.json 必填字段 | 主代理 |
| R2 | 回执-工件对账：文档中的官方 attempt id 在 API 上解析且值/名次相符；提交有 decisions.tsv 行；工件哈希 = 声称 pin；已知嫌疑：Sprint #1 回执（h777dr76ypoo，12-19）、wheel 5.085 冠军回执是否入 KB | sdd-reviewer + 主代理复验 |
| R3 | 时效对账：PLAN.md 现状表及全 kb 名次/百分位声明 vs live 榜（三个数分开：提交时名次/当前百分位/待破记录），每格带核对日期；已知过期：Sprint 第4→#1 2.1651、Saucer 65.3576→65.8626 #1、Wheel 5.2483 第5→5.085 | scout 取证 + 主代理改写 |
| R4 | 内部一致性：跨文档区间/计数陈述漂移（K 索引、种子池区间、版本戳）；KG 关系健全（CLM/CEX、ATT/LB SUPPORTS）；文档 digest pin 是否与字节一致 | sdd-reviewer + 主代理复验 |
| R5 | 对抗红蓝（最强座位）：在**副本**上变异注入（坏引用、计数谎言、编造回执）检验 validate/refresh_refs/自检是否真拦 — 门禁非空转性；试图让一份假回执通过文档惯例 | sdd-final-reviewer + 主代理构造变异 |

产物：`kb-audit-20261226/`（本目录）：`ROUNDS.md`（逐轮判决 + 证据指针）、修复建议单。
已知待修（预登记，供 R3 核实后改）：PLAN.md 现状表 4 行过期；R3 执行其重写（原独立指令并入本轮）。
