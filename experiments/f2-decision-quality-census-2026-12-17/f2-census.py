#!/usr/bin/env python3
"""F2 历史运行离线分类普查（SOP §7 F2）。只读，不写 KB。

冻结判据见 PREREG.md §3；多平面总体修正见 PREREG.md §6 追记（2026-12-17）。
实体总体必须跨 kb/data/ 全部平面统计：只在 knowledge.jsonl 上建总体会漏掉
domain.jsonl 的 Decision、experiments.jsonl 的 Experiment、evaluations.jsonl 的
TrainingRun（已实测：Decision 54 而非 53，Experiment 37 而非 29，TrainingRun 26 而非 21）。
输出 f2-results.json。
"""
from __future__ import annotations

import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
KB = ROOT / "kb" / "data"
OUT = Path(__file__).resolve().parent / "f2-results.json"

PLANES = ("domain", "assets", "experiments", "evaluations", "knowledge", "learning")

# 冻结分母边界（PREREG §2）
BOUNDARY_A = "2026-12-11T00:00:00Z"   # 预注册轮次计划/门禁进入常规
BOUNDARY_B = "2026-12-13T00:00:00Z"   # r6-v6 冻结

OVERTURN_RELS = {"REVISES", "SUPERSEDES", "REFUTES"}
WANTED = {"Decision", "CompetitionAttempt", "Hypothesis", "Counterexample",
          "Experiment", "TrainingRun", "EvaluationRun", "MetricResult", "Settlement"}
# knowledge.jsonl 体积 3.8 GB：先按类型串预筛，再 json.loads
NEEDLES = tuple(f'"type": "{t}"'.encode() for t in sorted(WANTED))


def load_planes():
    """返回 (entities, per_plane_counts)。entities: id -> (plane, record)。"""
    entities = {}
    counts = {}
    for name in PLANES:
        p = KB / f"{name}.jsonl"
        if not p.exists():
            continue
        c = Counter()
        with open(p, "rb") as fh:
            for raw in fh:
                if not raw.strip():
                    continue
                if name == "knowledge" and not any(n in raw for n in NEEDLES):
                    continue
                o = json.loads(raw)
                t = o.get("type")
                c[t] += 1
                if t in WANTED:
                    entities[o["id"]] = (name, o)
        counts[name] = dict(c)
    return entities, counts


def load_jsonl(name):
    p = KB / name
    return [json.loads(l) for l in p.open() if l.strip()]


def rate(num, den):
    return {"numerator": num, "denominator": den,
            "rate": round(num / den, 4) if den else None}


def main():
    entities, plane_counts = load_planes()
    rels = load_jsonl("relations.jsonl")

    def ofType(t):
        return {i: (pl, r) for i, (pl, r) in entities.items() if r.get("type") == t}

    decisions = ofType("Decision")
    attempts = ofType("CompetitionAttempt")
    hyps = ofType("Hypothesis")
    cex = ofType("Counterexample")
    experiments = ofType("Experiment")
    runs = ofType("TrainingRun")
    evalruns = ofType("EvaluationRun")

    # ---- 入边/出边索引 -------------------------------------------------
    incoming = {}
    outgoing = {}
    for r in rels:
        incoming.setdefault(r["to"], []).append(r)
        outgoing.setdefault(r["from"], []).append(r)

    # ---- M-1 决策推翻率 ------------------------------------------------
    overturned, settled, yields_in = [], [], []
    for did in sorted(decisions):
        inc = incoming.get(did, [])
        if any(r["relation"] in OVERTURN_RELS for r in inc):
            overturned.append((did, sorted({r["relation"] for r in inc
                                            if r["relation"] in OVERTURN_RELS})))
        if any(r["relation"] == "SETTLES" for r in inc):
            settled.append(did)
        # YIELDS_KNOWLEDGE 语义为 «X 产出知识 Y»，Decision 作为被产出方时是入边
        if any(r["relation"] == "YIELDS_KNOWLEDGE" for r in inc):
            yields_in.append(did)

    graph_ids = {d for d in decisions if d.startswith("DEC:graph:")}
    domain_ids = {d for d, (pl, _) in decisions.items() if pl != "knowledge"}
    hand_ids = set(decisions) - graph_ids - domain_ids

    def stratum(ids):
        ov = [d for d, _ in overturned if d in ids]
        st = [d for d in settled if d in ids]
        yk = [d for d in yields_in if d in ids]
        inc = Counter(r["relation"] for d in ids for r in incoming.get(d, []))
        return {"n": len(ids),
                "overturn": rate(len(ov), len(ids)),
                "settled": rate(len(st), len(ids)),
                "yields_knowledge_incoming": rate(len(yk), len(ids)),
                "incoming_relation_census": dict(inc.most_common()),
                "overturned_ids": sorted(ov)}

    # ---- 时代切分（敏感性，非主判据）----------------------------------
    def era(boundary):
        pre = {d for d, (_, r) in decisions.items() if (r["data"].get("decided_at") or "") < boundary}
        post = set(decisions) - pre

        def comp(ids):
            g = len([d for d in ids if d.startswith("DEC:graph:")])
            return {"n": len(ids), "graph": g, "hand": len(ids) - g,
                    "graph_share": round(g / len(ids), 4) if ids else None}
        return {"boundary": boundary, "pre": stratum(pre), "post": stratum(post),
                "composition": {"pre": comp(pre), "post": comp(post)}}

    # ---- M-2 实验→假设链接率 ------------------------------------------
    linked = sorted({r["from"] for r in rels if r["relation"] == "TESTED_BY"} & set(experiments))
    unlinked = sorted(set(experiments) - set(linked))

    # ---- M-3 重复失败率（下界）----------------------------------------
    trunc = sorted(i for i, (_, r) in runs.items() if r["data"].get("termination_reason") == "sigterm")
    dup = sorted(i for i, (_, r) in attempts.items() if "duplicate_attempt" in r["data"])
    sig_fingerprints = {i: sorted((runs[i][1]["data"].get("effective_parameters") or {}).items())
                        for i in trunc}

    # ---- D5 成本（无结局标签，仅成本）---------------------------------
    ledger = [json.loads(l) for l in (ROOT / "duck-rl" / "budget-ledger.jsonl").open() if l.strip()]
    cost = {}
    for e in ledger:
        c = cost.setdefault(e["kind"], {"n": 0, "seconds": 0.0})
        c["n"] += 1
        c["seconds"] += float(e.get("seconds") or 0)
    for c in cost.values():
        c["seconds"] = round(c["seconds"], 1)
        c["hours"] = round(c["seconds"] / 3600, 2)

    # ---- M-4 不可导出判定 ---------------------------------------------
    exp_with_result = sorted(i for i, (_, r) in experiments.items() if "result" in r["data"])
    ev_status = Counter(str(r["data"].get("execution_status"))
                        for _, (_, r) in evalruns.items())

    results = {
        "protocol": "F2 历史运行离线分类（SOP §7）",
        "prereg": "experiments/f2-decision-quality-census-2026-12-17/PREREG.md",
        "read_only": True,
        "population_source": {
            "planes": list(PLANES),
            "per_plane_type_counts": plane_counts,
            "note": "总体跨全部平面统计；只在 knowledge.jsonl 上建总体会漏 Decision/Experiment/TrainingRun（PREREG §6 追记）",
        },
        "populations": {
            "decision": len(decisions),
            "decision_graph": len(graph_ids),
            "decision_hand": len(hand_ids),
            "decision_non_knowledge_plane": len(domain_ids),
            "experiment": len(experiments),
            "training_run": len(runs),
            "evaluation_run": len(evalruns),
            "competition_attempt": len(attempts),
            "hypothesis": len(hyps),
            "counterexample": len(cex),
            "relations": len(rels),
            "ledger_entries": len(ledger),
        },
        "M1_decision_overturn": {
            "overall": rate(len(overturned), len(decisions)),
            "by_stratum": {"graph": stratum(graph_ids), "hand": stratum(hand_ids),
                           "other_plane": stratum(domain_ids)},
            "overturned": [{"id": d, "relations": rs} for d, rs in overturned],
            "settled_overall": rate(len(settled), len(decisions)),
            "yields_knowledge_incoming_overall": rate(len(yields_in), len(decisions)),
            "yields_knowledge_ids": sorted(yields_in),
            "denominator_note": "分母 = Decision 总体（跨平面，含 graph/hand/other_plane 三层）；Claim 不入分母（PREREG §3 M-1）",
            "structural_note": "graph 层推翻率为 0 是结构性的：机器注册决策只有入边 SETTLES，从未被 REVISES/SUPERSEDES/REFUTES 回头修订（见 incoming_relation_census）",
        },
        "M1_era_sensitivity": {
            "A": era(BOUNDARY_A),
            "B": era(BOUNDARY_B),
            "note": "仅作敏感性；时代归属由事后阅读确定（hindsight 污染，PREREG §3 判据 3）；post 期 graph 占比骤升，与分层构成混淆",
        },
        "M2_experiment_hypothesis_link": {
            "linked": rate(len(linked), len(experiments)),
            "linked_ids": linked,
            "unlinked_ids": unlinked,
            "note": "补集是『无效实验』的必要条件代理，不是无效实验率本身（PREREG §3 M-2）",
        },
        "M3_repeated_failure_lower_bound": {
            "truncated_runs": rate(len(trunc), len(runs)),
            "truncated_ids": trunc,
            "truncated_fingerprints": sig_fingerprints,
            "duplicate_attempts": rate(len(dup), len(attempts)),
            "duplicate_ids": dup,
            "note": "机器层只有两类失败签名，故为下界；排除规则需 effective_parameters 比对，见 fingerprints（PREREG §3 M-3）",
        },
        "M4_invalid_and_useful_experiment_rate": {
            "status": "NOT_DERIVABLE",
            "reason": "KB 机器层无 per-run『研究问题是否被回答』标签",
            "missing_fields": [
                "Experiment.data.question_resolved ∈ {YES, NO, UNINFORMATIVE}",
                "Experiment.data.informed_later_decision ∈ {YES, NO}",
            ],
            "evidence": {
                "experiments_with_free_text_result": {"n": len(exp_with_result), "ids": exp_with_result},
                "evaluation_run_execution_status": dict(ev_status),
                "ledger_has_outcome_field": False,
            },
        },
        "cost_ledger": cost,
        "verdict": {
            "F2_falsifiable_by_this_census": False,
            "verdict": "NOT_FALSIFIED_BY_THIS_CENSUS",
            "reason": "无『不使用框架』对照臂；历史运行全部在框架内产生（PREREG §3 判据 2）",
        },
    }

    OUT.write_text(json.dumps(results, ensure_ascii=False, indent=2) + "\n")
    print(json.dumps(results["populations"], ensure_ascii=False, indent=2))
    print("M1 overall", results["M1_decision_overturn"]["overall"])
    print("M1 strata", {k: (v["n"], v["overturn"]["rate"], v["settled"]["rate"])
                        for k, v in results["M1_decision_overturn"]["by_stratum"].items()})
    print("yk_in", results["M1_decision_overturn"]["yields_knowledge_incoming_overall"])
    print("M2", results["M2_experiment_hypothesis_link"]["linked"])
    print("M3 trunc", results["M3_repeated_failure_lower_bound"]["truncated_runs"],
          "dup", results["M3_repeated_failure_lower_bound"]["duplicate_attempts"])
    print("M4", results["M4_invalid_and_useful_experiment_rate"]["status"])
    print("wrote", OUT)
    return 0


if __name__ == "__main__":
    sys.exit(main())