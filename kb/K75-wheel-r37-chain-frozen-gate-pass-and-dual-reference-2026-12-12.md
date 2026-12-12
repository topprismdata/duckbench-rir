# K75 · Wheel r37 链：冻结门 G2 通过、G3-H 方向门通过、**G3-F 方向门失败**；E0 对照有效性经三条独立证据复核（2026-12-12）

> 证据等级：**MEASURED**（全部读数来自官方 CLI `simulate wheel` 的原始 panel JSON；配对统计由
> `r37_wheel_theta/g3_stats.py` 从 panel 逐种子重算，与 `g3_panels.py` 的实现路径不同，两条路径给出一致数字）。
> 本篇是 wheel r37 链的入册记录，运行原始记录见
> [`r37_wheel_theta/E1E2-CHAIN-RESULT.md`](../r37_wheel_theta/E1E2-CHAIN-RESULT.md)，
> 配对统计见 [`g3-panels/paired_stats.json`](../r37_wheel_theta/g3-panels/paired_stats.json)，
> 代码代次审计见 [`evidence/runtime_drift_audit.json`](../r37_wheel_theta/evidence/runtime_drift_audit.json)。
>
> **本轮未收口**：`kb/SOP-round-close-gpt-2026-12-12.md` §1 要求每轮有新读数即做一轮 GPT 总结讨论并入册裁决；
> 本轮未发起该讨论 ⇒ 按 §4 记显式欠账（`DEC:wheel:r37:gpt-round-debt`），本篇只登记**非收口事实**。

## 0. 本篇回答什么

1. 链的冻结门 G2（seeds 8-39）**过没过**？→ **过**（主候选 ckpt-75005952，Δ̄ −0.1169 s）。
2. G3 泛化顺序（H 128-191 → F 256-319 → TS 末测）走到哪一步、裁决如何？
   → **H 方向门 PASS**（Δ̄ −0.3594 s）；**F 方向门 FAIL**（Δ̄ **+0.2463 s**，候选在 F 池更慢）；
   TS 末测作回归检查（E2 5.3575 / 15-16 vs E0 5.36 / 16-16，E2 名义快 0.0025 s 但均值差 0.80 s、尾部多 1 DNF）。
3. 双参照第二腿（E2 vs **匹配步数** E0）在 S 池上是什么读数？→ Δ̄ −0.0688 s：方向对、两法 CI 均排除 0，
   但 |Δ̄| 0.0688 < 0.084 s 门槛 ⇒ 未达实质门槛，按协议只并报不作判据。
4. 原始 E0 是不是有效对照？→ **是**（此前一版按「字节不同 ⇒ 参照无效」下结论，已被本轮证据推翻，见 §4）。

## 1. 冻结门 G2（seeds 8-39，32 配对，best-16-of-32，DNF=15 s，参照 bg_212）

口径不变：decision metric = 确定性 local eval（seeds 8-39，best-16-of-32）；TS 100-115 只是开发/选择池。

| 候选 | 选出来源 | best-16-of-32 | 完赛 | worst | 配对 Δ̄ | t95CI（精确 t） | bootstrap95CI | 更快 | 门 |
|---|---|---|---|---|---|---|---|---|---|
| **ckpt-75005952**（G2 主候选，75M 终点） | §6.5 预注册 | **5.2112** | 32/32 | 5.98 (s14) | **−0.11688** | **[−0.2010, −0.0327]** | [−0.2044, −0.0481] | 27/32 | **PASS**（Δ̄ ≤ −0.084 且 CI upper < 0） |
| ckpt-41500672（旧规则 select-best） | TS 池 kit select-best | 5.1113 | 32/32 | 6.66 (s14) | −0.12313 | [−0.1983, −0.0480] | [−0.1925, −0.0494] | 26/32 | 并列登记（不换候选） |
| ckpt-25755648（§6.5 稳健资格门冠军） | TS 池 | 5.1787 | 32/32 | **7.96 (s28)** | **+0.02813** | [−0.1637, +0.2200] | [−0.1306, +0.2325] | 21/32 | **未过**（TS 池选出的冠军在门池更慢且尾部更差 ⇒ 选择偏置） |

- 参照 bg_212（r17_w741 ckpt）自校验：best-16-of-32 **5.2812** / 32-32 / worst 7.12 (s14)，与冻结标定逐位一致。
- 同一候选在两次独立 CLI 会话（20261212-121652-722c4f 与 20261212-123924-2b0672）逐种子**完全相同** ⇒ 评测确定性。
- 并列登记不改候选：§6.5 冠军在门池反向 ⇒ TS 池选择**不可**替代冻结门；旧规则 select-best 与新规则冠军必须同池并列登记。

## 2. 双参照第二腿：E2 vs **匹配步数** E0（同池并报，不作门判据）

参照 = 原始 E0 的 **ckpt-75005952.pt**（步数 75,005,952，与链终点**逐位同**步）。
注意：E0 自己的 kit select-best 是**另一个 ckpt**（51257344，5.2525 s，15/16，见 `E0-ACCEPTANCE.md` §3/§4）；
5.36 s 是 E0 **终点**的读数，不是 E0 的最好读数 —— 本腿用的是终点（匹配步数）件。

| 腿 | 池 | n | Δ̄ | t95CI | bootstrap95CI | 更快 | DNF | 裁决 |
|---|---|---|---|---|---|---|---|---|
| 第二腿 | 8-39 | 32 | **−0.06875** | [−0.1238, −0.0137] | [−0.1200, −0.0175] | 24/32 | 双方无 | 方向对、两法 CI 排除 0，但 **|Δ̄| 0.0688 < 0.084 s** ⇒ 未达实质门槛，并报不作判据 |
| G3-H | 128-191 | 64 | **−0.35938** | [−0.7681, +0.0494] | [−0.8144, −0.0456] | 47/64 | 参照 DNF@130 | **方向门 PASS**（Δ̄ < 0） |
| G3-F | 256-319 | 64 | **+0.24625** | [−0.2783, +0.7708] | [−0.2400, +0.7887] | 40/64 | 候选 DNF@287,@309；参照 DNF@262 | **方向门 FAIL**（Δ̄ > 0） |

- H 腿：方向门（Δ̄ < 0）**PASS**；t-CI 上界 +0.0494 含 0、bootstrap 上界 −0.0456 不含 0 ⇒ **两个读数并列披露，不合并叙述**。
- H 腿 DNF 记账：参照 seed 130 未完赛记 15 s，对 Δ̄ 贡献 **−0.1528**；剔除该种子后 Δ̄ = **−0.2098**（方向不变）。
- F 腿：候选在 F 池**更慢**（Δ̄ +0.246 s）。剔除参照 DNF 种子后 Δ̄ = **+0.3813** ⇒ 不是单个 DNF 造成的翻转。
  两法 95% CI 都含 0 ⇒ 区间宽度如实报告，不据此声称「显著变慢」，但方向门按协议就是 Δ̄ < 0 ⇒ **FAIL**。
- **协议顺序**：`P0-FREEZE.md` §G3 规定 G2 通过后按 H → F → TS 固定顺序，H FAIL 则不得访问 F。
  本轮 H PASS ⇒ F 合法访问；F FAIL ⇒ 该链在 F 池不泛化，**不得**用 F 的结果回头调整后再称独立确认。
- TS 末测（回归检查，非独立泛化）：E2 终点 5.3575 s / 15-16（均值 6.3013、worst 15.0），E0 终点 5.36 s / 16-16（均值 5.4975、worst 5.92）。
  E2 名义快 0.0025 s，但**均值差 0.80 s 且尾部多 1 个 DNF** ⇒ TS 与 F 的读数同向（尾部更差），与 S/H 的优势不同向。

## 3. 本轮未动的门与欠账

- G1（θ 排程 / washout 观测）未跑。
- 无排位提交（未消耗官方额度）。
- **GPT 收口欠账**：`DEC:wheel:r37:gpt-round-debt`。本篇只登记非收口事实；台账行按「未收口」记。
- E0 重建（`r37_wheel_e0_rebuild`）**已跑完**（13:48:22Z 结束，exit 0，charged 4981.9 s，steps 75,153,408，
  ckpt 300 个，ts_eval 99 行，learner mlx / fallback null，watcher 在首个 ≥75M 稳定 ckpt 处 kill）：
  其价值是**同配方 provenance 复现 + 同代码匹配步数参照**，两条 ts_eval 曲线逐位相同（§4）；
  第二腿与 G3-H/F 三腿已以其匹配步数件重跑，读数与 §2 一致（见 §4 与 `r37_wheel_theta/E1E2-CHAIN-RESULT.md` §8d）。

## 4. E0 对照的有效性：三条独立证据（**更正前一版结论**）

前一版本篇按「E0 与链的运行时源码字节不同 ⇒ 原始 E0 不是同代码对照 ⇒ 只能作旁证」下结论。
**该结论被本轮证据推翻**：字节确有差异，但每处差异对本轮路径**惰性**，且重建逐位复现了原始 E0 的训练曲线。
`evidence/runtime_drift_audit.py`（读本仓内证据文件，可复算）给出：

**Q1 到底哪些运行时文件不同**：两次 run 各自 `kit_files.json` 的**共有 66 个**键里 **63 个逐位相同**，
**3 个不同**：`duck_rl/env.py`（`0530cd4e…`→`dfb93e35…`）、`lab/learn.py`（`553dbb09…`→`c9ca0382…`）、
`train.py`（`549b412d…`→`78bb2bf9…`）。另有 **55 个 `tools/*` 只在链的 manifest 里登记**（E0 之后新增），
**不是共享文件的漂移**。

**Q2 每处差异对 baseline 路径是否行为**：E0 运行期字节**可从 git 历史恢复**（兄弟克隆是同一 repo 的 worktree）：
`duck_rl/env.py` @ `b802e37ffc`、`lab/learn.py` @ `c7dffa9db6`、`train.py` @ `df0bf80236`，
恢复出的 blob 摘要与 E0 manifest 记录的摘要**逐位一致**。逐 hunk diff：

| 文件 | 差异 | 对本轮路径的行为 |
|---|---|---|
| `duck_rl/env.py` | 6 行：新增 `self._substep_hook = None`（默认 None）+ 一处 `if self._substep_hook is not None:` 调用 | **惰性**：默认 None ⇒ 走 stock 行为，只服务 replay 观测 |
| `lab/learn.py` | 11 行：新增 `ckpt_from_start=False` 形参与门控 `if ckpt_from_start or (final_from is not None and trained >= final_from)` | **惰性**：baseline 无 curriculum ⇒ `bool([])=False` ⇒ 与原门控同路径 |
| `train.py` | 6 行：`curriculum=getattr(cfg_mod,"CURRICULUM",[])`、`final_curriculum=not move.curriculum`、`steps=getattr(cfg_mod,"CHAIN_STEPS",None)`、`ckpt_from_start=bool(move.curriculum)` | **惰性**：baseline config 无 CURRICULUM/CHAIN_STEPS ⇒ `[]` / `not []=True`（= 原硬编码值） / `None`（= 原默认） ⇒ 同路径 |

⇒ 与 `E0-ACCEPTANCE.md` §2 的当日结论一致（θ patch 对 E0 零影响：baseline 逐位同路径，`test_theta_chain.py` 87/87）。

**Q3 重建是否逐位复现原始 E0 的训练曲线**：重建与原始 E0 同配方（config `baseline.py`、seed 741、init
`r17_w741/ckpt.pt`），两条 `ts_eval.jsonl` 在**共同的 35 个步数点上逐位相同**（result / finished / mean / worst 四项全等，
max |Δresult| = **0.0**），且两者的 kit select-best 同为 `ckpt-51257344`、读数同为 **5.2525 s**（15/16）。
⇒ 代码差异**没有改变轨迹**：原始 E0 仍可作对照。重建另产出与链终点**同步数**的 `ckpt-75005952`
（字节不同 —— 训练态序列化含非确定性元数据，**曲线才是行为判据**），用作 §2 三腿的同代码匹配步数参照。

**结论**：原始 E0 **是有效对照**（协议要求的「E0 匹配步数参照」），第二腿与 G3-H/F 三腿的判据按 §2 给出；
换成重建 E0 作参照时三腿读数**逐 seed 相同**。
重建的价值是**同配方的 provenance 复现**与**同代码匹配步数参照**，不再是「判定旧对照无效」的前提。

## 5. 复现配方

```bash
# 冻结门腿（参照 bg_212）—— 官方 CLI，隔离 HOME，禁上传
duck-rl/.venv/bin/python r37_wheel_theta/g3_panels.py \
  --ckpt duck-rl/home/runs/r37_wheel_chain/ckpt-75005952.pt --label e2_endpoint \
  --ref-ckpt duck-rl/submissions/r17_w741/ckpt.pt --ref-label bg_212_baseline --ref-kind baseline \
  --pools S --out-dir /tmp/g3_probe3

# 第二腿 / G3-H / G3-F（参照原始 E0 的匹配步数件）—— 并报
duck-rl/.venv/bin/python r37_wheel_theta/g3_panels.py \
  --ckpt duck-rl/home/runs/r37_wheel_chain/ckpt-75005952.pt --label e2_endpoint \
  --ref-ckpt /Users/guohongbin/1-Projects/duckbench-rir/duck-rl/home/runs/r37_wheel_e0/ckpt-75005952.pt \
  --ref-label e0_orig --ref-kind e0 --pools S,H,F --out-dir /tmp/g3_probe2

# 独立重算配对统计（scipy 精确 t 分位数，与 g3_panels.py 的实现路径不同）
python3 r37_wheel_theta/g3_stats.py        # -> r37_wheel_theta/g3-panels/paired_stats.json

# 代码代次审计（Q1/Q2/Q3，全部读本仓内证据文件）
python3 r37_wheel_theta/evidence/runtime_drift_audit.py
```

## 6. 失效条件（何时本篇的结论要重开）

- **同代码复核已完成**（2026-12-12）：重建 E0 的匹配步数件 `ckpt-75005952`（与链终点同步数）已用作第二腿与
  G3-H/F 三腿的参照，读数与 §2 **逐 seed 相同**（对照 §4 Q3 曲线逐位复现）⇒ 本篇的对照结论成立。
  若日后重建曲线不再逐位相同（换配方、换代码或换 RNG 流），§4 的 Q3 结论作废、三腿需重跑。
- 若重建的 TS 100-115 不能复现原始 E0 的 5.36 / 16-16 ⇒ 同配方不成立，§4 的 Q3 结论作废。
- 冻结门阈值（0.084 s）与池（8-39 / best-16-of-32 / 128-191 / 256-319）是 P0-FREEZE 冻结值，改动即新协议。
- G3-F FAIL 之后**不得**用 F 的读数回头调参再称独立确认（协议 §G3 明文）；换配方即新的一轮，须重新预注册。
