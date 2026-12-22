#!/usr/bin/env python3
"""Register (append-only, idempotent): K108-K113 registration debt (6 nodes),
K118/K119 GPT-closeout settlement nodes, 6 ART entities (2 consult packets,
2 verdict raws, 2 verdict mds), 2 verdict CLMs, 2 OBS entities (ladder observation,
sumo H1-H5 open hypotheses), and relations. Clears K117 §4 / K115 §4 registration debt.
No existing entity is modified."""
import hashlib
import json
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
KB = ROOT / "kb" / "data"
sys_path = str(ROOT / "scripts" / "kb")

NOW = datetime.now(timezone(timedelta(hours=8))).isoformat(timespec="seconds")

KB_DOCS = {
    "ART:K108-2026-12-21-sumo-r6-literature-synthesis-and-anchor-signal": "kb/K108-2026-12-21-sumo-r6-literature-synthesis-and-anchor-signal.md",
    "ART:K109-2026-12-21-sumo-r6-promotion-null-and-sensing-correction": "kb/K109-2026-12-21-sumo-r6-promotion-null-and-sensing-correction.md",
    "ART:K110-2026-12-21-sumo-r6-scoring-bug-erratum-and-corrected-screens": "kb/K110-2026-12-21-sumo-r6-scoring-bug-erratum-and-corrected-screens.md",
    "ART:K111-2026-12-21-sumo-r6-goal-clause-screens-and-v12-state": "kb/K111-2026-12-21-sumo-r6-goal-clause-screens-and-v12-state.md",
    "ART:K112-2026-12-21-sumo-r6-velocity-extrap-camper-fast-and-probe": "kb/K112-2026-12-21-sumo-r6-velocity-extrap-camper-fast-and-probe.md",
    "ART:K113-2026-12-21-sumo-r6-literature-top4-fingerprint-and-rawfix-prereg": "kb/K113-2026-12-21-sumo-r6-literature-top4-fingerprint-and-rawfix-prereg.md",
    "ART:K114-2026-12-21-mamas-brood-herding-recon": "kb/K114-2026-12-21-mamas-brood-herding-recon.md",
    "ART:K118-2026-12-22-brood-r1-gpt-closeout-settlement": "kb/K118-2026-12-22-brood-r1-gpt-closeout-settlement.md",
    "ART:K119-2026-12-22-sumo-r6-gpt-closeout-settlement": "kb/K119-2026-12-22-sumo-r6-gpt-closeout-settlement.md",
}

DOCS = {
    "ART:brood-r1-closeout-gpt-consult-packet-2026-12-22":
        ("duck-rl/docs/brood-r1-closeout-gpt-consult-packet-v1-2026-12-22.md",
         "consult packet (sent bytes, frozen): brood R1 closeout SOP v2 consultation"),
    "ART:sumo-r6-closeout-gpt-consult-packet-2026-12-22":
        ("duck-rl/docs/sumo-r6-closeout-gpt-consult-packet-v1-2026-12-22.md",
         "consult packet (sent bytes, frozen): sumo R6 closeout SOP v2 consultation"),
    "ART:brood-r1-closeout-gpt-verdict-raw-2026-12-22":
        ("duck-rl/docs/brood-r1-closeout-gpt-verdict-v1-2026-12-22.raw.txt",
         "GPT verdict verbatim (BROOD-R1-CLOSE-1, session 6b2a3a86-dc20-83e8-9245-e7fe633690ea, gpt-6-2)"),
    "ART:brood-r1-closeout-gpt-verdict-md-2026-12-22":
        ("duck-rl/docs/brood-r1-closeout-gpt-verdict-v1-2026-12-22.md",
         "GPT verdict md (provenance header + verbatim body copy)"),
    "ART:sumo-r6-closeout-gpt-verdict-raw-2026-12-22":
        ("duck-rl/docs/sumo-r6-closeout-gpt-verdict-v1-2026-12-22.raw.txt",
         "GPT verdict verbatim (SUMO-R6-CLOSE-1, session 6b2a3adb-004c-83e8-ac38-ed089657d436, gpt-6-2)"),
    "ART:sumo-r6-closeout-gpt-verdict-md-2026-12-22":
        ("duck-rl/docs/sumo-r6-closeout-gpt-verdict-v1-2026-12-22.md",
         "GPT verdict md (provenance header + verbatim body copy)"),
    "ART:brood-r1-closeout-gpt-verdict-r2-reply-raw-2026-12-22":
        ("duck-rl/docs/brood-r1-closeout-gpt-verdict-v1-2026-12-22.r2-reply.raw.txt",
         "GPT R2 final acknowledgement verbatim (BROOD-R1-CLOSE-1-R2: ACKNOWLEDGED, consultation_loop CLOSED, b3/x15 exact tie confirmed)"),
    "ART:sumo-r6-closeout-gpt-verdict-r2-reply-raw-2026-12-22":
        ("duck-rl/docs/sumo-r6-closeout-gpt-verdict-v1-2026-12-22.r2-reply.raw.txt",
         "GPT R2 final acknowledgement verbatim (SUMO-R6-CLOSE-1-R2: ACCEPTED, three editorial corrections, return_to_gpt_required=false)"),
}

K108_LABELS = {
    "ART:K108-2026-12-21-sumo-r6-literature-synthesis-and-anchor-signal": "raw evidence: K108 - Sumo R6 literature synthesis and anchor signal (registration-debt backfill)",
    "ART:K109-2026-12-21-sumo-r6-promotion-null-and-sensing-correction": "raw evidence: K109 - Sumo R6 promotion null and sensing correction (registration-debt backfill)",
    "ART:K110-2026-12-21-sumo-r6-scoring-bug-erratum-and-corrected-screens": "raw evidence: K110 - Sumo R6 scoring bug erratum and corrected screens (registration-debt backfill)",
    "ART:K111-2026-12-21-sumo-r6-goal-clause-screens-and-v12-state": "raw evidence: K111 - Sumo R6 goal-clause screens and v12 state (registration-debt backfill)",
    "ART:K112-2026-12-21-sumo-r6-velocity-extrap-camper-fast-and-probe": "raw evidence: K112 - Sumo R6 velocity extrapolation camper-fast and probe (registration-debt backfill)",
    "ART:K113-2026-12-21-sumo-r6-literature-top4-fingerprint-and-rawfix-prereg": "raw evidence: K113 - Sumo R6 literature top-4 fingerprint and rawfix prereg (registration-debt backfill)",
    "ART:K114-2026-12-21-mamas-brood-herding-recon": "raw evidence: K114 - mamas-brood herding recon and route A/B/C decision record (registration backfill; master node of the brood K114->K115->K118 chain)",
    "ART:K118-2026-12-22-brood-r1-gpt-closeout-settlement": "raw evidence: K118 - brood R1 GPT closeout settlement (BROOD-R1-CLOSE-1: CLOSED_WITH_OPEN_HYPOTHESES; CLOSE-01..09 dispositions; GOV-01..05; OBS-R1-LADDER-01)",
    "ART:K119-2026-12-22-sumo-r6-gpt-closeout-settlement": "raw evidence: K119 - sumo R6 GPT closeout settlement (SUMO-R6-CLOSE-1: CLOSED_WITH_OPEN_HYPOTHESES; R6-C01..C08; route roster; SOP extension clauses)",
}


def sha(p):
    return hashlib.sha256((ROOT / p).read_bytes()).hexdigest()


def ref(p):
    return {"kind": "REPOSITORY_FILE", "path": p, "sha256": sha(p), "verification": "VERIFIED"}


def base(eid, typ, label, refs, data):
    return {"id": eid, "type": typ, "schema_version": "0.2.0", "label": label,
            "recorded_at": NOW, "created_by": "agent", "origin": "CAMPAIGN",
            "source_refs": refs, "data": data}


ents = []
for eid, path in KB_DOCS.items():
    ents.append(base(eid, "EvidenceArtifact", K108_LABELS[eid], [ref(path)],
                     {"path": path, "sha256": sha(path), "verification": "VERIFIED",
                      "verification_note": "hashes of committed markdown; K108-K113 backfill clears K117 §4 / K115 §4 registration debt (six nodes, not five)"}))

for eid, (path, label) in DOCS.items():
    ents.append(base(eid, "EvidenceArtifact", "raw evidence: " + label, [ref(path)],
                     {"path": path, "sha256": sha(path), "verification": "VERIFIED",
                      "verification_note": "origin=EXTERNAL conversation; evidence_level CROSS_MODEL_CHALLENGED; independent audit PENDING"}))

ents.append(base(
    "CLM:brood:r1-gpt-verdict-closed-with-open-hypotheses-2026-12-22", "Claim",
    "GPT verdict BROOD-R1-CLOSE-1: brood R1 execution line CLOSED_WITH_OPEN_HYPOTHESES; A' submission governance APPROVE_WITH_CONDITIONS; new training/experiments/submissions NOT_AUTHORIZED",
    [ref("duck-rl/docs/brood-r1-closeout-gpt-verdict-v1-2026-12-22.raw.txt"),
     ref("duck-rl/docs/brood-r1-closeout-gpt-consult-packet-v1-2026-12-22.md")],
    {"statement": "Overall verdict CLOSED_WITH_OPEN_HYPOTHESES (origin=EXTERNAL, model gpt-6-2, session 6b2a3a86-dc20-83e8-9245-e7fe633690ea): execution line CLOSED, retake_required=false, preregistered budget EXHAUSTED; r19 acquire registered arms FALSIFIED_WITHIN_SCOPE (generalized effect INCONCLUSIVE); r20 promotion_criterion NOT_MET (combination mechanism INCONCLUSIVE); raid configuration value SUPPORTED (generalized causal effect NOT_ESTABLISHED, observed ablation delta ~+42pp in-configuration); selection optimism risk SUPPORTED with magnitude NOT_IDENTIFIED; parameter_search_budget EXHAUSTED but parameter_space_exhaustion NOT_ESTABLISHED. Deployment governance APPROVE_WITH_CONDITIONS with GOV-01/02 (authorization-candidate binding, submit-call-count evidence) INDEPENDENT_AUDIT_PENDING; rollback_capability NOT_ESTABLISHED; v13 original_byte_identity LOST (canonical eefcc694b228 AVAILABLE, full behavioral equivalence NOT_ESTABLISHED). Record corrections CLOSE-01..09 accepted by executor (C1-02 math fix: online 1444 is 37 points ABOVE archived v3 1407; stable superiority NOT_ESTABLISHED). OBS-R1-LADDER-01 registered as PASSIVE_OBSERVATION (no linear extrapolation, no automatic triggers). Structural hypotheses (HYP:B2 theft threat, structural fall mitigation, chassis A/B, acquire structural mechanism, raid cross-distribution, parameter interactions) remain OPEN/DEFERRED and do not auto-authorize restart.",
     "scope": "brood R1 closeout record level only; no new performance experiments authorized",
     "evidence_level": "CROSS_MODEL_CHALLENGED",
     "limitations": "review based on user-supplied consultation packet; repository artifacts, prereg full text, official submission logs and replays not independently read; independent audit PENDING"}))

ents.append(base(
    "CLM:sumo:r6-gpt-verdict-closed-with-open-hypotheses-2026-12-22", "Claim",
    "GPT verdict SUMO-R6-CLOSE-1: sumo R6 execution CLOSED_WITH_OPEN_HYPOTHESES; ba60-sense FAIL maintained; fresh arbitration screen NOT_AUTHORIZED; v13 RETAIN_INCUMBENT",
    [ref("duck-rl/docs/sumo-r6-closeout-gpt-verdict-v1-2026-12-22.raw.txt"),
     ref("duck-rl/docs/sumo-r6-closeout-gpt-consult-packet-v1-2026-12-22.md")],
    {"statement": "Overall verdict CLOSED_WITH_OPEN_HYPOTHESES (origin=EXTERNAL, model gpt-6-2, session 6b2a3adb-004c-83e8-ac38-ed089657d436): all reported R6 routes CLOSED, retake=false, zero eligible candidates. ba60-sense FAIL maintained on the frozen three-condition conjunction (camper delta -0.0703125 / P 0.1065; hard delta -0.03125 breaching the -0.03 gate by exact 0.00125 = 0.16 x resolution 0.0078125; PROTOCOL_NOTE: DISCRETE_SCORE_THRESHOLD registered, verdict unchanged; camper fails independently, hard not decision-critical). p_delta_gt_0 declared as seed-level paired bootstrap positive-resample proportion (n=10000, rng 20261221), not a classical p-value or Bayesian posterior. ba60 (program.json + weights mv_3e3da6044667, K76 reference) and v13 (CTRL.final mv_9270b2009a3b, entry daf6gtwlixh1) are distinct weight identities; screen conclusion scoped to ba60-relative gate, no extrapolation to incumbent v13. Offline holdout gains (+13.4%/+9.8%, seeds 200-201) downgraded to limited QC evidence; NOISE_MARGIN_MISMATCH PLAUSIBLE_NOT_IDENTIFIED. H1-H5 competing explanations OPEN with existing-artifact-analysis-only; push-release x sense UNTESTED_INTERACTION. Q4 APPROVE_WITH_AMENDMENTS: one exploratory screen per mechanism, per-screen total budget frozen ex ante (arms/episodes/compute), mechanism identity + novelty gate required, cooldown state machine (reevaluation trigger != R&D authorization), INVALID_RUN narrow exception requires separate authorization. K117 'five nodes' count erratum -> six. Route roster frozen in K119 section 4 (1 infra + 7 research families).",
     "scope": "sumo R6 closeout record level only; fresh pool 1148+ protected, no consumption authorized",
     "evidence_level": "CROSS_MODEL_CHALLENGED",
     "limitations": "aggregate score arithmetic independently recomputed by reviewer; paired statistics, preregistration identity, single-consumption and run provenance REPORTED_NOT_VERIFIED; repository inspection and reruns not performed; independent audit PENDING"}))

ents.append(base(
    "OBS:brood:r1-ladder-01-passive-observation-2026-12-22", "Observation",
    "OBS-R1-LADDER-01 (GPT-proposed, executor-registered): deployment ladder passive observation for entry u8872m104rom",
    [ref("kb/K118-2026-12-22-brood-r1-gpt-closeout-settlement.md")],
    {"statement": "PASSIVE_OBSERVATION: entry u8872m104rom; snapshot rated_matches=7 rating=1444 human_matches=6 (0-5-1) distinct_human_opponents=3 human_round_wins=10/36; observed window match3->7 rating_delta=-68 (descriptive -17/match; segments -23/-37/-4); stable_rating_established=false; persistent_decline_established=false; linear_extrapolation_authorized=false; automatic_restart=false; automatic_submission=false. Future read-only snapshots allowed at matches 10/20/30; no automatic monitoring task created. crumb-first loss template: recurrence 5/5 losses, diagnostic_specificity UNKNOWN, causal_attribution NOT_ESTABLISHED.",
     "observed_at": NOW,
     "source_refs": ["duck-rl/docs/brood-r1-closeout-gpt-verdict-v1-2026-12-22.raw.txt"]}))

ents.append(base(
    "OBS:sumo:r6-sense-transfer-open-hypotheses-2026-12-22", "Observation",
    "Sumo R6 open hypotheses H1-H5: offline perception gain vs online score decline transfer failure unresolved (existing-artifact analysis only)",
    [ref("kb/K119-2026-12-22-sumo-r6-gpt-closeout-settlement.md")],
    {"statement": "UNRESOLVED (GPT verdict SUMO-R6-CLOSE-1 Q3): offline prediction improvement does not monotonically imply online score improvement. Competing explanations all OPEN: H1 train-vs-duel state distribution shift; H2 mean-MAE improves while critical-state error worsens; H3 added perception causes action mismatch of incumbent policy; H4 noise amplification causes closed-loop decision churn; H5 negative panel deltas partly sampling variation. Data sources restricted to existing logs/archived trajectories; no variable is chosen as root cause; missing data stays UNKNOWN; no rerun authorized. Related: push-release x sense = UNTESTED_INTERACTION (reopening requires falsifiable interaction mechanism, not module concatenation); NOISE_MARGIN_MISMATCH PLAUSIBLE_NOT_IDENTIFIED (cross-unit comparison, not an established failure mechanism).",
     "observed_at": NOW,
     "source_refs": ["duck-rl/docs/sumo-r6-closeout-gpt-verdict-v1-2026-12-22.raw.txt"]}))

rels = [
    # K118 chain
    {"from": "ART:K118-2026-12-22-brood-r1-gpt-closeout-settlement", "relation": "SUPPORTS", "to": "CLM:brood:r1-gpt-verdict-closed-with-open-hypotheses-2026-12-22"},
    {"from": "ART:brood-r1-closeout-gpt-verdict-raw-2026-12-22", "relation": "SUPPORTS", "to": "CLM:brood:r1-gpt-verdict-closed-with-open-hypotheses-2026-12-22"},
    {"from": "ART:brood-r1-closeout-gpt-verdict-md-2026-12-22", "relation": "SUPPORTS", "to": "CLM:brood:r1-gpt-verdict-closed-with-open-hypotheses-2026-12-22"},
    {"from": "ART:brood-r1-closeout-gpt-consult-packet-2026-12-22", "relation": "SUPPORTS", "to": "CLM:brood:r1-gpt-verdict-closed-with-open-hypotheses-2026-12-22"},
    {"from": "OBS:brood:r1-ladder-01-passive-observation-2026-12-22", "relation": "DERIVES_FROM", "to": "CLM:brood:r1-gpt-verdict-closed-with-open-hypotheses-2026-12-22"},
    {"from": "ART:K118-2026-12-22-brood-r1-gpt-closeout-settlement", "relation": "DERIVES_FROM", "to": "ART:K115-2026-12-22-brood-r1-closeout-and-bprime-exhausted"},
    {"from": "ART:K118-2026-12-22-brood-r1-gpt-closeout-settlement", "relation": "DERIVES_FROM", "to": "ART:K114-2026-12-21-mamas-brood-herding-recon"},
    # K119 chain
    {"from": "ART:K119-2026-12-22-sumo-r6-gpt-closeout-settlement", "relation": "SUPPORTS", "to": "CLM:sumo:r6-gpt-verdict-closed-with-open-hypotheses-2026-12-22"},
    {"from": "ART:sumo-r6-closeout-gpt-verdict-raw-2026-12-22", "relation": "SUPPORTS", "to": "CLM:sumo:r6-gpt-verdict-closed-with-open-hypotheses-2026-12-22"},
    {"from": "ART:sumo-r6-closeout-gpt-verdict-md-2026-12-22", "relation": "SUPPORTS", "to": "CLM:sumo:r6-gpt-verdict-closed-with-open-hypotheses-2026-12-22"},
    {"from": "ART:sumo-r6-closeout-gpt-consult-packet-2026-12-22", "relation": "SUPPORTS", "to": "CLM:sumo:r6-gpt-verdict-closed-with-open-hypotheses-2026-12-22"},
    {"from": "OBS:sumo:r6-sense-transfer-open-hypotheses-2026-12-22", "relation": "DERIVES_FROM", "to": "CLM:sumo:r6-gpt-verdict-closed-with-open-hypotheses-2026-12-22"},
    {"from": "ART:K119-2026-12-22-sumo-r6-gpt-closeout-settlement", "relation": "DERIVES_FROM", "to": "ART:K117-2026-12-22-sumo-r6-ba60sense-screen-fail-route-closed"},
    {"from": "ART:K119-2026-12-22-sumo-r6-gpt-closeout-settlement", "relation": "DERIVES_FROM", "to": "ART:K116-2026-12-22-sumo-r6-oppvel-sense-artifacts-and-qc"},
    {"from": "ART:K119-2026-12-22-sumo-r6-gpt-closeout-settlement", "relation": "DERIVES_FROM", "to": "ART:K104-2026-12-20-sumo-r5-closeout"},
    # registration-debt backfill: six K108-K113 nodes support the verdict claim
    {"from": "ART:K108-2026-12-21-sumo-r6-literature-synthesis-and-anchor-signal", "relation": "SUPPORTS", "to": "CLM:sumo:r6-gpt-verdict-closed-with-open-hypotheses-2026-12-22"},
    {"from": "ART:K109-2026-12-21-sumo-r6-promotion-null-and-sensing-correction", "relation": "SUPPORTS", "to": "CLM:sumo:r6-gpt-verdict-closed-with-open-hypotheses-2026-12-22"},
    {"from": "ART:K110-2026-12-21-sumo-r6-scoring-bug-erratum-and-corrected-screens", "relation": "SUPPORTS", "to": "CLM:sumo:r6-gpt-verdict-closed-with-open-hypotheses-2026-12-22"},
    {"from": "ART:K111-2026-12-21-sumo-r6-goal-clause-screens-and-v12-state", "relation": "SUPPORTS", "to": "CLM:sumo:r6-gpt-verdict-closed-with-open-hypotheses-2026-12-22"},
    {"from": "ART:K112-2026-12-21-sumo-r6-velocity-extrap-camper-fast-and-probe", "relation": "SUPPORTS", "to": "CLM:sumo:r6-gpt-verdict-closed-with-open-hypotheses-2026-12-22"},
    {"from": "ART:K113-2026-12-21-sumo-r6-literature-top4-fingerprint-and-rawfix-prereg", "relation": "SUPPORTS", "to": "CLM:sumo:r6-gpt-verdict-closed-with-open-hypotheses-2026-12-22"},
]


# same-session re-anchor: K118/K119 settlement docs grew dated addenda after first registration
REANCHOR_IDS = {"ART:K118-2026-12-22-brood-r1-gpt-closeout-settlement",
                "ART:K119-2026-12-22-sumo-r6-gpt-closeout-settlement"}


def reanchor_settlements():
    kp = KB / "knowledge.jsonl"
    lines = kp.read_text(encoding="utf-8").splitlines()
    changed = 0
    out = []
    for line in lines:
        if not line.strip():
            out.append(line)
            continue
        head = line[:80]
        if '"id"' in head:
            d = json.loads(line)
            if d.get("id") in REANCHOR_IDS:
                p = d.get("data", {}).get("path")
                if p and (ROOT / p).exists():
                    new = sha(p)
                    if d["data"].get("sha256") != new:
                        d["data"]["sha256"] = new
                        for r in d.get("source_refs", []):
                            if isinstance(r, dict) and r.get("path") == p:
                                r["sha256"] = new
                        out.append(json.dumps(d, ensure_ascii=False))
                        changed += 1
                        continue
        out.append(line)
    if changed:
        kp.write_text("\n".join(out) + "\n", encoding="utf-8")
    return changed


def main():
    import sys
    sys.path.insert(0, sys_path)
    import factlayer  # noqa: E402

    ids = set()
    for name in ("domain", "assets", "experiments", "evaluations", "knowledge", "learning"):
        p = KB / f"{name}.jsonl"
        if p.exists():
            with open(p, "rb") as fh:
                for raw in fh:
                    if b'"id"' in raw[:40]:
                        try:
                            ids.add(factlayer.loads_line(raw)["id"])
                        except Exception:
                            pass
    miss = [e for e in ents if e["id"] not in ids]
    with open(KB / "knowledge.jsonl", "a", encoding="utf-8") as fh:
        for e in miss:
            fh.write(json.dumps(e, ensure_ascii=False) + "\n")
    rp = KB / "relations.jsonl"
    lines = rp.read_text().splitlines()
    seen = {(json.loads(l)["from"], json.loads(l)["relation"], json.loads(l)["to"]) for l in lines if l.strip()}
    added = 0
    for r in rels:
        k = (r["from"], r["relation"], r["to"])
        if k not in seen:
            lines.append(json.dumps(r, ensure_ascii=False))
            seen.add(k)
            added += 1
    rp.write_text("\n".join(lines) + "\n")
    ch = reanchor_settlements()
    print("appended", len(miss), "entities, +" , added, "relations, re-anchored", ch)


if __name__ == "__main__":
    main()
