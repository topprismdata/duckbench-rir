# Brood Herding Program 设计（2026-12-21，r1 修订版）

## 意图与理由

mamas-brood 我方 #4（1407），现役 entry = 官方 house-hard baseline（crumb-chaser@1 on fetch/raid），负率 76% 但行为病理明确（3.8s 即 raid、模式抖动、滞留中心）。机制是牧鸭物流（4/7 duckling 领回巢），胜负在收集/拖线/交付纪律。目标：本地 8 seeds 稳定 4-home，G4 duel 过门（win-rate ≥60% vs 现役程序），提交后 20 场内爬过 #3（1523）。

## 目标 / 非目标 / 反目标

- **目标**：v8 duckscript 本地 8 seeds 全部 4-home；中位 4-home 用时 ≤25 s；G4 duel ≥60%；提交上榜并爬过 1523。
- **非目标**：v8 不做主动偷取（HYP:B2 未验证）；不做端到端 RL；v8 不引入 trained move（纯参数 walk；若速度段归因失败再升级）。
- **反目标**：拖线拉断（带线实速 >0.25）；0-home 超时平局；pick/raid 类模式抖动。

## 约束

- duck-program/2；≤32 节点、≤8 转移/节点、≤16384 字节；每移动节点必须 `fallen → recover(get_up)`。
- **速度事实（r1 修订）**：walk vx 参数/feed 硬范围 [-0.16, 0.19]（v8 warning 实证）；0.19 处 head pitch 仅 -2%~+7%。快速追击唯一通道 = raw move 自带命令（crumb-chaser@1 vx=0.6，v11 起已绑 seek/raid，双方对称）；tow 带线保持 stock 0.18（<0.25 结构不拉断）。
- **收集原语**：官方实证 = pick 节点 **vx=0 自旋 wz=0.6 扫圈入队**；站桩不收（v7 0/16 死因）。转向 feed 沿用 `clamp(gain*bearing)`（seek 喂 stray_bearing / tow 喂 nest_bearing，v4 回归教训：不可互换）。
- 信号语义钉表见 K114 §2b（死区守卫 `stray_dist<4`；`rival_brood`=对手最长队列；入队半径口径冲突以 spin 实测裁决）。

## 路线对比（已裁）

| 路线 | 内容 | 取舍 |
|---|---|---|
| **A（选）** | 纯参数 walk program（race 0.6 / spin collect / tow 0.18） | 官方 medium 同款原语已证 33–56 s 到家；迭代快 |
| B | A + trained move on race/fetch | 速度仍不足时升级（触发见验收门） |
| C | 端到端 RL | 60 s 长回合+对手建模，性价比低，不做 |

## 机制设计（v13 实况盘；完整迭代阶梯=K114 §6b）

```
seek(0.19) ─┬─(fallen)────────────────────────▶ recover
            ├─(brood≥3)───────────────────────▶ tow
            ├─(brood≥1 且 stray_dist>4)───────▶ tow
            ├─(tail_dist<0.5 且 brood<2)──────▶ raid
            ├─(brood<0.5 且 stray_dist>4)─────▶ acquire
            ├─(stray_bearing>0.4)──▶ seek_l(0.06, wz+0.6) ─(bearing<0.12)─▶ seek
            └─(stray_bearing<-0.4)──▶ seek_r(0.06, wz-0.6) ─(bearing>-0.12)─▶ seek
acquire(vx0 自旋采视野) ─┬─(fallen)→recover ├─(brood≥1)→tow
                         ├─(tail_dist<2 且 brood<3)──▶ raid
                         └─(stray_dist<4 或 t_state>6)──▶ seek
raid(crumb-chaser 追 tail_bearing) ─┬─(fallen)→recover ├─(brood≥3)→tow
                         ├─(brood≥1 且 stray_dist>4)→tow └─(tail_dist>4 或 t_state>6)→seek
tow(0.18 带线) ─┬─(brood_home≥4)──▶ END
                ├─(brood<0.5)──▶ seek
                └─(nest_dist<0.06)──▶ drop
drop(stand 巢心排干) ─┬─(brood_home≥4)→END └─(brood<0.5)→seek
recover(get_up) ─(done 且 brood>0)→tow / ─(done)→seek
```

- **盘面节点（v13，8 节点）**：seek（crumb-chaser@1 追散鸭）→ seek_l/seek_r（0.06 bang-bang 转向）→ acquire（vx=0 自旋**采集视野**+raid 触发 tail<2&brood<3）→ raid（crumb-chaser@1 追 tail_bearing 偷尾）→ tow（0.18 stock 带线）→ drop（巢心 0.06 内站桩排干 brood<0.5）→ recover。
- **核心机制事实**：入队需走动的鸭（站桩/自旋收集证伪）；交付=深巢+排干（文档 "stand in your nest and your line walks in"，nest 36 cm across）；偷取=20cm 内且比其鸭更近（tail_* 制导）。
- 结束条件唯一：brood_home ≥ 4 → END。

### 旋钮表（v13 真实干预面重映射；v7/v8 时代的 collect_target/dwell_cap/race max_time 随结构淘汰——collect_target 即 tow 入场阈值 brood≥3，自 v9 起就是 3）

| 旋钮（v13 实位） | 现值 | 允许域 | 状态 |
|---|---|---|---|
| tow vx | 0.18 | 0.14–0.19（0.19=硬上限） | **已测** r15：0.20 无增益+2 摔倒，回退 |
| tow 入场阈值 | brood≥3 | 2 / 3 / 4 | 未测（≥2=更短循环更早暴露尾；≥4=满队再走） |
| seek raid 触发 | tail_dist<0.5 且 brood<2 | 距离 0.3–0.8 | 未测 |
| acquire raid 触发 | tail_dist<2 且 brood<3 | 距离 2–3.5 | **已测** r14：3.5 无增益，回退 2 |
| acquire 自旋帽 | t_state>6 | 4–8 | 未测 |
| seek 转向阈值 | ±0.4 / 回中 0.12 | ±0.3–0.5 | 未测 |
| seek_l/r 转向速度 | 0.06 | 0.04–0.10 | 未测 |
| tow steer_gain | 3（nest_bearing feed） | 2–4 | 未测（v6 平面已试 2→3） |
| 摔倒治理 | seek/raid 全速 cc | 转向节点回 stock / command 降速 | 未测（G4 败局 ~15 场摔倒，最大单一杠杆） |

> 已作废旋钮（勿再测）：collect_target=brood≥3 现值；dwell_cap 无对应节点；race max_time 无对应节点；race 进圈阈值 0.5 无对应节点（v10 起结构移除）。

## 验收门（对齐 K34 house-duel 口径）

| 门 | 判据 | 仪器 |
|---|---|---|
| G1 覆盖 | 8/8 seeds 达成 4-home | simulate seeds 0–7 vs house:medium |
| G2 速度 | 4-home 用时中位数 ≤25 s | 同上 |
| G3 稳健 | 最慢 seed ≤35 s | 同上 |
| G4 替换 | vs 现役程序 house-hard.json duel win-rate ≥60%（PROVISIONAL，首轮后冻结） | seeds 8-39 双侧（K34 口径） |

- 参照行：现役 baseline 自身 gate = 92% vs house:medium（K34）。
- **速度诚实账（v13 实测口径）**：追击腿 raw 0.6、tow 0.18、drop 排干串行——v13 实际胜局 4-home 用时 ≈26–59 s（seed8 胜局 26.6 s；G2 ≤25 s 当前**未达**，冻结时按实测改门值或立项提速）。对手参照：house-medium（纯 stock）33–56 s；玩家 15–21 s（crumb-chaser 级节奏）。
- 门禁在首轮数据出来后**冻结**（当前值为预注册占位，用户签字改实值）。
- **升级触发（route B）**：G4 未过且归因于步态/速度（非策略结构）→ race/fetch 节点挂 trained move。

## 风险

1. 自旋收集对远端散鸭无效（视线门控 + 记忆半径）——race 折返兜底。
2. 对手同步抢中心：先到者先收；v8 不做反制（HYP:B2 未验证）。
3. tow 实速受 head pitch 影响偏离参数值——以 tail_dist/耗时实测归因。

## 留给实现者

- v7 失败档案：`brood-r1/runs/r0-baseline.md`（0/16，站桩不收）、`runs/v7-duckscript.json`（存档）。
- v8 文件：`duck-rl/submissions/mamas-brood-b1/duckscript.json`。
- 旋钮迭代记录：`brood-r1/runs/r1..rN.md`。
