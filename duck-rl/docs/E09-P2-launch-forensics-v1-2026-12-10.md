# E09-P2 起步机制取证 v1 — 冲刺非扭矩受限、非制动受限（2026-12-10）

**状态**: E09-P2（Launch/Reward 机制取证，零训练）探针结果（含 2026-12-10 追加：扭矩旋钮刻画 §3 + 摩擦锥滑移测试 §4）。**探索性/拟议**，非预注册实验。配套合同：`docs/E09-launch-dynamics-stable-operating-point-v1-2026-12-10.md`。

## 问题

GPT Lever 1：起步（首 1m）为何慢？是**推进不足**、**制动抵消**、还是**滑移**？分区账显示起步 atlim~60%（伺服电流限饱和）——这是否意味**扭矩受限**？

## 方法（零训练，read-only replay，sn3 = r38_sprint_sn3 + configs/sprint/sn_chain.py）

1. **vx 曲线探针**：`replay_one` 的逐步 `dmetric`（vx 形状代理），seeds 8/9/10/30，看起步区 0→1m 的 vx 曲线是单调上升（推进受限）还是凹陷（制动/滑移）。
2. **扭矩消融**：`m0_replay` 的 `--scale-cur`（乘固件电流限 P[5]，replay_one 在 reset 后应用），seeds 8-15，scale ∈ {1.0, 1.5, 2.0, 3.0}，看提高扭矩余量是否加快起步。
3. **扭矩旋钮刻画**（advisory）：`span0 = P[1]·P[5]/P[6]`（R·max_cur/vin0）vs `max_pwm = P[4]`，判定电流限旋钮是否被 max_pwm 硬件封顶；并逐步记录 `bam.prev_torque`（delivered τ）。
4. **摩擦锥滑移测试**（advisory）：`tools/e09_slip_probe.py`，逐 sole 接触 `mj_contactForce`，滑移判据 `sqrt(f[1]²+f[2]²) ≈ μ_eff·f[0]`（f[0]=normal，μ_eff=`contact.friction[i,0]`），瞄准 peak/push-off 时刻，seeds 8-15，scale ∈ {1.0, 2.0}。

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

→ 首轮解读：起步非扭矩受限。**（精化见 §3/§4：bulk 非扭矩受限；peak/push-off 受摩擦锥限制，额外扭矩转为滑移。）**

### 3. 扭矩旋钮刻画 —— 0.84 峰值是 max_pwm 硬件上限

- scale 1.0：`span0 = P[1]·P[5]/P[6] = 0.665 < max_pwm = P[4] = 1.0` → 旋钮**未被硬件封顶**，电流限 binding。
- scale ×2/×3：`span0 = 1.33 / 2.0 > max_pwm` → **被 max_pwm 封顶**。
- 扭矩探针（`tools/e09_torque_probe.py`，逐步 `bam.prev_torque`，seeds 8-15，40 步）：mean|τ| 平（~0.315，**bulk 非扭矩受限**），max|τ| 0.64（scale 1）→ 0.84（scale 2/3，**冻结**）。
- → **0.84 峰值 τ 上限 = max_pwm 硬件封顶**，非策略自身需求。提高电流限只能把峰值从 0.64 推到 0.84 硬件顶，再无空间。

### 4. 摩擦锥滑移测试 —— 额外扭矩转为滑移

| scale_cur | peak τ | sole 滑移率 | push-off 锥比（mean / max） |
|---|---|---|---|
| 1.0（电流限 bound） | 0.64 | 11.4% | 0.727 / 1.000 |
| 2.0（max_pwm bound） | 0.84 | **13.3%** | **0.765** / 1.000 |

- 额外扭矩 → **peak/push-off 时刻脚滑更多**（11.4%→13.3%），最大锥比恰好钉在 **1.000**（正好在摩擦锥边界滑动——同时独立确认 f[0]=normal / f[1],f[2]=tangential / μ_eff 约定无误）。
- 结合 §2（额外扭矩不加快起步）：**额外扭矩转为滑移，不是速度。**
- sanity：Σf[0] 平衡鸭子**总质量**（~16 N → ~1.63 kg），非仅 trunk（`base_mass` 0.199 kg 只是被 (0.95,1.05) 随机化缩放的 trunk body）；advisory-2 的 `trunk_mass·g` 行比错了质量。

## 结论

- **bulk 起步**（mean τ 0.315，远低于电流限）：propulsion-limited（无制动可减）、**步态/策略决定**，非扭矩受限。
- **peak/push-off 时刻**：**摩擦锥受限**——扭矩余量变大时脚打滑而非加速（额外扭矩 → 滑移，非速度）。
- **硬件扭矩 lever 已死**：bulk 非扭矩受限；peak 额外扭矩被摩擦锥滑移吸收；0.84 上限是 max_pwm 硬件封顶。「换更大电机/放宽电流限」**被证伪**。
- 起步 lever 必须是**策略/步态/reward**（bulk），或**peak 处提升抓地/降低峰值力需求**（减少滑移）；不是硬件、不是 KL 调优。
- 印证 E09 pivot：起步是策略/步态/reward 问题，不是硬件问题。

## 复现

- 扭矩消融（现有工具）：`uv run python tools/m0_replay.py --submission submissions/r38_sprint_sn3 --config configs/sprint/sn_chain.py --seeds 8-15 --scale-cur {1.0,1.5,2.0,3.0}`，对比各 scale 的 start zone_s / vx。
- 扭矩旋钮刻画：`uv run python tools/e09_torque_probe.py --seeds 8-15 --steps 40 --scales 1.0,2.0,3.0`（逐步 prev_torque + span0/max_pwm）。
- 摩擦锥滑移测试：`uv run python tools/e09_slip_probe.py --seeds 8-15 --steps 40 --scales 1.0,2.0`。
- vx 曲线：`replay_one` 逐步 `dmetric`（探针脚本，可固化为 `tools/e09_launch_curve.py`）。

## 下一步（E09-P2 续）

- **Reward Counterfactual Audit**（GPT Lever 2，零训练，最高价值）：对快慢轨迹逐步重算 reward，检查累计回报排序是否与实际完赛时间排序一致。**核心问题：起步更快/完赛更早/不跌倒的轨迹是否反而获得更低训练回报？** 若是 → 策略学了保守起步 gait，调 KL/硬件都无效，须修 reward。
- 滑移分析已完成（§4）：peak/push-off 摩擦锥饱和已确认，硬件扭矩路线关闭。