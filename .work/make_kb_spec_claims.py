import json, pathlib
TS = "2026-11-29T04:40:00Z"
K26 = {"kind": "REPOSITORY_FILE", "path": "kb/K26-steps-chain-rebuilt-on-windows.md",
       "sha256": None, "verification": "UNVERIFIED"}
PAPER = {"kind": "REPOSITORY_FILE", "path": "papers/methodology-sop.md",
         "sha256": None, "verification": "UNVERIFIED"}
REVIEW = {"kind": "REPOSITORY_FILE", "path": "papers/gpt-methodology-review.md",
          "sha256": None, "verification": "UNVERIFIED"}
records, relations = [], []
def rec(i, t, label, data, refs=None, origin="SELF_GENERATED", extra=None):
    r = {"id": i, "type": t, "schema_version": "0.1.0", "label": label, "recorded_at": TS,
         "created_by": "agent", "origin": origin, "source_refs": refs if refs is not None else [K26],
         "data": data}
    if extra: r.update(extra)
    records.append(r); return i
def rel(f, r, t): relations.append({"from": f, "relation": r, "to": t})

# the two publications as resources
rec("LR:paper:methodology", "LearningResource", "the methodology paper (v2, after the 10-round review)",
    {"resource_kind": "PUBLICATION", "artifact_ref": "papers/methodology-sop.md", "version": "2.0",
     "origin_ref": "this project; reviewed adversarially by another model over 10 rounds",
     "topic": "how observed failures in resource-constrained agent engineering are turned into "
              "auditable constraints, executable checks and testable hypotheses",
     "claims_not_made": ["that the leaderboard result was caused by the framework",
                         "that the mechanisms are proven in general"]}, [PAPER])
rec("LR:paper:gpt-review", "LearningResource", "the ten-round critical review record",
    {"resource_kind": "REVIEW_RECORD", "artifact_ref": "papers/gpt-methodology-review.md",
     "version": "1", "origin_ref": "10 rounds with a frontier model on 2026-11-29 (same chat context)",
     "topic": "structural critique of the knowledge ledger, the SOP, the external-advice discipline, "
              "the citation gate, and the paper's own wording",
     "not_a_validation": "ten rounds of critique are NOT ten independent validations; it is "
                         "transparency material about the design process"}, [REVIEW])
rel("LR:paper:gpt-review", "YIELDS_KNOWLEDGE", "LR:paper:methodology")

# the performance claim (a result) and the methodology claim (a hypothesis about the framework)
rec("CLM:K26:perf", "Claim", "the Steps v4 submission took first place",
    {"statement": "本次 s2c 提交在 Steps v4 隐藏集(24 个种子)取得 5.234 s、排名第 1（attempt po1f7ho7z8i4）",
     "scope": "SCP:steps:v4 / 提交时点 2026-11-29 / 24 个隐藏种子",
     "evidence_level": "SUPPORTED", "limitations":
        "不能证明该排名在其它种子分布或其它任务下可复现；不能证明方法论导致了该排名；"
        "本地全分布显示 6.2% 的种子未完赛，best-half 口径掩盖了这一点",
     "origin": "SELF_GENERATED", "form": "DECLARATIVE", "acquisition": "EXPERIENCE",
     "epistemic_status": "SUPPORTED",
     "claim_type": "PERFORMANCE_CLAIM"}, [K26])
rec("CLM:K26:methodology", "Claim", "does this framework actually improve agent decision quality?",
    {"statement": "结构化知识与可执行规范是否改善了 agent 的实验决策质量——目前未建立",
     "scope": "本项目的方法框架（知识账本 + 规范 + 评审纪律）；适用性边界见论文 §8",
     "required_evidence": ["controlled_comparison", "blinded_review", "scope_definition"],
     "evidence_level": "UNKNOWN", "epistemic_status": "NOT_ESTABLISHED",
     "limitations": "当前只有一次成功案例与若干机制级测试；F1–F5 证伪协议已定义但尚未执行；"
                    "M0/M1/M2/E 盲评对照是唯一能直接检验本主张的实验",
     "origin": "SELF_GENERATED", "form": "DECLARATIVE", "acquisition": "EXPERIENCE",
     "claim_type": "METHODOLOGY_EFFECTIVENESS_CLAIM",
     "forbidden_sole_support": ["leaderboard_rank", "single_successful_run", "execution_compliance"]},
    [PAPER, REVIEW])
rel("CLM:K26:perf", "SUPPORTS", "CLM:K26:methodology") if False else None
rel("LR:paper:methodology", "YIELDS_KNOWLEDGE", "CLM:K26:methodology")
rel("LR:paper:gpt-review", "YIELDS_KNOWLEDGE", "CLM:K26:methodology")
# NOT a SUPPORTS edge on purpose: the performance claim may not support the methodology claim.
# (R10: leaderboard_rank as sole support of a methodology claim is forbidden.)
relations = [r for r in relations if r]
pathlib.Path(".work/kb_spec_claims.json").write_text(
    json.dumps({"records": records, "relations": relations}, ensure_ascii=False, indent=1), encoding="utf-8")
print(f"  spec: {len(records)} records, {len(relations)} relations")
