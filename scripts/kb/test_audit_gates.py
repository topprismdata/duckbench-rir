#!/usr/bin/env python3
"""Offline tests for audit.py's additive gates (kb audit v2, Task 1).

Covers the four additions to the offline layer:
  - D3 table-consistency meta-check (ontology.json shape, validate.py enforcement,
    K58 s3 table <-> audit.py REQUIRED_FIELDS sync) -> WARN table-drift;
  - D2 observed (relation, to_type) pairs not covered by the RANGE table -> INFO
    range-table-uncovered;
  - D6 README.md '**N 实体 / M 关系' headline vs actual build counts -> WARN
    readme-count;
  - --record appending a summary line to kb/generated/audit-history.jsonl.

Every test runs against a throwaway copy of the repo (kb/ + scripts/ + README.md)
through the KB_ROOT environment override, so the real kb/data, ontology and
protocol files are never modified. Stdlib + pytest only, zero network.
"""
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
AUDIT = ROOT / "scripts" / "kb" / "audit.py"

# audit.py is imported read-only (module level only loads ontology + frozen
# tables) so the tests can reuse its RANGE table instead of duplicating it.
sys.path.insert(0, str(ROOT / "scripts" / "kb"))
import audit as audit_mod  # noqa: E402
import lit_audit as la  # noqa: E402


@pytest.fixture()
def tmp_repo():
    """Real copies of kb/ + scripts/ + README.md (mutable in tests), every other
    top-level repo entry symlinked: source_refs reach beyond kb/ (docs/,
    duck-rl/, ...), so D6 sub-checks must see the same tree. .git is skipped so
    the tmp copy is not itself a git repo (git_head stays empty)."""
    with tempfile.TemporaryDirectory(prefix="kb-audit-gates-") as d:
        tmp = Path(d)
        shutil.copytree(ROOT / "kb", tmp / "kb")
        shutil.copytree(ROOT / "scripts", tmp / "scripts")
        shutil.copy2(ROOT / "README.md", tmp / "README.md")
        for entry in ROOT.iterdir():
            if entry.name.startswith(".") or entry.name in ("kb", "scripts", "README.md"):
                continue
            os.symlink(entry.resolve(), tmp / entry.name)
        yield tmp


def _run_audit(root, *args):
    """Run the real audit.py against a tmp copy via the KB_ROOT override."""
    return subprocess.run(
        [sys.executable, str(AUDIT), *args],
        capture_output=True, text=True, cwd=str(root),
        env=dict(os.environ, KB_ROOT=str(root)),
    )


def _report(root):
    return json.loads((root / "kb" / "generated" / "audit-report.json").read_text())


def _findings(root, code):
    return [f for f in _report(root)["findings"] if f["code"] == code]


def _edit_jsonl(path, fn):
    lines = [json.loads(l) for l in path.read_text().splitlines() if l.strip()]
    fn(lines)
    path.write_text("\n".join(json.dumps(x, ensure_ascii=False) for x in lines) + "\n")


# ---------- D3 table-consistency meta-check ----------

def test_clean_repo_has_no_table_drift_or_readme_drift(tmp_repo):
    """The meta-check must stay silent on the current ontology/validate/K58 triple."""
    r = _run_audit(tmp_repo)
    assert r.returncode == 0, r.stdout + r.stderr
    rep = _report(tmp_repo)
    assert rep["summary"].get("HARD", 0) == 0
    assert not _findings(tmp_repo, "table-drift")
    assert not _findings(tmp_repo, "readme-count")
    # --record is opt-in: no history file without the flag
    assert not (tmp_repo / "kb" / "generated" / "audit-history.jsonl").exists()


def test_validate_enforcement_drift_is_caught(tmp_repo):
    """Ontology gains a required field that validate.py no longer checks -> WARN."""
    onto_path = tmp_repo / "kb" / "ontology" / "ontology.json"
    onto = json.loads(onto_path.read_text())
    onto["types"]["Claim"]["required"].append("ghost_required_field")
    onto_path.write_text(json.dumps(onto, ensure_ascii=False, indent=1) + "\n")
    # make the injected field genuinely un-enforced: strip validate.py's per-type
    # required loop (the only mechanism that asserts types[*].required)
    vpath = tmp_repo / "scripts" / "kb" / "validate.py"
    vtext = vpath.read_text()
    assert 'TYPES[typ]["required"]' in vtext, "validate.py required loop moved"
    vpath.write_text(vtext.replace('TYPES[typ]["required"]', "[]"))
    r = _run_audit(tmp_repo)
    drifts = _findings(tmp_repo, "table-drift")
    assert drifts, r.stdout + r.stderr
    assert all(d["severity"] == "WARN" and d["dim"] == "D3" for d in drifts)
    assert any("validate.py" in d["detail"] for d in drifts)
    assert r.returncode == 0  # the meta-check is WARN-only, never HARD


def test_k58_table_drift_is_caught(tmp_repo):
    """A K58 s3 row edited without syncing audit.py REQUIRED_FIELDS -> WARN."""
    k58 = tmp_repo / "kb" / "K58-audit-protocol.md"
    text = k58.read_text()
    needle = "statement、scope、evidence_level（HARD）"
    assert needle in text
    k58.write_text(text.replace(needle, "statement、evidence_level（HARD）"))
    r = _run_audit(tmp_repo)
    drifts = _findings(tmp_repo, "table-drift")
    assert any("K58 s3 Claim" in d["detail"] and "scope" in d["detail"] for d in drifts), r.stdout


def test_ontology_shape_drift_is_caught(tmp_repo):
    """ontology.json types[*].required changing shape (no longer a list) -> WARN."""
    onto_path = tmp_repo / "kb" / "ontology" / "ontology.json"
    onto = json.loads(onto_path.read_text())
    onto["types"]["Claim"]["required"] = "statement"
    onto_path.write_text(json.dumps(onto, ensure_ascii=False, indent=1) + "\n")
    r = _run_audit(tmp_repo)
    drifts = _findings(tmp_repo, "table-drift")
    assert any("required is not a list" in d["detail"] for d in drifts), r.stdout


# ---------- D2 range-table-uncovered ----------

def test_clean_repo_reports_uncovered_pairs(tmp_repo):
    """Observed (relation, to_type) pairs outside RANGE exist today -> INFO."""
    r = _run_audit(tmp_repo)
    assert r.returncode == 0, r.stdout + r.stderr
    unc = _findings(tmp_repo, "range-table-uncovered")
    assert unc
    assert all(f["severity"] == "INFO" and f["dim"] == "D2" for f in unc)


def test_new_uncovered_pair_is_reported(tmp_repo):
    """An edge with an ontology relation absent from RANGE -> INFO for its pair."""
    rels_path = tmp_repo / "kb" / "data" / "relations.jsonl"
    onto = json.loads((tmp_repo / "kb" / "ontology" / "ontology.json").read_text())
    observed = {json.loads(l)["relation"] for l in rels_path.read_text().splitlines() if l.strip()}
    # pick a declared relation that is neither observed nor in RANGE: the injected
    # pair cannot duplicate an existing edge and cannot be a range violation
    candidates = sorted(set(onto["relations"]) - observed - set(audit_mod.RANGE))
    assert candidates, "no unobserved relation outside RANGE to inject"
    rel = candidates[0]
    _edit_jsonl(rels_path, lambda ls: ls.append(
        {"from": "CLM:K03:01", "relation": rel, "to": "CLM:K13:01"}))
    r = _run_audit(tmp_repo)
    assert r.returncode == 0, r.stdout + r.stderr
    unc = _findings(tmp_repo, "range-table-uncovered")
    assert any(rel in f["detail"] for f in unc), r.stdout
    assert not _findings(tmp_repo, "range-violation")


# ---------- D6 README count ----------

def test_readme_count_mismatch_is_warn(tmp_repo):
    readme = tmp_repo / "README.md"
    text = readme.read_text()
    m = re.search(r"\*\*(\d+) 实体 / (\d+) 关系", text)
    assert m, "README headline pattern not found"
    wrong = (int(m.group(1)) + 100, int(m.group(2)) + 100)
    readme.write_text(text[:m.start()] + f"**{wrong[0]} 实体 / {wrong[1]} 关系" + text[m.end():])
    r = _run_audit(tmp_repo)
    assert r.returncode == 0, r.stdout + r.stderr  # WARN-only, exit stays clean
    hits = _findings(tmp_repo, "readme-count")
    assert hits
    assert all(f["severity"] == "WARN" and f["dim"] == "D6" for f in hits)
    assert any(str(wrong[0]) in f["detail"] and str(wrong[1]) in f["detail"] for f in hits)


# ---------- --record history ----------

def test_record_appends_history_line(tmp_repo):
    r1 = _run_audit(tmp_repo, "--record")
    assert r1.returncode == 0, r1.stdout + r1.stderr
    hist = tmp_repo / "kb" / "generated" / "audit-history.jsonl"
    lines = hist.read_text().splitlines()
    assert len(lines) == 1
    rec = json.loads(lines[0])
    assert set(rec) == {"date", "git_head", "entities", "relations",
                        "HARD", "WARN", "INFO", "by_dim"}
    assert re.fullmatch(r"\d{4}-\d{2}-\d{2}", rec["date"])
    assert rec["git_head"] == ""  # tmp copy is not a git repo -> empty, not an error
    rep = _report(tmp_repo)
    assert rec["entities"] == rep["counts"]["entities"]
    assert rec["relations"] == rep["counts"]["relations"]
    for sev in ("HARD", "WARN", "INFO"):
        assert rec[sev] == rep["summary"].get(sev, 0)
    assert set(rec["by_dim"]) == {"D1", "D2", "D3", "D4", "D5", "D6"}
    for dim in rec["by_dim"].values():
        assert set(dim) == {"HARD", "WARN", "INFO"}
    total = sum(rec["by_dim"][d][s] for d in rec["by_dim"] for s in ("HARD", "WARN", "INFO"))
    assert total == len(rep["findings"])
    # appending again grows the file by exactly one deterministic line
    r2 = _run_audit(tmp_repo, "--record")
    assert r2.returncode == 0, r2.stdout + r2.stderr
    lines2 = hist.read_text().splitlines()
    assert len(lines2) == 2 and lines2[0] == lines2[1]


# ---------- D7 literature verification core (lit_audit.py) ----------
# Everything here runs offline: fetchers are stubs, transports are stubs, no
# pyalex import, no network. lit_audit itself is stdlib-only at import time.

def _lit(id_, **data):
    """Minimal LiteratureSource record in the shape load_lits() returns."""
    return {"id": id_, "type": "LiteratureSource", "data": data, "source_refs": []}


class _StubFetcher:
    """Fetcher double with .lookup(kind, value); canned works or one canned error."""

    def __init__(self, results=None, error=None):
        self.results = results or {}
        self.error = error
        self.calls = []

    def lookup(self, kind, value):
        self.calls.append((kind, value))
        if self.error is not None:
            raise self.error
        return self.results.get((kind, value))


def _work(**over):
    """Already-normalized work dict (what TransportFetcher.lookup would return)."""
    w = {
        "openalex_id": "W1",
        "doi": "10.9999/test",
        "title": "A Real Paper",
        "year": 2020,
        "authors": ["Ada Lovelace"],
        "venue": "JMLR",
        "referenced_works": [],
        "cited_by_count": 5,
    }
    w.update(over)
    return w


def test_extract_identifier_arxiv_and_doi_urls():
    assert la.extract_identifier(_lit("L", url="https://arxiv.org/abs/2108.13264")) == \
        {"kind": "arxiv", "value": "2108.13264"}
    assert la.extract_identifier(_lit("L", url="https://doi.org/10.1109/2.161279")) == \
        {"kind": "doi", "value": "10.1109/2.161279"}
    # explicit data.doi wins over url (extraction order), canonicalized via normalize_doi
    assert la.extract_identifier(_lit("L", doi="10.1109/PROC.1975.9939",
                                      url="https://arxiv.org/abs/2108.13264")) == \
        {"kind": "doi", "value": "10.1109/proc.1975.9939"}


def test_extract_identifier_verified_identifier_forms():
    # multi-valued: arXiv preferred over doi regardless of order in the string
    assert la.extract_identifier(_lit(
        "L", verified_identifier="arXiv:1703.06907; doi:10.1109/IROS.2017.8202133")) == \
        {"kind": "arxiv", "value": "1703.06907"}
    assert la.extract_identifier(_lit(
        "L", verified_identifier="doi:10.1109/IROS.2017.8202133; arXiv:1703.06907")) == \
        {"kind": "arxiv", "value": "1703.06907"}
    # doi-only forms: prefixed and bare (bare DOIs exist in kb data)
    assert la.extract_identifier(_lit("L", verified_identifier="doi:10.1109/PROC.1975.9939")) == \
        {"kind": "doi", "value": "10.1109/proc.1975.9939"}
    assert la.extract_identifier(_lit("L", verified_identifier="10.1609/aaai.v32i1.11694")) == \
        {"kind": "doi", "value": "10.1609/aaai.v32i1.11694"}
    # unresolvable identifier strings (PML, isbn, plain urls) fall through to title
    assert la.extract_identifier(_lit("L", verified_identifier="PMLR 80:pardo18a",
                                      title="Time Limits in Reinforcement Learning")) == \
        {"kind": "title", "value": "Time Limits in Reinforcement Learning"}


def test_extract_identifier_bare_arxiv_url_and_title_fallback():
    assert la.extract_identifier(_lit("L", url="arXiv:2006.09359")) == \
        {"kind": "arxiv", "value": "2006.09359"}
    assert la.extract_identifier(_lit("L", title="Time Limits in Reinforcement Learning")) == \
        {"kind": "title", "value": "Time Limits in Reinforcement Learning"}
    assert la.extract_identifier(_lit("L")) is None
    # verified_identifier beats url
    assert la.extract_identifier(_lit("L", verified_identifier="arXiv:2005.12729",
                                      url="https://arxiv.org/abs/2108.13264")) == \
        {"kind": "arxiv", "value": "2005.12729"}


def test_normalize_title_and_doi():
    assert la.normalize_title("Applying 'Design' by-Contract!") == "applyingdesignbycontract"
    assert la.normalize_title("") == ""
    assert la.normalize_doi("https://doi.org/10.1109/2.161279") == "10.1109/2.161279"
    assert la.normalize_doi("http://dx.doi.org/10.1609/AAAI.V32I1.11694") == "10.1609/aaai.v32i1.11694"
    assert la.normalize_doi("doi:10.1109/PROC.1975.9939") == "10.1109/proc.1975.9939"
    assert la.normalize_doi("  10.1/x  ") == "10.1/x"
    assert la.normalize_doi(None) == ""


def test_matches_title_exact_normalized_only():
    # punctuation/case differences still match
    assert la.matches_title(
        "What Matters for On-Policy Deep Actor-Critic Methods? A Large-Scale Study",
        "what matters for on policy deep actor critic methods a large scale study")
    # containment is the fabrication shape and must NOT match
    assert not la.matches_title("Early Stopping – But When?", "Early Stopping")
    assert not la.matches_title("A Real Paper", "A Real Paper: Part II")
    # empty titles never "match"
    assert not la.matches_title("", "")


def test_author_overlap_tokens_and_unknown():
    assert la.author_overlap([], ["Someone"]) is None
    assert la.author_overlap(["Engstrom"], []) is None
    assert la.author_overlap(["Engstrom"], ["Logan Engstrom", "Ilyas"]) is True
    assert la.author_overlap(["Logan Engstrom"], ["Dimitris Tsipras", "Aleksander Madry"]) is False
    # token membership, not exact-list equality
    assert la.author_overlap(["Shai Ben-David"], ["John Blitzer", "Shai Ben-David", "Koby Crammer"]) is True


def test_is_non_academic_host_and_scheme_rules():
    # NON_ACADEMIC_HOSTS per controller interface: official docs / vendor manuals /
    # isbn refs. University-hosted PDFs (people.eecs.berkeley.edu) stay verifiable.
    assert la.is_non_academic(_lit("L", url="https://www.w3.org/TR/prov-dm"))
    assert la.is_non_academic(_lit("L", url="https://docs.python.org/3/library/signal.html"))
    assert la.is_non_academic(_lit("L", url="https://www.intel.com/content/www/us/en/datasheet.html"))
    assert la.is_non_academic(_lit("L", url="isbn:9780321564609 (did not resolve in OpenLibrary)"))
    assert la.is_non_academic(_lit("L", verified_identifier="isbn:9780321564609 (did not resolve in OpenLibrary)"))
    assert la.is_non_academic(_lit("L", url="ftp://example.org/paper.pdf"))  # non-http(s) scheme
    assert not la.is_non_academic(_lit("L", url="https://arxiv.org/abs/2108.13264"))
    assert not la.is_non_academic(_lit("L", url="https://doi.org/10.1109/2.161279"))
    assert not la.is_non_academic(_lit("L", url="arXiv:2006.09359"))  # bare arXiv id is academic
    assert not la.is_non_academic(_lit("L", url="doi:10.1109/2.161279"))
    assert not la.is_non_academic(_lit("L", url="https://people.eecs.berkeley.edu/~russell/papers/icml99-shaping.pdf"))
    assert not la.is_non_academic(_lit("L", doi="10.1109/2.161279"))


def test_verify_lit_verified_full_fields():
    rec = _lit("LIT:x", title="A Real Paper", authors=["Alice Lovelace"],
               published_at="2020-03", doi="10.9999/test")
    f = _StubFetcher({("doi", "10.9999/test"): _work()})
    r = la.verify_lit(rec, f)
    assert r["id"] == "LIT:x" and r["verdict"] == "VERIFIED"
    assert r["field_checks"] == {"title": "ok", "authors": "ok", "year": "ok"}
    assert r["matched_work"]["openalex_id"] == "W1"
    assert r["evidence"] == {"identifier_used": "10.9999/test", "source": "openalex"}
    assert f.calls == [("doi", "10.9999/test")]


def test_verify_lit_metadata_mismatch_year_and_one_year_tolerance():
    rec = _lit("LIT:y", title="A Real Paper", authors=["Alice Lovelace"],
               published_at="2018-07", doi="10.9999/test")
    far = la.verify_lit(rec, _StubFetcher({("doi", "10.9999/test"): _work(year=2015)}))
    assert far["verdict"] == "METADATA_MISMATCH" and far["field_checks"]["year"] == "mismatch"
    # year delta of exactly 1 (arXiv preprint vs proceedings) stays VERIFIED
    near = la.verify_lit(rec, _StubFetcher({("doi", "10.9999/test"): _work(year=2017)}))
    assert near["verdict"] == "VERIFIED" and near["field_checks"]["year"] == "ok"
    # unparseable published_at -> year unknown -> no punishment
    unk = la.verify_lit(
        _lit("LIT:y2", title="A Real Paper", authors=["Alice Lovelace"],
             published_at="as stated in the citation", doi="10.9999/test"),
        _StubFetcher({("doi", "10.9999/test"): _work(year=2015)}))
    assert unk["verdict"] == "VERIFIED" and unk["field_checks"]["year"] == "unknown"


def test_verify_lit_metadata_mismatch_title_and_authors():
    rec = _lit("LIT:t", title="A Completely Different Paper", authors=["Alice Lovelace"],
               published_at="2020", doi="10.9999/test")
    title_mm = la.verify_lit(rec, _StubFetcher(
        {("doi", "10.9999/test"): _work(title="Unrelated Survey of Widgets")}))
    assert title_mm["verdict"] == "METADATA_MISMATCH"
    assert title_mm["field_checks"]["title"] == "mismatch"
    assert title_mm["matched_work"] is not None
    auth_mm = la.verify_lit(
        _lit("LIT:a", title="A Real Paper", authors=["Zoe Quentin"], published_at="2020",
             doi="10.9999/test"),
        _StubFetcher({("doi", "10.9999/test"): _work(authors=["Bob Jones"])}))
    assert auth_mm["verdict"] == "METADATA_MISMATCH"
    assert auth_mm["field_checks"]["authors"] == "mismatch"
    # near-but-not-equal title (containment) is a mismatch, never a pass
    partial = la.verify_lit(
        _lit("LIT:p", title="Early Stopping", published_at="2020", doi="10.9999/test"),
        _StubFetcher({("doi", "10.9999/test"): _work(title="Early Stopping – But When?")}))
    assert partial["field_checks"]["title"] == "mismatch" and partial["verdict"] == "METADATA_MISMATCH"


def test_verify_lit_not_found():
    rec = _lit("LIT:n", title="Obscure Missing Paper", doi="10.9999/missing")
    r = la.verify_lit(rec, _StubFetcher({}))
    assert r["verdict"] == "NOT_FOUND" and r["matched_work"] is None
    assert r["field_checks"] == {"title": "unknown", "authors": "unknown", "year": "unknown"}
    assert r["evidence"]["identifier_used"] == "10.9999/missing"
    # nothing queryable at all -> index cannot confirm -> NOT_FOUND
    assert la.verify_lit(_lit("LIT:n2"), _StubFetcher({}))["verdict"] == "NOT_FOUND"


def test_verify_lit_blocked_on_fetch_error():
    rec = _lit("LIT:b", title="T", doi="10.9999/test")
    r = la.verify_lit(rec, _StubFetcher(error=la.FetchError("rate limited", status=429)))
    assert r["verdict"] == "BLOCKED" and r["matched_work"] is None
    # any other exception is also operational BLOCKED, never a metadata claim
    r2 = la.verify_lit(rec, _StubFetcher(error=RuntimeError("dns down")))
    assert r2["verdict"] == "BLOCKED"
    assert r2["field_checks"]["title"] == "unknown"


def test_verify_lit_bad_key():
    rec = _lit("LIT:k", title="T", doi="10.9999/test")
    r = la.verify_lit(rec, _StubFetcher(error=la.BadKeyError("invalid api key", 403)))
    assert r["verdict"] == "BAD_KEY"
    assert r["matched_work"] is None
    assert r["field_checks"]["title"] == "unknown"
    assert r["evidence"]["identifier_used"] == "10.9999/test"


def test_verify_lit_no_index_skips_lookup():
    rec = _lit("LIT:w", title="PROV-DM: The PROV Data Model", url="https://www.w3.org/TR/prov-dm")
    f = _StubFetcher()
    r = la.verify_lit(rec, f)
    assert r["verdict"] == "NO_INDEX"
    assert r["matched_work"] is None
    assert r["evidence"] == {"identifier_used": None, "source": "openalex"}
    assert f.calls == []  # no lookup attempted for non-academic references


def _openalex_work(**over):
    """Raw OpenAlex-shaped work payload (what the real REST API returns)."""
    w = {
        "id": "https://openalex.org/W2899090975",
        "doi": "https://doi.org/10.1609/AAAI.V32I1.11694",
        "title": "Deep Reinforcement Learning that Matters",
        "publication_year": 2018,
        "authorships": [
            {"author": {"display_name": "Peter Henderson"}},
            {"author": {"display_name": "Rashmi Jadhav"}},
        ],
        "primary_location": {"source": {"display_name": "AAAI"}},
        "referenced_works": ["https://openalex.org/W123", "https://openalex.org/W456"],
        "cited_by_count": 992,
    }
    w.update(over)
    return w


class _StubTransport:
    """transport(url, params) double that records every call."""

    def __init__(self, respond):
        self.respond = respond
        self.calls = []

    def __call__(self, url, params):
        self.calls.append((url, params))
        return self.respond(url, params)


def test_transport_fetcher_doi_lookup_normalizes_work():
    t = _StubTransport(lambda u, p: (200, _openalex_work()))
    w = la.TransportFetcher(t).lookup("doi", "10.1609/aaai.v32i1.11694")
    assert t.calls[0][0] == "https://api.openalex.org/works/https://doi.org/10.1609/aaai.v32i1.11694"
    assert w["openalex_id"] == "https://openalex.org/W2899090975"
    assert w["doi"] == "10.1609/aaai.v32i1.11694"  # lowercased, https://doi.org/ stripped
    assert w["title"] == "Deep Reinforcement Learning that Matters"
    assert w["year"] == 2018
    assert w["authors"] == ["Peter Henderson", "Rashmi Jadhav"]
    assert w["venue"] == "AAAI"
    assert w["referenced_works"] == ["https://openalex.org/w123", "https://openalex.org/w456"]
    assert w["cited_by_count"] == 992


def test_transport_fetcher_arxiv_and_title_lookups():
    seen = {}

    def respond(url, params):
        seen["url"], seen["params"] = url, params
        return 200, {"results": [_openalex_work()]}

    f = la.TransportFetcher(_StubTransport(respond))
    w = f.lookup("arxiv", "2108.13264")
    assert seen["url"] == "https://api.openalex.org/works"
    assert seen["params"] == {"filter": "doi:10.48550/arXiv.2108.13264"}
    assert w["title"] == "Deep Reinforcement Learning that Matters"
    seen.clear()
    w2 = f.lookup("title", "Deep Reinforcement Learning that Matters")
    assert seen["params"] == {"search": "Deep Reinforcement Learning that Matters", "per-page": "3"}
    assert w2 is not None and w2["openalex_id"] == "https://openalex.org/W2899090975"
    # title search: only normalized-equal titles count as a hit
    wrong = la.TransportFetcher(_StubTransport(
        lambda u, p: (200, {"results": [_openalex_work(title="Something Else Totally")]})))
    assert wrong.lookup("title", "Deep Reinforcement Learning that Matters") is None
    empty = la.TransportFetcher(_StubTransport(lambda u, p: (200, {"results": []})))
    assert empty.lookup("arxiv", "2108.13264") is None


def test_transport_fetcher_api_key_in_params_not_in_work():
    holder = {}

    def respond(url, params):
        holder["params"] = params
        return 200, _openalex_work()

    w = la.TransportFetcher(_StubTransport(respond), api_key="sk-secret").lookup("doi", "10.9999/test")
    assert holder["params"].get("api_key") == "sk-secret"
    assert "sk-secret" not in json.dumps(w)
    holder.clear()
    la.TransportFetcher(_StubTransport(respond)).lookup("doi", "10.9999/test")
    assert "api_key" not in holder["params"]


def test_transport_fetcher_status_errors():
    def transport_for(code, body=None):
        return _StubTransport(lambda u, p: (code, body))

    with pytest.raises(la.BadKeyError) as ei:
        la.TransportFetcher(transport_for(403, {"error": "forbidden"})).lookup("doi", "10.1/x")
    assert ei.value.status == 403
    with pytest.raises(la.BadKeyError):
        la.TransportFetcher(transport_for(200, {"meta": {"notice": "invalid api key"}})).lookup("doi", "10.1/x")
    with pytest.raises(la.FetchError) as e429:
        la.TransportFetcher(transport_for(429)).lookup("doi", "10.1/x")
    assert e429.value.status == 429
    with pytest.raises(la.FetchError) as e500:
        la.TransportFetcher(transport_for(500)).lookup("doi", "10.1/x")
    assert e500.value.status == 500

    def boom(url, params):
        raise RuntimeError("connection reset")

    with pytest.raises(la.FetchError) as et:
        la.TransportFetcher(boom).lookup("doi", "10.1/x")
    assert et.value.status == 0 and "connection reset" in et.value.message
    assert la.TransportFetcher(transport_for(404)).lookup("doi", "10.1/x") is None
    assert issubclass(la.BadKeyError, la.FetchError)
    assert la.FetchError("boom").status == 0 and la.FetchError("boom").message == "boom"


def test_verify_all_and_build_report_deterministic():
    lits = [
        _lit("LIT:c", title="A Real Paper", authors=["Alice Lovelace"], published_at="2020",
             doi="10.9999/test"),
        _lit("LIT:a", title="PROV-DM: The PROV Data Model", url="https://www.w3.org/TR/prov-dm"),
        _lit("LIT:b", title="Obscure Missing Paper", verified_identifier="arXiv:2006.09359"),
    ]
    f = _StubFetcher({("doi", "10.9999/test"): _work()})
    r1, r2 = la.verify_all(lits, f), la.verify_all(lits, f)
    assert r1 == r2
    assert [r["id"] for r in r1] == ["LIT:a", "LIT:b", "LIT:c"]  # sorted by id
    rep = la.build_report(lits, r1)
    assert set(rep) == {"schema_version", "counts", "coverage", "results"}
    assert rep["schema_version"] == "lit-audit-0.1.0"
    assert set(rep["counts"]) == {"VERIFIED", "METADATA_MISMATCH", "NOT_FOUND",
                                  "BLOCKED", "BAD_KEY", "NO_INDEX"}
    assert sum(rep["counts"].values()) == len(rep["results"]) == 3
    assert rep["counts"]["VERIFIED"] == 1 and rep["counts"]["NO_INDEX"] == 1 \
        and rep["counts"]["NOT_FOUND"] == 1
    assert rep["results"] == r1
    blob = json.dumps(rep, sort_keys=True)
    assert blob == json.dumps(rep, sort_keys=True)
    assert not re.search(r'"(date|time|timestamp|generated_at)"', blob)  # deterministic, no clock


def test_build_report_coverage_counts():
    lits = [
        _lit("LIT:1", title="T1", authors=["A B"], published_at="2018-01"),
        _lit("LIT:2", title="T2"),
        _lit("LIT:3", title="T3", authors=["C D"]),
        _lit("LIT:4", title="T4", published_at="as stated in the citation"),
    ]
    results = la.verify_all(lits, _StubFetcher({}))
    rep = la.build_report(lits, results, coverage_extra={"snowball_seeds": 0})
    cov = rep["coverage"]
    assert cov["fields_checkable"] == {"title": 4, "authors": 2, "year": 1}
    assert cov["no_index"] == rep["counts"]["NO_INDEX"] == 0
    assert cov["blocked"] == rep["counts"]["BLOCKED"] == 0
    assert cov["snowball_seeds"] == 0


def test_load_lits_reads_all_kb_jsonl(tmp_path):
    kd = tmp_path / "kb" / "data"
    kd.mkdir(parents=True)
    (kd / "knowledge.jsonl").write_text(
        json.dumps({"id": "LIT:z", "type": "LiteratureSource",
                    "data": {"title": "Z"}, "source_refs": [{"kind": "URL"}]}) + "\n" +
        json.dumps({"id": "KN:skip", "type": "Knowledge", "data": {}, "source_refs": []}) + "\n",
        encoding="utf-8")
    (kd / "domain.jsonl").write_text(
        json.dumps({"id": "LIT:a", "type": "LiteratureSource", "data": {"title": "A"}}) + "\n",
        encoding="utf-8")
    (kd / "learning.jsonl").write_text("", encoding="utf-8")  # empty file is fine
    # assets/experiments/evaluations files absent -> skipped without error
    lits = la.load_lits(tmp_path)
    assert [r["id"] for r in lits] == ["LIT:a", "LIT:z"]  # sorted, LiteratureSource only
    assert set(lits[0]) == {"id", "data", "source_refs"}
    assert lits[1]["source_refs"] == [{"kind": "URL"}]
