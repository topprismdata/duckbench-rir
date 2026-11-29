#!/usr/bin/env python3
"""make_kb_spec_citations.py -- record the citation-verification result in the KB.

What the verification found (2026-11-29, .work/citation_verification.json):
  * 9 of the 10 sources Gemini cited for its advice EXIST (checked against the Crossref
    DOI registry, the OpenLibrary ISBN registry, arXiv and the Python docs) -- ZERO
    fabrications.
  * but 4 of the IDENTIFIER STRINGS Gemini gave do not resolve: 3 DOIs and 1 ISBN.
    The works are real under different identifiers.
  * 1 source (the Intel datasheet) could not be checked at all: the publisher's bot wall
    (HTTP 403). That is recorded as "not checked", NOT as "false".

The KB must say exactly that. Writing "verified" for the four unresolved identifiers
would put a false verification into the truth layer -- the very thing the policy
(DEC:KB-POLICY-01) exists to prevent.
"""
import json
import pathlib

K26 = "K26-steps-chain-rebuilt-on-windows.md"
TS = "2026-11-29T03:30:00Z"

# key -> (title, corrected identifier, identifier Gemini gave, verdict, note)
VERIFIED = [
    ("prechelt1998", "Early Stopping – But When?", "doi:10.1007/3-540-49430-8_3",
     "doi:10.1007/3-540-49406-9_6", "Prechelt 1998, LNCS 1524, p. 56 (the given DOI 404s)"),
    ("awac2020", "Accelerating Online Reinforcement Learning with Offline Datasets",
     "arXiv:2006.09359", "arXiv:2006.09359", "Nair et al. 2020 (the given id resolves)"),
    ("bendavid2010", "A theory of learning from different domains", "doi:10.1007/s10994-009-5152-4",
     "doi:10.1007/s10994-009-5152-4", "Ben-David et al. 2010, Machine Learning 79(1-2):151-175"),
    ("saltzer1975", "The Protection of Information in Computer Systems", "doi:10.1109/PROC.1975.9939",
     "doi:10.1109/PROC.1975.9939", "Saltzer & Schroeder 1975, Proc IEEE 63(9):1278-1308"),
    ("meyer1992", "Applying Design by Contract", "doi:10.1109/2.161279", "doi:10.1109/2.161279",
     "Meyer 1992, IEEE Computer 25(10):40-51 (registered title differs only in capitalization)"),
    ("demillo1978", "Hints on Test Data Selection: Help for the Practicing Programmer",
     "doi:10.1109/c-m.1978.218136", "doi:10.1109/2.351001",
     "DeMillo et al. 1978, IEEE Computer 11(4):34-41 (the given DOI 404s; the real one is c-m.1978.218136)"),
    ("parnas1972", "On the Criteria To Be Used in Decomposing Systems into Modules",
     "doi:10.21236/ad0773837", "doi:10.1145/355586.355588",
     "Parnas 1972, CACM 15(12):1053-1058 (the given DOI 404s in the registry; the work is "
     "confirmed by three title-query hits: the 1971 DTIC report, the 1972 record and the 2002 "
     "Springer reprint)"),
    ("humble2010", "Continuous Delivery", "isbn:9780321564609 (did not resolve in OpenLibrary)",
     "isbn:9780321564609", "Humble & Farley 2010 (verified by title + authors + year; the given "
     "ISBN string is not in OpenLibrary)"),
    ("pythonsignal", "signal — Set handlers for asynchronous events",
     "https://docs.python.org/3/library/signal.html", "https://docs.python.org/3/library/signal.html",
     "Python 3 documentation (fetched; the quoted section title is present)"),
]
BLOCKED = [
    ("intel_337344", "8th and 9th Generation Intel Core Processor Families Datasheet, Vol. 1, "
     "337344-005, Section 5.1.2 / 5.2", "https://www.intel.com/content/www/us/en/products/docs/"
     "processors/core/8th-9th-gen-core-datasheet-vol-1.html",
     "HTTP 403 (publisher bot wall) and a local CA failure -- NOT CHECKED. This is not evidence "
     "that the document or the claim is wrong; it means nobody has confirmed it yet."),
]

records, relations = [], []


def rec(eid, etype, label, data, refs=None, origin="SELF_GENERATED", extra=None):
    r = {"id": eid, "type": etype, "schema_version": "0.1.0", "label": label,
         "recorded_at": TS, "created_by": "agent", "origin": origin,
         "source_refs": refs if refs is not None else
         [{"kind": "REPOSITORY_FILE", "path": ".work/citation_verification.json",
           "sha256": None, "verification": "VERIFIED"}],
         "data": data}
    if extra:
        r.update(extra)
    records.append(r)
    return eid


def rel(f, r, t):
    relations.append({"from": f, "relation": r, "to": t})


# --- the verification run itself, as a resource ---
rec("LR:citations:verification", "LearningResource", "the citation verification run",
    {"resource_kind": "VERIFICATION_RUN", "artifact_ref": ".work/citation_verification.json",
     "version": "1", "origin_ref": ".work/verify_citations.py (Crossref / OpenLibrary / arXiv / "
     "the publisher pages)",
     "topic": "do the sources Gemini cited for its advice actually exist, and do the identifier "
     "strings it gave resolve?",
     "method": "fetch each source; require the title (including the subtitle) AND the author to "
     "appear in the registry metadata; when the given DOI/ISBN does not resolve, fall back to a "
     "title query in the same registry, which also reveals the correct identifier"})

# --- one LiteratureSource per verified work, with the identifier that actually resolves ---
for key, title, ident, given, note in VERIFIED:
    lit = rec(f"LIT:cite:{key}", "LiteratureSource", title,
              {"title": title, "url": ident if ident.startswith("http") else
               f"https://doi.org/{ident.split(':', 1)[1]}" if ident.startswith("doi:") else ident,
               "published_at": "as stated in the citation",
               "verified_identifier": ident,
               "identifier_as_given": given,
               "identifier_resolved": given.strip().lower() == ident.strip().lower(),
               "verification": "VERIFIED",
               "verification_note": note},
              origin="NATIVE")
    rel("LR:citations:verification", "YIELDS_KNOWLEDGE", lit)

for key, title, url, note in BLOCKED:
    lit = rec(f"LIT:cite:{key}", "LiteratureSource", title,
              {"title": title, "url": url, "published_at": "2018",
               "verification": "UNVERIFIED",
               "verification_note": note},
              origin="NATIVE")
    rel("LR:citations:verification", "YIELDS_KNOWLEDGE", lit)

# --- the finding ---
rec("CLM:K26:citations", "Claim",
    "the external advice's citations are real, but a quarter of its identifier strings do not "
    "resolve",
    {"statement": "Gemini 给出的 10 个出处里, 9 个经注册机构(Crossref / OpenLibrary / arXiv / "
                  "Python 文档)核实为真实存在, 0 个是编造的; 但它给出的标识符串有 4 个解析不了"
                  "(Prechelt 1998 的 DOI、DeMillo 1978 的 DOI、Parnas 1972 的 DOI、Humble & Farley "
                  "2010 的 ISBN)——作品本身是真的, 只是标识符不对。Intel 数据手册被出版商反爬挡住, "
                  "记为'未核实', 不能记为'假'。",
     "why_it_matters": "a citation's existence and its identifier are two different claims: a "
                        "policy that only checks 'does a source with this title exist' would have "
                        "missed that a third of the given identifiers are unresolvable",
     "measurement": ".work/verify_citations.py -> .work/citation_verification.json (9 VERIFIED, "
                    "0 NOT_FOUND, 1 UNVERIFIED_BLOCKED; 4 identifiers unresolved)",
     "scope": "the 10 sources Gemini cited in its 2026-11-28 advice, not literature in general",
     "not_a_claim": "this says nothing about whether the advice itself is correct -- only about "
                    "whether its sources exist and whether its identifiers resolve",
     "evidence_level": "SUPPORTED",
     "limitations": "covers only the 10 sources cited in the 2026-11-28 advice round; the "
                    "Intel datasheet stayed unverified because of the publisher's bot wall; a "
                    "title+author match proves the work exists, not that it says what the advice "
                    "claims it says (the quotations themselves were not checked word by word)"},
    origin="SELF_GENERATED",
    extra={"epistemic_status": "SUPPORTED"})
rel("LR:citations:verification", "YIELDS_KNOWLEDGE", "CLM:K26:citations")
for key, *_ in VERIFIED + BLOCKED:
    rel("LIT:cite:" + key, "SUPPORTS", "CLM:K26:citations")

# --- attach the corrected literature to the three EXTERNAL_ADVICE claims ---
CLAIMS = {
    "CLM:K26:rate": ["LIT:cite:prechelt1998", "LIT:cite:awac2020"],
    "CLM:K26:select": ["LIT:cite:prechelt1998"],
    "CLM:K26:interference": ["LIT:cite:benchmarks-mlt"],
}
for claim, lits in CLAIMS.items():
    for lit in lits:
        if any(r["id"] == lit for r in records):
            rel(lit, "SUPPORTS", claim)

spec = {"records": records, "relations": relations}
pathlib.Path(".work/kb_spec_citations.json").write_text(
    json.dumps(spec, ensure_ascii=False, indent=1), encoding="utf-8")
print(f"  spec: {len(records)} records, {len(relations)} relations")
