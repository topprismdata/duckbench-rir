# Raw command 运行时语义（P1-R3-01）：push.vx 继承的完整链路

结论先行：**raw 宿主下 push 节点的 params.vx=0.19 不进入命令块；push 的有效命令 = 零块 + feed 覆写（只有 wz 槽）。** 训练端与官方 sim 端同语义（train=submit 一致性保持），训练中的 raw push move 学到的正是在 vx=0 + wz=clamp(2·ob) 命令下的身体行为。

## 代码链路（逐行引用）

1. 编译产物（`home/runs/sumo-r1-smoke/program.plain.json`，与源程序同源、仅剥离 move 字段）：
   - push：`params {vx:0.19, head_pitch:0.5}`、`feed {"wz": "clamp(2*ob,-0.6,0.6)"}`——**vx 不在 feed 里，只是 stock walk 的 skill 参数**。
   - home：feed 含 `vx: choose(abs(cb)<0.8, 0.19, choose(abs(cb)>2.2, -0.16, 0))` 与 wz；face：feed `vx:0` + wz。
2. 运行时 `duck_rl/program.py` `Actor.feed()`（L427-442）：
   ```python
   base = None if self.move is None else self.move.command
   if base is None and self.skill == "walk" and values:      # stock walk 路径
       f = ... [self.params.get("vx", 0.0), ...]
       ... lo, hi = self.rt.walk_ranges[i]; f[i] = clamp(v, lo, hi)
   ...
   self.fed[:] = base                                        # raw move 路径
   for i, v in values:
       self.fed[i] = v                                       # 只有 feed 列出的槽被覆写
   ```
   - **stock walk 路径才读 params 并 clamp 到 walk_ranges；raw move 路径的基块 = move.command（导出为全零），再按 feed 覆写**。
3. walk_ranges 来源：`program.py` L115：`{"vx": {"min": -0.16, "max": 0.19}, ...}`——0.19 上限只在 stock 路径生效（与 CLI probe 帮助文本一致）。
4. 训练端同构：`duck_rl/env.py` NodePolicy L393-412 "the raw host's block (raw_command[node id] ...) else the walk-stand controller of its skill and params"，program tick 时同样由 feed 覆写槽位；train.py L876-877 明示 "as the sim does"。

## 各节点有效命令（R1 训练/提交一致口径）

| 节点 | 有效命令块（raw） |
|---|---|
| home | vx∈{0.19,−0.16,0}（feed 表达式字面量），wz=clamp(2.5·cb±) |
| face | vx=0（feed），wz=clamp(3·ob) 或 0.6 |
| **push** | **vx=0（params.vx 不继承，R3 运行时实测确认），wz=clamp(2·ob)** |
| find | vx=0（feed "0"），wz=choose(ob<0,−0.6,0.6)——**R3b 更正：find 有 feed，R3 trace 文档"find 全零"为文档错误**（三个编译阶段源/plain/export 的 find 定义一致，见 runtime_trace.json 与 program_correspondence.json） |
| open | vx=0.7（库 move 自带 command） |
| settle | 全零（stand） |

## 运行时实测（R3b 新增，evidence/runtime_trace.json）

`scripts/trace_runtime.py` 以 SMOKE-01 导出为 learner（只读推理，无梯度、seeds 0-1 practice）、stand 为对手，
逐 tick 记录（21s×2 局）：**push 连续 150 tick 的 effective_command vx 恒为 0.0、wz 随 feed 变化
（0.4553→−0.042）；home/settle/find/open 各行命令与上表一致**。运行时与静态代码结论吻合。

## 含义（诚实登记）

- R1 的 push 教学信号 = "wz 调制下、无前进指令"的身体行为——低姿态/发力只能由策略输出端自己长出来（这正是 H-E 要验证的自由度），**不是**"更快推挤指令"。
- 若未来想把 push.vx 显式进命令，那是**程序改动**（加 feed 项），本轮程序冻结，不做；登记为 R5 后备案。
- walk-stand CTRL 的 push 行为不变（params.vx=0.19 生效）——**两臂 push 阶段的命令语义不同属实验内在差异**（host 定义的一部分），已在此登记，不作为隐藏混淆。
