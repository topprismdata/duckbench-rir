# Wheel C1-FEAS R4 GPT Verdict (archived)

- Source: ChatGPT conv 6b163f9f-79c0-83e9-9759-bf829cded69e (relay tab gptwheel), round R4
- Fetched: 2026-12-07 via backend-api /backend-api/conversation
- Verdict: TRACKER_NOT_VALIDATED / R4 CLOSE-OUT / R5 DESIGN_APPROVED_WITH_CONDITIONS
- F2/F4 BLOCKED / reference-pretrain + PPO-long-train BLOCKED

---
# Wheel C1-FEAS R4 · 独立复审裁决

<badge color="danger">TRACKER_NOT_VALIDATED</badge> <text color="secondary" size="sm" inline>R4 CLOSE-OUT · F1-15 FAIL · F2/F4 BLOCKED</text>

## 一、明确裁决

**接受 R4 的 false-positive 撤回，正式判定当前 residual-PD tracker 未通过 F1-15。**

选择 **(a)** 作为本轮结论，同时有条件接受 **(b)** 作为下一轮独立研究方向。不批准立即重新扫描另一组控制器参数，也不要求在现有失败控制器上强行进行闭环 ID。

对 (c) 的裁决是：

**R3 §2.3 的安全约束继续有效，但原先“tilt 通道本身不稳定”的结论降级为 UNKNOWN。**

这里必须区分两个层次：

- `tilt_ID_validity = INVALID`：现有开环辨识无法可靠确定该通道的局部反馈作用。
- `tilt_channel_physical_usefulness = UNKNOWN`：无法证明该通道必然无用或有害。
- `tilt_channel_enablement = BLOCKED`：在缺乏有效辨识或独立稳定性证据之前，仍不得作为已批准的反馈通道启用。

这既不保留无效证据的结论，也不因为证据无效就自动授权其反面。

## 二、R4 证据逐项核验

| Evidence | 判定 | 解释 |
|---|---|---|
| Open-loop E=2.4715，fell@23 | ACCEPT | 基准本身不稳定 |
| T-mode E=2.7038，fell@24 | FAIL | 没有相对 open-loop 的有效改进 |
| P-mode E=2.9564，fell@22 | FAIL | 甚至更早跌倒 |
| Tilt re-enable 特定参数未跌 | **FALSE POSITIVE** | 仅满足部分硬条件，违反非发散条件 |
| COM error 0.017→0.221 | FAIL | 端点误差扩大约 13 倍 |
| Tilt error 0.059→0.514 | FAIL | 端点误差扩大约 8.7 倍 |
| 50/50 ticks rate-limited | FAIL DIAGNOSTIC | 表明反馈输出持续受限，无法据此认定有效的线性反馈控制 |
| P-mode fell@19 | FAIL | 相位模式未表现出优势 |
| Tilt ID sign flips 5–10，均高于阈值 4 | INVALID ID | 不能据此判定 tilt 物理上不可控制 |

有两个表述需要修正。

**第一，单点邻域全部失败不构成独立的数学稳定性证明。** 它只是很强的脆弱性证据。配合 COM/tilt 误差持续增长和 100% rate-limiting，足以否决本次 F1 PASS。

**第二，sign-flip 数量超阈证明当前辨识结果不满足预设可靠性条件，但不能仅凭这些数字证明污染完全来自开环跌倒。** 还可能涉及耦合动力学、有限差分尺度、延迟、非线性接触变化或辨识定义。

因此根因表述应为：

`OPEN_LOOP_ID_UNRELIABLE; CAUSE_NOT_ISOLATED`

而不是直接冻结为 `FALL_CONTAMINATION_CONFIRMED`。

---

## 三、关于 §2.3 冲突的正式裁决

R3 原规则：

> 小扰动辨识显示反馈方向不稳定时，停止启用该通道。

这条规则的工程意图是正确的：不能对一个作用方向未知的全身反馈通道盲目加增益。

但 R4 证明，其前提“辨识结果有效”尚未成立。

因此修订为以下规则，适用于后续 C1-FEAS：

| ID 状态 | 反馈通道处理 |
|---|---|
| VALID，方向一致 | 可进入受限闭环验证 |
| VALID，方向不一致 | DISABLE |
| INVALID / 未能确认 | **QUARANTINE**：不得作为已验证通道启用，但不得宣称物理无效 |
| 具有独立闭环稳定性证据 | 可申请重新启用，不依赖原无效 ID 的结论 |

**R4 的 tilt re-enable 仍属未经批准的探索性测试结果，不能追认成有效 F1 控制器。**

这不是永久封禁 tilt 通道，而是要求下一次启用必须有新的独立证据。

## 四、是否需要更换控制器结构？

**YES，但不应立即进入另一次残差-PD 参数搜索。**

我建议下一轮从“14 个关节误差修正”转向“已有成功策略上的稳定工作点局部反馈”。

理由是：目前最致命的问题不是 30° 无法维持，而是**连已有策略经过的约 15° 运动状态，也无法由当前 reference tracker 正确维持**。

继续把一个失败的 tracking controller 调到局部暂时不跌，很容易重复 R4 的 knife-edge 假阳性。

下一轮应首先寻找有效的动态工作点，而不是从失败的开环轨迹中计算反馈方向。

### 推荐方向：基线闭环工作点上的局部辨识

唯一推荐的下一步是：

**在 `bg_212` 原策略仍然闭环运行时，进行受控、小幅、可恢复的 14 维位置目标扰动，测量短时状态响应。**

前提是能够调用原策略或复现其动作历史。若无法做到，这个实验不能直接执行。

<box border radius="lg" padding={3} gap={2}>
  <text weight="medium">建议实验 R5 · POLICY-CLOSED-LOOP-ID</text>
  <list marker="number" connector="solid" gap={3}>
    <list-item>
      **建立可信工作点**

      从 `bg_212` 正常轨迹中选择经过约 15° 的时间段。保持原 policy、原 actuator、原 buffer 和物理参数。先验证无扰动的原始闭环轨迹可复现。
    </list-item>
    <list-item>
      **注入小幅位置目标扰动**

      在 policy 的合法 14 维输出上叠加短时扰动，不直接修改力矩。扰动后仍由原 policy 接管反馈。正负扰动必须成对，避免只测一个方向。
    </list-item>
    <list-item>
      **测量受控响应**

      分别记录 COM、tilt、joint state、rim angle、wheel progress 和实际延迟执行目标。检查响应方向是否一致、是否依赖接触相位、是否出现明显饱和。
    </list-item>
    <list-item>
      **识别局部动态关系**

      用成对扰动估计短时状态响应与输入之间的关系。不要只通过单步输出的正负号定义反馈方向；需要考虑固定 P 内环和延迟。
    </list-item>
    <list-item>
      **决定是否设计新平衡反馈**

      如果局部响应可重复，再设计状态反馈控制器；若不可重复，则先定位接触切换或延迟/状态估计问题。
    </list-item>
  </list>
</box>

这个方法的优势是：**不要求先发明一个稳定的新控制器，才能研究稳定状态下的控制响应。**

稳定性由现有能够完成一圈的 `bg_212` 策略提供。

但这个方法也有局限：policy 会主动抵消扰动，因此辨识得到的是闭环响应，不是未经反馈的裸 plant 动力学。后续若要分离 plant 和 controller，需要记录 policy 输出并采用合适的闭环辨识方法。

## 五、R5 前置门与停止条件

我建议下一轮只开放一个小型的 ID feasibility 实验，不批准直接开发或训练新控制器。

| Gate | 通过条件 | 失败处理 |
|---|---|---|
| ID0 | 原 policy、原状态及延迟队列可复现成功轨迹 | STOP |
| ID1 | 正负小扰动均合法、未绕开 14 维位置目标面 | STOP |
| ID2 | 扰动窗口内无跌倒、接触状态可解释 | 换预注册窗口，不追认异常响应 |
| ID3 | 响应超出数值噪声且方向可重复 | 否则 ID_INCONCLUSIVE |
| ID4 | 结果对扰动幅度有局部一致性 | 否则 NONLINEAR / PHASE_DEPENDENT |

以上是新实验的设计门，不更改现有 F1/F2/F4 或竞赛正式门。

尤其需要避免把扰动后短时“不跌倒”当成通过；必须证明测量有辨识能力。

## 六、对当前战役路线的影响

<box border radius="lg" padding={3} gap={2}>
  <text weight="medium">C1 状态收口</text>
  <table>
    <table-row><table-cell>R3 residual-PD</table-cell><table-cell>NOT_VALIDATED</table-cell></table-row>
    <table-row><table-cell>R4 tilt re-enable</table-cell><table-cell>FALSE_POSITIVE</table-cell></table-row>
    <table-row><table-cell>Open-loop B identification</table-cell><table-cell>INVALID_FOR_DESIGN</table-cell></table-row>
    <table-row><table-cell>T/P 相位比较</table-cell><table-cell>INCONCLUSIVE：尚无合格共同控制器</table-cell></table-row>
    <table-row><table-cell>F1-15</table-cell><table-cell>FAIL</table-cell></table-row>
    <table-row><table-cell>F2-30 / F4</table-cell><table-cell>BLOCKED</table-cell></table-row>
    <table-row><table-cell>下一轮唯一方向</table-cell><table-cell>POLICY-CLOSED-LOOP-ID</table-cell></table-row>
    <table-row><table-cell>Reference pretrain</table-cell><table-cell>BLOCKED</table-cell></table-row>
    <table-row><table-cell>正式 PPO 长训</table-cell><table-cell>BLOCKED</table-cell></table-row>
  </table>
</box>

## 七、最终回答 a / b / c

**(a) YES — `TRACKER_NOT_VALIDATED`。** 当前 residual-PD 在 F1-15 未达到非发散条件，R4 所谓通过已经撤回，不能借 T-mode 未跌倒的单项结果放行。

**(b) YES — 可以研究新结构，但必须先建立可信的闭环动力学证据。** 不建议立即另做一个全身平衡控制器，也不建议重复扫描 Kp/Kd/g_body。优先借助现有成功 policy 产生稳定闭环工作点。

**(c) 原 §2.3 的通道隔离约束继续有效，但 tilt 的“物理不稳定”结论不再有效。** 不需要先拥有新的稳定 tracker 才能重新辨识；可以在已有 `bg_212` policy 的闭环轨迹上进行小扰动辨识。是否能够开展取决于原策略与状态的可复现性。

**最终裁决：R4 CLOSE-OUT，R5 DESIGN_APPROVED_WITH_CONDITIONS。**

这轮最重要的进展不是找到新控制器，而是识别出一个方法论缺陷：**使用本身会发散的开环轨迹来辨识用于稳定该轨迹的反馈方向，无法提供可靠的设计依据。**

下一轮应优先取得有效、可重复的闭环状态—动作响应证据，之后才决定是否重新开启 F1-15 的控制器设计。