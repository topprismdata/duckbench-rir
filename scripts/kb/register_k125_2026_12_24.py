#!/usr/bin/env python3
"""Register K125 (2026-12-24): wheel L2 champion warm-start + wz feed + training-time command distribution (CMD_SCHEDULE vx 0.10/0.19), S5 gate FAIL + mechanism kill criterion -> wheel training line closed."""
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
EXP = "experiments/wheel-cmd-2026-12-24"
RESULTS = f"{EXP}/RESULTS.md"
K125 = "kb/K125-2026-12-24-wheel-cmd-result.md"
K124 = "kb/K124-2026-12-24-wheel-ks-result.md"
REVIEW = "docs/specs/2026-12-24-wheel-cmd-gpt-review.txt"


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
    base("ART:K125-2026-12-24-wheel-cmd-result", "EvidenceArtifact",
         "raw evidence: K125 - wheel L2 champion warm-start + wz feed + training-time command distribution, S5 gate FAIL + mechanism kill criterion, wheel training line closed, zero submissions",
         [ref(K125), ref(RESULTS)],
         {"path": K125, "sha256": sha(K125), "verification": "VERIFIED",
          "verification_note": "pre-registered (PREREG.md) single-arm wheel probe; official CLI simulate with isolated DUCKBENCH_HOME + DUCKBENCH_NO_UPLOAD=1; zero submissions; C5 pool 704-767 unopened"}),
    base("EXP:wheel:cmd-2026-12-24", "Experiment",
         "wheel L2: warm start from 5.08 champion (mv_d1c7ce1fb098) with training-period wz heading-hold feed plus per-episode command draw vx in {0.10, 0.19} (CMD_SCHEDULE mode=episode, eval pinned 0.19), S5 seeds 608-639 paired vs champion submission",
         [ref(f"{EXP}/PREREG.md"), ref(f"{EXP}/panel-base-S5-608-639.json"),
          ref(f"{EXP}/panel-cand-S5-608-639.json"), ref(f"{EXP}/mechanism-S5-cand-608-639.json"),
          ref("duck-rl/configs/wheel/wheel_cmd.py"), ref("duck-rl/programs/wheel-run-wzfeed.json"),
          ref(REVIEW, note="GPT five-round independent design review, verdict REVISE: run frozen L2, no budget top-up, no automatic L3")],
         {"purpose": "test H-CMD: whether widening the training-time command distribution (single-point vx 0.19 -> per-episode draw {0.10, 0.19}) lifts the steady-theta basin and beats the champion on fresh S5",
          "design_kind": "pre_registered_single_arm_warm_start_feed_training_command_distribution",
          "arms": ["warm start mv_d1c7ce1fb098 (r37_wheel_chain_champ), walk-stand host, feed wz clamp(1.5*wrap(launch_heading-heading), +-0.45), reward = baseline verbatim, CMD_SCHEDULE {'mode':'episode','values':[0.10,0.19]} (only diff vs wheel_wbf.py), 60 min, seed 1214"],
          "primary_endpoint": "S5 seeds 608-639 paired finish-time delta (cand - 5.08 champion submission mv_d1c7ce1fb098); gate mean <= -0.084 s and paired-t 95% CI upper < 0",
          "success_criteria": "gate PASS on S5 AND mechanism steady theta above champion 23.4 deg (then C5 pool 704-767); zero submission",
          "stop_criteria": "60 min budget, no top-up; mechanism theta below threshold = line closed even if gate passes; L3 re-open requires L3-G01..G07 (new mechanism evidence, falsifiable two-stage prediction, equivalence check, frozen pools, pre-registered close rule, owner authorization)",
          "result": "S5 cand 5.1650 s 31/32 vs champion 5.1125 s 31/32, delta +0.2919 s CI95 [-0.5769,+1.1606] FAIL (direction gate also FAIL); mechanism steady theta 23.35 deg / rim 0.659 vs champion 23.80 deg / 0.671 (paired -0.45 deg, below 23.4 threshold) -> kill criterion triggered; C5 not opened; wheel training line closed per PREREG + GPT review 5.4"}),
    base("OBS:wheel:cmd-s5-2026-12-24", "Observation",
         "L2 (champion warm start + training-period wz feed + per-episode vx draw {0.10,0.19}): S5 608-639 5.1650 s best-16/32, 31/32 finished; paired delta +0.2919 s CI95 [-0.5769,+1.1606] FAIL; mechanism theta 23.35 deg vs same-pool champion 23.80 deg",
         [ref(f"{EXP}/panel-cand-S5-608-639.json"), ref(f"{EXP}/panel-base-S5-608-639.json"),
          ref(f"{EXP}/mechanism-S5-cand-608-639.json"), ref(f"{EXP}/mechanism-S5-base-608-639.json"),
          ref(f"{EXP}/stage-decomp-champ-S4-512-543.json")],
         {"statement": "wheel-cmd1 (configs/wheel/wheel_cmd.py + programs/wheel-run-wzfeed.json, WARM_MLP submissions/r37_wheel_chain_champ/policy.mlp.json = mv_d1c7ce1fb098, export pin mv_485b1a28f147 best-by-TS, 60.02 min train_s 3601.2, 56.42M steps, seed 1214, TS select-best 5.31 s, in-loop start 5.44 s -> best 5.31 s): official CLI simulate wheel on fresh S5 seeds 608-639 gives best-16-of-32 5.1650 s, 31/32 finished, worst 15.0. Paired vs 5.08 champion submission (mv_d1c7ce1fb098, wheel-run.json wz=0, same pool 5.1125 s, 31/32): mean delta +0.2919 s, sd 2.4090, 95% t-CI [-0.5769, +1.1606], 9 faster / 23 slower. Python-env mechanism replay (S5, train=False pins vx 0.19): cand finished 31, finish_mean 5.770, steady theta 23.35 deg (17.45-25.80), steady rim 0.659; champion finished 31, finish_mean 5.685, steady theta 23.80 deg (18.68-26.03), rim 0.671. Basin not lifted (paired -0.45 deg; 23.35 < 23.4 threshold either way). Measurement-contract note: the 23.4 deg threshold is pool-sensitive (champion reads 22.97 deg on S4, 23.80 deg on S5); theta window t in [2s, finish], theta mean over finished seeds only (DNF counts 15.0 in finish_mean, excluded from theta mean) - same contract as W-B/L1, unchanged for L2. R2-04 closed: lab/fastenv.py obs slots 48-50 carry cmd[0:3], the policy observes the actual command (genuine command-conditioned training). Zero-training stage decomposition of the champion on consumed S4: ramp 1.43 s (26.1%) + cruise 4.13 s (73.9%), cruise rate 0.2317 turns/s ~= theta-equilibrium value.",
          "observed_at": NOW, "source_refs": [f"{EXP}/panel-cand-S5-608-639.json", f"{EXP}/mechanism-S5-cand-608-639.json", f"{EXP}/stage-decomp-champ-S4-512-543.json"]}),
    base("HYP:wheel:cmd-distribution-lifts-basin-2026-12-24", "Hypothesis",
         "Widening the training-time command distribution (per-episode vx draw {0.10, 0.19}, eval pinned 0.19) on champion warm-start + wz feed lifts the steady-theta basin above the champion (23.4 deg) and beats the champion on fresh S5 (delta <= -0.084 s, CI upper < 0)",
         [ref(f"{EXP}/PREREG.md"), ref("docs/specs/2026-12-24-wheel-next-lever-literature-synthesis.md", note="frozen lever map L2; Cassie task randomization + CHRL curricular principle")],
         {"statement": "K123/K124 falsified the feed+warm-start pair as-is on two seeds; the frozen lever map ordered L2 (command-distribution coverage) next: single-point command training is brittle out of distribution (Cassie/CHRL), so covering vx {0.10, 0.19} in training should lift the balance-angle basin and carry to the official single-point evaluation.",
          "prediction": "S5 paired delta mean <= -0.084 s and CI upper < 0; mechanism steady theta above champion 23.4 deg",
          "falsifier": "S5 gate FAIL and/or mechanism steady theta not above the champion / 23.4 deg threshold",
          "status": "FALSIFIED",
          "tested_by": "EXP:wheel:cmd-2026-12-24"}),
    base("CLM:wheel:cmd-not-supported-line-closed-2026-12-24", "Claim",
         "Wheel L2 negative + line closure: command-distribution training not supported at 60 min (S5 +0.292 s CI upper +1.161, 31/32 finished; theta basin not lifted, 23.35 vs 23.80 deg); the feed+warm-start family (W-B / L1 / L2) is falsified at this dose; wheel training line closed, zero submissions",
         [ref(f"{EXP}/panel-cand-S5-608-639.json"), ref(f"{EXP}/mechanism-S5-cand-608-639.json"),
          ref(K125), ref(K124), ref(REVIEW)],
         {"statement": "In a pre-registered 60-min single-arm probe widening the training-time command distribution (per-episode vx draw {0.10, 0.19}) onto the champion warm-start + wz-feed recipe, the candidate did not beat the champion on fresh S5 seeds 608-639: 5.1650 s vs 5.1125 s, paired delta +0.2919 s CI95 [-0.5769,+1.1606], 9/32 faster; mechanism steady theta 23.35 deg vs same-pool champion 23.80 deg (basin not lifted; kill criterion triggered). Third consecutive fresh-pool FAIL of the family (W-B +0.2819 S3, L1 +0.3737 S4, L2 +0.2919 S5) with the same in-training-TS-improves / fresh-pool-negative shape. Erratum carried per GPT review R1: W-B and L1 are not strict same-recipe seed repeats (L1 adds the KL anchor) - same technical family, not a replicated treatment. Per PREREG stop rule and GPT review 5.4: wheel training line closed; L3 (raw-host two-stage) re-open requires L3-G01..G07 including new mechanism evidence and owner authorization; incremental compute moves to other challenges with mechanism-evidence admission. Does not refute longer training, other command-value sets, or non-training levers; single seed, wide CI.",
          "scope": "Wheel v2, S5 fresh seeds 608-639, official CLI simulate, 60 min, no submission",
          "evidence_level": "MEASURED",
          "limitations": "One run (seed 1214); mechanism replay is Python-env (step-1 capture, env != TS); the 23.4 deg threshold is pool-sensitive (+-0.4 deg champion drift across pools); full-run per-branch exposure stats unavailable (worker stdout not in train.log) - exposure verified by direct ChallengeEnv probe at launch (8 draws: 3x 0.10, 5x 0.19); S5 pool now spent; C5 704-767 reserved-unopened."}),
]

relations = [
    {"from": "ART:K125-2026-12-24-wheel-cmd-result", "relation": "SUPPORTS", "to": "CLM:wheel:cmd-not-supported-line-closed-2026-12-24"},
    {"from": "ART:K125-2026-12-24-wheel-cmd-result", "relation": "SUPPORTS", "to": "OBS:wheel:cmd-s5-2026-12-24"},
    {"from": "OBS:wheel:cmd-s5-2026-12-24", "relation": "SUPPORTS", "to": "CLM:wheel:cmd-not-supported-line-closed-2026-12-24"},
    {"from": "EXP:wheel:cmd-2026-12-24", "relation": "TESTED_BY", "to": "HYP:wheel:cmd-distribution-lifts-basin-2026-12-24"},
    {"from": "CLM:wheel:cmd-not-supported-line-closed-2026-12-24", "relation": "REFUTES", "to": "HYP:wheel:cmd-distribution-lifts-basin-2026-12-24"},
    {"from": "CLM:wheel:cmd-not-supported-line-closed-2026-12-24", "relation": "EVALUATED_ON", "to": "TASK:duckbench:wheel:v2"},
    {"from": "CLM:wheel:cmd-not-supported-line-closed-2026-12-24", "relation": "DERIVES_FROM", "to": "ART:K124-2026-12-24-wheel-ks-result"},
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
