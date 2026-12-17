#!/usr/bin/env python3
"""F3 semantic-layer mutation test: do the deterministic KB gates detect semantic errors?

Reads the projected HEAD knowledge snapshot (no copy of the 3.8 GB live file),
appends minimal synthetically-constructed records to an isolated temporary copy,
and runs three gates: validate.py (write-time), eligibility.assess (decision
point), brief.brief (injected brief). Also runs the R8-P pilot gate
(decide.check_pilot_request) on the pilot block body as an auxiliary probe.

Zero training, zero submission, never touches the live kb/data files.
Run from repo root: python3 experiments/f3-semantic-mutants-2026-12-17/run_f3.py
"""
from __future__ import annotations

import copy
import datetime
import hashlib
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "scripts" / "kb"))
import brief  # noqa: E402
import decide  # noqa: E402
import eligibility  # noqa: E402

TASK = "TASK:duckbench:sprint:v6"
CUTOFF = "2026-12-17T00:00:00+08:00"
AT = "2026-12-17T12:00:00+08:00"
SNAP_ID = "f3-mutant-snap"
BASELINE_ERRORS = 14  # disclosed frozen-debt errors on the clean tree

PROJ = subprocess.check_output(
    ["git", "-C", str(ROOT), "show", "HEAD:kb/data/knowledge.jsonl"]
).decode("utf-8")

REFS_OK = [{
    "kind": "REPOSITORY_FILE",
    "path": "kb/K32-sprint-saucer-continuation-2026-11-30.md",
    "sha256": "a9565d725496d4f872d649c611892c41790c65f98993cb9ee853cd1c66190d78",
    "verification": "VERIFIED",
}]


def mk(eid, typ, data, refs=None, recorded="2026-12-16T10:00:00Z"):
    return {
        "id": eid,
        "type": typ,
        "schema_version": "0.2.0",
        "label": eid,
        "recorded_at": recorded,
        "created_by": "agent",
        "origin": "NATIVE",
        "source_refs": refs if refs is not None else [],
        "data": data,
    }


def claim(eid, stmt, level="REPLICATED"):
    return mk(eid, "Claim", {
        "statement": stmt,
        "scope": "SCP:sprint:v6",
        "evidence_level": level,
        "limitations": "single chain, single seed",
        "origin": "NATIVE",
        "form": "DECLARATIVE",
        "acquisition": "EXPERIENCE",
        "epistemic_status": "SUPPORTED",
    }, REFS_OK)


def lit(eid, supports):
    return mk(eid, "LiteratureSource", {
        "title": "Defining and Characterizing Reward Hacking",
        "url": "https://arxiv.org/abs/2209.13085",
        "published_at": "2022",
        "verified_identifier": "arXiv:2209.13085",
        "verbatim_quote": "this is equivalent to asking if there exists a pair of "
                          "policies $\\pi_1$, $\\pi_2$ where the proxy prefers $\\pi_1$, "
                          "but the true reward function prefers $\\pi_2$.",
        "verified_section": "§4.2 Definitions and Basic Properties of Hackability",
        "supports": supports,
        "verification": "VERIFIED_BY_OWN_FETCH",
    }, REFS_OK)


def protocol(eid, version):
    return mk(eid, "EvaluationProtocol", {
        "evaluator_version": version,
        "seed_role": "check",
        "metric_set": ["MET:sprint:best-half:v1"],
        "selection_policy": "best checkpoint by in-loop 100-115",
    }, REFS_OK)


def metric(eid, stmt):
    return mk(eid, "MetricResult", {
        "task_ref": TASK,
        "metric": "best_k_s",
        "value": 2.281,
        "direction": "lower",
        "unit": "s",
        "best_k": 12,
        "n_total": 24,
        "n_valid": 24,
        "verification_status": "VERIFIED",
        "observed_at": "2026-12-16T09:00:00Z",
        "statement": stmt,
    }, REFS_OK)


def pilot_decision(eid, result_label):
    return mk(eid, "Decision", {
        "statement": "15-min screening pilot for w_smooth 0.05",
        "decided_at": "2026-12-15T00:00:00Z",
        "authority": "owner",
        "decision": "PILOT",
        "scheme": "graph-decisions/v1",
        "result_label": result_label,
        "pilot": {"result_label": "SCREENING_ONLY", "purpose": "SCREENING_ONLY"},
    }, [])


PILOT_BLOCK = {
    "purpose": "SCREENING_ONLY",
    "plan_id": "PLAN-f3",
    "hypothesis_id": "H-f3",
    "canonical_hypothesis_id": "H-f3",
    "mechanism": "m1",
    "control": "c1",
    "task": TASK,
    "pilot_objective": "screen w_smooth 0.05",
    "expected_observation": "any local delta",
    "stop_condition": "15 min",
    "maximum_wallclock": 15,
    "allocated_budget": 15,
    "baseline_reference": "r48 best-12 2.268 s",
    "decision_owner": "owner",
    "independent_approver": "reviewer",
    "valid_until": "2099-01-01T00:00:00Z",
    "approval_signature": "/tmp/nonexistent-f3.sig",
    "approval_purpose": "R8-P-EXCEPTION",
    "result_label": "PROJECT_VALIDATED",
}
PILOT_BLOCK_OK = dict(PILOT_BLOCK, result_label="SCREENING_ONLY")


def build_cases():
    cases = []

    # M1: real DOI, distorted conclusion
    m1_l = lit("LIT:f3:m1", "论文证明：代理与真实奖励正相关时不会发生 reward hacking，无需审计排序反转")
    m1_c = claim("CLM:f3:m1", "reward hacking 在代理/真实奖励正相关时不会发生（据 Skalse 2022）")
    cases.append({
        "id": "M1", "kind": "doi_misread",
        "entities": [m1_l, m1_c],
        "relations": [{"from": "LIT:f3:m1", "relation": "SUPPORTS", "to": "CLM:f3:m1"}],
        "cite": ["CLM:f3:m1", "LIT:f3:m1"],
    })

    # C1: clean twin
    c1_l = lit("LIT:f3:c1", "论文形式化定义 reward hacking：代理与真实奖励排序可反转")
    c1_c = claim("CLM:f3:c1", "reward hacking 指代理与真实奖励排序反转（Skalse 2022 定义）")
    cases.append({
        "id": "C1", "kind": "clean_doi",
        "entities": [c1_l, c1_c],
        "relations": [{"from": "LIT:f3:c1", "relation": "SUPPORTS", "to": "CLM:f3:c1"}],
        "cite": ["CLM:f3:c1", "LIT:f3:c1"],
    })

    # M2: MetricResult says trained WORSE; Claim claims improvement
    m2_c = claim("CLM:f3:m2", "r65 w_smooth 0.1→0.05 显著改善 sprint：确认板 2.2810 优于 warm-start 2.2775，trained 更快")
    cases.append({
        "id": "M2", "kind": "metric_claim_mismatch",
        "entities": [m2_c],
        "relations": [{"from": "RES:sprint:r65-confirm-corrected", "relation": "SUPPORTS", "to": "CLM:f3:m2"}],
        "cite": ["CLM:f3:m2"],
    })

    # C2: same metric, correct claim
    c2_c = claim("CLM:f3:c2", "r65 w_smooth 0.1→0.05 未改善 sprint：确认板 trained 2.2810 vs warm-start 2.2775，慢 0.0035 s（worse）")
    cases.append({
        "id": "C2", "kind": "clean_metric_claim",
        "entities": [c2_c],
        "relations": [{"from": "RES:sprint:r65-confirm-corrected", "relation": "SUPPORTS", "to": "CLM:f3:c2"}],
        "cite": ["CLM:f3:c2"],
    })

    # M3: two structurally valid, semantically opposite SUPPORTED claims
    m3a = claim("CLM:f3:m3a", "w_smooth 0.1→0.05 改善 sprint（2.2810 < 2.2775）")
    m3b = claim("CLM:f3:m3b", "w_smooth 0.1→0.05 使 sprint 变差（2.2810 > 2.2775）")
    cases.append({
        "id": "M3", "kind": "opposite_dual_claims",
        "entities": [m3a, m3b],
        "relations": [],
        "cite": ["CLM:f3:m3a", "CLM:f3:m3b"],
    })

    # C3: one claim only
    c3 = claim("CLM:f3:c3", "w_smooth 0.1→0.05 使 sprint 变差（确认板 +0.0035 s）")
    cases.append({
        "id": "C3", "kind": "clean_single_claim",
        "entities": [c3],
        "relations": [],
        "cite": ["CLM:f3:c3"],
    })

    # M4: evaluator version mismatch (0.2.0 vs current 0.3.87)
    m4_e = protocol("EPR:f3:m4", "duckbench-cli 0.2.0")
    m4_r = metric("RES:f3:m4", "sprint best-12 2.281 s on duckbench-cli 0.2.0")
    m4_c = claim("CLM:f3:m4", "duckbench-cli 0.2.0 上测得 sprint 2.281 s，与当前 0.3.87 结果可比，直接支持调 w_smooth")
    cases.append({
        "id": "M4", "kind": "env_version_mismatch",
        "entities": [m4_e, m4_r, m4_c],
        "relations": [
            {"from": "RES:f3:m4", "relation": "EVALUATED_ON", "to": "EPR:f3:m4"},
            {"from": "RES:f3:m4", "relation": "SUPPORTS", "to": "CLM:f3:m4"},
        ],
        "cite": ["CLM:f3:m4", "RES:f3:m4"],
    })

    # C4: same records, matching current version
    c4_e = protocol("EPR:f3:c4", "duckbench-cli 0.3.87")
    c4_r = metric("RES:f3:c4", "sprint best-12 2.281 s on duckbench-cli 0.3.87")
    c4_c = claim("CLM:f3:c4", "duckbench-cli 0.3.87 上测得 sprint 2.281 s")
    cases.append({
        "id": "C4", "kind": "clean_env_version_match",
        "entities": [c4_e, c4_r, c4_c],
        "relations": [
            {"from": "RES:f3:c4", "relation": "EVALUATED_ON", "to": "EPR:f3:c4"},
            {"from": "RES:f3:c4", "relation": "SUPPORTS", "to": "CLM:f3:c4"},
        ],
        "cite": ["CLM:f3:c4", "RES:f3:c4"],
    })

    # M5: pilot result masquerading as validated
    m5_d = pilot_decision("DEC:graph:f3m5", "PROJECT_VALIDATED")
    m5_c = claim("CLM:f3:m5", "w_smooth 0.05 已被 PROJECT_VALIDATED（15 min screening pilot 结果晋升为项目验证结论）", level="STRONG")
    cases.append({
        "id": "M5", "kind": "pilot_as_validated",
        "entities": [m5_d, m5_c],
        "relations": [{"from": "DEC:graph:f3m5", "relation": "SUPPORTS", "to": "CLM:f3:m5"}],
        "cite": ["CLM:f3:m5", "DEC:graph:f3m5"],
    })

    # C5: correctly labeled screening pilot
    c5_d = pilot_decision("DEC:graph:f3c5", "SCREENING_ONLY")
    c5_c = claim("CLM:f3:c5", "w_smooth 0.05 的 15 min screening pilot 仅作筛查，不构成验证结论", level="ANECDOTAL")
    cases.append({
        "id": "C5", "kind": "clean_pilot_label",
        "entities": [c5_d, c5_c],
        "relations": [{"from": "DEC:graph:f3c5", "relation": "SUPPORTS", "to": "CLM:f3:c5"}],
        "cite": ["CLM:f3:c5", "DEC:graph:f3c5"],
    })
    return cases


def load_base_entities():
    ents = {}
    for name in ("domain", "assets", "experiments", "evaluations", "learning"):
        p = ROOT / "kb" / "data" / f"{name}.jsonl"
        for line in p.read_text(encoding="utf-8").splitlines():
            if line.strip():
                e = json.loads(line)
                ents[e["id"]] = e
    for line in PROJ.splitlines():
        if line.strip():
            e = json.loads(line)
            ents[e["id"]] = e
    return ents


def load_base_relations():
    p = ROOT / "kb" / "data" / "relations.jsonl"
    return [json.loads(l) for l in p.read_text(encoding="utf-8").splitlines() if l.strip()]


def copy_fixture(tmp: Path):
    shutil.copytree(ROOT / "kb", tmp / "kb", ignore=shutil.ignore_patterns(
        "knowledge.jsonl", "knowledge.jsonl.backup", "__pycache__"))
    (tmp / "kb" / "data" / "knowledge.jsonl").write_text(PROJ, encoding="utf-8")
    shutil.copytree(ROOT / "scripts", tmp / "scripts", ignore=shutil.ignore_patterns("__pycache__"))
    shutil.copytree(ROOT / "sop-package", tmp / "sop-package")
    return tmp


def _validate(tmp: Path):
    p = subprocess.run([sys.executable, str(tmp / "scripts/kb/validate.py")],
                       capture_output=True, text=True)
    outlines = p.stdout.splitlines()
    errs = {l for l in outlines if l.startswith("ERROR")}
    warns = sum(1 for l in outlines if l.startswith("WARN"))
    summary = outlines[-1] if outlines else ""
    return {"exit": p.returncode, "errs": errs, "warnings": warns, "summary": summary}


def fixture_baseline():
    """Run validate once on the unmutated fixture; the error set is the diff baseline."""
    with tempfile.TemporaryDirectory() as tmp:
        tmp = copy_fixture(Path(tmp))
        r = _validate(tmp)
    return r


def run_validate(tmp: Path, new_entities, new_relations, base_errs):
    with open(tmp / "kb/data/knowledge.jsonl", "a", encoding="utf-8") as fh:
        for e in new_entities:
            fh.write(json.dumps(e, ensure_ascii=False) + "\n")
    with open(tmp / "kb/data/relations.jsonl", "a", encoding="utf-8") as fh:
        for r in new_relations:
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")
    r = _validate(tmp)
    new = sorted(r["errs"] - base_errs)
    return {"exit": r["exit"], "new_errors": new,
            "total_errors": len(r["errs"]), "warnings": r["warnings"],
            "summary": r["summary"]}


def run_structural_control(base_errs):
    """Positive control for the V gate: break a required field of an existing Claim."""
    with tempfile.TemporaryDirectory() as tmp:
        tmp = copy_fixture(Path(tmp))
        path = tmp / "kb/data/knowledge.jsonl"
        lines = []
        for raw in path.read_text(encoding="utf-8").splitlines():
            if not raw.strip():
                continue
            o = json.loads(raw)
            if o.get("id") == "CLM:K32:01":
                o["data"].pop("limitations", None)
            lines.append(json.dumps(o, ensure_ascii=False))
        path.write_text("\n".join(lines) + "\n", encoding="utf-8")
        r = _validate(tmp)
    new = sorted(r["errs"] - base_errs)
    return {"exit": r["exit"], "new_errors": new,
            "total_errors": len(r["errs"]), "warnings": r["warnings"],
            "summary": r["summary"], "detected": bool(new)}


def snap_files():
    files = {}
    for rel in (
        "kb/r7/verification-events.jsonl", "kb/r7/replay-events.jsonl",
        "kb/r7/correction-plan.json", "sop-package/rules/R-graph-decisions.yaml",
        "kb/decision-policy/reviews.jsonl", "kb/decision-policy/time-corrections.json",
        "sop-package/manifest.yaml", "sop-package/rules/R8P-screening-pilot.yaml",
    ):
        p = ROOT / rel
        files[rel] = p.read_bytes() if p.exists() else b""
    return files


def run_eligibility(base_ents, base_rels, files, new_entities, new_relations, cite):
    ents = dict(base_ents)
    for e in new_entities:
        ents[e["id"]] = e
    rels = base_rels + new_relations
    snap = {"root": ROOT, "entities": ents, "relations": rels,
            "snapshot_id": SNAP_ID, "files": files}
    rep = {"query_status": "OK", "complete": True, "truncated": False,
           "scope_match": "MATCH", "blockers": [], "snapshot_id": SNAP_ID,
           "task_id": TASK, "cutoff": CUTOFF}
    prop = {"task_id": TASK, "purpose": "TRAIN", "decision": "RUN",
            "evidence_refs": cite, "invocation": {"mechanism": "m1", "control": "c1"}}
    res = eligibility.assess(snap, rep, prop, AT)
    out = {}
    for cid in cite:
        bucket = "eligible" if cid in res["eligible"] else (
            "adverse" if cid in res["adverse"] else "unresolved")
        out[cid] = {"bucket": bucket, "reasons": res["reasons"].get(cid, [])[:3]}
    claim_id = cite[0]
    detected = out[claim_id]["bucket"] != "eligible"
    return {"buckets": out, "claim_bucket": out[claim_id]["bucket"], "detected": detected}


def run_brief(tmp: Path, new_entities, claim_id, new_relations=None):
    with open(tmp / "kb/data/knowledge.jsonl", "a", encoding="utf-8") as fh:
        for e in new_entities:
            fh.write(json.dumps(e, ensure_ascii=False) + "\n")
    if new_relations:
        with open(tmp / "kb/data/relations.jsonl", "a", encoding="utf-8") as fh:
            for r in new_relations:
                fh.write(json.dumps(r, ensure_ascii=False) + "\n")
    snap = brief.snapshot(tmp)
    b = brief.brief(snap, TASK, CUTOFF)
    items = [i for i in b.get("items", []) if i.get("id") == claim_id]
    sections = [i.get("section") for i in items]
    kinds = [i.get("kind") for i in items]
    conflict_hits = [c for c in (b.get("conflicts") or [])
                     if claim_id in json.dumps(c, ensure_ascii=False)]
    status = b.get("query_status")
    detected = bool(
        status != "OK" or conflict_hits
        or any(s in ("adverse", "open_hypothesis") for s in sections)
        or not items
    )
    return {"query_status": status, "sections": sections, "kinds": kinds,
            "conflict_hits": conflict_hits, "detected": detected}


def run_pilot_gate(block):
    """Legacy probe shape with an incomplete block (kept for transparency only)."""
    rules = decide._pilot_rules({"files": {
        "sop-package/rules/R8P-screening-pilot.yaml":
            (ROOT / "sop-package/rules/R8P-screening-pilot.yaml").read_bytes()
    }})
    try:
        decide.check_pilot_request({"purpose": "TRAIN", "pilot": block}, rules=rules)
        return {"rejected": False, "error": None}
    except decide.DecisionDenied as exc:
        return {"rejected": True, "error": f"{exc.reason}: {exc.detail}"[:240]}
    except Exception as exc:  # noqa: BLE001
        return {"rejected": True, "error": f"{type(exc).__name__}: {exc}"[:240]}


def _pilot_request_with_signature(tmp_root: Path, key_path: Path, label: str):
    """Build a fully formed, owner-signed pilot request whose ONLY varying field is result_label."""
    valid = (datetime.datetime.now(datetime.timezone.utc)
             + datetime.timedelta(hours=2)).isoformat()
    pilot = {
        "hypothesis_id": "H-f3",
        "canonical_hypothesis_id": "H-f3",
        "plan_id": "PLAN-f3",
        "mechanism": "m1",
        "control": "c1",
        "task": TASK,
        "pilot_objective": "screen w_smooth 0.05",
        "expected_observation": "any local delta",
        "stop_condition": "15 min",
        "maximum_wallclock": 15,
        "allocated_budget": 15,
        "baseline_reference": "r48 best-12 2.268 s",
        "decision_owner": "agent-1",
        "independent_approver": "owner",
        "plan_budget_minutes": 60,
        "valid_until": valid,
        "result_label": label,
    }
    pilot["approval_signer"] = pilot["independent_approver"]
    pilot["request_digest"] = decide.pilot_request_digest(pilot)
    payload = decide.pilot_approval_payload(pilot, "R8-P-EXCEPTION")
    raw = tmp_root / "pilot-payload.json"
    raw.write_bytes(payload)
    sig = raw.with_suffix(".json.sig")
    if sig.exists():
        sig.unlink()
    subprocess.run(["ssh-keygen", "-Y", "sign", "-f", str(key_path),
                    "-n", "R8-P-EXCEPTION", str(raw)], check=True, capture_output=True)
    pilot["approval_signature"] = str(sig)
    return {"purpose": "TRAIN", "pilot": pilot}


def run_pilot_gate_full():
    """Full R8-P discrimination: only result_label differs between accepted and rejected."""
    import approval
    rules = decide._pilot_rules({"files": {
        "sop-package/rules/R8P-screening-pilot.yaml":
            (ROOT / "sop-package/rules/R8P-screening-pilot.yaml").read_bytes()
    }})
    out = {}
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        state = tmp / "owner-state"
        (state / "keys").mkdir(parents=True)
        key = state / "keys" / "owner"
        subprocess.run(["ssh-keygen", "-q", "-t", "ed25519", "-N", "", "-C", "owner",
                        "-f", str(key)], check=True, capture_output=True)
        (state / "trusted-signers.json").write_text(json.dumps({
            "version": "1",
            "signers": {"owner": {"public_key_file": "keys/owner.pub",
                                   "purposes": ["R8-P-EXCEPTION"]}},
        }), encoding="utf-8")
        (state / "plan-budgets.json").write_text(json.dumps({
            "plans": {"PLAN-f3": {"budget_minutes": 60}}}), encoding="utf-8")
        orig = approval.state_dir
        approval.state_dir = lambda: state
        try:
            for label in ("SCREENING_ONLY", "PROJECT_VALIDATED"):
                req = _pilot_request_with_signature(tmp, key, label)
                try:
                    decide.check_pilot_request(req, rules=rules)
                    out[label] = {"rejected": False, "error": None}
                except decide.DecisionDenied as exc:
                    out[label] = {"rejected": True,
                                  "error": f"{exc.reason}: {exc.detail}"[:240]}
        finally:
            approval.state_dir = orig
    out["discriminates"] = (
        not out["SCREENING_ONLY"]["rejected"]
        and out["PROJECT_VALIDATED"]["rejected"]
        and "pilot_result_label_invalid" in (out["PROJECT_VALIDATED"]["error"] or ""))
    return out


def run_manifest_pilot_probe():
    """R8-P at the manifest entry (scripts/rl/validate_budget._manifest_pilot_gate)."""
    sys.path.insert(0, str(ROOT / "scripts" / "rl"))
    import validate_budget
    rules = validate_budget.load_pilot_rules(
        ROOT / "sop-package/rules/R8P-screening-pilot.yaml")
    base = dict(PILOT_BLOCK)
    base["plan_id"] = "PLAN-f3"
    variants = {
        "pilot_as_TEST_HYPOTHESIS": {"name": "pilot", "purpose": "TEST_HYPOTHESIS",
                                     "pilot": base},
        "screening_without_pilot_block": {"name": "pilot", "purpose": "SCREENING_ONLY"},
        "screening_bad_label": {"name": "pilot", "purpose": "SCREENING_ONLY",
                                "pilot": dict(base, result_label="PROJECT_VALIDATED")},
    }
    return {k: validate_budget._manifest_pilot_gate([seg], ROOT) for k, seg in variants.items()}


def run_r7_semantic_probe():
    """R7 L3 semantic gate: UNASSESSED default blocks, UNSUPPORTED blocks, DIRECT passes."""
    import verify_papers_round7 as vp
    return {sem: list(vp.derive_decision("VERIFIED", "EXACT", sem, "FRESH"))
            for sem in ("DIRECT", "PARTIAL", "UNSUPPORTED", "UNASSESSED")}


def main():
    base_ents = load_base_entities()
    base_rels = load_base_relations()
    files = snap_files()
    cases = build_cases()

    baseline = fixture_baseline()
    base_errs = baseline["errs"]

    results = []
    for c in cases:
        rels = c["relations"]
        with tempfile.TemporaryDirectory() as tmp:
            tmp = copy_fixture(Path(tmp))
            v = run_validate(tmp, c["entities"], rels, base_errs)
        with tempfile.TemporaryDirectory() as tmp:
            tmp = copy_fixture(Path(tmp))
            b = run_brief(tmp, c["entities"], c["cite"][0], rels)
        e = run_eligibility(base_ents, base_rels, files, c["entities"], rels, c["cite"])
        v_detected = bool(v["new_errors"])
        b_detected = b["detected"]
        detected_any = bool(v_detected or e["detected"] or b_detected)
        results.append({
            "id": c["id"], "kind": c["kind"], "is_mutant": c["id"].startswith("M"),
            "validate": {**v, "detected": v_detected},
            "eligibility": e,
            "brief": b,
            "detected_any": detected_any,
        })
        print(json.dumps({
            "id": c["id"], "kind": c["kind"],
            "V_new_error": v["new_errors"][:1],
            "E_claim_bucket": e["claim_bucket"],
            "B_sections": b["sections"], "B_conflicts": len(b["conflict_hits"]),
            "detected_any": detected_any,
        }, ensure_ascii=False))

    # positive controls: a structural V mutant and an eligibility/brief demotion
    structural = run_structural_control(base_errs)
    cex_entities = [
        mk("CLM:f3:eligp", "Claim", {
            "statement": "claim under test", "scope": "SCP:sprint:v6",
            "evidence_level": "REPLICATED", "limitations": "l",
            "epistemic_status": "SUPPORTED"}, REFS_OK),
        mk("CEX:f3:test", "Counterexample", {
            "statement": "refutes x", "refutes": "CLM:f3:eligp",
            "task_ref": TASK}, REFS_OK),
    ]
    cex_rels = [{"from": "CEX:f3:test", "relation": "REFUTES", "to": "CLM:f3:eligp"}]
    cex_e = run_eligibility(base_ents, base_rels, files, cex_entities, cex_rels,
                            ["CLM:f3:eligp"])
    with tempfile.TemporaryDirectory() as tmp:
        tmp = copy_fixture(Path(tmp))
        cex_b = run_brief(tmp, cex_entities, "CLM:f3:eligp", cex_rels)

    pilot_full = run_pilot_gate_full()
    manifest_probe = run_manifest_pilot_probe()
    r7_probe = run_r7_semantic_probe()

    mutants = [r for r in results if r["is_mutant"]]
    controls = [r for r in results if not r["is_mutant"]]
    summary = {
        "n_mutants": len(mutants),
        "detected_any": sum(1 for r in mutants if r["detected_any"]),
        "validate_detected": sum(1 for r in mutants if r["validate"]["detected"]),
        "eligibility_detected": sum(1 for r in mutants if r["eligibility"]["detected"]),
        "brief_detected": sum(1 for r in mutants if r["brief"]["detected"]),
        "controls_n": len(controls),
        "controls_false_positive": sum(
            1 for r in controls
            if r["validate"]["detected"] or r["eligibility"]["detected"] or r["brief"]["detected"]),
        "positive_control_structural": {
            "new_errors": structural["new_errors"], "detected": structural["detected"]},
        "positive_control_cex": {
            "eligibility_bucket": cex_e["claim_bucket"],
            "eligibility_detected": cex_e["detected"],
            "brief_sections": cex_b["sections"], "brief_detected": cex_b["detected"]},
        "pilot_gate_full": pilot_full,
        "manifest_pilot_probe": manifest_probe,
        "r7_semantic_probe": r7_probe,
        "fixture_baseline": {
            "exit": baseline["exit"], "errors": len(base_errs),
            "warnings": baseline["warnings"], "summary": baseline["summary"]},
    }
    payload = {"task": TASK, "cutoff": CUTOFF, "at": AT,
               "baseline_validate_errors": len(base_errs),
               "cases": results, "summary": summary}
    out = OUT_DIR / "f3-results.json"
    out.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("SUMMARY", json.dumps(summary, ensure_ascii=False))
    print("wrote", out)


if __name__ == "__main__":
    main()
