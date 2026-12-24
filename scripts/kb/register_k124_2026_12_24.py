#!/usr/bin/env python3
"""Register K124 (2026-12-24): wheel L1 champion warm-start + training-period wz feed + Kickstarting KL anchor, S4 gate FAIL."""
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
EXP = "experiments/wheel-ks-2026-12-24"
RESULTS = f"{EXP}/RESULTS.md"
K124 = "kb/K124-2026-12-24-wheel-ks-result.md"
K123 = "kb/K123-2026-12-24-wheel-wbf-result.md"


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
    base("ART:K124-2026-12-24-wheel-ks-result", "EvidenceArtifact",
         "raw evidence: K124 - wheel L1 champion warm-start + training-period wz feed + Kickstarting KL anchor, S4 gate FAIL, zero submissions",
         [ref(K124), ref(RESULTS)],
         {"path": K124, "sha256": sha(K124), "verification": "VERIFIED",
          "verification_note": "pre-registered (PREREG.md) single-arm wheel probe; official CLI simulate with isolated DUCKBENCH_HOME + DUCKBENCH_NO_UPLOAD=1; zero submissions; C4 pool unopened"}),
    base("EXP:wheel:ks-2026-12-24", "Experiment",
         "wheel L1: warm start from 5.08 champion (mv_d1c7ce1fb098) with training-period wz heading-hold feed in walk-stand host plus Kickstarting KL anchor (coef 1.0, decay over 2000 updates), S4 seeds 512-543 paired vs champion submission",
         [ref(f"{EXP}/PREREG.md"), ref(f"{EXP}/panel-base-S4-512-543.json"),
          ref(f"{EXP}/panel-cand-S4-512-543.json"), ref(f"{EXP}/mechanism-S4-cand-512-543.json"),
          ref("duck-rl/configs/wheel/wheel_ks.py"), ref("duck-rl/programs/wheel-run-wzfeed.json")],
         {"purpose": "test H-KS: whether adding a Kickstarting KL anchor (teacher = warm-start champion actor) to the W-B recipe (champion warm start + training-period wz feed) carries the training-period gain to fresh S4 and beats the champion",
          "design_kind": "pre_registered_single_arm_warm_start_feed_training_ks_anchor",
          "arms": ["warm start mv_d1c7ce1fb098 (r37_wheel_chain_champ), walk-stand host, feed wz clamp(1.5*wrap(launch_heading-heading), +-0.45), reward = baseline verbatim, KS_COEF=1.0 decaying linearly (0.1-quantized) to 0 over 2000 updates, 60 min, seed 1213"],
          "primary_endpoint": "S4 seeds 512-543 paired finish-time delta (cand - 5.08 champion submission mv_d1c7ce1fb098); gate mean <= -0.084 s and paired-t 95% CI upper < 0",
          "success_criteria": "gate PASS on S4 (then C4 pool 544-607); zero submission",
          "stop_criteria": "60 min budget, no top-up; C4 not opened if S4 fails",
          "result": "S4 cand 5.2062 s 30/32 vs champion 5.1562 s 31/32, delta +0.3737 s CI95 [-0.2449,+0.9924] FAIL (direction gate also FAIL); C4 not opened; mechanism steady theta 22.44 deg / rim 0.639 vs champion 22.97 deg / 0.644; ks_kl active updates 7-1901 (peak 0.324 at it 1826)"}),
    base("OBS:wheel:ks-s4-2026-12-24", "Observation",
         "L1 (champion warm start + training-period wz feed + KS KL anchor): S4 512-543 5.2062 s best-16/32, 30/32 finished; paired delta +0.3737 s CI95 [-0.2449,+0.9924] FAIL; mechanism theta 22.44 deg / rim 0.639",
         [ref(f"{EXP}/panel-cand-S4-512-543.json"), ref(f"{EXP}/panel-base-S4-512-543.json"),
          ref(f"{EXP}/mechanism-S4-cand-512-543.json"), ref(f"{EXP}/mechanism-S4-base-512-543.json")],
         {"statement": "wheel-ks1 (configs/wheel/wheel_ks.py + programs/wheel-run-wzfeed.json, WARM_MLP submissions/r37_wheel_chain_champ/policy.mlp.json = mv_d1c7ce1fb098, export pin mv_f1c90030a629 ckpt-31252480, 60.31 min, 46.78M steps, seed 1213, TS select-best 5.25 s, in-loop start 5.44 s -> best 5.25 s): official CLI simulate wheel on fresh S4 seeds 512-543 gives best-16-of-32 5.2062 s, 30/32 finished, worst 15.0. Paired vs 5.08 champion submission (mv_d1c7ce1fb098, wheel-run.json wz=0, same pool 5.1562 s, 31/32): mean delta +0.3737 s, sd 1.7155, 95% t-CI [-0.2449, +0.9924], 12 faster / 18 slower. Python-env mechanism replay (S4): cand finished 32, finish_mean 5.579, steady theta 22.44 deg (16.7-25.3), steady rim 0.639; champion finished 32, finish_mean 5.567, steady theta 22.97 deg (16.6-25.8), steady rim 0.644. ks_kl diagnostic: anchor active updates 7-1901 (0.1-quantized linear decay), it 100 = 0.045, it 1000 = 0.073, peak 0.324 at it 1826, zero thereafter.",
          "observed_at": NOW, "source_refs": [f"{EXP}/panel-cand-S4-512-543.json", f"{EXP}/mechanism-S4-cand-512-543.json"]}),
    base("HYP:wheel:ks-anchor-carries-feed-gain-2026-12-24", "Hypothesis",
         "Adding a Kickstarting KL anchor (teacher = 5.08 champion actor, coef 1.0 decaying over 2000 updates) to champion warm-start + training-period wz feed beats the champion on fresh S4 (delta <= -0.084 s, CI upper < 0)",
         [ref(f"{EXP}/PREREG.md")],
         {"statement": "K123 showed the W-B recipe without an anchor fails on fresh S3; a KL anchor to the champion teacher keeps the student close to the champion while it adapts to the wz feed, carrying the training-period gain to fresh S4 seeds 512-543.",
          "prediction": "S4 paired delta mean <= -0.084 s and CI upper < 0; mechanism steady theta / rim at or above champion",
          "falsifier": "S4 gate FAIL and/or mechanism steady theta below champion 23.4 deg threshold",
          "status": "FALSIFIED",
          "tested_by": "EXP:wheel:ks-2026-12-24"}),
    base("CLM:wheel:ks-anchor-not-supported-2026-12-24", "Claim",
         "Wheel L1 negative: champion warm-start + training-period wz feed + Kickstarting KL anchor not supported at 60 min (S4 +0.374 s CI upper +0.992, 30/32 finished; C4 unopened; zero submissions)",
         [ref(f"{EXP}/panel-cand-S4-512-543.json"), ref(f"{EXP}/mechanism-S4-cand-512-543.json"),
          ref(K124), ref(K123)],
         {"statement": "In a pre-registered 60-min single-arm probe layering a Kickstarting KL anchor (teacher = 5.08 champion actor, coef 1.0 decaying over 2000 updates) onto the K123 W-B recipe (champion warm start + training-period wz feed), the candidate did not beat the champion on fresh S4 seeds 512-543: 5.2062 s vs 5.1562 s, paired delta +0.3737 s CI95 [-0.2449,+0.9924], 12/32 faster; mechanism steady theta 22.44 deg / rim 0.639 vs champion 22.97 deg / 0.644 (neither above 23.4 deg). Gate FAIL -> C4 544-607 not opened, zero submissions. Anchor was live in training (ks_kl peak 0.324, updates 7-1901). Does not refute stronger/longer anchors, other decay windows, walk-stand posture-slot training, or raw-host flat-ground pre-training; single seed, wide CI.",
          "scope": "Wheel v2, S4 fresh seeds 512-543, official CLI simulate, 60 min, no submission",
          "evidence_level": "MEASURED",
          "limitations": "One run (seed 1213); mechanism replay is Python-env (step-1 capture method, env != TS); S4 pool now spent."}),
]

relations = [
    {"from": "ART:K124-2026-12-24-wheel-ks-result", "relation": "SUPPORTS", "to": "CLM:wheel:ks-anchor-not-supported-2026-12-24"},
    {"from": "ART:K124-2026-12-24-wheel-ks-result", "relation": "SUPPORTS", "to": "OBS:wheel:ks-s4-2026-12-24"},
    {"from": "OBS:wheel:ks-s4-2026-12-24", "relation": "SUPPORTS", "to": "CLM:wheel:ks-anchor-not-supported-2026-12-24"},
    {"from": "EXP:wheel:ks-2026-12-24", "relation": "TESTED_BY", "to": "HYP:wheel:ks-anchor-carries-feed-gain-2026-12-24"},
    {"from": "CLM:wheel:ks-anchor-not-supported-2026-12-24", "relation": "REFUTES", "to": "HYP:wheel:ks-anchor-carries-feed-gain-2026-12-24"},
    {"from": "CLM:wheel:ks-anchor-not-supported-2026-12-24", "relation": "EVALUATED_ON", "to": "TASK:duckbench:wheel:v2"},
    {"from": "CLM:wheel:ks-anchor-not-supported-2026-12-24", "relation": "DERIVES_FROM", "to": "ART:K123-2026-12-24-wheel-wbf-result"},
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
