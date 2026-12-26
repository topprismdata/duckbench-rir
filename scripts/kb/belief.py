#!/usr/bin/env python3
"""Bayesian belief layer for the KB (design: kb/K33 s11, 2026-12-26).

Assigns every Claim a binomial subjective opinion omega = (b, d, u, a) and a
projected probability p = b + a*u, derived deterministically from the
SUPPORTS / REFUTES relation graph. Stdlib only, no randomness, no timestamps
in the output (byte-stable). Uncertainty u is first-class output: knowing
that a claim is uncertain is itself information, and the known_unknowns
ranking makes those claims queryable.

Model (weights are frozen here AND in K33 s11; changing them requires
re-running scripts/kb/test_gates.py and updating K33 s11 with a dated note):

  weight(e) = TYPE_WEIGHT[type(e)] * (1.0 if e has a VERIFIED source_ref else 0.5)
  r = 1 + min(sum SUPPORTS weights, W_MAX)      # pseudo-counts; prior 1 per side
  s = 1 + min(sum REFUTES  weights, W_MAX)
  u = 2 / (r + s)                               # uncertainty mass; u = 1 with no evidence
  b = (1 - u) * r / (r + s)                     # belief
  d = (1 - u) * s / (r + s)                     # disbelief
  p = b + 0.5 * u                               # projected probability, base rate a = 0.5
  W_MAX = 4.0 per side -> humility floor u >= 0.2 (nothing here is ever certain)

Deliberately NOT adopted (see K33 s11 for the reasoning): TruthFinder-style
iterative source-trust x fact-confidence coupling and PSL/HL-MRF global
inference -- both need convergence/global recomputation and break the
per-record determinism this KB's gates rely on.
"""
import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
KB = ROOT / "kb"
GEN = KB / "generated"

ENTITY_FILES = ("domain", "assets", "experiments", "evaluations", "knowledge", "learning")

TYPE_WEIGHT = {
    "CompetitionAttempt": 1.5,   # official ranked receipts
    "Experiment": 1.25,
    "EvidenceArtifact": 1.0,
    "MetricResult": 1.0,
    "EvaluationRun": 1.0,
    "Observation": 1.0,
    "TrainingRun": 1.0,
    "LeaderboardSnapshot": 1.0,
    "LiteratureSource": 0.75,
    "Claim": 0.5,                # a claim supporting a claim is weaker evidence
    "Hypothesis": 0.25,
}
W_MAX = 4.0
BASE_RATE = 0.5

SCHEMA_VERSION = "belief-0.1.0"


def load():
    ents = []
    for name in ENTITY_FILES:
        for line in (KB / "data" / f"{name}.jsonl").read_text().splitlines():
            if line.strip():
                ents.append(json.loads(line))
    rels = [json.loads(l) for l in (KB / "data" / "relations.jsonl").read_text().splitlines() if l.strip()]
    return ents, rels


def has_verified_source(ent):
    refs = ent.get("source_refs") or []
    return any(r.get("verification") == "VERIFIED" for r in refs)


def evidence_weight(evidence_ent):
    w = TYPE_WEIGHT.get(evidence_ent.get("type"), 1.0)
    if not has_verified_source(evidence_ent):
        w *= 0.5
    return w


def opinion(w_support, w_refute):
    r = 1.0 + min(w_support, W_MAX)
    s = 1.0 + min(w_refute, W_MAX)
    u = 2.0 / (r + s)
    free = 1.0 - u
    b = free * r / (r + s)
    d = free * s / (r + s)
    p = b + BASE_RATE * u
    return b, d, u, p


def compute(ents, rels):
    by_id = {e["id"]: e for e in ents}
    claims = sorted((e for e in ents if e.get("type") == "Claim"), key=lambda e: e["id"])
    out = []
    for c in claims:
        ws, wr, ns, nr = 0.0, 0.0, 0, 0
        for rel in rels:
            if rel.get("to") != c["id"]:
                continue
            rel_kind = rel.get("relation")
            if rel_kind not in ("SUPPORTS", "REFUTES"):
                continue
            ev = by_id.get(rel.get("from"))
            if ev is None:
                continue
            w = evidence_weight(ev)
            if rel_kind == "SUPPORTS":
                ws += w
                ns += 1
            else:
                wr += w
                nr += 1
        b, d, u, p = opinion(ws, wr)
        out.append({
            "id": c["id"],
            "label": c.get("label"),
            "b": round(b, 4), "d": round(d, 4), "u": round(u, 4), "p": round(p, 4),
            "w_support": round(ws, 4), "w_refute": round(wr, 4),
            "n_support": ns, "n_refute": nr,
        })
    # invariants: fail closed rather than emit a broken belief artifact
    for c in out:
        assert abs(c["b"] + c["d"] + c["u"] - 1.0) < 1e-3, f'{c["id"]}: opinion not normalized'
        assert 2.0 / (2.0 + 2.0 * W_MAX) - 1e-9 <= c["u"] <= 1.0 + 1e-9, f'{c["id"]}: u out of range'
        assert 0.0 < c["p"] < 1.0, f'{c["id"]}: p out of range'
    known_unknowns = sorted(out, key=lambda c: (-c["u"], c["id"]))[:12]
    with_ev = [c for c in out if c["n_support"] + c["n_refute"] > 0]
    return {
        "schema_version": SCHEMA_VERSION,
        "formula": "r=1+min(w_sup,4); s=1+min(w_ref,4); u=2/(r+s); b=(1-u)*r/(r+s); d=(1-u)*s/(r+s); p=b+0.5*u",
        "claims": out,
        "summary": {
            "claims": len(out),
            "with_evidence": len(with_ev),
            "min_u": min((c["u"] for c in out), default=1.0),
            "max_p": max((c["p"] for c in out), default=0.0),
            "mean_p": round(sum(c["p"] for c in out) / len(out), 4) if out else 0.0,
        },
        "known_unknowns": [{"id": c["id"], "u": c["u"], "p": c["p"]} for c in known_unknowns],
    }


def render(doc):
    return json.dumps(doc, ensure_ascii=False, indent=1, sort_keys=True) + "\n"


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--check", action="store_true",
                    help="recompute and byte-compare with the existing generated/belief.json")
    ap.add_argument("--probe", metavar="CLAIM_ID",
                    help="print base opinion vs opinion with a synthetic REFUTES w=1.5 added")
    args = ap.parse_args()

    ents, rels = load()
    if args.probe:
        cid = args.probe
        fake = {"id": "__probe__", "type": "CompetitionAttempt", "label": "synthetic probe evidence",
                "source_refs": [{"kind": "REPOSITORY_FILE", "path": "__probe__", "sha256": "0" * 64,
                                 "verification": "VERIFIED"}]}
        base = {c["id"]: c for c in compute(ents, rels)["claims"]}.get(cid)
        if base is None:
            print(f"unknown claim id: {cid}", file=sys.stderr)
            return 1
        probed = compute(ents + [fake], rels + [{"from": "__probe__", "relation": "REFUTES", "to": cid}])
        pc = next(c for c in probed["claims"] if c["id"] == cid)
        print(json.dumps({"id": cid, "base": {"p": base["p"], "d": base["d"], "u": base["u"]},
                          "probe": {"p": pc["p"], "d": pc["d"], "u": pc["u"]},
                          "probe_weight": 1.5,
                          "note": "synthetic VERIFIED CompetitionAttempt REFUTES: contradiction is "
                                  "information, so u shrinks while d rises and p falls"},
                         ensure_ascii=False))
        return 0

    doc = compute(ents, rels)
    text = render(doc)
    target = GEN / "belief.json"
    if args.check:
        if not target.exists():
            print("FAIL belief --check: generated/belief.json missing (run belief.py first)")
            return 1
        if target.read_text() != text:
            print("FAIL belief --check: generated/belief.json does not match recomputation")
            return 1
        s = doc["summary"]
        print(f"belief --check ok: {s['claims']} claims, with_evidence={s['with_evidence']}, "
              f"min_u={s['min_u']}, max_p={s['max_p']}, mean_p={s['mean_p']}")
        return 0

    GEN.mkdir(exist_ok=True)
    target.write_text(text)
    s = doc["summary"]
    print(f"belief: wrote {target} ({s['claims']} claims, with_evidence={s['with_evidence']}, "
          f"min_u={s['min_u']}, max_p={s['max_p']})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
