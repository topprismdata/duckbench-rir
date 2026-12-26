# T1 执行计划：E07 — dry-run 定 N、运行顺序、checkpoint 机制、replay 配对（2026-12-10）

对应 E06 v1.2「未完成项」的 E07：双臂双 seed 矩阵**执行计划**。E08（机制遥测字段清单 `T1-optimizer-forensics.jsonl` + 80 min 预算 + 异常停止条件）不在本文范围。

**本文是 T1 发射前文档**：所有阈值引用 E06 v1.2 冻结（`docs/T1-E06-preregistered-criteria-v1.2-2026-12-09.md`），不得修改。本文新增的操作口径全部是**发射前澄清**（写作时未产生任何 T1 结果），符合 K53。N 在本文 commit 时预注册，**先于任何正式 T1 训练**。

**修正记录（2026-12-10，T1 结果产生前）**：修正 cf(31) 数值标签（§2.3）、deadline save 权重表述（§1.3，原写「权重不同」，实测转换 .bin 逐字节一致 = 权重相同）、自动 export 表述（§1.3，dry-run 实证 select=best 导出 TS 最佳）；补充 ckpt 级转换 golden（§1.2/§9）。**N=7,503,872 与全部阈值不变**。

---

## 0. 范围与状态

- G0（init 等价）已由 E04 满足（`docs/T1-E04-init-equivalence-2026-12-09.md`，commit `bb820c2d60` 系证据链）。
- 本文交付：§2 dry-run 实测与 N 预注册、§3 运行顺序与命令、§4 checkpoint 落盘与选择机制、§5 打包与评估配方、§6 配对脚本规格、§7 六态状态机操作化。
- 发射前已完成（2026-12-10，证据见 §9）：sn3 训练 env 基线（m0_replay）、sn3 TS sim 辅助基线（eval_ts）、dry-run 定 N、转换/评估配方验证、ckpt 序列闭式验证。

---

## 1. 发射前实证（2026-12-10）

### 1.1 G2–G6 读取源 = 本地训练 env（m0_replay），非 TS sim（eval_ts）

E06 §1 G2 读取量为「本地 eval `dare_log`（falls、finished）」。两套 sim 的 fall 语义不同，实测裁决如下：

| 读取源 | sn3 seeds 8-39 结果 | 对 G2（0 falls、32/32 finished）的判定 |
|--------|--------------------|----------------------------------------|
| eval_ts（TS 官方 sim，fall 可恢复、不停表） | **21 falls**，32/32 finished | **sn3 自身 fail** —— 冻结基线过不了自己的硬门，不协调 |
| m0_replay（训练 env `ChallengeEnv`，fall 结束 episode） | **0 falls**，32/32 finished，mean total_t=**2.321875** | sn3 通过 |

- **裁决**：G2–G6 的读取源为 **m0_replay（训练 env）**；G1 仍为 **TS 官方 sim**（E06 G1 读取量明写「TS 官方 sim 完赛计数」）。
- **2.322 冻结参考来源解决**：E06 §3「sn3，2.322 s」= sn3 在训练 env 的 mean total_t = **2.321875**（home/evals/t1-sn3-m0.json）。此前 eval_ts 均值 2.311 是另一套 sim 的口径，不构成对冻结值的矛盾。
- **m0_replay 确定性**：重跑 bit-exact（32 seeds 的 total_t 与 start zone_s 全等）→ 配对差与 CI 有效。
- eval_ts 8-39 降级为**辅助**（home/evals/t1-sn3-ref 保留，其 21 falls 即「TS sim 不作 G2 读取源」的记录在案证据），不进验收路径。

### 1.2 转换配方（ckpt → mlp）byte-identical 复现官方 export

- `tools/to_mlp.py <ckpt>.onnx <out>.mlp.json`（写 `.mlp.json`+`.mlp.bin`，内置 onnxruntime 容差自检）对 sn1 `policy.onnx` 的转换与官方 export `submissions/r35_sprint_sn1/policy.mlp.{json,bin}` **逐字节一致**。
- 对任意 ckpt onnx 的转换均通过内置容差自检（sn3 final ckpt：max|diff| 3.81e-05 « 容差 6.6e-3）。
- ckpt 级 golden：sn1 `ckpt-24756224.onnx`（=cf(99)）的独立转换与 run 自身 in-loop 转换 `home/runs/r35_sprint_sn1/ts_eval/ckpt-24756224/policy.mlp.{json,bin}` **逐字节一致**（同 source_onnx_sha256 `158fa816…`）—— 验收路径（直接转换 ckpt-N.onnx）与 kit 自身对该 ckpt 的转换字节级等价。
- 评估调用契约：`eval_ts.py --program programs/sprint-fast.json --challenge sprint --policy run=<mlp.json> --seeds 8-11` bit-exact 复现 golden finish_t（2.315694341642163 / 2.2864238239935024 / 2.3475000395435095 / 2.2985210530435523）。

### 1.3 checkpoint 序列闭式与无修剪

- 周期 ckpt 的会话步数 = **`cf(k) = ceil(k×250000/8192)×8192`**（8192 = n_envs×ROLLOUT_STEPS 迭代粒度；ckpt 在首个 ≥ k×250k 的迭代边界落盘）。**逐点验证**：sn1 全部 102 个、sn3 全部 181 个周期 ckpt 与闭式一致（sn3 仅 deadline save 45,359,104 不匹配）。
- **无修剪**：sn3 run dir 保留全部 182 个 ckpt（train.py/lab/learn.py 无 ckpt 删除路径）。
- 每个 run 的**最后一个 ckpt = deadline save**（末步权重，run 特异，非周期 ckpt）。sn1 实证：ckpt-25591808.onnx 的 mlp 转换与官方 export（源=policy.onnx）的 **.bin 逐字节一致** —— 两 onnx 文件仅序列化不同，**权重相同**。
- **自动 export 不是验收路径**：train.py 收尾自动 export 按 select 模式取权重（本配置 dry-run 实证：select=best → 导出 TS 最佳 ckpt-1753088；sn3 旧 run 导出 policy.onnx）—— 无论哪种都**非验收工件**；验收工件必须显式取周期 ckpt 文件（§4）。

### 1.4 STEP_OFFSET = 0

`--init submissions/r38_sprint_sn3/last.pt` 的 `run_steps=None` → 新 run `STEP_OFFSET=int(None or 0)=0`（dry-run 实证：ckpt 名 1753088 / 2162688 = 会话步数）。**T1 工件 = `home/runs/t1-<arm>/ckpt-<N>.onnx`，无 offset**。发射时仍以 run stats 复核 offset==0。

---

## 2. dry-run 实测与 N 预注册

### 2.1 dry-run 命令（已执行，工件弃用）

```
.venv/bin/python train.py --config configs/sprint/sn_chain.py --label t1-dryrun \
  --init submissions/r38_sprint_sn3/last.pt --seed 1201 --minutes 5
```

与正式 run 完全同 flags（含 in-loop TS eval），唯一差异 `--minutes`。结果：2,162,688 env steps，median 7430 steps/s，9 条 ts_eval 记录全部 16/16 finished（home/runs/t1-dryrun/）。

### 2.2 N 预定公式（发射前预注册）

- R = dry-run 最后一条 ts_eval 记录的 rate = `steps / (train_elapsed_s/60)`（含 deadline 开销的预算速率）。
- N_target = R × 20 × 0.90（10% 截断裕度，E06 §6「dry-run 预定预算内可完成的共同训练步数」）。
- **N = 最大的 cf(k) ≤ N_target**（cf 见 §1.3；ckpt 落在 8192 量化边界，非 250k 整倍数）。

### 2.3 实测值（N 预注册，commit 时点冻结）

| 量 | 值 |
|----|----|
| dry-run 最后记录 | steps=2,162,688，train_elapsed_s=302.1 |
| R | **429,531 steps/min**（记录级 rate 稳定于 429k–473k/min） |
| N_target = R×20×0.90 | 7,731,558 |
| cf(30) / cf(31) / cf(32) | 7,503,872 / **7,757,824** / 8,003,584 |
| **N（预注册）** | **7,503,872**（= cf(30)；cf(31)=7,757,824 > N_target=7,731,558，故不取） |
| 到达时刻 N/R | 17.47 min（裕度 12.6% > 10% 设计值） |
| 工件 ckpt | `home/runs/t1-<arm>/ckpt-7503872.onnx`（STEP_OFFSET=0） |
| G1 记录 | `home/runs/t1-<arm>/ts_eval.jsonl` 中 `steps==7503872` 的记录 |

注：速率依据为 dry-run 自身记录（R=429,531 steps/min）。**事后校准（2026-12-10，T1 结果后；N=7.5M 不变）**：① sn1 历史「25.6M/20min」(~21.3k steps/s) 与今日 A1 (~16.1k/s)、B1 (~28.0k/s) 同量级，**非** resume/旧 kit 计数 artifact；steps/elapsed 与显示 sps 的差异是普遍的（A1 亦存在：avg 16.1k vs median 27.2k），非 sn1 特有。② 真因是**run 间速率方差**（今日同配置三 run 跨 ~3.9×：7.2k/16.1k/28.0k steps/s），dry-run 恰测得最低值（其曲线减速 473k→429k/min，非「漏掉加速段」）；最可能污染源是 agent 自身在生成密集窗口的 LM Studio 推理竞争。③ **后果**：N=7.5M 是保守（欠训练）操作点。④ **E09 指令**：N 不得由单次短 dry-run 定——需重复测量或取保守下界 + 更宽裕度，并控制测量窗口的推理竞争。

---

## 3. 运行顺序与命令（4 臂）

顺序（E06 §6）：**A1→B1（seed 1201）、B2→A2（seed 1202，相反顺序）** 以减热态/顺序系统偏差。**串行，一次一个**；训练期间**不另起任何仿真**；`resume=False`（崩溃则 fresh 重跑该臂并记录）。

```
# A1：KL 0.01，seed 1201
.venv/bin/python train.py --config configs/sprint/sn_chain.py --label t1-a1 \
  --init submissions/r38_sprint_sn3/last.pt --seed 1201 --minutes 20
# B1：KL 0.03，seed 1201
.venv/bin/python train.py --config configs/sprint/sn_chain.py --label t1-b1 \
  --init submissions/r38_sprint_sn3/last.pt --seed 1201 --minutes 20 --set DESIRED_KL=0.03
# B2：KL 0.03，seed 1202
.venv/bin/python train.py --config configs/sprint/sn_chain.py --label t1-b2 \
  --init submissions/r38_sprint_sn3/last.pt --seed 1202 --minutes 20 --set DESIRED_KL=0.03
# A2：KL 0.01，seed 1202
.venv/bin/python train.py --config configs/sprint/sn_chain.py --label t1-a2 \
  --init submissions/r38_sprint_sn3/last.pt --seed 1202 --minutes 20
```

每臂发射前断言：resolved config 与 A 臂唯一差异为 `DESIRED_KL`（G0 沿 E04，经 stats.json overrides 逐臂复核）；STEP_OFFSET==0。

---

## 4. checkpoint 落盘与选择机制

- **主验收工件固定**：`home/runs/t1-<arm>/ckpt-7503872.onnx`（会话步数 N=7,503,872）。周期 ckpt 无修剪（§1.3），N ≤ run 末步数 ⇒ 工件必存在。
- **无选模**（E06 §7）：工件固定为 N，不做任何 checkpoint 选择；自动 export `submissions/t1-<arm>/`（policy.onnx=deadline 权重）仅取证，不参与验收。
- **重跑规则**：某臂预算耗尽未到 N（末步数 < N）→ 该臂 fresh 重跑一次（+20 min，记录）；再缺 → 该对 operational abort，不赋六态。
- **探索性中间 ckpt 比较**（5/10/15 min 附近）：只准用预声明 **VAL 池 seeds 40-71**（与 8-39、100-115 不相交），单独报告，非确认性。
- **不得**在 seed 1201 失败后换训练 seed（E06 §7）。

---

## 5. 打包与评估配方（已验证）

每臂训练结束后（训练期不并行评估）：

```
ARM=t1-<arm>; OFF=0; N=7503872
mkdir -p home/evals/$ARM/pack
# 1) 工件转换（内置容差自检 + --check TS 侧校验）
.venv/bin/python tools/to_mlp.py home/runs/$ARM/ckpt-$((OFF+N)).onnx \
  home/evals/$ARM/pack/policy.mlp.json --check
# 2) G2–G6 数据：训练 env 回放（验收读取源，§1.1）
.venv/bin/python tools/m0_replay.py --submission home/evals/$ARM/pack \
  --config configs/sprint/sn_chain.py --seeds 8-39 --json home/evals/$ARM/m0.json
# 3) G1：读 home/runs/$ARM/ts_eval.jsonl 中 steps==N 的记录（expect finished==16/16）
#    注意：in-loop TS eval 在长 run 可能跳过部分 ckpt（sn3 实证：182 ckpt 仅 60 条记录），
#    G1 记录非按构造必存 —— 以下补充评估是必要路径，非例外：
#    缺失或不全 → 补充评估（记录为补充）：
.venv/bin/python tools/eval_ts.py --program programs/sprint-fast.json --challenge sprint \
  --policy run=home/evals/$ARM/pack/policy.mlp.json --seeds 100-115 \
  --out home/evals/$ARM/ts100 --videos none
```

- `m0_replay --submission` 只读 `<dir>/policy.mlp.json`（pack dir 即可）；JSON 结构 `episodes[].{seed, splits{start/accel/cruise/finish{boundary_m,t_at,zone_s}, total_t, finished}, falls(list), ...}`。
- 读取量映射：G2=Σ`len(falls)`==0 ∧ `splits.finished` 32/32；G3=`splits.start.zone_s` 均值；G4/G5=`splits.total_t` 配对；G6=`splits.total_t` 双口径均值。
- sn3 基线（G6 参照，已落盘）：home/evals/t1-sn3-m0.json — all32=2.321875，best16=2.308750，start=0.8200，0 falls，32/32。

---

## 6. replay 配对脚本规格：`tools/t1_paired_replay.py`

输入：`--pair <seed>:<a-arm>:<b-arm>`（arm=标签，读 `home/evals/<arm>/{m0.json,ts_eval 来源}` 与 `home/runs/<arm>/`）、`--sn3-ref home/evals/t1-sn3-m0.json`、`--n 7503872`、`--out <dir>`、`--g8 <pass|fail|unknown>`（默认 unknown，E08 正式化前置位）。

判定顺序（硬门先行，E06 §8.3）：

1. **seed 断言**：每臂 m0.json 的 seeds 8-39 各恰一次，无缺无重。
2. **G1**（硬）：`home/runs/<arm>/ts_eval.jsonl` 存在 `steps==N` 记录且 `finished==16`（n==16）。缺失/不全 → 报 MISSING（操作者跑 §5.3 补充评估后重跑脚本）。任一臂 fail → `FAIL_STABILITY`。
3. **G2**（硬）：每臂 Σ`len(falls)`==0 ∧ 32/32 `finished`。一对中任臂 fail → `FAIL_STABILITY`；依 E06 §7 可停第二对，**记录为筛查失败**。
4. **逐训练 seed j**（1201：A1 vs B1；1202：A2 vs B2）：`d_i = total_t_B,i − total_t_A,i`（DNF→30 s，E05；G2 通过时不应出现）。
   - **G4**：Δ_j = mean(d) ≤ **−0.010 s**（两 seed 各自成立）。
   - **G5**：Δ_j ± **2.0395**·s_d/√32 的**上界 < 0**（Student t，n=32，双侧；t_{0.975,31}=2.0395 为预注册常量，**禁 bootstrap**，E06 §2）。
5. **G3**：每 B 工件 `splits.start.zone_s` 均值 < **0.810 s**（逐 seed 判，§7 裁定；池化均值同报）。
6. **G6**：逐训练 seed，B 的 total **双口径**（all32 均值 + 最快 16 均值）相对 A_j 及 sn3-ref **非劣效**，容差 **5 ms**：`B ≤ ref + 0.005` 对两参照、两口径均成立。
7. **六态**（§7 状态机）。

输出：`verdict.json`（全部门禁逐 seed 明细 + 配对差表）+ `report.md`。阈值常量硬编码于脚本头部（引 E06 v1.2），不提供 CLI 覆盖。

---

## 7. 六态状态机（E06 §5/§8 操作化）与发射前裁定

```
G1 或 G2 fail（任一臂）            → FAIL_STABILITY（停；第二对可停，记录筛查失败）
否则 per_j = G3_j ∧ G4_j ∧ G5_j：
  per_1201 ∧ per_1202：
    g8 = pass → PASS_PERFORMANCE_AND_MECHANISM*
    g8 = fail → PASS_PERFORMANCE_ONLY
    g8 = unknown → 按最接近分支报告并注记「G8 未评估（E08 待）」
  恰一 seed per_j                 → INCONCLUSIVE_REPLICATION
  两 seed 均 ¬per_j：
    机制分离形成（G8 判据 1-2 可观测：LR 地板驻留 / LR 中位分离）
                                  → FAIL_LOCAL_HYPOTHESIS（禁升 PHYSICAL_PLATEAU）
    否则                          → INCONCLUSIVE_INTERVENTION
```

\* **G6 边缘裁定（发射前，引 E06 §3 分区联判）**：两 seed 均过 G3–G5 但 G6 fail → 保留性能状态（按 G8 分支），**强制注记「G6 不过 → 不选为战役胜者，G7 未全满足」**。E06 §3 明许「可保留起步机制证据，但不得选为战役胜者」；六态词表不变，子门禁注记随 verdict 输出。

**G3 操作口径（发射前澄清）**：G7 要求两 seed 各自复现 G1–G6 → G3 逐训练 seed 判（各 B 工件 start 区均值 < 0.810），池化均值同报。

**G8 置位**：E07 阶段 G8 为 provisional（`--g8` flag + log.jsonl LR 统计辅助输出：后半程 lr_a_mean 中位数/驻留、B/A 比值）；正式字段清单与判读归 E08。

---

## 8. 预算与纪律

- 训练 4×20 = **80 min**（E08 预算口径）+ dry-run 5 min（已耗）+ 评估 ≈ 15 min（m0_replay ~6 s/臂 ×4、G1 补充视情）。
- 纪律：训练期间不另起仿真；**勿 `--publish-weights`**；不重复提交同一工件；阈值冻结（K53）；commit 用 eval commit namespace。
- 异常停止条件与遥测字段清单 → **E08**。

---

## 9. 证据与工件（2026-12-10）

| 证据 | 位置 |
|------|------|
| sn3 训练 env 基线（G6 参照） | `home/evals/t1-sn3-m0.json`（0 falls，32/32，all32=2.321875，best16=2.308750，start=0.8200） |
| sn3 TS sim 辅助基线（G2 读取源否决证据：21 falls） | `home/evals/t1-sn3-ref/summary.json` |
| m0_replay 确定性（bit-exact 重跑） | `/tmp/t1_e2e/sn3-m0-rerun.json` vs 上者 |
| dry-run（N 测量源，工件弃用） | `home/runs/t1-dryrun/`（ts_eval.jsonl 9 记录、ckpt、stats） |
| 转换 byte-identical 复现 | `/tmp/t1_e2e/policy_official.mlp.{json,bin}` vs `submissions/r35_sprint_sn1/policy.mlp.*` |
| 评估契约 bit-exact（golden seeds 8-11） | `/tmp/t1_e2e/eval/summary.json` vs `home/evals/sn1_839_supp/summary.json` |
| ckpt 闭式验证（sn1 102 点 + sn3 全部 181 点） | 本文 §1.3（脚本可复算） |
| ckpt 转换 golden（与 in-loop 转换 byte-identical） | `/tmp/t1_e2e/ckpt99.mlp.*` vs `home/runs/r35_sprint_sn1/ts_eval/ckpt-24756224/policy.mlp.*` |
| deadline save == policy.onnx 权重（.mlp.bin byte-identical） | `/tmp/t1_e2e/policy.mlp.bin` vs `submissions/r35_sprint_sn1/policy.mlp.bin` |