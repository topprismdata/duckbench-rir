#!/usr/bin/env python3
"""P0b (SPRINT-P15-CLOSE-1 REQUIRED): independent historical version-binding evidence.

Two classes of historical reference drift are bound (no bulk hash replacement):
  A. 20 K92-registered entities (21 stored hash fields incl. 1 EvidenceArtifact.data duplicate)
     referencing experiments/seesaw-rl-2026-12-19/RESULTS.md at sha256 964da850...
     The pre-append bytes are NOT in git history (commit 4d89bf0 already carries the
     post-append file). They are reconstructed by content-anchored truncation: the current
     file's prefix up to the start of the '## KB 登记（2026-12-20）' section minus its one
     leading newline. If sha256(prefix) != 964da850... the script refuses to write.
  B. 9 distinct entities (11 stored hash fields incl. 2 EvidenceArtifact.data duplicates)
     registered by K103/K104 at commit 6ac2a18 referencing K103/K104/sumo-RESULTS at their
     post-registration bytes; later commits (6087cd0, 8cf65e0, 94ccf6b) changed the docs.
     Each historical hash is bound to the git commit whose blob has that exact sha256.

Outputs:
  experiments/seesaw-rl-2026-12-19/RESULTS.pre-p15-append.sha964da850.md
  experiments/seesaw-rl-2026-12-19/K92-version-binding-2026-12-20.json
Self-verifying: every bound sha is recomputed from bytes (snapshot or git blob).
"""
import hashlib
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
KB = ROOT / "kb" / "data" / "knowledge.jsonl"
RES = "experiments/seesaw-rl-2026-12-19/RESULTS.md"
SNAP = "experiments/seesaw-rl-2026-12-19/RESULTS.pre-p15-append.sha964da850.md"
LEDGER = "experiments/seesaw-rl-2026-12-19/K92-version-binding-2026-12-20.json"
OLD_RESULTS_SHA = "964da8505350c904cac160cd81e621b8e07a2b4aeb24f85802a085e16480e0a7"
APPEND_ANCHOR = "## KB 登记（2026-12-20）"
GIT_DOCS = {
    "kb/K103-2026-12-20-sprint-p15-official-1.md": [
        ("6ac2a18", "e778f5f7f028cc3970537577492aa5fb73a47394f246bccf0a1a7c4f2a23a95c"),
        ("8cf65e0", "86fc888ae4f576e116708bc0e33354b58c75e942906eb978cc83a95880fe745d"),
        ("94ccf6b", "f43b47ecba0ee1e3835eb199c9426eb544988fa0c9b27cf17b61b6c3b37d7800"),
    ],
    "kb/K104-2026-12-20-sumo-r5-closeout.md": [
        ("6ac2a18", "f15194b099b0e812c4d072dde5cf717b8ffbd622247cefb33386a2f282d3e754"),
        ("8cf65e0", "bcb82f0dff3e2fa8a2af251b32bfbf89f9e1a2aa186847416017412b1d2920be"),
    ],
    "experiments/sumo-2026-12-20/RESULTS.md": [
        ("6ac2a18", "0074b454b3b7c34f3d53bff505e057f9776dfcd005643a9dc4dd71c2c145b80a"),
        ("6087cd0", "398aa5b0141a8e60dc57069879df6411ac773361cfa90b36b5d0ec55bb4834c3"),
        ("8cf65e0", "3858e36b7c9cf7b671f45fd3bfb3a2fbd2635c808ab6ebe73c796d0aac49b610"),
    ],
}


def sha_bytes(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def git_blob(commit: str, path: str):
    r = subprocess.run(["git", "-C", str(ROOT), "show", f"{commit}:{path}"],
                       capture_output=True)
    return r.stdout if r.returncode == 0 else None


def main():
    raw = (ROOT / RES).read_bytes()
    anchor = APPEND_ANCHOR.encode("utf-8")
    j = raw.find(anchor)
    if j < 0:
        sys.exit(f"anchor not found in {RES}")
    # content-anchored reconstruction: drop the section starting at the anchor AND its one
    # separating newline (the historical file ended with '\\n' after the p15-gate paragraph)
    hist = raw[:j - 1] if raw[j - 1:j] == b"\n" else None
    if hist is None or sha_bytes(hist) != OLD_RESULTS_SHA:
        sys.exit("reconstruction sha mismatch; refusing to bind")
    snap_abs = ROOT / SNAP
    snap_abs.write_bytes(hist)
    assert sha_bytes(snap_abs.read_bytes()) == OLD_RESULTS_SHA

    # ---- enumerate K92 occurrences in the CURRENT KB (old hash 964da850...) ----
    k92 = []
    for line in KB.open(encoding="utf-8"):
        if OLD_RESULTS_SHA[:12] not in line:
            continue
        d = json.loads(line)
        for k, r in enumerate(d.get("source_refs") or []):
            if isinstance(r, dict) and r.get("path") == RES and str(r.get("sha256", "")).startswith("964da850"):
                k92.append({"entity_id": d["id"], "field": f"source_refs[{k}]",
                            "path": RES, "recorded_sha256": r["sha256"],
                            "verification": r.get("verification"), "recorded_at": d.get("recorded_at")})
        dp = d.get("data") or {}
        if d.get("type") == "EvidenceArtifact" and dp.get("path") == RES and str(dp.get("sha256", "")).startswith("964da850"):
            k92.append({"entity_id": d["id"], "field": "data.sha256", "path": RES,
                        "recorded_sha256": dp.get("sha256"),
                        "verification": dp.get("verification"), "recorded_at": d.get("recorded_at")})
    snap_sha = sha_bytes(snap_abs.read_bytes())
    for x in k92:
        x["bound_to"] = {"kind": "reconstructed_historical_snapshot", "path": SNAP,
                         "sha256": snap_sha, "byte_length": len(hist),
                         "reconstruction": f"sha256(RESULTS.md[0:{j-1}]) == {OLD_RESULTS_SHA}; current file appends from byte {j-1} starting with '{APPEND_ANCHOR}'",
                         "current_bytes_sha256": sha_bytes(raw)}
    # ---- enumerate K103/K104 post-registration occurrences (old hashes at 6ac2a18) ----
    b_docs = []
    for path, chain in GIT_DOCS.items():
        olds = []
        for commit, sh in chain:
            blob = git_blob(commit, path)
            if blob is None or sha_bytes(blob) != sh:
                sys.exit(f"git blob mismatch {commit}:{path}")
            olds.append({"commit": commit, "sha256": sh, "byte_length": len(blob)})
        b_docs.append({"path": path, "versions": olds})
    # find the fields created at 6ac2a18 that still carry the first (old) hash of K103/K104/sumo-RESULTS
    first_sha = {p: chain[0][1] for p, chain in GIT_DOCS.items()}
    b_occ = []
    kb_head = subprocess.run(["git", "-C", str(ROOT), "show", "6ac2a18:kb/data/knowledge.jsonl"],
                             capture_output=True).stdout.decode()
    for line in kb_head.splitlines():
        if "6ac2a18" not in line and not any(s[:10] in line for s in first_sha.values()):
            continue
        try:
            d = json.loads(line)
        except Exception:
            continue
        for k, r in enumerate(d.get("source_refs") or []):
            if isinstance(r, dict) and r.get("path") in first_sha and str(r.get("sha256", "")) == first_sha[r["path"]]:
                b_occ.append({"entity_id": d["id"], "field": f"source_refs[{k}]", "path": r["path"],
                              "recorded_sha256": r["sha256"], "recorded_at": d.get("recorded_at"),
                              "bound_to": {"kind": "git_commit", "commit": "6ac2a18", "path": r["path"], "sha256": r["sha256"]},
                              "note": "old hash retained as anchor of the original claim; fresh entities later re-anchored to current bytes"})
        dp = d.get("data") or {}
        if d.get("type") == "EvidenceArtifact" and dp.get("path") in first_sha and str(dp.get("sha256", "")) == first_sha[dp["path"]]:
            b_occ.append({"entity_id": d["id"], "field": "data.sha256", "path": dp["path"],
                          "recorded_sha256": dp["sha256"], "recorded_at": d.get("recorded_at"),
                          "bound_to": {"kind": "git_commit", "commit": "6ac2a18", "path": dp["path"], "sha256": dp["sha256"]}})
    ledger = {
        "format": "p0b-version-binding/1",
        "recorded_for": "SPRINT-P15-CLOSE-1 REQUIRED (OPEN_INTEGRITY_DEBT); P0b of kb/PLAN.md",
        "policy": "no bulk hash replacement; each old recorded sha is bound to historical bytes (snapshot or git commit); current entities left untouched",
        "A_k92_historical_results_drift": {
            "path": RES,
            "recorded_sha256": OLD_RESULTS_SHA,
            "current_sha256": sha_bytes(raw),
            "snapshot": {"path": SNAP, "sha256": snap_sha, "byte_length": len(hist)},
            "reconstruction_proof": {
                "recipe": "take current RESULTS.md bytes [0:j-1] where j = byte offset of '## KB 登记（2026-12-20）' (j=%d); byte j-1 is the newline separating the p15-gate paragraph from the append" % j,
                "sha256_of_reconstructed_prefix": snap_sha,
                "matches_recorded": snap_sha == OLD_RESULTS_SHA,
                "git_history_note": "commit 4d89bf0 (first commit of RESULTS.md) already contains the 35385-byte post-p15 file (sha 8314bd3b...); the 964da850 bytes exist only as this reconstruction"
            },
            "occurrences_count": len(k92),
            "distinct_entities_count": len({x["entity_id"] for x in k92}),
            "count_definition": "occurrences = stored sha256 fields (source_refs entries + EvidenceArtifact.data.sha256); distinct_entities = unique entity ids",
            "occurrences": k92,
        },
        "B_k103_k104_post_registration_drift": {
            "documents": b_docs,
            "occurrences_count": len(b_occ),
            "distinct_entities_count": len({x["entity_id"] for x in b_occ}),
            "count_definition": "occurrences = stored sha256 fields; distinct_entities = unique entity ids (5 K103 + 1 K104 + 3 sumo-RESULTS = 9; 2 data.sha256 duplicates -> 11 stored fields)",
            "occurrences": b_occ,
        },
    }
    out = ROOT / LEDGER
    out.write_text(json.dumps(ledger, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print("snapshot", SNAP, snap_sha)
    print("A occurrences", ledger["A_k92_historical_results_drift"]["occurrences_count"],
          "entities", ledger["A_k92_historical_results_drift"]["distinct_entities_count"])
    print("B occurrences", ledger["B_k103_k104_post_registration_drift"]["occurrences_count"],
          "entities", ledger["B_k103_k104_post_registration_drift"]["distinct_entities_count"])
    print("ledger sha", sha_bytes(out.read_bytes()))


if __name__ == "__main__":
    main()
