#!/usr/bin/env python3
"""Offline tests for audit.py's additive gates (kb audit v2, Task 1).

Covers the four additions to the offline layer:
  - D3 table-consistency meta-check (ontology.json shape, validate.py enforcement,
    K58 s3 table <-> audit.py REQUIRED_FIELDS sync) -> WARN table-drift;
  - D2 observed (relation, to_type) pairs not covered by the RANGE table -> INFO
    range-table-uncovered;
  - D6 README.md '**N 实体 / M 关系' headline vs actual build counts -> WARN
    readme-count;
  - --record appending a summary line to kb/generated/audit-history.jsonl.

Every test runs against a throwaway copy of the repo (kb/ + scripts/ + README.md)
through the KB_ROOT environment override, so the real kb/data, ontology and
protocol files are never modified. Stdlib + pytest only, zero network.
"""
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
AUDIT = ROOT / "scripts" / "kb" / "audit.py"

# audit.py is imported read-only (module level only loads ontology + frozen
# tables) so the tests can reuse its RANGE table instead of duplicating it.
sys.path.insert(0, str(ROOT / "scripts" / "kb"))
import audit as audit_mod  # noqa: E402


@pytest.fixture()
def tmp_repo():
    """Real copies of kb/ + scripts/ + README.md (mutable in tests), every other
    top-level repo entry symlinked: source_refs reach beyond kb/ (docs/,
    duck-rl/, ...), so D6 sub-checks must see the same tree. .git is skipped so
    the tmp copy is not itself a git repo (git_head stays empty)."""
    with tempfile.TemporaryDirectory(prefix="kb-audit-gates-") as d:
        tmp = Path(d)
        shutil.copytree(ROOT / "kb", tmp / "kb")
        shutil.copytree(ROOT / "scripts", tmp / "scripts")
        shutil.copy2(ROOT / "README.md", tmp / "README.md")
        for entry in ROOT.iterdir():
            if entry.name.startswith(".") or entry.name in ("kb", "scripts", "README.md"):
                continue
            os.symlink(entry.resolve(), tmp / entry.name)
        yield tmp


def _run_audit(root, *args):
    """Run the real audit.py against a tmp copy via the KB_ROOT override."""
    return subprocess.run(
        [sys.executable, str(AUDIT), *args],
        capture_output=True, text=True, cwd=str(root),
        env=dict(os.environ, KB_ROOT=str(root)),
    )


def _report(root):
    return json.loads((root / "kb" / "generated" / "audit-report.json").read_text())


def _findings(root, code):
    return [f for f in _report(root)["findings"] if f["code"] == code]


def _edit_jsonl(path, fn):
    lines = [json.loads(l) for l in path.read_text().splitlines() if l.strip()]
    fn(lines)
    path.write_text("\n".join(json.dumps(x, ensure_ascii=False) for x in lines) + "\n")


# ---------- D3 table-consistency meta-check ----------

def test_clean_repo_has_no_table_drift_or_readme_drift(tmp_repo):
    """The meta-check must stay silent on the current ontology/validate/K58 triple."""
    r = _run_audit(tmp_repo)
    assert r.returncode == 0, r.stdout + r.stderr
    rep = _report(tmp_repo)
    assert rep["summary"].get("HARD", 0) == 0
    assert not _findings(tmp_repo, "table-drift")
    assert not _findings(tmp_repo, "readme-count")
    # --record is opt-in: no history file without the flag
    assert not (tmp_repo / "kb" / "generated" / "audit-history.jsonl").exists()


def test_validate_enforcement_drift_is_caught(tmp_repo):
    """Ontology gains a required field that validate.py no longer checks -> WARN."""
    onto_path = tmp_repo / "kb" / "ontology" / "ontology.json"
    onto = json.loads(onto_path.read_text())
    onto["types"]["Claim"]["required"].append("ghost_required_field")
    onto_path.write_text(json.dumps(onto, ensure_ascii=False, indent=1) + "\n")
    # make the injected field genuinely un-enforced: strip validate.py's per-type
    # required loop (the only mechanism that asserts types[*].required)
    vpath = tmp_repo / "scripts" / "kb" / "validate.py"
    vtext = vpath.read_text()
    assert 'TYPES[typ]["required"]' in vtext, "validate.py required loop moved"
    vpath.write_text(vtext.replace('TYPES[typ]["required"]', "[]"))
    r = _run_audit(tmp_repo)
    drifts = _findings(tmp_repo, "table-drift")
    assert drifts, r.stdout + r.stderr
    assert all(d["severity"] == "WARN" and d["dim"] == "D3" for d in drifts)
    assert any("validate.py" in d["detail"] for d in drifts)
    assert r.returncode == 0  # the meta-check is WARN-only, never HARD


def test_k58_table_drift_is_caught(tmp_repo):
    """A K58 s3 row edited without syncing audit.py REQUIRED_FIELDS -> WARN."""
    k58 = tmp_repo / "kb" / "K58-audit-protocol.md"
    text = k58.read_text()
    needle = "statement、scope、evidence_level（HARD）"
    assert needle in text
    k58.write_text(text.replace(needle, "statement、evidence_level（HARD）"))
    r = _run_audit(tmp_repo)
    drifts = _findings(tmp_repo, "table-drift")
    assert any("K58 s3 Claim" in d["detail"] and "scope" in d["detail"] for d in drifts), r.stdout


def test_ontology_shape_drift_is_caught(tmp_repo):
    """ontology.json types[*].required changing shape (no longer a list) -> WARN."""
    onto_path = tmp_repo / "kb" / "ontology" / "ontology.json"
    onto = json.loads(onto_path.read_text())
    onto["types"]["Claim"]["required"] = "statement"
    onto_path.write_text(json.dumps(onto, ensure_ascii=False, indent=1) + "\n")
    r = _run_audit(tmp_repo)
    drifts = _findings(tmp_repo, "table-drift")
    assert any("required is not a list" in d["detail"] for d in drifts), r.stdout


# ---------- D2 range-table-uncovered ----------

def test_clean_repo_reports_uncovered_pairs(tmp_repo):
    """Observed (relation, to_type) pairs outside RANGE exist today -> INFO."""
    r = _run_audit(tmp_repo)
    assert r.returncode == 0, r.stdout + r.stderr
    unc = _findings(tmp_repo, "range-table-uncovered")
    assert unc
    assert all(f["severity"] == "INFO" and f["dim"] == "D2" for f in unc)


def test_new_uncovered_pair_is_reported(tmp_repo):
    """An edge with an ontology relation absent from RANGE -> INFO for its pair."""
    rels_path = tmp_repo / "kb" / "data" / "relations.jsonl"
    onto = json.loads((tmp_repo / "kb" / "ontology" / "ontology.json").read_text())
    observed = {json.loads(l)["relation"] for l in rels_path.read_text().splitlines() if l.strip()}
    # pick a declared relation that is neither observed nor in RANGE: the injected
    # pair cannot duplicate an existing edge and cannot be a range violation
    candidates = sorted(set(onto["relations"]) - observed - set(audit_mod.RANGE))
    assert candidates, "no unobserved relation outside RANGE to inject"
    rel = candidates[0]
    _edit_jsonl(rels_path, lambda ls: ls.append(
        {"from": "CLM:K03:01", "relation": rel, "to": "CLM:K13:01"}))
    r = _run_audit(tmp_repo)
    assert r.returncode == 0, r.stdout + r.stderr
    unc = _findings(tmp_repo, "range-table-uncovered")
    assert any(rel in f["detail"] for f in unc), r.stdout
    assert not _findings(tmp_repo, "range-violation")


# ---------- D6 README count ----------

def test_readme_count_mismatch_is_warn(tmp_repo):
    readme = tmp_repo / "README.md"
    text = readme.read_text()
    m = re.search(r"\*\*(\d+) 实体 / (\d+) 关系", text)
    assert m, "README headline pattern not found"
    wrong = (int(m.group(1)) + 100, int(m.group(2)) + 100)
    readme.write_text(text[:m.start()] + f"**{wrong[0]} 实体 / {wrong[1]} 关系" + text[m.end():])
    r = _run_audit(tmp_repo)
    assert r.returncode == 0, r.stdout + r.stderr  # WARN-only, exit stays clean
    hits = _findings(tmp_repo, "readme-count")
    assert hits
    assert all(f["severity"] == "WARN" and f["dim"] == "D6" for f in hits)
    assert any(str(wrong[0]) in f["detail"] and str(wrong[1]) in f["detail"] for f in hits)


# ---------- --record history ----------

def test_record_appends_history_line(tmp_repo):
    r1 = _run_audit(tmp_repo, "--record")
    assert r1.returncode == 0, r1.stdout + r1.stderr
    hist = tmp_repo / "kb" / "generated" / "audit-history.jsonl"
    lines = hist.read_text().splitlines()
    assert len(lines) == 1
    rec = json.loads(lines[0])
    assert set(rec) == {"date", "git_head", "entities", "relations",
                        "HARD", "WARN", "INFO", "by_dim"}
    assert re.fullmatch(r"\d{4}-\d{2}-\d{2}", rec["date"])
    assert rec["git_head"] == ""  # tmp copy is not a git repo -> empty, not an error
    rep = _report(tmp_repo)
    assert rec["entities"] == rep["counts"]["entities"]
    assert rec["relations"] == rep["counts"]["relations"]
    for sev in ("HARD", "WARN", "INFO"):
        assert rec[sev] == rep["summary"].get(sev, 0)
    assert set(rec["by_dim"]) == {"D1", "D2", "D3", "D4", "D5", "D6"}
    for dim in rec["by_dim"].values():
        assert set(dim) == {"HARD", "WARN", "INFO"}
    total = sum(rec["by_dim"][d][s] for d in rec["by_dim"] for s in ("HARD", "WARN", "INFO"))
    assert total == len(rep["findings"])
    # appending again grows the file by exactly one deterministic line
    r2 = _run_audit(tmp_repo, "--record")
    assert r2.returncode == 0, r2.stdout + r2.stderr
    lines2 = hist.read_text().splitlines()
    assert len(lines2) == 2 and lines2[0] == lines2[1]
