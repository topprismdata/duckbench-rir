#!/usr/bin/env python3
"""Register the donor->donor assembly control (8-39) as an eligible Observation.

This is the STRUCTURALLY ALIGNED baseline the R7 candidate is compared against:
  candidate  drive(dg11r) -> finish(r7 new)
  control    drive(dg11r) -> finish(dg11r original weights)   <- this record
Both are two-instance assemblies over the same deploy program; they differ only in
the finish weights, so the paired gain isolates the training effect (prereg §5: do
NOT mix the single-node solo panel with a two-instance assembly baseline).

Measured 2026-12-14 (band 8-39, best-16 of 32, 32/32 finished): 2.2376 s.
data.value carries it so round_plan.baseline == source.value is enforced by decide.
"""
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
KB = ROOT / "kb" / "data"
EV = "duck-rl/kb/evidence/sprint-r7-donor-2026-12-13"
OBS = "OBS:sprint:r7-donor-donor-assembly-8-39"
NOW = "2026-12-14T00:40:00Z"
VALUE = 2.2376497067292096


def sha(rel):
    return hashlib.sha256((ROOT / rel).read_bytes()).hexdigest()


def ref(rel, note=None):
    r = {"kind": "REPOSITORY_FILE", "path": rel, "sha256": sha(rel), "verification": "VERIFIED"}
    if note:
        r["note"] = note
    return r


record = {
    "id": OBS,
    "type": "Observation",
    "schema_version": "0.2.0",
    "label": ("R7 structurally aligned baseline (band 8-39): drive(dg11r) -> finish(dg11r "
              "original weights), two-instance assembly = 2.2376 s (best-16 of 32, 32/32 finished)"),
    "recorded_at": NOW,
    "created_by": "agent",
    "origin": "CAMPAIGN",
    "source_refs": [
        ref(f"{EV}/panel_donor-donor_8-39.json"),
        ref(f"{EV}/panels_record.json"),
        ref("experiments/sprint-r7-donor-2026-12-13/prereg.md", "§5 forbids mixing a single-node panel with a two-instance baseline"),
    ],
    "data": {
        "observed_at": NOW,
        "task_ref": "TASK:duckbench:sprint:v6",
        "epistemic_status": "SUPPORTED",
        "value": VALUE,
        "unit": "s",
        "metric": "best_k_s",
        "statement": (
            "The structurally aligned control for the R7 finish arm: the SAME deploy program "
            "(drive -> finish @1.8 s -> recover) with the donor dg11r's own weights on BOTH "
            "nodes (drive=dg11r, finish=dg11r). On band 8-39 (32 seeds, isolated "
            "HOME/DUCKBENCH_HOME, on_site=no) it scores 2.2376 s (best 16 of 32; mean 2.2544, "
            "worst 2.2916; 32/32 finished). The candidate differs only in the finish weights, "
            "so the paired gain against this control isolates the training effect. This is NOT "
            "the single-node solo panel (2.236 s) — prereg §5 forbids mixing that with a "
            "two-instance assembly baseline."),
        "source_refs": [ref(f"{EV}/panel_donor-donor_8-39.json", "the control panel")],
    },
}

kpath = KB / "knowledge.jsonl"
rows = [json.loads(l) for l in kpath.read_text(encoding="utf-8").splitlines() if l.strip()]
by = {r["id"]: r for r in rows}
had = OBS in by
by[OBS] = record
order = [r["id"] for r in rows]
if not had:
    order.append(OBS)
kpath.write_text("\n".join(json.dumps(by[i], ensure_ascii=False) for i in order) + "\n",
                 encoding="utf-8")
print(f"{'replaced' if had else 'added'} {OBS} (value={VALUE})")
