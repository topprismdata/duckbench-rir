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
import types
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
        # the real repo may carry generated audit products from a manual run
        # (--record / --online smoke tests); tests must start from a clean
        # slate, never from whatever kb/generated happens to hold
        for f in ("audit-history.jsonl", "lit-audit-report.json"):
            (tmp / "kb" / "generated" / f).unlink(missing_ok=True)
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
    assert set(rec["by_dim"]) == {"D1", "D2", "D3", "D4", "D5", "D6", "D7", "D8"}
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


# ---------- D8 missing-paper discovery (lit_audit.py) ----------
# Still offline: the discovery fetcher is a stub object exposing
# lookup/cited_by/search/get_work; TransportFetcher's list methods run against
# a stub transport. No pyalex import, no network.

_W_OUT = _work(openalex_id="https://openalex.org/W_OUT", doi="10.9999/out",
               title="Unlisted Discovery From The Citation Net", year=2021)
_W_FWD = _work(openalex_id="https://openalex.org/W_FWD", doi="10.9999/fwd",
               title="Forward Citing Work", year=2022)
_W_Q = _work(openalex_id="https://openalex.org/W_Q", doi="10.9999/q",
             title="Query Hit Work", year=2023)
_S1 = _work(openalex_id="https://openalex.org/W_SEED1", doi="10.1111/seed-one",
            title="Seed Paper One", referenced_works=["https://openalex.org/w_out"])
_S2 = _work(openalex_id="https://openalex.org/W_SEED2", doi=None,
            title="Seed Paper Two")
_W_LIB_DOI = _work(openalex_id="https://openalex.org/W_LIBDOI",
                   doi="https://doi.org/10.2222/LIB-C",
                   title="An Entirely Different Title")
_W_LIB_TITLE = _work(openalex_id="https://openalex.org/W_LIBT", doi="10.9999/libt",
                     title="Library  Paper-C!")


class _SnowballStub:
    """discover_missing fetcher double: lookup/cited_by/search/get_work with
    canned results; lookup values may be exception instances (raised on hit)."""

    def __init__(self, lookups=None, cited_by=None, search=None, get_work=None):
        self.lookups = lookups or {}
        self.cited_by_map = cited_by or {}
        self.search_map = search or {}
        self.get_work_map = get_work or {}
        self.cited_by_calls = []
        self.search_calls = []
        self.get_work_calls = []

    def lookup(self, kind, value):
        result = self.lookups.get((kind, value))
        if isinstance(result, Exception):
            raise result
        return result

    def cited_by(self, openalex_id, per_page=50):
        self.cited_by_calls.append((openalex_id, per_page))
        return list(self.cited_by_map.get(openalex_id, []))

    def search(self, query, per_page=10):
        self.search_calls.append((query, per_page))
        return list(self.search_map.get(query, []))

    def get_work(self, openalex_id):
        self.get_work_calls.append(openalex_id)
        return self.get_work_map.get(openalex_id)


def _snowball_world():
    """2 resolvable seeds + 3 skipped records + an out-of-library candidate net."""
    lits = [
        _lit("LIT:seed-a", doi="10.1111/seed-one", title="Seed Paper One"),
        _lit("LIT:seed-b", title="Seed Paper Two"),
        # non-academic -> skipped seed, but its DOI/title still count as "in library"
        _lit("LIT:lib-c", title="Library Paper C", doi="10.2222/LIB-C",
             url="https://www.w3.org/TR/prov-dm"),
        # identifier that resolves to nothing -> skipped seed
        _lit("LIT:miss-d", doi="10.9999/missing", title="Missing Paper D"),
        # lookup that fails operationally -> skipped seed (never a crash)
        _lit("LIT:err-e", title="Blocked Paper E", verified_identifier="arXiv:2006.09359"),
    ]
    fetcher = _SnowballStub(
        lookups={
            ("doi", "10.1111/seed-one"): _S1,
            ("title", "Seed Paper Two"): _S2,
            ("arxiv", "2006.09359"): la.FetchError("rate limited", 429),
        },
        cited_by={"https://openalex.org/W_SEED1": [_W_FWD, _W_OUT, _S1]},
        search={
            "query one": [_W_Q, _W_FWD, _W_LIB_DOI, _W_LIB_TITLE],
            "query two": [_W_FWD, _S2],
        },
        get_work={"https://openalex.org/w_out": _W_OUT},
    )
    return lits, fetcher


def test_discovery_queries_frozen_k58_s4_topics():
    assert isinstance(la.DISCOVERY_QUERIES, list)
    assert len(la.DISCOVERY_QUERIES) == 8 and len(set(la.DISCOVERY_QUERIES)) == 8
    joined = " ".join(la.DISCOVERY_QUERIES).lower()
    for token in ("proximal policy optimization", "reproducibility", "parallel",
                  "sim-to-real", "domain randomization", "time limits",
                  "reward shaping", "mujoco"):
        assert token in joined


def test_discover_missing_candidates_exclusion_and_ranking():
    lits, fetcher = _snowball_world()
    r = la.discover_missing(lits, fetcher, queries=["query one", "query two"])
    assert r["seed_count"] == 2
    assert r["skipped_seeds"] == 3  # non-academic + not-found + fetch-error
    assert r["queries"] == ["query one", "query two"]
    assert set(r["candidates"][0]) == {"openalex_id", "title", "year", "doi",
                                       "reason", "score"}
    ids = [c["openalex_id"] for c in r["candidates"]]
    # library works are excluded by id, by DOI (case/prefix variants) and by title
    assert "https://openalex.org/W_SEED1" not in ids
    assert "https://openalex.org/W_SEED2" not in ids
    assert "https://openalex.org/W_LIBDOI" not in ids
    assert "https://openalex.org/W_LIBT" not in ids
    # ranking by connection count: forward+2 queries > backward+forward > 1 query
    assert ids == ["https://openalex.org/W_FWD", "https://openalex.org/W_OUT",
                   "https://openalex.org/W_Q"]
    by_id = {c["openalex_id"]: c for c in r["candidates"]}
    assert by_id["https://openalex.org/W_FWD"]["score"] == 3
    assert by_id["https://openalex.org/W_FWD"]["reason"] == \
        "forward:1; query:query one; query:query two"
    out = by_id["https://openalex.org/W_OUT"]
    assert out["score"] == 2  # backward + forward merged into one candidate
    assert out["reason"] == "backward:1; forward:1"
    assert out["doi"] == "10.9999/out" and out["year"] == 2021
    assert by_id["https://openalex.org/W_Q"]["score"] == 1
    assert by_id["https://openalex.org/W_Q"]["reason"] == "query:query one"
    # one forward call per seed; backward resolved the referenced work
    assert [c[0] for c in fetcher.cited_by_calls] == ["https://openalex.org/W_SEED1",
                                                      "https://openalex.org/W_SEED2"]
    assert fetcher.get_work_calls == ["https://openalex.org/w_out"]


def test_discover_missing_is_deterministic():
    r1 = la.discover_missing(*_snowball_world())
    r2 = la.discover_missing(*_snowball_world())
    assert r1 == r2
    assert json.dumps(r1, sort_keys=True) == json.dumps(r2, sort_keys=True)


def test_discover_missing_caps_and_custom_queries():
    lits, fetcher = _snowball_world()
    r = la.discover_missing(lits, fetcher, queries=["query one", "query two"],
                            max_forward=7, max_per_query=3, max_candidates=2)
    assert r["queries"] == ["query one", "query two"]
    assert len(r["candidates"]) == 2  # max_candidates truncates
    assert [c["score"] for c in r["candidates"]] == [3, 2]
    assert all(p == 7 for _, p in fetcher.cited_by_calls)  # max_forward -> per-page
    assert all(p == 3 for _, p in fetcher.search_calls)    # max_per_query -> per-page


def test_discover_missing_defaults_use_frozen_queries():
    lits = [_lit("LIT:seed-a", doi="10.1111/seed-one", title="Seed Paper One")]
    fetcher = _SnowballStub(lookups={("doi", "10.1111/seed-one"): _S1})
    r = la.discover_missing(lits, fetcher)
    assert r["queries"] == la.DISCOVERY_QUERIES
    assert [q for q, _ in fetcher.search_calls] == la.DISCOVERY_QUERIES
    assert all(p == 10 for _, p in fetcher.search_calls)    # max_per_query default
    assert all(p == 50 for _, p in fetcher.cited_by_calls)  # max_forward default
    assert r["seed_count"] == 1 and r["skipped_seeds"] == 0 and r["candidates"] == []


def test_discover_missing_bad_key_propagates():
    lits = [_lit("LIT:1", doi="10.1/x", title="T")]
    fetcher = _SnowballStub(
        lookups={("doi", "10.1/x"): la.BadKeyError("invalid api key", 403)})
    with pytest.raises(la.BadKeyError):
        la.discover_missing(lits, fetcher)


def test_transport_fetcher_cited_by_search_get_work_params():
    calls = []

    def respond(url, params):
        calls.append((url, params))
        if "filter" in params or "search" in params:
            return 200, {"results": [_openalex_work()]}
        return 200, _openalex_work()

    f = la.TransportFetcher(_StubTransport(respond))
    works = f.cited_by("https://openalex.org/W2158782408")
    assert calls[0] == ("https://api.openalex.org/works",
                        {"filter": "cites:W2158782408", "per-page": "50",
                         "sort": "cited_by_count:desc"})  # full id stripped, per-page str
    assert works[0]["openalex_id"] == "https://openalex.org/W2899090975"
    f.search("domain randomization", per_page=3)
    assert calls[-1] == ("https://api.openalex.org/works",
                         {"search": "domain randomization", "per-page": "3"})
    w = f.get_work("https://openalex.org/W123")
    assert calls[-1] == ("https://api.openalex.org/works/W123", {})
    assert w["title"] == "Deep Reinforcement Learning that Matters"
    # bare ids pass through untouched
    f.cited_by("W9", per_page=5)
    assert calls[-1][1]["filter"] == "cites:W9" and calls[-1][1]["per-page"] == "5"
    assert la.TransportFetcher(
        _StubTransport(lambda u, p: (404, None))).get_work("W123") is None


def test_transport_fetcher_list_methods_bad_key_and_api_key():
    t403 = _StubTransport(lambda u, p: (403, {"error": "forbidden"}))
    with pytest.raises(la.BadKeyError):
        la.TransportFetcher(t403).cited_by("W1")
    with pytest.raises(la.BadKeyError):
        la.TransportFetcher(t403).search("q")
    with pytest.raises(la.FetchError) as e429:
        la.TransportFetcher(_StubTransport(lambda u, p: (429, None))).cited_by("W1")
    assert e429.value.status == 429
    holder = {}

    def respond(url, params):
        holder["params"] = params
        return 200, {"results": []}

    la.TransportFetcher(_StubTransport(respond), api_key="sk-secret").search("q")
    assert holder["params"].get("api_key") == "sk-secret"


# ---------- Task 4: CLI, key hygiene, standing gate, offline replay ----------
# Still offline: replay mode runs the real lit_audit.py CLI against a fixture
# (StubTransport, zero network); key handling is unit-tested with a throwaway
# HOME. The secret values below must never surface in any output or report.

LIT_AUDIT = ROOT / "scripts" / "kb" / "lit_audit.py"


def _replay_fixture():
    """Minimal replay fixture: one VERIFIED (transport response provided),
    one NOT_FOUND (its url is absent -> StubTransport answers 404), one
    NO_INDEX (non-academic host, never fetched)."""
    return {
        "lits": [
            {"id": "LIT:ok", "type": "LiteratureSource",
             "data": {"title": "Deep Reinforcement Learning that Matters",
                      "doi": "10.1609/aaai.v32i1.11694",
                      "authors": ["Peter Henderson"], "published_at": "2018"},
             "source_refs": []},
            {"id": "LIT:missing", "type": "LiteratureSource",
             "data": {"title": "A Paper No Index Knows", "doi": "10.9999/nope"},
             "source_refs": []},
            {"id": "LIT:nonacad", "type": "LiteratureSource",
             "data": {"title": "PROV-DM: The PROV Data Model",
                      "url": "https://www.w3.org/TR/prov-dm"},
             "source_refs": []},
        ],
        "transport_responses": {
            "https://api.openalex.org/works/https://doi.org/10.1609/aaai.v32i1.11694":
                {"status": 200, "body": _openalex_work()},
        },
    }


def test_offline_replay_end_to_end(tmp_path):
    fixture_path = tmp_path / "fixture.json"
    fixture_path.write_text(json.dumps(_replay_fixture(), ensure_ascii=False),
                            encoding="utf-8")
    out_path = tmp_path / "out" / "lit-audit-report.json"
    env = dict(os.environ, OPENALEX_API_KEY="sk-LEAKPROBE")  # replay must ignore it
    r = subprocess.run(
        [sys.executable, str(LIT_AUDIT), "--offline-replay", str(fixture_path),
         "--json", str(out_path)],
        capture_output=True, text=True, env=env)
    assert r.returncode == 1, r.stdout + r.stderr  # NOT_FOUND -> exit 1 (design s9.1)
    blob = out_path.read_text(encoding="utf-8")
    rep = json.loads(blob)
    assert rep["schema_version"] == "lit-audit-0.1.0"
    assert set(rep) == {"schema_version", "counts", "coverage", "results", "discovery"}
    assert rep["counts"] == {"VERIFIED": 1, "METADATA_MISMATCH": 0, "NOT_FOUND": 1,
                             "BLOCKED": 0, "BAD_KEY": 0, "NO_INDEX": 1}
    assert [x["id"] for x in rep["results"]] == ["LIT:missing", "LIT:nonacad", "LIT:ok"]
    assert rep["results"][2]["verdict"] == "VERIFIED"
    assert rep["discovery"]["seed_count"] == 1
    assert rep["discovery"]["candidates"] == []
    assert rep["discovery"]["skipped_seeds"] == 2
    # deterministic bytes + the env key never leaks into stdout/stderr/report
    assert blob == json.dumps(rep, ensure_ascii=False, indent=1, sort_keys=True) + "\n"
    assert "sk-LEAKPROBE" not in r.stdout and "sk-LEAKPROBE" not in r.stderr
    assert "sk-LEAKPROBE" not in blob
    # --no-snowball: discovery is null, exit code unchanged
    r2 = subprocess.run(
        [sys.executable, str(LIT_AUDIT), "--offline-replay", str(fixture_path),
         "--json", str(out_path), "--no-snowball"],
        capture_output=True, text=True, env=env)
    assert r2.returncode == 1, r2.stdout + r2.stderr
    assert json.loads(out_path.read_text(encoding="utf-8"))["discovery"] is None


def test_main_replay_default_output_path(tmp_repo, tmp_path, monkeypatch):
    """Without --json the report lands at KB_ROOT/kb/generated/lit-audit-report.json."""
    fixture_path = tmp_path / "fixture.json"
    fixture_path.write_text(json.dumps(_replay_fixture(), ensure_ascii=False),
                            encoding="utf-8")
    monkeypatch.setenv("KB_ROOT", str(tmp_repo))
    assert la.main(["--offline-replay", str(fixture_path)]) == 1
    default = tmp_repo / "kb" / "generated" / "lit-audit-report.json"
    rep = json.loads(default.read_text(encoding="utf-8"))
    assert rep["schema_version"] == "lit-audit-0.1.0"
    assert rep["counts"]["NOT_FOUND"] == 1


def test_replay_refuses_check_combination(tmp_path, capsys):
    """--offline-replay + --check is refused with exit 2 and a stderr message:
    --check would spawn verify_citations.py's standing gate, which fetches
    ~17 citation URLs online -- incompatible with the zero-network replay
    contract. The refusal fires before any fixture/network work."""
    fixture_path = tmp_path / "fixture.json"
    fixture_path.write_text(json.dumps(_replay_fixture(), ensure_ascii=False),
                            encoding="utf-8")
    assert la.main(["--offline-replay", str(fixture_path), "--check"]) == 2
    err = capsys.readouterr().err
    assert "--check" in err and "offline" in err


def test_run_standing_gate_maps_verdicts(monkeypatch):
    payload = [{"key": "k", "verdict": "UNVERIFIED_BLOCKED"},
               {"key": "k2", "verdict": "VERIFIED"},
               {"key": "k3", "verdict": "NOT_FOUND"}]

    def fake_run(cmd, **kwargs):
        tmpfile = Path(cmd[cmd.index("--json") + 1])
        tmpfile.write_text(json.dumps(payload), encoding="utf-8")
        return subprocess.CompletedProcess(cmd, 0, stdout="", stderr="")

    monkeypatch.setattr(la.subprocess, "run", fake_run)
    assert la.run_standing_gate(ROOT) == [
        {"key": "k", "verdict": "BLOCKED"},
        {"key": "k2", "verdict": "VERIFIED"},
        {"key": "k3", "verdict": "NOT_FOUND"}]


def test_run_standing_gate_failures_become_error_entries(monkeypatch):
    """Any subprocess failure -> {"error": ...}; --check must never crash."""
    monkeypatch.setattr(
        la.subprocess, "run",
        lambda cmd, **kw: subprocess.CompletedProcess(cmd, 3, stdout="", stderr="boom"))
    gate = la.run_standing_gate(ROOT)
    assert isinstance(gate, dict) and "error" in gate and "3" in gate["error"]
    # exit 0 but no --json file written
    monkeypatch.setattr(
        la.subprocess, "run",
        lambda cmd, **kw: subprocess.CompletedProcess(cmd, 0, stdout="", stderr=""))
    gate = la.run_standing_gate(ROOT)
    assert isinstance(gate, dict) and "error" in gate
    # subprocess raises (timeout etc.)
    def boom(cmd, **kw):
        raise subprocess.TimeoutExpired(cmd, 300)
    monkeypatch.setattr(la.subprocess, "run", boom)
    gate = la.run_standing_gate(ROOT)
    assert isinstance(gate, dict) and "error" in gate


def test_stub_transport_matching_and_raise():
    resp = {
        "https://api.openalex.org/works/W1": {"status": 200, "body": {"id": "W1"}},
        "https://api.openalex.org/works?filter=cites%3AW9&per-page=50":
            {"status": 200, "body": {"results": []}},
        "*": {"status": 200, "body": {"meta": {"count": 0}}},
    }
    t = la.StubTransport(resp)
    # exact url wins over any params key
    assert t("https://api.openalex.org/works/W1", {}) == (200, {"id": "W1"})
    # url + sorted params query string
    assert la.StubTransport._query_key(
        "https://api.openalex.org/works", {"per-page": "50", "filter": "cites:W9"}) == \
        "https://api.openalex.org/works?filter=cites%3AW9&per-page=50"
    assert t("https://api.openalex.org/works",
             {"per-page": "50", "filter": "cites:W9"}) == (200, {"results": []})
    # wildcard fallback
    assert t("https://api.openalex.org/works", {"search": "anything"}) == \
        (200, {"meta": {"count": 0}})
    # unknown -> (404, None) when no wildcard exists
    t_nowild = la.StubTransport(
        {"https://api.openalex.org/works/W1": {"status": 200, "body": {"id": "W1"}}})
    assert t_nowild("https://api.openalex.org/works/W404", {}) == (404, None)
    # {"__raise__": "message"} -> FetchError (drives BLOCKED paths)
    raising = la.StubTransport({"*": {"status": 200, "body": {"__raise__": "rate limited"}}})
    with pytest.raises(la.FetchError):
        raising("https://api.openalex.org/works", {})
    # exact-url key takes precedence over a params key for the same url
    both = la.StubTransport({
        "https://api.openalex.org/works": {"status": 200, "body": {"exact": True}},
        "https://api.openalex.org/works?search=x": {"status": 200, "body": {"params": True}},
    })
    assert both("https://api.openalex.org/works", {"search": "x"}) == (200, {"exact": True})


def test_load_api_key_env_and_file(monkeypatch, tmp_path):
    monkeypatch.setenv("OPENALEX_API_KEY", "sk-from-env")
    assert la.load_api_key() == "sk-from-env"  # env wins
    monkeypatch.delenv("OPENALEX_API_KEY", raising=False)
    monkeypatch.setenv("HOME", str(tmp_path))  # no key file here
    assert la.load_api_key() is None
    cfg = tmp_path / ".config" / "duckbench-rir"
    cfg.mkdir(parents=True)
    keyfile = cfg / "openalex_key"
    keyfile.write_text("sk-from-file\n", encoding="utf-8")
    keyfile.chmod(0o600)
    assert la.load_api_key() == "sk-from-file"  # 600 file honored
    keyfile.chmod(0o644)
    assert la.load_api_key() is None  # loose permissions -> ignored


def test_check_key_verdicts():
    assert la.check_key(lambda u, p: (403, {"error": "invalid api key"}), "sk-x") == "bad"
    # body-based detection regardless of status (mirrors TransportFetcher._request)
    assert la.check_key(lambda u, p: (200, {"error": "Invalid API key"}), "sk-x") == "bad"
    assert la.check_key(lambda u, p: (200, {"meta": {
        "notice": "No API key supplied. Requests will count toward your free daily "
                  "budget."}}), "sk-x") == "notice"
    assert la.check_key(lambda u, p: (200, {"meta": {"count": 1}}), "sk-x") == "ok"

    def boom(u, p):
        raise RuntimeError("dns down")
    assert la.check_key(boom, "sk-x") == "error"  # operational, not a key verdict


def test_main_bad_key_writes_report_exit2(tmp_repo, monkeypatch, capsys):
    """403 on the key probe -> BAD_KEY line (no key value), report written, exit 2."""
    monkeypatch.setattr(la, "http_transport",
                        lambda u, p: (403, {"error": "invalid api key"}))
    monkeypatch.setenv("KB_ROOT", str(tmp_repo))
    monkeypatch.setenv("OPENALEX_API_KEY", "sk-SUPERSECRET")
    out = tmp_repo / "gen" / "report.json"
    assert la.main(["--json", str(out), "--transport", "stdlib"]) == 2
    captured = capsys.readouterr()
    assert "BAD_KEY: OpenAlex API key rejected" in captured.err
    assert "sk-SUPERSECRET" not in captured.err and "sk-SUPERSECRET" not in captured.out
    blob = out.read_text(encoding="utf-8")
    rep = json.loads(blob)
    assert rep["counts"]["BAD_KEY"] > 0
    assert "sk-SUPERSECRET" not in blob  # key never reaches the report


def test_cli_missing_pyalex_exit2_no_key_leak(tmp_path):
    """LIT_AUDIT_FORCE_NO_PYALEX=1 -> pyalex message, exit 2, key value nowhere."""
    out = tmp_path / "x.json"
    r = subprocess.run(
        [sys.executable, str(LIT_AUDIT), "--json", str(out)],
        capture_output=True, text=True,
        env=dict(os.environ, OPENALEX_API_KEY="sk-SUPERSECRET",
                 LIT_AUDIT_FORCE_NO_PYALEX="1"))
    assert r.returncode == 2
    assert "pyalex not installed: python3 -m pip install pyalex" in r.stderr
    assert "sk-SUPERSECRET" not in r.stdout and "sk-SUPERSECRET" not in r.stderr
    # M2: even this exit path writes an inspectable minimal report, key-free
    rep = json.loads(out.read_text(encoding="utf-8"))
    assert rep["error"] == "pyalex not installed"
    assert rep["counts"] == {v: 0 for v in la.VERDICTS}
    assert "sk-SUPERSECRET" not in out.read_text(encoding="utf-8")


def test_transport_error_redacts_api_key():
    """M1: api_key=... inside a transport exception text is redacted before it
    reaches the FetchError message."""
    def leaky(url, params):
        raise RuntimeError(
            "GET https://api.openalex.org/works?api_key=sk-SECRET&per-page=1 failed")
    with pytest.raises(la.FetchError) as ei:
        la.TransportFetcher(leaky).lookup("doi", "10.1/x")
    assert "api_key=REDACTED" in ei.value.message
    assert "sk-SECRET" not in ei.value.message


def test_check_key_warning_redacts_api_key(capsys):
    def leaky(url, params):
        raise RuntimeError("timeout on ?api_key=sk-SECRET&per-page=1")
    assert la.check_key(leaky, "sk-k") == "error"
    err = capsys.readouterr().err
    assert "api_key=REDACTED" in err and "sk-SECRET" not in err


def test_cli_replay_deterministic_bytes(tmp_path):
    """M3: two runs with the same fixture + output path produce byte-identical
    report files."""
    fixture_path = tmp_path / "fixture.json"
    fixture_path.write_text(json.dumps(_replay_fixture(), ensure_ascii=False),
                            encoding="utf-8")
    out_path = tmp_path / "out" / "report.json"
    argv = [sys.executable, str(LIT_AUDIT), "--offline-replay", str(fixture_path),
            "--json", str(out_path)]
    env = {k: v for k, v in os.environ.items() if k != "OPENALEX_API_KEY"}
    r1 = subprocess.run(argv, capture_output=True, text=True, env=env)
    assert r1.returncode == 1, r1.stdout + r1.stderr
    first = out_path.read_bytes()
    r2 = subprocess.run(argv, capture_output=True, text=True, env=env)
    assert r2.returncode == 1, r2.stdout + r2.stderr
    assert out_path.read_bytes() == first


class _StubResponse:
    def __init__(self, status_code, body):
        self.status_code = status_code
        self._body = body

    def json(self):
        if self._body is None:
            raise ValueError("no json body")
        return self._body


class _StubPyalexSession:
    calls = []
    response = None

    @classmethod
    def get(cls, url, params=None, auth=None):
        cls.calls.append({"url": url, "params": params, "auth": auth})
        return cls.response


def _install_stub_pyalex(monkeypatch):
    """Inject a stub pyalex module into sys.modules (pyalex is not installed
    in this env); returns (module, session class)."""
    class _Config:
        api_key = None

    class _Api:
        @staticmethod
        def _get_requests_session():
            return _StubPyalexSession

        class OpenAlexAuth:
            def __init__(self, config):
                self.config = config

    module = types.SimpleNamespace(config=_Config(), api=_Api)
    monkeypatch.setitem(sys.modules, "pyalex", module)
    return module, _StubPyalexSession


def test_pyalex_transport_keyed_default(monkeypatch):
    """A: PyalexTransport is the keyed default -- sets pyalex.config.api_key
    and GETs the same url/params through pyalex's session+auth layer; the key
    never reaches a returned body. LIT_AUDIT_DELAY=0: the politeness delay
    (real transports only, default 0.15s) must not slow tests."""
    monkeypatch.setenv("LIT_AUDIT_DELAY", "0")
    module, session = _install_stub_pyalex(monkeypatch)
    session.calls = []
    session.response = _StubResponse(200, {"id": "W1"})
    t = la.PyalexTransport(api_key="sk-t")
    assert module.config.api_key == "sk-t"
    assert t("https://api.openalex.org/works", {"per-page": "1"}) == (200, {"id": "W1"})
    call = session.calls[-1]
    assert call["url"] == "https://api.openalex.org/works"
    assert call["params"] == {"per-page": "1"}
    assert call["auth"].config is module.config  # Bearer header source
    assert "sk-t" not in json.dumps({"id": "W1"})
    # non-JSON body -> (status, None); unkeyed construction touches nothing
    session.response = _StubResponse(200, None)
    assert t("https://api.openalex.org/works", {}) == (200, None)
    module.config.api_key = None
    session.calls = []
    la.PyalexTransport()
    assert module.config.api_key is None and session.calls == []


def test_select_transport_identity(monkeypatch):
    """Fix round 2: _select_transport is pure and returns the right object
    without any network (identity assertions)."""
    module, _session = _install_stub_pyalex(monkeypatch)
    t = la._select_transport("pyalex", "sk-sel")
    assert isinstance(t, la.PyalexTransport) and module.config.api_key == "sk-sel"
    assert la._select_transport("stdlib") is la.http_transport
    monkeypatch.setitem(sys.modules, "pyalex", None)
    with pytest.raises(ImportError):
        la._select_transport("pyalex")
    with pytest.raises(ValueError):
        la._select_transport("bogus")


def test_online_data_path_uses_selected_transport(tmp_repo, tmp_path, monkeypatch):
    """Fix round 2: verify_all's lookups go through the SELECTED transport --
    the pyalex stub session when --transport pyalex (default), the stdlib
    http_transport when --transport stdlib. LIT_AUDIT_DELAY=0: the politeness
    delay (real transports only) must not slow tests."""
    monkeypatch.setenv("LIT_AUDIT_DELAY", "0")
    module, session = _install_stub_pyalex(monkeypatch)
    session.calls = []
    session.response = _StubResponse(200, _openalex_work())
    monkeypatch.setenv("KB_ROOT", str(tmp_repo))
    monkeypatch.setenv("OPENALEX_API_KEY", "sk-stub")
    out = tmp_path / "r.json"
    code = la.main(["--json", str(out), "--no-snowball", "--transport", "pyalex"])
    assert isinstance(code, int)
    assert len(session.calls) > 1  # key probe + verify_all lookups via pyalex
    assert all(c["url"].startswith("https://api.openalex.org/") for c in session.calls)
    assert "sk-stub" not in out.read_text(encoding="utf-8")
    # stdlib selection: lookups route through http_transport, pyalex untouched
    seen = []

    def fake_stdlib(url, params):
        seen.append(url)
        return 200, _openalex_work()

    monkeypatch.setattr(la, "http_transport", fake_stdlib)
    session.calls = []
    la.main(["--json", str(tmp_path / "r2.json"), "--no-snowball",
             "--transport", "stdlib"])
    assert seen and all(u.startswith("https://api.openalex.org/") for u in seen)
    assert not session.calls  # the pyalex stub was never invoked


def test_pyalex_missing_prints_message_exit2(tmp_repo, monkeypatch, capsys):
    """A: missing pyalex (None in sys.modules) -> PyalexTransport raises
    ImportError with the exact message, and main()'s default path prints it,
    writes the minimal report, and exits 2."""
    monkeypatch.setitem(sys.modules, "pyalex", None)  # import raises ImportError
    with pytest.raises(ImportError) as ei:
        la.PyalexTransport()
    assert str(ei.value) == "pyalex not installed: python3 -m pip install pyalex"
    monkeypatch.setenv("KB_ROOT", str(tmp_repo))
    monkeypatch.delenv("OPENALEX_API_KEY", raising=False)
    out = tmp_repo / "gen" / "report.json"
    assert la.main(["--json", str(out)]) == 2  # default --transport pyalex
    err = capsys.readouterr().err
    assert "pyalex not installed: python3 -m pip install pyalex" in err
    rep = json.loads(out.read_text(encoding="utf-8"))
    assert rep["error"] == "pyalex not installed"
    assert rep["counts"] == {v: 0 for v in la.VERDICTS}

# ---------- Task 5: audit.py --online (D7/D8 merge) + ontology-required sync ----------
# The online leg is exercised through LIT_AUDIT_REPLAY (lit_audit.py
# --offline-replay): fixture-driven StubTransport, zero network, zero pyalex.

def _run_audit_env(root, *args, **env_extra):
    """Run audit.py with a controlled env: KB_ROOT points at the tmp copy and
    the online-leg hooks (LIT_AUDIT_REPLAY / LIT_AUDIT_FORCE_NO_PYALEX /
    OPENALEX_API_KEY) are stripped from the ambient env before extras apply,
    so tests never depend on the developer's shell."""
    env = {k: v for k, v in os.environ.items()
           if k not in ("KB_ROOT", "LIT_AUDIT_REPLAY",
                        "LIT_AUDIT_FORCE_NO_PYALEX", "OPENALEX_API_KEY")}
    env["KB_ROOT"] = str(root)
    env.update({k: str(v) for k, v in env_extra.items()})
    return subprocess.run(
        [sys.executable, str(AUDIT), *args],
        capture_output=True, text=True, cwd=str(root), env=env)


def _t5_raw_work(**over):
    """Raw OpenAlex-shaped payload for the replay fixture."""
    w = {
        "id": "https://openalex.org/W5SEED",
        "doi": "https://doi.org/10.1111/seed-one",
        "title": "Seed Paper One",
        "publication_year": 2020,
        "authorships": [{"author": {"display_name": "A Author"}}],
        "primary_location": {"source": {"display_name": "JMLR"}},
        "referenced_works": [],
        "cited_by_count": 3,
    }
    w.update(over)
    return w


def _t5_fixture():
    """Replay fixture: one VERIFIED seed (whose referenced_works feed D8), one
    METADATA_MISMATCH (matched work, year conflict), one NOT_FOUND (404), one
    NO_INDEX (non-academic), one BLOCKED (wildcard transport error). The
    wildcard '*' raise also swallows the forward/query legs so discovery sees
    only the backward candidate."""
    return {
        "lits": [
            {"id": "LIT:t5:ok", "type": "LiteratureSource",
             "data": {"title": "Seed Paper One", "doi": "10.1111/seed-one",
                      "authors": ["A Author"], "published_at": "2020"},
             "source_refs": []},
            {"id": "LIT:t5:mm", "type": "LiteratureSource",
             "data": {"title": "Mismatched Paper", "doi": "10.9999/mm",
                      "authors": ["B Person"], "published_at": "2020"},
             "source_refs": []},
            {"id": "LIT:t5:nf", "type": "LiteratureSource",
             "data": {"title": "A Paper No Index Knows", "doi": "10.9999/nope"},
             "source_refs": []},
            {"id": "LIT:t5:ni", "type": "LiteratureSource",
             "data": {"title": "PROV-DM: The PROV Data Model",
                      "url": "https://www.w3.org/TR/prov-dm"},
             "source_refs": []},
            {"id": "LIT:t5:blk", "type": "LiteratureSource",
             "data": {"title": "Blocked Paper", "doi": "10.9999/blk"},
             "source_refs": []},
        ],
        "transport_responses": {
            "https://api.openalex.org/works/https://doi.org/10.1111/seed-one":
                {"status": 200,
                 "body": _t5_raw_work(referenced_works=["https://openalex.org/W_OUT"])},
            "https://api.openalex.org/works/https://doi.org/10.9999/mm":
                {"status": 200,
                 "body": _t5_raw_work(id="https://openalex.org/W5MM",
                                      doi="https://doi.org/10.9999/mm",
                                      title="Mismatched Paper", publication_year=2015,
                                      authorships=[{"author": {"display_name": "B Person"}}])},
            # exact 404 beats the wildcard raise: honest NOT_FOUND
            "https://api.openalex.org/works/https://doi.org/10.9999/nope":
                {"status": 404, "body": None},
            # referenced_works are lowercased by the normalizer -> /works/w_out
            "https://api.openalex.org/works/w_out":
                {"status": 200,
                 "body": _t5_raw_work(id="https://openalex.org/W_OUT",
                                      doi="https://doi.org/10.9999/out",
                                      title="Unlisted Discovery From The Citation Net",
                                      publication_year=2021)},
            "*": {"status": 200, "body": {"__raise__": "rate limited"}},
        },
    }


def test_audit_online_merges_d7_findings(tmp_repo, tmp_path):
    """--online with LIT_AUDIT_REPLAY: lit_audit runs offline against the
    fixture and audit merges its verdicts into D7/D8 findings; exit stays 0
    (WARN/INFO never fail), the online report lands in the tmp repo."""
    fixture = _t5_fixture()
    fpath = tmp_path / "lit-fixture.json"
    fpath.write_text(json.dumps(fixture, ensure_ascii=False), encoding="utf-8")
    r = _run_audit_env(tmp_repo, "--online", LIT_AUDIT_REPLAY=str(fpath))
    assert r.returncode == 0, r.stdout + r.stderr
    rep = _report(tmp_repo)
    assert rep["summary"].get("HARD", 0) == 0
    mm = _findings(tmp_repo, "lit-metadata-mismatch")
    assert len(mm) == 1 and mm[0]["dim"] == "D7" and mm[0]["severity"] == "WARN"
    assert "LIT:t5:mm" in mm[0]["detail"] and "year" in mm[0]["detail"]
    nf = _findings(tmp_repo, "lit-not-found")
    assert len(nf) == 1 and nf[0]["dim"] == "D7" and nf[0]["severity"] == "WARN"
    assert "LIT:t5:nf" in nf[0]["detail"]
    blk = _findings(tmp_repo, "lit-blocked")
    assert len(blk) == 1 and blk[0]["dim"] == "D7" and blk[0]["severity"] == "INFO"
    assert "LIT:t5:blk" in blk[0]["detail"]
    ni = _findings(tmp_repo, "lit-no-index")
    assert len(ni) == 1 and ni[0]["dim"] == "D7" and ni[0]["severity"] == "INFO"
    assert "LIT:t5:ni" in ni[0]["detail"]
    cand = _findings(tmp_repo, "lit-candidate")
    assert len(cand) == 1 and cand[0]["dim"] == "D8" and cand[0]["severity"] == "INFO"
    assert "Unlisted Discovery From The Citation Net" in cand[0]["detail"]
    assert "score 1" in cand[0]["detail"]
    # the online leg's own report is persisted next to audit-report.json
    lit_rep = json.loads(
        (tmp_repo / "kb" / "generated" / "lit-audit-report.json").read_text())
    assert lit_rep["counts"]["VERIFIED"] == 1
    assert lit_rep["counts"]["METADATA_MISMATCH"] == 1
    assert lit_rep["counts"]["NOT_FOUND"] == 1


def test_audit_online_skips_cleanly_without_report(tmp_repo):
    """No replay + forced missing pyalex: lit_audit exits 2 -> one INFO
    lit-audit-skipped finding, no D7 merge, audit exit stays 0, HARD 0."""
    r = _run_audit_env(tmp_repo, "--online", LIT_AUDIT_FORCE_NO_PYALEX="1")
    assert r.returncode == 0, r.stdout + r.stderr
    rep = _report(tmp_repo)
    assert rep["summary"].get("HARD", 0) == 0
    skipped = _findings(tmp_repo, "lit-audit-skipped")
    assert len(skipped) == 1
    assert skipped[0]["dim"] == "D7" and skipped[0]["severity"] == "INFO"
    assert "2" in skipped[0]["detail"] and "pyalex" in skipped[0]["detail"]
    for absent in ("lit-metadata-mismatch", "lit-not-found", "lit-blocked",
                   "lit-no-index", "lit-candidate", "lit-audit-report-missing"):
        assert not _findings(tmp_repo, absent)


def test_audit_online_never_merges_stale_report_after_lit_audit_failure(tmp_repo, tmp_path):
    """A stale lit-audit-report.json from an earlier run must not be merged
    when this run's lit_audit fails: audit.py points the subprocess at a
    run-unique tmp report path and only promotes it to the canonical path on
    rc 0/1. A replay fixture that does not exist crashes lit_audit before it
    writes anything (traceback -> exit 1, no report), so the online leg ends
    in one lit-audit-skipped/lit-audit-report-missing INFO, audit exit stays
    0, and no D7 verdict finding is derived from the stale content."""
    gen = tmp_repo / "kb" / "generated"
    stale = {
        "schema_version": "lit-audit-0.1.0",
        "counts": {"VERIFIED": 0, "METADATA_MISMATCH": 1, "NOT_FOUND": 0,
                   "BLOCKED": 0, "BAD_KEY": 0, "NO_INDEX": 0},
        "coverage": {},
        "results": [{"id": "LIT:t5:stale", "verdict": "METADATA_MISMATCH",
                     "matched_work": None,
                     "field_checks": {"title": "mismatch", "authors": "unknown",
                                      "year": "unknown"},
                     "evidence": {"identifier_used": "10.9999/stale",
                                  "source": "openalex"}}],
        "discovery": {"candidates": []},
    }
    (gen / "lit-audit-report.json").write_text(json.dumps(stale), encoding="utf-8")
    missing_fixture = tmp_path / "no-such-fixture.json"  # never created -> crash
    r = _run_audit_env(tmp_repo, "--online", LIT_AUDIT_REPLAY=str(missing_fixture))
    assert r.returncode == 0, r.stdout + r.stderr
    rep = _report(tmp_repo)
    assert rep["summary"].get("HARD", 0) == 0
    # nothing from the stale report was merged
    assert not _findings(tmp_repo, "lit-metadata-mismatch")
    assert not _findings(tmp_repo, "lit-not-found")
    failed = (_findings(tmp_repo, "lit-audit-skipped")
              + _findings(tmp_repo, "lit-audit-report-missing"))
    assert len(failed) == 1
    # this run's tmp artifact was cleaned up; the stale canonical file was
    # left untouched on disk (stale, but never merged into the audit report)
    assert not (gen / "lit-audit-report.tmp.json").exists()
    assert (gen / "lit-audit-report.json").exists()


def test_d3_ontology_required_subset_of_required_fields(tmp_repo):
    """Leg (d) of the D3 meta-check: clean repo has no table-drift; an
    ontology-required field absent from audit REQUIRED_FIELDS -> WARN
    table-drift naming 'ontology required vs REQUIRED_FIELDS'."""
    r = _run_audit(tmp_repo)
    assert r.returncode == 0, r.stdout + r.stderr
    assert not _findings(tmp_repo, "table-drift")
    onto_path = tmp_repo / "kb" / "ontology" / "ontology.json"
    onto = json.loads(onto_path.read_text())
    onto["types"]["Claim"]["required"].append("ghost_x")
    onto_path.write_text(json.dumps(onto, ensure_ascii=False, indent=1) + "\n")
    # keep validate.py from turning ghost_x into data errors: the meta-check
    # (not validate) is the mechanism under test
    vpath = tmp_repo / "scripts" / "kb" / "validate.py"
    vtext = vpath.read_text()
    assert 'TYPES[typ]["required"]' in vtext, "validate.py required loop moved"
    vpath.write_text(vtext.replace('TYPES[typ]["required"]', "[]"))
    r = _run_audit(tmp_repo)
    assert r.returncode == 0, r.stdout + r.stderr  # WARN-only, never HARD
    drifts = _findings(tmp_repo, "table-drift")
    assert drifts, r.stdout
    assert any("ontology required vs REQUIRED_FIELDS" in d["detail"] for d in drifts), r.stdout


def test_record_history_includes_d7_d8_dims(tmp_repo, tmp_path):
    """--online --record: the history line's by_dim covers D1..D8 (D7/D8 never
    KeyError) and its sums equal the total findings count."""
    fixture = _t5_fixture()
    fpath = tmp_path / "lit-fixture.json"
    fpath.write_text(json.dumps(fixture, ensure_ascii=False), encoding="utf-8")
    r = _run_audit_env(tmp_repo, "--online", "--record", LIT_AUDIT_REPLAY=str(fpath))
    assert r.returncode == 0, r.stdout + r.stderr
    lines = (tmp_repo / "kb" / "generated" / "audit-history.jsonl").read_text().splitlines()
    assert len(lines) == 1
    rec = json.loads(lines[0])
    assert {"D1", "D2", "D3", "D4", "D5", "D6"} <= set(rec["by_dim"])
    rep = _report(tmp_repo)
    total = sum(rec["by_dim"][d][s] for d in rec["by_dim"] for s in ("HARD", "WARN", "INFO"))
    assert total == len(rep["findings"])
    assert rec["by_dim"]["D7"]["WARN"] >= 1  # mismatch + not-found merged in
    assert rec["HARD"] == 0


# ---------- Fix round 1 (review): bounded retry + politeness delay ----------
# Retry lives in TransportFetcher._request; the stub transports here are plain
# functions, so none of these sleep (delays live in the real transports only).

def test_transport_fetcher_retry_recovers_after_one_503():
    """One 503 then 200: the retryable failure costs exactly one extra attempt
    and the lookup succeeds; the same holds for a transport exception."""
    calls = {"n": 0}

    def flaky(url, params):
        calls["n"] += 1
        if calls["n"] == 1:
            return 503, None
        return 200, _openalex_work()

    w = la.TransportFetcher(flaky).lookup("doi", "10.1/x")
    assert calls["n"] == 2
    assert w["title"] == "Deep Reinforcement Learning that Matters"
    raised = {"n": 0}

    def raising_once(url, params):
        raised["n"] += 1
        if raised["n"] == 1:
            raise RuntimeError("connection reset")
        return 200, _openalex_work()

    assert la.TransportFetcher(raising_once).lookup("doi", "10.1/x") is not None
    assert raised["n"] == 2


def test_transport_fetcher_retry_exhausts_after_max_retries():
    """Always 503: FetchError (status 503) raised after exactly
    1 + MAX_RETRIES calls, with the final attempt's error."""
    calls = {"n": 0}

    def always_503(url, params):
        calls["n"] += 1
        return 503, None

    with pytest.raises(la.FetchError) as ei:
        la.TransportFetcher(always_503).lookup("doi", "10.1/x")
    assert calls["n"] == 1 + la.MAX_RETRIES
    assert ei.value.status == 503


def test_transport_fetcher_never_retries_403_or_404():
    """403 -> BadKeyError after one call; 404 -> None after one call; neither
    burns retry budget."""
    calls = {"n": 0}

    def forbidden(url, params):
        calls["n"] += 1
        return 403, {"error": "invalid api key"}

    with pytest.raises(la.BadKeyError):
        la.TransportFetcher(forbidden).lookup("doi", "10.1/x")
    assert calls["n"] == 1
    calls["n"] = 0

    def gone(url, params):
        calls["n"] += 1
        return 404, None

    assert la.TransportFetcher(gone).lookup("doi", "10.1/x") is None
    assert calls["n"] == 1


def test_politeness_delay_env_override_no_sleep(monkeypatch):
    """LIT_AUDIT_DELAY=0 disables the default POLITE_DELAY_S sleep entirely
    (returns immediately); the default constant is the spec-mandated 0.15s."""
    monkeypatch.setenv("LIT_AUDIT_DELAY", "0")
    assert la.POLITE_DELAY_S == 0.15
    la._politeness_delay()  # must return without sleeping
    monkeypatch.setenv("LIT_AUDIT_RETRY_BACKOFF", "0")
    la._retry_backoff()  # same for the retry backoff
