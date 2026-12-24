# Egg Run 零训练诊断（2026-12-24）——R1 单变量被 `feed.vx` 静默覆盖；修正 `feed.vx` 后零训练即 29–26/32

**性质**：零训练诊断（未训练、未提交）。**对象**：`submissions/egg-r1vx45`（entry `2pwuitaczs52`，live rating 1229，1–24–2；提交记录 `4a50e264`）。
**结论先行**：R1 设计文档声称「唯一变量是 `RAW_COMMAND go vx 0.3 → 0.45`」，但 `programs/egg-run.json` 的 `go` 节点 `feed.vx = "0.3"` 在 `SkillLayer.feed`（`duck_rl/program.py:459-461`）无条件覆盖 raw host 的 `command`，因此 **observe 到的 `obs[48]` 恒为 0.30**，`RAW_COMMAND vx` 的任何取值都到不了策略。把 `feed.vx` 改成真正传进策略（或删掉 `feed.vx` 让 raw command 生效）后，零训练、不换任何权重，对 `house:hard` 从 **12.5/32（0.391）→ 29/32（0.906）**（seed 池 200-215），fresh 池 0-31 上 `feed.vx=0.38` 达 **58.5/64（0.914）**；带护蛋的动态 feed `clamp(0.60-0.5*egg_off,0.28,0.60)` 在 0-31 上 **60/64（0.938）**、200-215 上 **26/32（0.812）**（原提交 12.5/32）。

## 1. 证据链

### 1.1 零训练 TS eval（官方 seed 池，`tools/eval_ts.py`，未改任何权重，未训练）

| 变体（均为 `submissions/egg-r1vx45` 的副本） | 对手 | 池 | 结果 | 备注 |
|---|---|---|---|---|
| 原提交（`feed.vx="0.3"`, `command.vx=0.45`） | easy/medium/hard | 200-215 | 1.000 / 1.000 / **0.391**（12.5/32） | 输的 19 局全是 rival_finished；slot0 2/16 vs slot1 10/16 |
| `command.vx` 0.30 / 0.50 / 0.55 / 0.60 / 0.65（feed 仍 0.3） | hard | 200-215 | 全部 12.5/32 | **32/32 traj_sha256 逐字节相同**；obs[48] 恒 0.30 → command 未生效 |
| `feed.vx=0.15` | hard | 200-215 | 2/32 | |
| `feed.vx=0.30` | hard | 200-215 | 12.5/32 | 原提交等价 |
| `feed.vx=0.38` | hard | 200-215 | **29/32（0.906）** | 峰 |
| `feed.vx=0.42` | hard | 200-215 | 26/32 | |
| `feed.vx=0.45` | hard | 200-215 | 25/32 | 与 R1 原意图同值 |
| `feed.vx=0.48` | hard | 200-215 | 22/32 | |
| `feed.vx=0.52` | hard | 200-215 | 9/32 | |
| `feed.vx=0.56` | hard | 200-215 | 7/32 | |
| `feed.vx=0.65` | hard | 200-215 | **0/32** | 32/32 cracked |
| 删 `feed.vx`，`command.vx=0.38` | hard | 200-215 | **29/32** | 与 feed.vx=0.38 完全一致 → 根因确认是 feed 覆盖 |
| 删 `feed.vx`，`command.vx=0.45` | hard | 200-215 | 25/32 | 同 feed.vx=0.45 |
| `feed.vx=0.38` | easy/medium/hard | 0-31 | 0.906 / 0.906 / **0.914**（58.5/64） | fresh 池复现 |
| 动态 `clamp(0.60-0.5*egg_off,0.28,0.60)` | hard | 0-31 | **60/64（0.938）** | 护蛋动态 |
| 动态同上 | easy/medium | 0-31 | 0.938 / 0.922 | |
| 动态同上 | hard | 200-215 | **26/32（0.812）** | |
| 对照：原提交 | hard | 200-215 | 12.5/32（0.391） | 同池对照 |

原始 summary 见 `evals/`（16 个 json，含 per-seed/round 明细与 traj_sha256）。

### 1.2 机制定位（代码 + 运行时探针）

- `duck_rl/program.py:459-461` `SkillLayer.feed()`：`self.fed[:] = base`（base = raw command）后逐槽覆盖 `self.fed[i] = v`，并置 `self.fed_now = True`；`program.py:504`：`c[:] = self.fed if self.fed_now else move.command` → 程序 feed 优先于 raw host command。
- `programs/egg-run.json` `go.feed.vx = "0.3"` 每次 tick 都 feed → `obs[48]` 恒 0.30。
- 运行时探针 `/tmp/egg_cmd_probe.py`：`raw_command go vx` 分别设 0.30/0.45/0.65，`obs[48]` 均值全部 0.300；`program.json` 的 feed 才是实际驱动。
- 训练路径同一份 `programs/egg-run.json`（config `PROGRAM = "programs/egg-run.json"`）→ R1 训练与 CTRL 训练在策略观测上等价（R1 的 `RAW_COMMAND vx 0.45` 同样被覆盖）。CTRL 与 R1 仍因 learner 采样噪声不同而步数/曲线不同，但理论上的单变量不存在。
- 设计文档的错误前提：`configs/egg-run/baseline.py` docstring 与 `r1_vx45.py` docstring 都声称「the go feed … is inert on a raw move (the command block pins it)」——代码相反（feed 覆盖 raw command）。

### 1.3 提交现状（为何 TS 1.000/64 与 ladder 1–24–2 冲突）

- 训练 eval 只打 easy+medium（`EVAL_OPPONENTS=None` 继承 `OPPONENT` 二档）：easy 32/32、medium 32/32 → TS 1.000/64 生效，但这两档根本测不出速度上限。
- 官方 ladder 对手接近 `house:hard`（sprint-raw@1，vx 0.65 且带 `0.65-0.6*egg_off` 护蛋）；对 hard 原提交 12.5/32（0.391），与 ladder 1–24–2 一致。
- 未改权重下，feed.vx 0.38 或动态护蛋 feed 对 hard 已 0.81–0.94 → 差距主因是 command 覆盖 bug 而非训练不足。

## 2. 判定

- **R1 的单变量未执行**：`RAW_COMMAND vx 0.45` 从未到达策略；R1/CTRL 的训练与观察同构。`4a50e264` 的 R1 结论（及提交 `2pwuitaczs52`）应视作 **0.30 档的基准策略**，不能用于检验「速度上限假设」。
- **速度上限假设方向成立（零训练）**：在 feed 真正生效时，vx 0.38–0.45 对 hard 显著优于 0.30（29/32 vs 12.5/32），且动态护蛋 feed 更好（60/64）。vx ≥0.52 蛋碎崩盘（0.65 全 cracked）→ 存在「速度-护蛋」最优区间。
- **无需立即再训**：无权重改动已把 hard 从 0.391 提到 0.91–0.94；训练是否值得需 owner 决定（见 §3）。
- **根因修复点**：`programs/egg-run.json` 的 `go.feed` 是 raw-host 下的错误假设。若要走 raw command 路线，应删 `feed.vx`/去掉 feed 覆盖（`SkillLayer.feed` 对 raw command 的覆盖语义也应在文档/代码层面澄清），或直接把速度设成 `program` feed（含 `egg_off` 动态）。

## 3. 建议（不启动训练，等 owner 决定）

1. **立即可做的零训练提交候选**（仅需 owner 授权 C9 + 新 entry 替换 `2pwuitaczs52`）：
   - 候选 A：`program.json` `go.feed.vx = "clamp(0.60 - 0.5 * egg_off, 0.28, 0.60)"`，权重不变（`submissions/egg-r1vx45` 的内容，仅改 program）。本地 0-31 hard 60/64、200-215 hard 26/32，easy/medium ~0.93。
   - 候选 B：`go.feed.vx = "0.38"`（更简单，无 egg_off 依赖）：0-31 hard 58.5/64、200-215 hard 29/32。
   - 风险：ladder 对手行为可能偏离 house bot；本地 `house:hard` 是可用代理但非官方 ladder；提交即替换 entry，需 owner 明确批准。
2. **若开训练**：先修 config/program 的 feed 语义（避免再次空变量），把 `EVAL_OPPONENTS` 加 `house:hard`（当前 easy+medium 无法分辨好坏），以 feed.vx 0.38/动态 feed 为 warm 起点做单臂，预注册门（fresh 池 hard/easy/medium 三档）后再提交。训练预算 60 min 一臂。
3. **不改动现有 entry**：`2pwuitaczs52` 仍为 0.30 策略；本次零提交。

## 4. 复现命令（在本 worktree `duck-rl/`）

```bash
# 根因：改 command.vx 无影响（32/32 traj 相同）→ 检验 obs[48] 恒 0.30
.venv/bin/python tools/eval_ts.py --submission /tmp/egg-cmd0.65 --challenge egg-run --opponent house:hard --seeds 200-215 --out home/evals/x
# feed.vx 生效后
.venv/bin/python tools/eval_ts.py --submission /tmp/egg-feed0.38 --challenge egg-run --opponent house:hard --seeds 200-215 --out home/evals/y
# 动态护蛋
.venv/bin/python tools/eval_ts.py --submission /tmp/egg-dyn-best --challenge egg-run --opponent house:easy --opponent house:medium --opponent house:hard --seeds 0-31 --out home/evals/z
```

## 5. 局限

- 只用了本地 TS eval；未做官方 ladder 实测（需提交，本次零提交）。
- 未验证 feed.vx 0.38/动态 feed 与「训练」的交互（训练可能会改变最优 feed，甚至 feed 修好后的奖励尺度会影响训练结果）。
- 未完整核账 CTRL 与 R1 训练是否逐 episode 等价（两者 learner 随机性不同，steps 14.19M vs 30.37M）；只确认了「策略输入命令相同」这一关键等价性。
- `house:hard` 是缸内代理，官方 ladder 对手池可能不同（但原提交对 hard 0.391 与 ladder 1–24–2 方向一致）。
