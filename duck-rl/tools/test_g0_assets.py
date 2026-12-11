"""G0 Task 1: clone program assets and pinned baseline (spec §2).

Frozen expectations:
  - C-strict = programs/sprint-g0-c-strict.json binds the SAME absolute policy
    path on launch, drive and finish (no mv_ alias), with until transitions
    unchanged from programs/sprint-phase3.json.
  - C-stock = programs/sprint-phase3.json keeps a stock launch (no "move").
  - The manifest pins the baseline choice and policy files that exist.
"""
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]          # duck-rl/
PROGRAMS = ROOT / "programs"
STRICT = PROGRAMS / "sprint-g0-c-strict.json"
STOCK = PROGRAMS / "sprint-phase3.json"
MANIFEST = ROOT / "home/evals/g0-clone-equivalence-2026-12-11/manifest.json"
BASELINE_DIR = ROOT / "submissions/r45_sprint_hinge"
BASELINE_POLICY = BASELINE_DIR / "policy.mlp.json"


def _load(p):
    return json.loads(p.read_text())


def _sha256(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def test_c_strict_program_exists_and_is_program_2():
    assert STRICT.exists(), f"missing {STRICT}"
    prog = _load(STRICT)
    assert prog["format"] == "duck-program/2"
    for node in ("launch", "drive", "finish"):
        assert node in prog["nodes"], f"C-strict missing node {node}"


def test_c_strict_binds_same_policy_on_every_node():
    prog = _load(STRICT)
    paths = {n: prog["nodes"][n].get("move") for n in ("launch", "drive", "finish")}
    assert paths["launch"] == paths["drive"] == paths["finish"], paths
    assert paths["launch"] == str(BASELINE_POLICY), (
        "C-strict must bind the pinned baseline policy by absolute path, no mv_ alias"
    )
    assert "mv_" not in paths["launch"]


def test_c_strict_keeps_phase3_transitions():
    strict, stock = _load(STRICT), _load(STOCK)
    for node in ("launch", "drive", "finish", "recover"):
        assert strict["nodes"][node].get("until") == stock["nodes"][node].get("until"), node
    assert strict["start"] == stock["start"]


def test_stock_program_keeps_stock_launch():
    prog = _load(STOCK)
    assert "move" not in prog["nodes"]["launch"], "C-stock launch must stay stock"
    assert prog["nodes"]["drive"].get("move"), "stock program's drive binding changed"


def test_manifest_pins_baseline_and_existing_files():
    assert MANIFEST.exists(), f"missing {MANIFEST}"
    m = _load(MANIFEST)
    assert m["baseline"]["submission"] == "submissions/r45_sprint_hinge"
    assert m["seed_set"] == list(range(8, 40))
    for rel, recorded in m["baseline"]["files"].items():
        p = ROOT / rel
        assert p.exists(), f"pinned file missing: {rel}"
        assert _sha256(p) == recorded, f"digest drift for {rel}"
    assert m["programs"]["c_strict"]["sha256"] == _sha256(STRICT)
    assert m["programs"]["c_stock"]["sha256"] == _sha256(STOCK)


def test_program_meta_idea_within_schema_limit():
    for p in (STRICT, STOCK):
        prog = _load(p)
        idea = (prog.get("meta") or {}).get("idea", "")
        assert len(idea) <= 280, f"{p.name}: meta.idea {len(idea)} > 280 (TS schema rejects it)"
