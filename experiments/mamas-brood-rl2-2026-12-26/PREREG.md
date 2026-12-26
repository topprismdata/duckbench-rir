# PREREG — mamas-brood RL-R2（重开 + PBRS 邻近塑形）· 冻结于发射前（2026-12-26）

**授权**：owner 2026-12-26「不设预算！！！」+「同意」（本臂发射）。**依据**：本地 KB 推理 +
Gemini 三轮方向讨论（ART:GEMINI-SUMO-DIR-R1/R2/R3，R3 归属更正后最终裁决 mamas-brood RL 优先）。
**本文件在训练点火前冻结**；门禁与止损一经冻结不得改。

## 1. 臂

- `mamas-brood-rl2-pbrs`，seed 1301，**120 min**（~14M steps @7k sps 量级）。
- 暖启：`--init duck-rl/home/runs/mamas-brood-formal1/ckpt-10002432.pt`（formal1 = owner 12-23
  formal run，10.2M steps，board 现役 1408 来源谱系；prior RL 线 1462/1533）。
- 配置 `configs/mamas-brood/pbrs_r2.py`：baseline 逐字 + 五处改动（warm-init / OPPONENT 加 hard /
  w_brood 1.2 / carrying-nest clip 5.0 w 1.5 / 新 rival 项 -1.0·rival_brood）。
  **奖励侧-only**：不改 obs/program → 暖启有效；B2 偷尾经既有 `rival_brood` 列进入奖励。
- 训练对手：house:easy/medium/hard 三档混训（K75 训练侧覆盖修正）。

## 2. 基线（判定参照，发射时固定）

- 板面现役 entry：rating **1408**（LB:mamas-brood 2026-12-17 快照；v3）。
- prior RL：**1462**（mamas-brood-hard，12-01）/ 1533（4kvlkg3j1stq 早期快照）。
- program 天花板：**~40%** vs house:hard（brood-r1 r20 G4，K115/K118；证据目录未跟踪，登记缺口另记）。
- 发射即跑 **baseline read**：formal1 best ckpt 导出 vs house:hard 同 seed 集，得
  `gate_baseline.json`（120min 门的配对参照）。

## 3. 门禁（唯一真源：官方 CLI `duckbench simulate`，隔离 home，NO_UPLOAD=1）

- **60min 健康门（只杀崩溃）**：best-60min ckpt vs house:easy，seeds 0-31（64 rounds），
  胜率 **≥70%**（formal1 easy 31-1=97% 参考；跌破即崩）→ 提前止损；否则跑满 120min。
- **120min 晋级门**（须同满足）：
  1. best-120min ckpt vs **house:hard**，seeds 8-39（64 rounds）胜率 **≥55%**（program 天花板 +15pp）；
  2. 同 seed 对 `gate_baseline.json` 配对胜率差 **CI 不含 0 且 ≥ +15pp**；
  3. 官方 CLI 综合判定较 1408 基线无退化（deliveries/round 均值不降）。
- **提交规则**：三条全过 → 上传（真评级判定晋级：**≥1520** 视为 RL 路线成立、进 League 扩池；
  <1520 但 ≥1462 视为 INCONCLUSIVE，第二臂换课程/stagging；<1462 视为 FALSIFIED）。
- **硬止损**：hard 胜率 **<45%** → 不提交，零延迟切分层控制（高层宏路点 + 底层复用 formal1 权重）。

## 4. 冻结声明

本文件发布即冻结；60/120min 门数值、seed 集、提交阈值不得修改。结果（无论过否）写入
`RESULTS.md` 并登记 KB；evidence_level 按官方 CLI 实测标 VERIFIED/本地监控标日志级。

## 5. 复算

```bash
cd duck-rl
.venv/bin/python train.py --config configs/mamas-brood/pbrs_r2.py \
  --label mamas-brood-rl2-pbrs --minutes 120 --seed 1301 \
  --init home/runs/mamas-brood-formal1/ckpt-10002432.pt
python3 ../experiments/mamas-brood-rl2-2026-12-26/gate.py   # 官方 CLI 门禁（60/120min 各调一次）
```
