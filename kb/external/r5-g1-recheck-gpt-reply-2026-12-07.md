# GPT 复审裁决原文 — Wheel C1 R5 G1 recheck (copy-2 answered)

- Source: ChatGPT relay tab gptwheel2, conv 6b163f9f-79c0-83e9-9759-bf829cded69e
- Extraction: DOM body.innerText slice [11065,13037], captured 2026-12-07
- Method note: tables flattened by innerText; 'δ 集合 0.15 rad' cell is a flattening artifact — ruling-1 explicit set δ∈{0.02,0.05,0.1,0.15} governs (recheck forbids new amplitudes/retuning)
- Context: duplicate-send copy 2 received THIS reply; it UPHELDS ruling-1 verbatim verdict (see r5-g1-gpt-ruling-2026-12-07.md)

---

Wheel C1 · R5 G1 复审裁决
G1 PARTIAL PASS · G2 HOLD

维持上一轮裁决，不因重复送审改变判定。

问题

	

正式裁决

	

理由




Q1：局部一致性成立？

	

NO

	

四个变量的幅值归一化斜率均明显变化，当前扰动范围内不支持统一线性近似




Q2：窗口截断使测量无效？

	

NO，但完整动态解释不足

	

[164,193] 的配对响应有效；尾部尚未衰减，不能视为完整脉冲响应




Q3：G2 选哪条？

	

(c)

	

只批准一次预注册的延长窗口复核，暂不执行逐维辨识

一、已确认证据

ID0、ID1、A2.1、A2.2 均 PASS。δ=0 sham 与参考重放字节一致；扰动前状态一致；step 162 注入、step 163 出现响应，因果时序清楚。

ID3 的 MEASURABLE 成立，但不等于 LOCALLY_CONSISTENT。

当前斜率最大/最小之比为：

变量

	

斜率倍差

	

裁决




prop_omega

	

4.6×

	

FAIL




rim_angle_deg

	

3.4×

	

FAIL




vx

	

4.7×

	

FAIL




yaw

	

11×

	

FAIL

需要保留一个科学边界：这些数据支持明显的幅值依赖，但单次确定性脉冲实验并不是严格的标准 BLA 估计。奇偶响应分解能够揭示不对称性，但不足以直接确定其来自哪一种非线性机制。

二、冻结 G1E：唯一允许的方法修订

项目

	

冻结值




注入 step

	

162




δ 集合

	

0.15 rad




扰动 mask

	

原 M*，不改变




原窗口

	

[164,193]，保留




扩展窗口

	

[164,223]，60 steps




执行范围

	

原 8 个正负扰动 + sham/reference




参数重新调优

	

禁止




新增扰动幅度

	

禁止




再次延长窗口

	

禁止

本次新增三项分析：

归一化响应曲线：
𝑔
𝛿
(
𝑡
)
=
[
𝑦
+
𝛿
(
𝑡
)
−
𝑦
−
𝛿
(
𝑡
)
]
/
(
2
𝛿
)
g
δ
	​

(t)=[y
+δ
	​

(t)−y
−δ
	​

(t)]/(2δ)，比较不同幅值的完整时间响应，而非只比较 L2 范数。

奇偶分量比：
𝜌
=
∥
𝑑
e
v
e
n
∥
2
/
∥
𝑑
o
d
d
∥
2
ρ=∥d
even
	​

∥
2
	​

/∥d
odd
	​

∥
2
	​

，检查非对称与非线性迹象。

尾部能量与恢复趋势：检查新增 steps 194–223 的响应能量、结束时响应是否仍在增长，以及 policy 输出是否出现补偿。

所有提前跌倒或终止的轨迹必须保留为失败或不可完整评估，不能从结果中静默删除。

三、G1E 后的决策规则

若仍明显非比例、响应形状不一致

G2 = NOT_TRIGGERED。结束当前线性辨识路线，报告非线性或相位依赖的闭环响应。

若最小幅度附近出现局部一致性

标记 LOCAL_LINEAR_REGION_CANDIDATE，仅允许提交限定幅度的 G2 设计，不自动放行逐维实验。

若延长后发生跌倒或响应持续发散

标记 UNSTABLE_RESPONSE / INCONCLUSIVE，不得基于成功轨迹子集宣布通过。

还需强调：六个关节共同施加同号扰动，最多只能识别这一共同扰动方向的闭环响应，不能由此得到六维独立控制增益。

四、最终签核

项目

	

状态




G1 可靠注入与可测量性

	

PASS




G1 局部线性一致性

	

FAIL（当前范围）




G1E 单次窗口扩展

	

APPROVED




G2 逐维辨识

	

HOLD




G3 / F1 控制器设计

	

BLOCKED




F2 / F4 / reference pretrain / PPO 长训

	

BLOCKED




竞赛门槛 0.084 s / seeds 8–39

	

UNCHANGED

最终裁决：R5-G1 = MEASURABLE_BUT_NOT_LOCALLY_CONSISTENT；R5-G1E = APPROVED_FOR_ONE_EXTENSION。

下一次送审只需提交 G1E 的完整响应曲线、归一化斜率、奇偶分量比、尾部恢复情况和所有运行的终止状态。此前的 G1 证据不需要重新证明。

