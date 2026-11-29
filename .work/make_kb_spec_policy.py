import json, pathlib

TS = "2026-11-29T03:00:00Z"
K26 = {"kind": "REPOSITORY_FILE", "path": "kb/K26-steps-chain-rebuilt-on-windows.md",
       "sha256": None, "verification": "UNVERIFIED"}
R1 = {"kind": "REPOSITORY_FILE", "path": "kb/external/gemini-round1_adjudication.md",
      "sha256": None, "verification": "UNVERIFIED"}
R2 = {"kind": "REPOSITORY_FILE", "path": "kb/external/gemini-round2_framework.md",
      "sha256": None, "verification": "UNVERIFIED"}

records, relations = [], []


def rec(i, t, label, data, refs=None):
    records.append({"id": i, "type": t, "schema_version": "0.1.0", "label": label,
                    "recorded_at": TS, "created_by": "agent", "origin": "NATIVE",
                    "source_refs": refs or [], "data": data})


def rel(f, r, t):
    relations.append({"from": f, "relation": r, "to": t})


# ---- the standing policy (the user's rule) ----
rec("DEC:KB-POLICY-01", "Decision", "外部建议入库规则：必须带出处与原文，并入库为真理",
    {"statement": "凡外部模型（Gemini 等）给出的建议、裁决与机制设计，必须：(1) 基于专业资料或论文，"
                  "给出可核查出处；(2) 给出支撑结论的原文引用（英文原句 + 中文解释）；"
                  "(3) 明确区分「有出处的论断」与「无出处的判断」；(4) 指出不确定与适用边界。"
                  "并把原文记录进知识库（kb/external/）作为真理；找不到出处就直说「这是我的判断，找不到出处」，"
                  "不得编造引用。",
     "decided_at": "2026-11-29T02:40:00Z", "authority": "user",
     "scope": "SCP:all",
     "enforcement": "scripts/kb/validate.py 的 R9 规则：origin=EXTERNAL_ADVICE 的 claim 必须有 "
                    "kb/external/ 下的原文引用与一条 YIELDS_KNOWLEDGE 边；"
                    "另有一条 TTSR 规则在输出「外部建议/按某模型的裁决」时要求给出出处"},
    [K26])

# ---- the two advice rounds, as KB resources with their original text ----
rec("LR:gemini:round1-adjudication", "LearningResource", "Gemini 裁决原文（第一轮）",
    {"resource_kind": "EXTERNAL_ADVICE", "artifact_ref": "kb/external/gemini-round1_adjudication.md",
     "version": "1", "origin_ref": "Gemini conversation 337ea9c8bd2dee78 (2026-11-28)",
     "topic": "long-horizon RL training: step cap, SIGTERM export semantics, checkpoint write load, "
               "thermal throttling, budget split, the selection-pool / hold-out methodology"},
    [R1])
rec("LR:gemini:round2-framework", "LearningResource", "Gemini 框架设计原文（第二轮）",
    {"resource_kind": "EXTERNAL_ADVICE", "artifact_ref": "kb/external/gemini-round2_framework.md",
     "version": "1", "origin_ref": "Gemini conversation 917a431730163ab6 (2026-11-28)",
     "topic": "three-layer hard control surface: runtime resource lock (hook), pre-launch compute "
               "contract (manifest + validator + mutation tests), honesty rule (TTSR)"},
    [R2])

# the activity that consumed them, and what it yielded
rec("LA:adopt-gemini-framework", "LearningActivity", "把 Gemini 的两轮建议落成机制",
    {"activity_kind": "ADOPT_EXTERNAL_ADVICE", "learner_ref": "LRN:duckbench-team",
     "started_at": "2026-11-28T22:00:00Z", "outcome": "SUCCESS",
     "objective_refs": ["OBJ:steps:independent"],
     "duration": {"minutes": 120, "source": "estimated"},
     "what_it_produced": ["~/.omp/agent/extensions/resource-guard.ts",
                          "~/.omp/agent/rules/enforce-budget-contract.md",
                          "~/.omp/agent/skills/long-horizon-resource-gate/",
                          "scripts/rl/{run_manifest.json,validate_budget.py,test_budget_gates.py,run_with_lock.sh}"],
     "note": "the advice was adopted as mechanisms, not as prose; every rule it produced has a "
             "mutation test or a command-level acceptance"},
    [K26])
rel("LA:adopt-gemini-framework", "PERFORMED_BY", "LRN:duckbench-team")
rel("LA:adopt-gemini-framework", "USES_RESOURCE", "LR:gemini:round1-adjudication")
rel("LA:adopt-gemini-framework", "USES_RESOURCE", "LR:gemini:round2-framework")
for c in ("CLM:K26:rate", "CLM:K26:select", "CLM:K26:budget"):
    rel("LA:adopt-gemini-framework", "YIELDS_KNOWLEDGE", c)

pathlib.Path(".work/kb_spec_policy.json").write_text(
    json.dumps({"records": records, "relations": relations}, ensure_ascii=False, indent=1), encoding="utf-8")
print(f"  spec: {len(records)} records, {len(relations)} relations")
