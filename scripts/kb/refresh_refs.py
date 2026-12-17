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

Two rules make the write safe to trust:

  * **Worktree-aware resolution.** A path is resolved against every working root of this
    repository (`git worktree list`), not only the one the script happens to run from.
    Artifacts that live in a gitignored directory (duck-rl/submissions/, duck-rl/home/)
    exist in the main checkout while a sibling worktree does not have them. Resolving
    only the current root made 29 healthy records look "missing" and would have rewritten
    them into UNVERIFIED -- a claim that contradicts the checkout the record was written
    in, and that flips back the moment the script runs there.
  * **Drift is reported, never healed.** When the file is there but its bytes differ from
    the recorded sha256, the file changed after the record was made (or the record was
    wrong). Overwriting the recorded hash would silently re-anchor a claim -- an audit of
    one specific version of a file -- to bytes nobody re-checked. Instead the reference
    goes UNVERIFIED and keeps the recorded digest as the anchor of the original claim,
    with a note naming both digests. Re-registering a reference after a human has
    re-checked it is a separate, explicit act.

  * **A VERIFIED reference must not point at a missing git-TRACKED file.** `missing` is NOT
    required to be 0: scratch artifacts under `.work/` are purged, and gitignored artifacts
    are legitimately absent from a fresh clone. The invariant that can actually hold in
    EVERY checkout is "no VERIFIED reference points at a git-tracked file that is missing",
    and a dry run exits non-zero while that is violated. For the untracked artifacts the
    check is the recorded sha256, not the presence of the file.

Usage: python scripts/kb/refresh_refs.py [--dry]
"""
from __future__ import annotations

import hashlib
import json
import pathlib
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]   # scripts/kb/refresh_refs.py -> the repo root
DATA = ROOT / "kb/data"
DRY = "--dry" in sys.argv

MISSING_NOTE_REF = ("the file is not present at this path in the repo; "
                    "this reference is unchecked, not verified")
MISSING_NOTE_ART = ("the file is not present at this path in the repo; "
                    "this artifact reference is unchecked, not verified")
MISSING_NOTES = (MISSING_NOTE_REF, MISSING_NOTE_ART)
DRIFT_PREFIX = "the file changed after it was recorded:"

_ROOTS: list[pathlib.Path] | None = None
_TRACKED: set[str] | None = None


def sha256(p: pathlib.Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def _git(*args: str) -> str:
    try:
        r = subprocess.run(["git", "-C", str(ROOT), *args], capture_output=True, text=True)
    except OSError:
        return ""
    return r.stdout if r.returncode == 0 else ""


def worktree_roots() -> list[pathlib.Path]:
    """Every working root of this repository, the current one first.

    A repository can have several worktrees. An artifact that lives in a gitignored
    directory is usually present in one of them only, so resolving against the current
    root alone makes the result depend on where the script runs.
    """
    global _ROOTS
    if _ROOTS is None:
        roots = [ROOT]
        for line in _git("worktree", "list", "--porcelain").splitlines():
            if line.startswith("worktree "):
                p = pathlib.Path(line[len("worktree "):]).resolve()
                if p not in roots:
                    roots.append(p)
        _ROOTS = roots
    return _ROOTS


def tracked_paths() -> set[str]:
    """the paths git tracks in this repository, relative to the repo root.

    A reference to a file that is not tracked points into a local, gitignored store
    (duck-rl/submissions/, duck-rl/home/): the artifact exists, but a fresh clone cannot
    open it -- the recorded sha256 is then the only way to check it.
    """
    global _TRACKED
    if _TRACKED is None:
        out = _git("ls-files")
        _TRACKED = set(out.splitlines()) if out else set()
    return _TRACKED


def resolve(rel: str) -> tuple[pathlib.Path | None, list[pathlib.Path]]:
    """(the copy in this checkout, the copies in sibling worktrees).

    The copy in this checkout wins: it is the file the record was written about. Sibling
    worktrees are the fallback for artifacts that live in a gitignored directory and are
    therefore absent from this checkout (duck-rl/submissions/, duck-rl/home/).
    """
    mine: pathlib.Path | None = None
    others: list[pathlib.Path] = []
    for base in worktree_roots():
        for prefix in (base, base / ".work", base / "kb"):
            try:
                cand = (prefix / rel).resolve()
            except OSError:
                continue
            if not cand.is_file():
                continue
            if base == ROOT:
                if mine is None:
                    mine = cand
            elif cand not in others:
                others.append(cand)
    return mine, others


def _note_segments(note: str | None) -> list[str]:
    return [s for s in (note or "").split(" | ") if s.strip()]


def _is_missing_note(seg: str) -> bool:
    """a note this tool wrote to say "the file is not there" (either wording)"""
    return seg.startswith("the file is not present at this path in the repo;")


def _set_note(note: str | None, text: str) -> str:
    """append the tool's note; never overwrite text that is already there.

    The two reference kinds carry different wordings ("this reference ..." vs "this
    artifact reference ..."), and a record may already hold either one -- so the check is
    "is a missing-file note already there", not "is this exact sentence there".
    """
    segs = _note_segments(note)
    if not any(_is_missing_note(s) for s in segs) and text not in segs:
        segs.append(text)
    return " | ".join(segs)


def _clear_tool_notes(note: str | None) -> str:
    """drop this tool's own notes when a reference verifies again"""
    keep = [s for s in _note_segments(note)
            if not (_is_missing_note(s) or s.startswith(DRIFT_PREFIX))]
    return " | ".join(keep)


def _refresh(s: dict, stats: dict, missing: list, drifted: list, eid: str,
             note_key: str, path_key: str, note_text: str) -> None:
    """update one reference in place"""
    path = s.get(path_key)
    before_note = s.get(note_key)
    mine, others = resolve(path)
    if mine is None and not others:
        if s.get("verification") == "VERIFIED" and path in tracked_paths():
            # the record says "I checked this file", the checkout says "it is not there":
            # a falsehood in the truth layer. Only a GIT-TRACKED file counts -- a tracked
            # file is in every clone, so its absence is a defect of the checkout. A
            # gitignored artifact is legitimately absent from a fresh clone; the reader
            # checks it against the recorded sha256 instead (that is what the digest in
            # the record is for).
            stats["missing_verified"] += 1
            stats.setdefault("missing_verified_items", []).append((eid, path))
        s["verification"] = "UNVERIFIED"
        s[note_key] = _set_note(before_note, note_text)
        if s.get(note_key) != before_note:
            stats["notes_changed"] += 1
        stats["missing"] += 1
        missing.append((eid, path))
        return
    if mine is None and len({sha256(p) for p in others}) > 1:
        detail = ", ".join(f"{sha256(p)[:12]} ({p})" for p in others)
        s["verification"] = "UNVERIFIED"
        s[note_key] = _set_note(before_note,
                                f"the copies of this file in this repository's worktrees "
                                f"disagree: {detail}")
        if s.get(note_key) != before_note:
            stats["notes_changed"] += 1
        stats["divergent"] += 1
        stats.setdefault("divergent_items", []).append((eid, path, detail))
        return
    p = mine if mine is not None else others[0]
    digest = sha256(p)
    recorded = s.get("sha256")
    if recorded and recorded != digest:
        s["verification"] = "UNVERIFIED"
        s[note_key] = _set_note(before_note,
                                f"{DRIFT_PREFIX} recorded {recorded[:12]}, current {digest[:12]}; "
                                "the recorded digest is kept as the anchor of the original claim")
        if s.get(note_key) != before_note:
            stats["notes_changed"] += 1
        stats["drifted"] += 1
        drifted.append((eid, path, recorded, digest))
        return
    if s.get("verification") != "VERIFIED" or not recorded:
        s["sha256"] = digest
        s["verification"] = "VERIFIED"
        s[note_key] = _clear_tool_notes(before_note)
        if s.get(note_key) != before_note:
            stats["notes_changed"] += 1
        stats["verified"] += 1
    else:
        stats["unchanged"] += 1


def main() -> int:
    stats = {"verified": 0, "unchanged": 0, "missing": 0, "drifted": 0, "divergent": 0,
             "notes_changed": 0, "missing_verified": 0, "malformed_refs": 0}
    missing: list[tuple[str, str]] = []
    drifted: list[tuple[str, str, str, str]] = []
    changed_files: dict[str, list] = {}

    # kb/data/knowledge.jsonl is now multi-GB with frozen snapshot lines: read it as a
    # stream, and never rewrite a giant file wholesale (write mode is a coordinated act).
    for f in sorted(DATA.glob("*.jsonl")):
        giant = f.stat().st_size > 256 * 1024 * 1024
        if giant and not DRY:
            print(f"  SKIP write mode for {f.name}: {f.stat().st_size} bytes; "
                  "run --dry first and coordinate a streaming rewrite")
            continue
        touched = []
        for line in f.open(encoding="utf-8"):
            if not line.strip():
                continue
            r = json.loads(line)
            for s in r.get("source_refs") or []:
                if not isinstance(s, dict):
                    # known frozen-debt shape (e.g. SETTLE:ACT-53b41…): report, never crash
                    stats["malformed_refs"] += 1
                    continue
                if not s.get("path") or s.get("kind") != "REPOSITORY_FILE":
                    continue
                _refresh(s, stats, missing, drifted, r.get("id", "?"), "note", "path",
                         MISSING_NOTE_REF)
            # EvidenceArtifact records keep their path in data.path
            d = r.get("data") or {}
            if r.get("type") == "EvidenceArtifact" and d.get("path"):
                _refresh(d, stats, missing, drifted, r.get("id", "?"),
                         "verification_note", "path", MISSING_NOTE_ART)
            touched.append(r)
        if touched and not giant:
            changed_files[f.name] = touched

    for name, rows in changed_files.items():
        if DRY:
            continue
        (DATA / name).write_text("\n".join(json.dumps(r, ensure_ascii=False) for r in rows) + "\n",
                                 encoding="utf-8")

    print(f"  verified/updated: {stats['verified']}   unchanged: {stats['unchanged']}   "
          f"missing: {stats['missing']}   drifted: {stats['drifted']}   "
          f"divergent: {stats['divergent']}   notes rewritten: {stats['notes_changed']}   "
          f"malformed refs (reported, not healed): {stats['malformed_refs']}")
    if missing:
        print("  references whose file is not in the repo:")
        for eid, path in missing:
            print(f"     {eid}  ->  {path}")
    if drifted:
        print("  references whose file changed after it was recorded (NOT healed; "
              "re-register only after a human re-checked them):")
        for eid, path, recorded, current in drifted:
            print(f"     {eid}  ->  {path}  recorded {recorded[:12]}  current {current[:12]}")
    for eid, path, detail in stats.get("divergent_items", []):
        print(f"     {eid}  ->  {path}  the copies of this file in this repository's worktrees disagree: {detail}")
    if stats["missing_verified"]:
        print(f"  {'FAIL' if DRY else 'repaired'}: {stats['missing_verified']} reference(s) point at a "
              "git-TRACKED file that is missing from this checkout while still marked VERIFIED"
              + (" (a VERIFIED reference must not point at a missing tracked file)" if DRY
                 else " (they are now UNVERIFIED with a note)"))
        for eid, path in stats["missing_verified_items"]:
            print(f"     {eid}  ->  {path}")
    if DRY and stats["missing_verified"]:
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
