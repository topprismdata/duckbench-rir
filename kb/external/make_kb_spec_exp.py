import json, pathlib
TS = "2026-11-29T06:20:00Z"
NL = chr(10)
PROTO = {"kind": "REPOSITORY_FILE", "path": "papers/experiments/m0m1m2e/PROTOCOL.md",
         "sha256": None, "verification": "UNVERIFIED"}
RESULTS = {"kind": "REPOSITORY_FILE", "path": "papers/experiments/m0m1m2e/RESULTS.md",
           "sha256": None, "verification": "UNVERIFIED"}
records, relations = [], []


def rec(i, t, label, data, refs=None, origin="SELF_GENERATED"):
    records.append({"id": i, "type": t, "schema_version": "0.1.0", "label": label, "recorded_at": TS,
                    "created_by": "agent", "origin": origin, "source_refs": refs or [RESULTS], "data": data})


def rel(f, r, t):
    relations.append({"from": f, "relation": r, "to": t})


rec("ART:exp:m0m1m2e", "EvidenceArtifact", "the M0/M1/M2/E knowledge-injection experiment",
    {"path": "papers/experiments/m0m1m2e", "sha256": None, "verification": "UNVERIFIED",
     "contents": ["PROTOCOL.md (frozen before running, sha256 d195b784f7723964)",
                  "materials_m1_*.md / materials_m2_*.md (length-matched control: 0.937 / 0.950)",
                  "plans/ (8 plans: 6 subagent + 2 frontier-model)",
                  "plans_blind.md (randomised P01-P08)", "ANCHORS.md", "RESULTS.md"],
     "condition_mapping": "kept OUTSIDE the experiment folder (.work/m0m1m2e_key_mapping.json) so the "
                          "blind reviewers could not read it"}, [PROTO, RESULTS])
rec("EV:exp:m0m1m2e", "EvaluationRun", "blind scoring of the eight plans",
    {"run_key": "m0m1m2e", "evaluation_role": "BLIND_REVIEW", "sample_count": 8, "valid_count": 8,
     "execution_status": "COMPLETED",
     "design": "2 tasks x 4 conditions (M0 no knowledge / M1 executable knowledge / M2 length-matched "
               "plain summary / E frontier model), 1 plan per cell, 2 independent blind model scorers",
     "scorer_agreement": "mean absolute difference 2.4 points on the 0-100 total; per-dimension 0.00-0.25",
     "instrument_failure": "the rubric saturated: all eight plans scored 86-100 and six of them 100, so "
                           "the primary metric had no discriminating power (a finding about the "
                           "instrument, not about the conditions)"}, [PROTO, RESULTS])
rec("RES:exp:m0m1m2e", "MetricResult", "scores and behavioural tags by condition",
    {"value": 100.0, "unit": "points (rubric, 0-100; the M1 condition mean)",
     "n_total": 8, "n_valid": 8, "verification_status": "VERIFIED",
     "metric_name": "condition means of the blinded rubric (M0/M1/M2/E)",
     "note": "M0 96.9 / M1 100.0 / M2 98.8 / E 89.7 -- the frontier model scored LOWEST. "
             "G_closure undefined (S_E <= S_M0). Behavioural tagging (deterministic): T-B M0 6/10 -> "
             "M1 10/10 -> M2 9/10; T-A M0 10/11 -> M1 8/11."}, [RESULTS])
rel("EV:exp:m0m1m2e", "PRODUCES", "RES:exp:m0m1m2e")
rel("RES:exp:m0m1m2e", "EVALUATED_ON", "EPR:local-8-71")
rel("EV:exp:m0m1m2e", "DEPENDS_ON", "ART:exp:m0m1m2e")
rel("RES:exp:m0m1m2e", "SUPPORTS", "CLM:K26:knowledge-gap")
rel("ART:exp:m0m1m2e", "SUPPORTS", "CLM:K26:knowledge-gap")

rec("CLM:K26:knowledge-gap", "Claim",
    "the value of executable knowledge is discipline-shaped, and the rubric that should have "
    "detected it had no range",
    {"statement": "M0/M1/M2/E 实验（8 份方案，2 位盲评）给出的结论是负面的：主指标(量表)饱和"
                  "(八份全在 86-100，六份满分)，因此'可执行结构优于等长上下文'未获支持。"
                  "行为打标(确定性)显示知识的作用取决于缺口类型：T-B(评测纪律缺口) 6→10/10，"
                  "补上的全是程序性要素(平局率/置信区间/对手覆盖度/训练评测对手分离)，而等长叙述版只到 9/10；"
                  "T-A(物理机制缺口) M0 自己就有 10/11，给了材料反而降到 8/11。"
                  "另一条反直觉结果：前沿模型(E)得分最低(89.7)——量表奖励操作性完整性，"
                  "会把'讲得更透但没给平局率/CI'判成更差。",
     "scope": "本实验的两个任务(Saucer 机制诊断、Duel 对手建模)、中等能力子代理、单次采样",
     "evidence_level": "SUPPORTED",
     "limitations": "n 极小(2 任务×1 份/条件)，分数差异都在量表分辨率内，不得当作结论；"
                    "评审者是模型且量表未独立验证(高一致性可能只是同样宽松)；任务与材料同源这一"
                    "无法排除；未跑重复采样因此无方差；E 的生成条件与其它条件不同；"
                    "本实验不能支持也不能否定'可执行知识改善决策'，只能说明本次测量不了",
     "origin": "SELF_GENERATED", "form": "DECLARATIVE", "acquisition": "EXPERIENCE",
     "epistemic_status": "SUPPORTED",
     "why_it_matters": "一个所有样本都满分的量表不是测量；而'用自研量表比较不同风格的模型'会把"
                       "形式差异读成能力差异"},
    [RESULTS, PROTO])
rel("EV:exp:m0m1m2e", "SUPPORTS", "CLM:K26:knowledge-gap")

# the methodology claim: the comparison WAS run, and it did NOT support the claim
p = pathlib.Path('kb/data/knowledge.jsonl')
rows = [json.loads(l) for l in p.read_text(encoding='utf-8').splitlines() if l.strip()]
for r in rows:
    if r.get('id') == 'CLM:K26:methodology':
        d = r['data']
        d['evidence_provided'] = ["controlled_comparison", "blinded_review"]
        d['controlled_comparison_id'] = "EV:exp:m0m1m2e"
        d['blinded_review_id'] = "EV:exp:m0m1m2e"
        d['evidence_outcome'] = "NEGATIVE / INCONCLUSIVE"
        d['evidence_note'] = ("the comparison was executed with a pre-registered protocol and blind "
                              "scoring; it did NOT support the claim (the rubric saturated and the one "
                              "task with a discipline gap did show a behavioural gain). The claim "
                              "therefore stays NOT_ESTABLISHED -- the evidence was produced, it simply "
                              "does not support the statement.")
        d['epistemic_status'] = "NOT_ESTABLISHED"
p.write_text(NL.join(json.dumps(r, ensure_ascii=False) for r in rows) + NL, encoding='utf-8')
print("  CLM:K26:methodology 已更新(证据已产生, 结论为负 -> 保持 NOT_ESTABLISHED)")

pathlib.Path(".work/kb_spec_exp.json").write_text(
    json.dumps({"records": records, "relations": relations}, ensure_ascii=False, indent=1), encoding='utf-8')
print(f"  spec: {len(records)} records, {len(relations)} relations")
