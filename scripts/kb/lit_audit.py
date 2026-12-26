#!/usr/bin/env python3
"""lit_audit.py -- online literature verification (D7) and missing-paper
discovery (D8) core (kb audit v2).

Re-checks every LiteratureSource record against the OpenAlex index and returns
an honest verdict per record. All HTTP goes through one injectable transport
callable (citeverify pattern), so offline tests never touch the network.
Online default transport = PyalexTransport (pyalex==0.21, lazily imported;
install with `python3 -m pip install pyalex`; the key is set on pyalex.config
per spec s3), stdlib http_transport is the explicit fallback
(--transport stdlib), and --offline-replay drives everything through the
fixture StubTransport. The real transports apply a politeness delay before
each HTTP call (POLITE_DELAY_S default, env LIT_AUDIT_DELAY overrides, 0
disables) and bounded-retry retryable failures -- HTTP 429/5xx and transport
exceptions, MAX_RETRIES extra attempts with RETRY_BACKOFF_S between them
(env LIT_AUDIT_RETRY_BACKOFF); 403/404 and other terminal statuses never
retry. Missing pyalex prints
"pyalex not installed: python3 -m pip install pyalex" and exits 2;
LIT_AUDIT_FORCE_NO_PYALEX=1 forces that same path for tests. Module import
stays stdlib-only.

Verdict taxonomy (spec 5.2, honest classification -- a fetch failure is NOT
evidence of a fabricated citation):

  VERIFIED          indexed record found, normalized title equal, and any known
                    year (|delta| <= 1) / author surname overlap agrees
  METADATA_MISMATCH record exists but a field conflicts (title not normalized-
                    equal, year delta > 1, or zero author surname overlap)
  NOT_FOUND         index answered normally but nothing matches
  BLOCKED           network failure / 429 / 5xx / transport error / bad payload
                    -- operational, never counted as a wrong citation
  BAD_KEY           API key rejected (HTTP 403 / "invalid api key") -- fix the
                    key and rerun; distinct from BLOCKED
  NO_INDEX          not academic literature (official docs, vendor manuals,
                    ISBN books) -- not applicable to a scholarly index; neither
                    pass nor fail

discover_missing() adds the D8 leg: citation snowball around the resolvable
records plus a frozen topic query set (DISCOVERY_QUERIES), returning ranked
out-of-library candidates for human adjudication.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.request
from pathlib import Path
from typing import Callable
from urllib.parse import urlencode, urlsplit

SCHEMA_VERSION = "lit-audit-0.1.0"

# transport(url, params) -> (http_status, json_body_or_None). Query-string
# fragments travel in params (including api_key when configured), never stored
# on returned works.
Transport = Callable[[str, dict], tuple[int, dict | None]]

# Hosts that are official documentation / vendor manuals / ISBN-style refs,
# i.e. not scholarly literature. This exact list is the controller interface;
# university-hosted PDFs (people.eecs.berkeley.edu) deliberately stay
# verifiable. The "isbn:" entry documents the bare-isbn case, which has no
# parseable host and is caught by the scheme/substring checks below.
NON_ACADEMIC_HOSTS = {"www.w3.org", "docs.python.org", "www.intel.com", "isbn:"}

# Schemes that still denote academic identifiers when they appear in data.url
# ("arXiv:2006.09359", "doi:10.1109/..."); any other non-http(s) scheme is
# non-academic (isbn:, file:, ftp: ...).
ACADEMIC_SCHEMES = {"http", "https", "arxiv", "doi"}

VERDICTS = ("VERIFIED", "METADATA_MISMATCH", "NOT_FOUND", "BLOCKED", "BAD_KEY", "NO_INDEX")

_DATA_FILES = ("domain", "assets", "experiments", "evaluations", "knowledge", "learning")

# ---------- normalization ----------

_ARXIV_PREFIX = re.compile(r"^arxiv:\s*(\S+)$", re.IGNORECASE)
_ARXIV_BARE = re.compile(r"^\d{4}\.\d{4,5}$")
_ARXIV_URL = re.compile(r"arxiv\.org/(?:abs|pdf)/([^\s/?#]+)", re.IGNORECASE)
_URL_DOI = re.compile(r"doi\.org/(10\.\S+)", re.IGNORECASE)
_DOI_SHAPE = re.compile(r"^10\.\d{4,9}/\S+$")
_DOI_PREFIX = re.compile(r"^(https?://(?:dx\.)?doi\.org/|doi:)", re.IGNORECASE)


def normalize_title(s: str) -> str:
    """Lowercase and keep only a-z0-9 ('Applying Design by-Contract!' and
    "Applying 'design by contract'" normalize to the same key)."""
    return re.sub(r"[^a-z0-9]+", "", (s or "").lower())


def normalize_doi(s: str) -> str:
    """Lowercase; strip https://doi.org/, http://dx.doi.org/ and doi: prefixes
    and surrounding whitespace."""
    t = (s or "").strip()
    t = _DOI_PREFIX.sub("", t)
    return t.strip().lower()


def matches_title(a: str, b: str) -> bool:
    """Normalized-equality only. NO substring/containment pass: a record whose
    title merely contains the query is exactly the fabrication shape."""
    na, nb = normalize_title(a), normalize_title(b)
    return bool(na) and na == nb


def parse_year(value) -> int | None:
    """First 4-digit year in published_at ('2018-07' -> 2018);
    'as stated in the citation' -> None."""
    if value is None:
        return None
    m = re.search(r"\d{4}", str(value))
    return int(m.group(0)) if m else None


def _surname(name: str) -> str:
    tokens = [t for t in re.split(r"\s+", str(name).strip()) if t]
    return tokens[-1].casefold() if tokens else ""


def author_overlap(expected: list[str], got: list[str]) -> bool | None:
    """True if any expected surname appears as a token in any got entry
    (token membership, not exact-list equality); None when either side is
    empty/unknowable (unknown never punishes a verdict)."""
    expected = [e for e in (expected or []) if str(e).strip()]
    got = [g for g in (got or []) if str(g).strip()]
    if not expected or not got:
        return None
    surnames = {_surname(e) for e in expected} - {""}
    if not surnames:
        return None
    got_tokens: set[str] = set()
    for g in got:
        got_tokens.update(t.casefold() for t in re.split(r"\s+", str(g).strip()) if t)
    return bool(surnames & got_tokens)


# ---------- identifier extraction ----------

def _arxiv_from_text(text: str) -> str | None:
    t = (text or "").strip()
    m = _ARXIV_PREFIX.match(t)
    if m:
        return m.group(1).rstrip(".,;")
    if _ARXIV_BARE.match(t):
        return t
    return None


def _doi_from_text(text: str) -> str | None:
    d = normalize_doi(text)
    return d if _DOI_SHAPE.match(d) else None


def extract_identifier(rec: dict) -> dict | None:
    """-> {"kind": "doi"|"arxiv"|"title", "value": str} or None.

    Order: data.verified_identifier (multi-valued "arXiv:...; doi:..." -- arxiv
    preferred over doi regardless of order; bare "10.x/y" DOIs recognized), then
    data.doi, then data.url ("arxiv.org/abs/<id>", bare "arXiv:<id>",
    "doi.org/<doi>"), else data.title as a title-search query.
    """
    data = rec.get("data") or {}
    vi = data.get("verified_identifier")
    if isinstance(vi, str) and vi.strip():
        parts = [p.strip() for p in vi.split(";") if p.strip()]
        for p in parts:
            a = _arxiv_from_text(p)
            if a:
                return {"kind": "arxiv", "value": a}
        for p in parts:
            d = _doi_from_text(p)
            if d:
                return {"kind": "doi", "value": d}
    doi = data.get("doi")
    if isinstance(doi, str) and doi.strip():
        d = normalize_doi(doi)
        if d:
            return {"kind": "doi", "value": d}
    url = data.get("url")
    if isinstance(url, str) and url.strip():
        u = url.strip()
        a = _arxiv_from_text(u)
        if a:
            return {"kind": "arxiv", "value": a}
        m = _ARXIV_URL.search(u)
        if m:
            value = m.group(1)
            if value.lower().endswith(".pdf"):
                value = value[:-4]
            return {"kind": "arxiv", "value": value}
        m = _URL_DOI.search(u)
        if m:
            d = normalize_doi(m.group(1).rstrip(".,;"))
            if d:
                return {"kind": "doi", "value": d}
    title = data.get("title")
    if isinstance(title, str) and title.strip():
        return {"kind": "title", "value": title.strip()}
    return None


def is_non_academic(rec: dict) -> bool:
    """True for references a scholarly index cannot verify: official docs /
    vendor manuals (NON_ACADEMIC_HOSTS), ISBN book refs, and any url whose
    scheme is not http(s) (bare "isbn:...", "file:", "ftp:") -- with the
    exception of the academic identifier schemes in ACADEMIC_SCHEMES."""
    data = rec.get("data") or {}
    for raw in (data.get("verified_identifier"), data.get("doi")):
        if isinstance(raw, str) and raw.strip().lower().startswith("isbn:"):
            return True
    url = data.get("url")
    if not isinstance(url, str) or not url.strip():
        return False
    u = url.strip()
    if "isbn:" in u.lower():
        return True
    scheme = urlsplit(u).scheme.lower()
    if scheme and scheme not in ACADEMIC_SCHEMES:
        return True
    host = (urlsplit(u).hostname or "").lower()
    return host in NON_ACADEMIC_HOSTS


# ---------- transport-injected fetcher ----------

class FetchError(Exception):
    """Network/operational failure (429, 5xx, transport error, bad payload)."""

    def __init__(self, message: str = "", status: int = 0):
        super().__init__(message)
        self.status = status
        self.message = message


class BadKeyError(FetchError):
    """The API key was rejected (HTTP 403 / "invalid api key") -- fix the key."""


def _normalize_work(w) -> dict | None:
    """Tolerant projection of an OpenAlex work payload onto the normalized
    shape consumed by verify_lit; missing fields degrade to empty/None, not
    errors."""
    if not isinstance(w, dict):
        return None
    doi = normalize_doi(str(w.get("doi") or ""))
    authors: list[str] = []
    for a in w.get("authorships") or []:
        if not isinstance(a, dict):
            continue
        author = a.get("author") or {}
        name = (author.get("display_name") if isinstance(author, dict) else None) \
            or a.get("raw_author_name") or ""
        if name:
            authors.append(str(name))
    venue = None
    loc = w.get("primary_location") or {}
    src = loc.get("source") if isinstance(loc, dict) else None
    if isinstance(src, dict):
        venue = src.get("display_name")
    if not venue and isinstance(loc, dict):
        venue = loc.get("display_name")
    if not venue:
        hv = w.get("host_venue") or {}
        if isinstance(hv, dict):
            venue = hv.get("display_name")
    try:
        year = int(w["publication_year"]) if w.get("publication_year") is not None else None
    except (TypeError, ValueError):
        year = None
    try:
        cited_by = int(w.get("cited_by_count") or 0)
    except (TypeError, ValueError):
        cited_by = 0
    refs = [str(r).lower() for r in (w.get("referenced_works") or []) if r]
    return {
        "openalex_id": str(w.get("id") or ""),
        "doi": doi or None,
        "title": str(w.get("title") or w.get("display_name") or ""),
        "year": year,
        "authors": authors,
        "venue": str(venue) if venue else None,
        "referenced_works": refs,
        "cited_by_count": cited_by,
    }


class TransportFetcher:
    """Fetcher over the OpenAlex REST API with an injected transport; no
    network at import time and none in tests. api_key, when set, is passed as a
    request param and never stored on returned work dicts."""

    BASE = "https://api.openalex.org"

    def __init__(self, transport: Transport, api_key: str | None = None):
        self.transport = transport
        self.api_key = api_key

    def _request(self, url: str, params: dict) -> dict | None:
        """-> body dict, or None only for HTTP 404. Raises BadKeyError on 403 /
        "invalid api key" bodies, FetchError on 429/5xx/transport errors.
        Bounded retry (design s3 有界重试): HTTP 429/5xx and transport
        exceptions are retried up to MAX_RETRIES extra attempts (RETRY_BACKOFF_S
        between attempts, env-overridable); 403/404 and other terminal statuses
        raise immediately. Error messages keep their api_key redaction."""
        if self.api_key:
            params = dict(params, api_key=self.api_key)
        last: FetchError | None = None
        last_cause: Exception | None = None
        for attempt in range(1 + MAX_RETRIES):
            if attempt:
                _retry_backoff()
            try:
                status, body = self.transport(url, params)
            except Exception as e:  # transport may raise anything -> honest BLOCKED
                # redact any api_key=... the transport error text may carry
                last = FetchError(f"transport failed: {type(e).__name__}: "
                                  f"{redact_api_key(str(e))}")
                last_cause = e
                continue
            blob = json.dumps(body, sort_keys=True, default=str).lower() if body else ""
            if status == 403 or "invalid api key" in blob:
                raise BadKeyError(f"API key rejected (HTTP {status or 403})", status=status or 403)
            if status == 404:
                return None
            if status == 429 or status >= 500:
                last = FetchError(f"HTTP {status} from OpenAlex", status=status)
                continue
            if status != 200:
                raise FetchError(f"unexpected HTTP {status} from OpenAlex", status=status)
            if not isinstance(body, dict):
                raise FetchError("OpenAlex returned an unparseable body")
            return body
        assert last is not None  # the loop only exhausts via `continue` above
        if last_cause is not None:
            raise last from last_cause
        raise last

    def lookup(self, kind: str, value: str) -> dict | None:
        """-> normalized work dict or None (not found). kind in
        {"doi", "arxiv", "title"}."""
        value = (value or "").strip()
        if kind == "doi":
            body = self._request(f"{self.BASE}/works/https://doi.org/{value}", {})
            return None if body is None else _normalize_work(body)
        if kind == "arxiv":
            body = self._request(self.BASE + "/works", {"filter": f"doi:10.48550/arXiv.{value}"})
            if body is None:
                return None
            results = body.get("results") or []
            return _normalize_work(results[0]) if results else None
        if kind == "title":
            body = self._request(self.BASE + "/works", {"search": value, "per-page": "3"})
            if body is None:
                return None
            for w in body.get("results") or []:
                nw = _normalize_work(w)
                if nw and matches_title(value, nw.get("title") or ""):
                    return nw
            return None
        raise ValueError(f"unknown lookup kind: {kind!r}")

    def cited_by(self, openalex_id: str, per_page: int = 50) -> list[dict]:
        """Works citing openalex_id (bare or full id), strongest-cited first.
        Same transport / api_key / 403-vs-operational semantics as _request."""
        body = self._request(self.BASE + "/works", {
            "filter": f"cites:{_bare_openalex_id(openalex_id)}",
            "per-page": str(per_page),
            "sort": "cited_by_count:desc",
        })
        if body is None:
            return []
        return [w for w in (_normalize_work(x) for x in body.get("results") or []) if w]

    def search(self, query: str, per_page: int = 10) -> list[dict]:
        """OpenAlex full-text search results as normalized works."""
        body = self._request(self.BASE + "/works",
                             {"search": query, "per-page": str(per_page)})
        if body is None:
            return []
        return [w for w in (_normalize_work(x) for x in body.get("results") or []) if w]

    def get_work(self, openalex_id: str) -> dict | None:
        """Single work by id (bare or full); None when it does not exist (404)."""
        body = self._request(f"{self.BASE}/works/{_bare_openalex_id(openalex_id)}", {})
        return None if body is None else _normalize_work(body)


def _fetch_work(fetcher, kind: str, value: str) -> dict | None:
    """Prefer fetcher.lookup(kind, value) (TransportFetcher, Task 3/4); a plain
    callable fetcher(kind, value) (spec 5.1 Fetcher sketch) still works."""
    lookup = getattr(fetcher, "lookup", None)
    if callable(lookup):
        return lookup(kind, value)
    return fetcher(kind, value)


# ---------- verification ----------

def verify_lit(rec: dict, fetcher) -> dict:
    """Verify one LiteratureSource record. Verdict order: NO_INDEX (non
    academic) -> BAD_KEY (key rejected) -> BLOCKED (fetch failed) -> NOT_FOUND
    -> METADATA_MISMATCH (title not equal / year delta > 1 / zero author
    overlap) -> VERIFIED. Unparseable/absent fields are "unknown" and never
    punish the verdict."""
    data = rec.get("data") or {}
    checks = {"title": "unknown", "authors": "unknown", "year": "unknown"}
    result = {
        "id": rec.get("id") or "",
        "verdict": "",
        "matched_work": None,
        "field_checks": checks,
        "evidence": {"identifier_used": None, "source": "openalex"},
    }
    if is_non_academic(rec):
        result["verdict"] = "NO_INDEX"
        return result
    ident = extract_identifier(rec)
    if ident is None:  # nothing queryable at all -> the index cannot confirm it
        result["verdict"] = "NOT_FOUND"
        return result
    result["evidence"]["identifier_used"] = ident["value"]
    try:
        work = _fetch_work(fetcher, ident["kind"], ident["value"])
    except BadKeyError:
        result["verdict"] = "BAD_KEY"
        return result
    except Exception:  # FetchError or any failure -> honest BLOCKED, never "fake"
        result["verdict"] = "BLOCKED"
        return result
    if work is None:
        result["verdict"] = "NOT_FOUND"
        return result

    result["matched_work"] = work
    exp_title = str(data.get("title") or "").strip()
    if exp_title:
        checks["title"] = "ok" if matches_title(exp_title, str(work.get("title") or "")) else "mismatch"
    exp_year = parse_year(data.get("published_at"))
    got_year = work.get("year")
    if exp_year is not None and got_year is not None:
        checks["year"] = "ok" if abs(exp_year - got_year) <= 1 else "mismatch"
    exp_authors = data.get("authors")
    if not isinstance(exp_authors, list):
        exp_authors = []
    overlap = author_overlap(exp_authors, work.get("authors") or [])
    if overlap is not None:
        checks["authors"] = "ok" if overlap else "mismatch"

    if checks["title"] == "mismatch" or checks["year"] == "mismatch" or overlap is False:
        result["verdict"] = "METADATA_MISMATCH"
    else:
        result["verdict"] = "VERIFIED"
    return result


def verify_all(lits: list[dict], fetcher) -> list[dict]:
    """Verify every record; results sorted by id, fully deterministic."""
    results = [verify_lit(rec, fetcher) for rec in lits]
    results.sort(key=lambda r: r.get("id") or "")
    return results


def build_report(lits: list[dict], results: list[dict], coverage_extra: dict | None = None) -> dict:
    """Deterministic report dict (no timestamps; write with sort_keys=True).
    coverage.fields_checkable counts KB records where each field exists and is
    parseable -- i.e. how many records each online check could actually judge."""
    counts = {v: 0 for v in VERDICTS}
    for r in results:
        counts[r["verdict"]] += 1

    def data_of(rec: dict) -> dict:
        return rec.get("data") or {}

    coverage = {
        "fields_checkable": {
            "title": sum(1 for r in lits if str(data_of(r).get("title") or "").strip()),
            "authors": sum(1 for r in lits
                           if isinstance(data_of(r).get("authors"), list)
                           and [a for a in data_of(r)["authors"] if str(a).strip()]),
            "year": sum(1 for r in lits if parse_year(data_of(r).get("published_at")) is not None),
        },
        "no_index": counts["NO_INDEX"],
        "blocked": counts["BLOCKED"],
    }
    if coverage_extra:
        coverage.update(coverage_extra)
    return {
        "schema_version": SCHEMA_VERSION,
        "counts": counts,
        "coverage": coverage,
        "results": sorted(results, key=lambda r: r.get("id") or ""),
    }


def load_lits(root: Path) -> list[dict]:
    """All LiteratureSource records (id, data, source_refs) across the kb data
    shards; missing files are skipped, output sorted by id. Read-only."""
    root = Path(root)
    out: list[dict] = []
    for name in _DATA_FILES:
        path = root / "kb" / "data" / f"{name}.jsonl"
        if not path.exists():
            continue
        for line in path.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if not line:
                continue
            rec = json.loads(line)
            if rec.get("type") != "LiteratureSource":
                continue
            out.append({
                "id": rec.get("id"),
                "data": rec.get("data") or {},
                "source_refs": rec.get("source_refs") or [],
            })
    out.sort(key=lambda r: r.get("id") or "")
    return out


# ---------- D8 missing-paper discovery ----------

# Frozen D8 query set: one English phrase per K58 s4 baseline topic (PPO /
# reproducibility / parallel RL / sim-to-real / domain randomization / time
# limits / reward shaping / MuJoCo). Controller decision (design s9.3): D8 only
# searches these phrases; it never edits the K58 s4 table.
DISCOVERY_QUERIES = [
    "proximal policy optimization",
    "reproducibility reinforcement learning",
    "massively parallel deep reinforcement learning",
    "sim-to-real transfer reinforcement learning",
    "domain randomization",
    "time limits reinforcement learning",
    "reward shaping",
    "mujoco physics engine",
]

_OPENALEX_ID_PREFIX = re.compile(r"^https?://openalex\.org/", re.IGNORECASE)

# Request budget (controller decision): backward resolves at most this many
# referenced_works per seed via get_work. The ids themselves come free in the
# seed response; the per-work metadata does not (one production request each).
MAX_BACKWARD_RESOLVE = 10


def _bare_openalex_id(oid: str) -> str:
    """'https://openalex.org/W2158782408' -> 'W2158782408'; anything else
    (already-bare ids) passes through stripped."""
    return _OPENALEX_ID_PREFIX.sub("", (oid or "").strip())


def _seed_key(openalex_id: str) -> str:
    """Case-insensitive bare id for seed-membership comparisons (Task 2's
    normalizer lowercases referenced_works but keeps work ids verbatim)."""
    return _bare_openalex_id(openalex_id).upper()


def _lit_doi_keys(rec: dict) -> set[str]:
    """Every normalized DOI key a LiteratureSource record itself carries:
    data.doi, doi: parts of data.verified_identifier, doi.org URLs in data.url."""
    data = rec.get("data") or {}
    keys: set[str] = set()
    doi = data.get("doi")
    if isinstance(doi, str) and doi.strip():
        keys.add(normalize_doi(doi))
    vi = data.get("verified_identifier")
    if isinstance(vi, str) and vi.strip():
        for part in vi.split(";"):
            d = _doi_from_text(part)
            if d:
                keys.add(d)
    url = data.get("url")
    if isinstance(url, str) and url.strip():
        m = _URL_DOI.search(url)
        if m:
            d = normalize_doi(m.group(1).rstrip(".,;"))
            if d:
                keys.add(d)
    keys.discard("")
    return keys


def discover_missing(lits: list[dict], fetcher,
                     queries: list[str] = DISCOVERY_QUERIES, max_forward: int = 50,
                     max_per_query: int = 10, max_candidates: int = 20,
                     max_backward_resolve: int = MAX_BACKWARD_RESOLVE) -> dict:
    """D8 citation-snowball + query discovery (design 5.1/5.3). Resolve seeds,
    then score out-of-library works by connections: backward = the seed
    response's referenced_works (metadata resolved via get_work, capped at
    max_backward_resolve per seed -- request-budget decision), forward = one
    cites:<id> page per seed (per-page min(50, max_forward)), plus hits of the
    topic queries (max_per_query each). Candidates already in the library are
    excluded by openalex id, normalized DOI, and normalized title (seed works
    plus every LIT's own DOI/title keys). Deterministic: same lits + same
    canned fetcher -> identical dict. BadKeyError propagates (operational: fix
    the key); FetchError only costs the individual seed or leg, never the run.
    Candidates are reported for human adjudication, never auto-inserted."""
    queries = list(queries)
    skipped = 0
    seed_works: dict[str, dict] = {}  # _seed_key -> first resolved seed work

    # 1. resolve seeds: any LIT whose identifier resolves to a work with an
    #    OpenAlex id
    for rec in lits:
        if is_non_academic(rec):
            skipped += 1
            continue
        ident = extract_identifier(rec)
        if ident is None:
            skipped += 1
            continue
        try:
            work = _fetch_work(fetcher, ident["kind"], ident["value"])
        except BadKeyError:
            raise
        except Exception:  # FetchError or anything else -> this seed is skipped
            skipped += 1
            continue
        if not isinstance(work, dict) or not work.get("openalex_id"):
            skipped += 1
            continue
        key = _seed_key(work["openalex_id"])
        if key not in seed_works:
            seed_works[key] = work

    # 2. "already in library" sets: every resolved seed work plus every LIT's
    #    own DOI/title keys (skipped/unresolvable LITs still guard the library)
    existing_dois: set[str] = set()
    existing_titles: set[str] = set()
    for work in seed_works.values():
        if work.get("doi"):
            existing_dois.add(normalize_doi(str(work["doi"])))
        if work.get("title"):
            existing_titles.add(normalize_title(str(work["title"])))
    for rec in lits:
        existing_dois.update(_lit_doi_keys(rec))
        t = normalize_title(str((rec.get("data") or {}).get("title") or ""))
        if t:
            existing_titles.add(t)

    candidates: dict[str, dict] = {}  # dedupe key -> accumulator

    def add_candidate(work, kind: str, value) -> None:
        if not isinstance(work, dict):
            return
        doi_key = normalize_doi(str(work.get("doi") or ""))
        title_key = normalize_title(str(work.get("title") or ""))
        dedupe = doi_key or title_key
        if not dedupe:
            return  # unidentifiable work: cannot dedupe, cannot report usefully
        if _seed_key(work.get("openalex_id") or "") in seed_works:
            return
        if doi_key and doi_key in existing_dois:
            return
        if title_key and title_key in existing_titles:
            return
        entry = candidates.get(dedupe)
        if entry is None:
            entry = {"openalex_id": str(work.get("openalex_id") or ""),
                     "title": str(work.get("title") or ""),
                     "year": work.get("year"),
                     "doi": work.get("doi"),
                     "score": 0,
                     "_counts": {}}
            candidates[dedupe] = entry
        entry["score"] += 1
        if kind == "query":
            hits = entry["_counts"].setdefault("query", [])
            if value not in hits:
                hits.append(value)
        else:
            entry["_counts"][kind] = entry["_counts"].get(kind, 0) + 1

    # 3. backward: referenced_works come free in the seed response; resolving
    #    their metadata costs one request each, hence the cap
    for work in seed_works.values():
        refs = [r for r in (work.get("referenced_works") or []) if r]
        for ref in refs[:max_backward_resolve]:
            try:
                rw = fetcher.get_work(ref)
            except BadKeyError:
                raise
            except Exception:
                continue
            add_candidate(rw, "backward", 1)

    # 4. forward: one cites:<id> list call per seed, page capped at max_forward
    for work in seed_works.values():
        try:
            forward = fetcher.cited_by(work["openalex_id"],
                                       per_page=min(50, max_forward))
        except BadKeyError:
            raise
        except Exception:
            forward = []
        for w in forward:
            add_candidate(w, "forward", 1)

    # 5. topic queries (frozen DISCOVERY_QUERIES unless the caller overrides)
    for q in queries:
        try:
            results = fetcher.search(q, per_page=max_per_query)
        except BadKeyError:
            raise
        except Exception:
            results = []
        for w in results:
            add_candidate(w, "query", q)

    # 6. deterministic flatten + rank
    out: list[dict] = []
    for entry in candidates.values():
        counts = entry["_counts"]
        parts: list[str] = []
        for kind in sorted(counts):  # backward < forward < query, fixed order
            if kind == "query":
                parts.extend(f"query:{q}" for q in sorted(counts[kind]))
            else:
                parts.append(f"{kind}:{counts[kind]}")
        out.append({"openalex_id": entry["openalex_id"],
                    "title": entry["title"],
                    "year": entry["year"],
                    "doi": entry["doi"],
                    "reason": "; ".join(parts),
                    "score": entry["score"]})
    out.sort(key=lambda c: (-c["score"], normalize_title(c["title"]),
                            c["openalex_id"]))
    return {
        "seed_count": len(seed_works),
        "queries": queries,
        "candidates": out[:max_candidates],
        "skipped_seeds": skipped,
    }

# ---------- CLI (Task 4): real transport, key hygiene, standing gate, replay ----------

# Politeness delay before each REAL HTTP call (design s3 公开 API 友好): the real
# transports (http_transport, PyalexTransport) sleep this many seconds by
# default; env LIT_AUDIT_DELAY overrides it and 0 (or negative) disables. The
# replay StubTransport never sleeps, and the tests that drive the real
# transports' code paths pin LIT_AUDIT_DELAY=0.
POLITE_DELAY_S = 0.15

# Bounded retry (design s3 有界重试): retryable failures (HTTP 429/5xx, transport
# exceptions) get MAX_RETRIES extra attempts (3 calls total); 403/404 and other
# terminal statuses are never retried. RETRY_BACKOFF_S is the sleep between
# attempts -- default 0.0 keeps tests deterministic; env
# LIT_AUDIT_RETRY_BACKOFF overrides it for production runs.
MAX_RETRIES = 2
RETRY_BACKOFF_S = 0.0

# Same UA convention as verify_citations.py.
HTTP_UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
           "(KHTML, like Gecko) Chrome/124.0 Safari/537.36")

# Fallback key file OUTSIDE the repo (design s3 key hygiene). Honored only with
# owner-only permissions (mode & 0o077 == 0); the key value itself is never
# printed, logged, or written into any report or committed file.
KEY_FILE = Path("~/.config/duckbench-rir/openalex_key")

DEFAULT_REPORT = Path("kb/generated/lit-audit-report.json")

_API_KEY_TEXT_RE = re.compile(r"api_key=[^&\s\"']+")


def redact_api_key(text: str) -> str:
    """Redact any api_key=... value from exception/message text BEFORE it is
    formatted into a FetchError or printed (key hygiene: the key value must
    never reach stderr, logs, or reports, even inside an error string)."""
    return _API_KEY_TEXT_RE.sub("api_key=REDACTED", text or "")


PYALEX_MISSING_MSG = "pyalex not installed: python3 -m pip install pyalex"


class PyalexTransport:
    """pyalex-backed transport -- the keyed DEFAULT online transport (spec s3:
    "pyalex 是带 key 的默认实现"). Same injectable signature
    (url, params) -> (status, body|None); HTTP statuses come back as data like
    http_transport, so TransportFetcher's 403/404/429-vs-operational handling
    stays transport-agnostic. pyalex is imported lazily HERE (module import of
    lit_audit stays stdlib-only); a configured key is set on pyalex.config and
    travels as the OpenAlexAuth Bearer request header (check_key additionally
    passes it as an explicit api_key query param on its single probe call) --
    never inside any returned body and never inside an error message
    (redact_api_key applies)."""

    def __init__(self, api_key: str | None = None):
        try:
            import pyalex  # lazy: lit_audit stays importable with stdlib only
        except ImportError as e:
            raise ImportError(PYALEX_MISSING_MSG) from e
        self._pyalex = pyalex
        if api_key:
            pyalex.config.api_key = api_key  # spec s3: the keyed default

    def __call__(self, url: str, params: dict) -> tuple[int, dict | None]:
        _politeness_delay()
        api = self._pyalex.api
        session = api._get_requests_session()
        res = session.get(url, params=params,
                          auth=api.OpenAlexAuth(self._pyalex.config))
        try:
            body = res.json()
        except ValueError:
            body = None
        return res.status_code, body


def _politeness_delay() -> None:
    """Sleep before a real HTTP call: POLITE_DELAY_S by default (politeness
    toward the public API); env LIT_AUDIT_DELAY overrides it, 0/negative
    disables. Replay/stub transports never call this; tests driving the real
    transports pin LIT_AUDIT_DELAY=0 so nothing sleeps."""
    raw = os.environ.get("LIT_AUDIT_DELAY")
    delay = POLITE_DELAY_S
    if raw:
        try:
            delay = float(raw)
        except ValueError:
            pass
    if delay > 0:
        time.sleep(delay)


def _retry_backoff() -> None:
    """Sleep between retry attempts: RETRY_BACKOFF_S by default (0.0 keeps
    tests deterministic); env LIT_AUDIT_RETRY_BACKOFF overrides it, 0/negative
    means no sleep."""
    raw = os.environ.get("LIT_AUDIT_RETRY_BACKOFF")
    if not raw:
        return
    try:
        delay = float(raw)
    except ValueError:
        return
    if delay > 0:
        time.sleep(delay)


def http_transport(url: str, params: dict, timeout: int = 30) -> tuple[int, dict | None]:
    """Stdlib OpenAlex REST transport (explicit fallback via --transport
    stdlib): GET url?urlencode(sorted(params)) with a browser UA header and a
    30s timeout -> (status, parsed-json-or-None). HTTP error statuses come back
    as data (4xx/5xx are verdict inputs, not crashes); genuine network failures
    raise and TransportFetcher._request translates them into
    FetchError -> BLOCKED. Politeness delay via _politeness_delay."""
    _politeness_delay()
    full = url + "?" + urlencode(sorted(params.items())) if params else url
    req = urllib.request.Request(full, headers={
        "User-Agent": HTTP_UA,
        "Accept": "application/json",
    })
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            status = resp.status
            raw = resp.read()
    except urllib.error.HTTPError as e:  # 4xx/5xx are data, not exceptions
        status = e.code
        try:
            raw = e.read()
        except Exception:
            raw = b""
    try:
        body = json.loads(raw.decode("utf-8")) if raw else None
    except (ValueError, UnicodeDecodeError):
        body = None
    return status, body


def load_api_key() -> str | None:
    """OPENALEX_API_KEY env value, else a 600-permission key file outside the
    repo (KEY_FILE); a loose-permission or unreadable file is ignored with a
    warning. Returns None when unconfigured (limited free credits). The key
    value is NEVER printed or written anywhere."""
    env = os.environ.get("OPENALEX_API_KEY")
    if env:
        return env
    path = KEY_FILE.expanduser()
    try:
        st = path.stat()
    except OSError:
        return None
    if st.st_mode & 0o077:
        print(f"WARNING: ignoring OpenAlex key file with group/other permissions "
              f"({path}); fix with chmod 600", file=sys.stderr)
        return None
    try:
        key = path.read_text(encoding="utf-8").strip()
    except OSError as e:
        print(f"WARNING: cannot read OpenAlex key file ({type(e).__name__})", file=sys.stderr)
        return None
    return key or None


def check_key(transport: Transport, key: str) -> str:
    """One list-query validity probe (design s3: single-entity lookups cannot
    prove a key works). Returns "bad" (403 / invalid-key body -> caller exits 2),
    "notice" (free-budget warning -> proceed), "ok", or "error" (probe failed
    operationally -> proceed; real lookups will surface BLOCKED honestly)."""
    try:
        status, body = transport(f"{TransportFetcher.BASE}/works",
                                 {"per-page": "1", "api_key": key})
    except Exception as e:  # probe failure is operational, not a key verdict
        print(f"WARNING: OpenAlex key probe failed ({type(e).__name__}: "
              f"{redact_api_key(str(e))}); continuing", file=sys.stderr)
        return "error"
    blob = json.dumps(body, sort_keys=True, default=str).lower() if isinstance(body, dict) else ""
    if status == 403 or "invalid api key" in blob:
        return "bad"
    notice = ""
    if isinstance(body, dict) and isinstance(body.get("meta"), dict):
        notice = str(body["meta"].get("notice") or "").lower()
    if "no api key" in notice or "free daily budget" in notice:
        return "notice"
    return "ok"


class StubTransport:
    """Offline transport for --offline-replay: fixture-driven, zero network.
    Response lookup per call: exact url key first, then url + '?' +
    urlencode(sorted params), then the wildcard '*'; anything else -> (404,
    None). A body containing {"__raise__": "message"} raises FetchError (drives
    the BLOCKED paths)."""

    def __init__(self, responses: dict | None = None):
        self.responses = responses or {}

    @staticmethod
    def _query_key(url: str, params: dict) -> str:
        return url + "?" + urlencode(sorted(params.items())) if params else url

    def __call__(self, url: str, params: dict) -> tuple[int, dict | None]:
        resp = None
        for key in (url, self._query_key(url, params), "*"):
            if key in self.responses:
                resp = self.responses[key]
                break
        if resp is None:
            return 404, None
        body = resp.get("body")
        if isinstance(body, dict) and "__raise__" in body:
            raise FetchError(str(body["__raise__"]))
        try:
            status = int(resp.get("status", 200))
        except (TypeError, ValueError):
            status = 200
        return status, body


# verify_citations.py verdict -> standing_gate verdict (design s9.4).
_STANDING_MAP = {"VERIFIED": "VERIFIED", "NOT_FOUND": "NOT_FOUND",
                 "UNVERIFIED_BLOCKED": "BLOCKED"}


def run_standing_gate(root: Path) -> list | dict:
    """Run scripts/kb/verify_citations.py --json <tmpfile> in a subprocess and
    map its entries {key, verdict} into the standing_gate section
    (UNVERIFIED_BLOCKED -> BLOCKED). Never raises: any failure (nonzero exit,
    missing/unparseable output, timeout) -> {"error": "..."} so --check still
    produces a report."""
    script = Path(root) / "scripts" / "kb" / "verify_citations.py"
    if not script.exists():
        return {"error": f"verify_citations.py not found at {script}"}
    fd, tmpname = tempfile.mkstemp(prefix="lit-audit-standing-", suffix=".json")
    os.close(fd)
    tmpfile = Path(tmpname)
    try:
        proc = subprocess.run(
            [sys.executable, str(script), "--json", str(tmpfile)],
            capture_output=True, text=True, timeout=300, cwd=str(root))
        if proc.returncode != 0:
            return {"error": f"verify_citations.py exited {proc.returncode}"}
        entries = json.loads(tmpfile.read_text(encoding="utf-8"))
        if not isinstance(entries, list):
            return {"error": "verify_citations.py --json output is not a list"}
        gate = []
        for e in entries:
            if not isinstance(e, dict) or not e.get("key"):
                continue
            verdict = e.get("verdict")
            gate.append({"key": str(e["key"]),
                         "verdict": _STANDING_MAP.get(verdict, verdict)})
        return gate
    except Exception as e:  # timeout / bad json / anything: report, never crash
        return {"error": f"{type(e).__name__}: {e}"}
    finally:
        try:
            tmpfile.unlink()
        except OSError:
            pass


def write_report(report: dict, out_path: Path) -> None:
    """Deterministic bytes: ensure_ascii=False, indent=1, sort_keys=True, one
    trailing newline; no timestamps anywhere in a report."""
    out_path = Path(out_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(
        json.dumps(report, ensure_ascii=False, indent=1, sort_keys=True) + "\n",
        encoding="utf-8")


def _exit_code(report: dict) -> int:
    """BAD_KEY -> 2 (operational: fix the key); METADATA_MISMATCH / NOT_FOUND
    in the results or the standing_gate entries -> 1 (needs human look);
    BLOCKED / NO_INDEX never fail (design s9.1)."""
    counts = report.get("counts") or {}
    if counts.get("BAD_KEY"):
        return 2
    if counts.get("METADATA_MISMATCH") or counts.get("NOT_FOUND"):
        return 1
    gate = report.get("standing_gate")
    if isinstance(gate, list):
        for entry in gate:
            if isinstance(entry, dict) and entry.get("verdict") == "NOT_FOUND":
                return 1
    return 0


def _build_cli_report(lits: list[dict], results: list[dict], discovery, standing_gate) -> dict:
    """build_report + the CLI-level extra sections. discovery is the
    discover_missing dict or None (--check / --no-snowball); standing_gate is
    included only when --check was given."""
    report = build_report(lits, results)
    report["discovery"] = discovery
    if standing_gate is not None:
        report["standing_gate"] = standing_gate
    return report


def _print_summary(report: dict, out_path: Path) -> None:
    active = {k: v for k, v in report["counts"].items() if v}
    print("counts: " + (" ".join(f"{k}={v}" for k, v in sorted(active.items()))
                        if active else "none"))
    if isinstance(report.get("discovery"), dict):
        print(f"discovery: {len(report['discovery']['candidates'])} candidate(s) "
              f"from {report['discovery']['seed_count']} seed(s)")
    if isinstance(report.get("standing_gate"), dict):
        print(f"standing_gate error: {report['standing_gate']['error']}")
    print(f"wrote {out_path}")


def _select_transport(choice: str, api_key: str | None = None):
    """Pure transport selector (spec s3): pyalex (keyed via pyalex.config) is
    the DEFAULT online transport, stdlib http_transport the explicit fallback.
    Constructed ONCE per run; the returned object serves the key probe AND the
    verify_all/discover_missing data path. Raises ImportError when pyalex is
    required but missing (caller converts to the exit-2 message path);
    --offline-replay never calls this (it always builds StubTransport from the
    fixture)."""
    if choice == "pyalex":
        return PyalexTransport(api_key)
    if choice == "stdlib":
        return http_transport
    raise ValueError(f"unknown transport: {choice!r}")


def _no_pyalex_report() -> dict:
    """Minimal inspectable report for the pyalex-missing exit path: zero
    counts plus an error key (the "report written before every exit" rule)."""
    report = build_report([], [])
    report["error"] = "pyalex not installed"
    return report


def _no_pyalex_exit(out_path: Path) -> int:
    print(PYALEX_MISSING_MSG, file=sys.stderr)
    write_report(_no_pyalex_report(), out_path)
    print(f"wrote {out_path}")
    return 2


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(
        prog="lit_audit.py",
        description="Online literature verification (D7) + missing-paper "
                    "discovery (D8) for the knowledge base (kb audit v2).")
    ap.add_argument("--check", action="store_true",
                    help="verify only (no snowball) and merge verify_citations.py "
                         "into the standing_gate section")
    ap.add_argument("--offline-replay", metavar="FIXTURE", default=None,
                    help="run the whole pipeline against a fixture "
                         "{lits, transport_responses}; no network, no key check "
                         "(cannot be combined with --check, which fetches "
                         "standing-gate citations online)")
    ap.add_argument("--json", metavar="PATH", default=None,
                    help="report output path (default kb/generated/lit-audit-report.json)")
    ap.add_argument("--no-snowball", action="store_true",
                    help="skip discover_missing (report discovery = null)")
    ap.add_argument("--transport", choices=("pyalex", "stdlib"), default="pyalex",
                    help="online transport: pyalex (default; keyed via "
                         "pyalex.config per spec s3) or the stdlib urllib "
                         "fallback; --offline-replay always uses the fixture "
                         "StubTransport")
    args = ap.parse_args(argv)

    if args.offline_replay and args.check:
        # Usage error, exit 2 like a bad flag: --check merges verify_citations.py's
        # standing gate, which fetches ~17 citation URLs from the web -- that would
        # break the replay contract of zero network. Refuse before anything runs.
        print("--offline-replay cannot be combined with --check: --check merges "
              "verify_citations.py's standing gate, which fetches citations from "
              "the web; replay mode is strictly offline.", file=sys.stderr)
        return 2

    root = Path(os.environ.get("KB_ROOT") or Path(__file__).resolve().parents[2])
    out_path = Path(args.json) if args.json else root / DEFAULT_REPORT

    if args.offline_replay:  # fixture-driven, zero network, key ignored entirely
        fixture = json.loads(Path(args.offline_replay).read_text(encoding="utf-8"))
        lits = [l for l in (fixture.get("lits") or []) if isinstance(l, dict)]
        fetcher = TransportFetcher(StubTransport(fixture.get("transport_responses")))
        results = verify_all(lits, fetcher)
        discovery = None if args.no_snowball else discover_missing(lits, fetcher)
        standing = run_standing_gate(root) if args.check else None
        report = _build_cli_report(lits, results, discovery, standing)
        write_report(report, out_path)
        _print_summary(report, out_path)
        return _exit_code(report)

    if os.environ.get("LIT_AUDIT_FORCE_NO_PYALEX") == "1":
        # Test hook: exercises the same exit-2 path as a genuinely missing
        # pyalex (exact message + minimal report + exit 2).
        return _no_pyalex_exit(out_path)

    api_key = load_api_key()
    try:
        # One transport object for the key probe AND the data path (verify_all
        # + discover_missing); replay always uses the fixture StubTransport
        # regardless of this flag.
        transport = _select_transport(args.transport, api_key)
    except ImportError:  # pyalex missing -> operational exit 2, report first
        return _no_pyalex_exit(out_path)
    if api_key:
        verdict = check_key(transport, api_key)
        if verdict == "bad":
            print("BAD_KEY: OpenAlex API key rejected", file=sys.stderr)
            # A rejected key means every lookup would be rejected; synthesize the
            # honest per-record verdicts against a local 403 transport (no
            # network) so callers still get an inspectable report before exit.
            lits = load_lits(root)
            results = verify_all(
                lits, TransportFetcher(lambda u, p: (403, {"error": "invalid api key"})))
            report = _build_cli_report(lits, results, None, None)
            write_report(report, out_path)
            _print_summary(report, out_path)
            return 2
        if verdict == "notice":
            print("NOTICE: OpenAlex reports the free daily budget "
                  "(limited credits); continuing", file=sys.stderr)

    lits = load_lits(root)
    fetcher = TransportFetcher(transport, api_key=api_key)
    results = verify_all(lits, fetcher)
    bad_key_late = False
    standing = None
    if args.check:
        discovery = None
        standing = run_standing_gate(root)
    elif args.no_snowball:
        discovery = None
    else:
        try:
            discovery = discover_missing(lits, fetcher)
        except BadKeyError:  # key revoked/budget exhausted mid-run -> operational
            discovery = None
            bad_key_late = True
    report = _build_cli_report(lits, results, discovery, standing)
    write_report(report, out_path)
    _print_summary(report, out_path)
    if bad_key_late:
        print("BAD_KEY: OpenAlex API key rejected", file=sys.stderr)
        return 2
    return _exit_code(report)


if __name__ == "__main__":
    sys.exit(main())
