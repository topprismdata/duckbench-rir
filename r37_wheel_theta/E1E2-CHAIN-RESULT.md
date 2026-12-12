# E1/E2 链跑记录 — r37_wheel_chain

- 状态:**链干净完成并登记**;TS-best ckpt-41500672(15/16);资格门冠军 ckpt-25755648(16/16,Δ−0.1375 vs 基线);G1/G2 未做(后续阶段)
- 日期:2026-12-12 · 执行 agent · 数据源:`duck-rl/home/runs/r37_wheel_chain/{summary.json,status.json,ts_eval.jsonl}` + `duck-rl/submissions/r37_wheel_chain/`(权威)
- 判据:DESIGN-E1E2.md 链契约(E0 验收 PASS → 链发射)+ SOP 收尾四步

## 1. Run 完整性

| 项 | 值 | 判定 |
|---|---|---|
| config | configs/wheel/theta_chain.py | ✓ |
| init | submissions/r17_w741/ckpt.pt(summary.json init 字段) | ✓ |
| seed | 741 显式 | ✓ |
| steps | 75,005,952 = 9156×8192 精确;stopped_by="steps"(自停,无 watcher kill) | ✓ |
| train_s / sps | 4,930.7 s → 15,212 sps(带内 13.2k–21.1k) | ✓ |
| 进程 | status.json:state=done,exit_code=0,pid 30763(10:10:31Z→11:33:32Z) | ✓ |
| TS evals | 99 条(stage 0–98,ts_eval.jsonl 99 行) | ✓ |
| kit / CLI | 1.31.2 / 0.3.87(duckbench-kit.json) | 登记 |
| ledger | 行 345:r37_wheel_chain 4980.3 s,end=exit,run 30763-1797070231916 | ✓ |

## 2. 1:1 步数登记(E0 ↔ 链)

E0 = 75,235,328;链 = 75,005,952;差 229,376 = **0.306% ≤ 0.35% → PASS**。链 vs N=75M:+5,952(+0.0079%)。

## 3. Export 身份

- ckpt.pt sha256 `b989e2a599a0c7ada3036b024177dc5a52e30b0c7f1591cbf0be36199eeba120` == ckpt-41500672.pt(TS-best)。
- last.pt sha256 `4416e0ad2879b6868b6d94d8633a04c7299b7441aa06795248a8ccfa1991c52b` == ckpt-75005952.pt(**禁用**,仅登记)。
- submission.json:duck-strategy/1,wheel v2,world `fbe4f497…`,pin `mv_77d03d9cbfbc`,kit 1.31.2,seed 741,init r17_w741。

## 4. select-best(冻结规则 rank_key=[-result],99 行)

**ckpt-41500672**(stage 57,frac 0.5533,E1-c θ*=29°):

- result **5.1475 s** = best-8-of-16 统计(仅排序用;SOP 禁报 best-half)。
- 全分布:mean **5.9675** / median 5.36 / min 5.04 / worst 15.0 / **15/16,DNF=seed 104**。
- per-seed:100:5.04 101:5.14 102:5.14 103:5.30 104:15(DNF) 105:5.08 106:5.22 107:5.78 108:5.42 109:5.56 110:5.04 111:5.42 112:5.80 113:5.44 114:5.22 115:5.88。
- last vs best:5.3575 vs 5.1475(gap 0.21);last.pt 禁用已遵守。

## 5. 资格门(select_best_scan.py,仅 16/16)

eligible **72/99**;冠军 **ckpt-25755648**:result 5.1825 / mean 5.3575 / worst 5.86 / **16/16**,Δ vs 基线 r17_w741(5.32)= **−0.1375 → IMPROVED**;ckpt 文件在。Top2 ckpt-42754048(5.185,16/16)。

## 6. 边界登记(6 边界,300 ckpts,overshoot ≤8192 全 ✓)

| 边界 | 实际 ckpt | overshoot | result | mean | finished | stage |
|---|---|---|---|---|---|---|
| 15M | 15007744 | +7744 | 5.42 | 5.5775 | 16/16 | 20 |
| 30M | 30007296 | +7296 | 5.2225 | 5.4512 | 16/16 | 41 |
| 45M | 45006848 | +6848 | 5.2525 | 5.4087 | 16/16 | 62 |
| 60M | 60006400 | +6400 | —(无 TS eval) | — | — | — |
| 67.5M | 67502080 | +2080 | 5.2775 | 5.5013 | 16/16 | 90 |
| 75M | 75005952 | +5952 | 5.3575 | 6.3013 | 15/16 | 98 |

## 7. 边界轨迹

5.42(15M)→ 5.2225(30M)改善 → 中段平台 5.2525–5.2775(45M–67.5M)→ **5.3575(75M)washout 终局回退**(较 30M 谷回退 0.135 s)。回退属 G1(θ 排程/washout)领域,本轮不处理。

## 8. 官方 CLI TS eval(冻结 seeds 100–115)

- 命令:`node <kit-cli> simulate wheel duck-rl/submissions/r37_wheel_chain/submission.json --seeds 100-115 --json`(exit 0)。
- run **20261212-115643-318bc6** · wall 1.7 s / cpu 7.494 s。
- result **5.147**(best-8-of-16,ranked_by 明示)· finished **15/16** · worst seed 104(0.634 turns,2 falls)。
- **per-seed 时间与训练内 ts_eval(ckpt-41500672)逐一相同**——确定性复现,MLX 与 onnx 推理路径无发散。
- 103/105/106 finish 后有跌倒(12–14 s),不影响 finish 判定。
- practice run 上传至 player 页面(无 DUCKBENCH_HOME 登录;非榜单提交)。
- 工件:`r37_wheel_theta/cli-eval-20261212-115643-318bc6.json`。

## 8b. 同 CLI 匹配评测(资格门冠军 vs 链起点)

- 方法:两枚 ckpt 均用 `duck-rl/tools/to_mlp.py` 转 policy.mlp.json(转换校验 numpy vs torch 9.54e-07 / vs onnx 1.79e-06,tol 3.5e-04 OK),配链同款 program(vx 0.19 run + recover),同一官方 CLI、同一冻结 seeds 100–115。
- 基线 r17_w741(链起点):run **20261212-121057-bf4898** · result **5.32** · **16/16** · mean 5.4562 / median 5.48 / min 5.2 / worst 5.74(seed 104)。
- 资格门冠军 ckpt-25755648:run **20261212-121012-e5faff** · result **5.183**(扫描值 5.1825)· **16/16** · mean 5.3575 / median 5.34 / min 5.04 / worst 5.86(seed 112)。
- 配对差(冠军 − 基线):result **−0.1370** · mean **−0.0987** · median **−0.1400** · min **−0.16** · worst **+0.12**(最差种子变差,换来无 DNF)。
- 链导出件(ckpt-41500672)对基线 result −0.1730 但 mean **+0.5113** —— seed 104 DNF(记 15 s)且 kit result 为 best-8-of-16 统计;**稳健口径的冠军是 ckpt-25755648**。
- 工件:`r37_wheel_theta/cli-eval-20261212-121012-e5faff-champion.json` · `r37_wheel_theta/cli-eval-20261212-121057-bf4898-baseline.json`。

## 8c. 冻结门 G2(seeds 8-39,32 配对,best-16-of-32)

- 口径:**decision metric = 确定性 local eval(seeds 8-39,32 seeds,best-16-of-32,DNF=15 s)**(P0-FREEZE §4/§5 + docs/P0-freeze-2026-12-01.md);100-115 只是开发/选择池,上两节的 Δ 不作成绩。
- 方法:官方 kit CLI `simulate wheel <submission> --seeds 8-39 --json`(0.3.87 / kit 1.31.2);三枚策略同一 program(vx 0.19 run + recover)+ `to_mlp.py` 转换(numpy vs torch ≤1.19e-06,numpy vs onnx ≤2.24e-06,tol 3.5e-04 OK);pin = `mv_`+sha256(policy.mlp.bin)[:12](与 kit 校验一致)。三次均带 `DUCKBENCH_NO_UPLOAD=1`(JSON `on_site: no`,未上传)。
- **参照 bg_212(baseline r17_w741)**:run 20261212-121546-8fa75b · best-16-of-32 **5.2812** / kit result 5.281 / 32-32 / worst 7.12(seed 14)——与冻结标定 bg_212 = 5.281 s、worst 7.12 s @ seed 14 **逐位一致**,协议口径复现。
- **G2 主候选 = 75M 终点 ckpt-75005952**(§6.5 主候选):run 20261212-121652-722c4f · best-16-of-32 **5.2112** / 32-32 / worst 5.98(seed 14)。
  - 配对 Δ(候选−参照,32 全配对,DNF=15 s):**Δ̄ = −0.1169 s**;paired-t 95% CI **[−0.2010, −0.0327]**(upper < 0 ✓);bootstrap 95% CI [−0.2044, −0.0481](10k,seed 20261212);快于参照 **27/32**、慢 4/32。
  - 判据:Δ̄ ≤ −0.084 s ✓(−0.1169);95% CI upper < 0 ✓(−0.0327)→ **G2 PASS**。
  - best-16 单报:**5.2112 vs 5.2812 → −0.0700 s**。
- **§6.5 稳健资格门冠军并列登记**(ckpt-25755648,TS 池选出;S 池一次性评,不据 S 选参照):run 20261212-121710-61e84a · best-16-of-32 **5.1787** / 32-32 / worst **7.96(seed 28)**;配对 Δ̄ = **+0.0281 s**(paired-t 95% CI **[−0.1637, +0.2200]**,含 0;bootstrap [−0.1306, +0.2325])→ **未过 G2**;best-16 单报 −0.1025 s。
  - **选择偏置实证**:该 ckpt 在 TS dev 池看似 −0.137 s,冻结门池全 32 配对 Δ̄ 实为 **+0.028 s(更慢)**、尾部更差(7.96 vs 参照 7.12)。§6.5 资格门冠军**不可**替代 G2 主候选。
- **E0 匹配步数参照:「不可复算」判错、「非同代码对照」也判错,两处已更正**——原始 E0 完好存在于**另一克隆**(`/Users/guohongbin/1-Projects/duckbench-rir/duck-rl/home/runs/r37_wheel_e0`:301 ckpt、`ckpt-75005952`、86 条 ts_eval、status=stopped/exit 0),其 TS 100-115 在本克隆复现 **5.36 / 16-16**(与 E0 自有 ts_eval 行逐位一致)。两次 run 的 `kit_files.json` **运行时**源码 sha256 显示共有 66 文件中 **63 个逐位相同、3 个不同**(`duck_rl/env.py` `0530cd4e→dfb93e35`、`lab/learn.py` `553dbb09→c9ca0382`、`train.py` `549b412d→78bb2bf9`;另 55 个 `tools/*` 只在链的 manifest 登记,属新增非漂移)。**逐条 diff 证明这三处对 baseline 路径惰性**(E0 运行期字节可从 git 历史恢复:env.py @`b802e37ffc`、learn.py @`c7dffa9db6`、train.py @`df0bf80236`):env.py 仅加默认 `None` 的只读 substep 钩子;learn.py 仅加 `ckpt_from_start` 形参(baseline `bool([])=False` 同路径);train.py 仅把 `curriculum=[]`/`final_curriculum=not[]=True`/`steps=None` 接进去(= 原硬编码值)。**在当前克隆重建 E0 后,两条 ts_eval 曲线在共同的 35 个步数上逐位相同(result/finished/mean/worst 全等,max|Δ|=0.0),select-best 同为 ckpt-51257344 读数 5.2525** ⇒ **原始 E0 是有效对照**,不是只能作旁证;重建的价值是同配方 provenance 复现 + F 池判决前的加强复核(见 §8d)。证据:`r37_wheel_theta/evidence/runtime_drift_audit.json`。
- **旧规则 select-best ckpt-41500672 并列登记**(TS 池选出的 kit select-best / 导出件):run 20261212-122035-2bcf8e · best-16-of-32 **5.1113** / 32-32 / worst 6.66(seed 14);配对 Δ̄ = **−0.1231 s**(CI [−0.1983, −0.0480],快 26/32)。
  - 归属闭环:官方导出目录(`duck-rl/submissions/r37_wheel_chain/`)与 ckpt-41500672.pt 独立 `to_mlp` 转换两条路径的 per-seed 数组**逐一相同**(run 122035-2bcf8e / 122038-e68f65,pin 均 mv_77d03d9cbfbc = sha256(policy.mlp.bin)[:12])。
- **§6.5 新旧规则同池对照**(同一 S 统计):新规则冠军 − 旧规则 = Δ̄ **+0.1513 s**(CI [−0.0407, +0.3432];新规则仅快 11/32)、best-16 差 **+0.0675**、尾部 7.96 vs 6.66 **更差** → **E0 的「7.5 ms result 代价换尾部稳定性」在本对未复现**(新规则三统计全劣);G2 判定仍锚定预注册主候选,并列登记不作候选改选(禁见 S 结果后选参照/选候选)。
- 工件:`cli-eval-20261212-121546-8fa75b-baseline-s8-39.json` · `cli-eval-20261212-121652-722c4f-g2endpoint-s8-39.json` · `cli-eval-20261212-121710-61e84a-gatewinner-s8-39.json` · `cli-eval-20261212-122035-2bcf8e-selectbest-s8-39.json`。

## 8d. E0 重建(同配方、同代码)+ G3 泛化腿(2026-12-12 追记)

**重建 run**:`r37_wheel_e0_rebuild`(config `configs/wheel/baseline.py` 无 curriculum ⇒ 默认路径;seed 741;init `submissions/r17_w741/ckpt.pt`;recipe sha256 `c433ff2231dc264a`;watcher 在首个 ≥75M 且体积稳定的 ckpt 处 kill)· started 12:25:20Z · ended 13:48:22Z · exit 0 · charged 4981.9 s · steps 75,153,408 · ckpt 300 个 · ts_eval 99 行 · learner mlx / fallback null · stopped=sigterm(watcher kill,契约预期)· ledger 行 `71819-1797078320887`。
**有效性门**:mlx_fallback null ✓ · stopped_by=sigterm 且 ckpt 达 ≥75M ✓ · **TS 曲线逐位复现原始 E0** ✓(见下)· train_s 记为 null(kit 在 watcher kill 下未回填 summary;以 charged 秒 + 步数 + ckpt 网格一致性代替,登记为已知缺口)。

**曲线逐位复现**(`evidence/runtime_drift_audit.py`,读本仓内证据文件):重建与原始 E0 的 `ts_eval.jsonl` 在**共同的 35 个步数**上 result/finished/mean/worst **四项全等**(max|Δresult| = 0.0);select-best 同为 `ckpt-51257344`、读数同为 **5.2525**(15/16, mean 6.0975, worst 15.0);重建另产出与链终点**同步数**的 `ckpt-75005952`(字节不同:训练态序列化含非确定性元数据,曲线才是行为判据)。

**G3 三腿(参照 = 重建 E0 的匹配步数件 `ckpt-75005952`,同代码)**:

| 腿 | 池 | n | Δ̄ | paired-t 95% CI | bootstrap 95% CI | 更快 | DNF | 方向门 |
|---|---|---|---|---|---|---|---|---|
| 第二腿 | 8-39 | 32 | −0.06875 | [−0.1238, −0.0137] | [−0.1200, −0.0175] | 24/32 | 无 | 并报(未达 0.084 s 实质门槛) |
| G3-H | 128-191 | 64 | **−0.35938** | [−0.7681, +0.0494] | [−0.8144, −0.0456] | 47/64 | 参照 DNF@130(贡献 −0.1528;剔除后 −0.2098) | **PASS** |
| G3-F | 256-319 | 64 | **+0.24625** | [−0.2783, +0.7708] | [−0.2400, +0.7887] | 40/64 | 候选 DNF@287,@309;参照 DNF@262(剔除后 +0.3813) | **FAIL** |

同一参照换成**原始 E0** 时三条腿的数字**完全相同**(逐 seed 一致)⇒ 两个 E0 在评分口径上等价,§8c 的「非同代码对照」判断不成立。
TS 末测(回归检查,非独立泛化):E2 终点 5.3575 / 15-16(mean 6.3013,worst 15.0)vs E0 终点 5.36 / 16-16(mean 5.4975,worst 5.92)——名义快 0.0025 s,均值差 0.80 s、尾部多 1 个 DNF,与 F 池同向。
工件:`r37_wheel_theta/g3-panels/`(每腿两份原始 panel + `paired_stats.json`;判据常数与脚本摘要由 `g3_stats.py` 从 `P0-FREEZE.md` 读入并记录文件摘要)· `r37_wheel_theta/evidence/`(三份 kit_files manifest + 两条 ts_eval 曲线 + `runtime_drift_audit.json`)。
**未收口**:本轮按 `kb/SOP-round-close-gpt-2026-12-12.md` §1 需一轮 GPT 讨论,尚未发起 ⇒ 记 `GPT_ROUND_UNAVAILABLE` 欠账(见 `kb/K75` 与 `kb/PLAN.md` 轮次台账)。

## 9. 观察(非失败)

1. **seed 104 DNF**(0.634 turns,2 falls)——与 E0 §4「select-best 选中脆弱 ckpt」同类;**§6.5 稳健资格门冠军(16/16)≠ G2 主候选**:G2 主候选 = 75M 终点 ckpt-75005952(§6.5 冻结),资格门冠军 ckpt-25755648 在同一冻结门池未过(Δ̄ +0.0281 s,尾部 worst 7.96 vs 参照 7.12)——并列登记备查,见 §8c。
2. **60M 边界无 TS eval**——登记缺口(eval 节拍跳过该拍);ckpt 文件在,可补测。
3. **washout 终局回退**(75M mean 6.3013 vs 中段 5.40–5.50)——G1 领域。
4. DNF 普查:链内 15/16 类 DNF 散布(E0 86 evals 中 14 个含 DNF 的同族现象)。

## 10. 结论

链跑干净完成并登记:1:1 达标(0.306%)、select-best/资格门/边界/CLI 四路读数一致;**冻结门 G2 已跑(seeds 8-39,32 配对,best-16-of-32):主候选 ckpt-75005952 PASS(Δ̄ −0.1169 ≤ −0.084,paired-t 95% CI upper −0.0327 < 0,best-16 5.2112 vs 参照 5.2812)**;100-115 的 −0.1370 只是 dev 池口径,不构成成绩;资格门冠军 ckpt-25755648 在门池未过(Δ̄ +0.0281 s);旧规则 select-best ckpt-41500672 并列登记 Δ̄ −0.1231 / best-16 5.1113 / worst 6.66;§6.5 新旧规则同池对照未复现「尾部稳定性」优势(新规则三统计全劣)。G1 未做;G3(H/F) 因 E0 匹配步数参照缺失欠账;本轮不投 GPT。100-115 的 3 次评测为 practice run(已上传 player 页,无榜单条目);8-39 的 4 次带 DUCKBENCH_NO_UPLOAD=1,未上传。提交范围:本记录 + 7 份 CLI 工件(3×100-115 + 4×8-39)(budget-ledger.jsonl 行 345 留工作区——共享运行时日志,归因引擎标 unrecorded 且与他人行同 unit 不可拆,由后续 ledger 提交纳管)。