# K46 Steps v4：榜首对角步态 + 子步接触取证与失速起因

2026-12-04。在 [K45](K45-steps-v8-confirm-and-diagnosis.md) 的失效轨迹诊断基础上，用子步接触取证 + 榜首轨迹解码定位失速起因。全程固定 `programs/steps_hp090.json`，DuckBench CLI 0.3.87。

## 已知事实（来自 K45 与官方榜）

-  incumbent：us/topprism `x7e9ktpbcgk2` = **4.6673784800 s**，第 2，21/24。榜首 quacker-yyc `mzar8j9k9rhk` = **4.1057527005 s**。差距 ~0.56 s。
-  我们最快有资格 checkpoint `ckpt-100507648`（`mv_2a5b30499382`）：8–39 最快半数 4.694 s、31/32 完赛；72–99 4.741 s、26/28。
-  Steps v4 规则：躯干以任何姿态越过 x=3.99 m 止线计时，结果 = 首次越线时刻（30 s 若永不）；按隐藏 24 最快半数排名。17 级台阶、每级 2.5 cm、三段带平台。
-  奖励 `configs/steps/aggressive1.0_hp090.py`：`progress=7.0` 用 `vx = (disp[:,0]-prev_disp[:,0])/0.02` = **世界坐标系 x 速度（沿车道方向）**；`lateral=0.1`（奖励 y≈0）、`heading=0.1`（奖励 hdg≈0）。`vx_max=1.2`、`v_ref=0.19`、`x_ref_max=4.09`。从 v7 ckpt-72007680 热启动。

## 榜首轨迹解码：对角侧滑步态

官方 `steps.record.traj`（`DUCKTRJ1`，1501 帧，50 Hz）解码为 `t,x,y,z,yaw`。关键发现：

-  榜首沿 **对角/侧滑步态** 攀爬：偏航 **hdg≈56°**，但运动方向 **≈5°**（y 从 0 到 0.34）。即身体朝 56°、实际前进方向近 +x，同时向 +y 漂移（ crab/sideslip gait ）。
-  越过 step-7  riser 时维持 **vx≈0.9–1.1**，不失速。在 x=3.99 止线约 t≈4.1 s 越过。
-  越过止线后记录继续（跑到 x=10 再返回）——与计时无关，忽略。

**结论：对角步态是绕过 step-7 riser 失速的参考解。** 我们的策略卡在"直线攀爬"局部最优。

## 子步接触取证

探针 `duck-rl/home/runs/steps_train_v8/pstack/diagnosis-substeps/steps-contact-probe.mjs`（覆盖 `World.prototype.tick`，每物理子步记录接触）+ `steps-contact-analysis.py`。与官方评测 parity 已验证。

**两种不同的失速模式**（按子步接触序列区分，非整段重放）：

| 种子 | 结果 | 失速点 x (m) | 触发事件 | 接触力 | 偏航 |
|---|---|---:|---|---:|---:|
| 20（提交 DNF） | 失速 | 1.83 | `left_foot_collision` 踩 step_7 顶面后 | Fx=−35 N | 偏航漂到 +40° |
| 32（最快 DNF） | 失速 | 1.50 | 偏航已 −45° 撞 step_7 riser | Fx=−56 N | −45° |
| 14（v7） | 失速 | 2.73 | step_10/11/12 顶面 | — | — |

**解读**：
-  种子 20：脚踩到 step_7 顶面（硬冲击 Fx=−35 N）后偏航向 +40° 漂移 → 失去净推进。
-  种子 32：偏航已 −45°（严重左偏）→ 脚撞 riser 侧面（Fx=−56 N，更大）→ 更快失速。
-  两者共同点：**在较高前进速度下撞台阶边缘**，且偏航失控。榜首在同样位置维持 vx≈1.0 且不失速，证明存在非失速路径。

## 奖励与最优步态的张力（待检验假设）

-  `progress` 项奖励世界坐标系 vx（沿 +x），**优化直线攀爬**。
-  榜首的对角步态被 `lateral`（0.1，奖励 y≈0 → 榜首≈0.0005）和 `heading`（0.1，奖励 hdg≈0 → 榜首 hdg 56° 得≈0.00003）**轻微惩罚**。
-  但 `progress=7.0` 比惩罚项大 ~70 倍，所以 PPO **理论上**应想要对角步态（维持 vx、不失速），却卡在直线局部最优。
-  **假设**：策略需要帮助逃离直线攀爬局部最优，转向对角步态。

## 已知缺陷：contact-ablation 探针 bug

`STEPS_MODE=contact-off` 在时间窗口内禁用 `m.geom_contype[gid]`/`m.geom_conaffinity[gid]` 使**所有**种子 DNF（包括基线能完赛的）。每子步开关可能全局破坏接触状态或无效。
**不要从当前 contact-off 输出下结论**（seed-20/32/14-contact-off.jsonl 全是 30 s/DNF 产物）。替代机制待试：`mj_setFilter`、窗口化 `d.ncon=0`、`geom_pair` 禁用。

## 下一步（待 GPT 确认，GPT relay 当前不可用）

1.  确认根因：失速是 (a) 控制策略以不良偏航/速度接近，(b) 扭矩饱和/伺服限制，还是 (c) 几何不可避免？子步数据显示鸭子高速撞边缘——问题是策略能否以更低速度或更好偏航避免（榜首证明存在不失速路径）。
2.  最高价值改动（根因确认后执行，遵循 pstack 单变量单测量）：奖励/heading 偏置鼓励对角步态，或从 ckpt-100507648 续训更长时间。**不要提交任何把 8–39 完赛数降到 31 以下的改动。**

## 工具备忘

-  轨迹解码（本会话，header magic 8 字节 `DUCKTRJ1`）：`assert d[:8]==b'DUCKTRJ1'`，`nq=struct.unpack_from("<h",d,8)[0]`，`nframes=struct.unpack_from("<i",d,12)[0]`，数据在 offset 16，每帧 24 float32 = qpos(21)+root-free-qvel(3)。
-  探针环境变量：`STEPS_DIST, STEPS_TRACE, STEPS_MODE (observe/yaw/ankle/contact-off), STEPS_GEOM, STEPS_START/STEPS_END, STEPS_GAIN, STEPS_MAX, STEPS_JOINT`。
-  足碰撞 geom：`left_foot_collision`、`right_foot_collision`（mesh，class=collision，condim=3，friction=1.0 0.005 0.0001，priority=1）。台阶 geom：`step_1`–`step_17`（box，group=1）。
-  MuJoCo 数组：`data.xpos` shape `(nbody,3)`、`data.xmat` shape `(nbody,9)`；躯干位置 `data.xpos[TRUNK]`、旋转 `data.xmat[TRUNK]`。`data.xpos[TRUNK*3]` 是错的。
