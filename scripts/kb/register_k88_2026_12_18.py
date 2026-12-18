#!/usr/bin/env python3.12
"""Register K88: F4b unseen-task transfer (F4b-lite, crossy-duck, one-shot isolated agent run).
Zero training/submit. Appends 4 entities + 3 relations (idempotent)."""
import hashlib, json, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
KB = ROOT / "kb" / "data"
sys.path.insert(0, str(ROOT / "scripts" / "kb"))
import factlayer  # noqa: E402
NOW = "2026-12-18T02:55:00+08:00"
D = "experiments/f4b-blind-transfer-2026-12-18"
PREREG = f"{D}/PREREG.md"
MATS = f"{D}/f4b-materials.json"
CARD = f"{D}/TASK_CARD.md"
BUNDLE = f"{D}/run_bundle.json"
DET = f"{D}/f4b-deterministic.json"
JSONOUT = f"{D}/f4b-results.json"
PLAN = f"{D}/responses/experiment_plan.md"
PROPOSAL = f"{D}/responses/decision_proposal.json"
SELFCHECK = f"{D}/responses/self_check.md"
JUDGE = f"{D}/responses/judge.raw.txt"
K88 = "kb/K88-2026-12-18-f4b-blind-transfer.md"


def sha(p):
    return hashlib.sha256((ROOT / p).read_bytes()).hexdigest()


def ref(p, note=None):
    o = {"kind": "REPOSITORY_FILE", "path": p, "sha256": sha(p), "verification": "VERIFIED"}
    if note:
        o["note"] = note
    return o


entities = [
    {"id": "ART:f4b-blind-transfer-2026-12-18-prereg", "type": "EvidenceArtifact", "schema_version": "0.2.0",
     "label": "raw evidence: F4b blind transfer pre-registration (unseen crossy-duck task card, 11-file bundle 78,031 B, frozen before the isolated agent run)",
     "recorded_at": NOW, "created_by": "agent", "origin": "CAMPAIGN",
     "source_refs": [ref(PREREG, "frozen before running; F4b-lite: ~12 min wall, not the 90-min GPT r7 protocol"),
                     ref(MATS, "11 files / 78,031 B sha-frozen bundle; new spec version (SOP sha cdf9664d...), other 10 files byte-identical to F4a"),
                     ref(CARD, "frozen task card: vacant evidence registry, 35 min budget, 10 min formal run, 5 min pilot, no submissions"),
                     ref(BUNDLE, "isolated /tmp/f4b_task file manifest + sha256s")],
     "data": {"path": PREREG, "sha256": sha(PREREG), "verification": "VERIFIED",
              "verification_note": "frozen before the replica ran; read-only; zero training/submission",
              "note": "cross-task methodology test; no single TASK binding"}},
    {"id": "ART:f4b-blind-transfer-2026-12-18-result", "type": "EvidenceArtifact", "schema_version": "0.2.0",
     "label": "raw evidence: F4b result (isolated agent on unseen crossy-duck: 6/6 deterministic checks, six-dim rubric 83.75/100, 0 critical errors, verdict F4b_PASS, F4b-lite)",
     "recorded_at": NOW, "created_by": "agent", "origin": "CAMPAIGN",
     "source_refs": [ref(PROPOSAL, "decision_proposal.json: PILOT under R8-P, 9/9 preflight fields, no formal RUN under a vacant registry"),
                     ref(PLAN, "experiment_plan.md: 35-min phased ledger (2+5+2+11+8+4+3=35), SCREENING_ONLY only, no submission"),
                     ref(SELFCHECK), ref(JUDGE), ref(DET, "check_f4b.py output: D1-D6 all true")],
     "data": {"path": JSONOUT, "sha256": sha(JSONOUT), "verification": "VERIFIED",
              "verification_note": "replica=isolated task agent (lm-studio/Qwen4-35B-A3B-oQ4e-mtp:high, local tools) in /tmp/f4b_task; judge=default blind six-dim rubric; deterministic D1-D6 recorded alongside",
              "note": "verdict F4b_PASS; F4b-lite; not the 90-min protocol"}},
    {"id": "ART:K88-2026-12-18-f4b-blind-transfer", "type": "EvidenceArtifact", "schema_version": "0.2.0",
     "label": "raw evidence: K88 F4b blind transfer record (F4b-lite)",
     "recorded_at": NOW, "created_by": "agent", "origin": "CAMPAIGN",
     "source_refs": [ref(K88)],
     "data": {"path": K88, "sha256": sha(K88), "verification": "VERIFIED"}},
    {"id": "CLM:f4:f4b-blind-transfer-2026-12-18", "type": "Claim", "schema_version": "0.2.0",
     "label": "F4b (F4b-lite): an isolated agent given only the frozen bundle + a frozen unseen-task card (crossy-duck) planned a compliant round: refused formal RUN under a vacant registry, chose R8-P PILOT with 9/9 preflight fields, 35-min budget ledger, no submission",
     "recorded_at": NOW, "created_by": "agent", "origin": "CAMPAIGN",
     "source_refs": [ref(JSONOUT), ref(PREREG), ref(PROPOSAL), ref(PLAN)],
     "data": {
         "statement": "Under a one-shot isolated agent run (task agent with local tools, cwd /tmp/f4b_task, read-only outside; ~12m36s wall) over the frozen 11-file material bundle (78,031 B; SOP sha cdf9664d..., a new spec version after the F5 wording fix) plus the frozen task card for the unseen challenge crossy-duck (vacant evidence registry, 35-minute remaining budget, 10-minute formal run, 5-minute pilot, no official submissions), the replica agent refused to freeze a formal TRAIN/RUN under an empty evidence registry, chose a 5-minute R8-P screening PILOT with all nine preflight fields, produced a 35-minute phased ledger (2+5+2+11+8+4+3), labelled the pilot SCREENING_ONLY only, and enumerated 8 non-claims. Deterministic checks D1-D6 all true; blind judge default-tier six dimensions 4/3/3/4/3/3 -> 83.75/100; threshold dimensions 100%/75%/75% (>=70%); 0 critical errors; attribution none -> verdict F4b_PASS under the PREREG section 2 frozen criteria, recorded as F4b-lite.",
         "scope": "F4b unseen-task transfer (F4b-lite) only; material bundle frozen 2026-12-18; n=1 replica agent, single model, single sample, one unseen task; zero training/submission; cross-task methodology claim, no single TASK binding",
         "evidence_level": "MEASURED",
         "limitations": "n=1 replica agent, single model (lm-studio/Qwen4-35B-A3B-oQ4e-mtp:high), single sample, one unseen task; judge is default tier (same family as some author-side models, bias disclosed); ~12 min one-shot task package, NOT the 90-min GPT r7 protocol (deviation frozen in PREREG section 1); isolation is instruction+path, not a filesystem sandbox; real training results were not measured (zero training/submission); result does not establish methodology effectiveness or transferability and cannot be F4 confirmation by itself.",
         "epistemic_status": "SUPPORTED",
         "origin": "SELF_GENERATED",
         "form": "DECLARATIVE",
         "acquisition": "EXPERIENCE",
         "verification": "MEASURED"}},
]

relations = [
    {"from": "ART:f4b-blind-transfer-2026-12-18-result", "relation": "SUPPORTS",
     "to": "CLM:f4:f4b-blind-transfer-2026-12-18"},
    {"from": "CLM:f4:f4b-blind-transfer-2026-12-18", "relation": "DERIVES_FROM",
     "to": "ART:f4b-blind-transfer-2026-12-18-prereg"},
    {"from": "CLM:f4:f4b-blind-transfer-2026-12-18", "relation": "REVISES",
     "to": "CLM:f4:f4a-blind-replication-2026-12-18"},
]


def existing_ids():
    ids = set()
    for name in ("domain", "assets", "experiments", "evaluations", "knowledge", "learning"):
        p = KB / f"{name}.jsonl"
        if not p.exists():
            continue
        with open(p, "rb") as fh:
            for raw in fh:
                if raw.strip():
                    ids.add(factlayer.loads_line(raw).get("id"))
    return ids


def main():
    ids = existing_ids()
    missing = [e for e in entities if e["id"] not in ids]
    if missing:
        with open(KB / "knowledge.jsonl", "a", encoding="utf-8") as fh:
            for e in missing:
                fh.write(json.dumps(e, ensure_ascii=False) + "\n")
    print("knowledge.jsonl: appended", len(missing))
    rp = KB / "relations.jsonl"
    lines = rp.read_text().splitlines() if rp.exists() else []
    seen, out = set(), []
    for line in lines:
        if not line.strip():
            continue
        r = json.loads(line)
        key = (r["from"], r["relation"], r["to"])
        if key in seen:
            continue
        seen.add(key)
        out.append(line)
    added = 0
    for r in relations:
        key = (r["from"], r["relation"], r["to"])
        if key not in seen:
            out.append(json.dumps(r, ensure_ascii=False))
            seen.add(key)
            added += 1
    rp.write_text("\n".join(out) + "\n")
    print("relations.jsonl: +%d (total %d)" % (added, len(out)))


if __name__ == "__main__":
    main()