# E09-P2 起步机制取证 v1 — 冲刺非扭矩受限、非制动受限（2026-12-10）

**状态**: E09-P2（Launch/Reward 机制取证，零训练）首轮探针结果。**探索性/拟议**，非预注册实验。配套合同：`docs/E09-launch-dynamics-stable-operating-point-v1-2026-12-10.md`。

## 问题

GPT Lever 1：起步（首 1m）为何慢？是**推进不足**、**制动抵消**、还是**滑移**？分区账显示起步 atlim~60%（伺服电流限饱和）——这是否意味**扭矩受限**？

## 方法（零训练，read-only replay，sn3 = r38_sprint_sn3 + configs/sprint/sn_chain.py）

1. **vx 曲线探针**：`replay_one` 的逐步 `dmetric`（vx 形状代理），seeds 8/9/10/30，看起步区 0→1m 的 vx 曲线是单调上升（推进受限）还是凹陷（制动/滑移）。
2. **扭矩消融**：`m0_replay` 的 `--scale-cur`（乘固件电流限 P[5]，replay_one 在 reset 后应用），seeds 8-15，scale ∈ {1.0, 1.5, 2.0, 3.0}，看提高扭矩余量是否加快起步。

## 结果

### 1. vx 曲线（起步区 0→1m）—— 推进受限

`dmetric` 从 0.000 **单调上升**至 ~0.04（vx 0 → ~1.9 m/s，DT=0.02），仅有 ±0.003 的步态周期抖动，**无系统性制动凹陷**。距离增量逐步增大（0.01→0.06 m/step）= 持续加速。

→ **起步是 propulsion-limited（推进受限），不是 braking-limited（制动受限）。** 「减少制动」不是这里的 lever。

### 2. 扭矩消融 —— 非扭矩受限（负结果）

| scale_cur | start_t（到 1m，均值） | vx@1m |
|---|---|---|
| 1.0（as trained） | 0.800 s | 1.908 m/s |
| 1.5 | 0.805 s | 1.826 m/s |
| 2.0 | 0.805 s | 1.830 m/s |
| 3.0 | 0.805 s | 1.830 m/s |

**提高电流限（扭矩余量）1.5–3× 不加快起步，反而略慢（+5ms，vx@1m 下降）。**

→ **起步非扭矩受限。** atlim~60% 反映策略在起步时高扭矩需求（顶到电流限），但**扭矩上限不是 binding constraint**——给更多扭矩余量，起步不变甚至略差（策略在 scale 1.0 训练，不 exploit 更高余量；动力学改变 mildly off-distribution）。

## 结论

- 起步瓶颈 = **策略步态/策略本身**（及可能的 reward 对齐），**非硬件扭矩、非制动**。
- 提高扭矩余量无效 → 「换更大电机/放宽电流限」这类硬件思路**被证伪**。
- 结合分区账（KL0.01/0.03 不改起步动力学，mech/atlim/copper 三策略几乎相同）：起步 lever 必须是**策略/步态/reward**，不是硬件、不是 KL 调优。
- 净前向冲量的「推进 vs 制动」拆分（efc_force 接触力分析）优先级**下调**：既已 propulsion-limited（无制动可减）+ 非扭矩受限，接触力分解的边际价值降低——除非要查**滑移**或**力方向**（扭矩是否有效转向前推进）。

## 复现

- 扭矩消融（现有工具）：`uv run python tools/m0_replay.py --submission submissions/r38_sprint_sn3 --config configs/sprint/sn_chain.py --seeds 8-15 --scale-cur {1.0,1.5,2.0,3.0}`，对比各 scale 的 start zone_s / vx。
- vx 曲线：`replay_one` 逐步 `dmetric`（探针脚本，可固化为 `tools/e09_launch_curve.py`）。

## 下一步（E09-P2 续）

- **Reward Counterfactual Audit**（GPT Lever 2，零训练，最高价值）：对快慢轨迹逐步重算 reward，检查累计回报排序是否与实际完赛时间排序一致。**核心问题：起步更快/完赛更早/不跌倒的轨迹是否反而获得更低训练回报？** 若是 → 策略学了保守起步 gait，调 KL/硬件都无效，须修 reward。
- 可选：efc_force 接触力分析（查滑移/力方向），优先级低于 reward audit。