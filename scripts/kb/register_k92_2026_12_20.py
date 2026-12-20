#!/usr/bin/env python3
"""Register K92 (2026-12-20): Sprint p9-p14 chain + Seesaw RL port / ladder.

Append-only, idempotent by id. Records only measured facts:
  ART   K92 doc, RESULTS.md, p15_gate.py, p14 submission.json
  LB    sprint 2026-12-20 (#2 2.170207, #1 2.169155), seesaw-race 2026-12-20 (#1 1560)
  ATT   sprint p13 (h08j3dl0sflr), sprint p14 (wdio7jqumw0d), seesaw v4 (RL port)
  EXP   sprint p9-p14 breakthrough, seesaw p0 RL port
  RUN   p10, p11, p12s, p14 (finish retrain); p15 only as planned arm (IN_FLIGHT)
  EV/RES  p14 frozen-gate panels 8-39 and 40-71 vs p13; p14 official result
  HYP   p15 continuation (TESTABLE; IN_FLIGHT, no result claimed)
  CLM   sprint p9-p14 chain; seesaw p0 RL port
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
EXP_DIR = "experiments/seesaw-rl-2026-12-19"
RESULTS = f"{EXP_DIR}/RESULTS.md"
K92 = "kb/K92-2026-12-20-sprint-p9-p14-and-seesaw-rl.md"
GATE_PY = f"{EXP_DIR}/p15_gate.py"
CFG_P15 = "duck-rl/configs/sprint/p15_finish_cont.py"
SUB_P14 = "duck-rl/submissions/p14-finish/submission.json"
SUB_P13 = "duck-rl/submissions/p13-r7fin-combo/submission.json"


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


entities = []

# ---- EvidenceArtifact -------------------------------------------------------
entities.append(base("ART:K92-2026-12-20-sprint-p9-p14-and-seesaw-rl",
                     "EvidenceArtifact", "raw evidence: K92 record (sprint p9-p14 chain + seesaw RL port)",
                     [ref(K92), ref(RESULTS)],
                     {"path": K92, "sha256": sha(K92), "verification": "VERIFIED",
                      "verification_note": "summarises RESULTS.md; numbers cross-checked against official attempt JSON",
                      "note": "p15 marked IN_FLIGHT, no numeric claim"}))
entities.append(base("ART:seesaw-rl-results-2026-12-19", "EvidenceArtifact",
                     "raw evidence: seesaw/sprint 2026-12-19 RESULTS ledger (incl. p14 freeze + p15 frozen gate)",
                     [ref(RESULTS), ref(GATE_PY)],
                     {"path": RESULTS, "sha256": sha(RESULTS), "verification": "VERIFIED"}))

# ---- LeaderboardSnapshots ---------------------------------------------------
entities.append(base("LB:sprint:2026-12-20", "LeaderboardSnapshot",
                     "sprint leaderboard 2026-12-20: #1 quacker-yyc 2.169155; #2 topprism 2.170207 (wdio7jqumw0d); #3 bonuck 2.170867",
                     [ref(K92)],
                     {"challenge": "sprint", "observed_at": "2026-12-20T00:05:00Z",
                      "record_value": 2.169155, "holder": "quacker-yyc",
                      "note": ("CLI leaderboard sprint 0.3.87: #1 quacker-yyc 2.17 s (4k2cu6fd2ukn), "
                               "#2 topprism 2.17 s (wdio7jqumw0d, result 2.170207), #3 bonuck 2.17 s (4evrui8rkyk4, 2.170867); "
                               "gap to #1 = 1.05 ms; our percentile better than 95 of 98 attempts"),
                      "our_rank": 2, "our_result": 2.170207, "our_attempt": "wdio7jqumw0d"}))
entities.append(base("LB:seesaw-race:2026-12-20", "LeaderboardSnapshot",
                     "seesaw-race leaderboard 2026-12-20: @topprism v4 1560 #1 (9-8-3); quacker 1545, scrooge 1521",
                     [ref(K92)],
                     {"challenge": "seesaw-race", "observed_at": "2026-12-20T00:10:00Z",
                      "record_value": None, "holder": "topprism",
                      "note": ("duel rating board (Bradley-Terry); our entry @topprism v4 rating 1560 record 9-8-3 #1; "
                               "#2 quacker-yyc v2 1545; #3 scrooge v1 1521; rating drifted 1581->1560 between matches"),
                      "our_rating": 1560, "our_record": "9-8-3", "our_rank": 1}))

# ---- CompetitionAttempts ----------------------------------------------------
entities.append(base("ATT:sprint:p13-r7fin-combo", "CompetitionAttempt",
                     "Sprint 2.177365 s - zero-training finish rebind p13 (drive=p12s mv_51ea583c3d02 + finish=r7 mv_ce82786c9824), attempt h08j3dl0sflr",
                     [ref(SUB_P13), ref(RESULTS)],
                     {"challenge": "sprint", "score": 2.177365, "unit": "s", "rank": 3,
                      "submitted_at": "2026-12-19T14:49:02Z", "attempt_id": "h08j3dl0sflr",
                      "finished": "24/24", "worst": 2.2217, "move_pin": "mv_51ea583c3d02 + mv_ce82786c9824",
                      "built_on_attempt": "q2zm9519yea6",
                      "note": "single change vs p11: finish node rebound to r7 trained gait (zero training); delta -13.2ms"}))
entities.append(base("ATT:sprint:p14-finish", "CompetitionAttempt",
                     "Sprint 2.170207 s - p14 finish retrained 30 min on p12s handoff bank, attempt wdio7jqumw0d (#2, 1.05 ms behind #1)",
                     [ref(SUB_P14), ref(RESULTS)],
                     {"challenge": "sprint", "score": 2.170207430304177, "unit": "s", "rank": 2,
                      "submitted_at": "2026-12-19T16:04:05Z", "attempt_id": "wdio7jqumw0d",
                      "finished": "24/24", "worst": 2.2165, "move_pin": "mv_6fb2781976cc + mv_51ea583c3d02",
                      "built_on_attempt": "h08j3dl0sflr", "percentile": "better than 95 of 98 attempts (96%)",
                      "note": "trained.minutes 196.45 (drive p12s 135.82 + r7 warm 30.27 + p14 finish 30.36); parent h08j3dl0sflr"}))
entities.append(base("ATT:seesaw-race:v4-rl", "CompetitionAttempt",
                     "Seesaw-race @topprism v4 RL port: rating 1560 #1 (9-8-3) on 2026-12-20; replaced v5",
                     [ref(RESULTS)],
                     {"challenge": "seesaw-race", "entry_id": "v4", "score": 1560, "unit": "rating",
                      "submitted_at": "2026-12-19T00:00:00Z", "rank": 1,
                      "note": ("duel rated ladder (no rank semantics beyond board order); entry @topprism v4 replaces v5 7gvk9vozvijd; "
                               "first matches W 5-1 vs scrooge, W 6-0 vs Arena medium, L 1-5 vs quacker-yyc; "
                               "2026-12-20 observed 1560 9-8-3 #1"),
                      "our_record": "9-8-3"}))

# ---- Experiments ---------------------------------------------------------——
entities.append(base("EXP:sprint:breakthrough-p9-p14", "Experiment",
                     "Sprint breakthrough campaign p9-p14: launch reward + resume chain + finish rebind/retrain (2.22 -> 2.1702 s)",
                     [ref(RESULTS)],
                     {"purpose": "close the 0.02-0.05 s gap to sprint #1 by training a new launch/drive gait and a finish node on its handoff distribution",
                      "design_kind": "sequential_single_variable_arms",
                      "arms": ["p9_drive_spawn", "p10_launch_wt", "p11_resume", "p12s_resume", "p13_zero_training_finish_rebind", "p14_finish_retrain"],
                      "primary_endpoint": "official sprint best-12-of-24 finish time (s) and local paired best-half bootstrap CI vs deployed assembly",
                      "success_criteria": "assembled official eval: both panels 8-39 and 40-71 paired best-half bootstrap 95% CI exclude zero (faster), direction consistent, DNF reported; else no submission",
                      "stop_criteria": "if p14/p15 continuation does not beat deployed assembly on both panels, stop and report honestly"}))
entities.append(base("EXP:seesaw:p0-rl-port", "Experiment",
                     "Seesaw-race RL port p0-p3 + p12-lead: PPO baseline + continuation arms evaluated on house medium/hard pools",
                     [ref(f"{EXP_DIR}/PROBE-SETUP.md"), ref(RESULTS)],
                     {"purpose": "port the seesaw duel to the RL kit and train a PPO policy that beats the warm-start script policy",
                      "design_kind": "port_then_single_variable_arms",
                      "arms": ["p0_rl_20min", "p1_init_std005", "p2_init_std_baked", "p3_resume", "p12_lead_term"],
                      "primary_endpoint": "win-rate / pts per round on house medium/hard pools (TS) and 72-103 paired pool",
                      "success_criteria": "TS panel medium >= 0.938 and 72-103 paired significant improvement vs incumbent entry",
                      "stop_criteria": "two consecutive regression arms stop the continuation route; keep p0 entry"}))
entities.append(base("EXP:sprint:p15-finish-cont", "Experiment",
                     "Sprint p15 finish continuation (IN_FLIGHT, 45 min --resume p14 last.pt; gate frozen in RESULTS)",
                     [ref(CFG_P15), ref(GATE_PY), ref(RESULTS)],
                     {"purpose": "test whether more PPO steps on the same p14 finish recipe improve consistency in the finish segment (1.05 ms gap to #1)",
                      "design_kind": "single_arm_continuation",
                      "arms": ["p15_finish_cont"],
                      "primary_endpoint": "official assembled eval 8-39 and 40-71 paired best-half bootstrap CI vs deployed p14",
                      "success_criteria": "both panels CI exclude zero (faster), direction consistent, DNF reported; then submit",
                      "stop_criteria": "any panel CI crosses zero or DNF -> no submission, report honestly (IN_FLIGHT as of registration)"}))

# ---- TrainingRuns -----------------------------------------------------------
runs = [
    ("RUN:sprint:p10-launch-wt", "p10 launch-reward drive arm (45 min, spawn start, base-0 warm)", "p10-launch-wt", 1901211167,
     "2026-12-19T11:19:34Z", 60203008, "configs/sprint/p10_launch_wt.py", "spawn"),
    ("RUN:sprint:p11-launch-cont", "p11 resume drive arm (+45 min)", "p11-launch-cont", 750218604,
     "2026-12-19T12:07:32Z", 75415552, "configs/sprint/p10_launch_wt.py", "resume p10"),
    ("RUN:sprint:p12s-launch-cont", "p12s resume drive arm (+45 min)", "p12s-launch-cont", 275992705,
     "2026-12-19T12:54:30Z", 73506816, "configs/sprint/p10_launch_wt.py", "resume p11"),
    ("RUN:sprint:p14-finish", "p14 finish retrain 30 min on p12s handoff bank (warm r7 finish)", "p14-finish", 168999524,
     "2026-12-19T15:32:17Z", 23584768, "configs/sprint/p14_finish_launch.py", "warm r7 finish"),
]
for rid, label, key, seed, started, steps, cfg, init in runs:
    entities.append(base(rid, "TrainingRun", label, [ref(RESULTS)],
                         {"run_key": key, "train_seed": seed, "started_at": started,
                          "termination_reason": "minutes", "actual_steps": steps,
                          "effective_parameters": {"config": cfg, "init": init, "learner": "mlx",
                                                   "task_ref": "TASK:duckbench:sprint:v6"}}))

# ---- EvaluationRuns + MetricResults (p14 gate vs p13) -----------------------
entities.append(base("EV:sprint:p14:gate-8-39", "EvaluationRun",
                     "p14 assembly vs p13 assembly, seeds 8-39 (32 seeds, paired)",
                     [ref(RESULTS)],
                     {"run_key": "p14-finish", "evaluation_role": "deployment_gate_8_39",
                      "sample_count": 32, "valid_count": 32, "execution_status": "ok",
                      "note": "cand 2.1732447 vs base 2.1807238; 31/32 wins; 0 DNF"}))
entities.append(base("EV:sprint:p14:gate-40-71", "EvaluationRun",
                     "p14 assembly vs p13 assembly, seeds 40-71 (32 seeds, paired)",
                     [ref(RESULTS)],
                     {"run_key": "p14-finish", "evaluation_role": "deployment_gate_40_71",
                      "sample_count": 32, "valid_count": 32, "execution_status": "ok",
                      "note": "cand 2.1665434 vs base 2.1811313; 32/32 wins; 0 DNF"}))
entities.append(base("RES:sprint:p14:gate-8-39-delta", "MetricResult",
                     "p14 vs p13 paired mean -8.2678 ms (t -10.23), best-half bootstrap CI [-9.1235,-5.9126] ms, 31/32 wins, DNF 0",
                     [ref(RESULTS)],
                     {"value": -8.2678, "unit": "ms", "n_total": 32, "n_valid": 32,
                      "verification_status": "VERIFIED", "note": "paired mean delta; CI excludes zero => PASS"}))
entities.append(base("RES:sprint:p14:gate-40-71-delta", "MetricResult",
                     "p14 vs p13 paired mean -14.5913 ms (t -2.34), best-half bootstrap CI [-8.5537,-5.4303] ms, 32/32 wins, DNF 0",
                     [ref(RESULTS)],
                     {"value": -14.5913, "unit": "ms", "n_total": 32, "n_valid": 32,
                      "verification_status": "VERIFIED", "note": "paired mean delta; CI excludes zero => PASS"}))
entities.append(base("RES:sprint:p14:official", "MetricResult",
                     "p14 official attempt wdio7jqumw0d result 2.170207 s (best-12-of-24), worst 2.2165, rank #2",
                     [ref(RESULTS)],
                     {"value": 2.170207, "unit": "s", "n_total": 24, "n_valid": 24,
                      "verification_status": "VERIFIED", "note": "official attempt JSON; 0 DNF; percentile 96%"}))

# ---- Hypothesis (p15) -------------------------------------------------------
entities.append(base("HYP:sprint:p15-continuation", "Hypothesis",
                     "Continuing p14 finish training 45 min (same recipe) improves best-half finish time on the assembled strategy vs deployed p14 on both panels",
                     [ref(CFG_P15), ref(RESULTS)],
                     {"statement": "More PPO steps on the same p14 finish recipe reduce finish-segment inconsistency and beat deployed p14 on paired best-half panels 8-39 and 40-71",
                      "prediction": "both panels paired best-half bootstrap 95% CI exclude zero in the faster direction; DNF 0",
                      "falsifier": "either panel CI crosses zero, direction inconsistent, or any DNF -> no submission",
                      "status": "TESTABLE"}))

# ---- Claims -----------------------------------------------------------------
entities.append(base("CLM:sprint:p14-chain-2026-12-20", "Claim",
                     "Sprint p9-p14: launch-aware reward + resumed drive training + zero-training finish rebind + finish retrain on p12s handoff bank moved official result 2.22 -> 2.170207 s (#2, 1.05 ms behind #1)",
                     [ref(RESULTS), ref(K92)],
                     {"statement": ("From 2026-12-19 to 2026-12-20 the sprint official result moved 2.22 (r7) -> 2.19 (p11, q2zm9519yea6) "
                                    "-> 2.177365 (p13, h08j3dl0sflr, zero-training finish rebind) -> 2.170207 s (p14, wdio7jqumw0d, finish retrained 30 min). "
                                    "p14 passed a pre-frozen deployment gate vs p13 on two reused panels: 8-39 paired mean -8.27 ms (t -10.23, 31/32, CI [-9.12,-5.91]) "
                                    "and 40-71 -14.59 ms (t -2.34, 32/32, CI [-8.55,-5.43]), 0 DNF. Board 2026-12-20: #2, 1.05 ms behind #1 quacker-yyc 2.169155."),
                      "scope": "capability of the sprint v6 task; panels 8-39 and 40-71 are reused comparison panels, not fresh confirmation; p15 continuation is IN_FLIGHT and not part of this claim",
                      "evidence_level": "MEASURED",
                      "limitations": "local best-16/32 proxy vs official best-12-of-24; panels reused; single training seed per arm; p14 submission metadata minutes 196.45 is cumulative assembly cost",
                      "epistemic_status": "SUPPORTED", "origin": "SELF_GENERATED", "form": "DECLARATIVE",
                      "acquisition": "EXPERIENCE", "verification": "MEASURED"}))
entities.append(base("CLM:seesaw:p0-rl-port-2026-12-20", "Claim",
                     "Seesaw-race RL port (p0) beat the warm-start policy on house pools (medium 1.000, hard 0.781 on 8-39) and holds ladder #1 (1560, 9-8-3) on 2026-12-20; continuation arms p1/p2/p3/p12-lead did not improve",
                     [ref(RESULTS)],
                     {"statement": ("Seesaw-race RL port p0 (20 min PPO, TS select best) scored 1.000 vs medium and 0.781 vs hard on 8-39 (warm start 0.531/0.445), "
                                    "0.938/0.945 on 40-71; submitted as @topprism v4, reached #1 (1560, 9-8-3 observed 2026-12-20). "
                                    "Continuation arms p1/p2/p3 regressed (medium 0.844/0.750/0.906 vs p0 0.938) and p12 lead term was non-significant on 72-103 (+0.0156, t=+0.33), not submitted."),
                      "scope": "seesaw-race duel rated ladder as of 2026-12-20; house medium/hard pools and 72-103 paired pool; one training run per arm",
                      "evidence_level": "MEASURED",
                      "limitations": "rating is provisional/volatile with matchmaking; p0 health check 64/64 clean; continuation route closed on current reward/pool config",
                      "epistemic_status": "SUPPORTED", "origin": "SELF_GENERATED", "form": "DECLARATIVE",
                      "acquisition": "EXPERIENCE", "verification": "MEASURED"}))

# ---- Relations --------------------------------------------------------------–-----
TASK_SPRINT = "TASK:duckbench:sprint:v6"
TASK_SEESAW = "TASK:duckbench:seesaw-race:v1"
relations = [
    {"from": "EXP:sprint:breakthrough-p9-p14", "relation": "PRODUCES", "to": "RUN:sprint:p10-launch-wt"},
    {"from": "EXP:sprint:breakthrough-p9-p14", "relation": "PRODUCES", "to": "RUN:sprint:p11-launch-cont"},
    {"from": "EXP:sprint:breakthrough-p9-p14", "relation": "PRODUCES", "to": "RUN:sprint:p12s-launch-cont"},
    {"from": "EXP:sprint:breakthrough-p9-p14", "relation": "PRODUCES", "to": "RUN:sprint:p14-finish"},
    {"from": "EXP:sprint:breakthrough-p9-p14", "relation": "EXECUTED_VIA", "to": "EV:sprint:p14:gate-8-39"},
    {"from": "EXP:sprint:breakthrough-p9-p14", "relation": "EXECUTED_VIA", "to": "EV:sprint:p14:gate-40-71"},
    {"from": "EXP:sprint:p15-finish-cont", "relation": "TESTED_BY", "to": "HYP:sprint:p15-continuation"},
    {"from": "EXP:seesaw:p0-rl-port", "relation": "SUPPORTS", "to": "CLM:seesaw:p0-rl-port-2026-12-20"},
    {"from": "ART:K92-2026-12-20-sprint-p9-p14-and-seesaw-rl", "relation": "SUPPORTS", "to": "CLM:sprint:p14-chain-2026-12-20"},
    {"from": "ART:seesaw-rl-results-2026-12-19", "relation": "SUPPORTS", "to": "CLM:sprint:p14-chain-2026-12-20"},
    {"from": "ART:seesaw-rl-results-2026-12-19", "relation": "SUPPORTS", "to": "CLM:seesaw:p0-rl-port-2026-12-20"},
    {"from": "LB:sprint:2026-12-20", "relation": "SUPPORTS", "to": "CLM:sprint:p14-chain-2026-12-20"},
    {"from": "LB:seesaw-race:2026-12-20", "relation": "SUPPORTS", "to": "CLM:seesaw:p0-rl-port-2026-12-20"},
    {"from": "ATT:sprint:p13-r7fin-combo", "relation": "SUPPORTS", "to": "CLM:sprint:p14-chain-2026-12-20"},
    {"from": "ATT:sprint:p14-finish", "relation": "SUPPORTS", "to": "CLM:sprint:p14-chain-2026-12-20"},
    {"from": "ATT:seesaw-race:v4-rl", "relation": "SUPPORTS", "to": "CLM:seesaw:p0-rl-port-2026-12-20"},
    {"from": "RES:sprint:p14:gate-8-39-delta", "relation": "EVALUATED_ON", "to": "EV:sprint:p14:gate-8-39"},
    {"from": "RES:sprint:p14:gate-40-71-delta", "relation": "EVALUATED_ON", "to": "EV:sprint:p14:gate-40-71"},
    {"from": "RES:sprint:p14:official", "relation": "EVALUATED_ON", "to": TASK_SPRINT},
    {"from": "RES:sprint:p14:gate-8-39-delta", "relation": "SUPPORTS", "to": "CLM:sprint:p14-chain-2026-12-20"},
    {"from": "RES:sprint:p14:gate-40-71-delta", "relation": "SUPPORTS", "to": "CLM:sprint:p14-chain-2026-12-20"},
    {"from": "RES:sprint:p14:official", "relation": "SUPPORTS", "to": "CLM:sprint:p14-chain-2026-12-20"},
    {"from": "CLM:sprint:p14-chain-2026-12-20", "relation": "SUPPORTS", "to": "SCP:sprint:v6"},
    {"from": "CLM:seesaw:p0-rl-port-2026-12-20", "relation": "SUPPORTS", "to": "SCP:duels"},
    {"from": "RUN:sprint:p14-finish", "relation": "EVALUATED_ON", "to": "EV:sprint:p14:gate-8-39"},
    {"from": "RUN:sprint:p14-finish", "relation": "EVALUATED_ON", "to": "EV:sprint:p14:gate-40-71"},
    {"from": "RUN:sprint:p10-launch-wt", "relation": "SUPPORTS", "to": "CLM:sprint:p14-chain-2026-12-20"},
    {"from": "RUN:sprint:p11-launch-cont", "relation": "SUPPORTS", "to": "CLM:sprint:p14-chain-2026-12-20"},
    {"from": "RUN:sprint:p12s-launch-cont", "relation": "SUPPORTS", "to": "CLM:sprint:p14-chain-2026-12-20"},
    {"from": "CLM:sprint:p14-chain-2026-12-20", "relation": "DERIVES_FROM", "to": "ART:seesaw-rl-results-2026-12-19"},
]


def existing_ids(wanted):
    """Line-prefix scan of the JSONL stores (no full parse of giant Decision lines)."""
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
    seen, out = set(), []
    for line in lines:
        if not line.strip():
            continue
        r = json.loads(line)
        key = (r["from"], r["relation"], r["to"])
        if key in seen:
            continue
        seen.add(key)
        out.append(line)
    added = 0
    for r in relations:
        key = (r["from"], r["relation"], r["to"])
        if key not in seen:
            out.append(json.dumps(r, ensure_ascii=False))
            seen.add(key)
            added += 1
    rp.write_text("\n".join(out) + "\n")
    print("relations.jsonl: +%d (total %d)" % (added, len(out)))


if __name__ == "__main__":
    main()
