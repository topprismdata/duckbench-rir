#!/usr/bin/env python3
"""verify_papers_round7.py — KB-R7-CITATION-INTEGRITY 论文身份校验器。

实现 kb/r7/R7-PROTOCOL.md（matching_policy_version=r7-v1）：
  - 四维状态：L1 existence / L2 identity / L3 semantic / L4 freshness + decision_eligible
  - 查询级状态：HIT / MISS / BLOCKED / NOT_APPLICABLE / INVALID_QUERY
  - A3 身份匹配规则（NFKC+casefold；模糊匹配只用于发现，不做最终确认）
  - A4 NOT_FOUND 完整协议（未找到 ≠ 证明不存在）
  - B4 内容哈希绑定时效（citation_revision_hash；checked_at 与 verified_at 分离）
  - 证据缓存：内容寻址 kb/r7/evidence/<sha256>，事件可离线重放（R7-G08）
  - 负对照 NC01–NC12（--controls，P1 预验收，R7-G09）
  - 真实核验（--run，P2）：arXiv/Crossref/DataCite 优先，PubMed 按 PMID 启用，
    DBLP/S2 交叉核对（BLOCKED 容忍），全程留原始响应

用法：
  python verify_papers_round7.py --controls            # P1 预验收（离线夹具）
  python verify_papers_round7.py --run [--limit N]     # P2 真实核验
  python verify_papers_round7.py --run --replay        # 只用证据缓存离线重放

红线（R7-PROTOCOL §15）：不删除/不替换原始引用；不确定 => AMBIGUOUS/MISMATCH，
绝不产生假 VERIFIED；时间戳一律程序记录。
"""
from __future__ import annotations

import argparse
import dataclasses
import difflib
import hashlib
import json
import re
import subprocess
import sys
import time
import unicodedata
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
INVENTORY = REPO / "kb" / "r7" / "citation-inventory.jsonl"
EVENTS_OUT = REPO / "kb" / "r7" / "verification-events.jsonl"
EVIDENCE_DIR = REPO / "kb" / "r7" / "evidence"
NC_REPORT = REPO / "kb" / "r7" / "negative-control-report.json"

MATCHING_POLICY_VERSION = "r7-v2"  # r7-v2: 元数据差异≠实体MISMATCH；新增作者层/前缀层/回退先判（R7回复A3）
UA = {"User-Agent": "Mozilla/5.0 (KB-R7-citation-integrity verifier; contact: local audit)"}

# ---------------------------------------------------------------- 状态枚举（协议 §2–§3）
EXISTENCE = ("VERIFIED", "NOT_FOUND", "BLOCKED")
IDENTITY = ("EXACT", "VARIANT", "MISMATCH", "AMBIGUOUS")
SEMANTIC = ("DIRECT", "PARTIAL", "INDIRECT", "UNSUPPORTED", "CONTRADICTED", "UNASSESSED")
FRESHNESS = ("FRESH", "STALE")
QUERY_STATUS = ("HIT", "MISS", "BLOCKED", "NOT_APPLICABLE", "INVALID_QUERY")

# 身份匹配阈值（A3）。低于 EXACT 阈值的标题相似只用于发现候选，不做确认。
TITLE_EXACT = 1.0          # 规范化后完全相等
TITLE_VARIANT_MIN = 0.92   # 规范化后近似（标点/副词/Unicode 差异）


# ---------------------------------------------------------------- 规范化（A3）
def norm_text(s) -> str:
    """NFKC + casefold + 标点->空格 + 空白压缩。"""
    if s is None:
        return ""
    s = unicodedata.normalize("NFKC", str(s)).casefold()
    s = re.sub(r"[^a-z0-9]+", " ", s)
    return re.sub(r"\s+", " ", s).strip()


def title_similarity(a, b) -> float:
    ta, tb = norm_text(a), norm_text(b)
    if not ta or not tb:
        return 0.0
    if ta == tb:
        return TITLE_EXACT
    ja, jb = set(ta.split()), set(tb.split())
    jacc = len(ja & jb) / max(1, len(ja | jb))
    seq = difflib.SequenceMatcher(None, ta, tb).ratio()
    return max(jacc, seq)


def title_prefix_match(cited_title, rec_title) -> bool:
    """引文标题为注册标题的词边界前缀（缩写引用形态，≥3 词）。"""
    ta, tb = norm_text(cited_title), norm_text(rec_title)
    if not ta or not tb:
        return False
    wa, wb = ta.split(), tb.split()
    n = len(wa)
    return n >= 3 and n <= len(wb) and wb[:n] == wa


def _tokens(s) -> set[str]:
    stop = {"the", "a", "an", "of", "and", "et", "al", "using", "for", "with", "on", "in", "to"}
    return {t for t in norm_text(s).split() if len(t) >= 3 and t not in stop}


def _arxiv_base_id(s):
    """从 arXiv entry <id> URL 或 ID 字符串解析基础 ID（去版本号）。"""
    m = re.search(r"(?:abs|pdf)/(\d{4}\.\d{4,5})(?:v\d+)?", str(s or ""))
    if m:
        return m.group(1)
    s2 = str(s or "").strip()
    return s2 if re.match(r"^\d{4}\.\d{4,5}(?:v\d+)?$", s2) else None


def _id_eq(a, b) -> bool:
    """标识符相等：去 arXiv 版本号、去 DOI URL 前缀、casefold。"""
    if not a or not b:
        return False

    def clean(x):
        s = str(x).strip().lower()
        s = re.sub(r"^https?://(dx\.)?doi\.org/", "", s)
        s = re.sub(r"v\d+$", "", s)
        return s

    return clean(a) == clean(b)


def author_overlap(cited, record_authors) -> float:
    """引文作者 vs 注册记录作者的 token 重合度（姓氏级信号，仅交叉核对用）。"""
    ct = _tokens(cited)
    if not ct:
        return 1.0  # 未给出作者 -> 不因此扣分（也不因此加分）
    rt = set()
    for a in record_authors or []:
        if isinstance(a, dict):
            rt |= _tokens(a.get("family", "")) | _tokens(a.get("given", ""))
        else:
            rt |= _tokens(str(a))
    if not rt:
        return 0.0
    return len(ct & rt) / len(ct)


def year_match(cited_year, record_year) -> bool:
    try:
        return int(str(cited_year)[:4]) == int(str(record_year)[:4])
    except (TypeError, ValueError):
        return True  # 无法比较 -> 不据此判错（交由其他维度）


def venue_match(cited_venue, record_venue) -> bool:
    cv, rv = norm_text(cited_venue), norm_text(record_venue)
    if not cv or not rv:
        return True  # 一方缺失 -> 不据此判错
    if cv in rv or rv in cv:
        return True
    return difflib.SequenceMatcher(None, cv, rv).ratio() >= 0.75


# ---------------------------------------------------------------- 传输层（可注入）
Fetch = object  # Callable[[str], tuple[int|None, str, bytes]] — 类型注记避免运行时依赖


def live_fetch(url: str, timeout: int = 30) -> tuple:
    """-> (http_status|None, content_type, body_bytes)。网络异常 -> (None, '', b'...')。"""
    req = urllib.request.Request(url, headers=UA)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return r.status, r.headers.get("Content-Type", ""), r.read()
    except urllib.error.HTTPError as e:
        try:
            body = e.read()
        except Exception:
            body = b""
        return e.code, e.headers.get("Content-Type", ""), body
    except Exception as e:
        return None, "", f"{type(e).__name__}: {e}".encode()

_last_fetch_ts = [0.0]

def throttled_fetch(url: str, timeout: int = 30, min_interval: float = 0.6) -> tuple:
    """live_fetch + 限流自律：相邻请求最小间隔（跨 registry 全局共享）。"""
    wait = _last_fetch_ts[0] + min_interval - time.monotonic()
    if wait > 0:
        time.sleep(wait)
    _last_fetch_ts[0] = time.monotonic()
    return live_fetch(url, timeout)


class MockFetch:
    """.controls 用：URL 模式 -> 响应。模式按子串匹配，可给 callable(url)->resp。"""

    def __init__(self, routes):
        self.routes = routes  # list[(substr|regex, (status, ct, body) | callable)]

    def __call__(self, url: str) -> tuple:
        for pat, resp in self.routes:
            hit = re.search(pat, url) if pat.startswith("re:") else (pat in url)
            if hit:
                return resp(url) if callable(resp) else resp
        return 404, "text/plain", b"not found (mock default)"


# ---------------------------------------------------------------- 查询结果
@dataclasses.dataclass
class QueryResult:
    registry: str
    endpoint: str
    query_mode: str            # exact_identifier | title_author | fallback
    query_status: str          # QUERY_STATUS 之一
    http_status: int | None
    record: dict | None        # {title, authors:[...], year, venue, identifiers:{...}}
    body: bytes = b""
    content_type: str = ""
    reason_code: str | None = None
    checked_at: str = ""
    records: list | None = None   # 多条候选记录（发现用）

    def to_evidence(self) -> dict:
        return {
            "endpoint": self.endpoint,
            "query_mode": self.query_mode,
            "http_status": self.http_status,
            "query_status": self.query_status,
            "content_type": self.content_type,
            "reason_code": self.reason_code,
            "record": self.record,
        }


def _now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


# ---------------------------------------------------------------- registry 查询（A1）
def q_arxiv(cited: dict, fetch) -> QueryResult:
    """arXiv API：精确 id_list 优先；无 ID 时标题检索（发现用）。Atom 解析，不只凭 HTTP 码。"""
    aid = cited.get("arxiv_id")
    ep, mode = None, None
    if aid:
        ep = f"http://export.arxiv.org/api/query?id_list={urllib.parse.quote(str(aid))}&max_results=3"
        mode = "exact_identifier"
    else:
        q = urllib.parse.quote(str(cited.get("title_cited") or ""))
        ep = f"http://export.arxiv.org/api/query?search_query=ti:%22{q}%22&max_results=3"
        mode = "title_author"
    status, ct, body = fetch(ep)
    qr = QueryResult("arxiv", ep, mode, "BLOCKED", status, None, body, ct, checked_at=_now())
    if status is None:
        qr.reason_code = "NETWORK_ERROR"
        return qr
    if status == 429 or status in (403, 503):
        qr.reason_code = f"HTTP_{status}"
        return qr
    if status != 200:
        qr.reason_code = f"HTTP_{status}"
        return qr
    if "xml" not in ct and not body.lstrip().startswith(b"<"):
        qr.reason_code = "NON_XML_RESPONSE"  # 验证码/错误页（A4: 200+HTML -> BLOCKED）
        return qr
    try:
        root = ET.fromstring(body)
    except ET.ParseError:
        qr.reason_code = "ATOM_PARSE_ERROR"
        return qr
    ns = {"a": "http://www.w3.org/2005/Atom", "x": "http://arxiv.org/schemas/atom"}
    entries = root.findall("a:entry", ns)
    # arXiv 对无效 ID 也可能返回带 Error 标题的空 feed
    recs = []
    for e in entries:
        t = e.findtext("a:title", "", ns)
        if not t or norm_text(t) == "error":
            continue
        authors = [a.findtext("a:name", "", ns) for a in e.findall("a:author", ns)]
        published = e.findtext("a:published", "", ns)
        ids = {}
        entry_url = e.findtext("a:id", "", ns)
        resolved = _arxiv_base_id(entry_url)
        if resolved:
            ids["arxiv_id"] = resolved  # registry 实际返回的 resolved ID，不回显引文 ID（NC02）
        doi = e.findtext("x:doi", "", ns)
        if doi:
            ids["doi"] = doi
        jref = e.findtext("x:journal_ref", "", ns)
        recs.append({
            "title": re.sub(r"\s+", " ", t).strip(),
            "authors": [a for a in authors if a],
            "year": (published[:4] if published else None),
            "venue": jref or "",
            "identifiers": ids,
            "arxiv_raw_id": entry_url,
        })
    if not recs:
        qr.query_status = "MISS"
        qr.reason_code = "NO_ENTRY"
        return qr
    qr.query_status = "HIT"
    qr.record = recs[0]
    qr.records = recs if len(recs) > 1 else None  # 多版本（PolygMap 夹具场景）
    return qr


def q_crossref(doi: str | None, cited: dict, fetch) -> QueryResult:
    """Crossref：精确 DOI 优先；404/MISS -> 标题检索兜底（demillo1978 实测 404 案例）。"""
    if doi:
        ep = f"https://api.crossref.org/works/{urllib.parse.quote(doi)}"
        status, ct, body = fetch(ep)
        qr = QueryResult("crossref", ep, "exact_identifier", "BLOCKED", status, None, body, ct, checked_at=_now())
        if status == 200 and "json" in ct:
            try:
                m = json.loads(body)["message"]
            except (KeyError, json.JSONDecodeError):
                qr.reason_code = "JSON_PARSE_ERROR"
                return qr
            qr.query_status = "HIT"
            qr.record = _crossref_record(m)
            return qr
        if status == 404:
            qr.reason_code = "DOI_NOT_RESOLVED"  # 落到标题兜底
            qr.query_status = "MISS"
            qr.doi404 = True
            return qr
        if status in (429, 403, 503) or status is None:
            qr.reason_code = f"HTTP_{status}"
            return qr
        qr.reason_code = f"HTTP_{status}"
        return qr
    # 无 DOI：标题检索
    q = urllib.parse.quote(f"{cited.get('title_cited','')} {cited.get('authors_cited') or ''}".strip())
    ep = f"https://api.crossref.org/works?query.bibliographic={q}&rows=3"
    status, ct, body = fetch(ep)
    qr = QueryResult("crossref", ep, "title_author", "BLOCKED", status, None, body, ct, checked_at=_now())
    if status == 200 and "json" in ct:
        try:
            items = json.loads(body)["message"]["items"]
        except (KeyError, json.JSONDecodeError):
            qr.reason_code = "JSON_PARSE_ERROR"
            return qr
        if not items:
            qr.query_status = "MISS"
            qr.reason_code = "NO_ITEMS"
            return qr
        qr.query_status = "HIT"
        qr.record = _crossref_record(items[0])
        qr.records = [_crossref_record(m) for m in items]
        return qr
    qr.reason_code = f"HTTP_{status}"
    return qr


def _crossref_record(m: dict) -> dict:
    authors = [{"family": a.get("family"), "given": a.get("given")} for a in (m.get("author") or [])]
    year = None
    dp = (m.get("issued", {}).get("date-parts") or [[None]])[0]
    if dp and dp[0]:
        year = str(dp[0])
    return {
        "title": (m.get("title") or [""])[0],
        "authors": authors,
        "year": year,
        "venue": (m.get("container-title") or [""])[0] if m.get("container-title") else "",
        "identifiers": {"doi": m.get("DOI"), "arxiv_id": None},
        "type": m.get("type"),
        "publisher": m.get("publisher"),
    }


def q_datacite(doi: str | None, fetch) -> QueryResult:
    """DataCite：arXiv DOI（10.48550/arXiv.*）与正式 DOI 的标识符核验（A1: arXiv DOI 由 DataCite 注册）。"""
    if not doi:
        return QueryResult("datacite", "", "exact_identifier", "NOT_APPLICABLE", None, None, b"", "",
                           reason_code="NO_DOI", checked_at=_now())
    ep = f"https://api.datacite.org/dois/{urllib.parse.quote(doi)}"
    status, ct, body = fetch(ep)
    qr = QueryResult("datacite", ep, "exact_identifier", "BLOCKED", status, None, body, ct, checked_at=_now())
    if status == 200 and "json" in ct:
        try:
            a = json.loads(body)["data"]["attributes"]
        except (KeyError, json.JSONDecodeError):
            qr.reason_code = "JSON_PARSE_ERROR"
            return qr
        qr.query_status = "HIT"
        qr.record = {
            "title": (a.get("titles") or [{}])[0].get("title", ""),
            "authors": [c.get("name", "") for c in (a.get("creators") or [])],
            "year": a.get("publicationYear"),
            "venue": "",
            "identifiers": {"doi": a.get("doi"), "arxiv_id": None},
        }
        return qr
    if status == 404:
        qr.query_status = "MISS"
        qr.reason_code = "DOI_NOT_FOUND"
        return qr
    qr.reason_code = f"HTTP_{status}"
    return qr


def q_pubmed(pmid: str | None, fetch) -> QueryResult:
    """PubMed：仅按 PMID 启用（A1: 生物医学按领域启用；DuckBench 降权）。"""
    if not pmid:
        return QueryResult("pubmed", "", "exact_identifier", "NOT_APPLICABLE", None, None, b"", "",
                           reason_code="NO_PMID", checked_at=_now())
    ep = (f"https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esummary.fcgi"
          f"?db=pubmed&id={urllib.parse.quote(str(pmid))}&retmode=json")
    status, ct, body = fetch(ep)
    qr = QueryResult("pubmed", ep, "exact_identifier", "BLOCKED", status, None, body, ct, checked_at=_now())
    if status == 200:
        try:
            j = json.loads(body)
            r = (j.get("result") or {}).get(str(pmid))
        except (json.JSONDecodeError, TypeError):
            qr.reason_code = "JSON_PARSE_ERROR"
            return qr
        if not r or r.get("error"):
            qr.query_status = "MISS"
            qr.reason_code = "PMID_NOT_FOUND"
            return qr
        qr.query_status = "HIT"
        qr.record = {
            "title": r.get("title", ""),
            "authors": [{"family": (a.get("name") or "").split()[-1] if a.get("name") else "",
                         "given": a.get("name", "")} for a in (r.get("authors") or [])],
            "year": (r.get("pubdate") or "")[:4],
            "venue": r.get("source", ""),
            "identifiers": {"pmid": str(pmid)},
        }
        return qr
    qr.reason_code = f"HTTP_{status}"
    return qr


def q_dblp(cited: dict, fetch) -> QueryResult:
    """DBLP：P1 交叉核对。实测可能 202/HTML（限流）-> BLOCKED，不阻断正证据（NC10 同理）。"""
    q = urllib.parse.quote(str(cited.get("title_cited") or ""))
    ep = f"https://dblp.org/search/publ/api?q={q}&format=json&h=3"
    status, ct, body = fetch(ep)
    qr = QueryResult("dblp", ep, "title_author", "BLOCKED", status, None, body, ct, checked_at=_now())
    if status == 200 and "json" in ct:
        try:
            hits = json.loads(body)["result"]["hits"].get("hit", [])
        except (KeyError, json.JSONDecodeError, AttributeError):
            qr.reason_code = "JSON_PARSE_ERROR"
            return qr
        if not hits:
            qr.query_status = "MISS"
            qr.reason_code = "NO_HITS"
            return qr
        info = hits[0].get("info", {})
        auth = info.get("authors", {}).get("author", [])
        if isinstance(auth, dict):
            auth = [auth]
        qr.query_status = "HIT"
        qr.record = {
            "title": info.get("title", ""),
            "authors": [a.get("text", "") if isinstance(a, dict) else str(a) for a in auth],
            "year": info.get("year"),
            "venue": info.get("venue", ""),
            "identifiers": {"doi": info.get("doi"), "arxiv_id": None},
        }
        return qr
    qr.reason_code = f"HTTP_{status}" if status else "NETWORK_ERROR"  # 202/HTML -> BLOCKED
    return qr


def q_s2(cited: dict, fetch) -> QueryResult:
    """Semantic Scholar：P1 候选发现/身份交叉。429 -> BLOCKED。"""
    aid = cited.get("arxiv_id")
    if aid:
        ep = f"https://api.semanticscholar.org/graph/v1/paper/arXiv:{urllib.parse.quote(str(aid))}?fields=title,authors,year,venue,externalIds"
        mode = "exact_identifier"
    else:
        q = urllib.parse.quote(str(cited.get("title_cited") or ""))
        ep = f"https://api.semanticscholar.org/graph/v1/paper/search?query={q}&limit=3&fields=title,authors,year,venue,externalIds"
        mode = "title_author"
    status, ct, body = fetch(ep)
    qr = QueryResult("s2", ep, mode, "BLOCKED", status, None, body, ct, checked_at=_now())
    if status == 200 and "json" in ct:
        try:
            j = json.loads(body)
        except json.JSONDecodeError:
            qr.reason_code = "JSON_PARSE_ERROR"
            return qr
        papers = j.get("data") or ([j] if j.get("title") else [])
        if not papers:
            qr.query_status = "MISS"
            qr.reason_code = "NO_PAPERS"
            return qr
        p = papers[0]
        qr.query_status = "HIT"
        qr.record = {
            "title": p.get("title", ""),
            "authors": [a.get("name", "") for a in (p.get("authors") or [])],
            "year": p.get("year"),
            "venue": p.get("venue", ""),
            "identifiers": {"arxiv_id": (p.get("externalIds") or {}).get("ArXiv"),
                            "doi": (p.get("externalIds") or {}).get("DOI")},
        }
        return qr
    qr.reason_code = f"HTTP_{status}"
    return qr


# ---------------------------------------------------------------- L2 身份匹配（A3）
def identity_status(cited: dict, results: list[QueryResult]) -> tuple[str, str, float]:
    """-> (identity_status, reason_code, title_sim)。fail-safe：不确定 => AMBIGUOUS，绝不 EXACT。

    A3（r7-v2）：标识符确认只认 registry 实际返回的 resolved ID（不回显引文 ID）；
    ID 确认但标题字段为描述性标签/转述 + 作者信号一致 => AMBIGUOUS（P3 语义审计）；
    ID 确认 + 标题全等 + 仅年份/venue 字段差异 => VARIANT（元数据级，非实体错误）；
    ID 解析为标题与作者均不符的记录 => 实体级 MISMATCH；
    声称 ID 未解析但标题+作者兜底找到同一作品 => AMBIGUOUS（WORK_FOUND_ID_UNVERIFIED）；
    无声称 ID => 内容匹配至多 VARIANT（CONTENT_MATCH_NO_ID）。
    """
    hits = [r for r in results if r.query_status == "HIT" and r.record]
    if not hits:
        return "AMBIGUOUS", "NO_HIT_RECORD", 0.0

    def best_sim() -> float:
        return max(title_similarity(cited.get("title_cited"), r.record.get("title")) for r in hits)

    def fields(rec):
        return (title_similarity(cited.get("title_cited"), rec.get("title")),
                author_overlap(cited.get("authors_cited"), rec.get("authors")),
                year_match(cited.get("year_cited"), rec.get("year")),
                venue_match(cited.get("venue_cited"), rec.get("venue")))

    cited_ids = {k: str(cited[k]).strip() for k in ("arxiv_id", "doi", "pmid") if cited.get(k)}
    prio = {"arxiv": 0, "crossref": 1, "datacite": 2, "pubmed": 3, "dblp": 4, "s2": 5}
    ordered = sorted(hits, key=lambda r: (prio.get(r.registry, 9),
                                          r.query_mode != "exact_identifier"))

    # 1) 标识符确认：记录 resolved ID 与声称 ID 相等（版本/DOI 前缀归一）
    #    r7-v2：元数据级差异（年份/venue）≠ 实体 MISMATCH——ID+标题+作者已确认，
    #    字段差异记 VARIANT 交 P5 整改；实体级 MISMATCH 只保留「ID 指向另一篇作品」（R7 回复 A3）。
    for r in ordered:
        ri = {k: str(v) for k, v in (r.record.get("identifiers") or {}).items() if v}
        if any(_id_eq(cv, rv) for ck, cv in cited_ids.items()
               for rk, rv in ri.items() if rk == ck):
            sim, ao, ym, vm = fields(r.record)
            if sim >= TITLE_EXACT and ao >= 0.5 and ym and vm:
                return "EXACT", "ID+TITLE+AUTHOR_MATCH", sim
            if sim >= TITLE_EXACT and ao >= 0.5:
                return "VARIANT", "ID_MATCH_META_DIFF", sim  # 元数据级：年份/venue 字段差异，非实体错误
            if sim >= TITLE_EXACT:
                return "VARIANT", "ID_MATCH_TITLE_MATCH_AUTHOR_PARTIAL", sim
            if title_prefix_match(cited.get("title_cited"), r.record.get("title")) and ao >= 0.6:
                return "VARIANT", "ID_MATCH_TITLE_PREFIX", sim  # 缩写引用：注册标题的词边界前缀
            if sim >= TITLE_VARIANT_MIN and ao >= 0.6:
                return "VARIANT", "ID_MATCH_TITLE_VARIANT", sim
            if ao >= 0.6:
                # ID 确认 + 作者信号一致，但标题字段是描述性标签/转述 -> 不自动确认，交 P3 语义审计
                return "AMBIGUOUS", "ID_CONFIRMED_TITLE_DIFFERS", sim
            return "MISMATCH", "IDENTIFIER_POINTS_TO_DIFFERENT_WORK", sim

    # 2) 声称了 ID 但没有任何记录确认它
    if cited_ids:
        exact_qs = [r for r in results if r.query_mode == "exact_identifier"]
        fb_hits = [r for r in hits if r.query_mode != "exact_identifier"]
        # r7-v2：标识符在权威源未解析，但标题+作者兜底找到同一作品 ->
        # 作品存在、标识符声称已断——AMBIGUOUS（P3/P5 修复标识符），不是实体级 MISMATCH。
        if fb_hits and best_sim() >= TITLE_VARIANT_MIN:
            return "AMBIGUOUS", "WORK_FOUND_ID_UNVERIFIED", best_sim()
        if any(r.query_status == "MISS" for r in exact_qs):
            return "MISMATCH", "CITED_ID_UNRESOLVED", best_sim()
        if any(r.query_status == "HIT" for r in exact_qs):
            # 精确 ID 查询返回了记录但 resolved ID ≠ 声称：标题相似度高 -> AMBIGUOUS
            # （不冤枉，可能是 ID 提取失败）；相似度低 -> MISMATCH（指向别的作品）
            if best_sim() >= TITLE_VARIANT_MIN:
                return "AMBIGUOUS", "WORK_FOUND_ID_UNVERIFIED", best_sim()
            return "MISMATCH", "IDENTIFIER_POINTS_TO_DIFFERENT_WORK", best_sim()
        return "AMBIGUOUS", "ID_QUERY_INCONCLUSIVE", best_sim()

    # 3) 无声称 ID：内容匹配（仅发现用；至多 VARIANT）
    sim, ao, ym, vm = fields(ordered[0].record)
    if sim >= TITLE_EXACT and ao >= 0.9:
        return "VARIANT", "CONTENT_MATCH_NO_ID", sim
    if sim >= TITLE_VARIANT_MIN and ao >= 0.6:
        return "AMBIGUOUS", "TITLE_AUTHOR_PARTIAL_NO_ID_CONFIRM", sim
    return "AMBIGUOUS", "ONLY_TITLE_SIMILAR_UNCONFIRMED", best_sim()


# ---------------------------------------------------------------- L1 存在性聚合（A4）
def aggregate_existence(cited: dict, results: list[QueryResult]) -> tuple[str, str]:
    """-> (existence_status, reason_code)。

    VERIFIED：任一权威源 HIT（存在性由标识符/权威记录支撑）。
    BLOCKED：存在未解决的关键阻塞且无任何权威 HIT。
    NOT_FOUND：标识符格式检查通过 + 所有适用权威源正常返回 MISS + 无关键阻塞。
    """
    hits = [r for r in results if r.query_status == "HIT"]
    if hits:
        return "VERIFIED", f"HIT_VIA_{hits[0].registry.upper()}"
    blocked = [r for r in results if r.query_status == "BLOCKED"]
    applicable = [r for r in results if r.query_status in ("HIT", "MISS", "INVALID_QUERY")]
    # 关键源：有标识符时 arXiv(ID)/Crossref(DOI)/DataCite(DOI)/PubMed(PMID)；否则标题检索兜底源
    key_ids = [r for r in results if r.query_mode == "exact_identifier" and r.registry != "pubmed"]
    if blocked and not any(r.query_status == "MISS" for r in key_ids):
        return "BLOCKED", "KEY_QUERY_BLOCKED"
    if applicable and not blocked:
        miss_sources = [r.registry for r in results if r.query_status == "MISS"]
        if miss_sources:
            return "NOT_FOUND", "ALL_APPLICABLE_SOURCES_MISS:" + ",".join(miss_sources)
    if blocked:
        return "BLOCKED", "PARTIAL_BLOCKED_NO_DEFINITIVE_ANSWER"
    return "BLOCKED", "NO_DEFINITIVE_QUERY"


# ---------------------------------------------------------------- L4 时效（B4）+ 派生准入
def freshness_status(cited: dict, event: dict | None, now_hash: str) -> str:
    """B4：verified_citation_hash == current_citation_hash 且 verified_at 存在 -> FRESH。"""
    if not event or not event.get("verified_at"):
        return "STALE"  # 从未成功核验 -> 不得冒充 FRESH
    if event.get("citation_revision_hash") != now_hash:
        return "STALE"  # 引文内容已改而验证未更新（NC07/NC08 同链路）
    return "FRESH"


def derive_decision(existence: str, identity: str, semantic: str, fresh: str,
                    reason_code: str | None = None) -> tuple[bool, str]:
    if existence != "VERIFIED":
        return False, reason_code or f"EXISTENCE_{existence}"
    if identity in ("MISMATCH", "AMBIGUOUS"):
        return False, reason_code or f"IDENTITY_{identity}"
    if fresh != "FRESH":
        return False, reason_code or "EVIDENCE_STALE"
    if semantic not in ("DIRECT", "PARTIAL"):
        # P2 阶段 semantic 默认 UNASSESSED：身份核验通过 ≠ 决策可用（A5/G05）
        return False, reason_code or f"SEMANTIC_{semantic}"
    return True, "ALL_GATES_PASS"


# ---------------------------------------------------------------- 证据缓存（内容寻址）
def save_evidence(body: bytes) -> tuple[str, str]:
    """-> (相对路径, sha256)。内容寻址：同内容同路径（幂等，R7-G08）。"""
    sha = hashlib.sha256(body).hexdigest()
    p = EVIDENCE_DIR / sha
    if not p.exists():
        p.write_bytes(body)
    return f"kb/r7/evidence/{sha}", sha


def load_evidence(sha: str) -> bytes | None:
    p = EVIDENCE_DIR / sha
    return p.read_bytes() if p.exists() else None


# ---------------------------------------------------------------- 单条核验（P2 核心）
def verifier_version() -> str:
    try:
        return subprocess.check_output(["git", "-C", str(REPO), "rev-parse", "HEAD"],
                                       text=True, stderr=subprocess.DEVNULL).strip()
    except Exception:
        return "unknown"


def verify_citation(cited: dict, fetch, vversion: str, semantic: str = "UNASSESSED",
                    retracted: bool = False, prev_event: dict | None = None) -> dict:
    """对一条引用执行 P2 身份核验，产出 verification_event（协议 §11 schema）。"""
    results: list[QueryResult] = []
    aid, doi, pmid = cited.get("arxiv_id"), cited.get("doi"), cited.get("pmid")

    # 标识符格式检查（A4 条件1）：有标识符但格式非法 -> INVALID_QUERY（不是 MISS）
    if aid and not re.match(r"^\d{4}\.\d{4,5}(v\d+)?$", str(aid)):
        results.append(QueryResult("arxiv", f"id_list={aid}", "exact_identifier",
                                   "INVALID_QUERY", None, None, b"", "",
                                   reason_code="BAD_ARXIV_ID_FORMAT", checked_at=_now()))
    if doi and not re.match(r"^10\.\d{4,9}/\S+$", str(doi)):
        results.append(QueryResult("crossref", f"doi={doi}", "exact_identifier",
                                   "INVALID_QUERY", None, None, b"", "",
                                   reason_code="BAD_DOI_FORMAT", checked_at=_now()))

    # 精确标识符优先（P2）；格式非法不查询（上方已记 INVALID_QUERY）
    aid_ok = not aid or re.match(r"^\d{4}\.\d{4,5}(v\d+)?$", str(aid))
    doi_ok = not doi or re.match(r"^10\.\d{4,9}/\S+$", str(doi))
    if aid and aid_ok:
        results.append(q_arxiv(cited, fetch))
    if doi and doi_ok:
        results.append(q_datacite(doi, fetch))
        results.append(q_crossref(doi, cited, fetch))
    if pmid:
        results.append(q_pubmed(pmid, fetch))
    # 标题+作者兜底：无任何标识符时
    ran_title_fallback = False
    if not aid and not doi and not pmid:
        results.append(q_crossref(None, cited, fetch))
        results.append(q_arxiv(cited, fetch))
        ran_title_fallback = True
    # P1 交叉核对（BLOCKED 容忍；NC10：缺录不影响权威正证据）
    results.append(q_dblp(cited, fetch))
    results.append(q_s2(cited, fetch))

    # 标识符查询全不确定（MISS/BLOCKED/INVALID）且无 HIT -> 标题兜底（NC02 路径；
    # 也覆盖 demillo1978 实测 DOI 404 落标题检索的情形）
    if not ran_title_fallback and not any(r.query_status == "HIT" for r in results):
        id_qs = [r for r in results if r.query_mode == "exact_identifier"]
        if id_qs and all(r.query_status in ("MISS", "BLOCKED", "INVALID_QUERY") for r in id_qs):
            results.append(q_crossref(None, cited, fetch))
            results.append(q_arxiv(cited, fetch))

    existence, ex_reason = aggregate_existence(cited, results)
    identity, id_reason, sim = identity_status(cited, results)

    # L4 时效（B4）：本事件 verified_at 绑定当前内容哈希；失败核验绝不刷新
    now_hash = cited.get("citation_revision_hash", "")
    will_verify = (existence == "VERIFIED" and identity in ("EXACT", "VARIANT")
                   and not retracted)
    fresh = "FRESH" if will_verify else "STALE"
    if retracted:
        # NC09：撤回 -> 身份保留，决策准入禁止
        decision, dec_reason = False, "PAPER_RETRACTED_DECISION_BAN"
    else:
        decision, dec_reason = derive_decision(existence, identity, semantic, fresh, None)
    # 内容漂移标注：上次成功核验的哈希 ≠ 当前（P4 影响分析输入；新事件自身重绑哈希）
    drift = bool(prev_event and prev_event.get("verified_at")
                 and prev_event.get("citation_revision_hash") != now_hash)

    # 证据缓存（每条查询的原始响应都落盘；R7-G02）
    evidence_list = []
    for r in results:
        if r.body:
            path, sha = save_evidence(r.body)
            disk = load_evidence(sha)  # 完整性恒查盘（NC08 链路）
            integrity = "PASS" if disk == r.body else "FAIL"
            evidence_list.append({
                "registry": r.registry, "path": path, "sha256": sha,
                "content_type": r.content_type, "integrity": integrity,
                **r.to_evidence(),
            })

    event = {
        "event_id": hashlib.sha256(
            f"{cited['key']}|{MATCHING_POLICY_VERSION}|{_now()}".encode()).hexdigest()[:16],
        "subject_id": cited["key"],
        "registries_queried": [r.registry for r in results],
        "queries": [
            {"registry": r.registry, "endpoint": r.endpoint, "query_mode": r.query_mode,
             "query_status": r.query_status, "http_status": r.http_status,
             "reason_code": r.reason_code, "checked_at": r.checked_at}
            for r in results
        ],
        "existence_status": existence,
        "existence_reason": ex_reason,
        "identity_status": identity,
        "identity_reason": id_reason,
        "title_similarity": round(sim, 3),
        "semantic_status": semantic,
        "freshness_status": fresh,
        "decision_eligible": decision,
        "reason_code": dec_reason,
        "retracted": retracted,
        "content_drift_since_last_verified": drift,
        "evidence": evidence_list,
        "checked_at": _now(),
        "verified_at": _now() if (existence == "VERIFIED" and identity in ("EXACT", "VARIANT")
                                  and not retracted) else None,  # 失败查询绝不刷新 verified_at
        "verifier_version": vversion,
        "matching_policy_version": MATCHING_POLICY_VERSION,
        "citation_revision_hash": now_hash,
    }
    return event


# ---------------------------------------------------------------- 修订关系 lint（NC11）
def lint_revisions(revisions: list[dict]) -> list[str]:
    """弃用/修订关系成环 -> FAIL（NC11）。revisions: [{old_id,new_id,relation_type}]"""
    errors = []
    graph = {}
    for r in revisions:
        graph.setdefault(r["old_id"], []).append(r["new_id"])
        if r.get("relation_type") == "alternative_evidence_for":
            errors.append(f"alternative_evidence_for must not chain: {r}")
    # 环检测（DFS）
    state = {}

    def dfs(u, stack):
        state[u] = 1
        for v in graph.get(u, []):
            if state.get(v) == 1:
                errors.append(f"CYCLE in revision graph: {stack + [u, v]}")
            elif state.get(v) is None:
                dfs(v, stack + [u])
        state[u] = 2

    for n in list(graph):
        if state.get(n) is None:
            dfs(n, [])
    return errors


# ---------------------------------------------------------------- 负对照 NC01–NC12（P1 预验收）
def run_controls() -> dict:
    """全部夹具离线（MockFetch），验证错误不被误判为 VERIFIED（R7-G09）。"""
    EVIDENCE_DIR.mkdir(parents=True, exist_ok=True)
    vv = verifier_version()
    real_arxiv_body = (
        b'<?xml version="1.0" encoding="UTF-8"?><feed xmlns="http://www.w3.org/2005/Atom">'
        b'<title>arXiv Query</title><entry>'
        b'<id>http://arxiv.org/abs/2006.05990v5</id>'
        b'<published>2020-06-10T07:23:occZ</published>'
        b'<title>What Matters In On-Policy Reinforcement Learning? A Large-Scale Empirical Study</title>'
        b'<author><name>Marcin Andrychowicz</name></author>'
        b'<author><name>Scott Toney</name></author>'
        b'</entry></feed>'
    ).replace(b"occ", b"00")
    real_crossref_body = json.dumps({"message": {
        "title": ["Hints on Test Data Selection: Help for the Practicing Programmer"],
        "author": [{"family": "DeMillo", "given": "R.A."}],
        "issued": {"date-parts": [[1978]]},
        "container-title": ["Computer"], "DOI": "10.1109/2.351001"}}).encode()
    captcha_body = b"<html><head><title>Attention Required</title></head><body>captcha</body></html>"

    def cited(**kw):
        base = {"key": "nc-fixture", "title_cited": None, "authors_cited": None,
                "year_cited": None, "venue_cited": None, "arxiv_id": None, "doi": None,
                "pmid": None, "claim_cited": "fixture", "citation_revision_hash": "h" * 64}
        base.update(kw)
        return base

    results = {}

    def record(nc_id, desc, expect, got, extra=None):
        ok = expect(got) if callable(expect) else (got == expect)
        results[nc_id] = {"description": desc, "expected": str(expect), "got": str(got),
                          "pass": bool(ok), **(extra or {})}

    # NC01 真实 ID + 错误标题 -> MISMATCH（实体级：ID 指向的论文与引文标题不符）
    f = MockFetch([("export.arxiv.org", (200, "application/atom+xml", real_arxiv_body)),
                   ("dblp.org", (202, "text/html", b"<html>rate limited</html>")),
                   ("semanticscholar", (429, "text/plain", b"rate limited"))])
    ev = verify_citation(cited(key="nc01", arxiv_id="2006.05990",
                               title_cited="Quantum Gravity in Loop Space",
                               authors_cited="Nobody", year_cited="2020"), f, vv)
    record("NC01", "real ID + wrong title", "MISMATCH", ev["identity_status"],
           {"reason": ev["identity_reason"], "decision_eligible": ev["decision_eligible"]})

    # NC02 真实标题 + 错误 ID -> MISMATCH（ID 不可解析；标题兜底可能找到真作品，但 ID 声称已断）
    empty_feed = (b'<?xml version="1.0" encoding="UTF-8"?><feed xmlns="http://www.w3.org/2005/Atom">'
                  b'<title>arXiv Query</title></feed>')
    f2 = MockFetch([("id_list=9999.99999", (200, "application/atom+xml", empty_feed)),
                    ("search_query=ti", (200, "application/atom+xml", real_arxiv_body)),
                    ("dblp.org", (202, "text/html", b"")), ("semanticscholar", (429, "text/plain", b""))])
    ev = verify_citation(cited(key="nc02", arxiv_id="9999.99999",
                               title_cited="What Matters In On-Policy Reinforcement Learning? A Large-Scale Empirical Study",
                               authors_cited="Andrychowicz", year_cited="2020"), f2, vv)
    record("NC02", "real title + wrong ID",
           lambda g: g in ("MISMATCH", "AMBIGUOUS"), ev["identity_status"],
           {"reason": ev["identity_reason"], "decision_eligible": ev["decision_eligible"]})

    # NC03 HTTP 429 -> BLOCKED
    f3 = MockFetch([("export.arxiv.org", (429, "text/plain", b"too many requests")),
                    ("dblp.org", (202, "text/html", b"")), ("semanticscholar", (429, "text/plain", b""))])
    ev = verify_citation(cited(key="nc03", arxiv_id="2006.05990",
                               title_cited="What Matters In On-Policy Reinforcement Learning?"), f3, vv)
    record("NC03", "API 429", "BLOCKED", ev["existence_status"],
           {"decision_eligible": ev["decision_eligible"]})

    # NC04 HTTP 200 + HTML 验证码 -> BLOCKED
    f4 = MockFetch([("export.arxiv.org", (200, "text/html", captcha_body)),
                    ("dblp.org", (202, "text/html", b"")), ("semanticscholar", (429, "text/plain", b""))])
    ev = verify_citation(cited(key="nc04", arxiv_id="2006.05990",
                               title_cited="What Matters In On-Policy Reinforcement Learning?"), f4, vv)
    record("NC04", "200 + captcha HTML", "BLOCKED", ev["existence_status"],
           {"decision_eligible": ev["decision_eligible"]})

    # NC05 全部适用检索正常但无结果 -> NOT_FOUND
    f5 = MockFetch([("export.arxiv.org", (200, "application/atom+xml",
                                          b'<feed xmlns="http://www.w3.org/2005/Atom"><title>q</title></feed>')),
                    ("api.crossref.org", (200, "application/json", b'{"message":{"items":[]}}')),
                    ("dblp.org", (200, "application/json", b'{"result":{"hits":{}}}')),
                    ("semanticscholar", (200, "application/json", b'{"data":[]}'))])
    ev = verify_citation(cited(key="nc05", title_cited="A Paper That Does Not Exist At All",
                               authors_cited="Nonexistent"), f5, vv)
    record("NC05", "all sources valid MISS", "NOT_FOUND", ev["existence_status"],
           {"decision_eligible": ev["decision_eligible"]})

    # NC06 真实论文 + 虚构实验收益 -> UNSUPPORTED（语义层夹具；P3 才做真实审计）
    sem = "UNSUPPORTED"
    decision, reason = derive_decision("VERIFIED", "EXACT", sem, "FRESH")
    record("NC06", "real paper + fabricated gain", False, decision,
           {"reason": reason, "note": "semantic fixture; real audit in P3"})

    # NC07 修改 claim/引文内容不更新时间戳 -> STALE（哈希绑定）
    prev = {"verified_at": "2026-12-01T00:00:00Z", "citation_revision_hash": "old" * 21 + "a"}
    fresh = freshness_status(cited(citation_revision_hash="new" * 21 + "b"), prev, "new" * 21 + "b")
    record("NC07", "content changed, verify not refreshed", "STALE", fresh)

    # NC08 修改已缓存证据一个字节 -> Integrity FAIL
    sha_path, sha = save_evidence(b"original evidence bytes")
    tampered = sha_path and (EVIDENCE_DIR / sha)
    if tampered:
        original = tampered.read_bytes()
        tampered.write_bytes(original[:-1] + bytes([original[-1] ^ 0xFF]))  # 翻一个字节
        disk = load_evidence(sha)
        integrity = "PASS" if disk == original else "FAIL"
        tampered.write_bytes(original)  # 恢复，缓存保持幂等
        record("NC08", "evidence byte tampered", "FAIL", integrity)
    else:
        record("NC08", "evidence byte tampered", "FAIL", "NO_EVIDENCE_WRITTEN")

    # NC09 撤回后仍在 Registry -> 身份存在，决策准入禁止
    f9 = MockFetch([("export.arxiv.org", (200, "application/atom+xml", real_arxiv_body)),
                    ("dblp.org", (202, "text/html", b"")), ("semanticscholar", (429, "text/plain", b""))])
    ev = verify_citation(cited(key="nc09", arxiv_id="2006.05990",
                               title_cited="What Matters In On-Policy Reinforcement Learning? A Large-Scale Empirical Study",
                               authors_cited="Andrychowicz", year_cited="2020"), f9, vv,
                         semantic="DIRECT", retracted=True)
    record("NC09", "retracted but in registry",
           lambda g: g["existence_status"] == "VERIFIED" and g["decision_eligible"] is False,
           {"existence_status": ev["existence_status"], "decision_eligible": ev["decision_eligible"]},
           {"reason": ev["reason_code"]})

    # NC10 PubMed 未收录真实 RL 论文 -> 不影响权威正证据
    f10 = MockFetch([("export.arxiv.org", (200, "application/atom+xml", real_arxiv_body)),
                     ("eutils.ncbi", (200, "application/json", b'{"result":{}}')),
                     ("dblp.org", (202, "text/html", b"")), ("semanticscholar", (429, "text/plain", b""))])
    ev = verify_citation(cited(key="nc10", arxiv_id="2006.05990", pmid="99999999",
                               title_cited="What Matters In On-Policy Reinforcement Learning? A Large-Scale Empirical Study",
                               authors_cited="Andrychowicz", year_cited="2020"), f10, vv)
    record("NC10", "PubMed miss does not block arXiv positive",
           "VERIFIED", ev["existence_status"],
           {"identity": ev["identity_status"], "decision_eligible": ev["decision_eligible"]})

    # NC11 弃用关系成环 -> lint FAIL
    errs = lint_revisions([
        {"old_id": "A", "new_id": "B", "relation_type": "corrected_to"},
        {"old_id": "B", "new_id": "C", "relation_type": "superseded_by"},
        {"old_id": "C", "new_id": "A", "relation_type": "same_work_as"},
    ])
    record("NC11", "revision cycle", lambda g: any("CYCLE" in e for e in g),
           errs, {"n_errors": len(errs)})

    # NC12 alternative_evidence_for 替换但未复核原 claim -> 决策准入禁止（不继承）
    errs12 = lint_revisions([{"old_id": "X", "new_id": "Y",
                              "relation_type": "alternative_evidence_for"}])
    decision, reason = derive_decision("VERIFIED", "EXACT", "UNASSESSED", "FRESH")
    record("NC12", "alternative_evidence_for no inheritance",
           lambda g: decision is False and len(errs12) >= 1,
           {"decision_eligible": decision, "lint_errors": errs12},
           {"reason": reason, "note": "UNASSESSED semantic cannot inherit; alternative chains flagged"})

    n_pass = sum(1 for r in results.values() if r["pass"])
    report = {
        "protocol": "KB-R7-CITATION-INTEGRITY",
        "matching_policy_version": MATCHING_POLICY_VERSION,
        "verifier_version": vv,
        "run_at": _now(),
        "n_controls": len(results), "n_pass": n_pass,
        "all_pass": n_pass == len(results),
        "controls": results,
    }
    NC_REPORT.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return report


# ---------------------------------------------------------------- 真实核验（P2）
def load_inventory() -> list[dict]:
    return [json.loads(l) for l in INVENTORY.read_text(encoding="utf-8").splitlines() if l.strip()]


def load_prev_events() -> dict[str, dict]:
    """上一条同 subject 的成功事件（verified_at 语义 + NC07/NC08 链路）。"""
    prev = {}
    if EVENTS_OUT.exists():
        for l in EVENTS_OUT.read_text(encoding="utf-8").splitlines():
            if not l.strip():
                continue
            try:
                e = json.loads(l)
            except json.JSONDecodeError:
                continue
            if e.get("verified_at"):
                prev[e["subject_id"]] = e  # 只认成功核验（失败不刷新，协议 §8）
    return prev


def cached_fetch_from_events(events_path: Path):
    """R7-G08：从既有核验事件构建 URL -> 缓存响应映射（离线重放不触网）。

    -> (fetch, n_cached)；缓存未命中的 URL -> 404（重放诚实失败，不静默）。
    """
    m = {}
    if events_path.exists():
        for line in events_path.read_text(encoding="utf-8").splitlines():
            if not line.strip():
                continue
            try:
                ev = json.loads(line)
            except json.JSONDecodeError:
                continue
            for q in ev.get("evidence", []):
                ep, sha = q.get("endpoint"), q.get("sha256")
                if not ep or not sha:
                    continue
                p = EVIDENCE_DIR / sha
                if p.exists():
                    m.setdefault(ep, (q.get("http_status"), q.get("content_type", ""), p.read_bytes()))

    def fetch(url, timeout=30):
        return m.get(url, (404, "text/plain", b"no cached evidence for replay"))

    return fetch, len(m)


def run_live(limit: int | None, replay: bool) -> dict:
    inv = load_inventory()
    if limit:
        inv = inv[:limit]
    vv = verifier_version()
    prev_all = load_prev_events()

    if replay:
        # R7-G08：用既有事件的证据缓存离线供给重放，绝不触网。
        # 非破坏性：重放结果写 replay-events.jsonl，权威 verification-events.jsonl 不被覆盖。
        fetch, n_cached = cached_fetch_from_events(EVENTS_OUT)
        print(f"replay: loaded {n_cached} cached responses from {EVENTS_OUT.name}")
        offline = True
    else:
        fetch = throttled_fetch
        offline = False

    events, n_verified, n_mismatch, n_notfound, n_blocked = [], 0, 0, 0, 0
    integrity_fail = 0
    for i, cited in enumerate(inv, 1):
        ev = verify_citation(cited, fetch, vv, prev_event=prev_all.get(cited["key"]))
        events.append(ev)
        n_verified += ev["existence_status"] == "VERIFIED"
        n_mismatch += ev["identity_status"] == "MISMATCH"
        n_notfound += ev["existence_status"] == "NOT_FOUND"
        n_blocked += ev["existence_status"] == "BLOCKED"
        integrity_fail += sum(1 for e in ev["evidence"] if e["integrity"] == "FAIL")
        flag = "OK " if ev["decision_eligible"] else "HOLD"
        print(f"[{i:2d}/{len(inv)}] {flag} {cited['key']:24s} "
              f"ex={ev['existence_status']:9s} id={ev['identity_status']:9s} "
              f"sem={ev['semantic_status']:11s} fresh={ev['freshness_status']:5s} "
              f"reason={ev['reason_code']}", flush=True)
        if not offline:
            time.sleep(1.0)  # 限流自律：registry 礼貌间隔

    # 写事件：live -> 权威文件（整体重写保证幂等对账）；replay -> 对账文件（绝不覆盖权威事件）
    out_path = (REPO / "kb" / "r7" / "replay-events.jsonl") if replay else EVENTS_OUT
    out_path.write_text(
        "\n".join(json.dumps(e, ensure_ascii=False, sort_keys=True) for e in events) + "\n",
        encoding="utf-8")

    summary = {
        "run_at": _now(), "mode": "replay" if replay else "live",
        "verifier_version": vv, "matching_policy_version": MATCHING_POLICY_VERSION,
        "n_citations": len(inv),
        "existence": {"VERIFIED": n_verified, "NOT_FOUND": n_notfound, "BLOCKED": n_blocked},
        "identity_MISMATCH": n_mismatch,
        "evidence_integrity_fail": integrity_fail,
        "decision_eligible": sum(1 for e in events if e["decision_eligible"]),
        "note": "decision_eligible 需 P3 语义审计后才可能为真；P2 阶段 UNASSESSED 一律 HOLD（fail-closed）",
    }
    if replay:
        # R7-G08：重放裁决与权威事件对账（只比裁决维度，时间戳不计）
        prev_map = {}
        if EVENTS_OUT.exists():
            for line in EVENTS_OUT.read_text(encoding="utf-8").splitlines():
                if line.strip():
                    pe = json.loads(line)
                    prev_map[pe["subject_id"]] = pe
        diffs = []
        for e in events:
            p = prev_map.get(e["subject_id"])
            if not p:
                diffs.append(f"{e['subject_id']}: NEW (no authoritative event)")
            elif (p["identity_status"], p["existence_status"]) != (e["identity_status"], e["existence_status"]):
                diffs.append(f"{e['subject_id']}: {p['identity_status']}/{p['existence_status']}"
                             f" -> {e['identity_status']}/{e['existence_status']} ({e['identity_reason']})")
        summary["replay_verdict_diffs"] = diffs
        summary["replay_note"] = "replay-events.jsonl 为对账产物；verification-events.jsonl 仍为权威"
        (REPO / "kb" / "r7" / "R7-P2-replay-summary.json").write_text(
            json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    else:
        (REPO / "kb" / "r7" / "R7-P2-run-summary.json").write_text(
            json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    return summary


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--controls", action="store_true", help="P1 预验收：跑 NC01–NC12 离线夹具")
    ap.add_argument("--run", action="store_true", help="P2 真实核验（触网）")
    ap.add_argument("--replay", action="store_true", help="只用证据缓存离线重放（R7-G08）")
    ap.add_argument("--limit", type=int, default=None)
    args = ap.parse_args()

    if args.controls:
        rep = run_controls()
        print(f"NC controls: {rep['n_pass']}/{rep['n_controls']} pass, all_pass={rep['all_pass']}")
        for k, v in rep["controls"].items():
            print(f"  {'PASS' if v['pass'] else 'FAIL'} {k}: {v['description']} -> got {v['got']}")
        return 0 if rep["all_pass"] else 1
    if args.run or args.replay:
        run_live(args.limit, args.replay)
        return 0
    ap.print_help()
    return 2


if __name__ == "__main__":
    raise SystemExit(main())