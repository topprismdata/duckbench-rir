#!/usr/bin/env python3
"""Register K122 (2026-12-24): wheel W-RF two-arm negative (raw host + phase feed, stock init / sol@1 init).

Append-only, idempotent by id; relations deduped. Does not touch any already-registered entity bytes.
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
EXP = "experiments/wheel-raw-feed-2026-12-24"
RESULTS = f"{EXP}/RESULTS.md"
K122 = "kb/K122-2026-12-24-wheel-raw-feed-two-arms-negative.md"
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
    base("ART:K122-2026-12-24-wheel-raw-feed-two-arms-negative", "EvidenceArtifact",
         "raw evidence: K122 - wheel W-RF two-arm negative (raw host + phase feed; stock init / sol@1 init; zero submissions)",
         [ref(K122), ref(RESULTS)],
         {"path": K122, "sha256": sha(K122), "verification": "VERIFIED",
          "verification_note": "pre-registered (PREREG.md + PREREG-ADDENDUM-B.md) two-arm wheel probe; official CLI simulate with isolated DUCKBENCH_HOME + DUCKBENCH_NO_UPLOAD=1; zero submissions"}),
    base("EXP:wheel:raw-feed-2026-12-24", "Experiment",
         "wheel W-RF: raw-host + public phase feed new command space, two arms (A stock alpha_walking, B warm wheel-runner-sol@1), S2 seeds 320-351 paired vs 5.08 champion",
         [ref(f"{EXP}/PREREG.md"), ref(f"{EXP}/PREREG-ADDENDUM-B.md"),
          ref(f"{EXP}/panel-base-S2-320-351.json"), ref(f"{EXP}/panel-cand-A-S2-320-351.json"),
          ref(f"{EXP}/panel-cand-B-S2-320-351.json"), ref("duck-rl/configs/wheel/wheel_raw_feed.py"),
          ref("duck-rl/configs/wheel/wheel_raw_feed_sol.py"), ref("duck-rl/programs/wheel-raw-feed.json")],
         {"purpose": "test H-RF: whether a move trained in a new command space (raw host 13-slot block + public phase feed wz/body_0..4) raises the steady rim-angle basin above the walk-stand 5.08 champion (23.4 deg -> >=28 deg)",
          "design_kind": "pre_registered_two_arm_new_training",
          "arms": ["A: stock alpha_walking init, HOST raw + RAW_COMMAND run.vx=0.4 + feed, 60 min, seed 1210",
                   "B: WARM_MLP wheel-runner-sol@1 init, same raw host + feed, 60 min, seed 1211"],
          "primary_endpoint": "S2 seeds 320-351 paired finish-time delta (cand - 5.08 champion mv_d1c7ce1fb098); gate mean <= -0.084 s and paired-t 95% CI upper < 0",
          "success_criteria": "gate PASS on S2 (then C pool 352-415); zero submission",
          "stop_criteria": "60 min budget each arm, no top-up; C pool not opened if S2 fails",
          "result": "A S2 6.722 s 32/32 finished, delta +1.5456 s CI95 [+1.4491,+1.6422] FAIL; B S2 15.0 s 0/32 finished, delta +9.6687 s FAIL; C pool not opened"}),
    base("OBS:wheel:rf-arm-a-s2-2026-12-24", "Observation",
         "W-RF arm A (stock alpha_walking, raw+feed): S2 320-351 6.722 s best-16/32, 32/32 finished; steady theta 19.18 deg / rim 0.520 m/s (mechanism prediction 28 deg / 0.78 not met)",
         [ref(f"{EXP}/panel-cand-A-S2-320-351.json"), ref(f"{EXP}/mechanism-A-S2-320-351.json")],
         {"statement": "Arm A (wheel-rf1, configs/wheel/wheel_raw_feed.py, export pin mv_f856820c6071, 60.24 min, 43.14M steps, seed 1210, TS select-best ckpt-42254336 TS best-8/16 6.83 s): official CLI simulate wheel on fresh S2 seeds 320-351 gives best-16-of-32 6.722 s, 32/32 finished, worst 7.54. Paired vs 5.08 champion (mv_d1c7ce1fb098, same pool 5.107 s, 32/32): mean delta +1.5456 s, sd 0.2677, 95% t-CI [+1.4491,+1.6422], 0 faster / 32 slower. Python-env mechanism replay (S2): 30/32 finished (2 early falls counted 15 s), steady theta 19.18 deg (range 14.3-20.7), steady rim 0.520 m/s, vs champion reference 23.4 deg / 0.652 m/s.",
          "observed_at": NOW, "source_refs": [f"{EXP}/panel-cand-A-S2-320-351.json", f"{EXP}/mechanism-A-S2-320-351.json"]}),
    base("OBS:wheel:rf-arm-b-s2-2026-12-24", "Observation",
         "W-RF arm B (warm wheel-runner-sol@1, raw+feed): S2 320-351 15.0 s, 0/32 finished; sol@1 in raw host is OOD (0.34 s fall) though native walk-stand 6.62 s",
         [ref(f"{EXP}/panel-cand-B-S2-320-351.json"), ref(f"{EXP}/mechanism-B-S2-320-351.json")],
         {"statement": "Arm B (wheel-rf2, configs/wheel/wheel_raw_feed_sol.py, WARM_MLP wheel-runner-sol@1 = mv_6a60a772a618, export pin mv_e1324b241702, 60.25 min, 41.80M steps, seed 1211): TS 100-115 0/16 finished all run -> export picked ckpt-0253952; official CLI simulate wheel S2 320-351 gives 15.0 s best-16-of-32, 0/32 finished; paired delta +9.6687 s CI95 [+9.5532,+9.7843]. Diagnostic (non-preregistered): the same sol@1 weights in native walk-stand baseline config finish S2 seeds 320/321 in 6.62/6.54 s (steady theta 18.9-19.3 deg), but in the arm B raw-host env (feed stripped and feed kept) fall at 0.34/0.36 s; raw host changes obs masks (obs 55/56 differ by 1.1 at tick 0) and does not run WalkController yaw loop.",
          "observed_at": NOW, "source_refs": [f"{EXP}/panel-cand-B-S2-320-351.json", f"{EXP}/mechanism-B-S2-320-351.json"]}),
    base("HYP:wheel:raw-feed-new-command-space-2026-12-24", "Hypothesis",
         "A move trained in the raw-host + phase-feed new command space (from stock or a walk-stand wheel move) can raise the steady rim-angle basin (>=28 deg) and beat the 5.08 champion on S2",
         [ref(f"{EXP}/PREREG.md")],
         {"statement": "The 5.08 champion's bottleneck is the walk-stand command space + uphill-runner gait basin locking steady theta ~23 deg; a raw-host move trained with the public phase feed (wz heading hold + body_0..4 time phases) reaches steady theta >= 28 deg (rim >= 0.78 m/s) and S2 paired delta <= -0.084 s.",
          "prediction": "S2 paired delta mean <= -0.084 s and CI upper < 0; steady theta >= 28 deg; rim >= 0.78 m/s",
          "falsifier": "S2 gate FAIL and/or steady theta < 28 deg",
          "status": "FALSIFIED",
          "tested_by": "EXP:wheel:raw-feed-2026-12-24"}),
    base("CLM:wheel:raw-feed-new-command-space-not-supported-2026-12-24", "Claim",
         "Wheel W-RF two-arm negative: raw-host + phase-feed new command space not supported at 60 min (A +1.546 s, B 0/32 finished; both pre-registered gates FAIL; C pool unopened; zero submissions)",
         [ref(f"{EXP}/panel-cand-A-S2-320-351.json"), ref(f"{EXP}/panel-cand-B-S2-320-351.json"),
          ref(f"{EXP}/mechanism-A-S2-320-351.json"), ref(K122), ref(K102)],
         {"statement": "In a pre-registered 60-min-each two-arm probe of the K102-section-4 lever (new move trained in a different command space with feed), neither arm beat the 5.08 champion on fresh S2 seeds 320-351: arm A (stock alpha_walking, raw+feed) 6.722 s vs 5.107 s, paired delta +1.5456 s CI95 [+1.4491,+1.6422], 0/32 faster, mechanism steady theta 19.18 deg (prediction >=28 failed); arm B (warm wheel-runner-sol@1, same raw+feed) 0/32 finished (15.0 s), with the warm move OOD in raw host (0.34 s fall vs 6.62 s native walk-stand). Both gates FAIL -> C pool 352-415 not opened, zero submissions. Does not refute longer-budget raw-host retraining, flat-ground raw-host pre-training, or walk-stand-space posture-slot training; does not claim wz feed itself is harmful.",
          "scope": "Wheel v2, S2 fresh seeds 320-351, official CLI simulate, 60 min per arm, no submission",
          "evidence_level": "MEASURED",
          "limitations": "One run per arm (seed 1210/1211); mechanism replay is Python-env (step-1 capture method, ~small systematic offset vs TS); arm B warm start OOD means B effectively tests a near-zero start; S2 pool now spent."}),
]

relations = [
    {"from": "ART:K122-2026-12-24-wheel-raw-feed-two-arms-negative", "relation": "SUPPORTS", "to": "CLM:wheel:raw-feed-new-command-space-not-supported-2026-12-24"},
    {"from": "ART:K122-2026-12-24-wheel-raw-feed-two-arms-negative", "relation": "SUPPORTS", "to": "OBS:wheel:rf-arm-a-s2-2026-12-24"},
    {"from": "ART:K122-2026-12-24-wheel-raw-feed-two-arms-negative", "relation": "SUPPORTS", "to": "OBS:wheel:rf-arm-b-s2-2026-12-24"},
    {"from": "OBS:wheel:rf-arm-a-s2-2026-12-24", "relation": "SUPPORTS", "to": "CLM:wheel:raw-feed-new-command-space-not-supported-2026-12-24"},
    {"from": "OBS:wheel:rf-arm-b-s2-2026-12-24", "relation": "SUPPORTS", "to": "CLM:wheel:raw-feed-new-command-space-not-supported-2026-12-24"},
    {"from": "EXP:wheel:raw-feed-2026-12-24", "relation": "TESTED_BY", "to": "HYP:wheel:raw-feed-new-command-space-2026-12-24"},
    {"from": "CLM:wheel:raw-feed-new-command-space-not-supported-2026-12-24", "relation": "REFUTES", "to": "HYP:wheel:raw-feed-new-command-space-2026-12-24"},
    {"from": "CLM:wheel:raw-feed-new-command-space-not-supported-2026-12-24", "relation": "EVALUATED_ON", "to": "TASK:duckbench:wheel:v2"},
    {"from": "CLM:wheel:raw-feed-new-command-space-not-supported-2026-12-24", "relation": "DERIVES_FROM", "to": "ART:K102-2026-12-20-wheel-508-errata-and-wz-feed-probe"},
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
