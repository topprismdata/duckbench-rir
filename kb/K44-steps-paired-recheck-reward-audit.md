# K44 Steps v4：配对复验与竞速奖励审计

## 可复算证据

- [公开榜单](https://duckbench.app/api/challenges/steps/board)，2026-12-04 12:36 UTC 观察：[topprism](https://duckbench.app/challenges/steps/attempts/ol06t7z6rsw3) #2，4.8954098595 s；[quacker-yyc](https://duckbench.app/challenges/steps/attempts/mzar8j9k9rhk) #1，4.1057527005 s。榜单采用隐藏 24 seeds 的最快 12 个；训练时长和硬件是自报值，不能据此归因。
- DuckBench CLI 0.3.87 / kit 1.31.2 / Steps v4 / world `sha256:3fb19a84cfd3bba1a51b15154a0715de7a3ae3273eee26595d7fd49b8d0fd09f`。同一 `steps_hp090.json`、同一 `run` 节点、同一 8–39 seeds；只替换评分时的策略权重。程序 SHA-256 `bce5eaec69864caaca5096fca84e50c1585f1b8b4cffebc3422406fd94cc786c`。
- 命令（`duck-rl/` 内）：`duckbench probe steps programs/steps_hp090.json --node run --candidates "$PWD/submissions/steps_v7_490/policy.mlp.json,$PWD/home/runs/steps_train_v8/ts_eval/ckpt-0253952/policy.mlp.json" --seeds 8-39 --json`。下列为 CLI `per_seed` 原值（秒；30 为未完赛上限）。

| 权重 | SHA-256（MLP bin） | 最快半数 | 最慢半数 | 完赛 |
|---|---|---:|---:|---:|
| v7 incumbent `mv_eea375a88d24` | `eea375a88d246500504be59f5be7a2055979c5b2a2100610aabf91cf819232a4` | 4.836125 s | 6.613875 s | 31/32 |
| v8 `ckpt-0253952`, `mv_c444a9d45137` | `c444a9d4513785be31766926e4932829af0c7f18016c7d337cdce6bfdb9fdb17` | 4.9431875 s | 15.65575 s | 27/32 |

```text
v7: 4.922,5.272,4.809,4.800,5.281,4.916,30,4.803,5.036,4.945,5.017,4.809,4.924,4.844,4.874,5.199,4.772,4.802,4.893,4.901,5.012,5.076,4.840,4.892,4.789,4.855,5.154,5.001,5.018,4.855,5.049,4.840
v8: 5.028,5.110,5.040,4.909,5.098,30,29.292,4.997,4.836,5.157,4.865,4.894,5.066,5.172,5.059,4.989,4.970,4.816,24.513,30,4.880,5.021,5.019,30,30,4.895,4.907,5.854,5.025,5.098,5.073,30
```

**决定：不提交该 v8 checkpoint。** 逐 seed 9 快 / 23 慢；最快半数慢 0.1070625 s。该 checkpoint 在训练选模池 100–115 上是早期最好（4.89290 s），不代表它比已提交权重快。8–39 本身参与过 v7 头部俯角搜索，是筛选池，不是盲测；未消耗 40–71 复验池。本结论不外推至后续 v8 checkpoint，也不把训练种子、延续时长、critic 重置或训练俯角的影响混作一个因果结论。CLI 总跌倒含终点后事件，不作为赛前跌倒证据。

## 奖励反证与跨领域边界

实际训练路径 `duck-rl/lab/learn.py:61–84` 将每项 rate 求和后乘 `DT=0.02`；`train.py` 的默认折扣是 0.99，不可把终点的 `1/DT` 脉冲和积分后的进度直接比较。取 `aggressive1.0_hp090.py` 的真实 `reward` 函数（SHA-256 `ebe696baf2e72c566a1c8f14b5af15ee7886207becddb1608577a35b3b56a8a7`），喂两条等位移 3.99 m 的**合成**常速轨迹：4.12 / 4.90 s，20 ms 步长，直立、居中、无裁切、无跌倒、无动作变化，末 tick 注入 `finish_now=1`。对各项计算 `sum(gamma**i * 0.02 * rate[i])`：

| 折扣 | 进度项（快 / 慢） | 终点项（快 / 慢） | 总回报（快 / 慢） | 快 − 慢 |
|---|---:|---:|---:|---:|
| 1 | 27.9300 / 27.9300 | 36.4384 / 34.9330 | 66.8384 / 65.8010 | +1.0374 |
| 0.99 | 11.8480 / 10.4283 | 4.6427 / 3.0076 | 17.5394 / 14.5336 | +3.0057 |

**可迁移规则**：在固定终点的控制任务中，未裁切、未加权且不折扣的速度积分等于位移；折扣、裁切、姿态门和终止条件会使这个等价失效。先沿真实 learner 路径重算目标，再解释平台。这个反证否定“进度项始终和速度无关、现奖励基本不区分早晚”作为普遍结论；不证明真实 rollout 的梯度强度，不证明奖励是瓶颈，也不证明延长训练或扩网能解决差距。

- [Ng、Harada、Russell（ICML 1999）](https://people.eecs.berkeley.edu/~russell/papers/icml99-shaping.pdf)：同一折扣 MDP 中的 `gamma*Phi(s') - Phi(s)` 才符合势函数塑形的结构；分段终点奖励不是策略不变性保证，终止边界也要对账。
- [Pardo 等（ICML 2018）](https://proceedings.mlr.press/v80/pardo18a.html)：任务时限与训练截断要分别处理；不把训练 20 s horizon 写成比赛 30 s DNF 边界。
- 待反证方向：保持 4.90 s 的终点奖励锚点，比较更陡的终点时间奖励。必须先说明迟到边界；同源 actor/critic/optim、同种子、同环境步数的 A/B 才能用于归因。训练期望回报与跨种子最快半数不是同一目标。
