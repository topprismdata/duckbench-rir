#!/usr/bin/env python3
"""Audit the runtime source drift between the original E0 run and the r37 wheel chain.

Three questions, each answered from bytes that live in this repository:

  Q1  WHICH runtime files actually differ between the two runs?  Each run's own
      kit_files.json records the sha256 of the runtime source it executed.  The
      comparison is over the files BOTH manifests record: a file that only one
      manifest lists was added later and is not a drift of a shared file.

  Q2  IS THE DRIFT BEHAVIOURAL on the path these runs took?  The E0 runtime bytes
      are recoverable from git history (the sibling clone is a worktree of the same
      repository), so each differing file is diffed directly, hunk by hunk.

  Q3  DOES THE REBUILT E0 REPRODUCE THE ORIGINAL E0's TRAINING CURVE?  The rebuild
      runs the same recipe (same config, same seed, same init) under the campaign
      clone's code; if the two ts_eval curves agree step for step, the code
      difference did not change the trajectory.

The rebuild was still running when the ts-curve snapshot was taken, so Q3 reports
the state AT SNAPSHOT TIME (a growing prefix of the rebuild's curve).

Usage: python3 evidence/runtime_drift_audit.py [--out JSON]
"""
import argparse
import difflib
import hashlib
import json
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
REPO = "/Users/guohongbin/1-Projects/duckbench-rir-e09-launch"

E0_MANIFEST = HERE / "kit-files" / "e0_original_run_kit_files.json"
CHAIN_MANIFEST = HERE / "kit-files" / "chain_run_kit_files.json"
REBUILD_MANIFEST = HERE / "kit-files" / "e0_rebuild_kit_files.json"
E0_TS = HERE / "ts-curve" / "e0_original_ts_eval.jsonl"
REBUILD_TS = HERE / "ts-curve" / "e0_rebuild_ts_eval.jsonl"

# The E0 runtime bytes are recoverable from git history: manifest sha256 prefix -> commit.
# The manifest keys are repo-relative paths ("duck_rl/env.py"); the git paths carry the
# "duck-rl/" prefix of the kit directory.
E0_RUNTIME_BLOBS = {
    "duck_rl/env.py": ("0530cd4e7bb1", "b802e37ffc", "duck-rl/duck_rl/env.py"),
    "lab/learn.py": ("553dbb097a52", "c7dffa9db6", "duck-rl/lab/learn.py"),
    "train.py": ("549b412db8f9", "df0bf80236", "duck-rl/train.py"),
}


def sha256_bytes(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def sha256_file(p: Path) -> str:
    return sha256_bytes(p.read_bytes())


def load_manifest(p: Path) -> dict:
    return json.loads(p.read_text())["files"]


def git_show(commit: str, path: str) -> bytes:
    return subprocess.run(["git", "-C", REPO, "show", f"{commit}:{path}"],
                          capture_output=True).stdout


def q1_differing_files() -> dict:
    e0, chain = load_manifest(E0_MANIFEST), load_manifest(CHAIN_MANIFEST)
    shared = sorted(set(e0) & set(chain))
    differing = [f for f in shared if e0[f]["sha256"] != chain[f]["sha256"]]
    return {
        "e0_manifest_keys": len(e0),
        "chain_manifest_keys": len(chain),
        "shared_files": len(shared),
        "content_differing": differing,
        "identical_shared": len(shared) - len(differing),
        "chain_only_keys": len(set(chain) - set(e0)),
        "e0_only_keys": len(set(e0) - set(chain)),
        "note": ("a file listed by only one manifest was added after E0 ran; that is not a "
                 "runtime drift of a shared file"),
    }


def q2_behaviour_of_the_drift() -> dict:
    out = {}
    for path, (prefix, commit, gitpath) in E0_RUNTIME_BLOBS.items():
        blob = git_show(commit, gitpath)
        digest = sha256_bytes(blob)
        head = git_show("HEAD", gitpath)
        text = "\n".join(difflib.unified_diff(
            blob.decode("utf-8", "replace").splitlines(),
            head.decode("utf-8", "replace").splitlines(),
            fromfile=f"e0-runtime:{path}", tofile=f"chain-runtime:{path}", lineterm="", n=1))
        out[path] = {
            "e0_runtime_sha256": digest,
            "e0_runtime_sha256_matches_manifest": digest.startswith(prefix),
            "e0_runtime_recovered_from_commit": commit,
            "git_path": gitpath,
            "changed_lines": sum(1 for l in text.splitlines()
                                 if l.startswith(("+", "-")) and not l.startswith(("+++", "---"))),
            "diff": text,
        }
    return out


def q3_curve_identity() -> dict:
    def rows(p: Path) -> dict:
        out = {}
        for line in p.read_text().splitlines():
            if line.strip():
                r = json.loads(line)
                out[int(r["steps"])] = r
        return out
    a, b = rows(E0_TS), rows(REBUILD_TS)
    common = sorted(set(a) & set(b))
    same, diff_rows = 0, []
    for s in common:
        x, y = a[s], b[s]
        eq = (x.get("result") == y.get("result") and x.get("finished") == y.get("finished")
              and x.get("mean") == y.get("mean") and x.get("worst") == y.get("worst"))
        same += bool(eq)
        if not eq:
            diff_rows.append({"steps": s, "e0": x.get("result"), "rebuild": y.get("result")})
    max_delta = max((abs((a[s].get("result") or 0.0) - (b[s].get("result") or 0.0))
                      for s in common), default=0.0)
    return {
        "e0_ts_rows": len(a),
        "rebuild_ts_rows": len(b),
        "common_steps": len(common),
        "identical_readings": same,
        "differing_readings": diff_rows,
        "max_abs_delta_result": max_delta,
        "verdict": ("the rebuild reproduces the original E0's training curve step for step"
                    if same == len(common) and not diff_rows else "curves diverge"),
        "note": "the rebuild was still running at snapshot time; this is the prefix it had reached",
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(HERE / "runtime_drift_audit.json"))
    args = ap.parse_args()
    out = {
        "q1_which_runtime_files_differ": q1_differing_files(),
        "q2_is_the_drift_behavioural": q2_behaviour_of_the_drift(),
        "q3_does_the_rebuild_reproduce_the_curve": q3_curve_identity(),
        "inputs": {
            "e0_manifest": {"path": str(E0_MANIFEST.relative_to(ROOT)), "sha256": sha256_file(E0_MANIFEST)},
            "chain_manifest": {"path": str(CHAIN_MANIFEST.relative_to(ROOT)), "sha256": sha256_file(CHAIN_MANIFEST)},
            "rebuild_manifest": {"path": str(REBUILD_MANIFEST.relative_to(ROOT)), "sha256": sha256_file(REBUILD_MANIFEST)},
            "e0_ts_curve": {"path": str(E0_TS.relative_to(ROOT)), "sha256": sha256_file(E0_TS)},
            "rebuild_ts_curve": {"path": str(REBUILD_TS.relative_to(ROOT)), "sha256": sha256_file(REBUILD_TS)},
        },
    }
    Path(args.out).write_text(json.dumps(out, indent=2) + "\n")
    q1, q3 = out["q1_which_runtime_files_differ"], out["q3_does_the_rebuild_reproduce_the_curve"]
    print(f"Q1 shared={q1['shared_files']} differing={q1['content_differing']} "
          f"identical={q1['identical_shared']} chain_only={q1['chain_only_keys']}")
    for path, d in out["q2_is_the_drift_behavioural"].items():
        print(f"Q2 {path}: e0-runtime sha {d['e0_runtime_sha256'][:12]} "
              f"recovered_from={d['e0_runtime_recovered_from_commit']} "
              f"matches_manifest={d['e0_runtime_sha256_matches_manifest']} "
              f"changed_lines={d['changed_lines']}")
    print(f"Q3 common_steps={q3['common_steps']} identical={q3['identical_readings']} "
          f"max|delta|={q3['max_abs_delta_result']} verdict={q3['verdict']}")
    print(f"wrote {args.out}")


if __name__ == "__main__":
    main()
