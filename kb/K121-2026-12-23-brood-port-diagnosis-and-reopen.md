# K121 — Brood 移植诊断与 owner 重新授权（2026-12-23）

## 背景
- Brood R1 于 2026-12-22 以 CLOSED_WITH_OPEN_HYPOTHESES 收口（K115/K118，GPT BROOD-R1-CLOSE-1）：预算 EXHAUSTED，新训练/提交/回滚 NOT_AUTHORIZED。
- 2026-12-23 owner 下令「继续 mamas-brood 移植」；首轮探针（probe1）已证实移植忠实但策略 0 分，诊断定位到程序结构缺陷（见下）。
- 探针2（45min）启动后被停：撞上上述冻结裁决。owner 裁决：**重新授权开新训练轮次**（2026-12-23，auth=reopen），预算由本条重新登记。诊断/config 改动不受此裁决限制（已先行落盘）。

## 诊断结论（warm-start steer-walk@1 vs house:easy）
- 根因：`settle` 阈值 nest_dist<0.15 太松。duckling 落后 leader gap 0.11，duck 停在距巢心 0.15 时 duckling 距巢心可达 0.26 > nest_r 0.18 → 不交付，duck 绕圈，brood 长期挂 1，deliveries=0。
- house:easy 对照：carry 2 只、nest_dist<0.06 才 drop（进巢心）→ duckling 落在 0.11 内圈 → 交付。
- 修复：`programs/mamas-brood-train.json`（carry 2、drop 0.06；v6 原件 `programs/mamas-brood.json` 保留）；`configs/mamas-brood/baseline.py` 改 PROGRAM、OPPONENT 仅 house:easy、w_deliver 3→8、w_brood 0.3→0.8、w_nest 0.5→1.0。
- 新程序 warm-start 诊断：deliveries 0,0,0 → 1,1,3（ep2 won, ate_three）；残留风险：ep0/ep1 出现 `out` 判负（seek 直线走出 ring，stray_d 单调增大，steer-walk@1 的 wz 响应不足）——交训练解决。

## 重新登记的预算（owner 授权）
- probe2：seed 1203，45min（实际跑 ~7min，2.3M 步后停；TS eval ckpt-1753088 = 0.688 pts，22W/3D/7L，BT ~1210，未到 gate）。
- probe2b：`--init home/runs/mamas-brood-probe2/ckpt-2252800.pt`，seed 1204，38min，MLX learner。
- 门：TS eval seeds 200-215 vs house:easy；过门后向 owner 请示是否提交（C9：门禁过≠授权）。
- 不过门：停线报告，不自动加训、不自动提交。

## 2026-12-23 后续：retrain3 与提交（owner 授权）
- 诊断：raid 假设证伪（8 局追踪 medium `raid_ticks=0`）；真因 = 行程效率（learner carry 2 vs medium carry 3）+ `stray_dist<0.25→home` 规则 cap max_brood。
- 修复：`programs/mamas-brood-train3.json`（carry 3；home 仅 `brood>=3` 或 `brood>=1 and stray_dist>4`）。
- formal1 退化原因：easy 专精 policy 对 medium 训练，TS blend 从 0.77 → 0.11，21m47s 提前停，未导出。
- retrain3：`--init probe2b ckpt-5505024.pt`，45min，24.36M 步；TS blend best 0.90625 @ ckpt-6004736（easy 0.938 / medium 0.875，58W/0D/6L of 64）。
- 分开门禁（Python，seeds 200-215，train3 程序）：
  - retrain3 best：easy 13W/3L，medium 15W/1D/0L
  - 配对 init（probe2b ckpt-5505024，同 train3 程序）：easy 14W/2L，medium 9W/1D/6L
  - → retrain3 的 easy 数字与 init 持平（~14-2，程序差异所致，非退化）；medium 是真改善（9-1-6 → 15-1-0）。
- 提交（owner 选 submit-retrain3）：`submissions/mamas-brood-retrain3/submission.json` → entry `4kvlkg3j1stq`，rating 1533（首 3 局 1W/1L/1D，含 W 6-0 vs Arena medium），替换 `u8872m104rom`（1444）。
