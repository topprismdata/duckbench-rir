# E1/E2 链设计评审请求 — θ-curriculum 连续链(D' 接线方案)

**对象**: `r37_wheel_theta/DESIGN-E1E2.md` + `kit_diff.patch` + `configs/wheel/theta_chain.py`
**性质**: 新评审请求(E1/E2 发射门)。不是 P0 重审;P0 裁决(APPROVE_WITH_CONDITIONS, v0.2.3-draft → v0.2.4)已归档,本请求审的是发射机制设计。
**目的**: DESIGN §9 发射前置 = E0 验收 PASS + 本设计过审 + dry-run PASS。前两项已完成/进行中,请审本设计并裁决开放问题。

## 1. E0 验收结果(PASS,已落盘 E0-ACCEPTANCE.md)

- run r37_wheel_e0:baseline.py,seed 741,init r17_w741/ckpt.pt(sha256 23a4c104…411c 复验一致),75,235,328 steps,stopped=sigterm(watcher kill,契约预期),sps 18,098,wall 4,303 s,301 ckpt,86 条 TS evals。
- G0 自检:test_theta_chain.py **87/87 PASS**——patch 默认路径逐位不变(baseline config → curriculum=[]/steps=None/ckpt_from_start=False/final_curriculum=True)+ theta 解析逐位一致 + 泄漏防护。
- curve:first 5.355 s → best 5.2525 s @ 68% → last-third 改善 0.05 s(1.0%),无过峰退化。E0 作为对照基线有效。

**⚠️ 观察上报(请裁决,见问题 5)**:select-best(冻结规则 rank_key=[-result])选中 ckpt-51257344:result 5.2525 s,但 **finished 15/16(1 DNF)**、mean 6.0975、worst 15.0。同 run 存在 66256896:result 5.26(仅差 0.0075 s)、**16/16**、mean 5.4525、worst 5.92。DNF 普查:86 evals 中 14 个含 DNF,散布全程(stage 9–81),非晚期集中。冻结契约下 kit 规则应用正确(非验收失败),但 result-最优 vs 稳健的取舍影响 G2 候选质量。

## 2. 设计摘要(全文见材料)

**选型 D' — curriculum 接线 patch(单进程链)**:5 处 patch(learn.py 签名+ckpt 门控;train.py curriculum/final_curriculum/steps/ckpt_from_start 接线)+ 1 个新 config(theta_chain.py)。否决 A(--resume 分段链,~13 次重启)。

- kit 取证:curriculum 非空时周期 ckpt 只在最后阶段(0.9N)后写(learn.py:600-607)→ 边界 ckpt 全缺 → **必须 patch**(ckpt_from_start)。
- 向后兼容:所有新参数默认值 = 现行为;无 config knob 时 getattr 返回默认;E0 及现有 config 逐位同路径(test §7/§8 证)。
- 链日程:E1-a 26° / E1-b 27.5° / E1-c 29° / E1-d 30.5°(各 0.2N,λ=0.9913 固定)→ E2 λ 衰减 0.8–0.9N(K=20 阶梯,λ→0)→ washout 0.9–N(全 theta 权重 0,项保留可观测)。
- 停止:steps 预算 self-stop(75,005,952 步 final ckpt)+ minutes 100 硬 cap;无 watcher。
- θ 惩罚:`−min[((θ*−θ)₊/5°)², 1]`,θ=rim_angle_deg,g≡1;λ 由 CURRICULUM 权重承载(无双重缩放);_stage() 显式全 4 键防泄漏(weights 累积 update)。

**patch 范围声明**:kit_diff.patch 只含 `duck-rl/lab/learn.py` + `duck-rl/train.py`(67 行 diff)。kit repo 当前有其他实验的无关脏状态(未跟踪 configs/steps/*.py 等),均非本实验改动,不在评审范围。

## 3. 评审问题

1. **K=20 λ 阶梯**是否可接受(vs 要求 K=40 或更细)?阶梯粒度 0.05λ/档、端点精确(0.8N 起 λ,0.9N 起 0)、加密成本为零。
2. **1:1 登记口径**:链终局 75,005,952 步 vs E0 watcher kill 75,235,328 步(差 0.31%)——按实测登记 ≤0.35% 是否认可?
3. **事后 state 录制**(§7,G1 逐 step θ/接触/力采集)窗口/seeds 口径:与 λ 标定同款(seed 741 pool,≥32 episodes)是否认可?
4. **dry-run 参数**:CHAIN_STEPS 缩短至 200k + --minutes 2 cap,验 stage 切换/边界 ckpt/stopped_by/export——是否认可?
5. **select-best 稳健性(新,基于 E0 实证)**:冻结规则 rank_key=[-result] 选中了 1 DNF 的脆弱 ckpt,而 16/16 候选仅差 0.0075 s。链的 G2 候选选择是否应加稳健门(如 finished=16/16 优先,或 result 平票时按 mean/worst 决胜)?**这是冻结契约(P0-FREEZE §6.5)修订请求——未获裁决前按原规则执行。**
6. **文档笔误确认**:DESIGN §8.1.4「weights(0.45) theta_26/275/29 必须为 0」有误——frac 0.45 ∈ 阶段 0.4(E1-c),正确语义 theta_29=λ、其余 0;测试已按正确语义实现(§5 泄漏断言)。请确认修正无异议。

## 4. 请求裁决格式

对每个问题给 PASS/AMEND/REJECT + 一句理由;总判决:E1/E2 链设计 **GO / CONDITIONAL / NO-GO**。GO/CONDITIONAL → 执行 dry-run → 发射。

---
