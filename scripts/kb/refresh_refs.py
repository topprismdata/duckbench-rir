#!/usr/bin/env python3
"""kb_refresh_refs.py -- make every artifact reference in the KB true.

Every REPOSITORY_FILE source_ref and every EvidenceArtifact points at a file. Two things
can be wrong, and both put a falsehood into the truth layer:

  * the file is there but nobody ever recorded its hash -> "this artifact exists" is an
    unfalsifiable claim;
  * the file is NOT there, but the record says it was removed / or says nothing -> a
    reader cannot tell a missing artifact from an unchecked one.

This walks every record in kb/data, resolves each path against the repo, and writes the
truth: sha256 + VERIFIED when the file is there, UNVERIFIED with an explicit note when it
is not. It never invents a hash and never deletes a record.

Usage: python .work/kb_refresh_refs.py [--dry]
"""
from __future__ import annotations

import hashlib
import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]   # scripts/kb/refresh_refs.py -> the repo root
DATA = ROOT / "kb/data"
DRY = "--dry" in sys.argv


def sha256(p: pathlib.Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def resolve(rel: str):
    """resolve a recorded path against the repo root; None when it is not there"""
    for base in (ROOT,):
        cand = (base / rel).resolve()
        if cand.is_file():
            return cand
    # some records store a path relative to the working directory they were written from
    for base in (ROOT / ".work", ROOT / "kb"):
        cand = (base / rel).resolve()
        if cand.is_file():
            return cand
    return None


MANIFEST = ROOT / "sop-package/manifest.yaml"


def dir_digest(path: pathlib.Path) -> str:
    """content hash of a directory: sha256 over the sorted (relpath, filehash) list."""
    h = hashlib.sha256()
    for f in sorted(p for p in path.rglob("*") if p.is_file()):
        h.update(str(f.relative_to(path)).encode("utf-8"))
        h.update(sha256(f).encode("ascii"))
    return "dir:" + h.hexdigest()


def path_digest(rel: str):
    """-> (digest, kind) for a manifest path; (None, 'external') for paths outside the repo."""
    if rel.startswith("~"):
        return None, "external"
    p = (ROOT / rel)
    if p.is_file():
        return sha256(p), "file"
    if p.is_dir():
        return dir_digest(p), "dir"
    return None, "missing"


def refresh_manifest() -> tuple[int, int]:
    """Keep the SOP package manifest's hashes true.

    The manifest is the normative single source and binds the paper, the review record and
    the agent entry point by hash -- but a comment promising "refreshed by
    scripts/kb/refresh_refs.py" is a promise the tool has to keep. This walks the manifest
    line by line (no yaml module here) and rewrites the sha256 that follows each path.
    """
    if not MANIFEST.exists():
        return 0, 0
    lines = MANIFEST.read_text(encoding="utf-8").splitlines()
    updated = 0
    unresolved = 0
    for i, line in enumerate(lines):
        m = re.match(r"^(\s*)path:\s*(\S+)\s*$", line)
        if not m:
            continue
        indent, rel = m.group(1), m.group(2)
        # find the next sha256 line at the same indent
        for j in range(i + 1, min(i + 5, len(lines))):
            m2 = re.match(r"^(\s*)sha256:\s*(\S.*)$", lines[j])
            if not m2:
                continue
            if m2.group(1) != indent:
                break
            digest, kind = path_digest(rel)
            if digest is None:
                if kind == "external":
                    lines[j] = f"{indent}sha256: external          # outside the repo: not hashed here"
                else:
                    lines[j] = f"{indent}sha256: MISSING          # {rel} does not exist"
                    unresolved += 1
                break
            new = f"{indent}sha256: {digest}"
            if new != lines[j]:
                lines[j] = new
                updated += 1
            break
    if updated and not DRY:
        MANIFEST.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return updated, unresolved


def main() -> int:
    stats = {"verified": 0, "missing": 0, "unchanged": 0, "notes_changed": 0}
    missing: list[tuple[str, str]] = []
    changed_files: dict[str, list] = {}

    for f in sorted(DATA.glob("*.jsonl")):
        rows = [json.loads(l) for l in f.read_text(encoding="utf-8").splitlines() if l.strip()]
        touched = []
        for r in rows:
            for s in r.get("source_refs") or []:
                path = s.get("path")
                if not path or s.get("kind") != "REPOSITORY_FILE":
                    continue
                p = resolve(path)
                if p is None:
                    s["verification"] = "UNVERIFIED"
                    note = s.get("note") or ""
                    if "not present" not in note:
                        s["note"] = (note + " | the file is not present at this path in the repo; "
                                     "this reference is unchecked, not verified").strip(" |")
                        stats["notes_changed"] += 1
                    stats["missing"] += 1
                    missing.append((r.get("id", "?"), path))
                    continue
                digest = sha256(p)
                if s.get("sha256") != digest or s.get("verification") != "VERIFIED":
                    s["sha256"] = digest
                    s["verification"] = "VERIFIED"
                    stats["verified"] += 1
                else:
                    stats["unchanged"] += 1
            # EvidenceArtifact records keep their path in data.path
            d = r.get("data") or {}
            if r.get("type") == "EvidenceArtifact" and d.get("path"):
                p = resolve(d["path"])
                if p is None:
                    d["verification"] = "UNVERIFIED"
                    d["verification_note"] = ("the file is not present at this path in the repo; "
                                              "this artifact reference is unchecked, not verified")
                    stats["missing"] += 1
                    missing.append((r.get("id", "?"), d["path"]))
                else:
                    digest = sha256(p)
                    if d.get("sha256") != digest or d.get("verification") != "VERIFIED":
                        d["sha256"] = digest
                        d["verification"] = "VERIFIED"
                        d.pop("verification_note", None)
                        stats["verified"] += 1
                    else:
                        stats["unchanged"] += 1
            touched.append(r)
        if touched:
            changed_files[f.name] = touched

    for name, rows in changed_files.items():
        if DRY:
            continue
        (DATA / name).write_text("\n".join(json.dumps(r, ensure_ascii=False) for r in rows) + "\n",
                                 encoding="utf-8")

    print(f"  verified/updated: {stats['verified']}   unchanged: {stats['unchanged']}   "
          f"missing: {stats['missing']}   notes rewritten: {stats['notes_changed']}")
    if missing:
        print("  references whose file is not in the repo:")
        for eid, path in missing:
            print(f"     {eid}  ->  {path}")
    m_updated, m_unresolved = refresh_manifest()
    print(f"  manifest hashes refreshed: {m_updated}   unresolved: {m_unresolved}")
    if m_unresolved:
        print("  (a manifest path does not exist -- the normative package would point at nothing)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
