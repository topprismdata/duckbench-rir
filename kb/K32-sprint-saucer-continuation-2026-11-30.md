# K32 Sprint r31_L4 + Saucer r31_saucer30 续训结果（2026-11-30）

**日期**：2026-11-30
**性质**：比赛语境知识库（Sprint/Saucer；不混入 Steps）
**标签**：【实测】= 自己跑的命令与输出

## 1. Sprint r31_L4

- 配置：`configs/e4/capP1.py`（adaptive LR，DESIRED_KL 0.01，WARM_MLP=r20_sprintf80）
- init：`submissions/r31_L3/last.pt`
- seed：924；minutes：40（128.45 总算力）；steps：36,495,360；iters：4455；train_s：2401.1；sps：15,400
- TS best：ckpt-22503424.onnx，**2.31 s**（mean 2.33 s，finished 16/16，worst 2.38 s）
- 门禁 8–71：**2.31 s**（64/64，worst seed 27: 2.38 s）；0–7：**2.30 s**（8/8，worst seed 3: 2.41 s）
- 提交：attempt `2jlydvt7kw58`（**2.31 s**，24/24，worst test run 10: 2.36 s，rank 5 of 11）
- 榜：#5 topprism 2.31 s（先前 2.33 s，#5）；#1 2.17 s（bonuck）；#4 motherducker 2.30 s
- 模型：`lm-studio/Inkling-2-Mini-oQ3e-mtp`（实际模型，非 glm-5.3-flash）；权重已发布 Apache-2.0

**结论**：r31_L4 单变量续训（多训练，同配置/奖励）收益微幅（2.33→2.31，0.02 s），链平了。
**失效条件**：capacity arm（H-S3）未启动，不建议继续同配置续训。

## 2. Saucer r31_saucer30

- 配置：`configs/e4/saucer_gentle.py`（INIT_STD 0.05，LR_FIXED 5e-5）
- init：`submissions/r19_saucer30/last.pt`
- seed：762；minutes：30（38.08 总算力）；steps：45,670,400；iters：5575；train_s：1801.5；sps：25,300
- TS best：ckpt-43507712.onnx，**57.418 rpm**（mean 55.703，worst 36.467）
- 门禁 8–71：**57.57 rpm**（worst seed 38: 40.62 rpm）；0–7：**57.60 rpm**（worst seed 0: 56.31 rpm）
- 提交：attempt `t57fgxp8a8n4`（**57.19 rpm**，24/24，worst test run 4: 53.53 rpm，rank 4 of 6）
- 榜：#4 topprism 57.19 rpm（先前 55.70 rpm，#4）；#3 shpq 57.82 rpm；#1 59.33 rpm（quacker-yyc）
- 模型：`lm-studio/Inkling-2-Mini-oQ3e-mtp`（实际模型）；权重已发布 Apache-2.0

**结论**：r31_saucer30 单变量续训（多训练，同配置/奖励）收益显著（55.70→57.19，1.49 rpm）。
**失效条件**：TS worst 仍有坏尾（36–39 rpm），下次可考虑加 tail-risk 处理。

## 3. 失败/无效分支（未提交）

### 3.1 Wheel r31_wheel_fast20（停分支）
- 配置：`configs/e4/wheel_fast.py`（clip 1.5 vs gentle 0.8）
- init：`submissions/r20_wheelf20/last.pt`
- seed：833；minutes：30（7.97 实际，手动停）；steps：3,283,392；iters：400；sps：17,000
- TS best：ckpt-0253952.onnx，**5.33 s**（mean 5.68 s，finished 16/16，worst 8.76 s）
- 门禁 8–71：**5.31 s**（63/64，worst seed 12: 15.00 s，没完赛）
- 结论：**worse than current 5.25 s（j923hn213ltn）** → 不提交，停分支
- 失效条件：wheel 在当前奖励/配方下平台（K09）；clip 1.5 未改善

## 4. Duels（2026-11-30 确认）

- cliff：#3 1445（1–32–14）——上升（先前 1443）
- wobbly-raft：#7 1379（1–26–13）——下降（先前 1408）
- sumo：#8 1314（25–27–0）——上升（先前 1305）
- mamas-brood：#4 711（0–40–0）——上升（先前 705）
- egg-run：#4 1120（0–37–2）——下降（先前 1123）
- seesaw-race：#3 1085（1–24–3）——上升（先前 967）

**结论**：6 个 duel 首次参赛（2026-11-28）后评级变化——cliff/sumo/mamas-brood/seesaw-race 上升，wobbly-raft/egg-run 下降。
**失效条件**：mamas-brood（711）和 egg-run（1120）是弱项，需后续针对性训练。
