import json, pathlib, hashlib

TS = "2026-11-29T09:40:00Z"
NL = chr(10)
ROOT = pathlib.Path(".")
records, relations = [], []


def sha(p):
    h = hashlib.sha256()
    h.update(pathlib.Path(p).read_bytes())
    return h.hexdigest()


def ref(p):
    return {"kind": "REPOSITORY_FILE", "path": p, "sha256": sha(p), "verification": "VERIFIED"}


def rec(i, t, label, data, refs=None, origin="SELF_GENERATED"):
    records.append({"id": i, "type": t, "schema_version": "0.1.0", "label": label, "recorded_at": TS,
                    "created_by": "agent", "origin": origin, "source_refs": refs or [], "data": data})


def rel(f, r, t):
    relations.append({"from": f, "relation": r, "to": t})


EXP = "papers/experiments/m0m1m2e"
ART_REFS = [ref(f"{EXP}/RESULTS-v2.md"), ref(f"{EXP}/PROTOCOL-v2.md"), ref(f"{EXP}/ANCHORS-v2.md"),
            ref(f"{EXP}/TAGS.json"), ref(f"{EXP}/LENGTHS.json"), ref(f"{EXP}/tags_v2.json")]

rec("EPR:exp:m0m1m2e:v2", "EvaluationProtocol",
    "blind scoring protocol for the v2 M0/M1/M2/E experiment",
    {"evaluator_version": "two independent reviewer agents (2 x 3 batches), anchors frozen in ANCHORS-v2.md",
     "metric_set": ["MET:rubric:v2:six_dim", "MET:behaviour:v2:element_tags"],
     "selection_policy": "plans shuffled with the fixed seed 20261129 into 3 packs of 6; the condition "
                         "mapping (KEY_mapping_v2.json) was withheld from the reviewers and the plan bodies "
                         "were scrubbed of their condition labels",
     "seed_role": "blind-shuffle",
     "primary_metric": "deterministic behavioural element tags (TAGS.json, patterns frozen before the run)",
     "secondary_metric": "six-dimension rubric (20/20/20/15/15/10)",
     "note": "the behavioural tagging is the primary instrument because the rubric saturated in v1; the "
             "pre-registered thresholds count elements, not score points"},
    [ref(f"{EXP}/ANCHORS-v2.md"), ref(f"{EXP}/TAGS.json")])

rec("EV:exp:m0m1m2e:v2", "EvaluationRun",
    "blind scoring of the 18 v2 plans (5 tasks x M0/M1/M2 + 3 frontier-model)",
    {"run_key": "m0m1m2e:v2", "evaluation_role": "BLIND_REVIEW", "sample_count": 18, "valid_count": 18,
     "execution_status": "COMPLETED",
     "design": "5 tasks (2 knowledge-type, 3 discipline-type) x 3 conditions (M0/M1/M2) + 3 E plans; one run per "
               "condition; identical prompt across conditions, only the material differs",
     "material_control": "M1/M2 length matched on non-whitespace characters (Saucer +1.0%, Duel -0.6%, "
                          "Sprint +3.4%, Wheel +1.5%, Transfer +2.8%) -- LENGTHS.json",
     "agent_model": "minimax-code-cn/MiniMax-M3.1-Flash (recorded by every plan; the E plans came from Gemini via CDP)",
     "reviewers": 2, "batches_per_reviewer": 3,
     "agreement": "mean per-plan score difference between the two reviewers 2.43 points (max 10.0)",
     "saturation": "17 of 18 plans scored >= 90; all scores fall in 88.8-100.0",
     "note": "the rubric therefore has no discriminating power in this run either (v1: 8/8 plans in 86-100)"},
    [ref(f"{EXP}/PROTOCOL-v2.md"), ref(f"{EXP}/RESULTS-v2.md")])

rec("RES:exp:m0m1m2e:v2", "MetricResult",
    "v2: behavioural element hit rates and rubric means by condition",
    {"value": 97.1, "unit": "points (rubric, 0-100; the M1 condition mean)",
     "n_total": 18, "n_valid": 18, "verification_status": "VERIFIED",
     "metric_name": "rubric means by condition and behavioural element hit rates (M0/M1/M2/E)",
     "note": "rubric means: M0 95.5 / M1 97.1 / M2 99.2 / E 90.4 -- 17/18 plans >= 90, so the rubric does NOT "
             "separate the conditions (the M2-M1 gap of 2.1 is smaller than the 2.43 mean reviewer gap) and is "
             "reported as a secondary, non-discriminating measure. PRIMARY metric (deterministic element tags): "
             "discipline-type tasks general elements M0 0.73 / M1 0.80 / M2 0.80 (delta M1-M0 = +1.1 elements, "
             "threshold 3); task-specific elements M0 1.00 / M1 0.89 / M2 0.78 (delta -1.0, threshold 2). "
             "Knowledge-type tasks general elements M0 0.80 / M1 0.70 / M2 0.90 (delta -1.0, threshold 3); "
             "task-specific elements 1.00 / 1.00 / 1.00 (delta 0.0, threshold 1). NO pre-registered threshold met: "
             "no detectable increment of executable knowledge on plan behaviour. Two ceilings: (a) discipline-type "
             "elements are free for this model (M0 hits them without any material); (b) the knowledge-type task "
             "statements name the mechanism (T-A says 'contact/angular momentum', T-D says 'contact continuity'), "
             "which violates PROTOCOL-v2.md section 1 and lets M0 hit both knowledge-specific elements -- so the "
             "knowledge-shape comparison has no headroom either. Positive control: the M1 materials themselves "
             "score 4-5/5 on the general elements and the M2 materials 0-2/5, so the tagger is not biased against M1",
     "caveats": "n = 5 tasks x 1 run per condition; one agent model only; the E plans come from a rendered "
                "web client so their tag counts are not comparable (E is a reference upper bound only)"},
    [ref(f"{EXP}/RESULTS-v2.md")])

rec("ART:exp:m0m1m2e:v2", "EvidenceArtifact",
    "the v2 experiment folder: protocol, anchors, materials, plans, tags and results",
    {"path": f"{EXP}/RESULTS-v2.md", "sha256": sha(f"{EXP}/RESULTS-v2.md"), "verification": "VERIFIED",
     "contents": ["PROTOCOL-v2.md (frozen before any v2 plan was produced)",
                  "ANCHORS-v2.md (T-A/T-B anchors reused, T-C/T-D/T-E anchors added, element list for the tags)",
                  "materials_m{1,2}_{saucer,duel,sprint,wheel,transfer}.md (10 materials, length matched)",
                  "LENGTHS.json (measured non-whitespace character counts per pair)",
                  "TAGS.json (the tag patterns, frozen before the run)",
                  "plans_v2/ (18 plans: 15 subagent + 3 frontier-model)",
                  "plans_blind_v2_b{1,2,3}.md (blind packs) and KEY_mapping_v2.json (the withheld mapping)",
                  "tags_v2.json (the deterministic tags)",
                  "RESULTS-v2.md (the analysis)"],
     "condition_mapping": "kept in KEY_mapping_v2.json; the reviewers were told not to open it, and the plan "
                          "bodies were scrubbed of their P_xx_My labels before packing"},
    ART_REFS)

rec("CLM:K26:knowledge-gap-v2", "Claim",
    "the v2 experiment (5 tasks, 18 plans) found no detectable increment of executable knowledge, and the "
    "experiment itself is limited by two ceilings",
    {"statement": "在 v2 实验（5 个任务 × M0/M1/M2 + 3 份前沿模型方案，18 份方案、2 位盲评、确定性行为打标）里，"
                  "**没有测到**结构化可执行知识对方案行为的增量：纪律型任务 Δ一般(M1−M0)=+1.1 个元素（阈值 3）、"
                  "Δ特异=−1.0（阈值 2）；知识型任务 Δ一般=−1.0（阈值 3）、Δ特异=0.0（阈值 1）。"
                  "但这**不能**读成\"可执行知识无用\"：纪律型元素对这个模型是免费的（M0 无材料即命中特异元素 3/3），"
                  "知识型任务陈述又写明了机制（T-A 写\"接触/角动量方向\"、T-D 写\"接触连续性\"，违反 v2 协议 §1），"
                  "两个缺口类型都没有可测余量；评分表同样饱和（18 份里 17 份 ≥90，条件间差小于评审者间差）。",
     "scope": "本实验的 5 个任务（2 个知识型、3 个纪律型）、被测模型 minimax-code-cn/MiniMax-M3.1-Flash、"
              "每条件 1 次采样、零训练预算的实验设计任务",
     "evidence_level": "SUPPORTED",
     "epistemic_status": "SUPPORTED",
     "limitations": "n=5 任务×1 次/条件且只测了一个模型；元素命中率是确定性计数不是统计推断；任务与材料同源无法排除；"
                    "E 方案来自渲染过的网页端，打标不可比，只作参考；本轮不构成对'可执行知识是否有用'的否证，"
                    "只构成'在有天花板的设置下测不到增量'的证据",
     "why_it_matters": "阴性结果要连同'为什么测不到'一起报告：把'没测到增量'写成'知识无用'，"
                        "就是把测量能力的边界当成了被测结论",
     "evidence_provided": ["controlled_comparison", "blinded_review", "scope_definition", "positive_control"]},
    [ref(f"{EXP}/RESULTS-v2.md")])

rel("EV:exp:m0m1m2e:v2", "PRODUCES", "RES:exp:m0m1m2e:v2")
rel("RES:exp:m0m1m2e:v2", "EVALUATED_ON", "EPR:exp:m0m1m2e:v2")
rel("EV:exp:m0m1m2e:v2", "DEPENDS_ON", "ART:exp:m0m1m2e:v2")
rel("RES:exp:m0m1m2e:v2", "SUPPORTS", "CLM:K26:knowledge-gap-v2")
rel("ART:exp:m0m1m2e:v2", "SUPPORTS", "CLM:K26:knowledge-gap-v2")
rel("EV:exp:m0m1m2e:v2", "SUPPORTS", "CLM:K26:knowledge-gap-v2")

# --- update the methodology claim's evidence account (no status change) ---
p = pathlib.Path("kb/data/knowledge.jsonl")
rows = [json.loads(l) for l in p.read_text(encoding="utf-8").splitlines() if l.strip()]
for r in rows:
    if r.get("id") == "CLM:K26:methodology":
        d = r.setdefault("data", {})
        d["limitations"] = ("v1（n=2）与 v2（n=5，同一模型，元素改为结构型）两次对照实验都**未检出**可执行知识的增量；"
                             "两次都撞在各自的量表饱和上，v2 还额外撞在两个天花板上（纪律元素对该模型免费、"
                             "知识型任务陈述泄露机制）。当前只有一次成功案例与若干机制级测试；"
                             "F1–F5 证伪协议已定义但尚未执行。")
        d["evidence_provided"] = ["controlled_comparison", "blinded_review", "positive_control"]
        d["evidence_account"] = ("成功案例 1 次；对照实验 2 次（v1 n=2 / v2 n=5），均未支持本主张；"
                                 "v2 的阳性对照证明测量工具本身有效（M1 材料 4-5/5、M2 材料 0-2/5），"
                                 "因此\"未检出增量\"更可能是被测设置没有余量，而不是工具坏了")
        d["epistemic_status"] = "NOT_ESTABLISHED"
p.write_text(NL.join(json.dumps(r, ensure_ascii=False) for r in rows) + NL, encoding="utf-8")
print(f"  spec: {len(records)} records, {len(relations)} relations ; 已更新 CLM:K26:methodology")

pathlib.Path(".work/kb_spec_expv2.json").write_text(
    json.dumps({"records": records, "relations": relations}, ensure_ascii=False, indent=1), encoding="utf-8")
