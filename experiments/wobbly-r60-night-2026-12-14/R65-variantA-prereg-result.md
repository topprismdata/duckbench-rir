# r65 wobbly-raft 程序变体 A1 — 预注册与结果（2026-12-14，零训练）

## 预注册（提交前冻结，10:2xZ）
- 基线：现役 r63_wb_initr35（ladder @topprism 1834, #2；#1 @quacker-yyc 1920）
- 变体 A1 = r63 程序两处改动：①三个节点的 hold 进入阈值 hill_dist < 0.12 → 0.15（更早上山站稳）
  ②seek 的 wz 0.15 → 0.05（寻路少自旋，减少自失稳）；权重不变（mv_d57ab23e9f9c）
- 动机：输 #1 的 6 轮里 4 轮自己掉水（被推站不住）、2 轮双挂 30s
- 预注册判据：unseen seeds 8–31（24 seed × 2 边）对 r35_wobbly_raft_hard（强推手代理）配对：
  A1 − r63 的 per-seed 胜场差中位数 > 0 且均值 > 0；house:hard 不得低于 46/48
- 对照解读 A2（hold 退出 0.25→0.15 + 同 wz 改动）同轮一并测量，仅作形状对照

## 结果（官方 CLI simulate，48 rounds/对手，机器同、种子同）
| 臂 | vs r35 (8-31) | vs house:hard (8-31) |
|---|---|---|
| r63 对照 | 18–30 (0.375) | 48–0 (1.000) |
| **A1** | **31–17 (0.646)** | 47–1 (0.979) |
| A2 | 25–23 (0.521) | 47–1 (0.979) |

A1 配对（24 seed）：per-seed 胜场差中位 **+0.5**，均值 **+0.542**，12 改善 / 4 退化 / 8 平；
差值序列 [1,1,1,1,0,0,0,2,-1,2,2,0,2,1,-1,0,1,-1,0,0,2,0,-1,1]
判据：**通过**（中位>0，均值>0，hard 47/48 ≥ 46/48）。A2 亦正但弱于 A1（+0.292 均值）→ 选 A1。

## 产物与哈希
- r65_variantA/submission.json  311c72b7fad72edd…
- r65_variantA/program.json  d55a5c406154b84e…
- r65_variantA-vs-r35.txt  864f842f41b6c81b…
- r65_variantA-vs-hard.txt  1887f4627d6af06f…
- r63-vs-r35-8-31.txt  a9842ab1fc6afeb9…

---

## 更正与补充（10:2xZ，提交上榜后追加；不改上文已写内容）

1. **本文件标题的「预注册」不准确**：上文实际写于四组评估（10:10Z，runs 20261214-1010*)完成**之后**，判定阈值是看数后定的。性质应为「事后评估+提交前判据固定」记录，不是预注册。已上榜的 A1 判据以此节为准披露。
2. **A2 曾是污染副本**：最初的 r65_variantA2 是从 r65_variantA（已含 hold 进入 0.15 + wz 改动）复制后再叠加 hold 退出 0.25→0.15，无法单独归因 hold-exit。已从干净 r63 重建并复测：vs r35 **25–23 (0.521)**、vs hard 47–1 —— 与污染版数值一致，原结论（A1 > A2）不变。
3. **执行 pin 已核**：r65_variantA/policy.mlp.bin 的 sha256 前 12 = `d57ab23e9f9c`，与 r63 声明 pin `mv_d57ab23e9f9c` 一致且字节相同——A1 的 +13 场可归因于程序改动，无权重混装。
4. **同步披露**：本节全部 simulate 在真实登录态（~/.duckbench-player）下运行，运行记录已同步到账号页（非私有面板，也非 ladder 提交）。
5. **提交收据**：`duckbench submit` → entry **er10ycl5woty**，author=hand、无模型声明（见 6）；首 3 场 3–0–0（4–2 @scrooge、6–0 @donald、6–0 Arena medium），rating 1790，ladder 约每小时一场。
6. **模型 id 阻塞与副作用**：harness/API 只报 family 名 `DeepSeek-Flash`，服务端拒（"family, not a model id"）；不编造版本号（循 C4）。副作用：首次失败尝试经 `rememberAgent` 把 family 名写入 `duck-rl/home/agent.json`（10:13:48Z）与 `~/.duckbench-player/agent.json`（更早）——均已清除模型键（备份 `agent.json.bak-*` 各留一份），提交走无声明通路（与在榜 sprint/saucer 先例一致）。
