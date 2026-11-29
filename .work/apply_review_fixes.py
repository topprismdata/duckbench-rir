"""Apply the fixes the review surfaced:

1. the four absorbed citations get the provenance of the check that ACTUALLY ran
   (scripts/kb/verify_citations.py, 2026-11-29) plus its machine verdicts;
2. the raw Gemini answer is renamed so the filename matches its content;
3. the 2050-vs-3100 budget-cap clash is written into the absorbed FACT-CONFLICT-LEDGER
   (the first real use of the ledger we just took over).
"""
import json, pathlib, hashlib

ROOT = pathlib.Path(".")
NL = chr(10)

# ---------- 1. citation provenance ----------
VERDICTS = {
 "LIT:henderson2018": {"key": "henderson2018", "verdict": "VERIFIED",
   "detail": "registry metadata matches (Crossref: title, first author, year)"},
 "LIT:agarwal2021": {"key": "agarwal2021_as_given / agarwal2021_arxiv",
   "verdict": "NOT_FOUND (as given) / VERIFIED (as arXiv:2108.13264)",
   "detail": "the DOI as recorded resolves to 'Using Unity to Help Solve Reinforcement Learning' "
             "(Brennan 2024) -- the work is real, the identifier was wrong; arXiv:2108.13264 title found"},
 "LIT:pineau2021": {"key": "pineau2021_as_given / pineau2021_arxiv",
   "verdict": "NOT_FOUND (as given) / VERIFIED (as arXiv:2003.12206)",
   "detail": "the DOI as recorded is not registered and the title query did not find it either; "
             "arXiv:2003.12206 title found"},
 "LIT:prov-dm2013": {"key": "prov_dm_2013", "verdict": "UNVERIFIED_BLOCKED (HTTP 403)",
   "detail": "the standing gate could not fetch w3.org (403) -- 'not checked', never 'false'; an inline "
             "fetch of the same URL on the same day did match the <title> 'PROV-DM: The PROV Data Model'"},
}
kbp = pathlib.Path("kb/data/knowledge.jsonl")
rows = [json.loads(l) for l in kbp.read_text(encoding="utf-8").splitlines() if l.strip()]
for r in rows:
    v = VERDICTS.get(r.get("id"))
    if not v:
        continue
    d = r.setdefault("data", {})
    d["independently_checked_by"] = ("scripts/kb/verify_citations.py (the standing gate), run 2026-11-29; "
                                     "raw results in .work/citation_verification_2026-11-29.json")
    d["independent_check_verdict"] = v["verdict"]
    d["independent_check_detail"] = v["detail"]
    d["independent_check_keys"] = v["key"]
    d["independent_check_at"] = "2026-11-29"
    print(f"  {r['id']}: {v['verdict']}")
kbp.write_text(NL.join(json.dumps(r, ensure_ascii=False) for r in rows) + NL, encoding="utf-8")

# ---------- 2. rename the raw Gemini answer ----------
old = pathlib.Path("papers/experiments/m0m1m2e/plans/E_gpt_raw_v2.txt")
new = pathlib.Path("papers/experiments/m0m1m2e/plans/E_gemini_raw_v2.txt")
if old.exists():
    old.rename(new)
    print("  重命名 E_gpt_raw_v2.txt -> E_gemini_raw_v2.txt（内容来自 Gemini，不是 GPT）")

# ---------- 3. the budget-cap clash into the absorbed conflict ledger ----------
clp = pathlib.Path("r19/FACT-CONFLICT-LEDGER.jsonl")
cl = [json.loads(l) for l in clp.read_text(encoding="utf-8").splitlines() if l.strip()]
ids = {c.get("conflict_id") for c in cl}
nid = f"FACT-{len(cl) + 1:02d}"
while nid in ids:
    nid = f"FACT-{int(nid.split('-')[1]) + 1:02d}"
entry = {
  "conflict_id": nid,
  "type": "BUDGET_CAP_CONFLICT",
  "subject": "duck-rl training budget cap",
  "claims": [
    {"value": "2050.0",
     "source": "DEC:K26-budget-raise / duck-rl/budget.json (raised 2026-11-29 by the project owner's ruling)",
     "attempt_id": None},
    {"value": "3100.0",
     "source": "feature/sprint-chain-r11 commit 6682f16 'kb: budget raised to 3100 min (L0)'",
     "attempt_id": None},
  ],
  "status": "RESOLVED_IN_FAVOUR_OF_THE_OWNER",
  "resolution": "2050 stands (the owner's decision on 2026-11-29 after being shown the ledger total of "
                "2004.78 min); 3100 was not taken. The ledger was reconciled first: 168 -> 169 entries "
                "(one new entry r31_cal, 1.81 min), nothing lost, total 2006.59 min against the 2050 cap.",
  "notes": "OPEN QUESTION FOR THE OWNER: the 3100 raise cites authority 'L0'. Whether L0 is the project "
           "owner was never confirmed, so that raise was treated as unauthorised and reverted. If L0 *is* "
           "the owner, the cap decision must be re-taken explicitly. Contract gap that made this possible: "
           "the gates validate a single segment's plan, never the cumulative ledger, so an agent can raise "
           "the cap it is measured against.",
}
cl.append(entry)
clp.write_text(NL.join(json.dumps(c, ensure_ascii=False) for c in cl) + NL, encoding="utf-8")
print(f"  FACT-CONFLICT-LEDGER: 追加 {nid}（2050 vs 3100），并把 'L0 是谁' 记为待用户确认的问题")
