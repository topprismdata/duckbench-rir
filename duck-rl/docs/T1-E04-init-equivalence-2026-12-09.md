# T1 发射前取证：E04 — Init Equivalence（G0）（2026-12-09）

对应 GPT 裁决 R2 门禁 v1.1 的 **G0（Init 等价）**。方法：双臂**短 dry-run**（各 ~66 s，`--no-ts-eval --minutes 1`），验证两臂初始态按构造一致、`--set DESIRED_KL` 单变量生效、LR 调度按预期分叉。**未发射 T1、未 --publish-weights。**

---

## 设计：消除 WARM_MLP confound 的单配置方案

原计划两配置（sn_chain.py dkl=0.01 / sn_kl03.py dkl=0.03）会引入 `WARM_MLP` 第二混杂。**改用单一配置 + `--set`：**

- 两臂同 `configs/sprint/sn_chain.py`（`WARM_START=alpha_walking`，`WARM_MLP=r20_sprintf80`，`LR=1e-4`，`DESIRED_KL=0.01`，`LR_FIXED=None`）。
- A 臂：默认 `DESIRED_KL=0.01`。B 臂：`--set DESIRED_KL=0.03`。
- 两臂同 `--init submissions/r38_sprint_sn3/last.pt`、同 `--seed 1201`、`resume=False`。
- `--init` 对 actor 做 `load_state_dict(ck["actor"])` **全量覆盖**（`init_actor_from`，learn.py:468），故 `WARM_MLP` 对 actor 初始权重 moot；两臂同 ckpt → actor 按构造相同。

启动命令（实际执行）：
```
.venv/bin/python train.py --config configs/sprint/sn_chain.py --label e04_dryA \
  --init submissions/r38_sprint_sn3/last.pt --no-ts-eval --minutes 1 --seed 1201
.venv/bin/python train.py --config configs/sprint/sn_chain.py --label e04_dryB \
  --init submissions/r38_sprint_sn3/last.pt --no-ts-eval --minutes 1 --seed 1201 --set DESIRED_KL=0.03
```

---

## 结果

### 1. 初始 LR 一致（actor release）
dare_log it 0–2（两臂逐字相同）：

| it | A lr | A kl_mb | B lr | B kl_mb |
|---|---|---|---|---|
| 0 | 1.000e-03 | 0.0 | 1.000e-03 | 0.0 |（critic warm-up）
| 1 | **1.000e-04** | 0.0 | **1.000e-04** | 0.0 |（actor release，`--init` 重启 LR=名义 1e-4）
| 2 | 1.000e-05 | 2.0596 | 1.000e-05 | 2.0596 |（KL 尖峰 → 棘轮到地板）

it 1 两臂 LR 均 = 1e-4，确认 `--init` 重启 LR（E03），且 actor 从同一 ckpt 释放。

### 2. 唯一 knob 差异 = DESIRED_KL（无其它混杂）
`stats.json learner.knobs` 逐键比对：**恰好 1 处差异**。

| 字段 | A（dryA） | B（dryB） |
|---|---|---|
| `knobs.DESIRED_KL` | 0.01 | **0.03** |
| `overrides` | `{}` | `{"DESIRED_KL": 0.03}` |
| `learner.recipe` | sha256:`7449fb749186ed48…` | sha256:`6209a3fc4cab0efb…`（**变**） |
| `lineage.recipe` | sha256:`e5d7b813…` | sha256:`e5d7b813…`（同，config 文件未变） |
| config / seed / init / resume | sn_chain.py / 1201 / r38_sprint_sn3/last.pt / False | **全同** |

`--set` 记入 `overrides` 并改变 `learner.recipe` hash（provenance 完整）。run-dir `config.py` 仍显示基线 `DESIRED_KL=0.01`——它是基线快照，`--set` 经 `apply_overrides`（train.py:2176）在 knobs/调度器读取前 `setattr`，运行时生效，不回写 config.py。

### 3. LR 调度按预期分叉（单变量效应）
it 0–40 轨迹（节选）：

| it | A lr | B lr |
|---|---|---|
| 2–4 | 1e-5 | 1e-5 |
| 5 | 1e-5 | **2.25e-5** |
| 6 | 1e-5 | **3.375e-5** |
| 13 | 1e-5 | **2.25e-5** |
| 28 | 1e-5 | **3.375e-5** |

- **A（dkl=0.01）**：raise 触发 `kl < dkl/2 = 0.005`，minibatch KL ~0.02 从不落入 → LR 钉死 1e-5 地板（E02 的单向棘轮复现）。
- **B（dkl=0.03）**：raise 触发 `kl < 0.015`，部分 minibatch 落入 → LR 抬离地板至 `1.5×/2.25×/3.375×` 地板。

此即 T1 押注的机制：抬高 DESIRED_KL 放宽 raise 阈值，使有效 LR 摆脱地板。**分叉由 DESIRED_KL 单一变量驱动**（同 seed、同 init、同 config）。

### 4. 运行清洁
两 run `exit=0`、`fall 0.00`、ONNX 导出通过（numpy vs onnxruntime max |diff| 3.43e-05 < tol 6.6e-03）。budget charged 67 s + 65 s。

### 5. init ckpt 指纹
`submissions/r38_sprint_sn3/last.pt`：actor 13 tensors，sha256 `01d972bdf0ad2fff…`，`warm_start=alpha_walking`，`steps=106168320`。两臂引用同一文件 → actor 初始权重按构造相同。

---

## 结论（G0）

**Init 等价 CONFIRMED。** 两臂初始 actor 权重、起始 LR、config/seed/init/resume 全同；唯一差异 `DESIRED_KL` 经 `--set` 单变量注入并被 provenance 记录；LR 调度分叉符合 adaptive-KL→LR 规则（E01）。**T1 矩阵应采用单配置 `sn_chain.py` + `--set DESIRED_KL` 方案**，`sn_kl03.py` 标记 superseded/弃用。

## 工件
- `home/runs/e04_dryA/`、`home/runs/e04_dryB/`（dare_log.jsonl、stats.json、config.py — 证据）。
- `submissions/e04_dryA/`、`submissions/e04_dryB/`（取证导出，**未发布**，非 T1 提交）。