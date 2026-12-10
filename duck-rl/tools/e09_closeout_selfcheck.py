#!/usr/bin/env python3
"""Self-check the P7 closeout records against the repository.

The closeout is an authoritative record: a reader is expected to act on it. So every claim it
makes must be a decidable assertion, and the assertion must be checked against the repository
state - not against the writer's memory.

This script is that check. It verifies:

  1. the evidence package manifest, bidirectionally (every registered file matches; every file
     on disk is registered);
  2. the closeout document's claim table, row by row, against `closeout.json` (and it fails if a
     required claim id disappeared);
  3. the sha256 quotes in the closeout document's evidence table against the real files;
  4. that the closeout document and the KB entry quote the machine-derived fact strings;
  5. that neither document cites the known-unarchived telemetry (the fall geometry / upright
     counts) as a measurement;
  6. the KG records of this campaign: every source_ref path exists with the recorded sha256,
     and every id the closeout names exists in the ledger;
  7. the KB index counts against the ledger (the count in `kb/README.md` must be the real one);
  8. the three change groups of the closeout: the new files exist, and the untouched files are
     byte-identical to `HEAD`.

Exit 0 = every check passed. Usage: python tools/e09_closeout_selfcheck.py
"""
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
DUCK = HERE.parent
ROOT = DUCK.parent
PKG_REL = "duck-rl/kb/evidence/e09-launch-timing-2026-12-10"
PKG = ROOT / PKG_REL
DOC_REL = "duck-rl/docs/E09-launch-timing-closeout-v1-2026-12-10.md"
K56_REL = "duck-rl/kb/K56-sprint-e09-launch-timing-screen-no-signal-2026-12-10.md"
README_REL = "kb/README.md"

REQUIRED_CLAIMS = {
    "terminal_verdict", "reason_code", "qualifying_schedules", "schedules",
    "schedules_where_every_seed_fell", "schedules_where_some_seed_finished", "schedule_seeds",
    "schedule_seeds_with_a_fall", "fall_latency_min_s", "fall_latency_max_s",
    "intervention_efficacy_every_seed", "episodes_screen", "episodes_cap", "episodes_confirm",
    "new_training_steps", "confirm_pool_consumed", "freeze_record_written", "weight_submitted",
    "baseline_exact_matches", "baseline_all_exact", "reproof_byte_identical",
    "rescore_episodes_consumed", "stage_reached",
}

# The telemetry that was visible in the run console but never archived. Neither record may cite
# it as a measurement.
FORBIDDEN_FACTS = ("up32", "upright", "0.03", "0.48")

# Files the closeout declares untouched: their bytes must still equal HEAD's.
UNTOUCHED = [
    "duck-rl/docs/specs/2026-12-10-e09-sprint-launch-design.md",
    "duck-rl/docs/plans/2026-12-10-e09-sprint-launch.md",
    "duck-rl/docs/E09-launch-timing-gpt-review-verdict-v1-2026-12-10.md",
    "duck-rl/docs/E09-launch-timing-gpt-review-packet-v1-2026-12-10.md",
    "duck-rl/docs/E09-launch-dynamics-stable-operating-point-v1-2026-12-10.md",
    "duck-rl/kb/K49-steps-fall07-retrain-won-and-open-weights-submission.md",
    "duck-rl/kb/K50-steps-course-geometry-climb-profile-head-pitch-coupling.md",
    "duck-rl/kb/K51-steps-official-metric-mismatch-hidden-seeds-b0r1-overfit.md",
    "duck-rl/kb/K52-steps-trajectory-analysis-b0r1-generalization-regression-e1-gate.md",
    "duck-rl/kb/K53-steps-generalization-gate-v2-frozen-stratification.md",
    "duck-rl/kb/K54-steps-triple-submission-chain-topk-variance-and-antistall-dose.md",
    "duck-rl/kb/K55-sprint-e09-launch-dynamics-pivot-start-zone-bottleneck.md",
]

NEW_FILES = [
    "duck-rl/tools/e09_rescore_evidence.py",
    "duck-rl/tools/test_e09_rescore_evidence.py",
    "duck-rl/tools/e09_baseline_reconciliation.py",
    "duck-rl/tools/e09_closeout_pack.py",
    "duck-rl/tools/e09_closeout_selfcheck.py",
    "duck-rl/tools/test_e09_closeout_selfcheck.py",
    DOC_REL,
    K56_REL,
]


def _sha256(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def _dotted(doc, path):
    cur = doc
    for part in path.split("."):
        if cur is None:
            return None
        cur = cur.get(part) if isinstance(cur, dict) else None
    return cur


def _same_value(claimed, actual):
    if isinstance(actual, bool):
        return claimed == ("True" if actual else "False")
    if isinstance(actual, float):
        try:
            return abs(float(claimed) - actual) < 1e-9
        except ValueError:
            return False
    if isinstance(actual, int):
        return claimed == str(actual)
    return claimed == str(actual)


def _parse_claim_table(doc_text):
    rows = {}
    for line in doc_text.splitlines():
        m = re.match(r"^\|\s*([A-Za-z0-9_]+)\s*\|\s*(.+?)\s*\|\s*closeout\.json:([A-Za-z0-9_.]+)\s*\|$",
                     line)
        if m:
            rows[m.group(1)] = (m.group(2), m.group(3))
    return rows


def _parse_evidence_hashes(doc_text):
    out = {}
    for line in doc_text.splitlines():
        m = re.match(r"^\|\s*`([^`]+)`\s*\|\s*`([0-9a-f]{8})…([0-9a-f]{4,8})`\s*\|", line)
        if m:
            out[m.group(1)] = (m.group(2), m.group(3))
    return out


def _kg_records():
    ents = {}
    for name in ("domain", "assets", "experiments", "evaluations", "knowledge", "learning"):
        p = ROOT / "kb" / "data" / f"{name}.jsonl"
        for line in p.read_text(encoding="utf-8").splitlines():
            if line.strip():
                e = json.loads(line)
                ents[e["id"]] = e
    rels = []
    for line in (ROOT / "kb" / "data" / "relations.jsonl").read_text(encoding="utf-8").splitlines():
        if line.strip():
            rels.append(json.loads(line))
    return ents, rels


def _git(*args):
    return subprocess.run(["git", "-C", str(ROOT), *args], capture_output=True, text=True).stdout


def main(doc_text=None):
    checks = []

    def check(name, ok, detail=""):
        checks.append((name, bool(ok), detail))

    closeout = json.loads((PKG / "closeout.json").read_text(encoding="utf-8"))
    if doc_text is None:
        doc_text = (ROOT / DOC_REL).read_text(encoding="utf-8")
    k56_text = (ROOT / K56_REL).read_text(encoding="utf-8")

    # 1. the package manifest, bidirectionally
    manifest = {}
    for line in (PKG / "MANIFEST.sha256").read_text(encoding="utf-8").splitlines():
        if line.strip():
            digest, path = line.split(None, 1)
            manifest[path.strip()] = digest
    check("manifest lists MANIFEST.sha256", "MANIFEST.sha256" not in manifest)
    on_disk = sorted(str(p.relative_to(PKG)) for p in PKG.rglob("*")
                     if p.is_file() and p.name != "MANIFEST.sha256")
    check("every file on disk is registered", sorted(manifest) == on_disk,
          f"disk={len(on_disk)} manifest={len(manifest)}")
    bad = [p for p, d in manifest.items() if not (PKG / p).exists() or _sha256(PKG / p) != d]
    check("every registered file matches its digest", not bad, str(bad))

    # 2. the document's claim table against closeout.json
    rows = _parse_claim_table(doc_text)
    missing = REQUIRED_CLAIMS - set(rows)
    check("every required claim id is in the table", not missing, str(sorted(missing)))
    wrong = []
    for cid, (claimed, path) in rows.items():
        actual = _dotted(closeout, path)
        if actual is None or not _same_value(claimed, actual):
            wrong.append((cid, claimed, path, actual))
    check("every claim matches closeout.json", not wrong, str(wrong))

    # 3. the sha256 quotes in the evidence table
    hashes = _parse_evidence_hashes(doc_text)
    bad_hash = []
    for name, (prefix, suffix) in hashes.items():
        p = PKG / name
        if not p.exists():
            bad_hash.append((name, "missing"))
            continue
        digest = _sha256(p)
        if not (digest.startswith(prefix) and digest.endswith(suffix)):
            bad_hash.append((name, digest))
    check("every quoted sha256 matches the file", not bad_hash, str(bad_hash))
    check("the evidence table is not empty", len(hashes) >= 6, str(len(hashes)))

    # 4. the fact strings both records must quote
    facts = [
        f"{closeout['mechanism_facts']['schedules_where_every_seed_fell']} / "
        f"{closeout['mechanism_facts']['schedules']}",
        f"{closeout['mechanism_facts']['schedule_seeds_with_a_fall']} / "
        f"{closeout['mechanism_facts']['schedule_seeds']}",
        f"{closeout['mechanism_facts']['fall_latency_s']['min']}",
        f"{closeout['mechanism_facts']['fall_latency_s']['max']}",
        f"{closeout['baseline_reconciliation']['exact_matches']} / "
        f"{closeout['baseline_reconciliation']['seeds_compared']}",
        f"{closeout['episodes_used']['screen']} / {closeout['episodes_used']['cap']}",
        f"{closeout['terminal_verdict']}",
    ]
    def norm(s):
        return re.sub(r"\s+", "", s.replace("−", "-").replace("–", "-").replace("*", ""))

    for fact in facts:
        check(f"the closeout document quotes {fact!r}", norm(fact) in norm(doc_text))
        check(f"K56 quotes {fact!r}", norm(fact) in norm(k56_text))
    pre = closeout["total_gate_before_vs_after"]
    pre_means = [r["pre_penalty_total_mean_ms"] for r in pre]
    for label, value in (("the lowest pre-penalty total gate", min(pre_means)),
                         ("the highest pre-penalty total gate", max(pre_means)),
                         ("the post-penalty total gate", pre[0]["post_penalty_total_mean_ms"])):
        check(f"the document quotes {label}", norm(f"{value}") in norm(doc_text))

    # 5. neither record may cite the unarchived telemetry as a measurement
    for token in FORBIDDEN_FACTS:
        check(f"the closeout document does not cite {token!r}", token not in doc_text)
        check(f"K56 does not cite {token!r}", token not in k56_text)

    # 6. the KG records of this campaign
    ents, rels = _kg_records()
    e09 = {i: e for i, e in ents.items() if ":e09:" in i}
    check("the campaign KG records exist", len(e09) >= 18, str(len(e09)))
    ref_bad = []
    for eid, e in e09.items():
        for s in e.get("source_refs") or []:
            if s.get("kind") != "REPOSITORY_FILE":
                continue
            p = ROOT / s["path"]
            if not p.exists() or _sha256(p) != s.get("sha256") or s.get("verification") != "VERIFIED":
                ref_bad.append((eid, s.get("path")))
        d = e.get("data") or {}
        if e.get("type") == "EvidenceArtifact" and d.get("path"):
            p = ROOT / d["path"]
            if not p.exists() or _sha256(p) != d.get("sha256") or d.get("verification") != "VERIFIED":
                ref_bad.append((eid, d.get("path")))
    check("every campaign source_ref resolves with the recorded digest", not ref_bad, str(ref_bad))
    named = []
    for group in closeout["kg_ids"].values():
        named += group if isinstance(group, list) else [group]
    check("every id the closeout names exists in the ledger",
          all(n in ents for n in named), str([n for n in named if n not in ents]))
    ids_in_relations = {r["from"] for r in rels} | {r["to"] for r in rels}
    check("every campaign record is wired into the ledger",
          all(i in ids_in_relations for i in e09), str([i for i in e09 if i not in ids_in_relations]))

    # 7. the KB index counts against the ledger
    readme = (ROOT / README_REL).read_text(encoding="utf-8")
    m = re.search(r"(\d+) 实体 / (\d+) 关系；", readme)
    n_ent = len(ents)
    n_rel = len(rels)
    check("the KB index states the real entity count",
          m is not None and int(m.group(1)) == n_ent, f"readme={m.group(1) if m else None} real={n_ent}")
    check("the KB index states the real relation count",
          m is not None and int(m.group(2)) == n_rel, f"readme={m.group(2) if m else None} real={n_rel}")
    counts = {}
    for e in ents.values():
        counts[e["type"]] = counts.get(e["type"], 0) + 1
    for typ in ("Claim", "Observation", "EvaluationRun", "Hypothesis", "Exclusion",
                "Counterexample", "EvidenceArtifact", "Experiment", "Scope", "Decision",
                "EvaluationProtocol", "MetricResult"):
        check(f"the KB index states the real {typ} count",
              re.search(rf"{typ} {counts[typ]}\b", readme) is not None, str(counts[typ]))

    # 8. the three change groups
    for rel in NEW_FILES:
        check(f"new file exists: {rel}", (ROOT / rel).exists())
    dirty = set(_git("diff", "--name-only", "HEAD").split())
    touched = [rel for rel in UNTOUCHED if rel in dirty]
    check("the declared-untouched files are byte-identical to HEAD", not touched, str(touched))
    for rel in UNTOUCHED:
        check(f"untouched file present: {rel}", (ROOT / rel).exists())

    failed = [(n, d) for n, ok, d in checks if not ok]
    for name, ok, detail in checks:
        print(("  OK   " if ok else "  FAIL ") + name + (f"   [{detail}]" if detail and not ok else ""))
    print(f"\n{len(checks) - len(failed)}/{len(checks)} checks passed")
    if failed:
        print("FAILED: " + ", ".join(n for n, _ in failed))
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
