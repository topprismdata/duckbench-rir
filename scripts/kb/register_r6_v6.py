#!/usr/bin/env python3
"""Register the 2026-12-13 R6 v6 closeout into the knowledge registry.

Three jobs, all idempotent (re-running replaces the same ids instead of duplicating them):

  1. upsert the new artifacts/observations/decision produced by the R6 v6 round
     (assembly measurement, P1 run facts, the authorisation gap, the v6 freeze package,
     the R5 closeout packet);
  2. re-anchor the seven records that cite duck-rl/configs/sprint/dg1_a2r_hinge.py:
     the file now holds 80093763 (docstring-only change), while the bytes that actually
     ran the arm (47b89521) survive in the run snapshot - both are registered, neither
     is silently dropped;
  3. add the relations that carry the new knowledge.

Every digest is computed from the real bytes at run time, never copied from a record.
"""
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
KB = ROOT / "kb" / "data"
NOW = "2026-12-13T09:20:00Z"

CFG = "duck-rl/configs/sprint/dg1_a2r_hinge.py"
SNAP = "duck-rl/home/runs/r6_a2r/config.py"
EV = "duck-rl/kb/evidence/a2r-assembly-2026-12-13"
V6 = "experiments/sprint-r6-v6-freeze-2026-12-13"
PKT = "duck-rl/docs/sprint-r5-closeout-gpt-consult-packet-v1-2026-12-12.md"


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


CFG_NOTE = ("re-anchored 2026-12-13 for R6 v6: the file now holds 80093763 (docstring-only change from the "
            "47b89521 bytes that ran the arm; behaviour provably unchanged per "
            "experiments/sprint-r6-v6-freeze-2026-12-13/behavior-parity.txt). The bytes that actually ran the "
            "arm are registered separately as the run snapshot.")
SNAP_NOTE = ("the config bytes that r6_a2r actually ran with (sha256 47b89521, also recorded as "
             "lineage.recipe in the run's stats.json and submission.json); the worktree copy was later reverted "
             "at file level, so this snapshot is the only place those bytes still exist.")

# ---------------------------------------------------------------- new records

art_assembly = {
    "id": "ART:sprint-r6-a2r-assembly-2026-12-13",
    "type": "EvidenceArtifact", "schema_version": "0.2.0",
    "label": "raw evidence: A2R assembly measurement on the comparison band 8-39 (candidate + control panels, verdict output)",
    "recorded_at": NOW, "created_by": "agent", "origin": "CAMPAIGN",
    "source_refs": [
        ref(f"{EV}/MANIFEST.sha256", "the manifest covers every file in this evidence directory"),
        ref(f"{EV}/panel_candidate_a2r_8-39.json"),
        ref(f"{EV}/panel_control_r48r48_8-39.json"),
        ref(f"{EV}/strategy_candidate_export.json"),
        ref(f"{EV}/strategy_control_r48r48.json"),
        ref(f"{EV}/program_a2r_deploy.json"),
        ref(f"{EV}/verdict_prereg.txt", "verbatim output of the frozen five-item conjunction"),
        ref(f"{EV}/meta.json", "seat, invocations, band and the measured numbers"),
        ref(f"{EV}/aux_panel_candidate_launchvariant_8-39.json", "auxiliary only: a 4-node launch-phase program variant that mass-DNFs; NOT the pre-registered structure and NOT used for the verdict"),
        ref(f"{EV}/aux_panel_control_launchvariant_8-39.json"),
    ],
    "data": {"path": f"{EV}/MANIFEST.sha256", "sha256": sha(f"{EV}/MANIFEST.sha256"), "verification": "VERIFIED"},
}

art_run = {
    "id": "ART:sprint-r6-a2r-run-2026-12-12",
    "type": "EvidenceArtifact", "schema_version": "0.2.0",
    "label": "raw evidence: the r6_a2r training run artifacts (dose, MLX state, export selection, config snapshot)",
    "recorded_at": NOW, "created_by": "agent", "origin": "CAMPAIGN",
    "source_refs": [
        ref("duck-rl/home/runs/r6_a2r/status.json"),
        ref("duck-rl/home/runs/r6_a2r/summary.json"),
        ref("duck-rl/home/runs/r6_a2r/train.log"),
        ref(SNAP, SNAP_NOTE),
        ref("duck-rl/home/runs/r6_a2r/ts_eval/ckpt-23003136/policy.mlp.json",
            "the pre-registered best-by-TS checkpoint on band 100-115; the exported finish weights are byte-identical to it"),
        ref("duck-rl/submissions/r6_a2r/policy.mlp.json"),
    ],
    "data": {"path": "duck-rl/home/runs/r6_a2r/status.json", "sha256": sha("duck-rl/home/runs/r6_a2r/status.json"),
             "verification": "VERIFIED"},
}

art_v6 = {
    "id": "ART:sprint-r6-v6-freeze-2026-12-13",
    "type": "EvidenceArtifact", "schema_version": "0.2.0",
    "label": "raw evidence: the R6 v6 local freeze package (plan v6, decision, ten members, hash chain)",
    "recorded_at": NOW, "created_by": "agent", "origin": "CAMPAIGN",
    "source_refs": [
        ref(f"{V6}/MANIFEST.sha256", "covers the thirteen package members and does not include itself"),
        ref(f"{V6}/plan.md"), ref(f"{V6}/decision.json"), ref(f"{V6}/behavior-parity.txt"),
        ref(f"{V6}/inputs.sha256"), ref(f"{V6}/dg1_a2r_hinge.py"),
        ref(f"{V6}/dg1_a2r_hinge.launch-snapshot-47b89521.py",
            "the v5 config bytes (47b89521) that actually ran r6_a2r, frozen into the package because duck-rl/home/ is gitignored"),
        ref(f"{V6}/program_sprint-a2-deploy.json", "the deploy program bytes (d50512c6), the digest P0 pinned"),
        ref(f"{V6}/program_sprint-a2-cloneC.json", "the cloneC program bytes (d3f09e81), the digest P0 pinned"),
    ],
    "data": {"path": f"{V6}/MANIFEST.sha256", "sha256": sha(f"{V6}/MANIFEST.sha256"), "verification": "VERIFIED"},
}

art_pkt = {
    "id": "ART:sprint-r5-closeout-packet-2026-12-13",
    "type": "EvidenceArtifact", "schema_version": "0.2.0",
    "label": "raw evidence: the R5 round-closeout consultation packet (filled with this round's readings)",
    "recorded_at": NOW, "created_by": "agent", "origin": "CAMPAIGN",
    "source_refs": [ref(PKT)],
    "data": {"path": PKT, "sha256": sha(PKT), "verification": "VERIFIED"},
}

obs_assembly = {
    "id": "OBS:sprint:a2r-assembly-gain-18ms-not-confirmed",
    "type": "Observation", "schema_version": "0.2.0",
    "label": "A2R assembly beats the same-structure r48/r48 control by +18.0 ms on band 8-39 - a real distribution-wide gain that misses the pre-registered 20 ms gate (NOT CONFIRMED)",
    "recorded_at": NOW, "created_by": "agent", "origin": "CAMPAIGN",
    "source_refs": [
        ref(f"{EV}/verdict_prereg.txt"),
        ref(f"{EV}/meta.json"),
        ref(f"{EV}/panel_candidate_a2r_8-39.json"),
        ref(f"{EV}/panel_control_r48r48_8-39.json"),
        ref("duck-rl/tools/a2r_assembly_verdict.py", "the frozen five-item conjunction, unchanged"),
    ],
    "data": {
        "statement": ("On the comparison band 8-39 (32 seeds, local macOS arm64 seat, official CLI 0.3.87, isolated HOME and "
                      "DUCKBENCH_HOME, on_site=no) the candidate drive(r48)->finish(A2R, ckpt-23003136) scored 2.2550 s with "
                      "32/32 finished against the same-structure control drive(r48)->finish(r48) at 2.2730 s with 32/32 "
                      "finished: gain +18.0 ms, gain-scale paired bootstrap CI [+17.7, +23.3] ms, candidate faster on 32/32 "
                      "ranks, median per-seed shift -19.5 ms, finish dwell 0.470 vs 0.490 s. The frozen conjunction returns "
                      "NOT CONFIRMED because the gain is 18.0 ms against a 20 ms gate; the other three criteria pass, so this "
                      "is a near miss, not an empty result. The control reproduces the historical falsifier anchor "
                      "(r48/r48 @8-39 = 2.274 s on dell58) to 2.2730 s on this seat."),
        "observed_at": NOW,
        "source_refs": [f"{EV}/verdict_prereg.txt", f"{EV}/meta.json"],
    },
}

obs_closeout = {
    "id": "OBS:sprint:a2r-p1-closeout-dose-and-selection",
    "type": "Observation", "schema_version": "0.2.0",
    "label": "r6_a2r closed at full dose on the pre-registered selection rule (train_s 1801.6 s, MLX failures 0, export = the TS-band best checkpoint)",
    "recorded_at": NOW, "created_by": "agent", "origin": "CAMPAIGN",
    "source_refs": [
        ref("duck-rl/home/runs/r6_a2r/summary.json"),
        ref("duck-rl/home/runs/r6_a2r/train.log"),
        ref("duck-rl/home/runs/r6_a2r/ts_eval/ckpt-23003136/policy.mlp.json"),
        ref("duck-rl/submissions/r6_a2r/policy.mlp.json"),
    ],
    "data": {
        "statement": ("The r6_a2r run (session r6_a2r-20261212-154246, pid 85235, 2026-12-12T07:42:46Z -> 08:13:06Z, exit 0) "
                      "trained with train_s = 1801.6 s (gate 1740-1920), learner MLX with zero failures "
                      "(summary.mlx_fallback = null), stopped_by = minutes. The in-loop TS evaluation ran on the pre-registered "
                      "band 100-115 with select='best' and no --ts-select last in the launch argv (G09 honoured); the exported "
                      "finish weights are byte-identical to ts_eval/ckpt-23003136 (sha256 010b68e3), i.e. the baseline's "
                      "mechanical best-by-TS selection, with no selection on a measurement band."),
        "observed_at": NOW,
        "source_refs": ["duck-rl/home/runs/r6_a2r/summary.json", "duck-rl/home/runs/r6_a2r/train.log"],
    },
}

obs_gap = {
    "id": "OBS:sprint:r6-p1-authorisation-gap",
    "type": "Observation", "schema_version": "0.2.0",
    "label": "governance gap: the r6_a2r training launch has no archived authorisation in-repo (the permit system post-dates the launch)",
    "recorded_at": NOW, "created_by": "agent", "origin": "CAMPAIGN",
    "source_refs": [
        ref("experiments/sprint-r6-p1-admission-2026-12-12/ADMISSION.md"),
        ref("duck-rl/home/runs/r6_a2r/status.json"),
        ref(f"{V6}/decision.json", "the v6 decision registers this gap as GOV-1"),
    ],
    "data": {
        "statement": ("r6_a2r started 2026-12-12 15:42:46 local with no archived authorisation: the admission record of 15:20 "
                      "said P1 training must not start, the v5 decision of 16:05 recorded training_started=false, and the in-repo "
                      "permit system (train_gate.py) was created on 2026-12-13, after the launch. The run's technical validity is "
                      "unaffected (dose, MLX failures, export and selection all verified), but the process-compliance gap is "
                      "registered rather than smoothed over. The run is not repeated: repeating it would consume budget without "
                      "removing the authorisation gap and without adding information."),
        "observed_at": NOW,
        "source_refs": ["experiments/sprint-r6-p1-admission-2026-12-12/ADMISSION.md", "duck-rl/home/runs/r6_a2r/status.json"],
    },
}

dec_v6 = {
    "id": "DEC:sprint:r6-v6-freeze",
    "type": "Decision", "schema_version": "0.2.0",
    "label": "R6 v6 local freeze: complete the package, register both config byte states, close P1 with the measured verdict, restate G05/G06 against the machine that trained",
    "recorded_at": NOW, "created_by": "agent", "origin": "CAMPAIGN",
    "source_refs": [ref(f"{V6}/decision.json"), ref(f"{V6}/plan.md"), ref(f"{V6}/MANIFEST.sha256")],
    "data": {
        "statement": ("The v5 freeze package was incomplete (five of ten declared members) and its config byte record could not be "
                      "re-verified in-repo. v6 rebuilds the package with the real member set, registers the config bytes in two "
                      "places (in-repo 80093763 plus the run snapshot 47b89521 that actually ran the arm), records G09 as in force, "
                      "closes P1 with the measured assembly verdict (NOT CONFIRMED, +18.0 ms), and restates G05/G06 against the "
                      "local Mac that actually trained. The confirmation band 2002-2385 stays SEALED; P2 and any submission stay "
                      "unauthorized."),
        "decided_at": NOW,
        "scheme": "graph-decisions/v1",
        "authority": "local freeze under the user's 2026-12-12 instruction to freeze locally and skip GPT review of the plan; the R5 round-closeout review with GPT remains required by kb/SOP-round-close-gpt-2026-12-12.md and is in flight",
    },
}

# ------------------------------------------------- re-anchor the config references

def reanchor_config_refs(records: list[dict]) -> list[dict]:
    cfg_sha = sha(CFG)
    snap_sha = sha(SNAP)
    touched = []
    for r in records:
        refs = r.get("source_refs") or []
        hit = False
        for s in refs:
            if s.get("path") == CFG:
                hit = True
                s["sha256"] = cfg_sha
                s["verification"] = "VERIFIED"
                s["note"] = CFG_NOTE
        if hit:
            if not any(s.get("path") == SNAP for s in refs):
                refs.append({"kind": "REPOSITORY_FILE", "path": SNAP, "sha256": snap_sha,
                             "verification": "VERIFIED", "note": SNAP_NOTE})
                r["source_refs"] = refs
            touched.append(r["id"])
    return touched


def upsert(path: Path, records: list[dict]) -> None:
    existing = [json.loads(l) for l in path.read_text().splitlines() if l.strip()] if path.exists() else []
    by_id = {r["id"]: r for r in existing}
    for r in records:
        old = by_id.get(r["id"])
        if old:
            old_refs = {s.get("path"): s.get("sha256") for s in old.get("source_refs") or []}
            new_refs = {s.get("path"): s.get("sha256") for s in r.get("source_refs") or []}
            drifted = {p: (old_refs[p], new_refs[p]) for p in new_refs if p in old_refs and old_refs[p] != new_refs[p]}
            if drifted:
                print(f"WARNING {r['id']}: referenced bytes changed since registration: {drifted}")
        by_id[r["id"]] = r
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        for r in by_id.values():
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")
    print(f"{path.name}: {len(existing)} -> {len(by_id)} records")


def upsert_relations(records: list[dict]) -> None:
    path = KB / "relations.jsonl"
    existing = [json.loads(l) for l in path.read_text().splitlines() if l.strip()] if path.exists() else []
    seen = {(r["from"], r["relation"], r["to"]) for r in existing}
    added = 0
    for r in records:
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
    kp = KB / "knowledge.jsonl"
    records = [json.loads(l) for l in kp.read_text().splitlines() if l.strip()]
    touched = reanchor_config_refs(records)
    print("config references re-anchored in:", touched)
    upsert(kp, records)
    upsert(kp, [art_assembly, art_run, art_v6, art_pkt, obs_assembly, obs_closeout, obs_gap, dec_v6])
    upsert_relations([
        {"from": "OBS:sprint:a2r-assembly-gain-18ms-not-confirmed", "relation": "SUPPORTS", "to": "ART:sprint-r6-a2r-assembly-2026-12-13"},
        {"from": "OBS:sprint:a2r-assembly-gain-18ms-not-confirmed", "relation": "REVISES", "to": "EXP:sprint:dg1-a2r-finish-handoff"},
        {"from": "OBS:sprint:a2r-p1-closeout-dose-and-selection", "relation": "SUPPORTS", "to": "ART:sprint-r6-a2r-run-2026-12-12"},
        {"from": "OBS:sprint:r6-p1-authorisation-gap", "relation": "REVISES", "to": "EXP:sprint:dg1-a2r-finish-handoff"},
        {"from": "ART:sprint-r6-a2r-run-2026-12-12", "relation": "SUPPORTS", "to": "EXP:sprint:dg1-a2r-finish-handoff"},
        {"from": "ART:sprint-r5-closeout-packet-2026-12-13", "relation": "SUPPORTS", "to": "EXP:sprint:dg1-a2r-finish-handoff"},
        {"from": "DEC:sprint:r6-v6-freeze", "relation": "DEPENDS_ON", "to": "ART:sprint-r6-a2r-assembly-2026-12-13"},
        {"from": "DEC:sprint:r6-v6-freeze", "relation": "DEPENDS_ON", "to": "ART:sprint-r6-v6-freeze-2026-12-13"},
        {"from": "DEC:sprint:r6-v6-freeze", "relation": "DEPENDS_ON", "to": "ART:sprint-r6-a2r-run-2026-12-12"},
    ])
    print("registered")


if __name__ == "__main__":
    main()
