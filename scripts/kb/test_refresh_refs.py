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
MUTATION_GATE = (
    '    if DRY and stats["missing_verified"]:\n        return 1\n',
    '    if False:\n        return 1\n',
)
MUTATION_NO_TRACKED_EXEMPT = (
    'if s.get("verification") == "VERIFIED" and path in tracked_paths():',
    'if s.get("verification") == "VERIFIED":',
)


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


def run_raw(repo: pathlib.Path, source: str = SOURCE, dry: bool = False) -> subprocess.CompletedProcess:
    """run the script in the throwaway repo and hand back the raw result (exit code included)"""
    (repo / "scripts/kb/refresh_refs.py").write_text(source, encoding="utf-8")
    args = [sys.executable, str(repo / "scripts/kb/refresh_refs.py")]
    if dry:
        args.append("--dry")
    return subprocess.run(args, cwd=repo, capture_output=True, text=True)


def run_script(repo: pathlib.Path, source: str = SOURCE) -> tuple[list[dict], str]:
    r = run_raw(repo, source=source)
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


def case_verified_reference_to_a_missing_file_fails_the_audit(tmp: pathlib.Path) -> bool:
    """a VERIFIED reference to a missing git-TRACKED file must fail the audit

    A tracked file is in every clone, so its absence is a defect of the checkout: the
    record still says "I checked this file". The dry run exits non-zero while that is
    violated; a write run downgrades the record to UNVERIFIED with a note.
    """
    repo = build_repo(tmp)
    tracked = repo / "duck-rl/duck_rl/env.py"
    tracked.parent.mkdir(parents=True, exist_ok=True)
    tracked.write_bytes(b"# tracked content\n")
    git(repo, "add", "-A")
    git(repo, "-c", "user.email=t@t", "-c", "user.name=t", "commit", "-q", "-m", "add env.py")
    tracked.unlink()                      # deleted from the worktree, still in the index
    write_rows(repo, [{"id": "OBS:x", "type": "Observation", "source_refs": [
        {"kind": "REPOSITORY_FILE", "path": "duck-rl/duck_rl/env.py", "verification": "VERIFIED"}]}])
    dry = run_raw(repo, dry=True)
    ok_dry = dry.returncode != 0 and "VERIFIED" in dry.stdout
    write = run_raw(repo)
    rows = [json.loads(l) for l in
            (repo / "kb/data/knowledge.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
    s = rows[0]["source_refs"][0]
    ok_write = (write.returncode == 0
                and s["verification"] == "UNVERIFIED"
                and "not present" in (s.get("note") or ""))
    return ok_dry and ok_write


def case_verified_reference_to_an_untracked_artifact_does_not_fail_the_audit(
        tmp: pathlib.Path) -> bool:
    """a VERIFIED reference to a gitignored artifact absent from the checkout must NOT fail

    This is the fresh-clone case the SOP recipe addresses: the 29 artifacts under
    duck-rl/submissions/ and duck-rl/home/ are in the maintainer's gitignored store, not
    in a clone. Their absence is a property of the checkout, not a defect -- the reader
    checks them against the recorded sha256. Gating on them would make the documented
    recipe exit non-zero for every reader.
    """
    repo = build_repo(tmp)
    write_rows(repo, [{"id": "OBS:x", "type": "Observation", "source_refs": [
        {"kind": "REPOSITORY_FILE", "path": "duck-rl/submissions/r35_x/policy.mlp.json",
         "sha256": sha256_bytes(b'{"policy": 1}\n'), "verification": "VERIFIED"}]}])
    dry = run_raw(repo, dry=True)
    rows = [json.loads(l) for l in
            (repo / "kb/data/knowledge.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
    s = rows[0]["source_refs"][0]
    return (dry.returncode == 0
            and "missing: 1" in dry.stdout       # it is still reported
            and s["verification"] == "VERIFIED"  # and the recorded digest is kept
            and s["sha256"] == sha256_bytes(b'{"policy": 1}\n'))


def case_mutation_no_tracked_exempt_is_killed(tmp: pathlib.Path) -> bool:
    """removing the tracked-file exemption (untracked artifacts gate the audit too) must change it"""
    assert MUTATION_NO_TRACKED_EXEMPT[0] in SOURCE, "mutation anchor D missing from the script"
    repo = build_repo(tmp)
    write_rows(repo, [{"id": "OBS:x", "type": "Observation", "source_refs": [
        {"kind": "REPOSITORY_FILE", "path": "duck-rl/submissions/r35_x/policy.mlp.json",
         "sha256": sha256_bytes(b'{"policy": 1}\n'), "verification": "VERIFIED"}]}])
    r = run_raw(repo, source=SOURCE.replace(*MUTATION_NO_TRACKED_EXEMPT), dry=True)
    # the mutated script gates the gitignored artifact too -> the fresh-clone recipe breaks
    return r.returncode != 0


def case_mutation_gate_is_killed(tmp: pathlib.Path) -> bool:
    """removing the gate (a VERIFIED reference to a missing file no longer fails) must change it"""
    assert MUTATION_GATE[0] in SOURCE, "mutation anchor C missing from the script"
    repo = build_repo(tmp)
    write_rows(repo, [{"id": "OBS:x", "type": "Observation", "source_refs": [
        {"kind": "REPOSITORY_FILE", "path": "duck-rl/gone.json", "verification": "VERIFIED"}]}])
    r = run_raw(repo, source=SOURCE.replace(*MUTATION_GATE), dry=True)
    # the mutated script no longer fails the audit -> the correct behaviour is gone
    return r.returncode == 0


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
    ("a VERIFIED reference to a missing tracked file fails the audit",
     case_verified_reference_to_a_missing_file_fails_the_audit),
    ("a VERIFIED reference to an untracked artifact does not fail the audit",
     case_verified_reference_to_an_untracked_artifact_does_not_fail_the_audit),
    ("mutation: removing the missing-file gate is killed", case_mutation_gate_is_killed),
    ("mutation: dropping the tracked-file exemption is killed",
     case_mutation_no_tracked_exempt_is_killed),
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
