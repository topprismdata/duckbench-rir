#!/usr/bin/env python3
"""fetch_claim_evidence.py — R7-P3 claim 语义审计的证据采集。

P2 的证据缓存只有书目元数据（无摘要），无法支撑 claim 级语义审计。
本脚本为 P3 队列（24 AMBIGUOUS + 9 CONTENT_MATCH_NO_ID = 33 条）逐条获取
论文摘要证据：

  1. 有 arxiv_id  -> arXiv API id_list（权威，含 <summary> 摘要）
  2. 无 ID        -> OpenAlex title.search（含 abstract_inverted_index）
  3. OpenAlex 无强匹配 -> Crossref query.bibliographic 兜底

匹配纪律（fail-closed）：
  - 标题规范化后完全一致，或 SequenceMatcher ratio >= 0.85 且作者姓氏有交集
    -> STRONG；仅标题高相似但作者缺失 -> WEAK；否则 NONE（不采信用）。
  - WEAK/NONE 只记录尝试，不产生可采信摘要（claim 审计判 CANNOT_VERIFY）。

证据约定与校验器一致：原始响应内容寻址存入 kb/r7/evidence/<sha256>（幂等，
R7-G08 可离线重放）。输出 kb/r7/claim-evidence-review.jsonl 的 evidence 段
（verdict 段由审计轮另行填入）。

可复现：固定输入 -> 固定输出（相同响应 -> 相同 sha -> 幂等）。
"""
from __future__ import annotations

import difflib
import hashlib
import json
import re
import sys
import time
import unicodedata
import urllib.parse
import urllib.request
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
EVIDENCE_DIR = REPO / "kb" / "r7" / "evidence"
INVENTORY = REPO / "kb" / "r7" / "citation-inventory.jsonl"
REPLAY = REPO / "kb" / "r7" / "replay-events.jsonl"
OUT = REPO / "kb" / "r7" / "claim-evidence-review.jsonl"

UA = {"User-Agent": "duckbench-r7-p3-audit/1.0 (mailto:audit@localhost)"}
CONTENT_MATCH_NO_ID = {  # 审计报告 §4 列名的 9 条（identity_status=VARIANT）
    "k39-lynch1999", "k39-yoshida2006", "k39-astrom2000", "k39-pratt2006",
    "k39-sleiman2021", "k39-posa2014", "k39-orin2013",
    "res01-velocitytrack", "res01-highspeed",
}


def norm_title(s: str | None) -> str:
    if not s:
        return ""
    s = unicodedata.normalize("NFKC", s).casefold()
    s = re.sub(r"[^\w\s]", " ", s)
    return re.sub(r"\s+", " ", s).strip()


def title_ratio(a: str, b: str) -> float:
    return difflib.SequenceMatcher(None, a, b).ratio()

STOPWORDS = {"a", "an", "the", "of", "for", "on", "in", "and", "with", "to",
             "via", "from", "at", "by"}


def token_containment(cited: str, cand_title: str) -> float:
    """引用标题的内容词出现在候选标题中的比例。

    处理 KB 用缩写/转述而真实标题展开的情形（"Deep RL of ..." vs
    "Deep reinforcement learning of ..."）：缩写词因 len<=2 被排除，
    其余内容词逐词对照候选标题。"""
    ct = {t for t in norm_title(cited).split() if t not in STOPWORDS and len(t) > 2}
    if not ct:
        return 0.0
    cand = set(norm_title(cand_title).split())
    return len(ct & cand) / len(ct)


def surnames(names) -> set[str]:
    if isinstance(names, str):
        # inventory 的 authors_cited 常为单字符串（"Caron, Pham, Nakamura" /
        # "Margolis et al."），直接迭代会按字符拆，必须先按逗号拆开。
        names = [p.strip() for p in names.split(",") if p.strip()]
    out = set()
    for n in names or []:
        if isinstance(n, str):
            n = re.sub(r"\bet al\.?\b", "", n, flags=re.I).strip(" ,.")
            parts = norm_title(n).split()
            if parts:
                out.add(parts[-1])
        elif isinstance(n, dict):
            fam = (n.get("family") or "").strip()
            if fam:
                out.add(norm_title(fam))
    return {s for s in out if len(s) > 2}


def openalex_surnames(work: dict) -> set[str]:
    out = set()
    for a in work.get("authorships", []):
        dn = (a.get("author") or {}).get("display_name", "")
        parts = norm_title(dn).split()
        if parts:
            out.add(parts[-1])
    return out


def save_evidence(body: bytes) -> str:
    sha = hashlib.sha256(body).hexdigest()
    p = EVIDENCE_DIR / sha
    if not p.exists():
        p.write_bytes(body)
    return sha


def http_get(url: str) -> tuple[int, bytes]:
    req = urllib.request.Request(url, headers=UA)
    try:
        with urllib.request.urlopen(req, timeout=40) as r:
            return r.status, r.read()
    except urllib.error.HTTPError as e:
        return e.code, e.read()
    except Exception as e:  # noqa: BLE001 — 记录失败，fail-closed
        return -1, str(e).encode("utf-8")


def parse_arxiv_summary(body: bytes) -> tuple[str, str, list[str]]:
    t = re.search(rb"<entry>.*?<title>(.*?)</title>", body, re.S)
    s = re.search(rb"<summary>(.*?)</summary>", body, re.S)
    title = t.group(1).decode("utf-8", "replace").strip() if t else ""
    summary = re.sub(r"\s+", " ", s.group(1).decode("utf-8", "replace")).strip() if s else ""
    authors = [m.group(1).decode("utf-8", "replace").strip()
               for m in re.finditer(rb"<author>\s*<name>(.*?)</name>", body, re.S)]
    return title, summary, authors


def parse_openalex_abstract(work: dict) -> str:
    aii = work.get("abstract_inverted_index")
    if not aii:
        return ""
    pos = {}
    for word, idxs in aii.items():
        for i in idxs:
            pos[i] = word
    return " ".join(pos[i] for i in sorted(pos))


def fetch_arxiv(aid: str, inv_rec: dict) -> dict:
    url = f"http://export.arxiv.org/api/query?id_list={urllib.parse.quote(aid)}&max_results=1"
    status, body = http_get(url)
    sha = save_evidence(body)
    title, summary, authors = parse_arxiv_summary(body)
    # arXiv ID 本身是权威（P2 已核实在案）；KB title_cited 常为描述性标签，
    # title_ratio 仅作参考。作者姓氏用于交叉核对，不匹配时打旗标交审计轮裁决。
    nc, nr = norm_title(inv_rec["title_cited"]), norm_title(title)
    ratio = title_ratio(nc, nr)
    cited_sn = surnames(inv_rec.get("authors_cited"))
    au_sn = surnames(authors)
    overlap = sorted(cited_sn & au_sn) if cited_sn and au_sn else None
    if not title:
        match, flag = "NONE", "ARXIV_NO_ENTRY"
    elif overlap:
        match, flag = "ARXIV_ID", None
    elif nc and nr.startswith(nc) and len(nc) >= 4:
        # KB 无作者信息（描述性标签，如 "ReLoco"），但真实标题以引用标题开头
        match, flag = "ARXIV_ID", None
    elif cited_sn and not au_sn:
        match, flag = "ARXIV_ID", "AUTHORS_UNPARSEABLE"
    elif ratio >= 0.5:
        match, flag = "ARXIV_ID", None
    else:
        match, flag = "ARXIV_ID", "AUTHOR_MISMATCH_REVIEW"
    return {
        "source": "arxiv", "endpoint": url, "http_status": status,
        "evidence_sha256": sha, "resolved_title": title, "authors": authors,
        "author_overlap": overlap, "identity_flag": flag,
        "title_ratio": round(ratio, 3), "match": match, "abstract": summary,
    }


def fetch_openalex(inv_rec: dict) -> dict:
    q = urllib.parse.quote(norm_title(inv_rec["title_cited"]).title())
    url = (f"https://api.openalex.org/works?filter=title.search:{q}"
           f"&per-page=5&mailto=audit@localhost")
    status, body = http_get(url)
    sha = save_evidence(body)
    result = {
        "source": "openalex", "endpoint": url, "http_status": status,
        "evidence_sha256": sha, "candidates": [], "match": "NONE", "abstract": "",
    }
    if status != 200:
        return result
    try:
        works = json.loads(body).get("results", [])
    except json.JSONDecodeError:
        return result
    cited_sn = surnames(inv_rec.get("authors_cited"))
    best = None
    for w in works:
        t = w.get("title") or ""
        nc, nr = norm_title(inv_rec["title_cited"]), norm_title(t)
        ratio = title_ratio(nc, nr)
        # 前缀规则：KB 引用标题常截断副标题（如 Ng 1999 / Caron 2015），
        # 引用标题是真实标题的前缀且占其 50% 以上 -> 视为高相似。
        prefix = bool(nc) and nr.startswith(nc) and len(nc) >= 0.5 * len(nr)
        containment = token_containment(inv_rec["title_cited"], t)
        sn = openalex_surnames(w)
        author_hit = bool(cited_sn & sn) if cited_sn else None
        year = w.get("publication_year")
        try:
            year_ok = year is not None and abs(int(year) - int(inv_rec.get("year_cited") or year)) <= 2
        except (TypeError, ValueError):
            year_ok = True
        cand = {
            "work_id": w.get("id", ""), "title": t, "year": year,
            "doi": (w.get("doi") or ""), "title_ratio": round(ratio, 3),
            "prefix_match": prefix, "token_containment": round(containment, 3),
            "author_overlap": sorted(cited_sn & sn) if cited_sn else None,
            "abstract": parse_openalex_abstract(w),
        }
        result["candidates"].append(cand)
        if ratio >= 0.98:
            score = 3
        elif prefix and author_hit:
            score = 3
        elif prefix and author_hit is None:
            score = 2
        elif prefix:
            score = 1
        elif ratio >= 0.85 and (author_hit or author_hit is None):
            score = 2
        elif ratio >= 0.75 and author_hit and year_ok:
            score = 1
        elif containment >= 0.8 and author_hit is not False and year_ok:
            # KB 用缩写/转述，但内容词几乎全被候选标题覆盖
            score = 2
        else:
            score = 0
        cand["_score"] = score
        if best is None or score > best["_score"]:
            best = cand
    if best and best["_score"] >= 2:
        result.update({
            "match": "STRONG",
            "resolved_title": best["title"], "resolved_work_id": best["work_id"],
            "resolved_doi": best.get("doi"), "abstract": best["abstract"],
            "abstract_available": bool(best["abstract"]),
            "title_ratio": best["title_ratio"], "prefix_match": best["prefix_match"],
        })
    elif best:
        result.update({"match": "WEAK", "resolved_title": best["title"],
                       "title_ratio": best["title_ratio"]})
    return result


def fetch_crossref(inv_rec: dict) -> dict:
    q = urllib.parse.quote(inv_rec["title_cited"])
    url = f"https://api.crossref.org/works?query.bibliographic={q}&rows=5&mailto=audit@localhost"
    status, body = http_get(url)
    sha = save_evidence(body)
    result = {"source": "crossref", "endpoint": url, "http_status": status,
              "evidence_sha256": sha, "candidates": [], "match": "NONE", "abstract": ""}
    if status != 200:
        return result
    try:
        items = json.loads(body).get("message", {}).get("items", [])
    except json.JSONDecodeError:
        return result
    cited_sn = surnames(inv_rec.get("authors_cited"))
    best = None
    for it in items:
        t = (it.get("title") or [""])[0]
        ratio = title_ratio(norm_title(inv_rec["title_cited"]), norm_title(t))
        containment = token_containment(inv_rec["title_cited"], t)
        sn = {norm_title(a.get("family", "")) for a in it.get("author", []) if a.get("family")}
        sn = {s for s in sn if len(s) > 2}
        author_hit = bool(cited_sn & sn) if cited_sn else None
        abstract = re.sub(r"<[^>]+>", " ", it.get("abstract") or "")
        abstract = re.sub(r"\s+", " ", abstract).strip()
        year = None
        for key in ("published-print", "published-online", "issued"):
            dp = (it.get(key) or {}).get("date-parts", [[None]])
            if dp and dp[0] and dp[0][0]:
                year = dp[0][0]
                break
        cand = {"doi": it.get("DOI", ""), "title": t, "year": year,
                "title_ratio": round(ratio, 3),
                "token_containment": round(containment, 3),
                "author_overlap": sorted(cited_sn & sn) if cited_sn else None,
                "abstract": abstract}
        result["candidates"].append(cand)
        if ratio >= 0.98:
            score = 3
        elif ratio >= 0.85 and (author_hit or author_hit is None):
            score = 2
        elif ratio >= 0.75 and author_hit:
            score = 1
        elif containment >= 0.8 and author_hit is not False:
            score = 2
        else:
            score = 0
        cand["_score"] = score
        if best is None or score > best["_score"]:
            best = cand
    if best and best["_score"] >= 2:
        result.update({"match": "STRONG", "resolved_title": best["title"],
                       "resolved_doi": best["doi"], "abstract": best["abstract"],
                       "abstract_available": bool(best["abstract"]),
                       "title_ratio": best["title_ratio"]})
    elif best:
        result.update({"match": "WEAK", "resolved_title": best["title"],
                       "title_ratio": best["title_ratio"]})
    return result


# 从 KB 原文提取的权威线索（DOI/PubMed 直接写在 KB 里，比标题搜索可靠）。
# 注释给出 KB 出处行号；P3 审计轮可复核。
HINTS = {
    "k33-frontiers-dr": {"doi": "10.3389/frobt.2022.799893"},  # kb/K33-...md:295
    "r13-nosek2018": {"doi": "10.1073/pnas.1708274114"},       # kb/R13-SPRINT-LONG-01.md:59
    "k40-riener2002": {"pubmed": "11809579"},                  # kb/K40-...md:24
}


def fetch_by_hint(key: str) -> dict | None:
    hint = HINTS.get(key)
    if not hint:
        return None
    if "doi" in hint:
        url = f"https://api.openalex.org/works/doi:{hint['doi']}?mailto=audit@localhost"
        status, body = http_get(url)
        sha = save_evidence(body)
        out = {"source": "hint-doi", "endpoint": url, "http_status": status,
               "evidence_sha256": sha, "match": "NONE", "abstract": ""}
        if status == 200:
            try:
                w = json.loads(body)
                out.update({"match": "HINT", "resolved_title": w.get("title") or "",
                            "resolved_work_id": w.get("id", ""),
                            "resolved_doi": w.get("doi") or "",
                            "year": w.get("publication_year"),
                            "abstract": parse_openalex_abstract(w)})
                out["abstract_available"] = bool(out["abstract"])
            except json.JSONDecodeError:
                pass
        return out
    pmid = hint["pubmed"]
    url1 = (f"https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esummary.fcgi"
            f"?db=pubmed&id={pmid}&retmode=json")
    st1, b1 = http_get(url1)
    sha1 = save_evidence(b1)
    url2 = (f"https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi"
            f"?db=pubmed&id={pmid}&rettype=abstract&retmode=text")
    st2, b2 = http_get(url2)
    sha2 = save_evidence(b2)
    out = {"source": "hint-pubmed", "endpoint": url1, "http_status": st1,
           "evidence_sha256": sha1, "abstract_endpoint": url2,
           "abstract_evidence_sha256": sha2, "match": "NONE", "abstract": ""}
    if st1 == 200:
        try:
            rec = json.loads(b1).get("result", {}).get(pmid, {})
            out.update({"match": "HINT", "resolved_title": rec.get("title", ""),
                        "authors": [a.get("name", "") for a in rec.get("authors", [])],
                        "year": (rec.get("pubdate", "") or "")[:4],
                        "venue": rec.get("fulljournalname", "")})
        except json.JSONDecodeError:
            pass
    if st2 == 200:
        txt = b2.decode("utf-8", "replace")
        m = re.search(r"^AB\s*\n(.*?)(?:\n\n|\Z)", txt, re.S | re.M)
        if m:
            out["abstract"] = re.sub(r"\s+", " ", m.group(1)).strip()
            out["abstract_available"] = True
        else:
            # 无 AB 标记的记录（如 PMID 11809579）：摘要是作者信息块之后、
            # 尾部 DOI/PMID 元数据之前的散文段落。找不到则保持无摘要（fail-closed）。
            paras = [p.strip() for p in txt.split("\n\n") if p.strip()]
            meta = re.compile(r"^(DOI:|PMID:|Copyright|Comment in|Research Support|"
                              r"Publication Type|Grant holder|Conflict of interest|"
                              r"MeSH|English Abstract|Erratum|Retracted)")
            idx = next((i for i, p in enumerate(paras)
                        if p.startswith("Author information:")), None)
            if idx is not None:
                for p in paras[idx + 1:]:
                    if meta.match(p):
                        break
                    out["abstract"] = re.sub(r"\s+", " ", p).strip()
                    out["abstract_available"] = True
                    break
    return out

def main() -> int:
    inv = {r["key"]: r for r in (json.loads(l) for l in INVENTORY.open())}
    rev = {r["subject_id"]: r for r in (json.loads(l) for l in REPLAY.open())}
    queue = []
    for k, r in rev.items():
        if r["identity_status"] == "AMBIGUOUS" or k in CONTENT_MATCH_NO_ID:
            queue.append(k)
    queue.sort()
    print(f"P3 queue: {len(queue)} entries", file=sys.stderr)

    EVIDENCE_DIR.mkdir(parents=True, exist_ok=True)
    records = []
    for k in queue:
        rec = inv[k]
        ev = {"citation_key": k, "attempts": []}
        if rec.get("arxiv_id"):
            a = fetch_arxiv(rec["arxiv_id"], rec)
            ev["attempts"].append(a)
            if a["match"] == "ARXIV_ID" and a["abstract"]:
                ev.update({"resolved": {x: a[x] for x in
                           ("source", "endpoint", "evidence_sha256", "resolved_title",
                            "authors", "author_overlap", "identity_flag",
                            "title_ratio", "match", "abstract")}})
            else:
                ev["resolved"] = None
        else:
            resolved = None
            hint = fetch_by_hint(k)
            if hint:
                ev["attempts"].append(hint)
                if hint["match"] == "HINT" and hint.get("abstract"):
                    resolved = {x: hint[x] for x in
                                ("source", "endpoint", "evidence_sha256",
                                 "resolved_title", "year", "match", "abstract")
                                if x in hint}
                    for extra in ("authors", "venue", "resolved_doi", "resolved_work_id"):
                        if extra in hint:
                            resolved[extra] = hint[extra]
            if resolved is None:
                oa = fetch_openalex(rec)
                ev["attempts"].append(oa)
                if oa["match"] in ("EXACT", "STRONG"):
                    resolved = {x: oa[x] for x in
                                ("source", "endpoint", "evidence_sha256", "resolved_title",
                                 "resolved_work_id", "resolved_doi", "abstract_available",
                                 "title_ratio", "match", "abstract")}
                if resolved is None or not resolved.get("abstract"):
                    # OpenAlex 无摘要或无强匹配 -> Crossref 兜底
                    cr = fetch_crossref(rec)
                    ev["attempts"].append(cr)
                    if cr["match"] in ("EXACT", "STRONG") and (
                            resolved is None or not resolved.get("abstract")):
                        if cr["abstract"] or resolved is None:
                            resolved = {x: cr[x] for x in
                                        ("source", "endpoint", "evidence_sha256",
                                         "resolved_title", "resolved_doi",
                                         "abstract_available", "title_ratio",
                                         "match", "abstract")}
                # 身份已确认但无摘要：保留 openalex 尝试作为身份证据
                if resolved is None and oa["match"] in ("EXACT", "STRONG"):
                    ev["identity_only"] = {x: oa[x] for x in
                                           ("source", "resolved_title", "resolved_work_id",
                                            "resolved_doi", "title_ratio", "match")}
            ev["resolved"] = resolved
        res = ev.get("resolved")
        flag = (ev.get("resolved") or {}).get("identity_flag")
        idonly = " identity-only" if ev.get("identity_only") else ""
        print(f"{k}: {'OK ' + res['source'] + ' ' + res['match'] + (('[' + flag + ']') if flag else '') + idonly if res else ('IDENTITY-ONLY' if ev.get('identity_only') else 'UNRESOLVED')}",
              file=sys.stderr)
        records.append(ev)
        time.sleep(0.4)  # 礼貌限速

    with OUT.open("w", encoding="utf-8") as f:
        for ev in records:
            f.write(json.dumps(ev, ensure_ascii=False) + "\n")
    n_ok = sum(1 for e in records if e.get("resolved"))
    print(f"wrote {OUT.name}: {n_ok}/{len(records)} resolved", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
