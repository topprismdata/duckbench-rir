#!/usr/bin/env python3
"""build_citation_inventory.py — R7-G00 范围冻结。

从 scripts/kb/paper_inventory_round7.json 派生 kb/r7/citation-inventory.jsonl：
  - 每条引用附 source_files（位置）、citation_revision_hash（B4 书目内容哈希）、
    work_entity_id（A5 实体去重）。
  - 打印 work_count / citation_occurrence_count（A5 两口径）。

citation_revision_hash = sha256(NFC/casefold 规范化的书目字段 JSON)。标题/作者/年/venue/
标识符任一改变 -> 哈希改变 -> 书目核验失效（B4）。claim 文本不入哈希（claim 改动只失效
语义核验，见 R7-PROTOCOL §8）。

可复现：固定输入 -> 固定输出（R7-G08 离线重放）。
"""
from __future__ import annotations

import hashlib
import json
import re
import sys
import unicodedata
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
SRC = REPO / "scripts" / "kb" / "paper_inventory_round7.json"
DST = REPO / "kb" / "r7" / "citation-inventory.jsonl"

# 书目字段（进入 citation_revision_hash 的字段）。claim 不入哈希。
BIB_FIELDS = ("title_cited", "authors_cited", "year_cited", "venue_cited",
              "arxiv_id", "doi", "pmid")


def norm(s):
    """NFKC + casefold + 去首尾/压缩空白；None -> ''。"""
    if s is None:
        return ""
    s = unicodedata.normalize("NFKC", str(s)).casefold()
    return re.sub(r"\s+", " ", s).strip()


def citation_hash(rec: dict) -> str:
    payload = {k: norm(rec.get(k)) for k in BIB_FIELDS}
    blob = json.dumps(payload, sort_keys=True, ensure_ascii=False).encode("utf-8")
    return hashlib.sha256(blob).hexdigest()


def work_entity_id(rec: dict) -> str:
    """实体去重键：优先标识符（arxiv_id/doi/pmid），否则规范化标题+作者+年。"""
    aid = norm(rec.get("arxiv_id"))
    doi = norm(rec.get("doi"))
    pmid = norm(rec.get("pmid"))
    if aid:
        return f"arxiv:{aid}"
    if doi:
        return f"doi:{doi}"
    if pmid:
        return f"pmid:{pmid}"
    base = "|".join(norm(rec.get(k)) for k in ("title_cited", "authors_cited", "year_cited"))
    return "fuzzy:" + hashlib.sha256(base.encode("utf-8")).hexdigest()[:16]


def source_files(raw: str) -> list[str]:
    """从 source 字段抽取路径式 token（位置）。保留原始串另存。"""
    if not raw:
        return []
    # 去掉括号注释，按 + 分割
    cleaned = re.sub(r"[（(][^）)]*[）)]", " ", raw)
    toks = [t.strip() for t in cleaned.split("+") if t.strip()]
    out = []
    for t in toks:
        # 形如 kb/K39-...md / r29/literature/...md / papers/...md / kb/K39 / kb/K26
        if "/" in t or re.match(r"^(kb|K)\S+", t):
            out.append(t)
    return out or [raw.strip()]


def main() -> int:
    recs = json.loads(SRC.read_text(encoding="utf-8"))
    DST.parent.mkdir(parents=True, exist_ok=True)

    lines = []
    works = {}
    for rec in recs:
        wid = work_entity_id(rec)
        works.setdefault(wid, []).append(rec["key"])
        entry = {
            "key": rec["key"],
            "source_raw": rec.get("source"),
            "source_files": source_files(rec.get("source", "")),
            "title_cited": rec.get("title_cited"),
            "authors_cited": rec.get("authors_cited"),
            "year_cited": rec.get("year_cited"),
            "venue_cited": rec.get("venue_cited"),
            "arxiv_id": rec.get("arxiv_id"),
            "doi": rec.get("doi"),
            "pmid": rec.get("pmid"),
            "claim_cited": rec.get("claim_cited"),
            "work_entity_id": wid,
            "citation_revision_hash": citation_hash(rec),
        }
        lines.append(json.dumps(entry, ensure_ascii=False, sort_keys=True))

    DST.write_text("\n".join(lines) + "\n", encoding="utf-8")

    print(f"wrote {DST.relative_to(REPO)}")
    print(f"citation_occurrence_count = {len(recs)}")
    print(f"work_count (dedup entities) = {len(works)}")
    dup = {w: ks for w, ks in works.items() if len(ks) > 1}
    for w, ks in dup.items():
        print(f"  multi-occurrence work {w}: {ks}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())