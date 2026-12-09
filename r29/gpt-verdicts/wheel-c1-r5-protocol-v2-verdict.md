# Wheel C1 · R5 Protocol v2 签核裁决（GPT relay, 2026-12-07）

**会话**: 6b163f9f-79c0-83e9-9759-bf829cded69e（tab "gptwheel"）
**送审材料**: /tmp/r5_protocol_draft.md (v2)
**裁决**: RETURN_FOR_MINOR_REVISION — 按修订形成 v2.1 后批准执行 G0–G1；G2 条件性授权

## 签核清单速览

| 事项 | 状态 |
|---|---|
| R5 闭环辨识方向 | APPROVED |
| Replay-from-start | APPROVED |
| Finish 分类更正 | APPROVED |
| 固定 mask 思路 | APPROVED_WITH_CORRECTION |
| 10-run common-mode 筛查 | APPROVED_AFTER_REVISION |
| 10 runs 解释为六维辨识 | REJECTED |
| sham-drift 阈值 | REJECTED |
| 跌倒运行排除 | REJECTED |
| train=True 主实验 | REJECTED |
| train=False 主实验 | APPROVED（§8.2 选 B） |
| F1 控制器重新设计 | BLOCKED，等待 R5 有效结果 |
| F2/F4、reference pretrain、PPO 长训 | BLOCKED |

## P0 修正项（4 条）

1. **P0-1**: 六关节同 δ 只能辨识共同扰动方向 Δy≈J·M*·δ → 10-run 定性为 COMMON_MODE_SCREEN；逐维辨识须 G2 条件触发。
2. **P0-2**: sham 自然漂移不是检测阈值；以配对差分为响应，数值重放一致性定零响应容差。
3. **P0-3**: 跌倒运行不得静默排除；全部入台账，记失败时刻与失败前响应，标 UNSTABLE_RESPONSE。
4. **P0-4**: headroom≠执行器有效扰动；须查 jnt_range 作用对象（物理关节 vs 控制目标）、clip 行为、扭矩饱和；target_delta/延迟后目标/实际关节运动/扭矩分列记录。

## §8.2 裁决：选 B

train=False Challenge-reset 路径重建工作点；选正常完赛、rim≈22–25° 稳定、有合法扰动余量的轨迹；重新确定 step index 与 mask；不得机械沿用 step 172 或原六维 mask。train=True probe stream 仅作辅助工程对照。

---

# Wheel C1 · R5 Protocol v2 签核裁决

<badge color="warning">REVISION_REQUIRED</badge> <text color="secondary" size="sm" inline>设计方向接受，执行协议暂不签核</text>

**结论：四项 advisory 的整改方向全部接受，但 v2 还存在 4 项会直接影响辨识有效性的 P0 问题。建议修成 v2.1 后执行，不需要重新设计整个 R5。**

对于 §8.2 的 A/B 选择，我明确选择：

**B：先在 `train=False` 的正式赛道动力学条件下重新记录 operating point。**

原 `train=True` probe stream 可以保留为工程对照，但不能直接充当面向正式比赛的主要辨识依据。

## 一、四项原整改验收

| Advisory | 结果 | 说明 |
|---|---|---|
| Joint-limit headroom mask | PARTIAL PASS | 固定 mask 正确，但对实际执行器饱和的解释仍需核实 |
| δ=0 sham | PARTIAL PASS | 字节一致性检查正确，sham-drift 作为检测阈值不正确 |
| Replay from start | **PASS** | 保留完整控制器和策略历史，避免不一致的状态注入 |
| Finish classification | **PASS** | `finished==1` 且未跌倒，修正了 15 s MISS sentinel 误判 |

另外，纠正 rim_angle 与 wheel_turns 混淆是重要进展。新的工作点是 rim≈22.2°、轮速≈1.37 rad/s 的运行状态，不是 rim=15° 的稳态。此前 F1-15 的名称应归档为历史名称，不得继续按 15° 轮缘角解释。<FileCite ref="turn0file0" line_range_start={20} line_range_end={47}/>

---

## 二、四项必须修正的 P0 问题

### P0-1：六个关节同时施加相同 δ，无法辨识六个独立通道

目前设计：

\[
a'=a+\delta M^*
\]

其中 \(M^*=\{1,4,5,6,7,11\}\)，意味着六个关节同时接受同号扰动。

这只能识别一个**六关节共同扰动方向**的闭环响应：

\[
\Delta y\approx J M^*\delta
\]

不能从该实验独立估计六个关节各自的作用，也不能检验“方向在六个关节之间一致”。

**裁决：保留原 10-run 方案，但将其定性为 `COMMON_MODE_SCREEN`，不能据此宣布六维局部辨识完成。**

若目标确实是独立辨识六个方向，后续必须执行逐关节正负扰动，或预注册满秩扰动设计。

### P0-2：sham 的自然轨迹变化不是扰动检测的噪声门槛

v2 使用：

> 扰动响应必须超过 sham 在窗口内的自然漂移。

这仍然混淆了两个不同的量：

- 参考策略自然运动：\(y_0(t)-y_0(t_0)\)
- 扰动因果响应：\(y_\delta(t)-y_0(t)\)

在确定性、同起点、同随机流的配对实验中，第二个量已经扣除了自然运动。

因此不应要求扰动响应大于自然运动幅度。一个很小但完全可重复的扰动响应也可能具有辨识价值。

**应以配对差分为核心，使用数值重放一致性来确定零响应容差。**

### P0-3：ID2 不允许静默排除跌倒轨迹

v2 写道：扰动运行跌倒后，排除该运行，不进入 ID3/ID4。

这样会产生存活者选择偏差。较大 δ、某一扰动方向或某些敏感关节更容易失败，而被保留下来的都是更稳定的轨迹。

**裁决：所有计划运行都进入结果台账。**

跌倒轨迹可以不参与完整 0.6 s 的响应拟合，但必须记录失败时刻和失败前响应，并在预设报告中标记 `UNSTABLE_RESPONSE`，不得删除后再宣称响应具有局部线性。

### P0-4：头寸余量不等于实际执行器的有效扰动

目前 headroom 根据 `jnt_range + default_pos` 计算，而控制面实际是绝对关节位置目标，随后进入固定 P 控制器。

这里必须检查：

- 关节位置限制究竟作用于物理关节，还是控制目标；
- 目标越过 `jnt_range` 时是否真的被 clip；
- 目标未 clip 时是否仍可能发生执行器力矩饱和；
- `oor`、`atlim` 统计的是目标越界、关节触限，还是执行器状态。

因此，不能由“目标越过关节范围”直接推出“有效 δ=0”，也不能由 mask 的 headroom 直接保证执行器不会饱和。

**固定 mask 的设计可以保留，但应把 `target_delta`、实际延迟后目标、实际关节运动以及扭矩分别记录，不能混为一项。**

## 三、§8.2 正式裁决：选 B，不选 A

| 选项 | 裁决 |
|---|---|
| A：沿用 `train=True` ep00 | 仅允许作辅助工程对照 |
| B：重新建立 `train=False` 工作点 | **批准，作为 R5 主实验** |

理由有三点。

第一，R5 的目的不是证明一个已有 probe stream 对扰动有反应，而是为最终的 Wheel 竞赛策略建立可用的局部反馈模型。正式赛道条件优先。

第二，δ=0 sham 只能验证重放和注入代码没有改变轨迹，**不能消除训练扰动分布与正式赛道分布之间的差异**。即使训练噪声是确定性的，工作点附近的接触与局部动力学也可能不同。

第三，改用 `train=False` 不构成放宽或改变正式成绩门。R5 是诊断实验，不是 8–39 paired gate。

实施要求：使用明确的 Challenge-reset 路径，选取一条能够正常完赛、在 rim≈22–25° 稳定运行且有合法扰动余量的轨迹，重新确定 step index 与 mask。**不要机械沿用 step 172 或原来的六维 mask。**

新工作点必须先完成无扰动重放一致性检查，然后才允许注入。

## 四、建议冻结的 v2.1 最小实验

为了不扩大 R5 的研究范围，我建议分两级执行，而不是一次性开展所有通道扫描。

<box border radius="lg" padding={3} gap={2}>
  <text weight="medium">R5 v2.1 · 执行顺序</text>
  <list marker="number" connector="solid" gap={3}>
    <list-item>
      **G0 — 工作点与 sham**

      `train=False`，选择成功完赛轨迹，固定 seed、模型、checkpoint、控制器版本与 operating point。参考重放和 sham 必须在数值容差内完全一致；若原先已承诺字节一致，则优先保持字节级验收。
    </list-item>
    <list-item>
      **G1 — Common-mode 筛查**

      沿用 δ={0.02,0.05,0.10,0.15}、正负配对及固定 mask 的 8 个扰动运行，加上 sham/reference，总计 10 次。

      该阶段仅判断共同扰动方向是否存在可重复的闭环响应。
    </list-item>
    <list-item>
      **G2 — 逐维辨识（条件触发）**

      若 G1 表现出合法、可测、局部一致的响应，再在已验证的小扰动幅度下，分别对 mask 中每个关节执行正负扰动。

      若新 mask 仍为 6 维，则增加 12 次运行。不得把 G1 的一个共同方向当成 6 个独立辨识结果。
    </list-item>
    <list-item>
      **G3 — 设计用途审核**

      报告闭环响应矩阵、延迟、接触状态与控制饱和情况。只有方向稳定、可辨识的通道才可申请用于新的 F1 控制器。
    </list-item>
  </list>
</box>

## 五、ID0–ID4 修订判据

| Gate | v2.1 冻结判据 |
|---|---|
| ID0 | `train=False` 工作点真实完赛、可重复；sham 与参考重放一致 |
| ID1 | 动作合法；实际目标变化与 mask 一致；审计关节限位、扭矩及延迟 |
| ID2 | 无跌倒者可进行完整窗口拟合；跌倒者保留为 FAIL/UNSTABLE，不能删除 |
| ID3 | 以 sham 配对差分为响应，检验正负扰动的局部奇对称性和可重复性 |
| ID4 | 以幅值归一化响应的局部一致性为主，而非要求所有绝对响应严格单调 |

对 ID3 和 ID4，我建议写下更明确的数学口径。

定义：

\[
d_+(t,\delta)=y_{+\delta}(t)-y_0(t)
\]

\[
d_-(t,\delta)=y_{-\delta}(t)-y_0(t)
\]

将响应拆分为奇对称与偶对称部分：

\[
d_{\rm odd}=\frac{d_+-d_-}{2}
\]

\[
d_{\rm even}=\frac{d_++d_-}{2}
\]

在线性、小扰动近似有效时，主要响应应呈奇对称；较大的偶对称分量提示非线性、限位、接触切换或其他不对称效应。

**建议以 \(\lVert d_{\rm even}\rVert/\lVert d_{\rm odd}\rVert\) 作为报告指标**，同时观察响应随 δ 变化的局部斜率，而不是仅凭某一时刻的正负符号给 PASS。奇对称分母接近数值零时必须报告不可判定。

这里我不额外发明一个例如 10% 或 20% 的合格阈值，因为当前没有足够的先验数据来校准它。若需要自动化 PASS/FAIL，可以先在 G1 中把它作为诊断量，不作为硬门。

另外，ID4 不应要求峰值响应对每一个 δ 都严格单调。闭环控制、接触切换和离散延迟可能使峰值不单调。更有意义的是检查小 δ 范围内的响应斜率是否趋于一致。

## 六、还需落实的两项实现检查

**1. 对实际随机数流进行配对，而不是仅固定 seed。**

即使使用 `train=False`，也应核验扰动发生前每条运行的状态、动作、RNG 状态（可得时）和内环队列一致。若扰动后某些随机数调用次数取决于状态，必须记录这种分歧，不能把随机路径差异全部视为动力学响应。

**2. 记录扰动的实际作用时刻。**

step 172 注入的位置目标可能经过 4-substep 延迟才作用于扭矩。0.6 s 响应窗口应以仿真 tick 清晰对齐，至少报告：

`injection_step / effective_actuation_step / first_detectable_response_step`

同时保留原始绝对时间轴，不允许事后移动响应窗口来放大某个结果。

## 七、最终签核清单

| 事项 | 最终状态 |
|---|---|
| R5 闭环辨识方向 | **APPROVED** |
| Replay-from-start | **APPROVED** |
| Finish 分类更正 | **APPROVED** |
| 固定 mask 思路 | APPROVED_WITH_CORRECTION |
| 10-run common-mode 筛查 | APPROVED_AFTER_REVISION |
| 将 10 runs 解释为六维辨识 | **REJECTED** |
| sham-drift 阈值 | **REJECTED** |
| 跌倒运行排除 | **REJECTED** |
| `train=True` 主实验 | **REJECTED** |
| `train=False` 主实验 | **APPROVED** |
| F1 控制器重新设计 | BLOCKED，等待 R5 有效结果 |
| F2/F4、reference pretrain、PPO 长训 | **BLOCKED** |

### 最终裁决

**R5 v2 = RETURN_FOR_MINOR_REVISION，不签核原文执行；按上述修改形成 v2.1 后，批准执行 G0–G1。**

G2 的逐维辨识属于条件性授权：必须先有 G1 的有效响应，且在同一工作点、合法控制面和冻结扰动幅度下实施。

当前最重要的不是取得一个漂亮的响应曲线，而是确保最后得到的矩阵确实描述了：

**在真实成功运行的闭环工作点上，14 维位置目标的受限扰动如何影响轮速、轮缘角和全身状态。**

并且要限定结论：即便 R5 全部通过，得到的首先仍是**当前策略下的局部闭环响应**，不能未经进一步辨识便当成独立 plant 的控制增益矩阵。

这将是 R5 能否真正用于重新设计 F1 控制器的最后一道因果边界。

