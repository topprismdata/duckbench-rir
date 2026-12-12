#!/usr/bin/env python3
"""Register the 2026-12-12 wheel r37 round (K75) into the knowledge registry.

Idempotent by id: re-running replaces the same ids instead of duplicating them, and it
APPENDS only the records it owns (it never rewrites another record's bytes).
Every reference points at real bytes (sha256 computed here), never at remembered digests.

Content (K75):
  - the frozen-gate pass (G2, seeds 8-39, reference bg_212) and its parallel registrations
  - the dual-reference second leg, the G3 H pool and the G3 F pool, all against the E0
    matched-step reference (the rebuilt E0: same recipe, same code, verified curve-identical
    to the original E0)
  - the runtime source-drift audit: the bytes differ in three files, every difference is
    inert on the baseline path, and the rebuild reproduces the original E0's curve step for
    step => the ORIGINAL E0 is a valid control (this retracts an earlier reading)
  - the F-pool direction-gate FAIL and the GPT round-close debt (SOP §1/§4)
"""
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
KB = ROOT / "kb" / "data"
NOW = "2026-12-12T21:05:00+08:00"  # README 纪律 5: new rows carry an explicit offset

R37 = "r37_wheel_theta"
PANELS = f"{R37}/g3-panels"
EVID = f"{R37}/evidence"
K75 = "kb/K75-wheel-r37-chain-frozen-gate-pass-and-dual-reference-2026-12-12.md"


def sha(path: str) -> str:
    return hashlib.sha256((ROOT / path).read_bytes()).hexdigest()


def ref(path: str, note: str | None = None) -> dict:
    out = {"kind": "REPOSITORY_FILE", "path": path, "sha256": sha(path), "verification": "VERIFIED"}
    if note:
        out["note"] = note
    return out


def art(eid: str, path: str, label: str, note: str | None = None) -> dict:
    return {
        "id": eid,
        "type": "EvidenceArtifact", "schema_version": "0.2.0",
        "label": label,
        "recorded_at": NOW, "created_by": "agent", "origin": "CAMPAIGN",
        "source_refs": [ref(path)],
        "data": {"path": path, "sha256": sha(path), "verification": "VERIFIED",
                 "verification_note": note or "raw evidence file; digest computed at registration"},
    }


# ---------------------------------------------------------------- references
k75_refs = [
    ref(K75),
    ref(f"{R37}/E1E2-CHAIN-RESULT.md"),
    ref(f"{PANELS}/paired_stats.json",
        "paired statistics recomputed from the raw CLI panel JSONs by g3_stats.py "
        "(t quantile from g3_panels.t_ppf; scipy value kept as a labelled cross-check)"),
    ref(f"{R37}/g3_stats.py"),
    ref(f"{R37}/g3_panels.py"),
    ref(f"{EVID}/runtime_drift_audit.json",
        "runtime source drift audit: which files differ, whether the drift is behavioural, "
        "and whether the rebuilt E0 reproduces the original E0's training curve"),
    ref(f"{EVID}/runtime_drift_audit.py"),
]

leg_files = {
    "s-g2-frozen": ("leg-s-g2-frozen/candidate-e2_endpoint.json", "leg-s-g2-frozen/reference-bg_212.json"),
    "s-e0r": ("leg-s-e0r/candidate-e2_endpoint.json", "leg-s-e0r/reference-e0_rebuild.json"),
    "h-e0r": ("leg-h-e0r/candidate-e2_endpoint.json", "leg-h-e0r/reference-e0_rebuild.json"),
    "f-e0r": ("leg-f-e0r/candidate-e2_endpoint.json", "leg-f-e0r/reference-e0_rebuild.json"),
}


def leg_refs(leg: str) -> list[dict]:
    c, r = leg_files[leg]
    return [ref(f"{PANELS}/{c}"), ref(f"{PANELS}/{r}")]


leg_stats = {
    "s-g2-frozen": {"n": 32, "mean": -0.116875, "t": [-0.2010, -0.0327], "b": [-0.2044, -0.0481],
                    "faster": 27, "dnf_c": [], "dnf_r": [], "excl": None,
                    "cand_result": 5.211, "ref_result": 5.281, "best_k_delta": -0.07},
    "s-e0r": {"n": 32, "mean": -0.06875, "t": [-0.1238, -0.0137], "b": [-0.1200, -0.0175],
              "faster": 24, "dnf_c": [], "dnf_r": [], "excl": None,
              "cand_result": 5.211, "ref_result": 5.313, "best_k_delta": -0.10125},
    "h-e0r": {"n": 64, "mean": -0.359375, "t": [-0.7681, 0.0494], "b": [-0.8144, -0.0456],
              "faster": 47, "dnf_c": [], "dnf_r": [130], "excl": -0.209841,
              "cand_result": 5.170, "ref_result": 5.311, "best_k_delta": -0.14125},
    "f-e0r": {"n": 64, "mean": 0.24625, "t": [-0.2783, 0.7708], "b": [-0.2400, 0.7887],
              "faster": 40, "dnf_c": [287, 309], "dnf_r": [262], "excl": 0.381270,
              "cand_result": 5.251, "ref_result": 5.338, "best_k_delta": -0.0875},
}

# ---------------------------------------------------------------- entities
scp_gate = {
    "id": "SCP:wheel:r37-frozen-gate",
    "type": "Scope", "schema_version": "0.2.0",
    "label": "wheel r37 冻结门口径（S 8-39 判定 + H 128-191 / F 256-319 方向门）",
    "recorded_at": NOW, "created_by": "agent", "origin": "CAMPAIGN",
    "source_refs": [ref(f"{R37}/P0-FREEZE.md")],
    "data": {
        "task_ref": "TASK:duckbench:wheel:v2",
        "conditions": (
            "kit 1.31.2 / official CLI 0.3.87; decision metric = deterministic local eval. "
            "S 8-39 (32 seeds, best-16-of-32, DNF = 15 s) is the G2 verdict pool: paired per-seed "
            "mean delta <= -0.084 s AND paired-t 95% CI upper < 0; best-16 gap reported separately "
            "and never used as a verdict. H 128-191 (64, best-32-of-64) and F 256-319 (64, "
            "best-32-of-64) are the G3 direction gates (mean delta < 0) with full DNF disclosure; "
            "G3 runs H -> F -> TS in that fixed order and F may not be visited before H passes. "
            "TS 100-115 is the development/selection pool and the end-of-campaign regression check, "
            "never a score. Reference for the G3 legs = the E0 matched-step checkpoint."
        ),
        "seed_bands": {"g2_gate": "8-39", "g3_h": "128-191", "g3_f": "256-319", "ts": "100-115"},
        "source_refs": [ref(f"{R37}/P0-FREEZE.md")],
    },
}

exp_chain = {
    "id": "EXP:wheel:r37-chain",
    "type": "Experiment", "schema_version": "0.2.0",
    "label": "Wheel r37 E1/E2 θ-chain + 冻结门 G2 + 双参照第二腿 + G3 H/F 池",
    "recorded_at": NOW, "created_by": "agent", "origin": "CAMPAIGN",
    "source_refs": k75_refs,
    "data": {
        "purpose": (
            "Train the E1/E2 theta-chain on wheel from the frozen baseline, then evaluate the "
            "single pre-registered G2 candidate on the frozen gate pool, report the dual-reference "
            "second leg, and run the G3 generalization legs (H then F, then the TS regression check) "
            "against the E0 matched-step reference."
        ),
        "design_kind": "chain_with_frozen_gate",
        "arms": ["r37_wheel_chain (ckpt-75005952, G2 candidate)",
                 "ckpt-41500672 (old-rule select-best, parallel registration)",
                 "ckpt-25755648 (§6.5 robustness-gate winner, parallel registration)",
                 "E0 matched-step reference (rebuilt r37_wheel_e0_rebuild ckpt-75005952; the "
                 "original r37_wheel_e0 gives per-seed identical numbers)"],
        "primary_endpoint": "MET:wheel:best-half:v1",
        "success_criteria": (
            "G2 (S 8-39, reference bg_212 5.2812 s): paired per-seed mean delta <= -0.084 s AND "
            "paired-t 95% CI upper < 0. G3 H (128-191) and F (256-319): direction gate mean delta < 0 "
            "against the E0 matched-step reference, with full DNF disclosure."
        ),
        "stop_criteria": (
            "Pre-registered candidate only; no re-selection on the gate pool; TS 100-115 may not "
            "be used to choose the candidate; F may not be visited before H passes; an F result may "
            "not be used to retune and then be re-called an independent confirmation."
        ),
        "source_refs": k75_refs,
    },
}

run_chain = {
    "id": "RUN:wheel:r37-chain",
    "type": "TrainingRun", "schema_version": "0.2.0",
    "label": "wheel r37 E1/E2 theta chain (r37_wheel_chain)",
    "recorded_at": NOW, "created_by": "agent", "origin": "CAMPAIGN",
    "source_refs": [ref(f"{R37}/E1E2-CHAIN-RESULT.md")],
    "data": {
        "run_key": "r37_wheel_chain",
        "train_seed": 741,
        "started_at": "2026-12-12T10:10:31Z",
        "termination_reason": "steps",
        "actual_steps": 75005952,
        "effective_parameters": {
            "config": "configs/wheel/theta_chain.py",
            "init": "submissions/r17_w741/ckpt.pt",
            "train_s": 4930.7,
            "sps": 15212,
            "ts_evals": 99,
            "ledger_run": "30763-1797070231916 (4980.3 s charged)",
        },
        "source_refs": [ref(f"{R37}/E1E2-CHAIN-RESULT.md")],
    },
}

run_e0_rebuild = {
    "id": "RUN:wheel:r37-e0-rebuild",
    "type": "TrainingRun", "schema_version": "0.2.0",
    "label": "wheel r37 E0 rebuild (same recipe, same code as the chain clone) - the matched-step reference",
    "recorded_at": NOW, "created_by": "agent", "origin": "CAMPAIGN",
    "source_refs": [ref(f"{EVID}/runtime_drift_audit.json"), ref(f"{R37}/E1E2-CHAIN-RESULT.md")],
    "data": {
        "run_key": "r37_wheel_e0_rebuild",
        "train_seed": 741,
        "started_at": "2026-12-12T12:25:20Z",
        "termination_reason": "sigterm",
        "actual_steps": 75153408,
        "effective_parameters": {
            "config": "configs/wheel/baseline.py (default path, no curriculum)",
            "init": "submissions/r17_w741/ckpt.pt",
            "recipe": "sha256:c433ff2231dc264a",
            "charged_s": 4981.9,
            "ckpts": 300,
            "ts_evals": 99,
            "learner": "mlx (fallback null)",
            "stop": "watcher kill at the first stable checkpoint >= 75,000,000 steps",
            "ledger_run": "71819-1797078320887",
            "train_s": None,
            "train_s_gap": ("the kit does not backfill train_s on a watcher-killed run; the dose is "
                            "evidenced instead by the charged seconds, the step count and the "
                            "checkpoint grid, and the curve identity against the original E0"),
            "matched_step_checkpoint": "ckpt-75005952 (the chain endpoint's exact step count)",
        },
        "source_refs": [ref(f"{EVID}/runtime_drift_audit.json"), ref(f"{R37}/E1E2-CHAIN-RESULT.md")],
    },
}

run_e0_original = {
    "id": "RUN:wheel:r37-e0-original",
    "type": "TrainingRun", "schema_version": "0.2.0",
    "label": "wheel r37 E0 (original run, different clone and a different code generation)",
    "recorded_at": NOW, "created_by": "agent", "origin": "CAMPAIGN",
    "source_refs": [ref(f"{R37}/E0-ACCEPTANCE.md"), ref(f"{EVID}/runtime_drift_audit.json")],
    "data": {
        "run_key": "r37_wheel_e0",
        "train_seed": 741,
        "started_at": "2026-12-08T00:00:00Z",
        "termination_reason": "sigterm",
        "actual_steps": 75235328,
        "effective_parameters": {
            "config": "configs/wheel/baseline.py (default path, no curriculum)",
            "init": "submissions/r17_w741/ckpt.pt",
            "sps": 18098,
            "ckpts": 301,
            "ts_evals": 86,
            "clone": "/Users/guohongbin/1-Projects/duckbench-rir (not the campaign clone)",
            "select_best_checkpoint": "ckpt-51257344 (5.2525 s, 15/16) - NOT the matched-step item",
            "matched_step_checkpoint": "ckpt-75005952 (5.36 s, 16/16) - the reference used in the legs",
        },
        "validity": (
            "VALID as the matched-step reference: the three runtime files whose bytes differ are "
            "inert on the baseline path (audited hunk by hunk), and a rebuild of the same recipe "
            "under the campaign clone's code reproduces this run's ts_eval curve step for step "
            "(35/35 common steps identical, max |delta| = 0.0; same select-best ckpt-51257344 with "
            "the same 5.2525 s reading). The two references also give per-seed identical panel "
            "numbers in every leg."
        ),
        "source_refs": [ref(f"{R37}/E0-ACCEPTANCE.md"), ref(f"{EVID}/runtime_drift_audit.json")],
    },
}


def ev(leg: str, eid: str, label: str, role: str, note: str) -> dict:
    s = leg_stats[leg]
    refs = leg_refs(leg)
    return {
        "id": eid, "type": "EvaluationRun", "schema_version": "0.2.0", "label": label,
        "recorded_at": NOW, "created_by": "agent", "origin": "CAMPAIGN",
        "source_refs": refs,
        "data": {
            "run_key": f"see the panel files ({s['cand_result']} s candidate vs {s['ref_result']} s reference)",
            "evaluation_role": role,
            "sample_count": s["n"],
            "valid_count": s["n"] - len(s["dnf_c"]),
            "execution_status": "ok",
            "evaluator_version": "duckbench CLI 0.3.87 / kit 1.31.2",
            "note": note,
            "source_refs": refs,
        },
    }


def res(leg: str, eid: str, label: str, verdict: str, extra: dict | None = None) -> dict:
    s = leg_stats[leg]
    refs = leg_refs(leg)
    data = {
        "value": s["mean"],
        "unit": "s",
        "n_total": s["n"],
        "n_valid": s["n"] - len(s["dnf_c"]),
        "verification_status": "VERIFIED",
        "statistic": "paired per-seed delta (candidate - reference), DNF = 15 s",
        "mean_delta": s["mean"],
        "t95ci": s["t"],
        "boot95ci": s["b"],
        "cand_faster": s["faster"],
        "cand_slower": s["n"] - s["faster"] - len(s["dnf_c"]) - len(s["dnf_r"]),
        "dnf_candidate_seeds": s["dnf_c"],
        "dnf_reference_seeds": s["dnf_r"],
        "mean_delta_excluding_ref_dnf": s["excl"],
        "best_k_delta": s["best_k_delta"],
        "verdict": verdict,
        "source_refs": refs,
    }
    if extra:
        data.update(extra)
    return {
        "id": eid, "type": "MetricResult", "schema_version": "0.2.0", "label": label,
        "recorded_at": NOW, "created_by": "agent", "origin": "CAMPAIGN",
        "source_refs": refs, "data": data,
    }


ev_g2 = ev("s-g2-frozen", "EV:wheel:r37:g2-s839",
           "wheel r37 G2 frozen gate panel (candidate ckpt-75005952 vs bg_212, seeds 8-39)",
           "frozen_gate_s8_39",
           "the frozen gate leg; the same candidate re-evaluated in an independent CLI session "
           "(run 20261212-123924-2b0672) gave per-seed identical values")
ev_second = ev("s-e0r", "EV:wheel:r37:e0-second-leg-s839",
               "wheel r37 dual-reference second leg (E2 vs E0 matched-step reference, seeds 8-39)",
               "dual_reference_second_leg_s8_39",
               "reported in parallel with the gate leg, not a verdict pool")
ev_h = ev("h-e0r", "EV:wheel:r37:g3-h128-191",
          "wheel r37 G3 H pool leg (E2 vs E0 matched-step reference, seeds 128-191)",
          "g3_h_pool_128_191", "G3 first leg: H 128-191, best-32-of-64")
ev_f = ev("f-e0r", "EV:wheel:r37:g3-f256-319",
          "wheel r37 G3 F pool leg (E2 vs E0 matched-step reference, seeds 256-319)",
          "g3_f_pool_256_319",
          "G3 second leg: visited only because H passed; the reference DNFs on seed 262, the "
          "candidate on seeds 287 and 309")

res_g2 = res("s-g2-frozen", "RES:wheel:r37:g2-delta",
             "wheel r37 G2 paired delta vs bg_212 = -0.1169 s (CI upper -0.0327) -> PASS",
             "PASS (|mean delta| >= 0.084 s AND 95% CI upper < 0)",
             {"dnf": "none on either side", "best16_gap": -0.0700})
res_second = res("s-e0r", "RES:wheel:r37:e0-second-leg-delta",
                 "wheel r37 second leg vs the E0 matched-step reference = -0.0688 s "
                 "(both CIs exclude 0, but below the 0.084 s bar)",
                 "direction correct, |mean delta| < 0.084 s => below the material bar; reported "
                 "in parallel with the frozen gate leg, no separate verdict")
res_h = res("h-e0r", "RES:wheel:r37:g3-h-delta",
            "wheel r37 G3 H pool delta vs the E0 matched-step reference = -0.3594 s "
            "(direction gate PASS; t-CI includes 0)",
            "PASS (direction gate: mean delta < 0)",
            {"dnf": "reference seed 130 DNF (15 s), contributing -0.1528 s to the mean; excluding "
                    "that seed the mean delta is -0.2098 s",
             "interval_disagreement": "the paired-t 95% CI includes 0 while the bootstrap 95% CI "
                                      "does not; both readings are reported side by side"})
res_f = res("f-e0r", "RES:wheel:r37:g3-f-delta",
            "wheel r37 G3 F pool delta vs the E0 matched-step reference = +0.2463 s "
            "(direction gate FAIL)",
            "FAIL (direction gate: mean delta < 0 is not met; the candidate is SLOWER on the F pool)",
            {"dnf": "candidate DNF on seeds 287 and 309, reference DNF on seed 262; excluding the "
                    "reference DNF the mean delta is +0.3813 s",
             "best_k_delta_note": "the best-32-of-64 gap is -0.0875 s, i.e. the tail-selected "
                                  "statistic improves while the mean gets worse - the same shape as "
                                  "the TS end-check"})

obs_drift = {
    "id": "OBS:wheel:r37:runtime-source-drift",
    "type": "Observation", "schema_version": "0.2.0",
    "label": "E0 与链的运行时源码三文件字节不同但对 baseline 路径惰性；重建逐位复现原始 E0 曲线 ⇒ 原始 E0 是有效对照",
    "recorded_at": NOW, "created_by": "agent", "origin": "CAMPAIGN",
    "source_refs": [ref(f"{EVID}/runtime_drift_audit.json"), ref(f"{EVID}/runtime_drift_audit.py")],
    "data": {
        "statement": (
            "The runtime source of the original E0 run and of the r37 chain differs in exactly three "
            "of the 66 files both kit_files.json manifests record (63 are byte-identical; the 55 "
            "tools/* files that only the chain manifest lists were added later and are not a drift "
            "of a shared file). The three differing files are duck_rl/env.py "
            "(0530cd4e -> dfb93e35), lab/learn.py (553dbb09 -> c9ca0382) and train.py "
            "(549b412d -> 78bb2bf9). The E0 runtime bytes are recoverable from git history "
            "(env.py @ b802e37ffc, learn.py @ c7dffa9db6, train.py @ df0bf80236) and the diffs "
            "are inert on the path these runs took: env.py only adds a read-only per-substep "
            "observer whose default is None (stock behaviour); learn.py only adds the "
            "ckpt_from_start parameter, and with no curriculum bool([]) = False keeps the original "
            "gate; train.py only wires curriculum=getattr(cfg,'CURRICULUM',[]), "
            "final_curriculum=not move.curriculum and steps=getattr(cfg,'CHAIN_STEPS',None), which "
            "for the baseline config are [], not [] = True and None, i.e. the previously hard-coded "
            "values. A rebuild of the same recipe under the campaign clone's code then reproduces "
            "the original E0's ts_eval curve step for step: 35/35 common steps identical on "
            "result/finished/mean/worst, max |delta result| = 0.0, and the same select-best "
            "checkpoint ckpt-51257344 with the same 5.2525 s reading. Consequently the ORIGINAL "
            "E0 is a valid matched-step reference, not side evidence only, and the legs scored "
            "against it are confirmed leg for leg by the rebuilt reference."
        ),
        "observed_at": NOW,
        "method": (
            "compare each run's own runtime source manifest; recover the E0 runtime bytes from git "
            "history; diff hunk by hunk; then compare the two training curves point by point"
        ),
        "retracted_reading": (
            "an earlier draft of this record concluded from the byte difference alone that the "
            "original E0 was NOT a same-code control and could only serve as side evidence; that "
            "inference is withdrawn - byte difference is not behavioural difference on this path, "
            "and the curve identity refutes it"
        ),
        "source_refs": [ref(f"{EVID}/runtime_drift_audit.json"), ref(f"{EVID}/runtime_drift_audit.py")],
    },
}

obs_selection = {
    "id": "OBS:wheel:r37:ts-pool-winner-reversed",
    "type": "Observation", "schema_version": "0.2.0",
    "label": "TS 开发池选出的资格门冠军在冻结门池反向（+0.0281 s，更慢且尾部更差）",
    "recorded_at": NOW, "created_by": "agent", "origin": "CAMPAIGN",
    "source_refs": [ref(f"{R37}/cli-eval-20261212-121710-61e84a-gatewinner-s8-39.json"),
                    ref(f"{R37}/cli-eval-20261212-121546-8fa75b-baseline-s8-39.json")],
    "data": {
        "statement": (
            "ckpt-25755648, the §6.5 robustness-gate winner selected on the TS dev pool "
            "(100-115, where it measured -0.1375 s vs the baseline), measures +0.0281 s on the "
            "frozen gate pool (seeds 8-39, 32 paired; paired-t 95% CI [-0.1637, +0.2200] "
            "includes 0, bootstrap [-0.1306, +0.2325]) and its tail is worse than the reference "
            "(worst 7.96 s vs 7.12 s). The old-rule select-best export ckpt-41500672 measures "
            "-0.1231 s (CI [-0.1983, -0.0480]) on the same pool. Therefore a candidate selected on "
            "the TS pool cannot substitute for the pre-registered G2 candidate, and both must be "
            "registered on the gate pool side by side."
        ),
        "observed_at": NOW,
        "source_refs": [ref(f"{R37}/cli-eval-20261212-121710-61e84a-gatewinner-s8-39.json"),
                        ref(f"{R37}/cli-eval-20261212-121546-8fa75b-baseline-s8-39.json")],
    },
}

dec_rebuild = {
    "id": "DEC:wheel:r37:e0-rebuild-completed",
    "type": "Decision", "schema_version": "0.2.0",
    "label": "E0 重建完成：同配方复现原始 E0 曲线，作为匹配步数同代码参照与 F 池判决的加强复核",
    "recorded_at": NOW, "created_by": "agent", "origin": "CAMPAIGN",
    "source_refs": [ref(f"{EVID}/runtime_drift_audit.json"), ref(f"{R37}/E1E2-CHAIN-RESULT.md")],
    "data": {
        "statement": (
            "The E0 rebuild (r37_wheel_e0_rebuild: configs/wheel/baseline.py default path, seed "
            "741, init submissions/r17_w741/ckpt.pt, watcher kill at the first stable checkpoint "
            ">= 75M) finished with exit 0 and reproduced the original E0's training curve step for "
            "step, so the rebuild is (a) a provenance reproduction of the same recipe and (b) the "
            "same-code matched-step reference for the G3 legs. All three G3 legs were therefore "
            "run against the rebuilt reference ckpt-75005952 (the chain endpoint's exact step "
            "count) and give per-seed identical numbers to the legs run against the original E0, "
            "which settles the reference question. H passes the direction gate; F FAILS it (the "
            "candidate is slower on seeds 256-319), and per the frozen protocol an F result may "
            "not be used to retune and then be re-called an independent confirmation."
        ),
        "decided_at": NOW,
        "authority": "local freeze (P0-FREEZE §G3 order H -> F -> TS and the dual-reference "
                     "requirement), audited by r37_wheel_theta/evidence/runtime_drift_audit.py",
        "known_gaps": [
            "the rebuild's summary does not carry train_s (watcher-kill path); the dose is "
            "evidenced by charged seconds, step count, checkpoint grid and the curve identity",
            "the checkpoint bytes of the rebuild and the original E0 differ at the same step "
            "(training-state serialisation carries non-deterministic metadata); the curve, not "
            "the bytes, is the behavioural criterion",
            "the round is not closed: no GPT discussion yet (SOP §1) - see DEC:wheel:r37:gpt-round-debt",
        ],
        "source_refs": [ref(f"{EVID}/runtime_drift_audit.json"), ref(f"{R37}/E1E2-CHAIN-RESULT.md")],
    },
}

dec_gpt_debt = {
    "id": "DEC:wheel:r37:gpt-round-debt",
    "type": "Decision", "schema_version": "0.2.0",
    "label": "本轮未收口：GPT 总结讨论尚未发起（GPT_ROUND_UNAVAILABLE 欠账）",
    "recorded_at": NOW, "created_by": "agent", "origin": "CAMPAIGN",
    "source_refs": [ref("kb/SOP-round-close-gpt-2026-12-12.md"), ref(K75)],
    "data": {
        "statement": (
            "The wheel r37 round produced new measured readings (G2 gate pass, the dual-reference "
            "second leg, the G3 H and F legs, the runtime drift audit), which under "
            "kb/SOP-round-close-gpt-2026-12-12.md §1 makes it a round that must be closed with a "
            "GPT summary discussion whose verdict is registered verbatim (ART: + sha256). That "
            "discussion has not been started, so this round is NOT closed: K75 registers facts "
            "only, the PLAN round ledger marks it as unclosed, and no round verdict is claimed. "
            "The debt must be paid in the next round (SOP §4) - it must not be settled with a "
            "retrospective sentence."
        ),
        "decided_at": NOW,
        "authority": "kb/SOP-round-close-gpt-2026-12-12.md §1 and §4",
        "unlock_conditions": [
            "dispatch the consult package (facts + pre-registered criteria + questions) to GPT",
            "land the verdict verbatim under kb/external/ and register it as ART: with origin=EXTERNAL",
            "append the round row to the PLAN ledger with the verdict and the closing status",
        ],
        "source_refs": [ref("kb/SOP-round-close-gpt-2026-12-12.md"), ref(K75)],
    },
}

clm_g2 = {
    "id": "CLM:wheel:r37:g2-pass",
    "type": "Claim", "schema_version": "0.2.0",
    "label": "r37 链终点 ckpt-75005952 在冻结门（8-39）过 G2",
    "recorded_at": NOW, "created_by": "agent", "origin": "CAMPAIGN",
    "source_refs": leg_refs("s-g2-frozen") + [ref(K75)],
    "data": {
        "statement": (
            "On the frozen wheel gate (seeds 8-39, 32 paired, best-16-of-32, DNF=15 s, reference "
            "bg_212 = 5.2812 s), the r37 chain endpoint ckpt-75005952 scores best-16-of-32 "
            "5.2112 s with 32/32 finished and worst 5.98 s: paired mean delta -0.1169 s, "
            "paired-t 95% CI [-0.2010, -0.0327] (upper < 0), bootstrap 95% CI [-0.2044, -0.0481], "
            "faster on 27/32 seeds, no DNF on either side. Both pre-registered criteria hold "
            "(|mean delta| >= 0.084 s and CI upper < 0) => G2 PASS. The best-16 gap (-0.0700 s) "
            "is reported separately and was not used as the verdict. Re-evaluating the same "
            "candidate in an independent CLI session reproduced every per-seed value."
        ),
        "scope": "SCP:wheel:r37-frozen-gate",
        "evidence_level": "STRONG",
        "limitations": (
            "Local deterministic evaluation on the S pool 8-39 only - no leaderboard submission and "
            "no official receipt; the gate pool may not be re-read to re-select the candidate; this "
            "claim says nothing about the H/F pools or the TS end-check, which are separate "
            "records; the F pool failed its direction gate."
        ),
        "origin": "SELF_GENERATED",
        "form": "DECLARATIVE",
        "acquisition": "EXPERIENCE",
        "epistemic_status": "SUPPORTED",
        "source_refs": leg_refs("s-g2-frozen") + [ref(K75)],
    },
}

clm_second = {
    "id": "CLM:wheel:r37:e0-second-leg-report-only",
    "type": "Claim", "schema_version": "0.2.0",
    "label": "双参照第二腿（对 E0 匹配步数参照）方向正确但未达 0.084 s 门槛 ⇒ 只并报",
    "recorded_at": NOW, "created_by": "agent", "origin": "CAMPAIGN",
    "source_refs": leg_refs("s-e0r") + [ref(K75)],
    "data": {
        "statement": (
            "Against the E0 matched-step reference (the rebuilt E0 checkpoint ckpt-75005952, the "
            "chain endpoint's exact step count) on seeds 8-39, the r37 chain endpoint gives paired "
            "mean delta -0.0688 s (paired-t 95% CI [-0.1238, -0.0137], bootstrap 95% CI "
            "[-0.1200, -0.0175], faster on 24/32, no DNF either side): the direction is right and "
            "both intervals exclude 0, but |mean delta| = 0.0688 s is below the 0.084 s material "
            "bar. The frozen G2 verdict stays anchored to bg_212; this leg is reported in parallel "
            "and carries no separate verdict. The same numbers come out against the original E0 "
            "reference, which confirms the two references are equivalent for scoring."
        ),
        "scope": "SCP:wheel:r37-frozen-gate",
        "evidence_level": "EXPLORATORY",
        "limitations": (
            "Single pool (8-39); the material bar of 0.084 s is not met, so the leg is a "
            "parallel report and not a pass; the reference validity question (was the E0 the same "
            "code?) was settled separately by the runtime drift audit, which found the drift inert "
            "and the rebuilt reference curve-identical."
        ),
        "origin": "SELF_GENERATED",
        "form": "DECLARATIVE",
        "acquisition": "EXPERIENCE",
        "epistemic_status": "PROPOSED",
        "source_refs": leg_refs("s-e0r") + [ref(K75)],
    },
}

clm_h = {
    "id": "CLM:wheel:r37:g3-h-direction-pass",
    "type": "Claim", "schema_version": "0.2.0",
    "label": "G3 H 池（128-191，对 E0 匹配步数参照）方向门通过；t-CI 含 0 与 bootstrap 不含 0 并列披露",
    "recorded_at": NOW, "created_by": "agent", "origin": "CAMPAIGN",
    "source_refs": leg_refs("h-e0r") + [ref(K75)],
    "data": {
        "statement": (
            "On the H pool (seeds 128-191, 64 paired, best-32-of-64, DNF=15 s) against the E0 "
            "matched-step reference, the r37 chain endpoint gives paired mean delta -0.3594 s, "
            "faster on 47/64 seeds; the reference DNFs on seed 130, contributing -0.1528 s to the "
            "mean (excluding that seed: -0.2098 s). The paired-t 95% CI [-0.7681, +0.0494] "
            "includes 0 while the bootstrap 95% CI [-0.8144, -0.0456] does not; both readings are "
            "reported side by side. The frozen direction gate (mean delta < 0) PASSES."
        ),
        "scope": "SCP:wheel:r37-frozen-gate",
        "evidence_level": "STRONG",
        "limitations": (
            "H pool only; the two interval methods disagree at the 95% level and that "
            "disagreement is not resolved; one reference DNF seed carries a third of the mean; the "
            "H pass does not license the F leg's outcome (F failed)."
        ),
        "origin": "SELF_GENERATED",
        "form": "DECLARATIVE",
        "acquisition": "EXPERIENCE",
        "epistemic_status": "SUPPORTED",
        "source_refs": leg_refs("h-e0r") + [ref(K75)],
    },
}

clm_f = {
    "id": "CLM:wheel:r37:g3-f-direction-fail",
    "type": "Claim", "schema_version": "0.2.0",
    "label": "G3 F 池（256-319）对 E0 匹配步数参照方向门失败：链在 F 池更慢",
    "recorded_at": NOW, "created_by": "agent", "origin": "CAMPAIGN",
    "source_refs": leg_refs("f-e0r") + [ref(K75)],
    "data": {
        "statement": (
            "On the F pool (seeds 256-319, 64 paired, best-32-of-64, DNF=15 s) against the E0 "
            "matched-step reference, the r37 chain endpoint gives paired mean delta +0.2463 s - it "
            "is SLOWER than the reference on this pool - with paired-t 95% CI [-0.2783, +0.7708] "
            "and bootstrap 95% CI [-0.2400, +0.7887], both including 0, faster on 40/64 seeds. "
            "The candidate DNFs on seeds 287 and 309 and the reference on seed 262; excluding the "
            "reference DNF the mean delta is +0.3813 s, so the reversal is not a single-seed "
            "artefact. The frozen direction gate (mean delta < 0) therefore FAILS: the r37 chain "
            "does not generalize to the F pool, even though it wins on the S gate and on H. The "
            "best-32-of-64 gap is -0.0875 s, i.e. the tail-selected statistic improves while the "
            "mean gets worse - the same shape as the TS end-check."
        ),
        "scope": "SCP:wheel:r37-frozen-gate",
        "evidence_level": "STRONG",
        "limitations": (
            "F pool only, visited because H passed; both intervals include 0, so the reading is "
            "'slower on the mean', not 'significantly slower'; per the frozen protocol an F result "
            "may not be used to retune and then be re-called an independent confirmation."
        ),
        "origin": "SELF_GENERATED",
        "form": "DECLARATIVE",
        "acquisition": "EXPERIENCE",
        "epistemic_status": "SUPPORTED",
        "source_refs": leg_refs("f-e0r") + [ref(K75)],
    },
}

arts = [
    art("ART:wheel-r37-g3-paired-stats-2026-12-12.json",
        f"{PANELS}/paired_stats.json",
        "raw evidence: paired statistics of all wheel r37 legs, recomputed from the CLI panels",
        "recomputed from the raw official-CLI panel JSONs; the published t quantile is "
        "g3_panels.t_ppf (the solver the panels were produced with) and scipy's value is kept as "
        "a labelled cross-check (agreement ~1e-15); the verdict constants are parsed out of "
        "P0-FREEZE.md, and the file records the sha256 of every input, of the script and of the "
        "protocol document"),
    art("ART:wheel-r37-runtime-drift-audit-2026-12-12.json",
        f"{EVID}/runtime_drift_audit.json",
        "raw evidence: runtime source drift audit (which files differ, whether the drift is "
        "behavioural, whether the rebuilt E0 reproduces the original curve)"),
    art("ART:wheel-r37-chain-result-2026-12-12.md",
        f"{R37}/E1E2-CHAIN-RESULT.md",
        "raw evidence: the r37 chain run record (E1E2-CHAIN-RESULT.md)"),
    art("ART:K75-wheel-r37-chain-frozen-gate-pass-and-dual-reference-2026-12-12.md",
        K75,
        "raw evidence: K75 - the wheel r37 round in the knowledge base"),
    art("ART:wheel-r37-e0-kit-files",
        f"{EVID}/kit-files/e0_original_run_kit_files.json",
        "raw evidence: the original E0 run's runtime source manifest (121 keys incl. the chain's "
        "tools/* additions)",
        "the manifest of the run that lives in the sibling clone, copied here so the drift audit "
        "is reproducible from this repository alone"),
    art("ART:wheel-r37-e0-rebuild-kit-files",
        f"{EVID}/kit-files/e0_rebuild_kit_files.json",
        "raw evidence: the E0 rebuild's runtime source manifest (byte-identical to the chain's)"),
]

# ---------------------------------------------------------------- relations
relations = [
    {"from": "EXP:wheel:r37-chain", "relation": "PRODUCES", "to": "RUN:wheel:r37-chain"},
    {"from": "EXP:wheel:r37-chain", "relation": "PRODUCES", "to": "RUN:wheel:r37-e0-rebuild"},
    {"from": "EXP:wheel:r37-chain", "relation": "PRODUCES", "to": "RUN:wheel:r37-e0-original"},
    {"from": "RUN:wheel:r37-chain", "relation": "EXECUTED_VIA", "to": "EV:wheel:r37:g2-s839"},
    {"from": "RUN:wheel:r37-chain", "relation": "EXECUTED_VIA", "to": "EV:wheel:r37:e0-second-leg-s839"},
    {"from": "RUN:wheel:r37-chain", "relation": "EXECUTED_VIA", "to": "EV:wheel:r37:g3-h128-191"},
    {"from": "RUN:wheel:r37-chain", "relation": "EXECUTED_VIA", "to": "EV:wheel:r37:g3-f256-319"},
    {"from": "RUN:wheel:r37-e0-rebuild", "relation": "EXECUTED_VIA", "to": "EV:wheel:r37:e0-second-leg-s839"},
    {"from": "RUN:wheel:r37-e0-rebuild", "relation": "EXECUTED_VIA", "to": "EV:wheel:r37:g3-h128-191"},
    {"from": "RUN:wheel:r37-e0-rebuild", "relation": "EXECUTED_VIA", "to": "EV:wheel:r37:g3-f256-319"},
    {"from": "RUN:wheel:r37-e0-original", "relation": "EXECUTED_VIA", "to": "EV:wheel:r37:e0-second-leg-s839"},
    {"from": "RUN:wheel:r37-e0-original", "relation": "EXECUTED_VIA", "to": "EV:wheel:r37:g3-h128-191"},
    {"from": "RUN:wheel:r37-e0-original", "relation": "EXECUTED_VIA", "to": "EV:wheel:r37:g3-f256-319"},
    {"from": "RES:wheel:r37:g2-delta", "relation": "EVALUATED_ON", "to": "EV:wheel:r37:g2-s839"},
    {"from": "RES:wheel:r37:e0-second-leg-delta", "relation": "EVALUATED_ON",
     "to": "EV:wheel:r37:e0-second-leg-s839"},
    {"from": "RES:wheel:r37:g3-h-delta", "relation": "EVALUATED_ON", "to": "EV:wheel:r37:g3-h128-191"},
    {"from": "RES:wheel:r37:g3-f-delta", "relation": "EVALUATED_ON", "to": "EV:wheel:r37:g3-f256-319"},
    # provenance: every evaluation points at the files it read (query.py support walks this)
    {"from": "EV:wheel:r37:g2-s839", "relation": "DEPENDS_ON", "to": "ART:wheel-r37-g3-paired-stats-2026-12-12.json"},
    {"from": "EV:wheel:r37:e0-second-leg-s839", "relation": "DEPENDS_ON", "to": "ART:wheel-r37-g3-paired-stats-2026-12-12.json"},
    {"from": "EV:wheel:r37:g3-h128-191", "relation": "DEPENDS_ON", "to": "ART:wheel-r37-g3-paired-stats-2026-12-12.json"},
    {"from": "EV:wheel:r37:g3-f256-319", "relation": "DEPENDS_ON", "to": "ART:wheel-r37-g3-paired-stats-2026-12-12.json"},
    {"from": "EV:wheel:r37:g2-s839", "relation": "DEPENDS_ON", "to": "ART:wheel-r37-chain-result-2026-12-12.md"},
    {"from": "EV:wheel:r37:g3-h128-191", "relation": "DEPENDS_ON", "to": "ART:wheel-r37-e0-kit-files"},
    {"from": "EV:wheel:r37:g3-f256-319", "relation": "DEPENDS_ON", "to": "ART:wheel-r37-e0-rebuild-kit-files"},
    {"from": "EV:wheel:r37:g2-s839", "relation": "SUPPORTS", "to": "CLM:wheel:r37:g2-pass"},
    {"from": "EV:wheel:r37:e0-second-leg-s839", "relation": "SUPPORTS",
     "to": "CLM:wheel:r37:e0-second-leg-report-only"},
    {"from": "EV:wheel:r37:g3-h128-191", "relation": "SUPPORTS", "to": "CLM:wheel:r37:g3-h-direction-pass"},
    {"from": "EV:wheel:r37:g3-f256-319", "relation": "SUPPORTS", "to": "CLM:wheel:r37:g3-f-direction-fail"},
    {"from": "OBS:wheel:r37:runtime-source-drift", "relation": "SUPPORTS",
     "to": "DEC:wheel:r37:e0-rebuild-completed"},
    {"from": "OBS:wheel:r37:runtime-source-drift", "relation": "SUPPORTS",
     "to": "CLM:wheel:r37:e0-second-leg-report-only"},
    {"from": "OBS:wheel:r37:ts-pool-winner-reversed", "relation": "SUPPORTS", "to": "CLM:wheel:r37:g2-pass"},
    {"from": "CLM:wheel:r37:g2-pass", "relation": "SUPPORTS", "to": "SCP:wheel:r37-frozen-gate"},
    {"from": "CLM:wheel:r37:e0-second-leg-report-only", "relation": "SUPPORTS",
     "to": "SCP:wheel:r37-frozen-gate"},
    {"from": "CLM:wheel:r37:g3-h-direction-pass", "relation": "SUPPORTS", "to": "SCP:wheel:r37-frozen-gate"},
    {"from": "CLM:wheel:r37:g3-f-direction-fail", "relation": "SUPPORTS", "to": "SCP:wheel:r37-frozen-gate"},
    {"from": "ART:wheel-r37-runtime-drift-audit-2026-12-12.json", "relation": "SUPPORTS",
     "to": "OBS:wheel:r37:runtime-source-drift"},
    {"from": "ART:wheel-r37-e0-kit-files", "relation": "SUPPORTS", "to": "OBS:wheel:r37:runtime-source-drift"},
    {"from": "ART:wheel-r37-e0-rebuild-kit-files", "relation": "SUPPORTS",
     "to": "OBS:wheel:r37:runtime-source-drift"},
    {"from": "ART:wheel-r37-g3-paired-stats-2026-12-12.json", "relation": "SUPPORTS",
     "to": "CLM:wheel:r37:g2-pass"},
    {"from": "ART:wheel-r37-g3-paired-stats-2026-12-12.json", "relation": "SUPPORTS",
     "to": "CLM:wheel:r37:g3-h-direction-pass"},
    {"from": "ART:wheel-r37-g3-paired-stats-2026-12-12.json", "relation": "SUPPORTS",
     "to": "CLM:wheel:r37:g3-f-direction-fail"},
    {"from": "ART:wheel-r37-chain-result-2026-12-12.md", "relation": "SUPPORTS",
     "to": "RUN:wheel:r37-chain"},
    {"from": "ART:wheel-r37-chain-result-2026-12-12.md", "relation": "SUPPORTS",
     "to": "RUN:wheel:r37-e0-rebuild"},
    {"from": "ART:K75-wheel-r37-chain-frozen-gate-pass-and-dual-reference-2026-12-12.md",
     "relation": "SUPPORTS", "to": "DEC:wheel:r37:gpt-round-debt"},
]


def upsert(path: Path, records: list[dict]) -> None:
    """Append-only: lines this script does not own are written back byte-for-byte."""
    lines = path.read_text().splitlines(keepends=True) if path.exists() else []
    mine = {r["id"]: json.dumps(r, ensure_ascii=False) + "\n" for r in records}
    out, replaced, seen = [], 0, set()
    for line in lines:
        if not line.strip():
            continue
        rid = json.loads(line).get("id")
        if rid in mine:
            if rid not in seen:
                out.append(mine[rid])
                seen.add(rid)
                replaced += 1
            continue
        out.append(line if line.endswith("\n") else line + "\n")
    for rid, text in mine.items():
        if rid not in seen:
            out.append(text)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("".join(out))
    print(f"{path.name}: {len(lines)} -> {len(out)} lines (replaced {replaced}, appended "
          f"{len(mine) - replaced})")


def upsert_relations(records: list[dict]) -> None:
    path = KB / "relations.jsonl"
    lines = path.read_text().splitlines(keepends=True) if path.exists() else []
    seen, out, dropped = set(), [], 0
    for line in lines:
        if not line.strip():
            continue
        key = (json.loads(line)["from"], json.loads(line)["relation"], json.loads(line)["to"])
        if key in seen:
            dropped += 1
            continue
        seen.add(key)
        out.append(line if line.endswith("\n") else line + "\n")
    added = 0
    for r in records:
        key = (r["from"], r["relation"], r["to"])
        if key not in seen:
            out.append(json.dumps(r, ensure_ascii=False) + "\n")
            seen.add(key)
            added += 1
    path.write_text("".join(out))
    print(f"relations.jsonl: +{added}, dropped {dropped} duplicate line(s) (total {len(seen)})")


# The house layout: Experiment -> experiments.jsonl, TrainingRun/EvaluationRun/MetricResult ->
# evaluations.jsonl, everything else (Scope/Observation/Claim/Decision/EvidenceArtifact) ->
# knowledge.jsonl.  The validator loads the union, but the files are read by humans too.
upsert(KB / "experiments.jsonl", [exp_chain])
upsert(KB / "evaluations.jsonl",
       [run_chain, run_e0_rebuild, run_e0_original, ev_g2, ev_second, ev_h, ev_f,
        res_g2, res_second, res_h, res_f])
upsert(KB / "knowledge.jsonl",
       [scp_gate, obs_drift, obs_selection, dec_rebuild, dec_gpt_debt,
        clm_g2, clm_second, clm_h, clm_f] + arts)
upsert_relations(relations)
print("registered K75")
