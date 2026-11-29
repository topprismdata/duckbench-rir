import json, pathlib
TS = "2026-11-29T05:10:00Z"
R29 = {"kind": "REPOSITORY_FILE", "path": "r29/GPT-PROTOCOL.md", "sha256": None, "verification": "UNVERIFIED"}
V = {"kind": "REPOSITORY_FILE", "path": "r29/gpt-verdicts/round4-final-signoff.md", "sha256": None, "verification": "UNVERIFIED"}
records, relations = [], []
def rec(i, t, label, data, refs=None, origin="NATIVE"):
    records.append({"id": i, "type": t, "schema_version": "0.1.0", "label": label, "recorded_at": TS,
                    "created_by": "agent", "origin": origin, "source_refs": refs or [R29], "data": data})
def rel(f, r, t): relations.append({"from": f, "relation": r, "to": t})
rec("LR:protocol:r29-gpt", "LearningResource", "the second agent's GPT discussion protocol (Sprint)",
    {"resource_kind": "PROTOCOL", "artifact_ref": "r29/GPT-PROTOCOL.md", "version": "2",
     "origin_ref": "another agent in this repository, working on the Sprint challenge",
     "topic": "per-round mandatory items (paper + section/figure + <=40-word verbatim quote + "
              "transferability limits), downgrade-without-source, our own verification, "
              "recorded disagreements, verbatim archiving of every verdict",
     "notable": "stricter than ours on citations (section/figure + verbatim quote), weaker than "
                "ours on executability (no machine-checked rule package)"}, [R29])
rec("ART:r29:verdicts", "EvidenceArtifact", "the archived GPT verdicts of the second instantiation",
    {"path": "r29/gpt-verdicts", "sha256": None, "verification": "UNVERIFIED",
     "note": "round1..6 markdown files, each archived with a hash"}, [V])
rec("ART:r29:literature", "EvidenceArtifact", "the verified literature pages of the second instantiation",
    {"path": "r29/literature/verify", "sha256": None, "verification": "UNVERIFIED",
     "note": "9 arXiv abstract pages fetched and stored locally, plus per-paper notes with sha256"}, [R29])
rec("CLM:K26:two-instantiations", "Claim",
    "the method was instantiated twice, independently, and both instances produced isomorphic failures",
    {"statement": "本仓库里出现了两次独立的方法论实例化：本 agent 的 Steps 线(10 轮 GPT 讨论 + 机器可执行规范包)"
                  "与另一个 agent 的 Sprint 线(7 轮 GPT 讨论 + r29/GPT-PROTOCOL.md 的更严引用协议)。"
                  "两者不是受控实验，但它们各自独立产出了同构的教训(显示值/口径不能当证据、机制解释要先问"
                  "该量能否影响被测指标、外部评审的侧重也需文献交叉验证)，这构成方法可迁移性的弱证据。",
     "scope": "本仓库内的两个 agent 实例；不同任务、不同模型、不同评测口径，不能做因果比较",
     "evidence_level": "SUPPORTED",
     "limitations": "两次实例化都不是方法论有效性的证明(F1-F5 一项未跑)；'同构教训'是定性比对，"
                    "没有编码判据；r29 的实验结论尚未并入本 agent 的账本做交叉核验",
     "origin": "SELF_GENERATED", "form": "DECLARATIVE", "acquisition": "EXPERIENCE",
     "epistemic_status": "SUPPORTED",
     "next": "把 r29 的文献核验语料与 verdict 纳入同一事实层，并按合并协议显式化潜在语义冲突"},
    [R29, V])
rel("LR:protocol:r29-gpt", "YIELDS_KNOWLEDGE", "CLM:K26:two-instantiations")
rel("ART:r29:verdicts", "SUPPORTS", "CLM:K26:two-instantiations")
rel("ART:r29:literature", "SUPPORTS", "CLM:K26:two-instantiations")
pathlib.Path(".work/kb_spec_r29.json").write_text(
    json.dumps({"records": records, "relations": relations}, ensure_ascii=False, indent=1), encoding="utf-8")
print(f"  spec: {len(records)} records, {len(relations)} relations")
