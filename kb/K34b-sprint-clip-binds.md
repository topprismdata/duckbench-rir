# K34b: Sprint fwd clip 2.5 绑定（fwd probe 实测）

> 编号溯源（2026-12-06）：本文档原误编号 K34，与 `K34-duels-cliff-wobbly-raft-2026-11-30.md` 冲突（JSONL 引用指向后者）。改名 K34b，内容未动。

## 实测（2026-12-01）

`configs/e4/sprint_fwdprobe.py`（sprint_w30.py + module-global `_fwd_log`），1 min，init `submissions/r31_L4/ckpt.pt`，seed 924。

`home/runs/sprint_fwdprobe/log.jsonl` 实测：
- `term_max.progress = 7.50`（every iteration）= w_prog 3.0 × up 1.0 × clip 2.5
- `terms.progress` 5.29–6.12（mean up·clip(fwd) ≈ 1.8–2.0 m/s，~75–80% of cap）
- `vx` 1.73–2.01 m/s
- cap 绑定（max 达到 7.5，即 w_prog 3.0 × 2.5）

## 结论

fwd clip 2.5 绑定。2.5→4.0 探针是合法 S1 单变量（不是 no-op）。

## atexit 未触发

`reward()` 在 worker processes 运行，main-process `_fwd_log` 保持为空。share>2.5 未测量 — atexit 失败，但 term_max 已经确认 cap 绑定。
