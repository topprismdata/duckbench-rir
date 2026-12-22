# PLAN · brood R1 + sumo R6 GPT 收口执行（2026-12-22）

依据：`docs/specs/2026-12-22-gpt-round-close-brood-sumo-design.md`（用户签字后生效）。

## T1 咨询包 ×2（每包 ~10 min）

- `duck-rl/docs/brood-r1-closeout-gpt-consult-packet-v1-2026-12-22.md`：
  事实取 K114 §6b/§8、K115 §0-§3、`brood-r1/pstack/submit-receipt-20261222.json`、
  `result-u8872m104rom-20261222.json`、`runs/r19-*`/`r20-*` 原文；判据对照五要素；尾部方法论问句。
- `duck-rl/docs/sumo-r6-closeout-gpt-consult-packet-v1-2026-12-22.md`：
  事实取 K110-K113 摘要+K116 §3 QC 数字+K117 §1/§1a 表+`screens/results_ba60sense_1116_1147.json`
  provenance 原文；判据对照五要素；尾部方法论问句（方向门越界 0.0012 的判读纪律）。
- 验证：两包自检清单过（SOP §2 五要素逐项在文）；路径/数字逐个对源文件核对。

## T2 会话投递与讨论（每会话 2-4 轮）

- 用 `chatgpt-relay-review-loop-v2` 机制各开新会话投递包全文；GPT 挑战→回证据轮；直到终裁决。
- 验证：每轮我方回复含证据指针；终裁决出现 `CLOSED/CONFIRM/REVISE/RETAKE` 类明确判定词。

## T3 裁决落盘（每会话 ~5 min）

- `duck-rl/docs/<topic>-closeout-gpt-verdict-v1-2026-12-22.md`（整理版）+ `.raw.txt`（逐字原文）；
  sha256 各自登记。
- 验证：raw.txt 与会话原文逐字节一致（粘贴后 diff 校验长度/哈希）。

## T4 结算入册（~15 min）

- K118 brood / K119 sumo：对裁决的处置（接受/errata/保留异议），引用 ART+sha256；
  KB 注册 ART/CLM 实体 + REVISES/REFERENCES 关系；顺带清 K108-K113 注册债（如实体已可注册）。
- PLAN.md 台账两行；kb/README 索引行。
- 验证：`scripts/kb/validate.py` errors=20 基线；sweep 自检；SOP §6（K 文档引用裁决原文）+
  §7.8 两项人工核对。

## 停机条件

限流两次换线程再失败 → 记 `GPT_ROUND_UNAVAILABLE`，裁决位留 PENDING，K 文档登记欠账，本轮收口降级完成。
