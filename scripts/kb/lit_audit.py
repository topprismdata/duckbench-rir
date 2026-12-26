#!/usr/bin/env python3
"""lit_audit.py -- online literature verification (D7) and missing-paper
discovery (D8) core (kb audit v2).

Re-checks every LiteratureSource record against the OpenAlex index and returns
an honest verdict per record. All HTTP goes through an injectable transport
callable (citeverify pattern), so offline tests never touch the network; the
real transport and pyalex arrive in the online-fetcher task and are never
imported here. Stdlib only at module import.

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

import json
import re
from pathlib import Path
from typing import Callable
from urllib.parse import urlsplit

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
        "invalid api key" bodies, FetchError on 429/5xx/transport errors."""
        if self.api_key:
            params = dict(params, api_key=self.api_key)
        try:
            status, body = self.transport(url, params)
        except Exception as e:  # transport may raise anything -> honest BLOCKED
            raise FetchError(f"transport failed: {type(e).__name__}: {e}") from e
        blob = json.dumps(body, sort_keys=True, default=str).lower() if body else ""
        if status == 403 or "invalid api key" in blob:
            raise BadKeyError(f"API key rejected (HTTP {status or 403})", status=status or 403)
        if status == 404:
            return None
        if status == 429 or status >= 500:
            raise FetchError(f"HTTP {status} from OpenAlex", status=status)
        if status != 200:
            raise FetchError(f"unexpected HTTP {status} from OpenAlex", status=status)
        if not isinstance(body, dict):
            raise FetchError("OpenAlex returned an unparseable body")
        return body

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
