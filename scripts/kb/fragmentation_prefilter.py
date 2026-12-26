#!/usr/bin/env python3
"""fragmentation_prefilter — lexical candidate pairs for KB doc consolidation (ANF fragmentation
workflow: lexical similarity is a PRE-FILTER ONLY; humans decide, never auto-merge).

Scans kb/*.md and duck-rl/kb/*.md, computes TF-IDF token overlap on titles+headings, emits
candidate pairs above a threshold as a triage list (requires_human_review: true) plus
contradiction hints (opposite guidance on same trigger is NOT checked automatically — only listed
for human review). Output: kb/generated/fragmentation_candidates.json (read-only generated).

Usage: python3 scripts/kb/fragmentation_prefilter.py [--threshold 0.35] [--top 30] [--json]
"""
from __future__ import annotations

import argparse
import json
import math
import re
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DIRS = [ROOT / "kb", ROOT / "duck-rl/kb"]


def tokens(text: str) -> Counter:
    # latin words + CJK bigrams (cheap; lexical only)
    low = text.lower()
    words = re.findall(r"[a-z0-9_]{2,}", low)
    cjk = re.findall(r"[\u4e00-\u9fff]", low)
    bigrams = ["".join(cjk[i:i + 2]) for i in range(len(cjk) - 1)]
    return Counter(words + bigrams)


def doc_of(path: Path) -> str:
    txt = path.read_text(encoding="utf-8", errors="ignore")
    lines = [l.strip() for l in txt.splitlines() if l.strip()]
    head = []
    for l in lines[:8]:
        head.append(re.sub(r"^#+\s*", "", l))
    for l in lines[8:27]:
        if l.startswith("#"):
            head.append(re.sub(r"^#+\s*", "", l))
    return " ".join(head)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--threshold", type=float, default=0.35)
    ap.add_argument("--top", type=int, default=30)
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()

    docs = {}
    for d in DIRS:
        for p in sorted(d.glob("*.md")):
            if p.name.startswith(("PLAN", "README", "COMPETITION", "H-S3", "DIAG")):
                continue
            docs[p.relative_to(ROOT).as_posix()] = tokens(doc_of(p))
    names = list(docs)
    df = Counter()
    for n in names:
        df.update(set(docs[n]))
    N = len(names)
    idf = {t: math.log((N + 1) / (c + 1)) + 1 for t, c in df.items()}

    def vec(c):
        v = {t: (1 + math.log(x)) * idf.get(t, 1) for t, x in c.items()}
        nv = math.sqrt(sum(x * x for x in v.values())) or 1.0
        return {t: x / nv for t, x in v.items()}

    V = {n: vec(c) for n, c in docs.items()}
    pairs = []
    for i in range(len(names)):
        for j in range(i + 1, len(names)):
            a_, b_ = V[names[i]], V[names[j]]
            if len(a_) > len(b_):
                a_, b_ = b_, a_
            sim = sum(x * b_.get(t, 0.0) for t, x in a_.items())
            if sim >= a.threshold:
                pairs.append({"a": names[i], "b": names[j], "similarity": round(sim, 3),
                              "requires_human_review": True})
    pairs.sort(key=lambda x: -x["similarity"])
    out = {"lexical_prefilter_only": True, "threshold": a.threshold, "docs": N,
           "pairs": pairs[:a.top]}
    dst = ROOT / "kb/generated/fragmentation_candidates.json"
    dst.parent.mkdir(parents=True, exist_ok=True)
    dst.write_text(json.dumps(out, ensure_ascii=False, indent=1))
    if a.json:
        print(json.dumps(out, ensure_ascii=False, indent=1))
    else:
        print(f"docs={N} threshold={a.threshold} pairs={len(pairs)} -> {dst}")
        for p in pairs[:15]:
            print(f"  {p['similarity']:.2f}  {p['a']}  <->  {p['b']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
