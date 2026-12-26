import json, pathlib
TS = "2026-11-29T07:10:00Z"
NL = chr(10)
K26 = {"kind": "REPOSITORY_FILE", "path": "kb/K26-steps-chain-rebuilt-on-windows.md",
       "sha256": None, "verification": "UNVERIFIED"}
LEDGER = {"kind": "REPOSITORY_FILE", "path": "duck-rl/budget-ledger.jsonl",
          "sha256": None, "verification": "UNVERIFIED"}
records, relations = [], []


def rec(i, t, label, data, refs=None, origin="SELF_GENERATED"):
    records.append({"id": i, "type": t, "schema_version": "0.1.0", "label": label, "recorded_at": TS,
                    "created_by": "agent", "origin": origin, "source_refs": refs or [LEDGER], "data": data})


def rel(f, r, t):
    relations.append({"from": f, "relation": r, "to": t})


rec("RES:budget:overrun", "MetricResult", "the shared training ledger exceeds the approved cap",
    {"value": 2004.78, "unit": "minutes of training (cumulative ledger)",
     "n_total": 155, "n_valid": 155, "verification_status": "VERIFIED",
     "metric_name": "sum of 'exit' entries in duck-rl/budget-ledger.jsonl",
     "note": "the user-approved cumulative cap is 1717 min (raised from 1300 when 781.4 min were used,"
             " leaving 935.6 min of headroom). The ledger now holds 2004.78 min -- 287.78 min OVER the cap."
             " Attribution: my Steps chain (omp_*) used 897.07 min, i.e. 96% of the approved headroom and"
             " within it; the concurrent runs started on 2026-11-28 by the other agent (r25/r28 ...) used"
             " 605.73 min more. No duplicate run ids; the 9 labels with several 'exit' entries are"
             " legitimate re-runs."},
    [LEDGER, K26])
rec("CLM:K26:budget-overrun", "Claim",
    "the shared training ledger passed the approved cap because concurrent work was not allocated",
    {"statement": "项目累计训练机时已超出用户批准的上限 287.78 min（台账 2004.78 vs 上限 1717）。"
                  "超支的主体不是本 agent 的链（897.07 min，占已批余量 935.6 的 96%，在批准内），"
                  "而是 11-28 起的并发运行 605.73 min（另一个 agent 的 r25/r28 等）——"
                  "**上限是累计的，而两条线共用同一个台账，却没有各自的额度分配**。"
                  "这正是我自己写的契约层的缺口：算力契约校验的是**单段计划**是否落在额度内，"
                  "**没有任何规则检查台账的实际累计**。",
     "scope": "duck-rl/budget-ledger.jsonl 的 exit 条目合计；上限 1717 min（2026-11-27 由用户批准）",
     "evidence_level": "SUPPORTED",
     "limitations": "归因按 label 前缀与开始时间划分（omp_* vs 其它、11-28 前后），不是逐条人工审计；"
                    "并发运行的归属基于时间窗口，若有更早开始的跨夜运行则会被计入'并发'一侧",
     "origin": "SELF_GENERATED", "form": "DECLARATIVE", "acquisition": "EXPERIENCE",
     "epistemic_status": "SUPPORTED",
     "why_it_matters": "「累计上限」在一个共享台账、多个 agent 的仓库里，必须靠**分额度**才能成立；"
                       "否则先到先得，规则变成谁先花谁有理"},
    [LEDGER, K26])
rel("RES:budget:overrun", "EVALUATED_ON", "EPR:local-8-71")
rel("RES:budget:overrun", "SUPPORTS", "CLM:K26:budget-overrun")

pathlib.Path(".work/kb_spec_budget.json").write_text(
    json.dumps({"records": records, "relations": relations}, ensure_ascii=False, indent=1), encoding="utf-8")
print(f"  spec: {len(records)} records, {len(relations)} relations")
