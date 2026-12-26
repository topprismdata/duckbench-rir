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
# controlled comparison and a blinded review.
#
# NOTE: these cases used to mutate CLM:K26:methodology. They no longer can: that claim now
# legitimately carries a controlled comparison and a blinded review (the M0/M1/M2/E experiment),
# so flipping its status to SUPPORTED is no longer a violation -- the mutation became valid
# because the record became valid. The cases now INJECT a claim in a violating state, which
# tests the rule rather than the state of one record.
def _inject_fake_methodology_claim(with_ids: bool):
    def make(kb):
        def fn(ls):
            data = {
                "statement": "injected claim used by the R10 negative test",
                "scope": "SCP:steps:v4",
                "evidence_level": "SUPPORTED",
                "epistemic_status": "SUPPORTED",
                "claim_type": "METHODOLOGY_EFFECTIVENESS_CLAIM",
                "required_evidence": ["controlled_comparison", "blinded_review"],
                "evidence_provided": ["controlled_comparison", "blinded_review"],
                "origin": "NATIVE", "form": "DECLARATIVE", "acquisition": "EXPERIENCE",
                "limitations": "injected by the negative test",
            }
            if with_ids:
                data["controlled_comparison_id"] = "CLM:does-not-exist"
                data["blinded_review_id"] = "CLM:also-does-not-exist"
            ls.append({"id": "CLM:test:r10-injected", "type": "Claim", "schema_version": "0.1.0",
                       "label": "injected for the R10 negative test",
                       "recorded_at": "2026-11-29T00:00:00Z", "created_by": "agent",
                       "origin": "NATIVE", "source_refs": [], "data": data})
        edit(kb / "data/knowledge.jsonl", fn)
    return make


cases.append(("methodology claim marked supported without naming any evidence",
              _inject_fake_methodology_claim(False)))
cases.append(("methodology claim cites evidence ids that do not exist",
              _inject_fake_methodology_claim(True)))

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

# Belief-layer gates (kb/K33 s11, Bayesian opinion model): the belief artifact must recompute
# deterministically, a synthetic contradiction must lower p and raise u, and the
# epistemic-humility floor must hold for every claim.
def _run_belief(args):
    return subprocess.run([sys.executable, str(ROOT / "scripts" / "kb" / "belief.py")] + args,
                          capture_output=True, text=True, cwd=ROOT)


belief_ok = True

_b = _run_belief([])  # writes kb/generated/belief.json
print(("PASS" if _b.returncode == 0 else "FAIL") + " belief compute exits clean")
belief_ok = belief_ok and _b.returncode == 0

_c = _run_belief(["--check"])
print(("PASS" if _c.returncode == 0 else "FAIL") + " belief recompute deterministic (--check)")
belief_ok = belief_ok and _c.returncode == 0

_bel = json.loads((ROOT / "kb" / "generated" / "belief.json").read_text())
_zero_ev_u1 = all(abs(c["u"] - 1.0) < 1e-9 for c in _bel["claims"] if c["n_support"] + c["n_refute"] == 0)
_floor = all(c["u"] >= 0.2 - 1e-9 for c in _bel["claims"])
_floor_ok = _zero_ev_u1 and _floor
print(("PASS" if _floor_ok else "FAIL") + " belief humility floor (u>=0.2; no-evidence claims u=1)")
belief_ok = belief_ok and _floor_ok

_top = max(_bel["claims"], key=lambda c: (c["w_support"], c["id"]))
_pr = _run_belief(["--probe", _top["id"]])
_probe = json.loads(_pr.stdout)
_probe_ok = _probe["probe"]["p"] < _probe["base"]["p"] and _probe["probe"]["d"] > _probe["base"]["d"]
print(("PASS" if _probe_ok else "FAIL") + f" belief contradiction lowers p / raises d ({_top['id']})")
belief_ok = belief_ok and _probe_ok

ok = belief_ok and all(run_case(n, m) for n, m in cases)
sys.exit(0 if ok else 1)
