#!/usr/bin/env python3
"""Tests for scripts/kb/refresh_refs.py -- the truth layer must never be healed silently.

Two defects are regression-tested here, each with a mutation that must be killed:

  * resolution must be worktree-aware: an artifact that lives in a gitignored directory of
    a sibling worktree is present, and a script that only looks at the current root would
    rewrite a healthy record into UNVERIFIED;
  * a file that changed after it was recorded must go UNVERIFIED with both digests named
    and the recorded digest kept -- a script that overwrites the recorded hash would
    silently re-anchor a claim to bytes nobody re-checked.

Every case builds a throwaway git repository (with a second worktree) and runs the real
script, so the tests exercise the CLI, not an import.
"""
import hashlib
import json
import pathlib
import shutil
import subprocess
import sys
import tempfile

SCRIPT = pathlib.Path(__file__).resolve().parent / "refresh_refs.py"
SOURCE = SCRIPT.read_text(encoding="utf-8")

MUTATION_HEAL = (
    '    if recorded and recorded != digest:\n'
    '        s["verification"] = "UNVERIFIED"\n',
    '    if recorded and recorded != digest:\n'
    '        s["verification"] = "VERIFIED"\n'
    '        s["sha256"] = digest\n',
)
MUTATION_SINGLE_ROOT = ("    for base in worktree_roots():", "    for base in [ROOT]:")


def sha256_bytes(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def git(repo: pathlib.Path, *args: str) -> None:
    subprocess.run(["git", "-C", str(repo), *args], check=True,
                   capture_output=True, text=True)


def build_repo(tmp: pathlib.Path, name: str = "repo") -> pathlib.Path:
    """a throwaway git repo holding the script at scripts/kb/ and an empty kb/data"""
    root = tmp / name
    (root / "scripts/kb").mkdir(parents=True)
    (root / "kb/data").mkdir(parents=True)
    (root / "scripts/kb/refresh_refs.py").write_text(SOURCE, encoding="utf-8")
    subprocess.run(["git", "init", "-q", str(root)], check=True)
    git(root, "add", "-A")
    git(root, "-c", "user.email=t@t", "-c", "user.name=t", "commit", "-q", "-m", "init")
    return root


def write_rows(repo: pathlib.Path, rows: list[dict]) -> None:
    (repo / "kb/data/knowledge.jsonl").write_text(
        "\n".join(json.dumps(r, ensure_ascii=False) for r in rows) + "\n", encoding="utf-8")


def run_script(repo: pathlib.Path, source: str = SOURCE) -> tuple[list[dict], str]:
    (repo / "scripts/kb/refresh_refs.py").write_text(source, encoding="utf-8")
    r = subprocess.run([sys.executable, str(repo / "scripts/kb/refresh_refs.py")],
                       cwd=repo, capture_output=True, text=True)
    assert r.returncode == 0, f"script failed: {r.stdout}\n{r.stderr}"
    rows = [json.loads(l) for l in
            (repo / "kb/data/knowledge.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
    return rows, r.stdout


def ref_of(row: dict) -> dict:
    return row["source_refs"][0]


def case_sibling_worktree(tmp: pathlib.Path) -> bool:
    """the artifact exists only in a sibling worktree -> VERIFIED, hash recorded"""
    repo = build_repo(tmp)
    other = tmp / "other"
    git(repo, "worktree", "add", "-q", "-b", "other", str(other))
    payload = b'{"policy": 1}\n'
    target = other / "duck-rl/submissions/r35_x/policy.mlp.json"
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(payload)
    write_rows(repo, [{"id": "OBS:x", "type": "Observation", "source_refs": [
        {"kind": "REPOSITORY_FILE", "path": "duck-rl/submissions/r35_x/policy.mlp.json",
         "verification": "UNVERIFIED"}]}])
    rows, _ = run_script(repo)
    s = ref_of(rows[0])
    return (s["verification"] == "VERIFIED" and s["sha256"] == sha256_bytes(payload))


def case_drift_not_healed(tmp: pathlib.Path) -> bool:
    """the file changed after it was recorded -> UNVERIFIED, recorded digest kept"""
    repo = build_repo(tmp)
    target = repo / "duck-rl/duck_rl/env.py"
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(b"# current content\n")
    stale = sha256_bytes(b"# older content\n")
    write_rows(repo, [{"id": "OBS:STRUCT-AUDIT", "type": "Observation", "source_refs": [
        {"kind": "REPOSITORY_FILE", "path": "duck-rl/duck_rl/env.py",
         "sha256": stale, "verification": "VERIFIED"}]}])
    rows, out = run_script(repo)
    s = ref_of(rows[0])
    current = sha256_bytes(b"# current content\n")
    return (s["verification"] == "UNVERIFIED"
            and s["sha256"] == stale                      # the anchor is kept
            and stale[:12] in (s.get("note") or "")        # both digests are named
            and current[:12] in (s.get("note") or "")
            and "drifted: 1" in out)


def case_missing_keeps_hand_written_note(tmp: pathlib.Path) -> bool:
    """a missing file -> UNVERIFIED, and a hand-written note is preserved"""
    repo = build_repo(tmp)
    write_rows(repo, [{"id": "OBS:y", "type": "Observation", "source_refs": [
        {"kind": "REPOSITORY_FILE", "path": "duck-rl/submissions/nope/policy.mlp.json",
         "sha256": sha256_bytes(b"x"), "verification": "VERIFIED",
         "note": "hand-written provenance: from the r31 chain"}]}])
    rows, _ = run_script(repo)
    s = ref_of(rows[0])
    note = s.get("note") or ""
    return (s["verification"] == "UNVERIFIED"
            and "hand-written provenance: from the r31 chain" in note
            and "not present" in note)


def case_present_without_hash(tmp: pathlib.Path) -> bool:
    """a present file with no recorded hash -> VERIFIED with the hash written"""
    repo = build_repo(tmp)
    target = repo / "duck-rl/kb/K56.md"
    target.parent.mkdir(parents=True, exist_ok=True)
    payload = b"# K56\n"
    target.write_bytes(payload)
    write_rows(repo, [{"id": "OBS:z", "type": "Observation", "source_refs": [
        {"kind": "REPOSITORY_FILE", "path": "duck-rl/kb/K56.md", "verification": "UNVERIFIED"}]}])
    rows, _ = run_script(repo)
    s = ref_of(rows[0])
    return s["verification"] == "VERIFIED" and s["sha256"] == sha256_bytes(payload)


def case_idempotent(tmp: pathlib.Path) -> bool:
    """running the refresh twice changes nothing the second time"""
    repo = build_repo(tmp)
    target = repo / "duck-rl/kb/K56.md"
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(b"# K56\n")
    write_rows(repo, [{"id": "OBS:z", "type": "Observation", "source_refs": [
        {"kind": "REPOSITORY_FILE", "path": "duck-rl/kb/K56.md", "verification": "UNVERIFIED"}]}])
    run_script(repo)
    first = (repo / "kb/data/knowledge.jsonl").read_bytes()
    run_script(repo)
    second = (repo / "kb/data/knowledge.jsonl").read_bytes()
    return first == second


def case_mutation_heal_is_killed(tmp: pathlib.Path) -> bool:
    """reverting the drift fix (overwrite the recorded hash) must change the outcome"""
    assert MUTATION_HEAL[0] in SOURCE, "mutation anchor A missing from the script"
    repo = build_repo(tmp)
    target = repo / "duck-rl/duck_rl/env.py"
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(b"# current content\n")
    stale = sha256_bytes(b"# older content\n")
    write_rows(repo, [{"id": "OBS:STRUCT-AUDIT", "type": "Observation", "source_refs": [
        {"kind": "REPOSITORY_FILE", "path": "duck-rl/duck_rl/env.py",
         "sha256": stale, "verification": "VERIFIED"}]}])
    rows, _ = run_script(repo, SOURCE.replace(*MUTATION_HEAL))
    s = ref_of(rows[0])
    # the mutated script heals the record -> the correct behaviour is gone
    return s["verification"] == "VERIFIED" and s["sha256"] != stale


def case_mutation_single_root_is_killed(tmp: pathlib.Path) -> bool:
    """reverting the worktree-aware resolution must change the outcome"""
    assert MUTATION_SINGLE_ROOT[0] in SOURCE, "mutation anchor B missing from the script"
    repo = build_repo(tmp)
    other = tmp / "other"
    git(repo, "worktree", "add", "-q", "-b", "other", str(other))
    payload = b'{"policy": 1}\n'
    target = other / "duck-rl/submissions/r35_x/policy.mlp.json"
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(payload)
    write_rows(repo, [{"id": "OBS:x", "type": "Observation", "source_refs": [
        {"kind": "REPOSITORY_FILE", "path": "duck-rl/submissions/r35_x/policy.mlp.json",
         "verification": "UNVERIFIED"}]}])
    rows, _ = run_script(repo, SOURCE.replace(*MUTATION_SINGLE_ROOT))
    s = ref_of(rows[0])
    # the mutated script cannot see the sibling worktree -> the record stays UNVERIFIED
    return s["verification"] == "UNVERIFIED"


def case_current_checkout_wins(tmp: pathlib.Path) -> bool:
    """the same path differs between two branches: this checkout's copy is the truth"""
    repo = build_repo(tmp)
    other = tmp / "other"
    git(repo, "worktree", "add", "-q", "-b", "other", str(other))
    mine = repo / "duck-rl/duck_rl/env.py"
    mine.parent.mkdir(parents=True, exist_ok=True)
    mine.write_bytes(b"# on this branch\n")
    theirs = other / "duck-rl/duck_rl/env.py"
    theirs.parent.mkdir(parents=True, exist_ok=True)
    theirs.write_bytes(b"# on the other branch\n")
    write_rows(repo, [{"id": "OBS:STRUCT-AUDIT", "type": "Observation", "source_refs": [
        {"kind": "REPOSITORY_FILE", "path": "duck-rl/duck_rl/env.py",
         "sha256": sha256_bytes(b"# on this branch\n"), "verification": "UNVERIFIED"}]}])
    rows, out = run_script(repo)
    s = ref_of(rows[0])
    return (s["verification"] == "VERIFIED"
            and s["sha256"] == sha256_bytes(b"# on this branch\n")
            and "divergent: 0" in out)


def case_existing_artifact_note_is_not_churned(tmp: pathlib.Path) -> bool:
    """an EvidenceArtifact that already carries the artifact-wording note is untouched

    The two reference kinds carry different wordings ("this reference ..." vs "this
    artifact reference ..."). A tool that only knows one of them appends a second,
    near-duplicate sentence to every artifact note -- a silent rewrite of twelve records
    that were already correct.
    """
    repo = build_repo(tmp)
    note = ("the file is not present at this path in the repo; "
            "this artifact reference is unchecked, not verified")
    write_rows(repo, [{"id": "ART:x", "type": "EvidenceArtifact", "data": {
        "path": ".work/gate_x.json", "verification": "UNVERIFIED",
        "verification_note": note}}])
    rows, out = run_script(repo)
    d = rows[0]["data"]
    return (d["verification_note"] == note
            and "notes rewritten: 0" in out)


def case_drift_beats_divergence(tmp: pathlib.Path) -> bool:
    """the same path differs in this checkout and in a sibling worktree -> drift, not divergence

    A tracked file that differs between two branches is not a corrupted artifact: the copy in
    this checkout is the truth, and a record that matches neither is simply drifted.
    """
    repo = build_repo(tmp)
    other = tmp / "other"
    git(repo, "worktree", "add", "-q", "-b", "other", str(other))
    mine = repo / "duck-rl/duck_rl/env.py"
    mine.parent.mkdir(parents=True, exist_ok=True)
    mine.write_bytes(b"# on this branch\n")
    theirs = other / "duck-rl/duck_rl/env.py"
    theirs.parent.mkdir(parents=True, exist_ok=True)
    theirs.write_bytes(b"# on the other branch\n")
    stale = sha256_bytes(b"# a third version\n")
    write_rows(repo, [{"id": "OBS:STRUCT-AUDIT", "type": "Observation", "source_refs": [
        {"kind": "REPOSITORY_FILE", "path": "duck-rl/duck_rl/env.py",
         "sha256": stale, "verification": "VERIFIED"}]}])
    rows, out = run_script(repo)
    s = ref_of(rows[0])
    return (s["verification"] == "UNVERIFIED"
            and s["sha256"] == stale                       # the anchor is kept
            and "drifted: 1" in out and "divergent: 0" in out)


def case_tracked_paths_lists_only_git_tracked_files(tmp: pathlib.Path) -> bool:
    """the tracked-file set is what git tracks: a gitignored artifact is not in it"""
    import importlib.util
    repo = build_repo(tmp)
    tracked = repo / "duck-rl/kb/K56.md"
    tracked.parent.mkdir(parents=True, exist_ok=True)
    tracked.write_bytes(b"# K56\n")
    git(repo, "add", "-A")
    git(repo, "-c", "user.email=t@t", "-c", "user.name=t", "commit", "-q", "-m", "add K56")
    untracked = repo / "duck-rl/submissions/r35_x/policy.mlp.json"
    untracked.parent.mkdir(parents=True, exist_ok=True)
    untracked.write_bytes(b'{"policy": 1}\n')
    spec = importlib.util.spec_from_file_location("refresh_refs_under_test",
                                                  repo / "scripts/kb/refresh_refs.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    paths = mod.tracked_paths()
    return ("duck-rl/kb/K56.md" in paths
            and "duck-rl/submissions/r35_x/policy.mlp.json" not in paths)


CASES = [
    ("a file in a sibling worktree is found", case_sibling_worktree),
    ("the current checkout's copy wins over a differing sibling copy", case_current_checkout_wins),
    ("a cross-branch difference is a drift, not a divergence", case_drift_beats_divergence),
    ("a file that changed after it was recorded is not silently healed", case_drift_not_healed),
    ("a missing file is marked unverified and a hand-written note is kept",
     case_missing_keeps_hand_written_note),
    ("an existing artifact-wording note is not churned", case_existing_artifact_note_is_not_churned),
    ("a present file without a recorded hash gets one", case_present_without_hash),
    ("the refresh is idempotent", case_idempotent),
    ("the tracked-file set holds only what git tracks", case_tracked_paths_lists_only_git_tracked_files),
    ("mutation: silently healing the drift is killed", case_mutation_heal_is_killed),
    ("mutation: resolving only the current root is killed", case_mutation_single_root_is_killed),
]


def main() -> int:
    failed = []
    for name, fn in CASES:
        with tempfile.TemporaryDirectory() as tmp:
            try:
                ok = bool(fn(pathlib.Path(tmp)))
            except Exception as exc:                       # noqa: BLE001 - report, do not hide
                ok = False
                name = f"{name} [raised {exc!r}]"
        print(("  ok   " if ok else "  FAIL ") + name)
        if not ok:
            failed.append(name)
    print(f"{len(CASES) - len(failed)}/{len(CASES)} passed")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
