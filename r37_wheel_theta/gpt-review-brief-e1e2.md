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

# 材料 A:DESIGN-E1E2.md(全文)# DESIGN-E1E2 — θ-curriculum 连续链机制设计（E1+E2 单进程链）

状态：**DESIGN（待 GPT 评审；发射 DEFERRED pending E0 acceptance）**
日期：2026-12-08 · 依据：P0-FREEZE.md v0.2.4 §2/§3/§4/§6 · kit 机制取证（file:line 全部锚定）

---

## 0. 决策摘要

**选型：D' — curriculum 接线 patch（单进程链，5 行 patch + 1 个新 config）。**
否决 A（--resume 分段链）：~13 次进程重启、λ 阶梯粒度受重启成本限制、边界精度受 ckpt 粒度限制。
D' 用 kit 原生 curriculum 机制（spec.py weights + learn.py steps 预算），θ* 边界精确到 iter（8192 步），λ 衰减阶梯粒度免费，单进程零重启，log.jsonl 免费记录 stage+weights（G1 观测）。

---

## 1. 冻结语义回顾（P0-FREEZE §2/§3/§6.2，不可变）

```
r_new = r_base − λ · g(t) · min[ ((θ* − θ)₊ / 5°)², 1 ]
```
- θ = `s["rim_angle_deg"]`（鹅 CoM 轮缘角，deg；duck_rl/challenges/wheel.py:21,33 — 已裁决：这就是 θ* 日程的目标角，非轮铰角）。
- g(t) ≡ 1；时间单位 = 环境步。
- λ 协议：**各阶段固定 λ = 0.9913**（E1-a 26° / E1-b 27.5° / E1-c 29° / E1-d 30.5° / E2 30.5°），只在 E2 衰减段衰减。
- 链日程（一条连续链 0→N，N = 75,000,000）：

| 段 | θ* | 区间 | λ |
|----|-----|------|---|
| E1-a | 26° | 0 – 0.2N | 0.9913 |
| E1-b | 27.5° | 0.2N – 0.4N | 0.9913 |
| E1-c | 29° | 0.4N – 0.6N | 0.9913 |
| E1-d | 30.5° | 0.6N – 0.8N | 0.9913 |
| E2 λ 衰减 | 30.5° | 0.8N – 0.9N | 0.9913 → 0 线性 |
| E2 washout | — | 0.9N – N | 0（完全原始 reward） |

- init = r17_w741/ckpt.pt（与 E0 同款）；--seed 741 显式；E0/E2 最终累计步数 1:1。
- 边界 15M/30M/45M/60M/67.5M/75M 全在 250k ckpt 网格；分析取「首个 ≥ 边界的 ckpt」（§6.5）。

---

## 2. kit 机制取证（全部 file:line）

| 事实 | 锚点 | 含义 |
|------|------|------|
| weights(frac)：默认全 term 1.0，stages 累积 update | lab/spec.py:43-49 | 每阶段可独立设定各 theta 项权重；0.0 = 置零 |
| 逐步乘入 `r += weights[name] * v` + terms 累加 | lab/learn.py:64-68 | 权重即 λ；theta 项值仍被记录（washout 可观测） |
| 每 iter 开头 `env.weights = move.weights(cfrac)` | lab/learn.py:519-520 | 阶段切换在 iter（8192 步）粒度生效，rollout 前 |
| `steps` 预算：frac = total/steps，frac≥1.0 → stopped_by="steps"；minutes 为硬 cap | lab/learn.py:509-516, 373 | 链 self-stop，无需 watcher |
| last_start = max(stage starts)；final_from = 0 if final_curriculum or last_start==0 else None | lab/learn.py:423-424 | curriculum 时 final_from 在最后阶段起点被置 |
| **ckpt 门控**：`if final_from is not None and trained >= final_from` 才写周期 ckpt | lab/learn.py:600-607 | curriculum 非空时，最后阶段（0.9N）前**无任何 ckpt** → 边界 ckpt 全缺 → 必须 patch |
| final ckpt 块要求 final_from is not None | lab/learn.py:613 | curriculum 时 final_from 在 0.9N 已置 → 终局 ckpt 正常写，无需改 |
| train.py 硬编码 `curriculum=[]` | train.py:2294 | CLI 无法传 curriculum → 需接线 |
| train.py 硬编码 `final_curriculum=True`、无 `steps=` | train.py:2462-2464 | 需接线 |
| train.py 硬编码 `probe=None` | train.py:2464 | ProbeStop 惰性 → TS_EVAL 不会停训练（E1 段速降无早停风险） |
| --ckpt-every 默认 250,000 | train.py:213 | 边界网格来源；实际间隔 245,760–253,952（batch 8192 overshoot） |
| LEARNER_KNOBS 默认 LR_ANNEAL=None | train.py:346 | 链与 E0 同 knobs（仅 reward/curriculum/budget 不同） |

---

## 3. Patch 设计（5 行；默认行为逐位不变）

### 3.1 lab/learn.py（2 处）

**(a) 签名加参数**（train()，与 ckpt_every_steps 同组）：
```python
          iw_cap=3.0, ckpt_every_steps=0, probe=None, stop_on_probe=False, probe_pool=None, ckpt_from_start=False,
```
docstring 补一句：`ckpt_from_start` = 周期 ckpt 从第一步起写（curriculum 链需要边界 ckpt；默认 False = 现行为「只在最后 curriculum 阶段后写」）。

**(b) 周期 ckpt 门控**（learn.py:603）：
```python
-                if final_from is not None and trained >= final_from:
+                if ckpt_from_start or (final_from is not None and trained >= final_from):
```

### 3.2 train.py（3 处）

**(a) curriculum 接线**（train.py:2294）：
```python
-                    episode_s=episode_s, terminations={}, terms={n: "bonus" for n in names}, curriculum=[],
+                    episode_s=episode_s, terminations={}, terms={n: "bonus" for n in names},
+                    curriculum=getattr(cfg_mod, "CURRICULUM", []),
```

**(b) L.train 调用**（train.py:2462-2464）：
```python
-                          init_from=a.init, init_critic=init_critic, final_curriculum=True, learner=a.learner,
-                          overlap=a.learner == "mlx", ckpt_every_steps=a.ckpt_every, probe=None, log_fn=log_fn,
+                          init_from=a.init, init_critic=init_critic, final_curriculum=not move.curriculum, learner=a.learner,
+                          overlap=a.learner == "mlx", ckpt_every_steps=a.ckpt_every, probe=None, log_fn=log_fn,
+                          steps=getattr(cfg_mod, "CHAIN_STEPS", None), ckpt_from_start=bool(move.curriculum),
```

### 3.3 向后兼容证明（E0 及一切现有 config 不受影响）

| config | CURRICULUM | CHAIN_STEPS | 效果 |
|--------|-----------|-------------|------|
| baseline.py（E0 及现有全部） | 无 → `[]` | 无 → `None` | curriculum=[] → `final_curriculum=not [] = True`（现值）、steps=None（minutes 模式，现行为）、ckpt_from_start=False（现门控）→ **逐位同路径** |
| theta_chain.py（新） | 非空 | 75,000,000 | curriculum 生效、final_curriculum=False、steps 预算、ckpt 全程写 |

- E0 运行中进程已 import 旧代码，磁盘 patch 不影响；即使 E0 崩溃重启，重启路径亦逐位同行为（上表）。
- 所有新参数默认值 = 现行为；无 config knob 时 `getattr` 返回默认。
- patch 记入 `duck-rl/kit_diff.patch`（新建；当前无此文件）。

---

## 4. Config 设计：configs/wheel/theta_chain.py

baseline.py 全拷贝（同 REWARD_PARAMS、同 TS_EVAL、同 ENV/常数），增加：

```python
LAM = 0.9913  # 冻结 λ（P0-FREEZE §3.1；各阶段固定，仅 0.8-0.9N 衰减）

def _theta_pen(s, target_deg):
    """−min[((θ*−θ)₊/5°)², 1]；θ = rim_angle_deg（deg）。g≡1；λ 由 CURRICULUM 权重承载。"""
    d = np.maximum(0.0, target_deg - s["rim_angle_deg"]) / 5.0
    return -np.minimum(d * d, 1.0)

# reward() 返回 dict 增加四项（其余项与 baseline 逐字相同）：
#   "theta_26":  _theta_pen(s, 26.0),
#   "theta_275": _theta_pen(s, 27.5),
#   "theta_29":  _theta_pen(s, 29.0),
#   "theta_305": _theta_pen(s, 30.5),

CHAIN_STEPS = 75_000_000  # N（P0-FREEZE §6.1）

def _stage(w26=0.0, w275=0.0, w29=0.0, w305=0.0):
    """每阶段显式列全四个 theta 权重（weights() 累积 update，缺键会泄漏前档值）。"""
    return {"theta_26": w26, "theta_275": w275, "theta_29": w29, "theta_305": w305}

CURRICULUM = [
    (0.0, _stage(w26=LAM)),    # E1-a 26°
    (0.2, _stage(w275=LAM)),   # E1-b 27.5°
    (0.4, _stage(w29=LAM)),    # E1-c 29°
    (0.6, _stage(w305=LAM)),   # E1-d 30.5°
]
# E2 λ 衰减 0.8-0.9N：K=20 阶梯（每档 375k 步 ≈ 20 s 墙钟 @18.5k/s）
_K = 20
for _i in range(_K):
    CURRICULUM.append((0.8 + 0.005 * _i, _stage(w305=LAM * (1.0 - _i / _K))))  # 1.00,0.95,…,0.05 × λ
CURRICULUM.append((0.9, _stage()))  # E2 washout：全 theta 权重 0 = 完全原始 reward（项保留但置零 → 真 washout，非最后一步移除）
```

### 4.1 设计要点

1. **λ 阶梯 vs 线性**：kit curriculum 本质是阶梯函数（spec.py:43-49）。K=20 → λ 粒度 5%×0.9913 ≈ 0.0496/档，每档 375k 步。与「线性衰减至零」的偏差 ≤ 一档宽度（0.05λ），且端点精确（0.8N 起 = λ，0.9N 起 = 0）。若评审要求更细，K 可加密（每档步数减半，成本为零）；K=20 为默认。
2. **阶段切换精度**：frac = total/steps，切换发生在首个 total ≥ start×N 的 iter → overshoot ≤ 8192 步（≤0.055% of N；相对 15M 边界 ≤0.055%）。log.jsonl 记录精确切换步（stage + weights 每 iter）。
3. **washout 语义**：theta 项在 0.9N-N 全程存在但权重 0（不是最后移除）→ reward 数值 = 原始 reward 逐位相等；terms 累加器仍记录 theta 项值 → G1 washout 观测免费。
4. **λ 单值冻结**：各阶段用 0.9913（非各档独立标定值 2.6123/1.6452/1.1685）——P0-FREEZE §3.1 冻结单值，各档比率 ≤5%（26° 档 1.9%）。
5. **theta 项无 REWARD_PARAMS 权重**：惩罚幅度全由 CURRICULUM 权重承载（权重 = λ），避免双重缩放。
6. **TS_EVAL 不变**（seeds 100-115，every_s=50，select=best，final=True）→ ts_eval.jsonl 带 stage 字段 = G1 训练内观测。

---

## 5. 停止语义与 1:1 登记

| | E0（运行中） | E1/E2 链 |
|---|---|---|
| 预算 | minutes cap 100 + watcher-kill @ 首个 ckpt ≥75M | **steps 预算 self-stop**（frac≥1.0 → stopped_by="steps"）+ minutes 100 硬 cap |
| 终局步数 | ≈75.0–75.3M（watcher kill 于首个 ≥75M ckpt 后） | 9156 iter × 8192 = **75,005,952**（final ckpt at total） |
| watcher | 需要（e0_watcher.sh） | **不需要**（kit 原生停止） |
| 1:1 | 两者均 ≈N；差 ≤0.35%，跑后按实测 steps 登记（summary.json + log.jsonl 末行） | 同左 |

- 慢率兜底：13.2k/s（历史最慢）→ 75M = 94.7 min < 100 cap；率 <12.5k/s → 撞 cap 于 <75M → 诚实报告（与 E0 契约 §6.3 同款）。
- 链若撞 minutes cap（<75M）：final_from 已置（0.9N 起）→ final ckpt + export 仍写（learn.py:613 路径）→ 诚实报告路径，不伪造。

---

## 6. 分析 ckpt 选择（§6.5 冻结，链适用）

- 主机制分析 + E2 保持率 = 首个 ≥ 15M/30M/45M/60M/67.5M/75M 的 ckpt（overshoot ≤ ~8192 步/边界，登记）。
- 开发选择 = TS select=best（预冻结规则）；G2 = 进 S 前冻结唯一候选；select-best 禁 last.pt。
- ckpt_from_start patch 保证 0.2/0.4/0.6/0.8N 边界 ckpt 存在（无 patch 则全缺——这是选 D' 必须 patch 的原因）。

---

## 7. G1 观测映射（§8.3 清单 → 采集机制）

| §8.3 观测项 | 采集机制 | 来源 |
|---|---|---|
| 每 reward 项均值/极值 | log.jsonl `terms`/`term_max`/`term_min`（每 iter，含 4 个 theta 项——washout 期仍记录） | kit 原生 |
| curriculum 权重/stage 轨迹 | log.jsonl `weights`/`stage` | kit 原生（patch 后免费） |
| TS race 结果 per stage | ts_eval.jsonl（含 stage） | kit 原生 |
| episode 级（fall/len/ret） | dare_log.jsonl | kit 原生 |
| vx / yaw rate / fall 率 | log.jsonl `vx`/`abs_yaw_rate`/`falls_per_1k` | kit 原生 |
| 逐步 θ(t)/wheel_omega 分布、接触相位、力/扭矩、action RMS/rate | **事后采集**：对链 ckpt 的 onnx export 跑 eval env 录制 state 序列（rim_angle_deg/rim_speed/wheel_*/action/prev_action 列可用） | 事后脚本（不与训练并发，不违反 §6.3 禁令） |

- ρ_θ 计算（§4.1 G1）：θ̄ 取匹配步数 ckpt 的事后录制窗口（E0 ckpt vs 链 ckpt，同 seeds/同窗口）。
- washout 保留率 ≥70%：链 washout 段（67.5M ckpt）vs E1-d 段（60M ckpt）θ̄ 对比 + E0 匹配步数。

---

## 8. 测试计划

### 8.1 现在可跑（纯函数，非训练，不违反 E0 并发禁令）
1. **weights(frac) 边界断言**：frac ∈ {0, 0.1999, 0.2, 0.3999, 0.4, …, 0.7999, 0.8, 0.805, …, 0.895, 0.9, 1.0} → 每档四权重精确断言（λ=0.9913；阶梯值；washout 全 0）。
2. **reward 项解析断言**：构造 s 向量（rim_angle_deg ∈ {30.5, 32, 29, 27.5, 25.5, 24.9}）→ theta 项值 vs 冻结解析表（−0.0892/−0.3569/−0.9913…，λ 乘入后）；λ=0 等价（权重 0 → 项贡献 0）。
3. **patch 默认路径不变断言**：baseline config → curriculum=[]/steps=None/ckpt_from_start=False/final_curriculum=True（import train 模块级构造路径，或单测 L.train 签名默认）。
4. **curriculum 泄漏断言**：weights(0.45) 的 theta_26/theta_275/theta_29 必须为 0（_stage 显式全键防泄漏）。

### 8.2 E0 完成后（真训练，需发射窗口）
5. **dry-run**：短 CHAIN_STEPS（如 200k）+ --minutes 2 的链 config 变体 → 验：stage 切换出现在 log.jsonl、边界 ckpt 写出（ckpt_from_start）、stopped_by="steps"、export 写出、summary.json 字段。
6. **发射**：契约见 §9。

---

## 9. 发射契约（草案，镜像 §6.3；待 GPT 评审 + E0 验收后冻结）

| 项 | 值 |
|----|-----|
| label | r37_wheel_chain |
| config | configs/wheel/theta_chain.py |
| init | duck-rl/submissions/r17_w741/ckpt.pt（sha256 23a4c104…411c，发射前复验） |
| seed | --seed 741 显式 |
| 预算 | CHAIN_STEPS = 75,000,000（steps self-stop）；--minutes 100 硬 cap |
| 其他 | --detach；--ckpt-every 默认 250k；TS_EVAL 同 baseline；无 watcher |
| 前置 | E0 验收 PASS（G0 自检 + ckpt/TS 读数正常）+ 本设计过审 + dry-run PASS |
| 纪律 | --init weights-only；发射前验 init sha256；训练退出前不并发 eval；select-best 禁 last.pt |

---

## 10. 风险登记

| 风险 | 缓解 |
|------|------|
| patch bug 污染链 | 默认路径逐位不变（§3.3）+ 单测（§8.1）+ dry-run（§8.2）+ kit_diff.patch 留痕 |
| λ 阶梯 ≠ 线性 | 偏差 ≤ 0.05λ/档；端点精确；K 可加密（成本零）；评审可裁决 K |
| θ* 切换 overshoot ≤8192 步 | ≤0.055% of N；log.jsonl 精确记录；分析按实测 stage 步数 |
| 链撞 minutes cap（<75M） | final ckpt + export 仍写（learn.py:613）；诚实报告，不伪造；1:1 按实测登记 |
| 30.5° 档工作点不迁移（§3.2） | 诊断量 f_sat/f_active 每档报告；禁事后加 λ/延长阶段（冻结） |
| 中途异常 | 连续日程无中途调整（冻结）；分流 = 诊断记录 + 诚实报告 |
| E0/E2 步数 1:1 偏差 | ≤0.35%（watcher kill vs steps self-stop）；跑后实测登记 |

---

## 11. 开放问题（送 GPT 评审）

1. K=20 阶梯是否可接受（vs 要求 K=40 或更细）？
2. 链终局 75,005,952 步 vs E0 watcher kill ≈75.0–75.3M：1:1 登记口径是否认可（≤0.35%）？
3. 事后 state 录制脚本（§7）的窗口/seeds 口径：建议与 λ 标定同款（seed 741 pool，≥32 episodes），是否认可？
4. dry-run 的 CHAIN_STEPS 缩短值（建议 200k）与 cap（建议 2 min）是否认可？
---

# 材料 B:kit_diff.patch(全文)

diff --git a/duck-rl/lab/learn.py b/duck-rl/lab/learn.py
index 0a1778a..66c228a 100644
--- a/duck-rl/lab/learn.py
+++ b/duck-rl/lab/learn.py
@@ -373,7 +373,7 @@ def _carry_fallback(e: BaseException, upd) -> None:
 def train(move: Move, out: Path, minutes: float, workers=8, per_worker=16, device="cpu", seed=1, init_std=0.1,
           warmup_iters=10, lr=1e-4, max_iters=100000, log_fn=print, steps=None, desired_kl=0.01, lr_fixed=None,
           critic_lr=None, init_from=None, init_critic=False, log_kl=False, env="fast", learner="cpu", overlap=False,
-          iw_cap=3.0, ckpt_every_steps=0, probe=None, stop_on_probe=False, probe_pool=None,
+          iw_cap=3.0, ckpt_every_steps=0, probe=None, stop_on_probe=False, probe_pool=None, ckpt_from_start=False,
           final_curriculum=False, rollout_steps=64, gamma=0.99, lam=0.95, value_clip=0.2, critic_epochs=None,
           std_floor=None, warmup_ev=None, value_bias_init=False, lr_anneal=None, resume=False, step_offset=0) -> dict:
     """`env` = "fast" (numba env, default) | "ref" (lab/duck.py DuckEnv; bit-identical, slower). `learner` = "cpu"
@@ -381,7 +381,8 @@ def train(move: Move, out: Path, minutes: float, workers=8, per_worker=16, devic
     during the next collect with decoupled PPO, importance weights capped at `iw_cap`; falls back to "cpu" on failure).
     `ckpt_every_steps` = a full checkpoint + ONNX every N env steps the weights were trained on (overlapped, the CPU
     copy is one batch behind the collected steps; checkpoints never change the training itself), taken only once the
-    weights have trained in the final CURRICULUM stage; with `probe` (the move's primary probe) each is scored and the
+    weights have trained in the final CURRICULUM stage (`ckpt_from_start`: from the first checkpoint on instead); with
+    `probe` (the move's primary probe) each is scored and the
     round ships the best one (lab/probestop.py); `stop_on_probe` = stop after 2 consecutive passes; `probe_pool` = a
     callable returning the pool to score in, called once the env workers are up (kit.py round shares that pool with
     eval). `final_curriculum` = the final stage's weights from the first step (a continued round: move.weights(1.0)).
@@ -422,7 +423,8 @@ def train(move: Move, out: Path, minutes: float, workers=8, per_worker=16, devic
     opt_last = [None]  # the newest checkpoint's Adam-state sidecar (the only one kept)
     last_start = max((start for start, _ in move.curriculum), default=0.0)
     final_from = 0 if final_curriculum or last_start == 0 else None  # trained steps from which the weights have seen
-    #                                                                   final-stage batches (checkpoints start there)
+    #                                                                   final-stage batches (checkpoints start there;
+    #                                                                   ckpt_from_start: from the first checkpoint on)
 
     def checkpoint(trained: int, iters: int, final: bool = False) -> bool | None:
         """Checkpoint of the CPU copy (RNG-neutral) + its ONNX, scored on the probe -> passed (None: no probe). The
@@ -601,7 +603,7 @@ def train(move: Move, out: Path, minutes: float, workers=8, per_worker=16, devic
                 final_from = total
             trained, n_trained = total - (n if upd.busy else 0), it + (0 if upd.busy else 1)  # in the CPU copy
             if ckpt_every_steps and trained >= next_ckpt:
-                if final_from is not None and trained >= final_from:
+                if ckpt_from_start or (final_from is not None and trained >= final_from):
                     rec["ckpt"], rec["ckpt_pass"] = trained, checkpoint(trained, n_trained)
                 next_ckpt = (trained // ckpt_every_steps + 1) * ckpt_every_steps
             log.write(json.dumps(rec) + "\n")
diff --git a/duck-rl/train.py b/duck-rl/train.py
index dbaf8d7..5d16480 100644
--- a/duck-rl/train.py
+++ b/duck-rl/train.py
@@ -2291,7 +2291,8 @@ def run(a: argparse.Namespace, brun: budget.Run | None) -> int:
         raise SystemExit(f"not enough budget left to train ({minutes * 60:.0f} s after the export reserve)")
     z = np.zeros(13)
     move = ChallengeMove(env_cfg, path=cfg_path, slug=f"{challenge}-{a.label}", warm_start=warm, lo=z, hi=z, eval_cmd=z,
-                    episode_s=episode_s, terminations={}, terms={n: "bonus" for n in names}, curriculum=[],
+                    episode_s=episode_s, terminations={}, terms={n: "bonus" for n in names},
+                    curriculum=getattr(cfg_mod, "CURRICULUM", []),
                     reward_terms=reward_fn(cfg_mod, params, names))
     # the rollout path (kit 1.8.0, duck_rl/rollout.py): --rollout, else the config's ROLLOUT, else fast
     ro = a.rollout or getattr(cfg_mod, "ROLLOUT", None) or "fast"
@@ -2460,8 +2461,9 @@ def run(a: argparse.Namespace, brun: budget.Run | None) -> int:
     k = knobs
     try:
         summary = L.train(move, out, minutes=minutes, workers=a.workers, per_worker=a.per_worker, seed=a.seed,
-                          init_from=a.init, init_critic=init_critic, final_curriculum=True, learner=a.learner,
+                          init_from=a.init, init_critic=init_critic, final_curriculum=not move.curriculum, learner=a.learner,
                           overlap=a.learner == "mlx", ckpt_every_steps=a.ckpt_every, probe=None, log_fn=log_fn,
+                          steps=getattr(cfg_mod, "CHAIN_STEPS", None), ckpt_from_start=bool(move.curriculum),
                           init_std=k["INIT_STD"], lr=k["LR"], lr_fixed=k["LR_FIXED"], warmup_iters=k["WARMUP_ITERS"],
                           desired_kl=k["DESIRED_KL"], critic_lr=k["CRITIC_LR"], critic_epochs=k["CRITIC_EPOCHS"],
                           value_clip=k["VALUE_CLIP"], rollout_steps=k["ROLLOUT_STEPS"], gamma=k["GAMMA"],

---

# 材料 C:configs/wheel/theta_chain.py(全文)

"""Hamster wheel (`wheel`) — r37 θ-curriculum chain (E1-a..E2; DESIGN-E1E2.md selection D').

Same move / program / eval as configs/wheel/baseline.py (the wheel-uphill-runner-opus@1 lineage); the only change is
the reward. Four θ-target penalty terms are added (P0-FREEZE v0.2.4 §2):

    r_new = r_base − λ · min[ ((θ* − θ)₊ / 5°)² , 1 ],   θ = rim_angle_deg,  g ≡ 1

trained as ONE continuous chain 0 → CHAIN_STEPS (env-step budget, self-stop at frac ≥ 1):

    0.0 – 0.2 N   θ* = 26°    (E1-a)   λ fixed
    0.2 – 0.4 N   θ* = 27.5°  (E1-b)   λ fixed
    0.4 – 0.6 N   θ* = 29°    (E1-c)   λ fixed
    0.6 – 0.8 N   θ* = 30.5°  (E1-d)   λ fixed
    0.8 – 0.9 N   θ* = 30.5°,  λ → 0 linearly (K=20 steps; the kit curriculum is a step function)
    0.9 – 1.0 N   washout: θ terms present with weight 0 = the raw reward, bit for bit

The θ terms carry NO REWARD_PARAMS weight — the λ rides on the CURRICULUM weights (no double scaling). Every stage
lists all four θ keys explicitly: Move.weights updates cumulatively over the stages with start ≤ frac, so a stage
missing a key would leak the previous stage's value (lab/spec.py:43-49).
"""
import numpy as np

CHALLENGE = "wheel"
PROGRAM = "programs/wheel-run.json"
TRAINED_NODE = "run"
WARM_START = "alpha_walking"  # the stock graph (the actor's shape); the weights come from WARM_MLP
WARM_MLP = "wheel-uphill-runner-opus@1"  # its card: walk node `run`, vx 0.19
INIT_STD = 0.05
LR = 1e-4
LR_FIXED = None  # the adaptive LR
WARMUP_ITERS = 30

ENV = dict(start="spawn", fall="tilt45", end_on_finish=True, act_rand=False)
R = 0.475   # rim radius, m (info.props[0].geometry.radius)
MGR = 3.43  # duck weight torque at 90 deg, N m
FRIC = 0.12  # bearing frictionloss, N m (info.props[0].params)
DAMP = 0.9  # bearing damping, N m s / rad
RACE_S = 15.0  # the Challenge's duration = the result of a seed that never finishes (D-19)
REWARD_PARAMS = dict(w_rim=20.0, w_ang=8.0, w_metric=20.0, w_finish=5.0, w_time=0.5, fall_pen=6.0, w_smooth=0.05,
                     w_y=20.0, y_free=0.05)
LAM = 0.9913  # the frozen λ (P0-FREEZE §3.1): fixed per stage; only the 0.8–0.9N segment decays it


def _theta_pen(s, target_deg):
    """−min[((θ* − θ)₊ / 5°)², 1]; θ = rim_angle_deg (the goose-CoM lever angle on the rim). g ≡ 1; the λ rides on
    the CURRICULUM weights, so this term carries no REWARD_PARAMS weight."""
    d = np.maximum(0.0, target_deg - s["rim_angle_deg"]) / 5.0
    return -np.minimum(d * d, 1.0)


def reward(s, p):
    """Per-second rates over the state columns (duck_rl/env.py state_doc; the wheel's: prop_*/wheel_*, rim_speed,
    rim_angle_deg; wheel_turns': turns_live, finished, finish_now, finish_t). The eight baseline terms are verbatim;
    the four θ-target penalties are added (their magnitude is the CURRICULUM weight, not a p[] entry)."""
    rim = np.clip(s["rim_speed"], -0.2, 0.8)                         # forward rim speed, m/s
    th = np.radians(s["rim_angle_deg"])
    v_eq = np.clip(R * (MGR * np.sin(th) - FRIC) / DAMP, -0.2, 0.8)  # the rim speed the duck's lever arm would hold
    return {
        "rim": p["w_rim"] * rim,
        "angle": p["w_ang"] * v_eq,
        "metric": p["w_metric"] * s["dmetric"] / 0.02,                # sums to w_metric x the turns reached
        "finish": p["w_finish"] * s["finish_now"] / 0.02,             # one-off at the full turn
        "time": -p["w_time"] * (1.0 - s["finished"]),                 # every second before it costs
        "fall": -(p["fall_pen"] + p["w_time"] * np.maximum(0.0, RACE_S - s["t"])) * s["fell"] / 0.02,
        "smooth": -p["w_smooth"] * np.sum((s["action"] - s["prev_action"]) ** 2, axis=1),
        "lateral": -p["w_y"] * np.maximum(0.0, np.abs(s["y"]) - p["y_free"]),
        "theta_26": _theta_pen(s, 26.0),
        "theta_275": _theta_pen(s, 27.5),
        "theta_29": _theta_pen(s, 29.0),
        "theta_305": _theta_pen(s, 30.5),
    }


CHAIN_STEPS = 75_000_000  # N (P0-FREEZE §6.1): the chain's env-step budget; frac = trained/N, self-stop at frac ≥ 1


def _stage(w26=0.0, w275=0.0, w29=0.0, w305=0.0):
    """Every stage lists all four θ weights explicitly (Move.weights updates cumulatively; a missing key would leak
    the previous stage's value — lab/spec.py:43-49)."""
    return {"theta_26": w26, "theta_275": w275, "theta_29": w29, "theta_305": w305}


CURRICULUM = [
    (0.0, _stage(w26=LAM)),    # E1-a  26°
    (0.2, _stage(w275=LAM)),   # E1-b  27.5°
    (0.4, _stage(w29=LAM)),    # E1-c  29°
    (0.6, _stage(w305=LAM)),   # E1-d  30.5°
]
# E2 λ decay 0.8–0.9N: K=20 steps (each 375k steps ≈ 20 s wall at 18.5k steps/s). Integer starts (800+5i)/1000 — no
# float drift; the kit curriculum is a step function, so the "linear" decay is this staircase (endpoint-exact: λ at
# 0.8N, 0 from 0.9N; deviation ≤ one step width 0.05λ).
_K = 20
for _i in range(_K):
    CURRICULUM.append(((800 + 5 * _i) / 1000, _stage(w305=LAM * (1.0 - _i / _K))))  # 1.00, 0.95, …, 0.05 × λ
CURRICULUM.append((0.9, _stage()))  # E2 washout: all θ weights 0 = the raw reward bit for bit (terms kept, zeroed —
                                    # the terms accumulator still logs them: the washout observation is free)

TS_EVAL = dict(enabled=True, seeds="100-115", every_s=50.0, nice=10, select="best", final=True)