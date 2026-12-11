"""G0 Task 5: registration integrity.

Asserts the new G0 files are declared exactly once in the closeout new group,
the README per-type counts equal the ledger, and the four closeout-pinned
source_refs match the recomputed digest.
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
KB = ROOT / "kb"
CLOSEOUT = ROOT / "duck-rl/docs/E09-launch-timing-closeout-v1-2026-12-10.md"

G0_FILES = [
    "kb/K65-g0-clone-equivalence-gate-2026-12-11.md",
    "duck-rl/programs/sprint-g0-c-strict.json",
    "duck-rl/configs/sprint/g0_replay.py",
    "duck-rl/tools/g0_record.py",
    "duck-rl/tools/g0_assert.py",
    "duck-rl/tools/g0_run.py",
    "duck-rl/tools/test_g0_assets.py",
    "duck-rl/tools/test_g0_record.py",
    "duck-rl/tools/test_g0_assert.py",
    "duck-rl/tools/test_g0_run.py",
    "duck-rl/tools/test_g0_register.py",
    "duck-rl/docs/specs/2026-12-11-g0-clone-equivalence-gate-design.md",
    "duck-rl/docs/plans/2026-12-11-g0-clone-equivalence-gate.md",
]


def _group(text, heading):
    out, on = [], False
    for line in text.splitlines():
        if line.startswith(heading):
            on = True
            continue
        if on:
            if line.startswith("#"):
                break
            if line.startswith("| `"):
                out.append(line.split("`")[1])
    return out


def test_new_group_declares_every_g0_file_once():
    text = CLOSEOUT.read_text()
    declared = _group(text, "### 7.1 新建组") + _group(text, "### 7.2 修改组")
    for rel in G0_FILES:
        assert declared.count(rel) == 1, f"{rel}: declared {declared.count(rel)} times"


def test_readme_counts_equal_ledger():
    counts = {}
    for name in ("domain", "assets", "experiments", "evaluations", "knowledge", "learning"):
        for line in (KB / "data" / f"{name}.jsonl").read_text().splitlines():
            if line.strip():
                t = json.loads(line)["type"]
                counts[t] = counts.get(t, 0) + 1
    rels = sum(1 for l in (KB / "data/relations.jsonl").read_text().splitlines() if l.strip())
    readme = (KB / "README.md").read_text()
    assert f"{sum(counts.values())} 实体 / {rels} 关系" in readme
    for typ, key in (("Claim", "Claim"), ("Observation", "Observation"), ("Decision", "Decision")):
        assert f"{key} {counts[typ]}" in readme, f"README {key} count != {counts[typ]}"


def test_closeout_pinned_digests_match_disk():
    import hashlib
    want = hashlib.sha256(CLOSEOUT.read_bytes()).hexdigest()
    found = 0
    for name in ("domain", "assets", "experiments", "evaluations", "knowledge", "learning"):
        for line in (KB / "data" / f"{name}.jsonl").read_text().splitlines():
            if not line.strip():
                continue
            for r in json.loads(line).get("source_refs", []):
                if r.get("path") == "duck-rl/docs/E09-launch-timing-closeout-v1-2026-12-10.md":
                    found += 1
                    assert r["sha256"] == want, "pinned digest drifted"
    assert found == 4, f"expected 4 pins, found {found}"


def test_plan_states_g0_admission():
    """PLAN.md is the team's polling entry; it must carry the G0 admission status."""
    plan = (ROOT / "kb/PLAN.md").read_text()
    assert "K65-g0-clone-equivalence-gate-2026-12-11.md" in plan
    assert "NOT_EVALUABLE" in plan and "LAUNCH_ONLY" in plan
