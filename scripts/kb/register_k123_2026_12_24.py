#!/usr/bin/env python3
"""Register K123 (2026-12-24): wheel W-B champion warm-start + training-period wz feed, S3 gate FAIL."""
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
EXP = "experiments/wheel-wbf-2026-12-24"
RESULTS = f"{EXP}/RESULTS.md"
K123 = "kb/K123-2026-12-24-wheel-wbf-result.md"
K102 = "kb/K102-2026-12-20-wheel-508-errata-and-wz-feed-probe.md"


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
    base("ART:K123-2026-12-24-wheel-wbf-result", "EvidenceArtifact",
         "raw evidence: K123 - wheel W-B champion warm-start + training-period wz feed, S3 gate FAIL, zero submissions",
         [ref(K123), ref(RESULTS)],
         {"path": K123, "sha256": sha(K123), "verification": "VERIFIED",
          "verification_note": "pre-registered (PREREG.md) single-arm wheel probe; official CLI simulate with isolated DUCKBENCH_HOME + DUCKBENCH_NO_UPLOAD=1; zero submissions; C3 pool unopened"}),
    base("EXP:wheel:wbf-2026-12-24", "Experiment",
         "wheel W-B: warm start from 5.08 champion (mv_d1c7ce1fb098) with training-period wz heading-hold feed in walk-stand host, S3 seeds 416-447 paired vs champion submission",
         [ref(f"{EXP}/PREREG.md"), ref(f"{EXP}/panel-base-S3-416-447.json"),
          ref(f"{EXP}/panel-cand-S3-416-447.json"), ref(f"{EXP}/mechanism-S3-cand-416-447.json"),
          ref("duck-rl/configs/wheel/wheel_wbf.py"), ref("duck-rl/programs/wheel-run-wzfeed.json")],
         {"purpose": "test H-WBF: whether a move warm-started from the 5.08 champion and trained with the wz heading-hold feed in the program (not grafted after wz=0 training) adapts to the feed and beats the champion on fresh S3",
          "design_kind": "pre_registered_single_arm_warm_start_feed_training",
          "arms": ["warm start mv_d1c7ce1fb098 (r37_wheel_chain_champ), walk-stand host, feed wz clamp(1.5*wrap(launch_heading-heading), +-0.45), reward = baseline verbatim, 60 min, seed 1212"],
          "primary_endpoint": "S3 seeds 416-447 paired finish-time delta (cand - 5.08 champion submission mv_d1c7ce1fb098); gate mean <= -0.084 s and paired-t 95% CI upper < 0",
          "success_criteria": "gate PASS on S3 (then C3 pool 448-511); zero submission",
          "stop_criteria": "60 min budget, no top-up; C3 not opened if S3 fails",
          "result": "S3 cand 5.2538 s 31/32 vs champion 5.1362 s 32/32, delta +0.2819 s CI95 [-0.6211,+1.1849] FAIL (direction gate also FAIL); C3 not opened; mechanism steady theta 22.63 deg / rim 0.649 vs champion 24.17 deg / 0.681"}),
    base("OBS:wheel:wbf-s3-2026-12-24", "Observation",
         "W-B (champion warm start + training-period wz feed): S3 416-447 5.2538 s best-16/32, 31/32 finished; paired delta +0.2819 s CI95 [-0.6211,+1.1849] FAIL; mechanism theta 22.63 deg / rim 0.649",
         [ref(f"{EXP}/panel-cand-S3-416-447.json"), ref(f"{EXP}/panel-base-S3-416-447.json"),
          ref(f"{EXP}/mechanism-S3-cand-416-447.json"), ref(f"{EXP}/mechanism-S3-base-416-447.json")],
         {"statement": "wheel-wbf1 (configs/wheel/wheel_wbf.py + programs/wheel-run-wzfeed.json, WARM_MLP submissions/r37_wheel_chain_champ/policy.mlp.json = mv_d1c7ce1fb098, export pin mv_c88991aa7ace ckpt-40501248, 60.27 min, 48.01M steps, seed 1212, TS select-best 5.26 s, in-loop start 5.44 s -> best 5.26 s): official CLI simulate wheel on fresh S3 seeds 416-447 gives best-16-of-32 5.2538 s, 31/32 finished, worst 15.0. Paired vs 5.08 champion submission (mv_d1c7ce1fb098, wheel-run.json wz=0, same pool 5.1362 s, 32/32): mean delta +0.2819 s, sd 2.5041, 95% t-CI [-0.6211, +1.1849], 6 faster / 26 slower. Python-env mechanism replay (S3): cand finished 32, finish_mean 5.433, steady theta 22.63 deg (16.2-25.2), steady rim 0.649; champion finished 30, finish_mean 5.898, steady theta 24.17 deg (18.6-25.6), steady rim 0.681.",
          "observed_at": NOW, "source_refs": [f"{EXP}/panel-cand-S3-416-447.json", f"{EXP}/mechanism-S3-cand-416-447.json"]}),
    base("HYP:wheel:wbf-feed-in-training-2026-12-24", "Hypothesis",
         "Training a move warm-started from the 5.08 champion with the wz heading-hold feed in the program beats the champion on fresh S3 (delta <= -0.084 s, CI upper < 0)",
         [ref(f"{EXP}/PREREG.md")],
         {"statement": "K102 showed grafting the wz heading-hold feed onto a wz=0-trained move fails; training the feed in from the champion warm start adapts the move to the feed and beats the champion on fresh S3 seeds 416-447.",
          "prediction": "S3 paired delta mean <= -0.084 s and CI upper < 0; mechanism steady theta / rim at or above champion",
          "falsifier": "S3 gate FAIL and/or mechanism steady theta below champion",
          "status": "FALSIFIED",
          "tested_by": "EXP:wheel:wbf-2026-12-24"}),
    base("CLM:wheel:wbf-feed-in-training-not-supported-2026-12-24", "Claim",
         "Wheel W-B negative: champion warm-start + training-period wz feed not supported at 60 min (S3 +0.282 s CI upper +1.185, 31/32 finished; C3 unopened; zero submissions)",
         [ref(f"{EXP}/panel-cand-S3-416-447.json"), ref(f"{EXP}/mechanism-S3-cand-416-447.json"),
          ref(K123), ref(K102)],
         {"statement": "In a pre-registered 60-min single-arm probe of the K102-section-4 lever (feed in training, not grafted), a move warm-started from the 5.08 champion (mv_d1c7ce1fb098) and trained with the wz heading-hold feed in walk-stand host did not beat the champion on fresh S3 seeds 416-447: 5.2538 s vs 5.1362 s, paired delta +0.2819 s CI95 [-0.6211,+1.1849], 6/32 faster; mechanism steady theta 22.63 deg / rim 0.649 vs champion 24.17 deg / 0.681. Gate FAIL -> C3 448-511 not opened, zero submissions. Does not refute longer budgets, other seeds, walk-stand posture-slot training, or raw-host flat-ground pre-training; single seed, wide CI.",
          "scope": "Wheel v2, S3 fresh seeds 416-447, official CLI simulate, 60 min, no submission",
          "evidence_level": "MEASURED",
          "limitations": "One run (seed 1212); mechanism replay is Python-env (step-1 capture method, env != TS); S3 pool now spent."}),
]

relations = [
    {"from": "ART:K123-2026-12-24-wheel-wbf-result", "relation": "SUPPORTS", "to": "CLM:wheel:wbf-feed-in-training-not-supported-2026-12-24"},
    {"from": "ART:K123-2026-12-24-wheel-wbf-result", "relation": "SUPPORTS", "to": "OBS:wheel:wbf-s3-2026-12-24"},
    {"from": "OBS:wheel:wbf-s3-2026-12-24", "relation": "SUPPORTS", "to": "CLM:wheel:wbf-feed-in-training-not-supported-2026-12-24"},
    {"from": "EXP:wheel:wbf-2026-12-24", "relation": "TESTED_BY", "to": "HYP:wheel:wbf-feed-in-training-2026-12-24"},
    {"from": "CLM:wheel:wbf-feed-in-training-not-supported-2026-12-24", "relation": "REFUTES", "to": "HYP:wheel:wbf-feed-in-training-2026-12-24"},
    {"from": "CLM:wheel:wbf-feed-in-training-not-supported-2026-12-24", "relation": "EVALUATED_ON", "to": "TASK:duckbench:wheel:v2"},
    {"from": "CLM:wheel:wbf-feed-in-training-not-supported-2026-12-24", "relation": "DERIVES_FROM", "to": "ART:K102-2026-12-20-wheel-508-errata-and-wz-feed-probe"},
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
