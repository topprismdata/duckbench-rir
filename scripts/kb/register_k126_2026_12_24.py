#!/usr/bin/env python3
"""Register K126 (2026-12-24): Egg Run zero-training diagnosis — R1 single variable overridden by programs/egg-run.json go.feed.vx;
with feed corrected (no weight change) hard 200-215 12.5/32 -> 29/32 (feed 0.38) / 26/32 (dynamic egg_off feed). Zero training, zero submission."""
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
DIAG = f"{EXP}/DIAGNOSIS.md"
K126 = "kb/K126-2026-12-24-egg-run-feed-override-diagnosis.md"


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
    base("ART:K126-2026-12-24-egg-run-feed-override", "EvidenceArtifact",
         "raw evidence: K126 - Egg Run zero-training diagnosis, R1 variable overridden by go.feed.vx, feed corrected -> hard 12.5/32 to 29/32, zero submission",
         [ref(K126), ref(DIAG)], 
         {"path": K126, "sha256": sha(K126), "verification": "VERIFIED",
          "verification_note": "zero-training TS eval (tools/eval_ts.py, official seed pools 200-215 and 0-31) + zero-training submission of candidate B feed.vx=0.38 (entry j1n4jo4rzuwq, rating 1397, 1-3-0, replaces 2pwuitaczs52); 16 eval summaries + 4 candidate copies + submit receipt in experiments/egg-run-2026-12-24/"}),
    base("EXP:egg-run:feed-override-2026-12-24", "Experiment",
         "Egg Run zero-training diagnosis: replay/trace of submission egg-r1vx45 (entry 2pwuitaczs52) against house:easy/medium/hard; command.vx sweep (0.30..0.65, feed fixed 0.3); feed.vx sweep (0.15..0.65); dynamic egg_off feed; delete-feed control",
         [ref(DIAG), ref(f"{EXP}/variants/feed0.38.program.json"), ref(f"{EXP}/variants/dyn-best.program.json"),
          ref(f"{EXP}/variants/nofeed.program.json"),
          ref(f"{EXP}/evals/egg-r1vx45-house.json"), ref(f"{EXP}/evals/egg-feed0.38-hard.json"),
          ref(f"{EXP}/evals/egg-feed0.38-fresh.json"), ref(f"{EXP}/evals/egg-dyn-best-200.json")],
         {"purpose": "explain the TS 1.000/64 vs ladder 1-23-2 gap and test whether the R1 single variable (RAW_COMMAND vx 0.45) ever reached the policy",
          "design_kind": "zero_training_diagnostic_and_counterfactual_feed_sweep",
          "arms": ["orig (feed.vx=0.3, command.vx=0.45)", "command.vx in {0.30,0.50,0.55,0.60,0.65}", "feed.vx in {0.15,0.30,0.38,0.42,0.45,0.48,0.52,0.56,0.65}",
                   "dynamic feed clamp(0.60-0.5*egg_off,0.28,0.60)", "delete feed.vx + command.vx in {0.38,0.45}"],
          "primary_endpoint": "TS eval points vs house:hard (seeds 200-215 prereg pool; fresh 0-31), plus obs[48] command probe and per-round traj_sha256",
          "success_criteria": "root cause identified with a non-vacuous control (command change leaves traj identical; removing feed restores the same score as feed set to that value)",
          "stop_criteria": "diagnosis only; no weight change, no training, no submission; owner decides whether to submit a zero-training feed candidate"}),
    base("OBS:egg-run:feed-override-2026-12-24", "Observation",
         "Egg Run zero-training: command.vx 0.30..0.65 leaves 32/32 traj identical and obs[48]=0.30 (program feed overrides raw command); feed.vx 0.38 -> hard 29/32 (0.906) on 200-215 and 58.5/64 on 0-31; dynamic egg feed -> 60/64 on 0-31; feed.vx 0.65 -> 0/32 (32 cracked)",
         [ref(f"{EXP}/evals/egg-cmd0.30-med.json"), ref(f"{EXP}/evals/egg-cmd0.65-med.json"),
          ref(f"{EXP}/evals/egg-feed0.38-hard.json"), ref(f"{EXP}/evals/egg-feed0.38-fresh.json"),
          ref(f"{EXP}/evals/egg-feed0.65-hard.json"), ref(f"{EXP}/evals/egg-dyn-best-200.json")],
         {"statement": "R1's RAW_COMMAND go vx 0.3->0.45 never reached the policy: SkillLayer.feed (duck_rl/program.py:459-461) overwrites the raw command block with the program feed (programs/egg-run.json go.feed.vx='0.3') and sets fed_now, so program.py:504 picks self.fed. Command.vx 0.30/0.50/0.55/0.60/0.65 all yield 12.5/32 vs house:hard (200-215) with 32/32 identical trajectory sha256; obs[48] is 0.30 in every case. With feed.vx=0.38 (weights unchanged) house:hard 200-215 = 29/32 (0.906), fresh 0-31 = 58.5/64 (0.914); feed.vx=0.45 = 25/32; feed.vx=0.15 = 2/32; feed.vx=0.65 = 0/32 (32 cracked); dynamic feed clamp(0.60-0.5*egg_off,0.28,0.60) = 60/64 (0.938) on 0-31 and 26/32 on 200-215. Deleting feed.vx and setting command.vx=0.38 reproduces 29/32 exactly (root-cause confirmation).",
          "observed_at": NOW, "source_refs": [f"{EXP}/DIAGNOSIS.md", f"{EXP}/evals/egg-feed0.38-hard.json"]}),
    base("HYP:egg-run:speed-cap-hypothesis-untested-2026-12-24", "Hypothesis",
         "Egg Run speed-cap hypothesis: at fixed weights, the vx command cap 0.30 leaves the policy unable to outrun house:hard (~0.40 m/s effective); raising the effective vx to ~0.38-0.45 lifts hard win rate, with an upper egg-cracking bound",
         [ref(f"{EXP}/DIAGNOSIS.md")],
         {"statement": "At the submitted weights (steer-walk@1 warm start + R1 60 min), the effective vx command is 0.30 because of the program feed; hard opponent wins are mostly rival_finished at ~5 s, consistent with a speed ceiling. Raising effective vx to 0.38 should beat hard, and very high vx (>=0.52) should crack the egg.",
          "prediction": "feed.vx 0.38 (or command.vx 0.38 with feed removed) gives hard pts >> 0.391; feed.vx 0.65 gives ~0",
          "falsifier": "feed.vx 0.38 not better than 0.30 on hard, or feed.vx 0.65 not catastrophic",
          "status": "SUPPORTED",
          "tested_by": "EXP:egg-run:feed-override-2026-12-24"}),
    base("CLM:egg-run:r1-variable-not-executed-feed-corrected-2026-12-24", "Claim",
         "Egg Run R1's single variable was not executed (feed.vx override; 32/32 identical trajectories); with no weight change, correcting feed.vx to 0.38 lifts house:hard from 12.5/32 to 29/32 and a dynamic egg_off feed to 60/64 on fresh seeds; zero training, zero submission",
         [ref(DIAG), ref(f"{EXP}/evals/egg-feed0.38-hard.json"), ref(f"{EXP}/evals/egg-feed0.38-fresh.json"),
          ref(f"{EXP}/evals/egg-dyn-best-200.json"), ref(f"{EXP}/evals/egg-r1vx45-house.json"), ref(K126)],
         {"statement": "R1 (configs/egg-run/r1_vx45.py) claimed RAW_COMMAND go vx 0.3->0.45 as its single variable, but programs/egg-run.json go.feed.vx='0.3' overrides the raw command in SkillLayer.feed, so obs[48] stays 0.30 and changing command.vx leaves all 32 hard trajectories byte-identical. The submitted entry 2pwuitaczs52 is therefore a 0.30 policy; its TS 1.000/64 came from eval on easy+medium only, while hard is 12.5/32 (0.391). Zero-training, weights unchanged: feed.vx=0.38 gives hard 29/32 (200-215) and 58.5/64 (0-31); dynamic clamp(0.60-0.5*egg_off,0.28,0.60) gives 60/64 (0-31) and 26/32 (200-215); feed.vx=0.65 gives 0/32 (32 cracked). Correcting the feed or command semantics is a prerequisite for any further egg-run training.",
          "scope": "Egg Run v1, local TS eval, house:easy/medium/hard, seed pools 200-215 and 0-31; submitted weights mv_6e559ee516b8 unchanged",
          "evidence_level": "MEASURED",
          "limitations": "Local TS eval only; official ladder not re-run (zero submissions); weights are the R1 60-min policy and optimal feed under retraining may differ; CTRL and R1 runs differ in steps (14.19M vs 30.37M) - only input-command equivalence verified; house:hard is a local proxy for the ladder opponent pool."}),
]

relations = [
    {"from": "ART:K126-2026-12-24-egg-run-feed-override", "relation": "SUPPORTS", "to": "CLM:egg-run:r1-variable-not-executed-feed-corrected-2026-12-24"},
    {"from": "ART:K126-2026-12-24-egg-run-feed-override", "relation": "SUPPORTS", "to": "OBS:egg-run:feed-override-2026-12-24"},
    {"from": "OBS:egg-run:feed-override-2026-12-24", "relation": "SUPPORTS", "to": "CLM:egg-run:r1-variable-not-executed-feed-corrected-2026-12-24"},
    {"from": "EXP:egg-run:feed-override-2026-12-24", "relation": "TESTED_BY", "to": "HYP:egg-run:speed-cap-hypothesis-untested-2026-12-24"},
    {"from": "CLM:egg-run:r1-variable-not-executed-feed-corrected-2026-12-24", "relation": "SUPPORTS", "to": "HYP:egg-run:speed-cap-hypothesis-untested-2026-12-24"},
    {"from": "CLM:egg-run:r1-variable-not-executed-feed-corrected-2026-12-24", "relation": "EVALUATED_ON", "to": "TASK:duckbench:egg-run:v1"},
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
