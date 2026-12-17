#!/usr/bin/env python3
"""Negative tests: mutate the graph in memory and confirm the validator rejects it.

Fixture note (2026-12-17): kb/data/knowledge.jsonl is multi-GB, so the copied fixture
uses the factlayer projection (giant frozen brief_snapshot bodies replaced by their
identity stub). Gate semantics (types / required fields / relations / closure) are
identical under the projection. The clean tree currently exits 1 with 14 DISCLOSED
frozen-debt errors (see papers/methodology-sop.md §2.3); the mutations below must
still make the gate fire on top of that baseline -- they are not a license to relax
the gate, and no error is downgraded to a warning.
"""
import json, shutil, subprocess, sys, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts" / "kb"))
import factlayer  # noqa: E402


def copy_kb(dst: Path) -> None:
    """Copy kb/ with the giant knowledge.jsonl lines projected (test fixture only).

    Project while streaming instead of copying the 3.8 GB live file first: the
    fixture needs the projected content only (same projection as factlayer).
    """
    src_knowledge = ROOT / "kb" / "data" / "knowledge.jsonl"
    shutil.copytree(ROOT / "kb", dst, ignore=shutil.ignore_patterns(
        "knowledge.jsonl", "knowledge.jsonl.backup", "*.tmp*", "__pycache__"))
    out_path = dst / "data" / "knowledge.jsonl"
    with src_knowledge.open("rb") as src, out_path.open("wb") as out:
        for line in src:
            if len(line) <= factlayer.PROJECT_THRESHOLD:
                out.write(line)
            else:
                out.write((json.dumps(factlayer.loads_line(line), ensure_ascii=False)
                           + "\n").encode("utf-8"))


def _validate_errors(tmp: Path):
    r = subprocess.run([sys.executable, str(tmp / "scripts/kb/validate.py")],
                       capture_output=True, text=True)
    errs = {line for line in r.stdout.splitlines() if line.startswith("ERROR")}
    return r.returncode, errs


def run_case(name, mutate):
    # Fixture note: the clean tree exits 1 with 14 disclosed frozen-debt errors,
    # so exit-code alone is vacuous.  Compute the error set on the same fixture
    # before the mutation and require NEW errors attributable to it.
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        copy_kb(tmp / "kb")
        shutil.copytree(ROOT / "scripts", tmp / "scripts")
        base_rc, base_errs = _validate_errors(tmp)
        mutate(tmp / "kb")
        rc, errs = _validate_errors(tmp)
        new = errs - base_errs
        ok = rc != 0 and bool(new)
        print(f"{'PASS' if ok else 'FAIL'} {name}: exit={rc} new_errors={len(new)}")
        if not ok:
            print("  base_rc=", base_rc, "base_errors=", len(base_errs), "new=", sorted(new)[:3])
        return ok


def edit(path, fn):
    lines = [json.loads(l) for l in path.read_text().splitlines() if l.strip()]
    fn(lines)
    path.write_text("\n".join(json.dumps(x, ensure_ascii=False) for x in lines) + "\n")


cases = []
cases.append(("claim without evidence", lambda kb: edit(kb / "data/relations.jsonl",
    lambda ls: ls.__setitem__(slice(None), [r for r in ls if r["to"] != "CLM:K13:01"]) and None)
    or edit(kb / "data/knowledge.jsonl",
    lambda ls: [e.pop("source_refs") if e["id"] == "CLM:K13:01" else None for e in ls])))
cases.append(("duplicate id", lambda kb: edit(kb / "data/domain.jsonl",
    lambda ls: ls.append(dict(ls[0])))))
cases.append(("unknown relation target", lambda kb: edit(kb / "data/relations.jsonl",
    lambda ls: ls.append({"from": "CLM:K03:01", "relation": "SUPPORTS", "to": "CLM:does-not-exist"}))))
cases.append(("missing required field", lambda kb: edit(kb / "data/assets.jsonl",
    lambda ls: ls[0]["data"].pop("implementation_ref", None))))

cases.append(("assessment without evidence", lambda kb: edit(kb / "data/relations.jsonl",
    lambda ls: ls.__setitem__(slice(None), [r for r in ls if not (r["from"] == "CAS:reward-audit:hurdles" and r["relation"] == "DEMONSTRATED_BY")]))))
cases.append(("learning activity without performer", lambda kb: edit(kb / "data/relations.jsonl",
    lambda ls: ls.__setitem__(slice(None), [r for r in ls if not (r["from"] == "LA:read-literature" and r["relation"] == "PERFORMED_BY")]))))

# R10 (claim separation): a methodology-effectiveness claim may not be marked supported without a
# controlled comparison and a blinded review. This case was a one-off bash mutation before; it is
# a standing test now, so a future change to validate.py cannot quietly turn R10 into a no-op.
def _mark_methodology_supported(kb):
    def fn(ls):
        for e in ls:
            if e.get("id") == "CLM:K26:methodology":
                e["data"]["epistemic_status"] = "SUPPORTED"
                e["data"]["evidence_level"] = "SUPPORTED"
    edit(kb / "data/knowledge.jsonl", fn)


cases.append(("methodology claim marked supported without a controlled comparison / blinded review",
              _mark_methodology_supported))

# and the other half: claiming the evidence exists when it does not (dangling evidence ids)
def _fake_evidence_ids(kb):
    def fn(ls):
        for e in ls:
            if e.get("id") == "CLM:K26:methodology":
                e["data"]["epistemic_status"] = "SUPPORTED"
                e["data"]["evidence_level"] = "SUPPORTED"
                e["data"]["evidence_provided"] = ["controlled_comparison", "blinded_review"]
                e["data"]["controlled_comparison_id"] = "CLM:does-not-exist"
                e["data"]["blinded_review_id"] = "CLM:also-does-not-exist"
    edit(kb / "data/knowledge.jsonl", fn)


cases.append(("methodology claim cites evidence ids that do not exist", _fake_evidence_ids))

# G1/G3: a competency promoted to validated-transfer without >=2 distinct POSITIVE transfers.
def _promote_without_evidence(kb):
    def fn(ls):
        for e in ls:
            if e.get("id") == "SKL:reward-audit":
                e["data"]["lifecycle_status"] = "validated-transfer"
    edit(kb / "data/learning.jsonl", fn)


cases.append(("competency promoted to validated-transfer without >=2 positive transfers",
              _promote_without_evidence))

# G2: a K-plane competency claiming authority (authority_level) must be rejected.
def _claim_authority(kb):
    def fn(ls):
        for e in ls:
            if e.get("id") == "SKL:reward-audit":
                e["data"]["authority_level"] = "POLICY"
    edit(kb / "data/learning.jsonl", fn)


cases.append(("competency claims authority_level (K-plane must not claim authority)",
              _claim_authority))

# G1: a disputed competency must carry contradicting evidence.
def _disputed_without_contradiction(kb):
    def fn(ls):
        for e in ls:
            if e.get("id") == "SKL:reward-audit":
                e["data"]["lifecycle_status"] = "disputed"
    edit(kb / "data/learning.jsonl", fn)


cases.append(("disputed competency without contradicting evidence",
              _disputed_without_contradiction))

# Integrity sweep (scripts/kb/sweep.py): cross-document fact drift + dispatch provenance.
# The clean-tree case is the positive control: without it a sweep that always fails
# would pass every mutation case below.
def run_sweep_case(name, mutate, expect_fail=True):
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        copy_kb(tmp / "kb")
        shutil.copytree(ROOT / "scripts", tmp / "scripts")
        mutate(tmp / "kb")
        r = subprocess.run([sys.executable, str(tmp / "scripts/kb/sweep.py")],
                           capture_output=True, text=True)
        ok = (r.returncode != 0) if expect_fail else (r.returncode == 0)
        print(f"{'PASS' if ok else 'FAIL'} {name}: exit={r.returncode}")
        if not ok:
            print(r.stdout[-500:], r.stderr[-500:])
        return ok


def _sub(path, old, new):
    def f(kb):
        p = kb / path
        t = p.read_text(encoding="utf-8")
        assert old in t, f"mutation anchor missing in {path}"
        p.write_text(t.replace(old, new), encoding="utf-8")
    return f


sweep_cases = [
    ("sweep clean tree passes", lambda kb: None, False),
    ("PLAN confirmation band drifts from K73 canonical",
     _sub("PLAN.md", "2002–2385", "2000–2383"), True),
    ("dispatch sent_at after captured reply",
     _sub("external/gpt-dg14-review-r4.dispatch.json",
          '"sent_at": "2026-12-12T08:15:18+08:00"', '"sent_at": "2026-12-12T23:59:59+08:00"'), True),
    ("dispatch without sent_at_source",
     _sub("external/gpt-dg14-review-r4.dispatch.json", '"sent_at_source":', '"sent_at_s0urce":'), True),
    ("fabricated-but-earlier dispatch sent_at (source untouched)",
     _sub("external/gpt-dg14-review-r1.dispatch.json",
          '"sent_at": "2026-12-12T07:23:31+08:00"', '"sent_at": "2026-12-12T07:00:00+08:00"'), True),
]
ok = all(run_case(n, m) for n, m in cases) and all(run_sweep_case(n, m, f) for n, m, f in sweep_cases)

# no-op control: a clean tree must add ZERO new ERROR lines over its own
# baseline (the 14 disclosed frozen-debt errors are the baseline).  Without
# this control, the new-error diff could itself be always-true.
with tempfile.TemporaryDirectory() as tmp:
    tmp = Path(tmp)
    copy_kb(tmp / "kb")
    shutil.copytree(ROOT / "scripts", tmp / "scripts")
    base_rc, base_errs = _validate_errors(tmp)
    clean_rc, clean_errs = _validate_errors(tmp)
    noop_ok = (base_rc == clean_rc) and (clean_errs - base_errs == set())
    print(f"{'PASS' if noop_ok else 'FAIL'} no-op control: clean tree adds no new errors: exit={clean_rc} base_errors={len(base_errs)}")
    ok = ok and noop_ok

sys.exit(0 if ok else 1)
