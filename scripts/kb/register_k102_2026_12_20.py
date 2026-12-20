#!/usr/bin/env python3
"""Register K102 (2026-12-20): wheel 5.08 attribution errata + zero-training wz-feed single-variable probe.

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
EXP = "experiments/wheel-wz-feed-probe-2026-12-20"
RESULTS = f"{EXP}/RESULTS.md"
K102 = "kb/K102-2026-12-20-wheel-508-errata-and-wz-feed-probe.md"
K79 = "kb/K79-2026-12-17-wheel-r37-gpt-closeout-errata-and-fpool-decomposition.md"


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
    base("ART:K102-2026-12-20-wheel-508-errata-and-wz-feed-probe", "EvidenceArtifact",
         "raw evidence: K102 - wheel 5.08 attribution errata and zero-training wz-feed probe (2026-12-20)",
         [ref(K102), ref(RESULTS)],
         {"path": K102, "sha256": sha(K102), "verification": "VERIFIED",
          "verification_note": "append-only errata for stale 5.08 attribution; probe readings from official CLI simulate wheel"}),
    base("EXP:wheel:wz-feed-champ-2026-12-20", "Experiment",
         "wheel zero-training single-variable probe: quacker wz heading-hold feed grafted onto 5.08 champion move (mv_d1c7ce1fb098)",
         [ref(f"{EXP}/program-base.json"), ref(f"{EXP}/program-treatment.json"),
          ref(f"{EXP}/panel-base-8-39.json"), ref(f"{EXP}/panel-treatment-8-39.json")],
         {"purpose": "test whether the 0.45-0.55 s gap to quacker/shpq is recoverable by the wz heading-hold feed grafted onto the 5.08 move",
          "design_kind": "single_variable_zero_training_paired",
          "arms": ["base (champion 5.08 move, no feed)", "treatment (same move+program + quacker wz heading-hold feed)"],
          "primary_endpoint": "paired finish-time delta (treatment - base) on 8-39, 40-71, 0-7",
          "success_criteria": "treatment faster than base with paired CI excluding 0",
          "stop_criteria": "zero-training probe only; no training, no submission",
          "result": "treatment slower on all three panels; S 8-39 best-half 5.159->5.326; finished 31->27; hypothesis (graft) rejected"}),
    base("OBS:wheel:508-weights-rebuild-2026-12-20", "Observation",
         "5.08 standing attempt weights mv_d1c7ce1fb098 rebuild deterministically from current-tree ckpt-44007424.onnx via to_mlp.py",
         [ref("kb/K102-2026-12-20-wheel-508-errata-and-wz-feed-probe.md")],
         {"statement": "Standing board attempt lko98p6zbtvt (5.085 s, #3) uses mv_d1c7ce1fb098 = ckpt-44007424 (12-08 r37_wheel_chain_champ, minutes 81.85). Rebuilding current-tree ckpt-44007424.onnx (sha a09804e9...) with duck-rl/tools/to_mlp.py yields policy.mlp.bin sha256 d1c7ce1fb098345c4f78b4d3fbfdc1ba4242c7ccf3abda68d5921ef72714894a and policy.mlp.json e0fd3963..., byte-identical to the old champion copy. It is NOT ckpt-75005952 and NOT mv_77d03d9cbfbc (12-12 chain submission).",
          "observed_at": NOW, "source_refs": [K102, RESULTS]}),
    base("CLM:wheel:wz-feed-graft-rejected-2026-12-20", "Claim",
         "Grafting quacker's wz heading-hold feed onto the 5.08 champion move is rejected on three panels (zero training)",
         [ref(f"{EXP}/panel-base-8-39.json"), ref(f"{EXP}/panel-treatment-8-39.json"),
          ref(f"{EXP}/panel-base-40-71.json"), ref(f"{EXP}/panel-treatment-40-71.json"),
          ref(f"{EXP}/panel-base-0-7.json"), ref(f"{EXP}/panel-treatment-0-7.json"), ref(K102)],
         {"statement": "With the same w=5.08 champion move (mv_d1c7ce1fb098) and vx=0.19 program, adding quacker's wz heading-hold feed (set launch_heading=heading; feed wz=clamp(1.5*wrap(launch_heading-heading),-0.45,0.45)) made the policy slower on all panels: 0-7 5.155->5.505, 8-39 5.159->5.326, 40-71 5.130->5.268; finished 8-39 31->27, 40-71 32->27; S both-finished paired delta +0.245 s (CI [0.101,0.390]). Deterministic on rerun. Scope: graft onto a wz=0-trained move (walk-stand, OOD wz); does not test training a move with feed.",
          "scope": "Wheel v2, 5.08 champion move mv_d1c7ce1fb098, zero-training single-variable feed graft",
          "evidence_level": "MEASURED",
          "limitations": "The move was trained with wz=0 so the feed input is OOD; walk-stand library card shows wz!=0 falls 4/4 on flat floor; no feed-trained move was tested. 8-39 and 40-71 pools already spent (diagnostic only)."}),
    base("CLM:wheel:508-s839-diagnostic-2026-12-20", "Claim",
         "5.08 champion weights measured in S 8-39 for the first time (diagnostic): best-16 5.15875, 31/32 finished",
         [ref(f"{EXP}/panel-base-8-39.json"), ref("experiments/wheel-baseline-2026-12-16/g2/panel-wheel-r37c-S-20261216-040712-8ba68a.json"),
          ref("experiments/wheel-baseline-2026-12-16/g2-vs-r37/panel-r37chain-S-20261216-040732-2824cb.json"),
          ref("experiments/wheel-baseline-2026-12-16/g2/panel-bg_212-S-20261216-040715-e63a4f.json"), ref(K102)],
         {"statement": "Rebuilt 5.08 champion (mv_d1c7ce1fb098) on S 8-39: best-16-of-32 = 5.15875, 31/32 finished (seed 20 DNF, worst 15.00). Diagnostic comparisons (both-finished paired deltas): wheel-r37c 5.1375 -> -0.040 s CI [-0.123,0.043] (n=31); ckpt-75005952 panel 5.21125 -> +0.017 s CI [-0.048,0.082]; bg_212 5.28125 -> +0.130 s CI [0.034,0.225]. S pool is used research pool per K79 section 5: diagnostic only, not independent confirmation.",
          "scope": "Wheel v2, S 8-39 diagnostic panel of rebuilt 5.08 champion weights",
          "evidence_level": "MEASURED",
          "limitations": "Base had one DNF (seed 20); all-seed deltas are dominated by that single DNF (CIs span 0). S pool already spent; not an independent confirmation."}),
    base("OBS:wheel:508-attribution-errata-2026-12-20", "Observation",
         "Append-only errata: 5.08 board entry is r37_wheel_chain_champ (mv_d1c7ce1fb098 / ckpt-44007424), not ckpt-75005952 and not mv_77d03d9cbfbc",
         [ref(K102), ref(K79)],
         {"statement": "The earlier statements in RESULTS.md (12-16), K77, K78, K79 and the 12-17 consult packet that the standing 5.08 board entry is ckpt-75005952 or the 12-12 r37_wheel_chain submission (mv_77d03d9cbfbc) are superseded by K102: the standing entry is mv_d1c7ce1fb098 = ckpt-44007424 (r37_wheel_chain_champ, minutes 81.85, session r37_wheel_chain-20261208-103313). Panel metadata train.onnx in the three panel submission.json copies is stale boilerplate; the evaluated weights are given by each policy.mlp.bin pin. No registered file bytes were modified; errata is append-only.",
          "observed_at": NOW, "source_refs": [K102]}),
]

relations = [
    {"from": "ART:K102-2026-12-20-wheel-508-errata-and-wz-feed-probe", "relation": "SUPPORTS", "to": "OBS:wheel:508-attribution-errata-2026-12-20"},
    {"from": "ART:K102-2026-12-20-wheel-508-errata-and-wz-feed-probe", "relation": "SUPPORTS", "to": "CLM:wheel:wz-feed-graft-rejected-2026-12-20"},
    {"from": "ART:K102-2026-12-20-wheel-508-errata-and-wz-feed-probe", "relation": "SUPPORTS", "to": "CLM:wheel:508-s839-diagnostic-2026-12-20"},
    {"from": "ART:K102-2026-12-20-wheel-508-errata-and-wz-feed-probe", "relation": "REVISES", "to": "ART:wheel-RESULTS-2026-12-16"},
    {"from": "ART:K102-2026-12-20-wheel-508-errata-and-wz-feed-probe", "relation": "REVISES", "to": "ART:K77-2026-12-16-campaign-results"},
    {"from": "ART:K102-2026-12-20-wheel-508-errata-and-wz-feed-probe", "relation": "REVISES", "to": "ART:K78-2026-12-17-rounds-gpt-closeout-errata"},
    {"from": "ART:K102-2026-12-20-wheel-508-errata-and-wz-feed-probe", "relation": "REVISES", "to": "ART:K79-2026-12-17-wheel-r37-closeout"},
    {"from": "ART:K102-2026-12-20-wheel-508-errata-and-wz-feed-probe", "relation": "REVISES", "to": "ART:campaign1216-consult-packet-v1-2026-12-17"},
    {"from": "OBS:wheel:508-attribution-errata-2026-12-20", "relation": "REVISES", "to": "CLM:wheel:local-gate-vs-hidden-gap-2026-12-16"},
    {"from": "OBS:wheel:508-attribution-errata-2026-12-20", "relation": "REVISES", "to": "OBS:wheel:r37c-local-gate-pass-not-on-board-2026-12-16"},
    {"from": "OBS:wheel:508-attribution-errata-2026-12-20", "relation": "REVISES", "to": "OBS:wheel:r37:gpt-disposition"},
    {"from": "EXP:wheel:wz-feed-champ-2026-12-20", "relation": "TESTED_BY", "to": "HYP:wheel:phase-aware-structure-2026-12-20"},
    {"from": "CLM:wheel:wz-feed-graft-rejected-2026-12-20", "relation": "REFUTES", "to": "HYP:wheel:phase-aware-structure-2026-12-20"},
    {"from": "CLM:wheel:508-s839-diagnostic-2026-12-20", "relation": "EVALUATED_ON", "to": "TASK:duckbench:wheel:v2"},
    {"from": "OBS:wheel:508-weights-rebuild-2026-12-20", "relation": "SUPPORTS", "to": "CLM:wheel:508-s839-diagnostic-2026-12-20"},
    {"from": "CLM:wheel:508-s839-diagnostic-2026-12-20", "relation": "DERIVES_FROM", "to": "ART:K79-2026-12-17-wheel-r37-closeout"},
]

# Hypothesis: declared then refuted by the same registration (explicitly a pre-registered probe hypothesis)
entities.append(base("HYP:wheel:phase-aware-structure-2026-12-20", "Hypothesis",
    "Grafting quacker's wz heading-hold feed onto the standing 5.08 wheel move improves finish time (single-variable zero-training probe)",
    [ref(f"{EXP}/program-treatment.json")],
    {"statement": "With the standing 5.08 wheel move (mv_d1c7ce1fb098) and the same vx=0.19 program, adding quacker's wz heading-hold feed on the run node improves the best-half finish time on the 8-39 panel.",
     "prediction": "treatment best-half finish time < base on 8-39 with paired CI excluding 0",
     "falsifier": "treatment not faster / paired CI includes 0 or worsens",
     "status": "FALSIFIED",
     "tested_by": "EXP:wheel:wz-feed-champ-2026-12-20"}))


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
    # keep every existing line verbatim; dedupe only the incoming set against existing keys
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
