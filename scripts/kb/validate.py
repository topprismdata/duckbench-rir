#!/usr/bin/env python3
"""Validate the DuckBench research knowledge graph (kb/data/*.jsonl) against kb/ontology.

Exit 0 = all gates pass. Errors are printed with the entity/relation id.
"""
import json, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import refresh_refs  # noqa: E402  -- the worktree-aware path resolver lives next door
import factlayer  # noqa: E402  -- streams the 3.8 GB knowledge.jsonl without materializing snapshots

ROOT = Path(__file__).resolve().parents[2]
KB = ROOT / "kb"
ONTO = json.loads((KB / "ontology/ontology.json").read_text())
TYPES = ONTO["types"]
RELS = set(ONTO["relations"])
COMMON = ["id", "type", "schema_version", "label", "recorded_at", "created_by", "origin", "source_refs", "data"]

errors, warnings = [], []


def load(name):
    p = KB / "data" / f"{name}.jsonl"
    return factlayer.load_entities(p)


def main():
    ents, rels = [], []
    for name in ("domain", "assets", "experiments", "evaluations", "knowledge", "learning"):
        ents += load(name)
    rels = factlayer.load_entities(KB / "data/relations.jsonl")

    ids = {}
    for e in ents:
        for f in COMMON:
            if f not in e:
                errors.append(f"{e.get('id','?')}: missing field {f}")
        eid, typ = e.get("id", ""), e.get("type")
        if typ not in TYPES:
            errors.append(f"{eid}: unknown type {typ}")
            continue
        pref = TYPES[typ]["prefix"]
        if not eid.startswith(pref + ":"):
            errors.append(f"{eid}: id prefix should be {pref}:")
        if eid in ids:
            errors.append(f"{eid}: duplicate id")
        ids[eid] = e
        for f in TYPES[typ]["required"]:
            if f not in e.get("data", {}):
                errors.append(f"{eid}: data.{f} missing (required by {typ})")
        refs = e.get("source_refs", [])
        if not isinstance(refs, list):
            errors.append(f"{eid}: source_refs is not a list")
            refs = []
        for s in refs:
            if not isinstance(s, dict):
                errors.append(f"{eid}: source_ref is not an object: {s!r}")
                continue
            if s.get("kind") == "REPOSITORY_FILE" and s.get("path"):
                # the artifact may live in a gitignored directory of a sibling worktree
                # (duck-rl/submissions/, duck-rl/home/); it is present in the repository,
                # not in this checkout, so a plain ROOT/path probe cries wolf.
                mine, others = refresh_refs.resolve(s["path"])
                if mine is None and not others:
                    warnings.append(f"{eid}: source_ref path missing {s['path']}")
                elif s["path"] not in refresh_refs.tracked_paths():
                    warnings.append(
                        f"{eid}: source_ref file is not tracked by git (it lives in a gitignored "
                        f"store, so a fresh clone cannot open it); verify it against the "
                        f"recorded sha256 {s['path']}")

    for r in rels:
        a, b, rel = r.get("from"), r.get("to"), r.get("relation")
        if rel not in RELS:
            errors.append(f"relation {a} -{rel}-> {b}: unknown relation")
        if a not in ids:
            errors.append(f"relation from unknown {a}")
        if b not in ids:
            errors.append(f"relation to unknown {b}")

    # G1/G3 precompute: TransferAssessments that validate a competency's transferability
    # (VALIDATES_COMPETENCY: TRA -> SKL), and any Counterexample connected to a competency.
    tra_records = {e["id"]: e for e in ents if e["type"] == "TransferAssessment"}
    tra_for = {}
    for r in rels:
        if r.get("relation") == "VALIDATES_COMPETENCY" and r.get("from") in tra_records:
            tra_for.setdefault(r["to"], []).append(r["from"])

    def _contradictions(cid):
        out = []
        for r in rels:
            if r["from"] == cid or r["to"] == cid:
                other = r["to"] if r["from"] == cid else r["from"]
                if other in ids and ids[other].get("type") == "Counterexample":
                    out.append(other)
        return out
    # closure gates
    sups = {r["to"] for r in rels if r["relation"] in ("SUPPORTS", "REFUTES")}
    tested = {r["to"] for r in rels if r["relation"] == "TESTED_BY"}

    # Pre-launch decisions are frozen by id + content digest (kb/decision-policy/legacy.json).
    # A legacy record that was edited would masquerade as a post-launch frozen decision, and
    # a decision that is not in the registry must carry the post-launch scheme marker.
    try:
        import decide
        legacy = decide.legacy_registry(ROOT)
    except Exception as exc:  # noqa: BLE001
        legacy = None
        errors.append(f"decision registry unreadable: {exc}")
    if legacy is not None:
        if not legacy:
            errors.append(f"{decide.LEGACY_FILE} holds no pre-launch decision: the "
                          "registry that separates the old records from the frozen ones "
                          "is missing")
        for e in ents:
            if e.get("type") != "Decision":
                continue
            digest = decide.legacy_digest(e)
            frozen = legacy.get(e["id"])
            if frozen is not None:
                if digest != frozen:
                    errors.append(f"{e['id']}: pre-launch decision content changed "
                                  f"(frozen {frozen}, current {digest}); a legacy record "
                                  "must not be edited")
            elif e.get("data", {}).get("scheme") != decide.SCHEME:
                errors.append(f"{e['id']}: decision is neither a frozen pre-launch record "
                              f"nor a post-launch graph decision (no {decide.SCHEME} marker)")

    for e in ents:
        if e["type"] == "Claim":
            if e["id"] not in sups and not e.get("source_refs"):
                errors.append(f"{e['id']}: claim has no SUPPORTS edge and no source_refs")
            # R9 (policy DEC:KB-POLICY-01): a claim taken from an external model must carry the
            # ORIGINAL TEXT of that advice (under kb/external/) and a link from the resource that
            # holds it -- "the model said so" is not evidence.
            if e.get("data", {}).get("origin") == "EXTERNAL_ADVICE":
                refs = e.get("source_refs", [])
                has_text = any(str(s.get("path", "")).startswith("kb/external/") for s in refs)
                # the link may come from the resource that holds the text, or from the activity
                # that used that resource (LA --USES_RESOURCE--> LR)
                ext_resources = {
                    ent["id"] for ent in ents
                    if ent.get("type") == "LearningResource"
                    and str(ent.get("data", {}).get("artifact_ref", "")).startswith("kb/external/")
                }
                via_activity = {
                    r["from"] for r in rels
                    if r["relation"] == "USES_RESOURCE" and r["to"] in ext_resources
                }
                has_link = any(
                    r["to"] == e["id"] and r["relation"] == "YIELDS_KNOWLEDGE"
                    and (r["from"] in ext_resources or r["from"] in via_activity)
                    for r in rels
                )
                if not has_text:
                    errors.append(f"{e['id']}: EXTERNAL_ADVICE claim without the original text under "
                                  f"kb/external/ (policy DEC:KB-POLICY-01)")
                if not has_link:
                    errors.append(f"{e['id']}: EXTERNAL_ADVICE claim not linked to the resource that "
                                  f"holds the original text (LR:* --YIELDS_KNOWLEDGE--> claim)")
            # R10: a leaderboard result is not evidence that the METHODOLOGY works. A claim about
            # the framework's effect needs a controlled comparison, a blinded review and a defined
            # scope; until those exist its status stays NOT_ESTABLISHED.
            if e.get("data", {}).get("claim_type") == "METHODOLOGY_EFFECTIVENESS_CLAIM":
                d = e["data"]
                # `required_evidence` is the CHECKLIST (what would be needed);
                # `evidence_provided` is what actually exists. Only the latter can support a
                # claim of effectiveness -- a checklist is a wish, not evidence.
                provided = set(d.get("evidence_provided") or [])
                need = {"controlled_comparison", "blinded_review"}
                missing = need - provided
                if not d.get("scope"):
                    errors.append(f"{e['id']}: METHODOLOGY_EFFECTIVENESS_CLAIM without a scope")
                status = d.get("epistemic_status") or d.get("evidence_level")
                if status in ("SUPPORTED", "VERIFIED", "CONFIRMED") and missing:
                    errors.append(f"{e['id']}: METHODOLOGY_EFFECTIVENESS_CLAIM is marked {status} "
                                  f"but evidence_provided lacks {sorted(missing)} (a rank, a single "
                                  f"success or perfect rule compliance cannot stand in for them)")
                # naming evidence is not the same as having it: the cited ids must exist
                if status in ("SUPPORTED", "VERIFIED", "CONFIRMED"):
                    for key in ("controlled_comparison_id", "blinded_review_id"):
                        ref = d.get(key)
                        if not ref:
                            errors.append(f"{e['id']}: METHODOLOGY_EFFECTIVENESS_CLAIM is marked "
                                          f"{status} but names no {key}")
                        elif ref not in ids:
                            errors.append(f"{e['id']}: {key} points at {ref}, which does not exist "
                                          f"in the ledger")
                if missing and status not in ("SUPPORTED", "VERIFIED", "CONFIRMED"):
                    # not an error: an honest NOT_ESTABLISHED claim records what is still missing
                    d.setdefault("evidence_still_missing", sorted(missing))
        if e["type"] == "Hypothesis":
            st = e["data"].get("status")
            if st in ("SUPPORTED", "FALSIFIED") and e["id"] not in tested:
                errors.append(f"{e['id']}: closed hypothesis has no TESTED_BY")
        if e["type"] == "Exclusion":
            rr = e["data"].get("reason_ref")
            if rr and rr not in ids:
                errors.append(f"{e['id']}: reason_ref {rr} unknown")
        if e["type"] == "MetricResult":
            if not any(r["from"] == e["id"] and r["relation"] == "EVALUATED_ON" for r in rels):
                errors.append(f"{e['id']}: MetricResult without EVALUATED_ON")
        if e["type"] == "CompetencyAssessment":
            fr = [r["to"] for r in rels if r["from"] == e["id"] and r["relation"] == "FOLLOWS_ASSESSMENT_SPEC"]
            if fr and fr[0] != e["data"].get("spec_ref"):
                errors.append(f"{e['id']}: data.spec_ref {e['data'].get('spec_ref')} != FOLLOWS edge {fr[0]}")
            sp = ids.get(e["data"].get("spec_ref"), {})
            if sp.get("data", {}).get("competency_ref") != e["data"].get("competency_ref"):
                errors.append(f"{e['id']}: spec {e['data'].get('spec_ref')} is for a different competency")
            for need in ("DEMONSTRATED_BY", "FOLLOWS_ASSESSMENT_SPEC", "ASSESSES_LEARNER"):
                if not any(r["from"] == e["id"] and r["relation"] == need for r in rels):
                    errors.append(f"{e['id']}: CompetencyAssessment missing {need}")
        if e["type"] == "LearningActivity":
            if not any(r["from"] == e["id"] and r["relation"] == "PERFORMED_BY" for r in rels):
                errors.append(f"{e['id']}: LearningActivity missing PERFORMED_BY")
            if e["data"].get("outcome") not in ("SUCCESS", "PARTIAL", "FAILED", "ABANDONED"):
                errors.append(f"{e['id']}: invalid outcome")
        if e["type"] == "TransferAssessment":
            if not any(r["from"] == e["id"] and r["relation"] == "TRANSFERS_ASSET" for r in rels):
                warnings.append(f"{e['id']}: TransferAssessment without TRANSFERS_ASSET")
        if e["type"] == "Competency":
            d = e["data"]
            # G2: a K-plane capability must not claim A-plane authority. authority_level is a
            # forbidden field -- its presence is a silent K->A越权, which ADR-001 prohibits by default.
            if d.get("authority_level") is not None:
                errors.append(f"{e['id']}: Competency claims authority_level={d['authority_level']!r}; "
                              f"K-plane capability must not claim authority (ADR-001 promotion matrix)")
            status = d.get("lifecycle_status")
            if status is None:
                warnings.append(f"{e['id']}: lifecycle_status not set; treated as candidate "
                              f"(set it to promote)")
                continue
            valid_states = ("candidate", "observed", "validated-local", "validated-transfer",
                            "stable", "disputed", "deprecated")
            if status not in valid_states:
                errors.append(f"{e['id']}: invalid lifecycle_status {status!r}")
                continue
            if status in ("candidate", "observed"):
                continue
            # positive transfer targets linked to this competency (validated-transfer breadth)
            pos_targets = {
                tra_records[t]["data"].get("target_scope_ref")
                for t in tra_for.get(e["id"], [])
                if tra_records[t]["data"].get("outcome") == "POSITIVE"
            }
            has_assessment = any(r["from"] == e["id"] and r["relation"] == "ASSESSES_COMPETENCY"
                                 for r in rels)
            if status == "validated-local":
                if not pos_targets and not has_assessment:
                    errors.append(f"{e['id']}: validated-local requires >=1 POSITIVE transfer or a "
                                  f"CompetencyAssessment; none linked")
            elif status == "validated-transfer":
                if len(pos_targets) < 2:
                    errors.append(f"{e['id']}: validated-transfer requires >=2 distinct POSITIVE "
                                  f"transfer targets (ADR-001/crystallization-cycle); found {sorted(pos_targets)}")
            elif status == "stable":
                if len(pos_targets) < 2:
                    errors.append(f"{e['id']}: stable requires >=2 distinct POSITIVE transfer targets")
                cex = _contradictions(e["id"])
                if cex:
                    errors.append(f"{e['id']}: stable competency has unresolved contradiction via {cex}")
            elif status == "disputed":
                cex = _contradictions(e["id"])
                neg_tra = [t for t in tra_for.get(e["id"], [])
                           if tra_records[t]["data"].get("outcome") == "NEGATIVE"]
                if not cex and not neg_tra:
                    errors.append(f"{e['id']}: disputed competency must link contradicting evidence "
                                  f"(Counterexample or NEGATIVE transfer)")
            elif status == "deprecated":
                if any(r["from"] == e["id"] and r["relation"] == "DEVELOPS_COMPETENCY" for r in rels):
                    errors.append(f"{e['id']}: deprecated competency is still the target of "
                                  f"DEVELOPS_COMPETENCY")
        if e["type"] == "CompetitionAttempt":
            if e["data"].get("rank") == 1 and not any(
                    r["from"] == e["id"] and r["relation"] == "SUPPORTS" for r in rels):
                warnings.append(f"{e['id']}: champion attempt not linked to a claim")

    for w in warnings:
        print("WARN", w)
    for err in errors:
        print("ERROR", err)
    print(f"entities={len(ents)} relations={len(rels)} warnings={len(warnings)} errors={len(errors)}")
    sys.exit(1 if errors else 0)


if __name__ == "__main__":
    main()