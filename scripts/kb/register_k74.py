#!/usr/bin/env python3
"""Register the 2026-12-12 finish-segment findings (K74) into the knowledge registry.

Idempotent: re-running replaces the same ids instead of duplicating them.
Every record points at real bytes (sha256 computed here), never at remembered digests.
"""
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
KB = ROOT / "kb" / "data"
NOW = "2026-12-12T02:40:00Z"


def sha(path: str) -> str:
    return hashlib.sha256((ROOT / path).read_bytes()).hexdigest()


K74 = "kb/K74-sprint-finish-segment-structure-free-weights-irrelevant-2026-12-12.md"
CFG = "duck-rl/configs/sprint/dg1_a2r_hinge.py"
EV = "experiments/sprint-a2-phasestructure/falsifier-2026-12-12"

refs = [
    {"kind": "REPOSITORY_FILE", "path": K74, "sha256": sha(K74), "verification": "VERIFIED"},
    {"kind": "REPOSITORY_FILE", "path": CFG, "sha256": sha(CFG), "verification": "VERIFIED"},
    {"kind": "REPOSITORY_FILE", "path": f"{EV}/A_single.json", "sha256": sha(f"{EV}/A_single.json"), "verification": "VERIFIED"},
    {"kind": "REPOSITORY_FILE", "path": f"{EV}/B_finish18_sameweight.json", "sha256": sha(f"{EV}/B_finish18_sameweight.json"), "verification": "VERIFIED"},
]

P0 = "experiments/sprint-r6-p0-2026-12-12"
P0_TIME = "2026-12-12T06:48:25Z"
CEX_TIME = "2026-12-12T06:55:54Z"
switch_refs = refs + [
    {"kind": "REPOSITORY_FILE", "path": f"{P0}/{name}", "sha256": sha(f"{P0}/{name}"),
     "verification": "VERIFIED"}
    for name in ("RESULTS.md", "results.json", "diagnostic/legacy-C.json", "MANIFEST.sha256")
]

# The registered 38 ms reading is kept verbatim (the ledger's convention: the historical record
# survives, the counterexample refutes it). P0 proved the two arms carried DIFFERENT weights.
obs_switch = {
    "id": "OBS:sprint:phase-switch-policy-instance-cost",
    "type": "Observation", "schema_version": "0.2.0",
    "label": "多相位交接的策略实例切换成本：同一权重拆成两个 move 条目即付 ~38 ms",
    "recorded_at": NOW, "created_by": "agent", "origin": "CAMPAIGN",
    "superseded_by": "CEX:sprint:phase-switch-instance-cost-is-weight",
    "correction": (
        "2026-12-12 R6 P0: the two arms cited here did not carry the same weights "
        "(B = DG-11R mv_1eb43cdeffba, C = r48 mv_309871ec9f73). Matched-weight replays give "
        "C-B = 0 ms. The claim below is kept verbatim as the historically registered reading and "
        "is REFUTED by that counterexample; do not cite it."
    ),
    "source_refs": switch_refs,
    "data": {
        "statement": (
            "Same policy bytes, same program (run->finish at t>=1.8), same host (ghb-dell), same "
            "seeds 32-63: one move covering both nodes scores 2.231 s; two move entries carrying "
            "the SAME weight score 2.269 s. The ~38 ms is the cost of switching to a different "
            "policy INSTANCE, not of different weights. Therefore the earlier observation that a "
            "t>=1.8 handoff is free holds only while one policy instance spans the node; any "
            "multi-phase assembly that binds a separately trained phase move must also pay this "
            "switching cost."
        ),
        "observed_at": NOW,
        "superseded_by": "CEX:sprint:phase-switch-instance-cost-is-weight",
        "correction": (
            "2026-12-12 R6 P0: arms were weight-mixed, not same-weight; matched-weight C-B = 0 ms "
            "on both development bands."
        ),
        "source_refs": switch_refs,
    },
}

cex_switch = {
    "id": "CEX:sprint:phase-switch-instance-cost-is-weight",
    "type": "Counterexample", "schema_version": "0.2.0",
    "label": "反证：38 ms 差来自权重（DG-11R vs r48），不是策略实例拆分",
    "recorded_at": CEX_TIME, "created_by": "agent", "origin": "CAMPAIGN",
    "source_refs": [
        {"kind": "REPOSITORY_FILE", "path": f"{P0}/{name}", "sha256": sha(f"{P0}/{name}"),
         "verification": "VERIFIED"}
        for name in ("RESULTS.md", "results.json", "analyze.py", "diagnostic/legacy-C.json",
                     "freeze/R5-B.json", "diagnostic/strategy.json", "MANIFEST.sha256")
    ],
    "data": {
        "statement": (
            "R6 P0 falsifies the registered 38 ms instance-switch cost. (1) The historical C receipt "
            "(fleet ledger 2026-12-12T10:27:07+0800, sha 25a14afb...) reports moves 'run <- "
            "mv_309871ec9f73' and 'finish <- mv_309871ec9f73' = r48, while B (sha c7e02e35...) "
            "reports 'run,finish <- mv_1eb43cdeffba' = DG-11R: the pair differed by weights. "
            "(2) Replaying the surviving as-declared C strategy (both entries bound to dg11r_sc60) "
            "gives 2.231 s = B, C-B = 0.0 ms, per-seed records identical. (3) Matched pinned "
            "assemblies on two development bands (32-63 and 1264-1295), and r48 matched assemblies "
            "on the original BACK graph, all give C-B = 0.0 ms. (4) Changing only weights reproduces "
            "the gap: r48 minus DG-11R = +38.773 ms, matching the historical +38.7725 ms. Splitting "
            "identical weights into two move entries therefore shows no measurable cost in CLI "
            "0.3.87 under these tests. This does NOT establish runtime object identity or state "
            "continuity (S3/S4 remain NOT_ESTABLISHED): the policy has no memory/camera block, so "
            "the runner cache is stateless by construction here, and the tracker was NOT_READY."
        ),
        "refutes": "OBS:sprint:phase-switch-policy-instance-cost",
        "observed_at": CEX_TIME,
        "evidence_grade": "MEASURED",
        "scope": "Sprint v6, official CLI 0.3.87, local macOS arm64, t>=1.8 entry, development bands only",
        "source_refs": [
            {"kind": "REPOSITORY_FILE", "path": f"{P0}/{name}", "sha256": sha(f"{P0}/{name}"),
             "verification": "VERIFIED"}
            for name in ("RESULTS.md", "results.json", "analyze.py", "diagnostic/legacy-C.json",
                         "freeze/R5-B.json", "diagnostic/strategy.json", "MANIFEST.sha256")
        ],
    },
}

art_p0 = {
    "id": "ART:sprint-r6-p0-results-2026-12-12.md",
    "type": "EvidenceArtifact", "schema_version": "0.2.0",
    "label": ("raw evidence: experiments/sprint-r6-p0-2026-12-12/RESULTS.md "
              "(+ results.json, analyze.py, frozen inputs)"),
    "recorded_at": CEX_TIME, "created_by": "agent", "origin": "CAMPAIGN",
    "source_refs": [
        {"kind": "REPOSITORY_FILE", "path": f"{P0}/{name}", "sha256": sha(f"{P0}/{name}"),
         "verification": "VERIFIED"}
        for name in ("RESULTS.md", "results.json", "analyze.py", "MANIFEST.sha256")
    ],
    "data": {"path": f"{P0}/RESULTS.md", "sha256": sha(f"{P0}/RESULTS.md"), "verification": "VERIFIED",
             "verification_note": ("Sprint R6 P0 zero-training diagnosis: 10 official-CLI simulate "
                                   "panels (320 seed runs), no training, no submission, confirmation "
                                   "band 2002-2385 never read; recomputable offline with analyze.py "
                                   "(four negative controls under --selftest)")},
}

SOP_DOC = "kb/SOP-round-close-gpt-2026-12-12.md"

sop_art = {
    "id": "ART:SOP-round-close-gpt-2026-12-12.md",
    "type": "EvidenceArtifact", "schema_version": "0.2.0",
    "label": "SOP 卡：每轮实验收口必须以一轮 GPT 总结讨论收尾",
    "recorded_at": NOW, "created_by": "agent", "origin": "CAMPAIGN",
    "source_refs": [{"kind": "REPOSITORY_FILE", "path": SOP_DOC, "sha256": sha(SOP_DOC), "verification": "VERIFIED"}],
    "data": {"path": SOP_DOC, "sha256": sha(SOP_DOC), "verification": "VERIFIED",
             "verification_note": "written 2026-12-12 from the user's standing instruction"},
}

sop_clm = {
    "id": "CLM:sprint:round-close-requires-gpt-review",
    "type": "Claim", "schema_version": "0.2.0",
    "label": "每轮实验收口必须完成一轮 GPT 总结讨论并把裁决入册",
    "recorded_at": NOW, "created_by": "agent", "origin": "CAMPAIGN",
    "source_refs": [{"kind": "REPOSITORY_FILE", "path": SOP_DOC, "sha256": sha(SOP_DOC), "verification": "VERIFIED"}],
    "data": {
        "statement": (
            "Every experiment round that produced new measured readings (including arms invalidated by "
            "SIGTERM, CPU fallback, label conflict or seed-band contamination) must be closed with one "
            "GPT summary/review round whose verdict is recorded verbatim and registered in the knowledge "
            "base; a round without a registered GPT verdict artifact is not closed."
        ),
        "scope": "process rule for this campaign's experiment rounds (all challenges)",
        "evidence_level": "EXPLORATORY",
        "limitations": (
            "Enforced procedurally (checklist + sweep), not by an automated gate; the check is a human "
            "review step at round close. GPT is not an independent experimental evidence source, so the "
            "verdict is a method review, not a measurement."
        ),
    },
}

art = {
    "id": "ART:K74-sprint-finish-segment-structure-free-weights-irrelevant-2026-12-12.md",
    "type": "EvidenceArtifact", "schema_version": "0.2.0",
    "label": "raw evidence: kb/K74-sprint-finish-segment-structure-free-weights-irrelevant-2026-12-12.md",
    "recorded_at": NOW, "created_by": "agent", "origin": "CAMPAIGN",
    "source_refs": refs,
    "data": {"path": K74, "sha256": sha(K74), "verification": "VERIFIED",
             "verification_note": "K74 historical panels plus the R6 P0 correction in " + P0 + "/RESULTS.md"},
}

obs_struct = {
    "id": "OBS:sprint:finish-phase-handoff-free-same-weight",
    "type": "Observation", "schema_version": "0.2.0",
    "label": "零训练对照：drive→finish@1.8 交接在我方最好权重上也免费（+2 ms，舍入级）",
    "recorded_at": NOW, "created_by": "agent", "origin": "CAMPAIGN",
    "source_refs": refs,
    "data": {
        "statement": (
            "Official CLI simulate sprint on ghb-dell, seeds 32-63, identical policy bytes for both "
            "nodes: single-node DG-11R program scored 2.229 s (32/32 finished, 22 falls); the same "
            "weight bound to a drive->finish node entry at t>=1.8 scored 2.231 s (32/32 finished, "
            "19 falls). Only 8/32 seeds differ, each by 0.01 s (rounding). The phase handoff at "
            "t>=1.8 therefore costs nothing; the known 0.07 s / 12-seed penalty applies only to "
            "entries at t>=0.3."
        ),
        "observed_at": NOW, "source_refs": refs,
    },
}

obs_fals = {
    "id": "OBS:sprint:finish-weight-assignment-irrelevant",
    "type": "Observation", "schema_version": "0.2.0",
    "label": "伪证器取负分支：九个既有 finish 权重的装配全部落在 2.270–2.277（极差 7 ms）",
    "recorded_at": NOW, "created_by": "agent", "origin": "CAMPAIGN",
    "source_refs": refs,
    "data": {
        "statement": (
            "Pre-registered cheap falsifier for DG-1 (assemble drive=r48 with nine different existing "
            "weights bound to the finish node; official CLI; ghb-dell; seeds 8-39): results "
            "2.270/2.273/2.273/2.273/2.274/2.274/2.275/2.276/2.277 s, median finish_t 2.285-2.295 s, "
            "all 32/32 finished, falls 12-21. The finish segment is therefore NOT a node-assignment "
            "problem: no existing move holds a materially better post-1.8 s behaviour. Recorded as "
            "negative knowledge; no further budget is spent on swapping an existing move into finish."
        ),
        "observed_at": NOW, "source_refs": refs,
    },
}

exp = {
    "id": "EXP:sprint:dg1-a2r-finish-handoff",
    "type": "Experiment", "schema_version": "0.2.0",
    "label": "DG-1 A2R：在交接分布上训练 finish 节点（hinge 配方），检验 1.8 s→线能否不减速",
    "recorded_at": NOW, "created_by": "agent", "origin": "CAMPAIGN",
    "source_refs": refs,
    "data": {
        "purpose": (
            "The ~65 ms champion gap sits in the 1.8-2.2 s line-entry segment (K70); structure is free "
            "and weight assignment is irrelevant (this run's two observations), so the only remaining "
            "lever inside this basin is training a finish move on the handoff state distribution so it "
            "holds speed to the line."
        ),
        "design_kind": (
            "single-variable arm: trained node = finish (programs/sprint-a2-deploy.json), warm start = "
            "r48 weights, ENV start='handoff' with home/banks/a2-finish-handoff.json (t=1.8, "
            "x~3.2-3.37 m), reward = r48's own hinge recipe (configs/sprint/sn_chain_hinge.py: w_prog=3.0, "
            "forward clip 2.5, w_smooth=0.1, w_fast=40, fast_q=2.35), MLX learner, seed 1204, 30 min."
        ),
        "arms": [
            {"name": "control", "what": "SAME-STRUCTURE control: drive(r48)+finish(r48) as two move entries, "
                                       "official CLI on the comparison band 8-39 (the untouched confirmation band "
                                       "2002-2385 stays reserved for a final one-shot; 472-855 is deprecated per K73)",
             "result": "2.274 s, median finish_t 2.290 s, 32/32 finished (2026-12-12)"},
            {"name": "A2R", "what": "drive(r48)+finish(A2R) assembly, best checkpoint by in-loop TS on 100-115 "
                                    "(the baseline recipe's band; disjoint from DG-14's 32-63 and A2/A3's 456-471)"},
        ],
        "primary_endpoint": (
            "official CLI simulate sprint on the COMPARISON band 8-39: the CLI's own headline (best half of 32 "
            "seeds; the official-shaped analogue of DG-1's best-12-of-24 over 24-seed chunks) of the assembled "
            "strategy, paired against the SAME-STRUCTURE control assembly, plus the full rank comparison, the "
            "median of per-seed deltas, and the finish dwell median(finish_t) - 1.8 s. The confirmation band "
            "2002-2385 is NOT used here; it is reserved for a final one-shot."
        ),
        "success_criteria": (
            "FIVE gates, all of them must hold (a tail-only gain is a shape artifact, not progress): "
            "(1) the CLI headline (best half of 32) is at least 20 ms better than the r48/r48 control; "
            "(2) the paired per-seed CI lower bound on the GAIN scale is >= -20 ms; (3) the finish dwell "
            "(median finish_t - 1.8 s) is shorter; (4) the median of the per-seed deltas improves "
            "(distribution-wide shift); (5) the all-rank paired comparison is reported and does not show "
            "the gain concentrated in the fast tail only. Training-side ret/success/metric@end are NOT "
            "gates (they stayed perfect while a deployed assembly lost 0.8 s, K70 section 5)."
        ),
        "stop_criteria": (
            "SIGTERM or CPU-learner fallback (train_s != ~1800 s, or 'MLX learner failed' > 0) invalidates "
            "the arm and it is re-run, not reported as a null. If the arm completes at full dose and the "
            "assembled gain is < 20 ms with the dwell unchanged, the finish segment is not reachable with "
            "this reward/initialiser and the next candidate is a different donor/curriculum."
        ),
    },
}

hyp = {
    "id": "HYP:sprint:finish-phase-speed-hold",
    "type": "Hypothesis", "schema_version": "0.2.0",
    "label": "进线段 1.8 s→线不减速是可学的（交接分布上的 finish move 训练可达）",
    "recorded_at": NOW, "created_by": "agent", "origin": "CAMPAIGN",
    "source_refs": refs,
    "data": {
        "statement": (
            "A finish move trained on the handoff state distribution with r48's own hinge recipe can learn "
            "to hold speed from 1.8 s to the line, closing part of the ~65 ms line-entry deficit that "
            "K70 measured (r48 decelerates 2.501->2.450 m/s over 1.8-2.18 s; the leader holds "
            "2.696->2.784 m/s)."
        ),
        "prediction": (
            "assembled drive(r48)->finish(A2R) scores >= 20 ms better than the r48/r48 control on seeds "
            "8-39, with a shorter finish dwell."
        ),
        "falsifier": (
            "A2R completes at full dose (train_s ~1800 s, zero MLX learner failures) and the assembled "
            "gain is < 20 ms with the finish dwell unchanged => the deficit is not reachable with this "
            "reward/initialiser; move to a different donor/curriculum rather than another node."
        ),
        "status": "TESTING",
    },
}


# ---- DG-14 final verdict (2026-12-12 10:49 search finished) ----
DG14_EV = "duck-rl/kb/evidence/dg14-blackbox-es-2026-12-12"
K73 = "kb/K73-sprint-dg14-black-box-search-and-arm-settlement-2026-12-12.md"
dg14_refs = [
    {"kind": "REPOSITORY_FILE", "path": f"{DG14_EV}/search2.jsonl",
     "sha256": sha(f"{DG14_EV}/search2.jsonl"), "verification": "VERIFIED"},
    {"kind": "REPOSITORY_FILE", "path": f"{DG14_EV}/search2.log",
     "sha256": sha(f"{DG14_EV}/search2.log"), "verification": "VERIFIED"},
    {"kind": "REPOSITORY_FILE", "path": f"{DG14_EV}/summary.json",
     "sha256": sha(f"{DG14_EV}/summary.json"), "verification": "VERIFIED"},
    {"kind": "REPOSITORY_FILE", "path": K73, "sha256": sha(K73), "verification": "VERIFIED"},
]

obs_dg14 = {
    "id": "OBS:sprint:dg14-final-verdict",
    "type": "Observation", "schema_version": "0.2.0",
    "label": "DG-14 黑盒 ES 跑满 150 代 / 4774 次评估：最大增益 4.2 ms，门是 10 ms ⇒ SEARCH_NEGATIVE_AT_BUDGET",
    "recorded_at": NOW, "created_by": "agent", "origin": "CAMPAIGN",
    "source_refs": dg14_refs,
    "data": {
        "statement": (
            "The DG-14 black-box ES search over theta finished on ghb-win at 2026-12-12 10:49 after 150 "
            "generations, 4774 evaluations and 10795 s. Dev band 32-63, best16 fitness: base 2.2287 s; the "
            "best of all generations was 2.2244 s at gen 118, i.e. a 4.2 ms gain, while the pre-registered "
            "G04 gate required >= 10 ms (best <= 2.2187 s). Zero of the 4774 candidates met the 10 ms gate "
            "and only 4 were faster than the base at all. The evaluation is deterministic per seed (the same "
            "policy bytes reproduce bit-for-bit; 32/32 identical across hosts), so this is an exact count "
            "rather than a noise-limited sample. The sigma recorded per generation (0.0425-0.0900) is the ES "
            "MUTATION STEP, not a measurement noise floor (dg14_es.py: the step is centre +/- sigma*scale*z, "
            "and the search itself resolved a 4.25 ms gain). Verdict: SEARCH_NEGATIVE_AT_BUDGET -- a negative "
            "result inside the protocol, which does not falsify the lever family and does not become "
            "NOT_EVALUABLE; no re-run (pre-registered rule for a <10 ms outcome)."
        ),
        "observed_at": NOW, "source_refs": dg14_refs,
    },
}

# ---- retraction of the two-variable A2R arm (LR schedule confound) ----
obs_retract = {
    "id": "OBS:sprint:dg1-a2r-first-arm-two-variable-retracted",
    "type": "Observation", "schema_version": "0.2.0",
    "label": "撤回：11:0x 的 A2R 首跑是双变量臂（固定 LR），读数不作 DG-1 证据",
    "recorded_at": NOW, "created_by": "agent", "origin": "CAMPAIGN",
    "source_refs": [
        {"kind": "REPOSITORY_FILE", "path": CFG, "sha256": sha(CFG), "verification": "VERIFIED"},
        {"kind": "REPOSITORY_FILE", "path": K74, "sha256": sha(K74), "verification": "VERIFIED"},
    ],
    "data": {
        "statement": (
            "The first A2R arm (2026-12-12 ~11:0x, pids 74076/74177) ran with LR_FIXED=1e-4 and no "
            "DESIRED_KL, while r48's recipe is DESIRED_KL=0.01 with LR_FIXED=None (KL-adaptive). DG-1 "
            "pre-registration requires A2R to inherit all of r48's recipe (params AND DESIRED_KL) and vary "
            "only the trained node and the bank, and names the fixed LR as one of A3's confounds. That arm "
            "therefore varied two things (node + actor LR schedule) and its readings cannot decide DG-1: a "
            "null could be the LR confound and a gain could be the LR. It was terminated at ~26 min, its log "
            "kept as duck-rl/logs/dg1_a2r_hinge.lr-fixed-confound.log and its export and run directory "
            "renamed *.RETRACTED-lr-fixed-confound. The arm was re-run in full with LR_FIXED=None and "
            "DESIRED_KL=0.01 (learner knobs now byte-identical to r48's recipe, reward params equal)."
        ),
        "observed_at": NOW,
        "source_refs": [
            {"kind": "REPOSITORY_FILE", "path": CFG, "sha256": sha(CFG), "verification": "VERIFIED"},
            {"kind": "REPOSITORY_FILE", "path": K74, "sha256": sha(K74), "verification": "VERIFIED"},
        ],
    },
}

# ---- SOP §3 入册缺口：GPT 裁决原文必须以 origin=EXTERNAL 登记；r3 与 NBPLAN-1 缺 ART ----
GPT_REFS = [
    ("ART:GPT-DG14-REVIEW-R1", "kb/external/gpt-dg14-review-r1.raw.md",
     "GPT DG-14 方法论咨询第 1 轮原文（协议与预注册审查）"),
    ("ART:sprint:gpt-dg14-review-r2", "kb/external/gpt-dg14-review-r2.raw.md",
     "GPT DG-14 方法论咨询第 2 轮原文（实验设计与归因分级）"),
    ("ART:sprint:gpt-dg14-review-r3", "kb/external/gpt-dg14-review-r3.raw.md",
     "GPT DG-14 方法论咨询第 3 轮原文（早停口径与 Q3/Q5/Q6/Q7 裁决）"),
    ("ART:sprint:gpt-dg14-review-r4", "kb/external/gpt-dg14-review-r4.raw.md",
     "GPT DG-14 方法论咨询第 4 轮原文（归因框架：保留框架、重建归因层）"),
    ("ART:gpt-ppo-ruling-2026-12-11", "kb/external/gpt-ppo-ruling-2026-12-11.raw.md",
     "GPT PPO 路线裁决原文（2026-12-11）"),
    ("ART:sprint:notebooklm-plan-gpt-verdict-v1-2026-12-12",
     "duck-rl/docs/notebooklm-plan-gpt-verdict-v1-2026-12-12.md",
     "GPT NotebookLM 接入定位与门禁裁决原文（NBPLAN-1，GO_WITH_GATES）"),
]


def gpt_art(eid: str, path: str, label: str) -> dict:
    ref = {"kind": "REPOSITORY_FILE", "path": path, "sha256": sha(path), "verification": "VERIFIED"}
    return {
        "id": eid,
        "type": "EvidenceArtifact", "schema_version": "0.2.0",
        "label": label,
        "recorded_at": NOW, "created_by": "agent",
        # SOP §3: the raw GPT verdict is an EXTERNAL artifact; origin=NATIVE would claim we
        # authored it. The evidence level stays CROSS_MODEL_CHALLENGED (it is a method
        # review by another model, not an independent experimental measurement).
        "origin": "EXTERNAL",
        "source_refs": [ref],
        "data": {"path": path, "sha256": sha(path), "verification": "VERIFIED",
                 "evidence_level": "CROSS_MODEL_CHALLENGED",
                 "verification_note": ("verbatim GPT verdict text; registered as EXTERNAL per "
                                       "kb/SOP-round-close-gpt-2026-12-12.md §3. GPT is a method "
                                       "review, not an independent experimental evidence source.")},
    }


def upsert(path: Path, records: list[dict]) -> None:
    existing = [json.loads(l) for l in path.read_text().splitlines() if l.strip()] if path.exists() else []
    by_id = {r["id"]: r for r in existing}
    for r in records:
        old = by_id.get(r["id"])
        if old:
            old_refs = {s.get("path"): s.get("sha256") for s in old.get("source_refs") or []}
            new_refs = {s.get("path"): s.get("sha256") for s in r.get("source_refs") or []}
            drifted = {p: (old_refs[p], new_refs[p]) for p in new_refs
                       if p in old_refs and old_refs[p] != new_refs[p]}
            if drifted:
                print(f"WARNING {r['id']}: referenced bytes changed since registration: {drifted} "
                      f"-> re-anchoring; confirm the statement still describes the new bytes.")
        by_id[r["id"]] = r
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        for r in by_id.values():
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")
    print(f"{path.name}: {len(existing)} -> {len(by_id)} records")


def upsert_relations(records: list[dict]) -> None:
    path = KB / "relations.jsonl"
    existing = [json.loads(l) for l in path.read_text().splitlines() if l.strip()] if path.exists() else []
    seen = {(r["from"], r["relation"], r["to"]) for r in existing}
    added = 0
    for r in records:
        key = (r["from"], r["relation"], r["to"])
        if key not in seen:
            existing.append(r)
            seen.add(key)
            added += 1
    with open(path, "w", encoding="utf-8") as fh:
        for r in existing:
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")
    print(f"relations.jsonl: +{added} (total {len(existing)})")


upsert(KB / "knowledge.jsonl", [art, sop_art, sop_clm, obs_struct, obs_fals, obs_switch, cex_switch,
                                     art_p0, obs_dg14, obs_retract, exp, hyp]
                            + [gpt_art(*x) for x in GPT_REFS])
upsert_relations([
    {"from": "EXP:sprint:dg1-a2r-finish-handoff", "relation": "TESTED_BY", "to": "HYP:sprint:finish-phase-speed-hold"},
    {"from": "CLM:sprint:round-close-requires-gpt-review", "relation": "DEPENDS_ON", "to": "ART:SOP-round-close-gpt-2026-12-12.md"},
    {"from": "OBS:sprint:finish-phase-handoff-free-same-weight", "relation": "SUPPORTS", "to": "HYP:sprint:finish-phase-speed-hold"},
    {"from": "OBS:sprint:finish-weight-assignment-irrelevant", "relation": "SUPPORTS", "to": "HYP:sprint:finish-phase-speed-hold"},
    {"from": "CEX:sprint:phase-switch-instance-cost-is-weight", "relation": "REFUTES", "to": "OBS:sprint:phase-switch-policy-instance-cost"},
    {"from": "CEX:sprint:phase-switch-instance-cost-is-weight", "relation": "SUPERSEDES", "to": "OBS:sprint:phase-switch-policy-instance-cost"},
    {"from": "CEX:sprint:phase-switch-instance-cost-is-weight", "relation": "SUPPORTS", "to": "ART:sprint-r6-p0-results-2026-12-12.md"},
    {"from": "EXP:sprint:dg1-a2r-finish-handoff", "relation": "YIELDS_KNOWLEDGE", "to": "ART:K74-sprint-finish-segment-structure-free-weights-irrelevant-2026-12-12.md"},
    {"from": "OBS:sprint:dg14-final-verdict", "relation": "SUPPORTS", "to": "ART:K74-sprint-finish-segment-structure-free-weights-irrelevant-2026-12-12.md"},
    {"from": "OBS:sprint:dg1-a2r-first-arm-two-variable-retracted", "relation": "REVISES", "to": "EXP:sprint:dg1-a2r-finish-handoff"},
    {"from": "ART:sprint:gpt-dg14-review-r3", "relation": "SUPPORTS", "to": "OBS:sprint:dg14-final-verdict"},
    {"from": "ART:sprint:gpt-dg14-review-r4", "relation": "SUPPORTS", "to": "OBS:sprint:dg14-final-verdict"},
    {"from": "ART:sprint:notebooklm-plan-gpt-verdict-v1-2026-12-12", "relation": "SUPPORTS", "to": "CLM:sprint:round-close-requires-gpt-review"},
])
print("registered")
