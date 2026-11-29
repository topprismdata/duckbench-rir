import json, pathlib
TS = "2026-11-29T07:50:00Z"
NL = chr(10)
records, relations = [], []


def rec(i, t, label, data, refs=None, origin="SELF_GENERATED"):
    records.append({"id": i, "type": t, "schema_version": "0.1.0", "label": label, "recorded_at": TS,
                    "created_by": "agent", "origin": origin, "source_refs": refs or [], "data": data})


def rel(f, r, t):
    relations.append({"from": f, "relation": r, "to": t})


# --- the four absorbed citations, independently re-verified by the machine gate ---
VERIFIED = {
    "LIT:henderson2018": {
        "identifier_as_given": "10.1609/aaai.v32i1.11694",
        "verified_identifier": "10.1609/aaai.v32i1.11694",
        "identifier_resolved": True,
        "checked_by": "scripts/kb/verify_citations.py (Crossref registry lookup)",
        "checked_at": "2026-11-29",
        "note": "Crossref resolves this DOI to 'Deep Reinforcement Learning That Matters' (Henderson, 2018) ✓"},
    "LIT:agarwal2021": {
        "identifier_as_given": "10.52202/079017-0081",
        "verified_identifier": "arXiv:2108.13264",
        "identifier_resolved": False,
        "checked_by": "scripts/kb/verify_citations.py (Crossref + arXiv)",
        "checked_at": "2026-11-29",
        "note": "the DOI as given resolves to a DIFFERENT paper ('Using Unity to Help Solve "
                "Reinforcement Learning', Brennan 2024) -- the work is real, the identifier is wrong; "
                "arXiv:2108.13264 = 'Deep Reinforcement Learning at the Edge of the Statistical "
                "Precipice' (Agarwal, Rishabh) ✓"},
    "LIT:pineau2021": {
        "identifier_as_given": "10.5555/3546258.3546422",
        "verified_identifier": "arXiv:2003.12206",
        "identifier_resolved": False,
        "checked_by": "scripts/kb/verify_citations.py (Crossref + arXiv)",
        "checked_at": "2026-11-29",
        "note": "the DOI as given is not registered in Crossref (HTTP 404); the work is real -- "
                "arXiv:2003.12206 = 'Improving Reproducibility in Machine Learning Research' "
                "(Pineau, Joelle) ✓"},
    "LIT:prov-dm2013": {
        "identifier_as_given": None,
        "verified_identifier": "https://www.w3.org/TR/prov-dm",
        "identifier_resolved": True,
        "checked_by": "scripts/kb/verify_citations.py (fetch + title match)",
        "checked_at": "2026-11-29",
        "note": "no DOI; the W3C page's <title> is 'PROV-DM: The PROV Data Model' ✓"},
}

p = pathlib.Path('kb/data/knowledge.jsonl')
rows = [json.loads(l) for l in p.read_text(encoding='utf-8').splitlines() if l.strip()]
for r in rows:
    v = VERIFIED.get(r.get('id'))
    if v:
        d = r.setdefault('data', {})
        d['verified_identifier'] = v['verified_identifier']
        d['identifier_as_given'] = v['identifier_as_given']
        d['identifier_resolved'] = v['identifier_resolved']
        d['independently_checked_by'] = v['checked_by']
        d['independently_checked_at'] = v['checked_at']
        d['independent_check_note'] = v['note']
        d['verification_status'] = 'BIBLIOGRAPHIC_VERIFIED'
        # the excerpt was never re-read by us: that stays unverified
        d['excerpt_status'] = 'EXCERPT_UNVERIFIED'
p.write_text(NL.join(json.dumps(r, ensure_ascii=False) for r in rows) + NL, encoding='utf-8')
print(f"  已把机器核实结果写回 {len(VERIFIED)} 条文献记录")

# --- the budget decision ---
rec("DEC:K26-budget-raise", "Decision",
    "raise the cumulative training cap to 2050 minutes (the user approved it on 2026-11-29)",
    {"statement": "the cumulative training budget cap is raised from 1717 to 2050 minutes",
     "authority": "the project owner (decided 2026-11-29 after being shown the ledger total 2004.78 min)",
     "decision": "raise the cumulative training budget cap from 1717 to 2050 minutes",
     "decided_by": "user", "decided_at": "2026-11-29",
     "rationale": "the ledger already holds 2004.78 min (the cap was passed by concurrent runs, not by "
                  "the Steps chain: the chain used 897.07 of the 935.6 min headroom it was approved "
                  "with); the user chose to treat what happened as fact and raise the cap rather than "
                  "freeze training or split into two ledgers",
     "scope": "duck-rl/budget.json limit_minutes; applies to the whole project ledger",
     "note": "the earlier option (per-line allocation) was NOT taken, so the ledger stays shared and "
             "uncapped per line -- the gap this creates in the contract layer (no rule checks the "
             "cumulative total) is left open and recorded in CLM:K26:budget-overrun",
     "alternatives_considered": ["per-line allocation (dual ledger)", "freeze training until reconciled"],
     "expected_benefit": "training continues without further approval; the Steps chain's continuation "
                         "remains affordable (85.2 min of headroom at 2050 minus what the chain needs)"},
    [{"kind": "REPOSITORY_FILE", "path": "kb/K26-steps-chain-rebuilt-on-windows.md",
      "sha256": None, "verification": "UNVERIFIED"}], origin="SELF_GENERATED")
rel("DEC:K26-budget-raise", "SUPPORTS", "CLM:K26:budget-overrun")

pathlib.Path(".work/kb_spec_absorb.json").write_text(
    json.dumps({"records": records, "relations": relations}, ensure_ascii=False, indent=1), encoding="utf-8")
print(f"  spec: {len(records)} records, {len(relations)} relations")
