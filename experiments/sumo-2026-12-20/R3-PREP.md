# R3 实现评审送审件清单（训练仍待 R5 授权；本清单只准备，不执行训练）

1. **CTRL/R1 配置逐字 diff**：`diff configs/sumo/board_aligned.py configs/sumo/raw_host.py`（预期唯一语义差异 = HOST="raw" + docstring）。
2. **R1 导出冒烟（1 min）**：`train.py --config configs/sumo/raw_host.py --label r1-smoke2 --minutes 1 --seed S1`（完整跑完不 kill）→ 校验：
   - `submissions/r1-smoke2/submission.json` moves 节含 `host:"raw"` + command（非空槽）；
   - `node-moves.json` 绑定表 vs submission moves 一致；
   - policy.mlp.json 61→14 形状；导出重载：`duckbench simulate sumo submissions/r1-smoke2/submission.json --seeds 8-9`（留出池禁用区不得用 64-99/200+）；
   - 归档 sha256 清单。
   注：冒烟 seeds 只允许 0-7（practice 区，非门禁池）。
3. **评分器实跑**：用 12-16 追迹 run（20261216-100203-34fe4e）实跑 score_panel.py --panel camper --baseline 同 run（自对照：fixed_bar 应 FAIL、non_degradation 应 PASS、parse_integrity 应 PASS）。
4. **Δd 诊断实现样例**：diag_delta_d.py 已在真实 run 上自配对验证（19 配对轮，median 0.0）；送审其输出作为 R1-06 实现证据。
5. **run_record 模板**：launch 时登记 S1、两臂 config sha256、步数、回退状态。
6. **launch 脚本**：串行两臂，显式 --seed S1，--detach + status 轮询；TS eval niced。
