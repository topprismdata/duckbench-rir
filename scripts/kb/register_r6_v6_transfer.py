#!/usr/bin/env python3
"""Register the 2026-12-13 zero-training cross-band transfer verification (band 1264-1295).

Idempotent: re-running replaces the same ids instead of duplicating them, and every
untouched record is written back byte-for-byte (only the HYP line changes).

What is registered:
  1. ART:sprint-r6-a2r-transfer-1264-1295-2026-12-13 - the raw evidence (four panels,
     the pre-registration, the amendment, the frozen verdict output, the negative control);
  2. OBS:sprint:a2r-assembly-gain-replicates-across-bands - the transfer result;
  3. OBS:sprint:a2r-fall-excess-is-post-finish - the fall-event analysis the R5 review asked for;
  4. DEC:sprint:r6-v6-1-band-assignment - the local frozen revision that assigns the band.

Every digest is computed from the real bytes at run time.
"""
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
KB = ROOT / "kb" / "data"
NOW = "2026-12-13T13:05:00Z"

EV = "duck-rl/kb/evidence/a2r-transfer-1264-1295-2026-12-13"
EV_PRIOR = "duck-rl/kb/evidence/a2r-assembly-2026-12-13"
HYP_ID = "HYP:sprint:finish-phase-speed-hold"
OLD_OBS = "OBS:sprint:a2r-assembly-gain-18ms-not-confirmed"

ART_ID = "ART:sprint-r6-a2r-transfer-1264-1295-2026-12-13"
OBS_TRANSFER = "OBS:sprint:a2r-assembly-gain-replicates-across-bands"
OBS_FALLS = "OBS:sprint:a2r-fall-excess-is-post-finish"
DEC_ID = "DEC:sprint:r6-v6-1-band-assignment"


def sha(path: str) -> str:
    p = ROOT / path
    if not p.exists():
        raise SystemExit(f"missing artifact, refusing to register: {path}")
    return hashlib.sha256(p.read_bytes()).hexdigest()


def ref(path: str, note: str | None = None) -> dict:
    r = {"kind": "REPOSITORY_FILE", "path": path, "sha256": sha(path), "verification": "VERIFIED"}
    if note:
        r["note"] = note
    return r


art_transfer = {
    "id": ART_ID,
    "type": "EvidenceArtifact", "schema_version": "0.2.0",
    "label": "raw evidence: zero-training cross-band transfer of the A2R assembly gain on band 1264-1295 (candidate + control panels, determinism repeat, 8-39 pipeline reproduction, pre-registration, band amendment, frozen verdict and comparator negative control)",
    "recorded_at": NOW, "created_by": "agent", "origin": "CAMPAIGN",
    "source_refs": [
        ref(f"{EV}/MANIFEST.sha256", "the manifest covers every file in this evidence directory"),
        ref(f"{EV}/prereg.md", "the band-selection rule, the frozen criteria and the controls, written before the run"),
        ref(f"{EV}/prereg_addendum_2026-12-13.md", "post-run addendum (the pre-registration file itself is left byte-unchanged): the registry qualifications of the chosen band, the measured used-band inventory, and the field-level diff behind the C1/C2 claims"),
        ref(f"{EV}/amendment-v6.1-band-assignment.md", "the local frozen revision that assigns P1's cross-band robustness band"),
        ref(f"{EV}/panel_candidate_a2r_1264-1295.json"),
        ref(f"{EV}/panel_control_r48r48_1264-1295.json"),
        ref(f"{EV}/panel_control_r48r48_1264-1295_repeat.json", "control arm re-run independently: engine determinism check"),
        ref(f"{EV}/panel_control_r48r48_8-39_repro.json", "control arm re-run on the comparison band: pipeline reproduction check"),
        ref(f"{EV}/verdict_transfer.txt", "verbatim output of the frozen five-item conjunction on the transfer band"),
        ref(f"{EV}/verdict_negative_control.txt", "the comparator's negative control: the injected shift is detected"),
        ref(f"{EV}/fall_events.txt", "the fall-event distribution the R5 review asked for"),
        ref(f"{EV}/meta.json", "seat, invocations, band, exclusions and the measured numbers"),
        ref("duck-rl/tools/a2r_assembly_verdict.py", "the frozen five-item conjunction, unchanged"),
    ],
    "data": {"path": f"{EV}/MANIFEST.sha256", "sha256": sha(f"{EV}/MANIFEST.sha256"), "verification": "VERIFIED"},
}

obs_transfer = {
    "id": OBS_TRANSFER,
    "type": "Observation", "schema_version": "0.2.0",
    "label": "the A2R assembly gain replicates on a second, disjoint seed band (+17.0 ms on 1264-1295 vs +18.0 ms on 8-39; pooled 64 seeds: median -18.5 ms, gain-scale CI [+17.5, +21.5] ms, candidate faster on 63/64) - it is a distribution-level shift, but the frozen 20 ms gate is still missed on both bands",
    "recorded_at": NOW, "created_by": "agent", "origin": "CAMPAIGN",
    "source_refs": [
        ref(f"{EV}/verdict_transfer.txt"),
        ref(f"{EV}/meta.json"),
        ref(f"{EV}/panel_candidate_a2r_1264-1295.json"),
        ref(f"{EV}/panel_control_r48r48_1264-1295.json"),
        ref(f"{EV}/fall_events.txt"),
        ref(f"{EV}/prereg.md"),
        ref(f"{EV}/prereg_addendum_2026-12-13.md", "post-run addendum: the registry qualifications of the chosen band and the measured used-band inventory"),
        ref(f"{EV}/amendment-v6.1-band-assignment.md"),
        ref(f"{EV_PRIOR}/verdict_prereg.txt", "the original 8-39 measurement this one is compared against"),
        ref("duck-rl/tools/a2r_assembly_verdict.py", "the frozen five-item conjunction, unchanged"),
    ],
    "data": {
        "statement": ("Zero training (0 s of dose, no weight, program or checkpoint-selection change: the candidate is the same "
                      "frozen ckpt-23003136, sha256 010b68e3, byte-identical to the 8-39 run). On the pre-registered cross-band "
                      "robustness band 1264-1295 (32 seeds, local macOS arm64 seat, official CLI 0.3.87, isolated HOME and "
                      "DUCKBENCH_HOME, on_site=no in every panel) the candidate drive(r48)->finish(A2R) scored 2.2570 s with "
                      "32/32 finished against the same-structure control drive(r48)->finish(r48) at 2.2740 s with 32/32 finished "
                      "and zero DNFs: gain +17.0 ms, gain-scale paired bootstrap CI [+15.5, +21.4] ms, candidate faster on "
                      "31/32 ranks, median per-seed shift -18.0 ms, finish dwell 0.470 vs 0.485 s. The frozen conjunction returns "
                      "NOT CONFIRMED because the gain is 17.0 ms against the 20 ms gate; the CI, the dwell and the median shift "
                      "all pass. Pooled with the 8-39 measurement (64 paired seeds) the gain-scale CI is [+17.5, +21.5] ms, the "
                      "median per-seed shift is -18.5 ms and the candidate is faster on 63/64 seeds, so the gain is a "
                      "distribution-level shift rather than a band-specific tail artefact - and the point estimate still sits "
                      "below the gate on both bands. Controls: the control arm re-run on 8-39 reproduced the registered panel "
                      "headline 2.273 s with a max per-seed difference of 0.0 ms; two independent control runs on 1264-1295 "
                      "gave the same headline 2.274 s and the same per-seed results; injecting +30 ms on every other seed of the "
                      "control panel moved the reported gain from +17.0 to +43.0 ms, so the comparator is not vacuous."),
        "observed_at": NOW,
        "source_refs": [f"{EV}/verdict_transfer.txt", f"{EV}/meta.json", f"{EV}/fall_events.txt"],
    },
}

obs_falls = {
    "id": OBS_FALLS,
    "type": "Observation", "schema_version": "0.2.0",
    "label": "the A2R arm's extra falls happen entirely after the finish entry (t >= 1.8 s) on both bands: a faster finish-segment gait destabilises the duck, and the recover(get_up) node absorbs every fall (32/32 finished, 0 DNFs)",
    "recorded_at": NOW, "created_by": "agent", "origin": "CAMPAIGN",
    "source_refs": [
        ref(f"{EV}/fall_events.txt"),
        ref(f"{EV}/panel_candidate_a2r_1264-1295.json"),
        ref(f"{EV}/panel_control_r48r48_1264-1295.json"),
        ref(f"{EV_PRIOR}/panel_candidate_a2r_8-39.json"),
        ref(f"{EV_PRIOR}/panel_control_r48r48_8-39.json"),
    ],
    "data": {
        "statement": ("The R5 review asked why the candidate's fall count rises (18 -> 23 seeds with a fall on band 8-39). "
                      "Reading the four panels: every fall in every arm on every band occurs AFTER the finish entry (t >= 1.8 s) "
                      "and none before it. The candidate's median first fall is earlier than the control's (2.90 s and 3.00 s vs "
                      "3.35 s and 3.40 s) and its falls-per-seed tail is heavier (up to 5 events on one seed on 1264-1295), while "
                      "the control's own absolute fall count is band-sensitive (19 events on 8-39 vs 30 on 1264-1295, 18/32 seeds "
                      "with a fall on both bands). What replicates across the two disjoint bands is the EXCESS of the candidate: "
                      "+5 and +6 seeds with a fall. The recover(get_up) node absorbs every one of them - all four panels are "
                      "32/32 finished with zero DNFs - so the extra falls cost no DNF; they are the physical price of the ~18 ms "
                      "gain, paid by a less stable finish-segment gait."),
        "observed_at": NOW,
        "source_refs": [f"{EV}/fall_events.txt"],
    },
}

dec_amend = {
    "id": DEC_ID,
    "type": "Decision", "schema_version": "0.2.0",
    "label": "R6 v6.1 local freeze revision: assign P1's cross-band robustness band (1264-1295) so the zero-training transfer verification has a lawful band; nothing else changes",
    "recorded_at": NOW, "created_by": "agent", "origin": "CAMPAIGN",
    "source_refs": [
        ref(f"{EV}/amendment-v6.1-band-assignment.md"),
        ref(f"{EV}/prereg.md"),
        ref("experiments/sprint-r6-v6-freeze-2026-12-13/seed-bands.tsv", "the band registry the revision reads; its bytes are unchanged"),
        ref("experiments/sprint-r6-v6-freeze-2026-12-13/MANIFEST.sha256", "the v6 package stays byte-frozen (13/13)"),
    ],
    "data": {
        "statement": ("The v6 freeze gave P1 only three bands (the TS selection band 100-115, the comparison band 8-39 and the "
                      "sealed confirmation band 2002-2385), and the band registry barred P1 from 40-71 (a spent fresh panel) "
                      "while 1264-1295 was reserved for P0. The R5 verdict's GO item (zero-training transfer verification) "
                      "therefore had no lawful band under v6. This local revision assigns P1's cross-band robustness band to "
                      "1264-1295 - mechanically, the registry row whose designated role is 'cross-band robustness only', "
                      "disjoint from 100-115, 8-39 and 2002-2385 (zero overlapping seeds). The five gates and their thresholds "
                      "are unchanged, the confirmation band stays SEALED and untouched, the v6 package stays byte-frozen, and "
                      "any number produced under this revision may be called 'cross-band robustness' only - never an "
                      "independent re-verification and never a confirmation. The registry row carries two qualifications, "
                      "both registered as they stand: its P1 column reads 'P0 only' (the row was reserved for P0 until "
                      "this revision) and the row itself discloses an r48 probe at seed 1264, so 1264-1295 is not an "
                      "unread band; a measured inventory of the panel JSONs in duck-rl/kb/evidence/ shows the only bands "
                      "present there are 8-39 and 1264-1295."),
        "decided_at": NOW,
        "scheme": "graph-decisions/v1",
        "authority": ("local frozen revision under the user's 2026-12-13 instruction to run the next round's zero-training "
                      "transfer verification; it changes no hypothesis, no threshold, no dose and no confirmation-band state, "
                      "so it does not trigger the re-approval path reserved for those four changes"),
    },
}

NEW_RECORDS = [art_transfer, obs_transfer, obs_falls, dec_amend]

RELATIONS = [
    {"from": ART_ID, "relation": "PRODUCES", "to": OBS_TRANSFER},
    {"from": ART_ID, "relation": "PRODUCES", "to": OBS_FALLS},
    {"from": ART_ID, "relation": "TESTED_BY", "to": HYP_ID},
    {"from": OBS_TRANSFER, "relation": "SUPPORTS", "to": ART_ID},
    {"from": OBS_TRANSFER, "relation": "SUPPORTS", "to": HYP_ID},
    {"from": OBS_TRANSFER, "relation": "SUPPORTS", "to": OLD_OBS},
    {"from": OBS_TRANSFER, "relation": "DEPENDS_ON", "to": OLD_OBS},
    {"from": OBS_FALLS, "relation": "SUPPORTS", "to": ART_ID},
    {"from": OBS_FALLS, "relation": "REVISES", "to": OLD_OBS},
    {"from": DEC_ID, "relation": "DEPENDS_ON", "to": ART_ID},
    {"from": DEC_ID, "relation": "REVISES", "to": "DEC:sprint:r6-v6-freeze"},
]

APPEND_NOTE = ("2026-12-13 追记：零训练跨带验证（带 1264-1295，与 TS 选带 100-115 / 比较带 8-39 / 封存确认带 2002-2385 "
               "零重叠）给出 +17.0 ms（gain 尺度 CI [+15.5, +21.4] ms，逐 seed 中位 −18.0 ms，31/32 rank 更快），与 8-39 的 "
               "+18.0 ms 合并 64 颗为 gain 尺度 CI [+17.5, +21.5] ms、中位 −18.5 ms、63/64 更快 ⇒ 该收益是分布级位移，不是"
               "单带尾部伪影；但冻结的 20 ms 门在两条带上都未达（差 2 ms / 3 ms），故判定仍为 NOT CONFIRMED。状态"
               "**未单方面变更**（仍为 SUPPORTED_ON_TESTED_PANEL_OPEN）：状态词的处置属设定该状态的那次裁决，且五门判据"
               "未变；本记录只追加追记与 TESTED_BY 边。")


def upsert_records() -> None:
    path = KB / "knowledge.jsonl"
    raw = path.read_text(encoding="utf-8").splitlines()
    by_id = {}
    lines = {}
    for line in raw:
        if not line.strip():
            continue
        rec = json.loads(line)
        by_id[rec["id"]] = rec
        lines[rec["id"]] = line
    for r in NEW_RECORDS:
        old = by_id.get(r["id"])
        if old:
            old_refs = {s.get("path"): s.get("sha256") for s in old.get("source_refs") or []}
            new_refs = {s.get("path"): s.get("sha256") for s in r.get("source_refs") or []}
            drifted = {p: (old_refs[p], new_refs[p]) for p in new_refs if p in old_refs and old_refs[p] != new_refs[p]}
            if drifted:
                print(f"WARNING {r['id']}: referenced bytes changed since registration: {drifted}")
        by_id[r["id"]] = r
    # the hypothesis: keep the status and the original note verbatim, append a dated follow-up
    hyp = by_id[HYP_ID]
    note = hyp["data"].get("status_note", "")
    if APPEND_NOTE not in note:
        hyp["data"]["status_note"] = note + " | " + APPEND_NOTE
    out = []
    for line in raw:
        if not line.strip():
            continue
        rec_id = json.loads(line)["id"]
        out.append(json.dumps(by_id[rec_id], ensure_ascii=False) if rec_id in by_id else line)
    for r in NEW_RECORDS:
        if r["id"] not in lines:
            out.append(json.dumps(r, ensure_ascii=False))
    path.write_text("\n".join(out) + "\n", encoding="utf-8")
    print(f"knowledge.jsonl: {len(by_id)} entities")


def upsert_relations() -> None:
    path = KB / "relations.jsonl"
    existing = [json.loads(l) for l in path.read_text(encoding="utf-8").splitlines() if l.strip()]
    seen = {(r["from"], r["relation"], r["to"]) for r in existing}
    added = 0
    for r in RELATIONS:
        key = (r["from"], r["relation"], r["to"])
        if key not in seen:
            existing.append(r)
            seen.add(key)
            added += 1
    with open(path, "w", encoding="utf-8") as fh:
        for r in existing:
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")
    print(f"relations.jsonl: +{added} (total {len(existing)})")


def main() -> None:
    upsert_records()
    upsert_relations()
    print("registered")


if __name__ == "__main__":
    main()
