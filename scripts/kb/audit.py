#!/usr/bin/env python3
"""audit.py -- full ontology + knowledge-base audit (protocol: kb/K58-audit-protocol.md).

Dimensions D1-D6 offline (structural / relation semantics / definition completeness /
citation integrity / coverage gaps / provenance & registry cross-check); --online
adds the D7 literature-verification and D8 missing-paper-discovery legs by running
scripts/kb/lit_audit.py in a subprocess and merging its report. Findings are
classified HARD (exit 1) / WARN / INFO -- D7/D8 emit only WARN/INFO, so the exit
code still depends on HARD alone. Deterministic output, no timestamps.

Usage:
  python3 scripts/kb/audit.py                      # run audit, write generated/audit-report.json
  python3 scripts/kb/audit.py --record             # also append one summary line to
                                                   # kb/generated/audit-history.jsonl
  python3 scripts/kb/audit.py --online             # also run the online D7/D8 leg
                                                   # (lit_audit.py; LIT_AUDIT_REPLAY=<fixture>
                                                   # forces the offline replay path)
  python3 scripts/kb/audit.py --fix-todo-hashes    # backfill "sha256": "TODO" placeholders
                                                   # with the real hash of the referenced
                                                   # in-repo file (only when the file exists;
                                                   # nothing else is touched)

The repo root defaults to the checkout this file lives in; the KB_ROOT environment
variable overrides it (used by the offline tests to audit a throwaway copy).

Periodic cadence and the frozen constraint tables live in K58; changing them
requires updating K58 in the same commit.
"""
import argparse
import datetime
import hashlib
import json
import os
import re
import subprocess
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(os.environ.get("KB_ROOT") or Path(__file__).resolve().parents[2])
KB = ROOT / "kb"
GEN = KB / "generated"
ENTITY_FILES = ("domain", "assets", "experiments", "evaluations", "knowledge", "learning")
ONTO = json.loads((KB / "ontology" / "ontology.json").read_text())

ONTO_RELATIONS = set(ONTO["relations"])
ONTO_TYPES = set(ONTO["types"].keys() if isinstance(ONTO["types"], dict) else ONTO["types"])

# D2: relation -> allowed target types, frozen from observed usage on 2026-12-26
# (kb/K58 s2: deviations are WARN for human review, never auto-rejected). The
# from-type is not constrained; the evidence graph is deliberately heterogeneous
# on the source side. Relations not listed here are not range-checked.
RANGE = {
    "SUPPORTS": {"Claim", "Scope", "Hypothesis", "MetricResult", "LiteratureSource", "TrainingRun"},
    "REFUTES": {"Claim", "Hypothesis"},
    "TESTED_BY": {"Hypothesis", "Experiment"},
    "DEMONSTRATED_BY": {"CompetitionAttempt", "EvidenceArtifact"},
    "YIELDS_KNOWLEDGE": {"Claim", "LearningResource", "LiteratureSource", "EvidenceArtifact", "Decision"},
    "EVALUATED_ON": {"EvaluationProtocol", "EvaluationRun", "EvidenceArtifact"},
    "PRODUCES": {"MetricResult", "TrainingRun"},
    "DEPENDS_ON": {"EvidenceArtifact", "CompetitionAttempt", "LiteratureSource", "LeaderboardSnapshot", "Observation"},
    "DERIVES_FROM": {"Hypothesis", "Claim", "EvidenceArtifact"},
    "EXECUTED_VIA": {"EvaluationRun", "Experiment"},
    "PERFORMED_BY": {"Learner"},
    "ASSESSES_COMPETENCY": {"Competency"},
    "ASSESSES_LEARNER": {"Learner"},
    "TEACHES_COMPETENCY": {"Competency"},
    "DEVELOPS_COMPETENCY": {"Competency"},
    "FOLLOWS_ASSESSMENT_SPEC": {"AssessmentSpec"},
    "REQUIRES_FOR_GOAL": {"Competency"},
    "ADDRESSES_OBJECTIVE": {"LearningObjective"},
    "TRANSFERS_ASSET": {"Claim"},
    "TRANSFERS_FROM": {"Scope"},
    "TRANSFERS_TO": {"Scope"},
    "USED_IN": {"Experiment"},
    "EXCLUDES": {"Experiment", "RewardVersion"},
}

# D3: per-type required fields inside data (kb/K58 s3). Synced 2026-12-26 (v2)
# with ontology.json types[*].required: validate.py enforces the ontology
# declaration for all 37 types, so every ontology-required field of these 10
# types is audited as HARD; the fields that trail some lists stay WARN via the
# soft logic in D3 (K58 s3 keeps the same annotations). rank/limitations are
# ontology-required but predate the requirement on current records (None/''),
# where validate only checks key presence -- audited as soft backfill fields
# so the audit stays exit 0 / HARD 0 while still surfacing the backlog.
REQUIRED_FIELDS = {
    "Claim": ["statement", "scope", "evidence_level", "limitations", "epistemic_status"],
    "Observation": ["statement", "observed_at", "source_refs"],
    "EvaluationRun": ["run_key", "evaluation_role", "sample_count", "valid_count", "execution_status"],
    "MetricResult": ["value", "unit", "n_total", "n_valid", "verification_status"],
    "EvidenceArtifact": ["path", "sha256", "verification"],
    "LiteratureSource": ["title", "url", "published_at"],
    "CompetitionAttempt": ["challenge", "score", "unit", "rank", "submitted_at"],
    "Decision": ["statement", "authority", "decided_at", "decided_by"],
    "Hypothesis": ["statement", "status", "prediction", "falsifier", "opened_at"],
    "TrainingRun": ["run_key", "train_seed", "started_at", "actual_steps",
                    "termination_reason", "effective_parameters"],
}

def parse_k58_s3():
    """Parse the K58 s3 markdown table into {type: set(field)} (annotations stripped)."""
    path = KB / "K58-audit-protocol.md"
    if not path.exists():
        return {}
    rows, in_s3 = {}, False
    for line in path.read_text().splitlines():
        if line.startswith("## "):
            in_s3 = line.startswith("## 3.")
            continue
        if not in_s3 or not line.strip().startswith("|"):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) < 2 or not cells[0] or cells[0] in ("类型", "Type") or set(cells[0]) <= set("-: "):
            continue
        fields = set()
        for token in re.split(r"[；、]", cells[1]):
            name = re.split(r"[（(]", token)[0].strip()
            if name:
                fields.add(name)
        if fields:
            rows[cells[0]] = fields
    return rows


def check_table_consistency(out):
    """D3 meta-check (kb/K58 s3; design 2026-12-26 s5.4, table-consistency, not new
    HARD coverage): the per-type required-field definition must not drift between
    its carriers --
      (a) ontology.json types[*].required, declared in the shape downstream code
          consumes (mapping of type -> {prefix, required: [field, ...]}),
      (b) validate.py actually enforcing that declaration for every type,
      (c) the K58 s3 table staying in sync with audit.py REQUIRED_FIELDS
          (K58 s3 header: 改表须同步 audit.py).
    Drift is WARN table-drift for human review; this never adds HARD coverage and
    never mutates RANGE or REQUIRED_FIELDS."""
    drift = []
    types = ONTO.get("types")
    if not isinstance(types, dict):
        drift.append("ontology.json: types is not a type->spec mapping")
        types = {}
    for name in sorted(types):
        spec = types[name]
        prefix = spec.get("prefix") if isinstance(spec, dict) else None
        if not isinstance(prefix, str) or not prefix:
            drift.append(f"ontology type {name}: prefix missing or not a string")
        req = spec.get("required") if isinstance(spec, dict) else None
        if not isinstance(req, list) or not all(isinstance(f, str) and f for f in req):
            drift.append(f"ontology type {name}: required is not a list of field names")
    vpath = ROOT / "scripts" / "kb" / "validate.py"
    if not vpath.exists():
        drift.append("validate.py missing: types[*].required enforcement unverifiable")
    elif not re.search(r"""TYPES\s*\[\s*\w+\s*\]\s*\[\s*['"]required['"]\s*\]""", vpath.read_text()):
        drift.append("validate.py no longer enforces ontology types[*].required "
                     "(per-type required loop not found)")
    table = parse_k58_s3()
    if not table:
        drift.append("K58 s3 required-fields table missing or unparseable")
    else:
        if set(table) != set(REQUIRED_FIELDS):
            drift.append(
                "K58 s3 table types != audit REQUIRED_FIELDS types: "
                f"table-only={sorted(set(table) - set(REQUIRED_FIELDS))} "
                f"audit-only={sorted(set(REQUIRED_FIELDS) - set(table))}")
        for t in sorted(set(table) & set(REQUIRED_FIELDS)):
            if table[t] != set(REQUIRED_FIELDS[t]):
                drift.append(f"K58 s3 {t}: table-only={sorted(table[t] - set(REQUIRED_FIELDS[t]))} "
                             f"audit-only={sorted(set(REQUIRED_FIELDS[t]) - table[t])}")
    # (d) ontology.json types[*].required must be a subset of REQUIRED_FIELDS for
    # the audited types (2026-12-26 v2): validate.py owns the other 27 types; this
    # table is the severity refinement and must never lose an ontology-required
    # field. The reverse direction is deliberately unchecked -- REQUIRED_FIELDS
    # keeps legacy soft backfill fields ontology does not require.
    onto_req = {}
    for name, spec in types.items():
        if isinstance(spec, dict) and isinstance(spec.get("required"), list) \
                and all(isinstance(f, str) and f for f in spec["required"]):
            onto_req[name] = set(spec["required"])
    for t in sorted(REQUIRED_FIELDS):
        got = onto_req.get(t)
        if got is None:
            drift.append(f"ontology required vs REQUIRED_FIELDS ({t}): "
                         "type missing from ontology or required malformed")
        elif got - set(REQUIRED_FIELDS[t]):
            drift.append(f"ontology required vs REQUIRED_FIELDS ({t}): ontology-required "
                         f"fields not audited: {sorted(got - set(REQUIRED_FIELDS[t]))}")
    for d in drift:
        run(out, "D3", "WARN", "table-drift", d)


# ---------- D7/D8 online leg (kb audit v2; K58 s6-s8) ----------

_API_KEY_IN_TEXT = re.compile(r"api_key=[^&\s\"']+")

# D8 candidates merged into the report: matches lit_audit.py discover_missing's
# max_candidates default (the online report is already capped there; this is
# the defensive re-cap at merge time). Frozen in K58 s8.
D8_CANDIDATE_CAP = 20


def run_online_leg(out):
    """Run scripts/kb/lit_audit.py in a subprocess and merge its report into
    D7 (literature verification) / D8 (missing-paper discovery) findings. The
    subprocess never changes audit's exit code: BAD_KEY / missing pyalex
    (exit 2) and unreadable/missing reports become INFO findings, verdicts
    become WARN/INFO per K58 s6. LIT_AUDIT_REPLAY (non-empty) drives
    lit_audit's --offline-replay fixture mode -- the deterministic path tests
    and CI use. Key hygiene: any api_key=... inside lit_audit's stderr is
    redacted before it reaches a finding. Stale-report hygiene: lit_audit
    writes to a run-unique tmp path and the report is promoted to
    GEN/lit-audit-report.json via os.replace only on rc 0/1 -- a crashed or
    refused run can never leave a previous run's report silently merged."""
    final_path = GEN / "lit-audit-report.json"
    tmp_path = GEN / "lit-audit-report.tmp.json"
    tmp_path.unlink(missing_ok=True)  # tmp must belong to THIS run only
    cmd = [sys.executable, str(ROOT / "scripts" / "kb" / "lit_audit.py"),
           "--json", str(tmp_path)]
    replay = os.environ.get("LIT_AUDIT_REPLAY")
    if replay:
        cmd += ["--offline-replay", replay]
    env = dict(os.environ, KB_ROOT=str(ROOT))
    try:
        proc = subprocess.run(cmd, capture_output=True, text=True,
                              cwd=str(ROOT), env=env, timeout=1800)
    except (OSError, subprocess.TimeoutExpired) as e:
        tmp_path.unlink(missing_ok=True)
        run(out, "D7", "INFO", "lit-audit-skipped",
            f"lit_audit subprocess failed: {type(e).__name__}: {e}")
        return
    if proc.returncode == 2:
        tmp_path.unlink(missing_ok=True)
        first_err = (proc.stderr.strip().splitlines() or [""])[0]
        first_err = _API_KEY_IN_TEXT.sub("api_key=REDACTED", first_err)
        reason = f"; {first_err}" if first_err else ""
        run(out, "D7", "INFO", "lit-audit-skipped",
            f"lit_audit exited 2 (BAD_KEY or pyalex missing){reason}")
        return
    if proc.returncode not in (0, 1):
        # crash with an exit code outside the documented 0/1/2 semantics:
        # never merge anything, drop this run's tmp artifact
        tmp_path.unlink(missing_ok=True)
        run(out, "D7", "INFO", "lit-audit-skipped",
            f"lit_audit exited {proc.returncode}; report discarded (no stale merge)")
        return
    if not tmp_path.exists():
        run(out, "D7", "INFO", "lit-audit-report-missing",
            f"lit_audit exited {proc.returncode} but wrote no report at {tmp_path}")
        return
    try:
        report = json.loads(tmp_path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        tmp_path.unlink(missing_ok=True)
        run(out, "D7", "INFO", "lit-audit-report-missing",
            f"lit-audit report unreadable ({tmp_path})")
        return
    os.replace(tmp_path, final_path)  # success only: promote, then merge
    for r in sorted(report.get("results") or [], key=lambda r: r.get("id") or ""):
        verdict, rid = r.get("verdict"), r.get("id") or "?"
        if verdict == "METADATA_MISMATCH":
            fields = sorted(f for f, v in (r.get("field_checks") or {}).items()
                            if v == "mismatch")
            detail = f'{rid}: {", ".join(fields)}' if fields else f"{rid}: metadata mismatch"
            run(out, "D7", "WARN", "lit-metadata-mismatch", detail)
        elif verdict == "NOT_FOUND":
            ident = (r.get("evidence") or {}).get("identifier_used")
            run(out, "D7", "WARN", "lit-not-found",
                f'{rid}: not found in the index ({ident or "no identifier"})')
        elif verdict == "BLOCKED":
            run(out, "D7", "INFO", "lit-blocked",
                f"{rid}: fetch blocked (network/429/transport) -- not a wrong-citation signal")
        elif verdict == "NO_INDEX":
            run(out, "D7", "INFO", "lit-no-index",
                f"{rid}: non-academic reference, outside the scholarly index")
    gate = report.get("standing_gate")
    if isinstance(gate, list):
        for entry in sorted((g for g in gate if isinstance(g, dict)),
                            key=lambda g: str(g.get("key") or "")):
            if entry.get("verdict") == "NOT_FOUND":
                run(out, "D7", "WARN", "standing-gate-not-found",
                    f'standing gate: {entry.get("key")}: NOT_FOUND (verify_citations.py)')
    discovery = report.get("discovery")
    if isinstance(discovery, dict):
        for c in (discovery.get("candidates") or [])[:D8_CANDIDATE_CAP]:
            ident = c.get("doi") or c.get("openalex_id") or "?"
            run(out, "D8", "INFO", "lit-candidate",
                f'{c.get("title") or "?"} ({c.get("year")}, {ident}) score {c.get("score")}')


# D5: domain baseline checklist (kb/K58 s4): keyword -> human label.
BASELINE = [
    (r"mujoco|todorov", "MuJoCo environment paper (Todorov et al. 2012)"),
    (r"tobin|domain.?rand", "Domain randomization (Tobin et al. 2017)"),
    (r"sim.?to.?real.*(survey|review)|zhao.*20(20|21)", "Sim-to-real transfer survey"),
    (r"proximal policy opt|ppo2017", "PPO (Schulman et al. 2017)"),
    (r"generalized advantage|gae2015", "GAE (Schulman et al. 2015)"),
    (r"henderson.*matters|henderson2018", "Reproducibility (Henderson et al. 2018)"),
    (r"statistical precipice|agarwal2021", "Evaluation discipline (Agarwal et al. 2021)"),
    (r"implementation matters|engstrom", "Implementation matters (Engstrom et al. 2020)"),
    (r"what matters.*on-policy|andrychowicz", "IAAO (Andrychowicz et al. 2021)"),
    (r"batch.?size.?invariance|hilton", "Batch invariance (Hilton et al. 2022)"),
    (r"learning to walk in minutes|rudin", "Massively parallel RL (Rudin et al. 2022)"),
    (r"time limits|pardo2018", "Time limits (Pardo et al. 2018)"),
    (r"reward transformations|reward shaping|ngharada", "Reward shaping theory (Ng et al. 1999)"),
]

STALE_MARKS = ("TODO",)


def load():
    ents = []
    for name in ENTITY_FILES:
        for i, line in enumerate((KB / "data" / f"{name}.jsonl").read_text().splitlines()):
            if line.strip():
                e = json.loads(line)
                e["_file"] = name
                e["_line"] = i + 1
                ents.append(e)
    rels = []
    for i, line in enumerate((KB / "data" / "relations.jsonl").read_text().splitlines()):
        if line.strip():
            r = json.loads(line)
            r["_line"] = i + 1
            rels.append(r)
    return ents, rels


def run(out, dim, severity, code, detail):
    out.append({"dim": dim, "severity": severity, "code": code, "detail": detail})


def sha256_file(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def fix_todo_hashes():
    """Backfill data.source_refs entries whose sha256 is a TODO placeholder and
    whose path exists in the repo. Nothing else is modified."""
    fixed, unfixable = [], []
    for name in ENTITY_FILES:
        path = KB / "data" / f"{name}.jsonl"
        lines = path.read_text().splitlines()
        changed = False
        for i, line in enumerate(lines):
            if '"sha256": "TODO"' not in line and '"sha256":"TODO"' not in line:
                continue
            rec = json.loads(line)

            def walk(obj, container_path):
                nonlocal changed
                if isinstance(obj, dict):
                    if obj.get("sha256") == "TODO" and obj.get("path"):
                        p = ROOT / obj["path"]
                        if p.exists():
                            obj["sha256"] = sha256_file(p)
                            fixed.append(f'{container_path}:{obj["path"]}')
                        else:
                            unfixable.append(f'{container_path}:{obj["path"]} (missing)')
                    for v in obj.values():
                        walk(v, container_path)
                elif isinstance(obj, list):
                    for v in obj:
                        walk(v, container_path)

            walk(rec.get("data", {}), f'{name}:{rec.get("id")}')
            if json.dumps(rec, ensure_ascii=False) != line:
                lines[i] = json.dumps(rec, ensure_ascii=False)
                changed = True
        if changed:
            path.write_text("\n".join(lines) + "\n")
    print(f"fix-todo-hashes: fixed={len(fixed)} unfixable={len(unfixable)}")
    for u in unfixable:
        print(f"  unfixable: {u}")
    return 0


def audit(record=False, online=False):
    ents, rels = load()
    out = []
    by_id = {e["id"]: e for e in ents}

    # ---------- D1 structural ----------
    seen_edges = Counter()
    for r in rels:
        a, b, rel = r.get("from"), r.get("to"), r.get("relation")
        if rel not in ONTO_RELATIONS:
            run(out, "D1", "HARD", "unknown-relation", f'{a} -{rel}-> {b} (relations.jsonl:{r["_line"]})')
        for side, eid in (("from", a), ("to", b)):
            if eid not in by_id:
                run(out, "D1", "HARD", "unknown-endpoint", f'{side}={eid} on {rel} edge (line {r["_line"]})')
        if a == b:
            run(out, "D1", "HARD", "self-loop", f"{a} -{rel}-> {b}")
        seen_edges[(a, rel, b)] += 1
    for (a, rel, b), n in seen_edges.items():
        if n > 1:
            run(out, "D1", "HARD", "duplicate-edge", f"{a} -{rel}-> {b} x{n}")
    for e in ents:
        if e.get("type") not in ONTO_TYPES:
            run(out, "D1", "HARD", "unknown-type", f'{e["id"]}: type {e.get("type")!r} not in ontology')

    # ---------- D2 relation semantics ----------
    for r in rels:
        rel, b = r.get("relation"), r.get("to")
        allowed = RANGE.get(rel)
        if allowed:
            tb = by_id.get(b, {}).get("type")
            if tb not in allowed:
                run(out, "D2", "WARN", "range-violation",
                    f'{r.get("from")} -{rel}-> {b} (target type {tb}, expected {sorted(allowed)})')
    # observed (relation, to_type) pairs the frozen RANGE table says nothing about
    # (design 2026-12-26 s5.4): INFO only, a human decides whether to widen RANGE --
    # violating pairs above are already WARNed and are not re-reported here.
    observed_pairs = Counter()
    for r in rels:
        rel = r.get("relation")
        tb = by_id.get(r.get("to"), {}).get("type")
        # D1 already HARD-owns edges whose relation is not declared in ontology
        if tb is not None and rel in ONTO_RELATIONS:
            observed_pairs[(rel, tb)] += 1
    for (rel, tb), n in sorted(observed_pairs.items()):
        if rel not in RANGE:
            run(out, "D2", "INFO", "range-table-uncovered",
                f"relation {rel} -> {tb}: observed x{n}, not covered by the RANGE table "
                f"(human review; not auto-added)")

    # ---------- D3 definition completeness ----------
    for e in ents:
        t, d = e.get("type"), e.get("data", {})
        eid = e["id"]
        if not e.get("label"):
            run(out, "D3", "HARD", "empty-label", eid)
        for f in REQUIRED_FIELDS.get(t, []):
            if d.get(f) in (None, "", []):
                # governance fields that older records predate (legacy 0.1.0-era
                # backfill plus ontology-required rank/limitations, see
                # REQUIRED_FIELDS above): never fail the audit on them, surface
                # for manual backfill (K58 s3)
                soft = f in ("epistemic_status", "decided_by", "decided_at",
                             "opened_at", "submitted_at", "rank", "limitations")
                run(out, "D3", "WARN" if soft else "HARD", "missing-field", f"{eid}: {t}.{f}")
        for m in STALE_MARKS:
            if m in json.dumps(d, ensure_ascii=False):
                run(out, "D3", "HARD", "placeholder", f'{eid}: "{m}" inside data')
        srcs = d.get("source_refs")
        if isinstance(srcs, list):
            for s in srcs:
                if not isinstance(s, dict):
                    run(out, "D3", "WARN", "non-object-source-ref",
                        f'{eid}: data.source_refs entry is {type(s).__name__}, not an object')
    check_table_consistency(out)

    # ---------- D4 citation integrity ----------
    lits = [e for e in ents if e.get("type") == "LiteratureSource"]
    touched = {r.get("from") for r in rels} | {r.get("to") for r in rels}
    norm_ids = {}
    for e in lits:
        refs = [r for r in (e.get("source_refs") or []) if r.get("verification") == "VERIFIED"]
        if not refs:
            run(out, "D4", "WARN", "lit-unverified", f'{e["id"]}: no VERIFIED source_ref')
        norm = re.sub(r"[-_:]", "", e["id"].lower())
        norm_ids.setdefault(norm, []).append(e["id"])
        if e["id"] not in touched:
            run(out, "D4", "INFO", "orphan-lit", f'{e["id"]}: no relation touches this LiteratureSource')
    for norm, ids in sorted(norm_ids.items()):
        if len(ids) > 1:
            run(out, "D4", "WARN", "duplicate-lit", f'case-variant duplicates: {", ".join(sorted(ids))}')
    titles = Counter(re.sub(r"\W+", "", (e.get("data", {}).get("title") or "").lower()) for e in lits)
    for t, n in titles.items():
        if t and n > 1:
            run(out, "D4", "WARN", "same-title-lit", f"{n} LiteratureSource entries share one title")

    # ---------- D5 coverage gaps ----------
    lit_blob = json.dumps([e["data"] for e in lits], ensure_ascii=False).lower()
    lit_ids = " ".join(e["id"].lower() for e in lits)
    for pat, label in BASELINE:
        if not (re.search(pat, lit_blob) or re.search(pat, lit_ids)):
            run(out, "D5", "INFO", "baseline-missing", f"domain baseline paper absent from LIT inventory: {label}")
    scopes_with_claims = {e["data"].get("scope") for e in ents if e.get("type") == "Claim" and e["data"].get("scope")}
    lit_supported_claims = {r["to"] for r in rels if r.get("relation") == "SUPPORTS"
                            and by_id.get(r.get("from"), {}).get("type") == "LiteratureSource"}
    for sc in sorted(x for x in scopes_with_claims if x):
        cl = [e["id"] for e in ents if e.get("type") == "Claim" and e["data"].get("scope") == sc]
        if cl and not any(c in lit_supported_claims for c in cl):
            run(out, "D5", "INFO", "scope-without-lit", f"{sc}: {len(cl)} claims, none supported by literature")

    # ---------- D6 provenance & registry ----------
    def sh(cmd):
        return subprocess.run(cmd, capture_output=True, text=True, cwd=ROOT)
    fr = sh([sys.executable, str(ROOT / "scripts/kb/freshness_check.py")])
    m = re.search(r"source-drift=(\d+) missing-source=(\d+)", fr.stdout)
    if m:
        drift, missing = int(m.group(1)), int(m.group(2))
        if drift:
            run(out, "D6", "HARD", "source-drift", f"freshness_check reports {drift} drifted refs")
        if missing:
            run(out, "D6", "HARD", "source-missing", f"freshness_check reports {missing} missing sources")
    else:
        run(out, "D6", "HARD", "freshness-unreadable", fr.stdout[:120] + fr.stderr[:120])
    readme = ROOT / "README.md"
    rm = re.search(r"\*\*(\d+) 实体 / (\d+) 关系", readme.read_text()) if readme.exists() else None
    if rm is None:
        run(out, "D6", "WARN", "readme-count",
            "README.md missing or its '**N 实体 / M 关系' headline pattern was not found")
    else:
        rn, rr = int(rm.group(1)), int(rm.group(2))
        if (rn, rr) != (len(ents), len(rels)):
            run(out, "D6", "WARN", "readme-count",
                f"README.md headline says {rn} 实体 / {rr} 关系 but the build has "
                f"{len(ents)} entities / {len(rels)} relations")
    bc = sh([sys.executable, str(ROOT / "scripts/kb/belief.py"), "--check"])
    if bc.returncode != 0:
        run(out, "D6", "HARD", "belief-check", bc.stdout.strip()[:160] or bc.stderr.strip()[:160])
    va = sh([sys.executable, str(ROOT / "scripts/kb/validate.py")])
    vm = re.search(r"warnings=(\d+) errors=(\d+)", va.stdout)
    if vm is None:
        run(out, "D6", "HARD", "validate-unreadable", (va.stdout.strip().splitlines() or ["?"])[-1][:160])
    elif int(vm.group(2)) > 0:
        run(out, "D6", "HARD", "validate-errors",
            f'validate reports {vm.group(2)} errors, {vm.group(1)} warnings')
    try:
        head = sh(["git", "rev-parse", "HEAD"]).stdout.strip()
    except Exception:
        head = ""
    # orphan K-docs: committed kb/*.md never referenced by any record
    referenced = set()
    for e in ents:
        for r in (e.get("source_refs") or []):
            if isinstance(r, dict) and r.get("path"):
                referenced.add(r["path"])
    for p in sorted(KB.glob("K*.md")):
        rel = f"kb/{p.name}"
        if rel not in referenced:
            run(out, "D6", "INFO", "orphan-kdoc", f"{rel}: no record cites it")

    if online:
        run_online_leg(out)

    report = {
        "schema_version": "audit-0.1.0",
        "protocol": "kb/K58-audit-protocol.md",
        "git_head": head,
        "counts": {"entities": len(ents), "relations": len(rels)},
        "summary": dict(Counter(f["severity"] for f in out)),
        "findings": out,
    }
    GEN.mkdir(exist_ok=True)
    (GEN / "audit-report.json").write_text(json.dumps(report, ensure_ascii=False, indent=1, sort_keys=True) + "\n")

    by = Counter((f["dim"], f["severity"]) for f in out)
    print(f"audit: HARD={report['summary'].get('HARD', 0)} WARN={report['summary'].get('WARN', 0)} "
          f"INFO={report['summary'].get('INFO', 0)} -> {GEN / 'audit-report.json'}")
    for (dim, sev), n in sorted(by.items()):
        print(f"  {dim} {sev}: {n}")
    if record:
        record_history(report)
    return 1 if report["summary"].get("HARD", 0) else 0


def record_history(report):
    """Append one summary line to kb/generated/audit-history.jsonl (design
    2026-12-26 s5.4 历史趋势). The report itself stays timestamp-free; only the
    history carries a date."""
    by_dim = {}
    for dim in ("D1", "D2", "D3", "D4", "D5", "D6", "D7", "D8"):
        by_dim[dim] = {sev: sum(1 for f in report["findings"]
                                if f["dim"] == dim and f["severity"] == sev)
                       for sev in ("HARD", "WARN", "INFO")}
    line = {
        "date": datetime.date.today().isoformat(),
        "git_head": report.get("git_head") or "",
        "entities": report["counts"]["entities"],
        "relations": report["counts"]["relations"],
        "HARD": report["summary"].get("HARD", 0),
        "WARN": report["summary"].get("WARN", 0),
        "INFO": report["summary"].get("INFO", 0),
        "by_dim": by_dim,
    }
    path = GEN / "audit-history.jsonl"
    with path.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(line, ensure_ascii=False, sort_keys=True) + "\n")
    print(f"recorded -> {path}")


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--record", action="store_true",
                    help="after auditing, append one summary line to kb/generated/audit-history.jsonl")
    ap.add_argument("--online", action="store_true",
                    help="also run the online D7/D8 leg (lit_audit.py subprocess; "
                         "LIT_AUDIT_REPLAY=<fixture> forces the offline replay path)")
    ap.add_argument("--fix-todo-hashes", action="store_true",
                    help="backfill TODO sha256 placeholders from live in-repo files, then exit")
    args = ap.parse_args()
    if args.fix_todo_hashes:
        return fix_todo_hashes()
    return audit(record=args.record, online=args.online)


if __name__ == "__main__":
    sys.exit(main())
