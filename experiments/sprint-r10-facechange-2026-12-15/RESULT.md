# Sprint R10 结算 — formative clip bounded probe（2026-12-15）

按冻结 PREREG.md v2（sha e375052c…）结算。判据顺序：门1 技术有效性 → 门2 干预暴露 →
门3 机制 → 门4 竞技 → 门5 预算。

## 门 1 · 技术有效性：两臂 PASS

| 臂 | minutes | stopped | seed | steps | learner | fallback |
|---|---|---|---|---|---|---|
| A（clip 2.5） | 30.25 | minutes | 1201 | 48,660,480 | mlx | None |
| B（clip 2.8） | 30.26 | minutes | 1201 | 58,048,512 | mlx | None |

全剂量、MLX 无回落、日志完整、TS in-loop 评估完成。无 VOID。

## 门 2 · 干预暴露：两臂 FAIL → **INCONCLUSIVE_AT_DOSE**

| 暴露判据（PREREG v2 §P0-1） | 阈值 | A 实测 | B 实测 |
|---|---|---|---|
| 累计暴露 transitions | ≥10⁴ | **0** | **0** |
| 含暴露样本的 updates 占比 | ≥25% | 0/5940 = 0% | 0/7086 = 0% |
| 暴露 episode 占比 | ≥20% | 0/309,127 = 0% | 0/379,488 = 0% |
| E_B（全 transition 平均真实 Δr） | ≥0.01 | 0 | 0 |

**两臂的 formative 步态在 30 min 内巡航速度从未触及 2.5 m/s**——clip 2.8 干预只在
fwd>2.5 区域生效，步态没到那里，干预是惰性的。这不是机制证伪（clip 假设从未被检验），
是剂量/信息量不足。

方向信号（非判据，供追加决策）：批均前向速度 vx 逐 update 趋势——A 末四分之一均值
1.609 m/s、B 1.647 m/s，全程 max 1.714 m/s。**步态在 30 min 末仍处于加速段**，尚未进入
稳态巡航，更未达暴露区。TS in-loop：A 2.62 s、B 2.59 s（现任组装体 2.22 s）。

B 臂步数多于 A（58.0M vs 48.7M，同墙钟，+19.1%）：**这不是 clip 效应**。两臂暴露均为 0
→ 每个被访问 transition 上 d_geo=0 → 两臂奖励函数逐 transition **完全相同**，clip 不可能
经梯度改变训练动态。更新数差异是同墙钟下 sps/系统负载差异 + MLX 非确定性所致（B 在 A 之后
跑）。按 PREREG v2 §P0-5「等墙钟≠等剂量」如实披露为剂量差异，不作 clip 归因。
（修正记录：初稿曾误写「clip 2.8 奖励改变了训练动态」，与零暴露发现矛盾，2026-12-15 更正。）

## 门 3/4 · 机制与竞技：未检验

干预惰性 → 巡航速度分布 B vs A 无可检验信号；竞技对比（两臂 TS 2.6 s vs 现任 2.22 s）
远未及现任，无竞技候选价值。不运行 8-39/64-95 面板（无机制信号可结算）。

## 门 5 · 预算裁决

- 基础剂量 2×30 min 已花费（60 min / 120 min 硬上限）。
- **追加资格**：INCONCLUSIVE_AT_DOSE 是 PREREG v2 唯一的追加触发条件（CONDITIONAL_HOLD，
  须 GPT 独立复审）。A/B 各 +30 min（累计各 60 min）在理论上可让步态更接近巡航区，
  但方向信号显示步态仍在加速段——60 min 是否足以进入稳态巡航并触及暴露区**未经证实**。
- 不自动追加（合同要求 GPT 复审 + 所有者决策）。

## 结论

**INCONCLUSIVE_AT_DOSE**。R10 探针在 30 min formative 剂量下无法检验 clip 假设：
两臂步态都未进入暴露区（甚至未进入稳态巡航）。机制假设（formative 抬 clip 改变步态
速度分布）**保持 OPEN**，未被证伪也未被证实。

决策点（交所有者/GPT）：
1. **追加**（A/B 各 +30 min，需 GPT 复审）——赌 60 min 能让步态进入巡航/暴露区；
2. **Face C 收口**（默认资源方向）——sprint 达标线已过（2.25），转 gpu-rush 未开发赛道
   + wobbly r66 收尾；R10 机制假设保留 OPEN_HYPOTHESIS。

## 追加资格审查（GPT R7，2026-12-15）：**DENY**

所有者倾向追加，但冻结合同要求 GPT 独立复审（CONDITIONAL_HOLD「须独立复审」）。
GPT 裁决 **DENY**（`gpt-review-r7-extension-verdict.md`）：
- INCONCLUSIVE_AT_DOSE 是追加的必要条件**非充分**条件（R3 已明确）
- **完全零暴露**（两臂合计 ~1.067 亿 transitions，四门全 0），非小幅不足
- 速度收敛趋势未建立（批均速 1.6-1.7 vs 2.5 天花板），追加后再次 INCONCLUSIVE 风险高
- B 比 A 快 30 ms **不可归因 clip**（干预差为零；B transitions 多 19.1% 属吞吐/随机性）
- 更长剂量探针不授权（会成第三条训练路径，破坏冻结实验结构）

## R10 最终状态

| 维度 | 判词 |
|---|---|
| mechanism_verdict | INCONCLUSIVE_AT_DOSE |
| competition_verdict | UNRESOLVED（无正式竞技面板读数） |
| budget_verdict | BUDGET_CLOSE |
| Formative clip 假设 | OPEN_UNTESTED（非证伪） |
| Face A 预算 | CLOSED；Face B OPEN_HYPOTHESIS + HOLD；Face C PROCEED |
| Sprint 现任 | KEEP（2.217350 s，官方第 3） |

**R10 的真正收获**：确定 stock walker 在当前配方 + 30 min 剂量下尚不能成为有效的高速
clip 干预实验载体——而非证明 clip 2.8 无效。Sprint 已达标，按收口纪律转 Face C
（保全资产 → wobbly r66 待结算 → gpu-rush 20 min 基线探针）。不开 Sprint R11、
不重开 A3、不降暴露门。

---

# 追加剂量结算（owner override，2026-12-15，B 完成后最终）

## 追加执行
- A 追加（r10_clip25f_ext）：60.5 min 累计，--resume 终点 last.pt+opt.pt（resume 验证过）
- B 追加（r10_clip28f_ext）：60.5 min 累计，--resume 终点 58,048,512（非 TS-best 56.5M）
- 预算：A 30+30 + B 30+30 = **120 min = PREREG 硬上限（恰满）**

## 追加暴露（门 2）：两臂均 FAIL

| 臂 | 累计暴露 steps | 含暴露 updates | 暴露 episode | vx max | 门 |
|---|---|---|---|---|---|
| A ext（clip 2.5） | 10 / ~5.3M | 8/6485 = 0.1% | 8/409,153 = 0.002% | 1.911 | FAIL |
| B ext（clip 2.8） | 5 / ~5.7M | 4/6976 = 0.06% | 4/452,089 = 0.001% | 1.957 | FAIL |

两臂追加剂量下步态才刚触碰 2.5 m/s 边缘（vx max ~1.9），远低于暴露门（≥10⁴ / ≥25% /
≥20% / E_B≥0.01）。**clip 干预在 60 min 累计剂量下仍不可检验。**

## 最终判词（PREREG v2 三轨）

| 维度 | 判词 |
|---|---|
| mechanism_verdict | **INCONCLUSIVE_AT_DOSE**（两臂基础 + 追加均零暴露） |
| competition_verdict | UNRESOLVED → NO_GAIN 方向（两臂 TS 2.39–2.62 s vs 现任 2.22 s；无正式竞技面板，不据此给判词） |
| budget_verdict | **BUDGET_CLOSE**（120 min 硬上限已到） |
| Formative clip 科学假设 | **OPEN_UNTESTED**（非证伪——clip 从未被检验到） |
| Face A 预算 | CLOSED；Face B OPEN_HYPOTHESIS + HOLD；**Face C PROCEED** |
| Sprint 现任 | KEEP（2.217350 s，官方第 3，达标） |

## 治理结论
- GPT R7 DENY 的预测被**实证确认**：stock walker 在当前配方下，30 min 乃至 60 min 累计剂量
  都达不到高速 clip 干预所需的速度区——formative clip bounded probe 在剂量维度上不可行。
- owner override 追加已执行并如实记录（OVERRIDE-2026-12-15.md，含 resume 验证 + RNG 限制）；
  追加未改变结论（门 2 两臂 FAIL）。
- **R10 彻底收口**：不开 Sprint R11、不重开 A3、不降暴露门。转 Face C：
  保全资产 → wobbly r66 待结算 → gpu-rush 20 min 基线探针。

## R10 的真正收获
确定了 stock walker 在当前配方和可达剂量（≤60 min 累计）下尚不能成为有效的高速 clip 干预
实验载体——**而非证明 clip 2.8 无效**。机制假设保留 OPEN_UNTESTED，未来若有接近有效干预区
的合法早期权重可重提，但不属于 R10 授权。
