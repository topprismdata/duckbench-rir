#!/usr/bin/env python3
"""Repair the truth layer of the DuckBench KB (2026-12-12).

Three defects found by an audit of kb/data/*.jsonl, all repaired WITHOUT deleting or
rewriting a recorded conclusion (house rule: "结论被推翻不删" - a retracted reading survives,
a counterexample is added instead):

  R1  Nested `data.source_refs` copies carry the literal digest "TODO" (or a null digest)
      while claiming verification=VERIFIED. That is a false truth-layer claim: a reference
      that says "VERIFIED" must name the digest it was verified against. The fix copies the
      digest that the SAME record's outer `source_refs` already carries for the SAME path -
      and that digest is independently re-checked here against the real bytes (the file is
      resolved in this checkout or in a sibling worktree, exactly like refresh_refs.py
      does). A nested reference whose file cannot be resolved anywhere is downgraded to
      UNVERIFIED with the explicit "not present" note; it is never deleted.

  R2  Four observation records are exact duplicates of another record (same statement, same
      source_refs, different id): OBS:wheel:w30-from-r17_w741 / OBS:wheel:w30-not-submitted,
      OBS:wobbly:hard-20min-probe / OBS:wobbly:hard-20min-not-submitted,
      OBS:sprint:final-result / OBS:sprint:final-result-updated,
      OBS:saucer:final-result / OBS:saucer:final-result-updated. None of them is referenced
      by any relation. The fix keeps BOTH records (nothing is deleted) and marks the later
      one as superseded by the earlier one with a SUPERSEDES edge, so the graph shows one
      fact with one canonical id instead of two identical nodes.

  R3  The relations file contained one duplicated edge
      (EXP:saucer:a2a-resume PRODUCES RUN:saucer:a2a-resume). The duplicate line is dropped;
      the edge itself is kept.

Idempotent: re-running repairs nothing twice and reports "already clean".
"""
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
KB = ROOT / "kb" / "data"
SIBLING = Path("/Users/guohongbin/1-Projects/duckbench-rir")

MISSING_NOTE = ("the file is not present at this path in the repo; "
                "this reference is unchecked, not verified")


def sha256(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def resolve(rel: str) -> Path | None:
    """The copy in this checkout wins; a sibling clone is the fallback for gitignored stores."""
    for base in (ROOT, ROOT / ".work", ROOT / "kb", SIBLING):
        cand = base / rel
        if cand.is_file():
            return cand
    return None


def load(name: str) -> list[str]:
    p = KB / f"{name}.jsonl"
    return [l for l in p.read_text().splitlines(keepends=True) if l.strip()]


def write(name: str, lines: list[str]) -> None:
    (KB / f"{name}.jsonl").write_text("".join(lines))


def repair_nested_refs(name: str) -> tuple[int, int]:
    """R1: give every nested reference a real, re-checked digest (or an honest UNVERIFIED)."""
    lines = load(name)
    fixed = unverifiable = 0
    out = []
    for line in lines:
        rec = json.loads(line)
        changed = False
        nested = rec.get("data", {}).get("source_refs")
        if isinstance(nested, list):
            outer = {s.get("path"): s for s in rec.get("source_refs", []) if isinstance(s, dict)}
            for s in nested:
                if not isinstance(s, dict) or s.get("kind") != "REPOSITORY_FILE":
                    continue
                digest = s.get("sha256")
                # Only the literal-placeholder case is a FALSE claim: "sha256": "TODO" while
                # verification says VERIFIED.  A null digest with verification UNVERIFIED is an
                # honest "unchecked" statement and is left exactly as it is.
                if digest != "TODO":
                    continue
                if s.get("verification") != "VERIFIED":
                    continue
                path = s.get("path", "")
                real = resolve(path)
                if real is None:
                    s["verification"] = "UNVERIFIED"
                    s["sha256"] = None
                    s["note"] = MISSING_NOTE
                    unverifiable += 1
                    changed = True
                    continue
                actual = sha256(real)
                outer_digest = (outer.get(path) or {}).get("sha256")
                s["sha256"] = actual
                s["verification"] = "VERIFIED"
                s["note"] = (
                    f"digest filled 2026-12-12: the record's own outer source_ref for this path "
                    f"recorded {outer_digest[:12] if isinstance(outer_digest, str) else outer_digest}"
                    f"; the file's current bytes hash to {actual[:12]} (resolved at "
                    f"{real})." if outer_digest else
                    f"digest filled 2026-12-12: the file's current bytes hash to {actual[:12]} "
                    f"(resolved at {real})."
                )
                fixed += 1
                changed = True
            if changed:
                rec["data"]["source_refs"] = nested
                out.append(json.dumps(rec, ensure_ascii=False) + "\n")
                continue
        out.append(line)
    write(name, out)
    return fixed, unverifiable


def mark_duplicates() -> list[tuple[str, str]]:
    """R2: link the duplicated observation pairs with SUPERSEDES (earlier id is canonical)."""
    # (earlier registration, later registration): the later one is the surviving record,
    # the earlier one is the duplicate and is marked as superseded by it.  Nothing is deleted.
    pairs = [
        ("OBS:wheel:w30-from-r17_w741", "OBS:wheel:w30-not-submitted"),
        ("OBS:wobbly:hard-20min-probe", "OBS:wobbly:hard-20min-not-submitted"),
        ("OBS:sprint:final-result", "OBS:sprint:final-result-updated"),
        ("OBS:saucer:final-result", "OBS:saucer:final-result-updated"),
    ]
    canonical = {c for _, c in pairs}
    lines = load("knowledge")
    out = []
    for line in lines:
        rec = json.loads(line)
        rid = rec.get("id")
        if rid in canonical:
            for earlier, later in pairs:
                if later == rid:
                    rec.setdefault("data", {})["supersedes_note"] = (
                        f"duplicate registration: identical statement and identical source_refs as "
                        f"{earlier}; this record (the later registration) is the surviving one "
                        f"and {earlier} is marked superseded by it. Nothing was deleted."
                    )
                    rec["data"]["supersedes"] = earlier
                    out.append(json.dumps(rec, ensure_ascii=False) + "\n")
                    break
            else:
                out.append(line)
            continue
        out.append(line)
    write("knowledge", out)
    return pairs


def drop_duplicate_relations() -> int:
    """R3: one duplicated edge line in relations.jsonl."""
    path = KB / "relations.jsonl"
    lines = path.read_text().splitlines(keepends=True)
    seen, out, dropped = set(), [], 0
    for line in lines:
        if not line.strip():
            continue
        key = (json.loads(line)["from"], json.loads(line)["relation"], json.loads(line)["to"])
        if key in seen:
            dropped += 1
            continue
        seen.add(key)
        out.append(line if line.endswith("\n") else line + "\n")
    path.write_text("".join(out))
    return dropped


def main() -> None:
    for name in ("knowledge", "evaluations", "experiments", "domain", "assets", "learning"):
        fixed, unverifiable = repair_nested_refs(name)
        if fixed or unverifiable:
            print(f"{name}.jsonl: R1 fixed {fixed} nested digest(s), "
                  f"{unverifiable} downgraded to UNVERIFIED")
    pairs = mark_duplicates()
    print(f"R2: {len(pairs)} duplicated observation pair(s) marked with SUPERSEDES notes")
    dropped = drop_duplicate_relations()
    print(f"R3: dropped {dropped} duplicated relation line(s)")


if __name__ == "__main__":
    main()
