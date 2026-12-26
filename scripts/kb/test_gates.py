#!/usr/bin/env python3
"""Negative tests: mutate the graph in memory and confirm the validator rejects it."""
import json, shutil, subprocess, sys, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def run_case(name, mutate):
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        shutil.copytree(ROOT / "kb", tmp / "kb")
        shutil.copytree(ROOT / "scripts", tmp / "scripts")
        mutate(tmp / "kb")
        r = subprocess.run([sys.executable, str(tmp / "scripts/kb/validate.py")],
                           capture_output=True, text=True)
        ok = r.returncode != 0
        print(f"{'PASS' if ok else 'FAIL'} {name}: exit={r.returncode}")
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

# R5-beta gates (kb audit 2026-12-26): fabricated rank-1 receipt must be rejected.
def _rank1_without_attempt_id(kb):
    def fn(ls):
        for e in ls:
            if e.get("type") == "CompetitionAttempt" and e.get("data", {}).get("rank") == 1:
                e["data"].pop("attempt_id", None)
                break
    edit(kb / "data/knowledge.jsonl", fn)

cases.append(("rank-1 attempt without attempt_id", _rank1_without_attempt_id))

def _rank1_attempt_id_not_in_receipt(kb):
    def fn(ls):
        for e in ls:
            if e.get("type") == "CompetitionAttempt" and e.get("data", {}).get("rank") == 1:
                e["data"]["attempt_id"] = "fabricated0000"
                break
    edit(kb / "data/knowledge.jsonl", fn)

cases.append(("rank-1 attempt attempt_id with no receipt doc carrying it", _rank1_attempt_id_not_in_receipt))

ok = all(run_case(n, m) for n, m in cases)
sys.exit(0 if ok else 1)
