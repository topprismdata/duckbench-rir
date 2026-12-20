#!/usr/bin/env python3
"""Register K103 (2026-12-20): Sprint p15 official #1 closeout; K104 (2026-12-20): Sumo R5 closeout.

Append-only, idempotent by id; relations deduped against existing keys (kind preserved).
Does not touch any already-registered entity bytes.
"""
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
K103 = "kb/K103-2026-12-20-sprint-p15-official-1.md"
K104 = "kb/K104-2026-12-20-sumo-r5-closeout.md"
K92 = "kb/K92-2026-12-20-sprint-p9-p14-and-seesaw-rl.md"
SUMORES = "experiments/sumo-2026-12-20/RESULTS.md"
P15 = "experiments/seesaw-rl-2026-12-19/attempt_h777dr76ypoo.official.json"
LBS = "experiments/seesaw-rl-2026-12-19/leaderboard-sprint-2026-12-20.json"
LBSM = "experiments/sumo-2026-12-20/leaderboard-sumo-2026-12-20.json"
SUMOSEL = "experiments/sumo-2026-12-20/contracts/selection_result.json"
SUMOOUT = "experiments/sumo-2026-12-20/contracts/selection_outcome.json"
SUMODER = "experiments/sumo-2026-12-20/panel_runs/selection/selection_derived.json"
SUMOGB = "experiments/sumo-2026-12-20/contracts/gate_contract.json"
K92_RESULTS = "experiments/seesaw-rl-2026-12-19/RESULTS.md"
P15_SUB = "duck-rl/submissions/p15-finish-cont/submission.json"


def sha(path):
    return hashlib.sha256((ROOT / path).read_bytes()).hexdigest()


def ref(path, note=None):
    o = {"kind": "REPOSITORY_FILE", "path": path, "sha256": sha(path), "verification": "VERIFIED"}
    if note:
        o["note"] = note
    return o


def base(eid, typ, label, refs, data):
    return {"id": eid, "type": typ, "schema_version": "0.2.0", "label": label,
            "recorded_at": NOW, "created_by": "agent", "origin": "CAMPAIGN",
            "source_refs": refs, "data": data}


entities = [
    base("ART:K103-2026-12-20-sprint-p15-official-1", "EvidenceArtifact",
         "raw evidence: K103 - sprint p15 closeout, official attempt h777dr76ypoo rank #1 (2026-12-20)",
         [ref(K103), ref(K92_RESULTS), ref(P15), ref(LBS)],
         {"path": K103, "sha256": sha(K103), "verification": "VERIFIED",
          "verification_note": "p15 gate two-panel PASS + official receipt + live leaderboard snapshot; append-only supersedes K92 section 2 IN_FLIGHT"}),
    base("ATT:sprint:p15-finish-cont", "CompetitionAttempt",
         "Sprint 2.1650885 s (official receipt 2.165) - p15 finish continuation 45 min, attempt h777dr76ypoo (#1 of 12)",
         [ref(P15), ref(K103), ref(P15_SUB)],
         {"challenge": "sprint", "score": 2.1650885104136512, "unit": "s", "rank": 1,
          "attempt_id": "h777dr76ypoo", "submitted_at": "2026-12-20T06:30:00+08:00",
          "finished": "24/24", "worst": 2.215, "board_rank": {"position": 1, "of": 12},
          "percentile": "better than 99% of 103 attempts", "parent_attempt_id": "wdio7jqumw0d",
          "move_pin": "mv_415fac532ab6 (finish) + mv_51ea583c3d02 (drive)",
          "note": "official receipt JSON result 2.165 (3 decimals); rivals record full precision 2.1650885104136512; best-12-of-24 recomputed 2.165083 from 3-decimal test_runs"}),
    base("RES:sprint:p15:official", "MetricResult",
         "p15 official result 2.1650885 s (best-12-of-24), 24/24 finished, worst 2.215, rank #1 of 12",
         [ref(P15), ref(K103)],
         {"value": 2.1650885104136512, "unit": "s", "n_total": 24, "n_valid": 24,
          "verification_status": "VERIFIED",
          "note": "official attempt JSON h777dr76ypoo; 0 DNF; percentile better than 99% of 103 attempts"}),
    base("LB:sprint:2026-12-20-p15", "LeaderboardSnapshot",
         "sprint leaderboard 2026-12-20 (post-p15): #1 topprism h777dr76ypoo 2.165; #2 quacker 2.169; #3 bonuck 2.171",
         [ref(LBS), ref(K103)],
         {"challenge": "sprint", "observed_at": NOW, "record_value": 2.1650885, "holder": "topprism",
          "our_attempt": "h777dr76ypoo", "our_rank": 1, "our_result": 2.1650885,
          "note": "CLI leaderboard sprint --json: #1 topprism h777dr76ypoo 2.165, #2 quacker-yyc 4k2cu6fd2ukn 2.169, #3 bonuck 4evrui8rkyk4 2.171, #4 astro-super-duck 2.222; to_beat record 2.17 s (@topprism)",
          "task_ref": "TASK:duckbench:sprint:v6"}),
    base("EXP:sprint:p15-closeout", "Experiment",
         "Sprint p15 finish continuation: 45 min --resume p14 last.pt; frozen gate vs p14 assembled; submitted h777dr76ypoo",
         [ref(P15_SUB), ref(K92_RESULTS)],
         {"purpose": "more PPO steps on the same p14 finish recipe improve finish consistency",
          "design_kind": "single_arm_continuation",
          "arms": ["p15_finish_cont"],
          "primary_endpoint": "official assembled eval 8-39 and 40-71 paired best-half bootstrap CI vs deployed p14",
          "success_criteria": "both panels CI exclude zero (faster), direction consistent, DNF reported; then submit",
          "result": "gate PASS both panels (-5.10 ms CI [-8.31,-4.28]; -5.49 ms CI [-7.18,-4.83]); submitted h777dr76ypoo rank #1",
          "stop_criteria": "any panel CI crosses zero or DNF -> no submission"}),
    base("OBS:sprint:p15-k92-drift-2026-12-20", "Observation",
         "K92 registered before RESULTS.md p15 result section (sha 964da850 -> 8314bd3b); 20 refs drifted, not healed",
         [ref(K103), ref(K92_RESULTS)],
         {"statement": "K92 was registered when experiments/seesaw-rl-2026-12-19/RESULTS.md sha was 964da850..., while the p15 result section (L365-373) was appended later (current sha 8314bd3b...). 20 existing entity refs point at the old sha; refresh_refs reports them drifted and does NOT heal. K92 section 2 IN_FLIGHT is superseded by K103.",
          "observed_at": NOW, "source_refs": [K103]}),
    base("ART:K104-2026-12-20-sumo-r5-closeout", "EvidenceArtifact",
         "raw evidence: K104 - sumo HE R5 closeout: no eligible arm, NOT_EVALUABLE, FINAL UNOPENED (2026-12-20)",
         [ref(K104), ref(SUMORES), ref(SUMOSEL), ref(SUMOOUT)],
         {"path": K104, "sha256": sha(K104), "verification": "VERIFIED",
          "verification_note": "sumo R5 selection outcome recorded per contracts/selection_outcome.json next_action"}),
    base("OBS:sumo:r5-selection-outcome-2026-12-20", "Observation",
         "Sumo R5 SELECTION: CTRL camper 109 / hard 117; R1 camper 77 / hard 94; no eligible arm; no submission; FINAL UNOPENED",
         [ref(SUMOSEL), ref(SUMOOUT), ref(SUMODER), ref(SUMORES)],
         {"statement": "SELECTION (seeds 132-167, 72 rounds/panel) frozen gates G1 camper >=113, G2 hard >=121: CTRL.final camper 109 (50-13-9), hard 117 (57-12-3, 3 anomalies seeds 39/41/48); R1.final camper 77 (26-21-25), hard 94 (41-19-12, 1 anomaly seed 28). selected=null, candidate_set=[], reason 'no eligible arm (truth table row 1: no submission)'; final_pool_consumed=false, final_task_state=UNOPENED; no board submission; entry pvl1vjvewbyn v8 unchanged.",
          "observed_at": NOW, "source_refs": [SUMOSEL, SUMOOUT]}),
    base("CLM:sumo:r5-research-not-evaluable-2026-12-20", "Claim",
         "Sumo R5 research verdict is NOT_EVALUABLE per frozen G_research rule (anomalies), not raw-host degradation",
         [ref(SUMOOUT), ref(SUMOGB), ref(SUMORES)],
         {"statement": "Under gate_contract G_research_CTRL_vs_R1.verdict_rules_frozen[0], a pair with anomalies on either arm is invalid -> NOT_EVALUABLE. CTRL.final hard panel has 3 non-timeout t>=19.5 red_zone anomalies (seeds 39,41,48); R1.final hard has 1 (seed 28). Therefore the CTRL-vs-R1 raw-host research question was not asked this round; this is neither confirmation nor refutation of the raw host.",
          "scope": "Sumo HE R5, SELECTION panels 8-39->132-167 on sumo v3; one round, one seed 1201",
          "evidence_level": "MEASURED",
          "limitations": "per-panel diagnostics (camper MIXED_OR_DEGRADED, hard INVALID) are diagnostic only; finite panels; no FINAL consumption."}),
]

relations = [
    {"from": "ART:K103-2026-12-20-sprint-p15-official-1", "relation": "SUPPORTS", "to": "ATT:sprint:p15-finish-cont"},
    {"from": "ART:K103-2026-12-20-sprint-p15-official-1", "relation": "SUPPORTS", "to": "RES:sprint:p15:official"},
    {"from": "ART:K103-2026-12-20-sprint-p15-official-1", "relation": "SUPPORTS", "to": "LB:sprint:2026-12-20-p15"},
    {"from": "ART:K103-2026-12-20-sprint-p15-official-1", "relation": "SUPPORTS", "to": "EXP:sprint:p15-closeout"},
    {"from": "ART:K103-2026-12-20-sprint-p15-official-1", "relation": "SUPPORTS", "to": "OBS:sprint:p15-k92-drift-2026-12-20"},
    {"from": "ART:K103-2026-12-20-sprint-p15-official-1", "relation": "REVISES", "to": "ART:K92-2026-12-20-sprint-p9-p14-and-seesaw-rl"},
    {"from": "ATT:sprint:p15-finish-cont", "relation": "SUPPORTS", "to": "EXP:sprint:p15-closeout"},
    {"from": "RES:sprint:p15:official", "relation": "EVALUATED_ON", "to": "TASK:duckbench:sprint:v6"},
    {"from": "RES:sprint:p15:official", "relation": "SUPPORTS", "to": "ATT:sprint:p15-finish-cont"},
    {"from": "LB:sprint:2026-12-20-p15", "relation": "BOUND_TO", "to": "TASK:duckbench:sprint:v6"},
    {"from": "LB:sprint:2026-12-20-p15", "relation": "SUPPORTS", "to": "CLM:sprint:p14-chain-2026-12-20"},
    {"from": "ATT:sprint:p15-finish-cont", "relation": "SUPPORTS", "to": "CLM:sprint:p14-chain-2026-12-20"},
    {"from": "EXP:sprint:p15-closeout", "relation": "TESTED_BY", "to": "HYP:sprint:p15-continuation"},
    {"from": "ART:K104-2026-12-20-sumo-r5-closeout", "relation": "SUPPORTS", "to": "OBS:sumo:r5-selection-outcome-2026-12-20"},
    {"from": "ART:K104-2026-12-20-sumo-r5-closeout", "relation": "SUPPORTS", "to": "CLM:sumo:r5-research-not-evaluable-2026-12-20"},
    {"from": "OBS:sumo:r5-selection-outcome-2026-12-20", "relation": "BOUND_TO", "to": "TASK:duckbench:sumo:v3"},
    {"from": "CLM:sumo:r5-research-not-evaluable-2026-12-20", "relation": "EVALUATED_ON", "to": "TASK:duckbench:sumo:v3"},
    {"from": "ART:K104-2026-12-20-sumo-r5-closeout", "relation": "REVISES", "to": "ART:sumo-2026-12-16-RESULTS.md"},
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
        seen.add((r["from"], r["relation"], r["to"]))
    added = 0
    for r in relations:
        key = (r["from"], r["relation"], r["to"])
        if key not in seen:
            lines.append(json.dumps(r, ensure_ascii=False))
            seen.add(key)
            added += 1
    rp.write_text("\n".join(lines) + "\n")
    print("relations.jsonl: +%d (total %d)" % (added, len(lines)))


if __name__ == "__main__":
    main()
