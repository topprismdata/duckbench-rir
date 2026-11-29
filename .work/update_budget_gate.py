"""Make the ledger's cumulative spend machine-checkable, and correct the two records that
understated it.

Why: the gate (scripts/rl/validate_budget.py R9-CUM/R9-AUTH) reads the owner's cap from a
Decision record, and the ledger total from duck-rl/budget-ledger.jsonl. Two records had to change
for that to be possible, and both were wrong in the same direction -- they counted only the rows
that ended cleanly:

  * RES:budget:overrun said 2006.59 min over 156 'exit' rows. The 13 rows that ended in
    'killed' / 'last heartbeat' (56.66 min) are machine time that was really burned; the kit's own
    meter (duck_rl/budget.py usage()) sums every row. Per-label union of intervals (a run recorded
    twice is charged once) = 2056.99 min, i.e. the 2050 cap is already exceeded by 6.99 min.
  * DEC:K26-budget-raise carried the cap only as prose ("raised from 1717 to 2050 minutes"), so no
    machine could check a cap against it. It now carries limit_minutes.
"""
from __future__ import annotations

import json
import pathlib

NL = chr(10)
ROOT = pathlib.Path(__file__).resolve().parents[1]
K = ROOT / "kb" / "data" / "knowledge.jsonl"
E = ROOT / "kb" / "data" / "evaluations.jsonl"

rows = [json.loads(l) for l in K.read_text(encoding="utf-8").splitlines() if l.strip()]
for r in rows:
    if r.get("id") == "DEC:K26-budget-raise":
        d = r.setdefault("data", {})
        d["limit_minutes"] = 2050
        d["note"] = (d.get("note", "") + " limit_minutes is the machine-readable form the gate "
                     "scripts/rl/validate_budget.py (R9-AUTH) checks duck-rl/budget.json against; "
                     "a cap with no owner Decision behind it is rejected.").strip()
    if r.get("id") == "CLM:K26:budget-overrun":
        d = r.setdefault("data", {})
        d["statement"] = (
            "项目累计训练机时已超出批准上限：台账按**行**求和 2063.25 min、按**同标签区间并集** "
            "2056.99 min，上限 2050 min（用户 2026-11-29 裁决，DEC:K26-budget-raise）→ **已超 6.99 min，"
            "余量为负**。此前记录的 2006.59 min 只统计 end=exit 的 156 行，漏掉 13 行 killed/last "
            "heartbeat（56.66 min 真实机时）——这正是 K25 §5 说的\"账本会系统性低估真实消耗\"。"
            "契约层的缺口（只校验单段计划、没有规则检查台账累计 vs 上限）已由 R9-CUM 关闭；"
            "上限被分支自行抬高到 3100 的缺口由 R9-AUTH 关闭。")
        d["limitations"] = (
            "并集口径把同标签重叠的行算一次（一次运行被 heartbeat 与 exit 各记一行）；跨标签的并发运行"
            "按机器分钟相加，因此这是上界口径。归因按 label 前缀与开始时间划分，不是逐条人工审计。")
kp = K.write_text(NL.join(json.dumps(r, ensure_ascii=False) for r in rows) + NL, encoding="utf-8")

erows = [json.loads(l) for l in E.read_text(encoding="utf-8").splitlines() if l.strip()]
for r in erows:
    if r.get("id") == "RES:budget:overrun":
        d = r.setdefault("data", {})
        d["value"] = 2056.99
        d["unit"] = "minutes of training (cumulative ledger, per-label union of intervals)"
        d["n_total"] = 169
        d["n_valid"] = 169
        d["metric_name"] = ("sum of every duck-rl/budget-ledger.jsonl row's seconds, merged per label "
                            "(a run recorded twice is charged once)")
        d["note"] = (
            "累计训练机时 2056.99 min（169 行，同标签并集；行求和为 2063.25 min），上限 2050 min"
            "（用户 2026-11-29 裁决，DEC:K26-budget-raise）→ **已超 6.99 min，余量为负**。"
            "原记录 2006.59 min / 156 行只算 end=exit，漏掉 13 行 killed/last heartbeat 的 56.66 min；"
            "kit 自己的表（duck_rl/budget.py usage()）按行求和，口径为 2063.25 min。"
            "两种口径都已超上限，故结论不依赖口径选择。")
ep = E.write_text(NL.join(json.dumps(r, ensure_ascii=False) for r in erows) + NL, encoding="utf-8")
print("  DEC:K26-budget-raise: added limit_minutes=2050 (machine-readable cap)")
print("  RES:budget:overrun: 2006.59 -> 2056.99 min (169 rows, union), over cap by 6.99")
print("  CLM:K26:budget-overrun: statement corrected to the union figure")