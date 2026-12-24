#!/usr/bin/env python3
"""Register K127 (2026-12-24): Egg Run round closeout (EGG-RUN-CLOSE-1, REVISE) — R1 invalid intervention,
house:hard proxy downgraded, platform state discrepancy registered separately, research line OPEN."""
import hashlib
import json
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
KB = ROOT / "kb" / "data"
sys.path.insert(0, str(ROOT / "scripts" / "kb"))
import factlayer  # noqa: E402

NOW = datetime.now(timezone(timedelta(hours=8))).isoformat(timespec="seconds")
EXP = "experiments/egg-run-2026-12-24"
K127 = "kb/K127-2026-12-24-egg-run-round-closeout-revise.md"
PACKET = "duck-rl/docs/egg-run-closeout-gpt-consult-packet-v1-2026-12-24.md"
VERDICT = "duck-rl/docs/egg-run-closeout-gpt-verdict-v1-2026-12-24.md"
VERDICT_RAW = "duck-rl/docs/egg-run-closeout-gpt-verdict-v1-2026-12-24.raw.txt"
LADDER = f"{EXP}/ladder-episodes-20261224.json"


def sha(path: str) -> str:
    return hashlib.sha256((ROOT / path).read_bytes()).hexdigest()


def ref(path: str, note: str | None = None) -> dict:
    o = {"kind": "REPOSITORY_FILE", "path": path, "sha256": sha(path), "verification": "VERIFIED"}
    if note:
        o["note"] = note
    return o


def base(eid, typ, label, refs, data):
    return {"id": eid, "type": typ, "schema_version": "0.2.0", "label": label,
            "recorded_at": NOW, "created_by": "agent", "origin": "CAMPAIGN",
            "source_refs": refs, "data": data}


entities = [
    base("ART:K127-2026-12-24-egg-run-round-closeout", "EvidenceArtifact",
         "raw evidence: K127 - Egg Run round closeout (EGG-RUN-CLOSE-1 REVISE), GPT verdict verbatim + ladder episode recount + K127 record",
         [ref(K127), ref(PACKET), ref(VERDICT, note="GPT verdict verbatim (same bytes as .raw.txt)"), ref(VERDICT_RAW), ref(LADDER)],
         {"path": K127, "sha256": sha(K127), "verification": "VERIFIED",
          "verification_note": "SOP v2 round-close GPT discussion (consult packet -> verbatim verdict -> record); zero training, zero submission in this closeout; verdict sha256 " + sha(VERDICT)}),
    base("EXP:egg-run:round-closeout-2026-12-24", "Experiment",
         "Egg Run round closeout review EGG-RUN-CLOSE-1: 5-round GPT closeout on K126 diagnosis + two zero-training submissions + ladder episode recount; overall REVISE",
         [ref(PACKET), ref(VERDICT), ref(K127), ref(LADDER)],
         {"purpose": "SOP v2 round-close discussion for the Egg Run round (K126 diagnosis + feed038/dyn zero-training submissions + ladder episode analysis)",
          "design_kind": "external_model_closeout_review_supplied_facts_not_independent_execution",
          "review_id": "EGG-RUN-CLOSE-1",
          "protocol": "SOP_V2",
          "review_mode": "INDEPENDENT_LOGICAL_REVIEW",
          "evidence_scope": "SUPPLIED_FROZEN_FACTS",
          "round_verdicts": {"R1": "CONFIRM", "R2": "REVISE", "R3": "REVISE", "R4": "REVISE", "R5": "REVISE"},
          "overall_verdict": "REVISE",
          "close_disposition": "CLOSE_AFTER_RECORD_CORRECTIONS",
          "research_line": "OPEN",
          "authorization": {"new_training": "NOT_AUTHORIZED", "additional_official_submission": "NOT_AUTHORIZED",
                             "max_additional_training_minutes": 0, "max_additional_submit_calls": 0,
                             "owner_separate_approval_required": True},
          "next_recommended_phase": "ZERO_TRAINING_MECHANISM_AND_PROXY_CALIBRATION",
          "arms": ["EGG-RUN-CLOSE-1 five-round closeout review on supplied frozen facts (R1 root cause; R2 proxy/ladder; R3 platform; R4 next/stop; R5 overall)"],
          "primary_endpoint": "GPT closeout verdict per round (CONFIRM/REVISE/FALSIFY/INCONCLUSIVE) and overall verdict + record corrections EGG-C01..C05",
          "success_criteria": "verdict recorded verbatim with sha256; record-level corrections applied; no unauthorized training/submission",
          "stop_criteria": "close after record corrections; research line OPEN; new training and third submission NOT_AUTHORIZED until E0-E2 + G0-G6 + owner approval",
          "result": "R1 root cause CONFIRM; original R1 = INVALID_INTERVENTION (speed training hypothesis UNTESTED); house:hard standalone promotion gate REJECTED; ladder candidate comparison INCONCLUSIVE; platform state classification PLATFORM_STATE_DISCREPANCY root cause UNKNOWN; defer single-arm training until E0-E2 zero-training gates G0-G6"}),
    base("OBS:egg-run:ladder-episode-recount-2026-12-24", "Observation",
         "Egg Run ladder episodes (v5 feed038, v6 dyn each 4 matches = 24 ep): finish-first wins 9 (9.5 pts) / 9 (9 pts); 29 losses, 28 rival_finished, 1 self crack; placement win vs Arena medium only; 0-3-0 vs human rivals",
         [ref(LADDER), ref(f"{EXP}/submit-receipt-feed038-20261224.json"), ref(f"{EXP}/submit-receipt-dyn-20261224.json")],
         {"statement": "Ladder episode recount from /api/matches for v5 j1n4jo4rzuwq and v6 zujkg2v9sifx: feed038 9 wins / 14 losses / 1 draw (9.5 pts), own finish-first wins n=8 median 4.64 s, opponent finish-first wins n=13 median 4.52 s, self cracked 1, opp cracked 1; dyn 9/15/0 (9 pts), own n=7 median 4.62 s, opp n=15 median 4.58 s, self cracked 0, opp cracked 2. Combined 29 losses: 28 opponent finish_first, 1 self cracked. Local house:hard vs feed038: 29/32 wins, 3 losses all self cracked, opponent finish_first 0; own wins median 4.74 s. Conditional selection bias: 4.64 vs 4.52 are own-win vs opponent-win conditional times, not paired unconditional finish times; no claim about speed deltas or stability ordering. Rating 1401 vs 1381 is observed rating diff, not proven strength; comparison INCONCLUSIVE.",
          "observed_at": NOW, "source_refs": [LADDER]}),
    base("OBS:egg-run:platform-state-discrepancy-2026-12-24", "Observation",
         "Egg Run platform state discrepancy (EGG-PLATFORM-01): v5/v6 accepted + placement + rating updated, but retired at recheck; current/leaderboard = old v3 njz57x89dwxu; root cause UNKNOWN; v3 daily matches excluded from new-candidate evidence",
         [ref(LADDER), ref(K127)],
         {"incident_id": "EGG-PLATFORM-01", "classification": "PLATFORM_STATE_DISCREPANCY", "root_cause": "UNKNOWN",
          "submission_acceptance": "CONFIRMED", "placement_execution": "CONFIRMED", "rating_update": "CONFIRMED",
          "expected_activation": "NOT_OBSERVED_AT_RECHECK",
          "observed_active_entry": "njz57x89dwxu",
          "observed_retired_entries": ["j1n4jo4rzuwq", "zujkg2v9sifx"],
          "activation_history": "UNVERIFIED", "public_activate_route": "NOT_FOUND_IN_REVIEWED_API",
          "deployment_gate": "BLOCKED", "additional_submit_calls_allowed": 0,
          "statement": "Official accepted v5/v6, ran placement, updated ratings (feed038 1397->1401, dyn 1382->1381), but at recheck both are retired and leaderboard/current point to old v3 njz57x89dwxu (stock, 1239, 3-526-15, 544 matches). Do not label as confirmed server bug nor assert a rollback happened; activation history unverified. v3's later daily matches belong to v3 only and must not be counted as v5/v6 or new-candidate evidence.",
          "observed_at": NOW, "source_refs": [LADDER, K127]}),
    base("CLM:egg-run:round-closeout-revise-2026-12-24", "Claim",
         "Egg Run round closeout (EGG-RUN-CLOSE-1, REVISE): K126 feed-override root cause CONFIRMED; original R1 invalid intervention (speed-training hypothesis UNTESTED); house:hard downgraded from standalone promotion/submission gate; ladder comparison INCONCLUSIVE; platform state discrepancy recorded; research line OPEN; new training / third submission NOT_AUTHORIZED; next = zero-training E0-E2 calibration",
         [ref(K127), ref(VERDICT), ref(LADDER)],
         {"statement": "EGG-RUN-CLOSE-1 five-round closeout on the Egg Run round: R1 CONFIRM (root cause; two wording revisions: R1 = INVALID_INTERVENTION not a failed speed experiment; H1 FALSIFIED, H2 SUPPORTED, H3/H4 UNTESTED); R2 REVISE (TS saturation not predictive; house:hard = local 29/32 vs ladder 1-3-0, standalone promotion/submission gate REJECTED, regression/stability retained; feed038 vs dyn INCONCLUSIVE; 1401 vs 1381 not strength); R3 REVISE (stop blind resubmit CONFIRM; platform classified PLATFORM_STATE_DISCREPANCY root cause UNKNOWN, not confirmed server bug); R4 REVISE (defer single-arm 60 min training; E0 input contract, E1 mechanism/velocity-stability Pareto, E2 competitive proxy S(tau); TRAIN-ADMISSION-GATE G0-G6 + owner approval; new pools DISCOVERY 64 / SELECTION 64 / CONFIRMATION 128; 200-215 and 0-31 not fresh); R5 REVISE (record corrections EGG-C01..C05 then close; research line OPEN; new training and third submission NOT_AUTHORIZED; reference baseline feed038 by simplicity not superiority).",
          "scope": "Egg Run v1, round closeout of 2026-12-24 (K126 diagnosis + feed038/dyn zero-training submissions + ladder episode analysis); review is logical review on supplied frozen facts, not independent artifact execution",
          "evidence_level": "CROSS_MODEL_CHALLENGED",
          "limitations": "External review did not execute artifacts or query the API independently (review_mode INDEPENDENT_LOGICAL_REVIEW, evidence_scope SUPPLIED_FROZEN_FACTS); new numeric thresholds in the verdict are forward-looking suggestions, not retroactive gates; platform root cause unknown; no independent audit of this closeout yet (CROSS_MODEL_CHALLENGED != independent verification)."}),
    base("HYP:egg-run:next-open-hypotheses-2026-12-24", "Hypothesis",
         "Egg Run open residual hypotheses H-E01..H-E07 after EGG-RUN-CLOSE-1 (unused vx potential, egg-offset instability, start-phase gap, dyn frontier, training can move frontier UNTESTED, house partial ranking power, platform auto-replace mechanism)",
         [ref(K127), ref(VERDICT)],
         {"statement": "H-E01 R1 weights retain unused effective-vx potential (dense local scan); H-E02 high-speed instability mainly from egg offset control; H-E03 competitive gap mainly start phase (segmented timing); H-E04 dyn improves velocity-stability frontier; H-E05 continued training advances frontier (UNTESTED); H-E06 house retains partial predictive power over candidates; H-E07 platform has auto-replace/rollback mechanism.",
          "prediction": "resolved by zero-training E0-E2 diagnostics (effective input / stage timing / egg_off time series / S(tau) proxy) before any training admission",
          "falsifier": "each hypothesis has its own E0-E2 falsifier in K127 §3-§4",
          "status": "OPEN",
          "tested_by": "EXP:egg-run:round-closeout-2026-12-24"}),
]

relations = [
    {"from": "ART:K127-2026-12-24-egg-run-round-closeout", "relation": "SUPPORTS", "to": "CLM:egg-run:round-closeout-revise-2026-12-24"},
    {"from": "ART:K127-2026-12-24-egg-run-round-closeout", "relation": "SUPPORTS", "to": "OBS:egg-run:ladder-episode-recount-2026-12-24"},
    {"from": "ART:K127-2026-12-24-egg-run-round-closeout", "relation": "SUPPORTS", "to": "OBS:egg-run:platform-state-discrepancy-2026-12-24"},
    {"from": "EXP:egg-run:round-closeout-2026-12-24", "relation": "PRODUCES", "to": "CLM:egg-run:round-closeout-revise-2026-12-24"},
    {"from": "EXP:egg-run:round-closeout-2026-12-24", "relation": "TESTED_BY", "to": "HYP:egg-run:next-open-hypotheses-2026-12-24"},
    {"from": "CLM:egg-run:round-closeout-revise-2026-12-24", "relation": "REVISES", "to": "CLM:egg-run:r1-variable-not-executed-feed-corrected-2026-12-24"},
    {"from": "CLM:egg-run:round-closeout-revise-2026-12-24", "relation": "EVALUATED_ON", "to": "TASK:duckbench:egg-run:v1"},
    {"from": "OBS:egg-run:ladder-episode-recount-2026-12-24", "relation": "DERIVES_FROM", "to": "ART:K126-2026-12-24-egg-run-feed-override"},
    {"from": "CLM:egg-run:round-closeout-revise-2026-12-24", "relation": "DERIVES_FROM", "to": "ART:K127-2026-12-24-egg-run-round-closeout"},
]


def existing_ids(wanted):
    need = {w.encode() for w in wanted}
    found = set()
    for name in ("domain", "assets", "experiments", "evaluations", "knowledge", "learning"):
        p = KB / f"{name}.jsonl"
        if not p.exists():
            continue
        with open(p, "rb") as fh:
            for raw in fh:
                head = raw[:600]
                for n in list(need):
                    if n in head:
                        try:
                            d = factlayer.loads_line(raw)
                        except Exception:
                            continue
                        if d.get("id") in wanted:
                            found.add(d["id"])
                            need.discard(n)
                if not need:
                    return found
    return found


def main():
    wanted = {e["id"] for e in entities}
    have = existing_ids(wanted)
    missing = [e for e in entities if e["id"] not in have]
    if missing:
        with open(KB / "knowledge.jsonl", "a", encoding="utf-8") as fh:
            for e in missing:
                fh.write(json.dumps(e, ensure_ascii=False) + "\n")
    print("knowledge.jsonl: appended", len(missing), "of", len(entities))
    rp = KB / "relations.jsonl"
    lines = rp.read_text().splitlines() if rp.exists() else []
    seen = set()
    for line in lines:
        if not line.strip():
            continue
        r = json.loads(line)
        seen.add((r.get("from"), r.get("relation"), r.get("to")))
    added = 0
    with open(rp, "a", encoding="utf-8") as fh:
        for r in relations:
            key = (r["from"], r["relation"], r["to"])
            if key in seen:
                continue
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")
            seen.add(key)
            added += 1
    print("relations.jsonl: appended", added, "of", len(relations))


if __name__ == "__main__":
    main()
