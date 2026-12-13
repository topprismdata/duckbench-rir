#!/usr/bin/env python3
"""Register the R7 Phase A donor screen and bind its sprint-namespace evidence.

Two writes, both idempotent (re-running replaces the same ids, leaves everything
else byte-for-byte):

  1. OBS:sprint:r7-donor-dg11r-exploit-explore — the zero-training band-8-39 screen
     (dg11r EXPLOIT+EXPLORE vs the aligned r48solo; a3drv and dg10 HOLD). recorded_at
     is the real measurement time (dual_entry_verdict.txt mtime), before the freeze.
  2. task_ref=TASK:duckbench:sprint:v6 on every sprint-namespace record that today is
     bound only by id-affinity (no task_ref, no SCP scope). Without this the brief
     raises route_binding_unverified and NO sprint RUN decision can freeze — a
     pre-existing KB condition, independent of R7. The bind is pure-additive: no such
     record carries a conflicting task_ref (checked in main), so no verdict moves.

Every digest is computed from the real bytes at run time.
"""
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
KB = ROOT / "kb" / "data"
sys.path.insert(0, str(ROOT / "scripts" / "kb"))
import brief  # noqa: E402
import decide  # noqa: E402

TASK = "TASK:duckbench:sprint:v6"
EV = "duck-rl/kb/evidence/sprint-r7-donor-2026-12-13"
OBS = "OBS:sprint:r7-donor-dg11r-exploit-explore"
NOW = "2026-12-13T14:31:48Z"  # dual_entry_verdict.txt mtime (22:31:48 +0800), before freeze

DATA_FILES = ("knowledge", "domain", "assets", "evaluations", "experiments", "learning")


def sha(rel):
    p = ROOT / rel
    if not p.exists():
        raise SystemExit(f"missing artifact, refusing to register: {rel}")
    return hashlib.sha256(p.read_bytes()).hexdigest()


def ref(rel, note=None):
    r = {"kind": "REPOSITORY_FILE", "path": rel, "sha256": sha(rel), "verification": "VERIFIED"}
    if note:
        r["note"] = note
    return r


OBS_RECORD = {
    "id": OBS,
    "type": "Observation",
    "schema_version": "0.2.0",
    "label": ("R7 Phase A zero-training screen (band 8-39): dg11r beats its structurally "
              "aligned r48solo opponent by a paired total-time median of -37.4 ms, fastest "
              "segment (3.2 m->line) -21.3 ms, 32/32 finished; a3drv and dg10 HOLD"),
    "recorded_at": NOW,
    "created_by": "agent",
    "origin": "CAMPAIGN",
    "source_refs": [
        ref(f"{EV}/dual_entry_verdict.txt"),
        ref(f"{EV}/panels_record.json"),
        ref(f"{EV}/panel_dg11r_8-39.json"),
        ref(f"{EV}/panel_r48solo_8-39.json"),
        ref(f"{EV}/segments.tsv"),
        ref(f"{EV}/MANIFEST.sha256", "covers every file in this evidence directory"),
        ref("experiments/sprint-r7-donor-2026-12-13/prereg.md", "criteria frozen before measurement"),
        ref("duck-rl/tools/a2r_assembly_verdict.py", "the frozen five-item conjunction, unchanged"),
    ],
    "data": {
        "observed_at": NOW,
        "task_ref": TASK,
        "epistemic_status": "SUPPORTED",
        "statement": (
            "Zero training. On the pre-registered measurement band 8-39 (32 seeds, isolated "
            "HOME/DUCKBENCH_HOME, on_site=no) each donor arm ran with its own submission.json and "
            "program.json. Against the structurally aligned single-`run` baseline r48solo (CLI "
            "headline 2.270 s), dg11r scored 2.236 s: paired total-time median -37.4 ms "
            "(95% CI [-41.2, -31.6]), fastest segment 3.2 m->line median -21.3 ms (CI [-25.9, "
            "-15.1]), 32/32 finished, 0 DNF. Per prereg §4 that is EXPLOIT+EXPLORE. a3drv (vs the "
            "registered two-instance control 2.273) and dg10 (vs r48solo) are HOLD. Non-confirmatory: "
            "this round does not touch band 2002-2385 and makes no confirmation claim."),
        # Observation requires a data.source_refs block; these mirror the verified
        # top-level refs (dict provenance, not bare strings).
        "source_refs": [
            ref(f"{EV}/dual_entry_verdict.txt", "the frozen dual-entry verdict"),
            ref(f"{EV}/panels_record.json", "the four panels' run ids and results"),
            ref(f"{EV}/segments.tsv", "per-seed segment times"),
        ],
    },
}


def _load(fn):
    p = KB / f"{fn}.jsonl"
    return [json.loads(l) for l in p.read_text(encoding="utf-8").splitlines() if l.strip()]


def _dump(fn, rows):
    p = KB / f"{fn}.jsonl"
    p.write_text("\n".join(json.dumps(r, ensure_ascii=False) for r in rows) + "\n", encoding="utf-8")


def compute_affinity():
    """the sprint-namespace records that bind only by id-affinity today."""
    snap = decide._read_snapshot(ROOT)
    task, scope_ids, ck, _ = brief._resolve_task(snap, TASK)
    _bound, affinity = brief._seed_entities(snap, task["id"], scope_ids, ck)
    return affinity


def main():
    affinity = compute_affinity()
    snap = decide._read_snapshot(ROOT)
    # Never rebind Decision records: a legacy Decision's content digest is frozen in
    # kb/decision-policy/legacy.json (editing it fails validate.py), and a post-launch
    # Decision must keep its scheme-marked content. The brief no longer counts a
    # namespace-bound Decision as an unverified route binding, so leaving them unbound
    # is correct, not a hole.
    dec_ids = {e for e in affinity if snap["entities"][e].get("type") == "Decision"}
    affinity = affinity - dec_ids
    conflicts = [e for e in affinity
                 if (snap["entities"][e].get("data") or {}).get("task_ref") not in (None, TASK)]
    if conflicts:
        raise SystemExit(f"refusing: {len(conflicts)} sprint-namespace records carry a "
                         f"conflicting task_ref: {conflicts[:10]}")

    # 1. register the R7 observation (replace same id in place)
    krows = _load("knowledge")
    idx = {r["id"]: i for i, r in enumerate(krows)}
    if OBS in idx:
        krows[idx[OBS]] = OBS_RECORD
        print(f"replaced {OBS}")
    else:
        krows.append(OBS_RECORD)
        print(f"added {OBS}")
    _dump("knowledge", krows)

    # 2. bind the affinity set to the task (pure additive)
    bound_n = 0
    for fn in DATA_FILES:
        rows = _load(fn)
        touched = 0
        for r in rows:
            if r["id"] in affinity and r.get("type") != "Decision":
                d = r.get("data")
                if not isinstance(d, dict):
                    d = r["data"] = {}
                if d.get("task_ref") != TASK:
                    d["task_ref"] = TASK
                    touched += 1
        if touched:
            _dump(fn, rows)
            bound_n += touched
            print(f"{fn}.jsonl: bound {touched}")
    print(f"bound {bound_n} records to {TASK} (affinity set size {len(affinity)})")


if __name__ == "__main__":
    main()
