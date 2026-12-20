# 官方 invalid 语义源（R3 核验件，2026-12-20）

判定器实现（官方 TS runner 与 Python 端共用的 MatchPoints）：
- `duck-rl/duck_rl/metrics.py` L558-561（类 docstring）：`invalid — MuJoCo instability (the caller's unstable(): BADQACC/BADQPOS/BADQVEL warnings so far) checked when deciding voids the episode; a non-finite root qpos before the decision too (the caller calls invalidate(rows)): no winner, 0 points each, reason "invalid".`
- 同文件 L570（DOC["points0, points1"]）：`each slot's points once decided (1 win, 0.5 draw, 0 loss/invalid), else 0`。
- `invalidate()` L666-669：`No winner, 0 points each`。

实测面：我们 50 场 rated match JSON（`evidence/matches/`，300 episodes）中 **invalid=True 的 episode 为 0**——无真实服务器样例可引，故以判定器源码为合同依据；parser 的 provisional 语义（含 invalid 的面板不得宣布 final-green）保留，直到出现真实样例或 R3 以 trace 级复算复核。
