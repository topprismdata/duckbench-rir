#!/usr/bin/env python3
"""verify_citations.py -- the anti-hallucination gate for external citations.

An LLM will happily produce a citation that looks perfect (right author, right year,
right journal) and does not exist. A policy that says "external advice must cite
checkable sources" is worthless unless the sources are actually fetched and the quoted
title/sentence is found in the fetched text.

For each citation: fetch it, search the response for the expected title (and, when we
have it, the quoted sentence). Three honest outcomes:

  VERIFIED          the source was fetched AND the title was found in it
  NOT_FOUND         the source was fetched AND the title was NOT there -> the citation
                    is wrong or fabricated; it must not be recorded as truth
  UNVERIFIED_BLOCKED the fetch failed (publisher bot-wall, TLS, 403) -> we could not
                    check it. This is NOT proof of fabrication and must be recorded as
                    "not checked", never as "false".

Usage: python .work/verify_citations.py [--json out.json]
"""
from __future__ import annotations

import json
import re
import sys
import urllib.error
import urllib.parse
import urllib.request

UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36"

CITATIONS = [
    # --- the four citations absorbed from the r19 branch (2026-11-29) ---
    # Two of the identifiers as recorded pointed somewhere else or were unregistered, so
    # each of those is checked twice: once as given, once against the identifier that
    # actually resolves to the work.
    {
        "key": "henderson2018",
        "claim": "hyperparameter sensitivity and the reporting of run counts",
        "url": "https://arxiv.org/abs/1709.06560",
        "doi": "10.1609/aaai.v32i1.11694",
        "expect_title": "Deep Reinforcement Learning that Matters",
        "expect_author": "Henderson",
        "expect_year": "2018",
    },
    {
        "key": "agarwal2021_as_given",
        "claim": "the DOI as recorded in the absorbed record (must FAIL if it points elsewhere)",
        "url": "https://doi.org/10.52202/079017-0081",
        "doi": "10.52202/079017-0081",
        "expect_title": "Deep Reinforcement Learning at the Edge of the Statistical Precipice",
        "expect_author": "Agarwal",
    },
    {
        "key": "agarwal2021_arxiv",
        "claim": "the work itself, at the identifier that actually resolves",
        "url": "https://arxiv.org/abs/2108.13264",
        "expect_title": "Deep Reinforcement Learning at the Edge of the Statistical Precipice",
        "expect_author": "Agarwal",
        "expect_year": "2021",
    },
    {
        "key": "pineau2021_as_given",
        "claim": "the DOI as recorded in the absorbed record (unregistered in Crossref)",
        "url": "https://doi.org/10.5555/3546258.3546422",
        "doi": "10.5555/3546258.3546422",
        "expect_title": "Improving Reproducibility in Machine Learning Research",
        "expect_author": "Pineau",
    },
    {
        "key": "pineau2021_arxiv",
        "claim": "the work itself, at the identifier that actually resolves",
        "url": "https://arxiv.org/abs/2003.12206",
        "expect_title": "Improving Reproducibility in Machine Learning Research",
        "expect_author": "Pineau",
        "expect_year": "2021",
    },
    {
        "key": "prov_dm_2013",
        "claim": "the provenance model (entity/activity/agent/derivation)",
        "url": "https://www.w3.org/TR/prov-dm",
        "expect_title": "PROV-DM: The PROV Data Model",
    },
    {
        "key": "prechelt1998",
        "claim": "early stopping needs a validation split of its own",
        "url": "https://link.springer.com/chapter/10.1007/3-540-49406-9_6",
        "doi": "10.1007/3-540-49406-9_6",
        "expect_title": "Early Stopping – But When?",
        "expect_author": "Prechelt",
        "expect_year": "1998",
    },
    {
        "key": "intel_337344",
        "claim": "PL1/PL2/Tau define the package power envelope",
        "url": "https://www.intel.com/content/www/us/en/products/docs/processors/core/8th-9th-gen-core-datasheet-vol-1.html",
        "expect_title": "Package Power Control",
        "also": ["PL1", "PL2"],
    },
    {
        "key": "awac2020",
        "claim": "critic initialization / policy variance matter when finetuning from offline data",
        "url": "https://arxiv.org/abs/2006.09359",
        "expect_title": "Accelerating Online Reinforcement Learning with Offline Datasets",
        "expect_author": "Nair",
        "expect_year": "2020",
    },
    {
        "key": "bendavid2010",
        "claim": "uniform convergence bounds over hypothesis classes",
        "url": "https://link.springer.com/article/10.1007/s10994-009-5152-4",
        "doi": "10.1007/s10994-009-5152-4",
        "expect_title": "A theory of learning from different domains",
        "expect_author": "Ben-David",
        "expect_year": "2010",
    },
    {
        "key": "saltzer1975",
        "claim": "fail-safe defaults",
        "url": "https://ieeexplore.ieee.org/document/9939",
        "doi": "10.1109/PROC.1975.9939",
        "expect_title": "The Protection of Information in Computer Systems",
        "expect_author": "Saltzer",
        "expect_year": "1975",
    },
    {
        "key": "meyer1992",
        "claim": "design by contract: preconditions and postconditions",
        "url": "https://ieeexplore.ieee.org/document/161279",
        "doi": "10.1109/2.161279",
        "expect_title": "Applying Design by Contract",
        "expect_author": "Meyer",
        "expect_year": "1992",
    },
    {
        "key": "demillo1978",
        "claim": "the competent programmer hypothesis and the coupling effect",
        "url": "https://ieeexplore.ieee.org/document/351001",
        "doi": "10.1109/2.351001",
        "expect_title": "Hints on Test Data Selection: Help for the Practicing Programmer",
        "expect_author": "DeMillo",
        "expect_year": "1978",
    },
    {
        "key": "parnas1972",
        "claim": "criteria for decomposing systems into modules",
        "url": "https://dl.acm.org/doi/10.1145/355586.355588",
        "doi": "10.1145/355586.355588",
        "expect_title": "On the Criteria To Be Used in Decomposing Systems into Modules",
        "expect_author": "Parnas",
        "expect_year": "1972",
    },
    {
        "key": "humble2010",
        "claim": "commit-stage smoke tests in the deployment pipeline",
        "url": "https://www.oreilly.com/library/view/continuous-delivery/9781449363695/",
        "isbn": "9780321564609",
        "expect_title": "Continuous Delivery",
        "expect_author": "Humble",
        "expect_year": "2010",
    },
    {
        "key": "pythonsignal",
        "claim": "a signal handler does not run inside the low-level C handler",
        "url": "https://docs.python.org/3/library/signal.html",
        "expect_title": "signal",
        "also": ["Set handlers for asynchronous events"],
    },
]


def norm_key(s: str) -> str:
    """compare titles by their alphanumeric content: 'Applying Design by Contract' and
    "Applying 'design by contract'" are the same title."""
    return re.sub(r"[^a-z0-9]+", "", s.lower())


def match(c: dict, meta: str) -> bool:
    """A citation counts as verified only if the registry/landing page shows BOTH the
    title (including its subtitle) and the author. Matching the title alone lets a
    different paper with the same opening words pass."""
    if norm_key(c["expect_title"]) not in norm_key(meta):
        return False
    author = c.get("expect_author")
    if author and norm_key(author) not in norm_key(meta):
        return False
    return True


def crossref(doi: str, timeout: int = 30) -> tuple[str, str]:
    """DOI registry metadata. Authoritative about a work's existence and title, and not
    behind the publisher's bot wall (unlike the IEEE/ACM landing pages)."""
    url = f"https://api.crossref.org/works/{urllib.parse.quote(doi)}"
    status, text = fetch(url, timeout=timeout)
    if status != "ok":
        return status, text
    try:
        msg = json.loads(text)["message"]
    except Exception as e:  # noqa: BLE001
        return "network_error", f"unparseable crossref payload: {type(e).__name__}"
    title = " / ".join(msg.get("title") or [])
    author = msg.get("author") or []
    first = (author[0].get("family", "") if author else "")
    year = ""
    for k in ("published-print", "published-online", "issued"):
        parts = (msg.get(k) or {}).get("date-parts") or []
        if parts and parts[0]:
            year = str(parts[0][0])
            break
    return "ok", f"{title} | {first} | {year} | {msg.get('container-title', [''])[0] if msg.get('container-title') else ''}"


def crossref_by_title(title: str, timeout: int = 30) -> tuple[str, str]:
    """Title search in the DOI registry. Used when the DOI string we were given 404s:
    either the DOI is wrong (a real finding) or the registry query was transient."""
    url = "https://api.crossref.org/works?rows=3&query.bibliographic=" + urllib.parse.quote(title)
    status, text = fetch(url, timeout=timeout)
    if status != "ok":
        return status, text
    try:
        items = json.loads(text)["message"]["items"]
    except Exception as e:  # noqa: BLE001
        return "network_error", f"unparseable crossref payload: {type(e).__name__}"
    hits = []
    for it in items:
        t = " / ".join(it.get("title") or [])
        au = it.get("author") or []
        first = au[0].get("family", "") if au else ""
        yr = ""
        for k in ("published-print", "published-online", "issued"):
            parts = (it.get(k) or {}).get("date-parts") or []
            if parts and parts[0]:
                yr = str(parts[0][0])
                break
        hits.append(f"{t} | {first} | {yr} | doi:{it.get('DOI')}")
    return "ok", " ;; ".join(hits)


def openlibrary(isbn: str, timeout: int = 30) -> tuple[str, str]:
    url = f"https://openlibrary.org/api/books?bibkeys=ISBN:{isbn}&format=json&jscmd=data"
    status, text = fetch(url, timeout=timeout)
    if status != "ok":
        return status, text
    try:
        data = json.loads(text).get(f"ISBN:{isbn}", {})
    except Exception as e:  # noqa: BLE001
        return "network_error", f"unparseable openlibrary payload: {type(e).__name__}"
    if not data:
        return "not_found", "no record for this ISBN"
    authors = ", ".join(a.get("name", "") for a in data.get("authors", []))
    return "ok", f"{data.get('title', '')} | {authors} | {data.get('publish_date', '')}"


def openlibrary_by_title(title: str, timeout: int = 30) -> tuple[str, str]:
    url = "https://openlibrary.org/search.json?limit=3&title=" + urllib.parse.quote(title)
    status, text = fetch(url, timeout=timeout)
    if status != "ok":
        return status, text
    try:
        docs = json.loads(text).get("docs", [])
    except Exception as e:  # noqa: BLE001
        return "network_error", f"unparseable openlibrary payload: {type(e).__name__}"
    hits = []
    for d in docs:
        au = ", ".join(d.get("author_name") or [])
        isbns = ", ".join((d.get("isbn") or [])[:2])
        hits.append(f"{d.get('title')} | {au} | {d.get('first_publish_year')} | isbn:{isbns}")
    return "ok", " ;; ".join(hits)


def fetch(url: str, timeout: int = 30) -> tuple[str, str]:
    """-> (status, text). status in {ok, http_error, network_error}."""
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "text/html,application/xhtml+xml,*/*"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            raw = r.read(600_000)
            return "ok", raw.decode("utf-8", errors="replace")
    except urllib.error.HTTPError as e:
        return "http_error", f"HTTP {e.code}"
    except Exception as e:  # noqa: BLE001 - the reason is recorded verbatim
        return "network_error", f"{type(e).__name__}: {e}"


def norm(s: str) -> str:
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", s)).lower()


def main() -> int:
    out_path = None
    if "--json" in sys.argv:
        out_path = sys.argv[sys.argv.index("--json") + 1]
    results = []
    for c in CITATIONS:
        rec = {"key": c["key"], "claim": c["claim"], "url": c["url"]}
        # 1) the authoritative registry decides existence + title (DOI / ISBN)
        if c.get("doi"):
            st, meta = crossref(c["doi"])
            rec["registry"] = f"crossref:{c['doi']}"
        elif c.get("isbn"):
            st, meta = openlibrary(c["isbn"])
            rec["registry"] = f"openlibrary:{c['isbn']}"
        else:
            st, meta = None, None
        if st is not None:
            rec["registry_status"] = st
            rec["registry_meta"] = meta[:300]
            if st == "ok" and match(c, meta):
                rec["verdict"] = "VERIFIED"
                rec["detail"] = "registry metadata matches"
                results.append(rec)
                print(f"  {rec['verdict']:<20} {c['key']:<18} {rec['detail']}")
                continue
            if st == "ok":
                rec["verdict"] = "NOT_FOUND"
                rec["detail"] = f"registry title differs: {meta[:120]}"
                results.append(rec)
                print(f"  {rec['verdict']:<20} {c['key']:<18} {rec['detail']}")
                continue
            # the registry lookup failed (404/403/timeout): fall back to a title query,
            # which also tells us whether the DOI we were given was simply wrong
            if c.get("doi"):
                st2, meta2 = crossref_by_title(c["expect_title"])
                rec["registry_title_query"] = meta2[:400]
                if st2 == "ok":
                    ok = any(match(c, h) for h in meta2.split(" ;; "))
                    rec["verdict"] = "VERIFIED" if ok else "NOT_FOUND"
                    rec["detail"] = ("found by title query (the DOI string we were given did "
                                     "not resolve)" if ok else "not found by title query either")
                    rec["doi_given"] = c["doi"]
                    results.append(rec)
                    print(f"  {rec['verdict']:<20} {c['key']:<18} {rec['detail']}")
                    continue
            if c.get("isbn"):
                st2, meta2 = openlibrary_by_title(c["expect_title"])
                rec["registry_title_query"] = meta2[:400]
                if st2 == "ok":
                    ok = any(match(c, h) for h in meta2.split(" ;; "))
                    rec["verdict"] = "VERIFIED" if ok else "NOT_FOUND"
                    rec["detail"] = ("found by title query (the ISBN we were given did not "
                                     "resolve)" if ok else "not found by title query either")
                    rec["isbn_given"] = c["isbn"]
                    results.append(rec)
                    print(f"  {rec['verdict']:<20} {c['key']:<18} {rec['detail']}")
                    continue
        # 2) fall back to the landing page (for sources with no registry)
        status, text = fetch(c["url"])
        rec["fetch"] = status
        if status != "ok":
            rec["verdict"] = "UNVERIFIED_BLOCKED"
            rec["detail"] = text[:200]
        else:
            hay = norm(text)
            title_ok = norm_key(c["expect_title"]) in norm_key(hay)
            author_ok = not c.get("expect_author") or norm_key(c["expect_author"]) in norm_key(hay)
            also_ok = [a for a in c.get("also", []) if norm_key(a) in norm_key(hay)]
            rec["title_found"] = title_ok
            rec["author_found"] = author_ok
            rec["also_found"] = also_ok
            rec["verdict"] = "VERIFIED" if (title_ok and author_ok) else "NOT_FOUND"
            rec["detail"] = (f"title {'found' if title_ok else 'MISSING'}; "
                             f"also found {also_ok if also_ok else 'none'}")
        results.append(rec)
        print(f"  {rec['verdict']:<20} {c['key']:<18} {rec['detail']}")
    if out_path:
        with open(out_path, "w", encoding="utf-8") as f:
            json.dump(results, f, ensure_ascii=False, indent=1)
        print(f"  -> {out_path}")
    bad = [r for r in results if r["verdict"] == "NOT_FOUND"]
    print(f"  VERIFIED={sum(1 for r in results if r['verdict'] == 'VERIFIED')} "
          f"BLOCKED={sum(1 for r in results if r['verdict'] == 'UNVERIFIED_BLOCKED')} "
          f"NOT_FOUND={len(bad)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
