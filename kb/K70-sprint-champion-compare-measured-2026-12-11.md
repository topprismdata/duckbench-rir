# K70 · Sprint 冠军对照：公开 attempt 解码 + 0.1 s 轨迹对账（2026-12-11）

> 目标：不再靠推演，直接读冠军的公开 artifact（attempt JSON + 逐 seed 轨迹），做同 seed 的 0.1 s 级对账。
> 数据：`duckbench.app/api/attempts/<id>`（program/moves/per_seed 全公开）+ R2 签名 URL 的 `seed-N.traj`（DUCKTRJ1 解码）。
> 证据等级：**MEASURED**（冠军与我们同 seed 轨迹逐帧对比）；冠军的方法是**公开 artifact 原文**，不是推断。

## 1. 当前榜（2026-12-11 live）

| # | handle | 结果 | 结构 |
|---|---|---|---|
| 1 | @quacker-yyc | **2.169** | 10 个 **raw** host move，16 节点，`feed` 航向控制 + 时间调度参考步态 + `body_0=0` 进线姿态 |
| 2 | @bonuck | **2.171** | 3 个 **walk-stand** move（launch/drive→t≥1.80/finish），无 raw、无 body pose |
| 3 | @astro-super-duck | 2.222 | EXPLOIT（`trunk_speed` flag） |
| 4 | **us (@topprism)** | 2.270 | 1 个 `walk-stand` move，2 节点（run + recover），`head_pitch=0.6` |

## 2. 冠军 program（@quacker-yyc，原文）

- **16 节点**：push(0.2s)→launch(0.3s)→drive|drive_alt(0.5)→step(0.7)→accel(→1.2)→stride(→speed≥3.0 或 1.3)→extend(→1.5|1.7)→finish(→1.8)→transition/line|line_alt；recover/get_up 兜底。
- **10 个 move，全部 `host:"raw"`**，每个相位一个已训练权重。
- `feed`：`wz = -0.09·clamp(yaw_spill/0.13,-1,1)`（航向反馈）。
- `let`：`gait_yaw`/`gait_side` 用 `choose()` 按 t 切段的**参考步态**（0.75–1.35 s 逐 0.1 s 一个目标值）；`gain_a..d` 是**环境反馈触发的分支条件**（tilt/forward_speed/yaw_rate 的标准化和 ≥0.702 → 走 `_alt` 分支）。
- `line`/`line_alt`：`body_0 = 1 + (-1*1) = 0` —— 进线时把 body pitch 通道压到 0（raw host 才能下发的姿态命令）。
- 结果：**23/24 完成**（seed 15 是 11.4 s 的摔倒；seed 10 DNF），中位 2.179，best-12 = 2.169。

## 3. 0.1 s 轨迹对账（同 seed 8，root x，m）

| t(s) | champ v | ours v | 差 |
|---|---|---|---|
| 0.4 | 1.18 | 1.07 | −0.11 |
| 0.5 | 1.53 | 1.47 | −0.06 |
| 0.7 | 1.92 | 1.91 | −0.01 |
| 0.9 | 2.28 | 2.16 | −0.12 |
| 1.1 | 2.48 | 2.37 | −0.11 |
| 1.3 | 2.51 | 2.46 | −0.05 |
| 1.5 | 2.39 | 2.42 | **+0.03** |
| 1.7 | 2.61 | 2.43 | −0.18 |
| 2.0 | 2.72 | 2.48 | −0.24 |
| 2.2 | **2.87** | 2.49 | −0.38 |

分段 Δx：`0–0.3 s`：**我们更快**（0.120 vs 0.085 m）；`0.3–2.0 s`：每 0.5 s 段差 0.03→0.06 m（逐段累积）；`2.0–2.2 s`：**冠军提速到 2.78 m/s、我们仍 2.46 m/s（+0.065 m，占 78 ms 总差中的 65 ms）**。

过线时间（root x ≥ 4.5）：**champ 2.20 s / ours 2.26 s / bonuck 2.18 s**。

## 4. 三条被推翻/确认的结论

1. **❌"首米是 86% 缺口"（K58 推论）在冠军对照下不成立。** 0.5/1.0/1.5/2.0 m 我们几乎同步（0.56/0.82/1.04/1.26 vs 0.58/0.82/1.04/1.24）；首 0.3 s 我们还更快。
   **真实分布**：~17 ms 在前 1.5 m（每 0.5 s 段 0.03–0.04 m 的稳态速度差），**~65 ms 在 2.0–2.2 s 的进线段**（冠军维持 ~2.78 m/s 到线，我们 2.49）。
2. **❌"必须是 raw host + body pose"不是全部答案。** @bonuck 用**普通 `walk-stand` 三相位**做到 2.171 s，**每 seed 恰好 1 次摔倒**（在过线后，免费），速度曲线与冠军几乎重合（1.0 m @0.82 s、2.0 m @1.24 s）。⇒ 差距主要来自**训练出的稳态步态 + 三相位打包**，不是只有 raw host 才能达到。
3. **✅ 冠军赢在所有 seed，不只是 best-12 截尾幸运**：24 seed 里 22 个 2.15–2.22，中位差 −0.094 s；甚至在**比我们多摔倒的 seed 上也赢**。⇒ seed-specialization 解释（GPT Q5）**不成立**；是逐 seed 的稳态速度优势。

## 5. 对 A1/A3 计划的修正（重要）

- **A3（首米课程）降级**：首米不再是最优杠杆，**进线段（1.8→2.2 s 维持速度）才是 65 ms 所在**。改为 A3′：**进线段的稳态速度维持**（不减速、不在进线前换姿态/换步态）。
- **A1（姿态无关奖励）保留但降为必要非充分**：冠军末段 2.2 s 后减速到 1.0 m/s 是过线后（免费），说明跌倒是被允许的；但我们的 `up32` 门控对**前段**速度也没造成明显损失（0–1.5 m 只慢 0.03–0.04 m/0.5 s）。A1 的收益上界有限，除非配合"维持高速"。
- **新增最高价值族：多相位结构（A2）**——两个冠军都是 3–16 相位、每相位独立训练，并都带 `feed` 航向控制；这是唯一在两个独立冠军身上都出现的结构性差异。**优先于 A1。**

## 6. 复现

- 解码器：`experiments/sprint-champion-compare/decode.py`（DUCKTRJ1：magic 8B + nq u32 + frames u32 + frames×(nq+3) f32；qpos=21，tail=[torso_reach, feet_on_ground, y]；root x = qpos[0]）。
- 轨迹下载：attempt JSON 不内嵌轨迹；在浏览器里打开 attempt 页触发 `<seed>.traj` 签名 URL（5 分钟有效），同 seed 取三方。
- 原始 JSON：`champ_quacker.json`、`champ_bonuck.json`、`ours_dk3.json`、`sprint_board.json`。
