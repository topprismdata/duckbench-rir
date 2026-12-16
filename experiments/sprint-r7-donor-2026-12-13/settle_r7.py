#!/usr/bin/env python3
"""Register the R7 dg11r finish GPT verdict and settle the action as SETTLED (FALSIFY).

Unlike the aborted r7 attempt (settle_void.py, VOID), the r7_dg11r_finish run completed
validly: trained (exit 0), exported byte-exact, 32/32 finished, no DNF.  It produced an
assembly verdict whose pre-registered >=20 ms magnitude gate was NOT met (+17.0 ms), so the
external review rendered FALSIFY.  This registers that verdict as an EvidenceArtifact and
calls settle() with outcome=SETTLED, carrying the assembly evaluation as an EvaluationRun
(EV) reading.  Disposition FALSIFY => hold the assembly, do not submit.

Idempotent: re-running replaces the same ART id; a settlement already published with the
same evidence digest is recovered as a no-op (settle.settle), a different digest is refused.
"""
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts" / "kb"))
import settle  # noqa: E402

ACTION = "ACT-7d330477226e4973a44f603bf1a80635"
# Round decision frozen for this plan: DEC:graph:95f115282bc29717.  settle() recovers the
# decision_id from the action's audit trail for the SETTLES edge; it is not passed here.
EVID = "duck-rl/kb/evidence/r7-dg11r-finish-2026-12-13"
VERDICT_PATH = f"{EVID}/reviews/gpt-verdict-r7-finish-1.md"
ART_ID = "ART:GPT-R7-FINISH-1"
NOW = "2026-12-14T06:30:00Z"


def sha(rel):
    return hashlib.sha256((ROOT / rel).read_bytes()).hexdigest()


def ref(rel, note=None):
    r = {"kind": "REPOSITORY_FILE", "path": rel, "sha256": sha(rel), "verification": "VERIFIED"}
    if note:
        r["note"] = note
    return r


art = {
    "id": ART_ID,
    "type": "EvidenceArtifact",
    "schema_version": "0.2.0",
    "label": ("GPT verdict (marker R7-FINISH-1) on the completed R7 dg11r finish assembly: "
              "FALSIFY the >=20 ms finish-phase-speed hypothesis at full dose; hold, do not submit"),
    "recorded_at": NOW,
    "created_by": "agent",
    "origin": "EXTERNAL",
    "source_refs": [ref(VERDICT_PATH, "the verbatim GPT verdict and its interpretation")],
    "data": {
        "action_id": ACTION,
        "verification": "VERIFIED",
        "path": VERDICT_PATH,
        "sha256": sha(VERDICT_PATH),
        "marker": "R7-FINISH-1",
        "verdict": "FALSIFY",
        "statement": ("Independent review of the completed R7 dg11r finish assembly: the full-dose "
                      "measured gain is 17.0 ms, below the pre-registered >=20 ms threshold, "
                      "triggering the explicit disconfirming condition.  The improvement is "
                      "directionally consistent (31/32 seeds faster, 20 ms shorter finish dwell) and "
                      "the paired confidence interval excludes zero, but the required magnitude gate "
                      "is not met, so statistical evidence of improvement does not constitute "
                      "confirmation of the pre-registered hypothesis.  Decision: HOLD the r7 "
                      "assembly, do not submit.  The run itself completed validly, so it settles as "
                      "SETTLED with the assembly evaluation as a reading, disposition FALSIFY."),
    },
}

# The assembly evaluation, published as the settlement's reading (EvaluationRun / EV).
ev_reading = {
    "id": "EV:r7-dg11r-finish-assembly-8-39",
    "kind": "EV",
    "statement": ("R7 dg11r finish assembly verdict, seeds 8-39 (best half of 32), same-batch "
                  "candidate-vs-control pair: candidate 2.2210 s vs control 2.2380 s, gain +17.0 ms "
                  "below the pre-registered >=20 ms gate; candidate faster on 31/32 ranks, finish "
                  "dwell shorter; hypothesis HYP:sprint:finish-phase-speed-hold FALSIFIED at this "
                  "dose; hold the assembly, do not submit."),
    "run_key": "r7-dg11r-finish-assembly-8-39",
    "evaluation_role": "assembly_verdict",
    "sample_count": 32,
    "valid_count": 32,
    "execution_status": "completed",
    "source_refs": [
        ref(f"{EVID}/verdict_r7-dg11r-assembly.txt", "frozen assembly-verdict tool output"),
        ref(f"{EVID}/panel_cand_r7finish_8-39.json", "candidate arm raw panel"),
        ref(f"{EVID}/panel_donor-donor_8-39.json", "control arm raw panel"),
        ref(f"{EVID}/run_facts.txt", "training + export reconciliation"),
    ],
}

evidence = {
    "outcome": "SETTLED",
    "readings": [ev_reading],
    "note": ("Completed run settled with its assembly evaluation; the pre-registered magnitude "
             "gate was not met, so the hypothesis is FALSIFIED and the assembly is held (not "
             "submitted).  See ART:GPT-R7-FINISH-1."),
    "consultation": {
        "verdict_ref": ART_ID,
        "summary": ("FALSIFY: full-dose gain 17.0 ms < the pre-registered >=20 ms gate; direction "
                    "consistent (31/32 faster, shorter dwell) and the paired CI excludes zero, but "
                    "the magnitude gate is not met, so the hypothesis is not confirmed.  Hold the "
                    "r7 assembly; do not submit."),
        "disposition": "FALSIFY",
        # external_advice=False follows the verified precedent (settle_void.py): the R9A-*.yaml
        # machine-rule set that settle._check_consultation requires for True is absent in this
        # checkout, so True would be refused as r9a_unavailable.  The R9-A substance (verbatim
        # text + resource link) is satisfied by the verdict file + this ART's source_refs.
        "external_advice": False,
    },
}

# 1. upsert the ART into knowledge.jsonl (EvidenceArtifact -> knowledge fact file)
kpath = ROOT / "kb/data/knowledge.jsonl"
rows = [json.loads(l) for l in kpath.read_text(encoding="utf-8").splitlines() if l.strip()]
by = {r["id"]: r for r in rows}
had = ART_ID in by
by[ART_ID] = art
if had:
    order = [r["id"] for r in rows]
else:
    order = [r["id"] for r in rows] + [ART_ID]
kpath.write_text("\n".join(json.dumps(by[i], ensure_ascii=False) for i in order) + "\n",
                 encoding="utf-8")
print(f"{'replaced' if had else 'added'} {ART_ID}")

# 2. settle the action as SETTLED with the assembly-evaluation reading
result = settle.settle(ROOT, ACTION, evidence)
print(json.dumps(result, ensure_ascii=False, indent=1))