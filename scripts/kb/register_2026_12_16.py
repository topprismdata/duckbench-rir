#!/usr/bin/env python3
"""Register the 2026-12-15/16 campaign results (cliff / wobbly-raft / wheel / sumo / gpu-rush)
into the knowledge registry (K77).

Idempotent by id: new records are appended to the fact layer only if their id is absent;
small files (experiments/evaluations/relations) are upserted; the 3.6 GB knowledge.jsonl is
only appended to (never rewritten). Every reference points at real bytes (sha256 computed here).
"""
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
KB = ROOT / "kb" / "data"
sys.path.insert(0, str(ROOT / "scripts" / "kb"))
import factlayer  # noqa: E402

NOW = "2026-12-16T23:50:00+08:00"

K77 = "kb/K77-2026-12-16-campaign-results-cliff-wobbly-wheel-sumo.md"
CLIFF = "experiments/cliff-baseline-2026-12-15/RESULTS.md"
CLIFF_DS = "experiments/cliff-baseline-2026-12-15/DAYS-SUMMARY-2026-12-16.md"
WOBBLY = "experiments/wobbly-selfplay-2026-12-16/PROBE-SETUP.md"
WHEEL = "experiments/wheel-baseline-2026-12-16/RESULTS.md"
WHEEL_G2 = "experiments/wheel-baseline-2026-12-16/g2/panel-wheel-r37c-S-20261216-040712-8ba68a.json"
WHEEL_BG = "experiments/wheel-baseline-2026-12-16/g2/panel-bg_212-S-20261216-040715-e63a4f.json"
SUMO = "experiments/sumo-2026-12-16/RESULTS.md"
GPURUSH = "experiments/gpu-rush-baseline-2026-12-15/PROBE-SETUP.md"

T_CLIFF = "TASK:duckbench:cliff:v1"
T_WOBBLY = "TASK:duckbench:wobbly-raft:v5"
T_WHEEL = "TASK:duckbench:wheel:v2"
T_SUMO = "TASK:duckbench:sumo:v3"


def sha(path: str) -> str:
    return hashlib.sha256((ROOT / path).read_bytes()).hexdigest()


def ref(path: str, note: str | None = None) -> dict:
    out = {"kind": "REPOSITORY_FILE", "path": path, "sha256": sha(path), "verification": "VERIFIED"}
    if note:
        out["note"] = note
    return out


def art(eid: str, path: str, label: str, note: str | None = None) -> dict:
    return {
        "id": eid, "type": "EvidenceArtifact", "schema_version": "0.2.0",
        "label": label, "recorded_at": NOW, "created_by": "agent", "origin": "CAMPAIGN",
        "source_refs": [ref(path)],
        "data": {"path": path, "sha256": sha(path), "verification": "VERIFIED",
                 "verification_note": note or "raw evidence file; digest computed at registration"},
    }


def obs(eid: str, label: str, statement: str, paths: list[str], method: str = "") -> dict:
    return {
        "id": eid, "type": "Observation", "schema_version": "0.2.0",
        "label": label, "recorded_at": NOW, "created_by": "agent", "origin": "CAMPAIGN",
        "source_refs": [ref(p) for p in paths],
        "data": {
            "statement": statement, "observed_at": NOW, "method": method or "read from the campaign RESULTS files",
            "source_refs": [ref(p) for p in paths],
        },
    }


def clm(eid: str, label: str, statement: str, scope: str, level: str,
        limitations: str, paths: list[str]) -> dict:
    return {
        "id": eid, "type": "Claim", "schema_version": "0.2.0",
        "label": label, "recorded_at": NOW, "created_by": "agent", "origin": "CAMPAIGN",
        "source_refs": [ref(p) for p in paths],
        "data": {
            "statement": statement, "scope": scope, "evidence_level": level,
            "limitations": limitations, "source_refs": [ref(p) for p in paths],
        },
    }


# ---------------------------------------------------------------- experiments
exp_cliff = {
    "id": "EXP:cliff:selfplay-chain", "type": "Experiment", "schema_version": "0.2.0",
    "label": "cliff 自博弈梯度迭代 hard20→fall1→final2..final6（2026-12-15/16）",
    "recorded_at": NOW, "created_by": "agent", "origin": "CAMPAIGN",
    "source_refs": [ref(CLIFF), ref(CLIFF_DS), ref(K77)],
    "data": {
        "purpose": "iterate cliff duel policy toward the arena #1 by self-play (OPPONENT = current best policy file) with dual gate: head-to-head 32-0 + net summit time / fall constraints",
        "design_kind": "iterative_selfplay_chain_with_dual_gate",
        "arms": ["hard20 (baseline 20min vs house:medium)", "fall1 (w_up/w_smooth reward change)",
                 "final2..final5 (self-play steps)", "final6 (self-play, rejected)"],
        "primary_endpoint": "official arena rating + dual gate (head-to-head 32-0; house all-tier 32-0; net summit time; fall counts)",
        "success_criteria": "gate all green -> submit; any lost round or fall regression -> do not submit",
        "stop_criteria": "next generation net time not <2.4 s or reproducible lost round => pure self-play template stopped",
    },
}
exp_wobbly = {
    "id": "EXP:wobbly:selfplay-chain-2026-12-16", "type": "Experiment", "schema_version": "0.2.0",
    "label": "wobbly-raft 混合对手自博弈 sp1..sp4（2026-12-16）",
    "recorded_at": NOW, "created_by": "agent", "origin": "CAMPAIGN",
    "source_refs": [ref(WOBBLY), ref(K77)],
    "data": {
        "purpose": "iterate wobbly-raft policy by self-play against the incumbent A1 policy with a house:hard mix until #1",
        "design_kind": "iterative_selfplay_chain",
        "arms": ["sp1 (A1 opponent)", "sp2 (mirror vs sp1)", "sp3 (A1 0.8 + house:hard 0.2)", "sp4 (sp3 + w_up 0.1->0.2)"],
        "primary_endpoint": "two independent panels (seeds 8-31 and 40-63): vs A1 >50% and vs house:hard >=46/48 each",
        "success_criteria": "both panels clear both legs -> submit",
        "stop_criteria": "gate fail -> record and do not submit",
    },
}
exp_wheel = {
    "id": "EXP:wheel:r37c-followup", "type": "Experiment", "schema_version": "0.2.0",
    "label": "wheel-r37c 续训：冻结 G2 门 + hidden 回执（2026-12-16）",
    "recorded_at": NOW, "created_by": "agent", "origin": "CAMPAIGN",
    "source_refs": [ref(WHEEL), ref(K77)],
    "data": {
        "purpose": "continue the standing r37 wheel policy (20 min from r37 chain ckpt-41500672) and check whether local G2 improvement converts to the hidden board",
        "design_kind": "single_arm_continuation",
        "arms": ["wheel-r37c (configs/wheel/baseline.py, --init r37_chain ckpt-41500672, seed 1201, 20 min)"],
        "primary_endpoint": "frozen G2 gate (seeds 8-39, best-16-of-32, reference bg_212 5.2812 s) and official hidden 24-seed receipt",
        "success_criteria": "G2 delta <= -0.084 s with paired-t 95% CI upper < 0; official best-12-of-24 hidden improves over 5.08 s",
        "stop_criteria": "if local improvement does not convert to hidden, keep the standing entry",
    },
}
exp_sumo_fc1 = {
    "id": "EXP:sumo:fc1", "type": "Experiment", "schema_version": "0.2.0",
    "label": "sumo-fc1：60 min 从 stock，场含 camper 0.2 + w_endgame（2026-12-16）",
    "recorded_at": NOW, "created_by": "agent", "origin": "CAMPAIGN",
    "source_refs": [ref(SUMO), ref(K77)],
    "data": {
        "purpose": "test whether training with the camper archetype in the opponent field (0.2) plus w_up 0.2 and w_endgame 2.0 lifts the camper panel",
        "design_kind": "single_arm_stock",
        "arms": ["sumo-fc1 (configs/sumo/fresh_camper.py, 60 min, seed 1201, stock)"],
        "primary_endpoint": "8-63 112-round panels: camper >=0.78, hard >=0.82, h2h vs ba60 >=0.55; TS >0.93",
        "success_criteria": "all four legs",
        "stop_criteria": "pre-registered gate fail -> REJECT",
    },
}
exp_sumo_ba120 = {
    "id": "EXP:sumo:ba120", "type": "Experiment", "schema_version": "0.2.0",
    "label": "sumo-ba120：board_aligned 120 min 加时臂（2026-12-16）",
    "recorded_at": NOW, "created_by": "agent", "origin": "CAMPAIGN",
    "source_refs": [ref(SUMO), ref(K77)],
    "data": {
        "purpose": "extrapolate ba60 (60 min, curve still rising) to 120 min with the same board_aligned recipe, fresh stock",
        "design_kind": "single_arm_time_doubling",
        "arms": ["sumo-ba120 (configs/sumo/board_aligned.py, 120 min, seed 1201, stock)"],
        "primary_endpoint": "8-63 112-round panels: camper >=0.78, hard >=0.839, h2h vs ba60 >=0.55; TS >0.93",
        "success_criteria": "all four legs",
        "stop_criteria": "pre-registered gate fail -> REJECT; sumo moves to conservative mode",
    },
}
exp_gpurush = {
    "id": "EXP:gpu-rush:baseline-probe", "type": "Experiment", "schema_version": "0.2.0",
    "label": "gpu-rush 基线探针（2026-12-15，被缺失 house bots 阻断）",
    "recorded_at": NOW, "created_by": "agent", "origin": "CAMPAIGN",
    "source_refs": [ref(GPURUSH), ref(K77)],
    "data": {
        "purpose": "first baseline probe for the un-developed gpu-rush track (Face C step 1)",
        "design_kind": "exploratory_baseline_probe",
        "arms": ["gpurush-base20 (configs/gpu-rush/baseline.py, 20 min, seed 1201)"],
        "primary_endpoint": "exploratory baseline vs untrained 0.49 pts/round (no preregistered test)",
        "success_criteria": "probe runs to completion and records a baseline",
        "stop_criteria": "blocked: opponent house:medium for gpu-rush-1v1 does not exist in the installed CLI baselines; do not fake an opponent",
    },
}

# ---------------------------------------------------------------- runs
runs = [
    {"id": "RUN:cliff:final5", "type": "TrainingRun", "schema_version": "0.2.0",
     "label": "cliff-final5 self-play + w_up 0.2 (20 min, seed 1201)", "recorded_at": NOW,
     "created_by": "agent", "origin": "CAMPAIGN", "source_refs": [ref(CLIFF)],
     "data": {"run_key": "cliff-final5", "train_seed": 1201, "started_at": "2026-12-16T10:29:00+08:00",
              "termination_reason": "minutes", "actual_steps": 19185664,
              "effective_parameters": {"config": "configs/cliff/selfplay4.py", "init": "home/runs/cliff-final4/ckpt-7757824.pt",
                                       "learner": "mlx", "train_s": 1201.0, "w_up": 0.2, "task_ref": T_CLIFF}}},
    {"id": "RUN:cliff:final6", "type": "TrainingRun", "schema_version": "0.2.0",
     "label": "cliff-final6 self-play continuation (20 min, seed 1201) - gate failed", "recorded_at": NOW,
     "created_by": "agent", "origin": "CAMPAIGN", "source_refs": [ref(CLIFF)],
     "data": {"run_key": "cliff-final6", "train_seed": 1201, "started_at": "2026-12-16T11:07:00+08:00",
              "termination_reason": "minutes", "actual_steps": 19070976,
              "effective_parameters": {"config": "configs/cliff/selfplay5.py", "init": "home/runs/cliff-final5/ckpt-2007040.pt",
                                       "learner": "mlx", "train_s": 1201.4, "task_ref": T_CLIFF}}},
    {"id": "RUN:wobbly:sp4", "type": "TrainingRun", "schema_version": "0.2.0",
     "label": "wobbly-sp4 mixed-opponent self-play + w_up 0.2 (20 min, seed 1201)", "recorded_at": NOW,
     "created_by": "agent", "origin": "CAMPAIGN", "source_refs": [ref(WOBBLY)],
     "data": {"run_key": "wobbly-sp4", "train_seed": 1201, "started_at": "2026-12-16T13:25:00+08:00",
              "termination_reason": "minutes", "actual_steps": 10313728,
              "effective_parameters": {"config": "configs/wobbly-raft/selfplay_wup2.py", "init": "home/runs/wobbly-sp3/ckpt-6504448.pt",
                                       "learner": "mlx", "train_s": 1201.0, "w_up": 0.2, "task_ref": T_WOBBLY}}},
    {"id": "RUN:wheel:r37c", "type": "TrainingRun", "schema_version": "0.2.0",
     "label": "wheel-r37c continuation from r37 chain ckpt-41500672 (20 min, seed 1201)", "recorded_at": NOW,
     "created_by": "agent", "origin": "CAMPAIGN", "source_refs": [ref(WHEEL)],
     "data": {"run_key": "wheel-r37c", "train_seed": 1201, "started_at": "2026-12-16T11:45:00+08:00",
              "termination_reason": "minutes", "actual_steps": 22265856,
              "effective_parameters": {"config": "configs/wheel/baseline.py", "init": "home/runs/r37_wheel_chain/ckpt-41500672.pt",
                                       "learner": "mlx", "train_s": 1201.2, "task_ref": T_WHEEL}}},
    {"id": "RUN:sumo:fc1", "type": "TrainingRun", "schema_version": "0.2.0",
     "label": "sumo-fc1 fresh stock 60 min with camper 0.2 in field", "recorded_at": NOW,
     "created_by": "agent", "origin": "CAMPAIGN", "source_refs": [ref(SUMO)],
     "data": {"run_key": "sumo-fc1", "train_seed": 1201, "started_at": "2026-12-16T18:08:00+08:00",
              "termination_reason": "minutes", "actual_steps": 24936448,
              "effective_parameters": {"config": "configs/sumo/fresh_camper.py", "init": "stock",
                                       "learner": "mlx", "train_s": 3601.7, "task_ref": T_SUMO}}},
    {"id": "RUN:sumo:ba120", "type": "TrainingRun", "schema_version": "0.2.0",
     "label": "sumo-ba120 board_aligned 120 min fresh stock", "recorded_at": NOW,
     "created_by": "agent", "origin": "CAMPAIGN", "source_refs": [ref(SUMO)],
     "data": {"run_key": "sumo-ba120", "train_seed": 1201, "started_at": "2026-12-16T19:12:00+08:00",
              "termination_reason": "minutes", "actual_steps": 54673408,
              "effective_parameters": {"config": "configs/sumo/board_aligned.py", "init": "stock",
                                       "learner": "mlx", "train_s": 7201.3, "task_ref": T_SUMO}}},
]

# ---------------------------------------------------------------- evaluations + metrics
evals = [
    {"id": "EV:wheel:r37c:g2-s839", "type": "EvaluationRun", "schema_version": "0.2.0",
     "label": "wheel-r37c frozen G2 gate panel (seeds 8-39, 32 paired, vs bg_212)", "recorded_at": NOW,
     "created_by": "agent", "origin": "CAMPAIGN", "source_refs": [ref(WHEEL_G2), ref(WHEEL_BG), ref(WHEEL)],
     "data": {"run_key": "wheel-r37c", "evaluation_role": "frozen_gate_s8_39", "sample_count": 32,
              "valid_count": 32, "execution_status": "ok", "evaluator_version": "duckbench CLI",
              "note": "best-16-of-32; reference bg_212 = r17_w741 5.2812 s; candidate 5.138 s"}},
    {"id": "EV:wheel:r37c:hidden24", "type": "EvaluationRun", "schema_version": "0.2.0",
     "label": "wheel-r37c official hidden 24-seed receipt (attempt h6yclfb3kvkv)", "recorded_at": NOW,
     "created_by": "agent", "origin": "CAMPAIGN", "source_refs": [ref(WHEEL)],
     "data": {"run_key": "wheel-r37c", "evaluation_role": "official_hidden", "sample_count": 24,
              "valid_count": 24, "execution_status": "ok",
              "note": "best-12-of-24 = 5.15 s; not on the board (standing r37 chain 5.08 s is our best)"}},
    {"id": "EV:sumo:fc1:camper-8-63", "type": "EvaluationRun", "schema_version": "0.2.0",
     "label": "sumo-fc1 camper panel 8-63 (112 rounds)", "recorded_at": NOW,
     "created_by": "agent", "origin": "CAMPAIGN", "source_refs": [ref(SUMO)],
     "data": {"run_key": "sumo-fc1", "evaluation_role": "camper_gate_8_63", "sample_count": 112,
              "valid_count": 112, "execution_status": "ok", "note": "76W/19L/17D = 0.754 pts/round"}},
    {"id": "EV:sumo:ba120:camper-8-63", "type": "EvaluationRun", "schema_version": "0.2.0",
     "label": "sumo-ba120 camper panel 8-63 (112 rounds)", "recorded_at": NOW,
     "created_by": "agent", "origin": "CAMPAIGN", "source_refs": [ref(SUMO)],
     "data": {"run_key": "sumo-ba120", "evaluation_role": "camper_gate_8_63", "sample_count": 112,
              "valid_count": 112, "execution_status": "ok", "note": "75W/29L/8D = 0.705 pts/round (FAIL <0.78)"}},
]

results = [
    {"id": "RES:wheel:r37c:g2-delta", "type": "MetricResult", "schema_version": "0.2.0",
     "label": "wheel-r37c G2 paired delta vs bg_212 = -0.1756 s (t95CI [-0.2193,-0.1319]) -> PASS",
     "recorded_at": NOW, "created_by": "agent", "origin": "CAMPAIGN",
     "source_refs": [ref(WHEEL_G2), ref(WHEEL_BG), ref(WHEEL)],
     "data": {"value": -0.1756, "unit": "s", "n_total": 32, "n_valid": 32,
              "verification_status": "VERIFIED", "statistic": "paired per-seed delta best-16-of-32",
              "t95ci": [-0.2193, -0.1319], "verdict": "PASS"}},
    {"id": "RES:wheel:r37c:hidden", "type": "MetricResult", "schema_version": "0.2.0",
     "label": "wheel-r37c official hidden 24 = 5.15 s (not on board)",
     "recorded_at": NOW, "created_by": "agent", "origin": "CAMPAIGN", "source_refs": [ref(WHEEL)],
     "data": {"value": 5.15, "unit": "s", "n_total": 24, "n_valid": 24,
              "verification_status": "VERIFIED", "statistic": "best-12-of-24 hidden",
              "verdict": "not on board (standing 5.08 s)"}},
    {"id": "RES:sumo:fc1:camper", "type": "MetricResult", "schema_version": "0.2.0",
     "label": "sumo-fc1 camper panel 8-63 = 0.754 pts/round (FAIL <0.78)",
     "recorded_at": NOW, "created_by": "agent", "origin": "CAMPAIGN", "source_refs": [ref(SUMO)],
     "data": {"value": 0.754, "unit": "pts/round", "n_total": 112, "n_valid": 112,
              "verification_status": "VERIFIED", "verdict": "FAIL (76W/19L/17D)"}},
    {"id": "RES:sumo:ba120:camper", "type": "MetricResult", "schema_version": "0.2.0",
     "label": "sumo-ba120 camper panel 8-63 = 0.705 pts/round (FAIL <0.78)",
     "recorded_at": NOW, "created_by": "agent", "origin": "CAMPAIGN", "source_refs": [ref(SUMO)],
     "data": {"value": 0.705, "unit": "pts/round", "n_total": 112, "n_valid": 112,
              "verification_status": "VERIFIED", "verdict": "FAIL (75W/29L/8D)"}},
    {"id": "RES:wobbly:sp4:rating", "type": "MetricResult", "schema_version": "0.2.0",
     "label": "wobbly-sp4 official entry bfro33g9ckxd rating 2090 (3-0-0, #1 provisional)",
     "recorded_at": NOW, "created_by": "agent", "origin": "CAMPAIGN", "source_refs": [ref(WOBBLY)],
     "data": {"value": 2090, "unit": "rating", "n_total": 3, "n_valid": 3,
              "verification_status": "VERIFIED", "note": "receipt as recorded in PROBE-SETUP"}},
    {"id": "RES:cliff:final5:rating", "type": "MetricResult", "schema_version": "0.2.0",
     "label": "cliff-final5 official entry 2l2va58de560 rating 2539 (4-0-0, all 6-0)",
     "recorded_at": NOW, "created_by": "agent", "origin": "CAMPAIGN", "source_refs": [ref(CLIFF)],
     "data": {"value": 2539, "unit": "rating", "n_total": 4, "n_valid": 4,
              "verification_status": "VERIFIED", "note": "receipt as recorded in RESULTS"}},
]

# ---------------------------------------------------------------- attempts + leaderboard
attempts = [
    {"id": "ATT:cliff:e2eeroyaxin3", "type": "CompetitionAttempt", "schema_version": "0.2.0",
     "label": "cliff hard20 baseline attempt e2eeroyaxin3 (rating 1702)", "recorded_at": NOW,
     "created_by": "agent", "origin": "CAMPAIGN", "source_refs": [ref(CLIFF)],
     "data": {"challenge": "cliff", "entry_id": "e2eeroyaxin3", "score": 1702, "unit": "rating",
              "rank": None, "submitted_at": "2026-12-15T00:00:00+08:00",
              "note": "2-2-0; cand-cliff-base / ckpt-9003008"}},
    {"id": "ATT:cliff:fzzmkzcp627o", "type": "CompetitionAttempt", "schema_version": "0.2.0",
     "label": "cliff final2 attempt fzzmkzcp627o (rating 2001)", "recorded_at": NOW,
     "created_by": "agent", "origin": "CAMPAIGN", "source_refs": [ref(CLIFF)],
     "data": {"challenge": "cliff", "entry_id": "fzzmkzcp627o", "score": 2001, "unit": "rating",
              "rank": None, "submitted_at": "2026-12-15T00:00:00+08:00",
              "note": "rating 1702->2001 (+299)"}},
    {"id": "ATT:cliff:cfsfae83m1v7", "type": "CompetitionAttempt", "schema_version": "0.2.0",
     "label": "cliff final3 attempt cfsfae83m1v7 (rating 2095, later 2399 9-0)", "recorded_at": NOW,
     "created_by": "agent", "origin": "CAMPAIGN", "source_refs": [ref(CLIFF)],
     "data": {"challenge": "cliff", "entry_id": "cfsfae83m1v7", "score": 2095, "unit": "rating",
              "rank": None, "submitted_at": "2026-12-16T00:00:00+08:00",
              "note": "converged 2399 (9-0)"}},
    {"id": "ATT:cliff:u1dg1erq1fwd", "type": "CompetitionAttempt", "schema_version": "0.2.0",
     "label": "cliff final4 attempt u1dg1erq1fwd (rating 2339)", "recorded_at": NOW,
     "created_by": "agent", "origin": "CAMPAIGN", "source_refs": [ref(CLIFF)],
     "data": {"challenge": "cliff", "entry_id": "u1dg1erq1fwd", "score": 2339, "unit": "rating",
              "rank": None, "submitted_at": "2026-12-16T00:00:00+08:00",
              "note": "4-0-0; vs quacker-yyc 5-1 (lost 1 round)"}},
    {"id": "ATT:cliff:2l2va58de560", "type": "CompetitionAttempt", "schema_version": "0.2.0",
     "label": "cliff final5 attempt 2l2va58de560 (rating 2539, #1)", "recorded_at": NOW,
     "created_by": "agent", "origin": "CAMPAIGN", "source_refs": [ref(CLIFF)],
     "data": {"challenge": "cliff", "entry_id": "2l2va58de560", "score": 2539, "unit": "rating",
              "rank": 1, "submitted_at": "2026-12-16T00:00:00+08:00",
              "note": "4-0-0 all 6-0; cand-cliff-final5"}},
    {"id": "ATT:wobbly-raft:bfro33g9ckxd", "type": "CompetitionAttempt", "schema_version": "0.2.0",
     "label": "wobbly-sp4 attempt bfro33g9ckxd (rating 2090, #1 provisional)", "recorded_at": NOW,
     "created_by": "agent", "origin": "CAMPAIGN", "source_refs": [ref(WOBBLY)],
     "data": {"challenge": "wobbly-raft", "entry_id": "bfro33g9ckxd", "score": 2090, "unit": "rating",
              "rank": 1, "submitted_at": "2026-12-16T00:00:00+08:00",
              "note": "3-0-0 all 6-0; replaces er10ycl5woty (A1)"}},
    {"id": "ATT:wheel:h6yclfb3kvkv", "type": "CompetitionAttempt", "schema_version": "0.2.0",
     "label": "wheel-r37c attempt h6yclfb3kvkv hidden 5.15 s (not on board)", "recorded_at": NOW,
     "created_by": "agent", "origin": "CAMPAIGN", "source_refs": [ref(WHEEL)],
     "data": {"challenge": "wheel", "entry_id": "h6yclfb3kvkv", "score": 5.15, "unit": "s",
              "rank": None, "submitted_at": "2026-12-16T00:00:00+08:00",
              "note": "best-12-of-24 hidden; not on board (standing r37 chain 5.08 s #3)"}},
    {"id": "ATT:sumo:pvl1vjvewbyn", "type": "CompetitionAttempt", "schema_version": "0.2.0",
     "label": "sumo-ba60 attempt pvl1vjvewbyn (rating 1569 first 3 matches)", "recorded_at": NOW,
     "created_by": "agent", "origin": "CAMPAIGN", "source_refs": [ref(SUMO)],
     "data": {"challenge": "sumo", "entry_id": "pvl1vjvewbyn", "score": 1569, "unit": "rating",
              "rank": None, "submitted_at": "2026-12-16T00:00:00+08:00",
              "note": "1-2-0 first 3 matches; rating 1569 (K76 header records 1576 at a later read)"}},
]

leaderboards = [
    {"id": "LB:cliff:2026-12-16", "type": "LeaderboardSnapshot", "schema_version": "0.2.0",
     "label": "cliff leaderboard 2026-12-16: @topprism 2539 #1", "recorded_at": NOW,
     "created_by": "agent", "origin": "CAMPAIGN", "source_refs": [ref(CLIFF)],
     "data": {"challenge": "cliff", "observed_at": "2026-12-16T23:00:00+08:00", "our_rating": 2539,
              "holder": "topprism", "record_value": None, "rank": 1}},
    {"id": "LB:wobbly-raft:2026-12-16", "type": "LeaderboardSnapshot", "schema_version": "0.2.0",
     "label": "wobbly-raft leaderboard 2026-12-16: @topprism 2090 #1", "recorded_at": NOW,
     "created_by": "agent", "origin": "CAMPAIGN", "source_refs": [ref(WOBBLY)],
     "data": {"challenge": "wobbly-raft", "observed_at": "2026-12-16T23:00:00+08:00", "our_rating": 2090,
              "holder": "topprism", "record_value": None, "rank": 1}},
    {"id": "LB:wheel:2026-12-16", "type": "LeaderboardSnapshot", "schema_version": "0.2.0",
     "label": "wheel leaderboard 2026-12-16: us 5.08 s #3, record 4.53 s", "recorded_at": NOW,
     "created_by": "agent", "origin": "CAMPAIGN", "source_refs": [ref(WHEEL)],
     "data": {"challenge": "wheel", "observed_at": "2026-12-16T23:00:00+08:00", "our_record": 5.08,
              "holder": "quacker-yyc", "record_value": 4.53, "rank": 3}},
    {"id": "LB:sumo:2026-12-16", "type": "LeaderboardSnapshot", "schema_version": "0.2.0",
     "label": "sumo leaderboard 2026-12-16: us 1569, leader rosclaw 1797", "recorded_at": NOW,
     "created_by": "agent", "origin": "CAMPAIGN", "source_refs": [ref(SUMO), ref(K77)],
     "data": {"challenge": "sumo", "observed_at": "2026-12-16T23:00:00+08:00", "our_rating": 1569,
              "holder": "rosclaw", "record_value": 1797, "rank": None}},
]

# ---------------------------------------------------------------- obs / claims / artifacts
obs_cliff = obs("OBS:cliff:cliff-ranking-journey-2026-12-16",
                "cliff rating journey 1702->2539 (hard20, final2..final5); final6 gate failed",
                "cliff arena rating: hard20 baseline 1702 (attempt e2eeroyaxin3); final2 2001 (+299, "
                "attempt fzzmkzcp627o); final3 2095 then converged 2399 (9-0, attempt cfsfae83m1v7); "
                "final4 2339 (4-0, lost 1 round to quacker-yyc, attempt u1dg1erq1fwd); final5 2539 "
                "(4-0 all 6-0, attempt 2l2va58de560). final5 gate: head-to-head 32-0, house all-tier "
                "32-0, falls 13/16/14 (all improved), head-to-head falls 21->10, net summit 2.3-2.4 s. "
                "final6: head-to-head 32-0 and net 2.2-2.3 s but house:hard 31-1 broke 32-0 and falls "
                "rose -> gate failed, not submitted; recorded as template limit of pure self-play + w_up 0.2.",
                [CLIFF, CLIFF_DS, K77])
clm_cliff = clm("CLM:cliff:selfplay-dual-gate-template-2026-12-16",
                "cliff 自博弈双门（头对头 32-0 + 净时间/摔倒约束）模板成立；纯自博弈+w_up0.2 达模板极限",
                "In cliff, a self-play gate (OPPONENT=current strongest policy, TS head-to-head) "
                "predicts arena outcome when paired with dual acceptance criteria (head-to-head 32-0 "
                "AND net summit time / fall constraints). final2..final4 showed head-to-head 32-0 "
                "alone is insufficient (final4 5-1 vs quacker-yyc with 54 aggregate falls); adding "
                "w_up 0.1->0.2 in final5 cut falls and raised speed simultaneously (rating 2539, "
                "4x6-0). final6 failed the house:hard leg (31-1) -> the fixed-w_up-0.2 pure-push "
                "template reached its limit; further iteration needs a different constraint design.",
                "cliff Duel v1 campaign 2026-12-15/16 (final2..final6)", "MEASURED",
                "Single-task campaign; official receipts transcribed from RESULTS.md, not re-queried live; "
                "final5 rating is provisional 4-0-0 at record time.", [CLIFF, CLIFF_DS, K77])
obs_wobbly = obs("OBS:wobbly:sp4-gate-pass-2026-12-16",
                 "wobbly sp1..sp4 链：sp4 双面板过门禁并取得榜 #1 (2090)",
                 "wobbly-raft self-play chain: sp1 (A1 opponent) vs A1 63%/60% but house:hard 44/45 -> "
                 "not submitted; sp2 (mirror vs sp1) TS 0.25 due to mass draws -> template changed to "
                 "iteration against A1; sp3 (A1 0.8 + house:hard 0.2) vs A1 56%/69%, hard 45/43 -> "
                 "not submitted; sp4 (sp3 + w_up 0.1->0.2) panels 8-31 vs A1 30-18 (63%) / hard 48/48, "
                 "40-63 vs A1 34-14 (71%) / hard 46/48 -> gate passed and submitted: entry "
                 "bfro33g9ckxd rating 2090 (3-0-0) #1 provisional, replacing er10ycl5woty (A1).",
                 [WOBBLY, K77])
clm_wobbly = clm("CLM:wobbly:sp4-wup-lever-2026-12-16",
                 "wobbly 混合对手（A1 0.8 + hard 0.2）自博弈 + w_up 0.1→0.2 修回落护栏并稳过双面板门禁",
                 "On wobbly-raft, iterating against the incumbent A1 with a 0.2 house:hard mix "
                 "(sp3) held vs-A1 win rate (~62%) but failed the house:hard guard rail (45/43 of 48); "
                 "raising w_up 0.1->0.2 on the same config (sp4) restored hard to 48/48 and 46/48 "
                 "across the two independent panels while keeping vs-A1 at 63%/71%, passing the "
                 "gate and reaching #1 (rating 2090). Mirror self-play (sp2) is unusable in this "
                 "duel class because mass draws dominate (TS 0.25).",
                 "wobbly-raft Duel v5 campaign 2026-12-16 (sp1..sp4)", "MEASURED",
                 "Rating 2090 is provisional (3-0-0); receivers transcribed from PROBE-SETUP.md.",
                 [WOBBLY, K77])
obs_wheel = obs("OBS:wheel:r37c-local-gate-pass-not-on-board-2026-12-16",
                "wheel-r37c：本地冻结 G2 PASS（-0.1756 s），官方 hidden 5.15 s 未上板",
                "wheel-r37c (20 min continuation from r37 chain ckpt-41500672) passed the frozen G2 "
                "gate: best-16-of-32 5.138 s vs reference bg_212 5.2812 s, paired delta -0.1756 s, "
                "t95CI [-0.2193, -0.1319], 31/32 faster. Official attempt h6yclfb3kvkv: hidden "
                "24-seed best-12-of-24 = 5.15 s (24/24 finished) -> 'not your best attempt on this "
                "challenge, so not on the board'; the standing r37 chain entry at 5.08 s (#3) remains.",
                [WHEEL, K77])
clm_wheel = clm("CLM:wheel:local-gate-vs-hidden-gap-2026-12-16",
                "wheel 本地 G2 改善（约 0.07–0.14 s）落在 hidden 池约 0.1 s 的跨池差/噪声内，最终裁决以官方 hidden 回执为准",
                "A local frozen-gate improvement (best-16-of-32 -0.074 s vs the r37 candidate, "
                "-0.176 s vs bg_212) did not convert on the official hidden 24-seed pool (5.15 s vs "
                "the standing 5.08 s). Interpretation recorded in RESULTS: the local gate gain lies "
                "within the ~0.1 s cross-pool gap/noise; the official hidden receipt is the final "
                "verdict and the board entry stays with the r37 chain (5.08 s, rank 3).",
                "wheel Duel v2 campaign 2026-12-16", "MEASURED",
                "One 20-min continuation; hidden vs local pool difference not decomposed further.",
                [WHEEL, K77])
obs_sumo = obs("OBS:sumo:fc1-and-ba120-rejected-2026-12-16",
               "sumo fc1 与 ba120 预注册门禁双 REJECT（camper 腿挂）；sumo 转保守模式",
               "sumo-fc1 (60 min stock, field medium 0.4 + hard 0.4 + camper 0.2, w_up 0.2 + "
               "w_endgame 2.0): TS best 0.8646; camper 0.754 (76/19/17) <0.78; hard 0.830; vs ba60 "
               "0.419 (43/61/8) -> REJECT. sumo-ba120 (board_aligned 120 min fresh stock, 54.67M "
               "steps): TS 0.938, hard 0.844, vs ba60 0.554, but camper 0.705 (79/112 = 75W/29L/8D) "
               "<0.78 and below the same-pool ba60 baseline 0.732 -> REJECT. Disposition: sumo moves "
               "to conservative mode (ba60 incumbent + rated rotation, no further sumo training budget).",
               [SUMO, K77])
clm_sumo = clm("CLM:sumo:pool-missing-archetype-overestimate-2026-12-16",
               "TS 池缺对手类（camper）会系统性过估：第三例（K75 TS-pool-winner-reversed、fc1 并列 best 门禁分差、ba120 0.938 掩盖 0.705）",
               "sumo-ba120: TS panel (medium+hard only) read 0.938 while the 8-63 camper panel read "
               "0.705 (below the ba60 same-pool baseline 0.732). Together with K75's TS-pool-winner-"
               "reversed and fc1's tied best checkpoints diverging on the gate pool, this is the "
               "third instance of the pool-missing-archetype overestimate pattern: a development "
               "pool that omits the opponent class overestimates the gate and must not replace the "
               "pre-registered gate panels.",
               "sumo 2026-12-16 + wheel K75 2026-12-12 evidence", "MEASURED",
               "Cross-task pattern inferred from three campaign instances, not a controlled study.",
               [SUMO, K77, "kb/K75-wheel-r37-chain-frozen-gate-pass-and-dual-reference-2026-12-12.md"])
obs_gpurush = obs("OBS:gpu-rush:baseline-blocked-2026-12-15",
                  "gpu-rush 基线探针被缺失 house bots 阻断（安装 CLI 无 gpu-rush-1v1 baselines）",
                  "Launching gpurush-base20 exited 1: opponent 'house:medium' has no such house bot "
                  "for gpu-rush-1v1; the installed duckbench CLI baselines/ contains only cliff, "
                  "egg-run, mamas-brood, seesaw-race, sumo, wobbly-raft (re-confirmed at runtime "
                  "cli 0.3.87 / kit 1.31.2); there is no house-bot fetch mechanism. Verdict: probe "
                  "blocked by missing assets, no fake opponent; Face C rerouted to cliff. Revive by "
                  "upgrading the CLI and re-checking baselines.",
                  [GPURUSH, K77])
clm_debt = clm("CLM:campaign:2026-12-16-rounds-gpt-debt",
               "2026-12-15/16 cliff/wobbly/wheel/sumo 各轮有实测读数但尚未做 SOP 要求的 GPT 总结讨论（欠账）",
               "Per kb/SOP-round-close-gpt-2026-12-12.md §1, every round with new measured readings "
               "must be closed with a GPT summary discussion whose verdict text is registered "
               "verbatim (ART: origin EXTERNAL, sha256). The 2026-12-15/16 cliff self-play chain, "
               "wobbly sp1..sp4, wheel-r37c, sumo-fc1 and sumo-ba120 rounds produced new readings "
               "but no GPT verdict text has been landed under kb/external/ yet; they are registered "
               "as facts only (K77) and this debt must be paid before the next round starts (SOP §4) "
               "- it cannot be settled with a retrospective sentence.",
               "cliff/wobbly-raft/wheel/sumo rounds 2026-12-15/16", "ANECDOTAL",
               "Self-reported governance gap; no external verdict exists yet.",
               [K77, "kb/SOP-round-close-gpt-2026-12-12.md"])

arts = [
    art("ART:K77-2026-12-16-campaign-results", K77, "raw evidence: K77 - 2026-12-15/16 campaign results"),
    art("ART:cliff-RESULTS-2026-12-16", CLIFF, "raw evidence: cliff campaign RESULTS.md (hard20..final6)"),
    art("ART:cliff-DAYS-SUMMARY-2026-12-16", CLIFF_DS, "raw evidence: DuckBench 12-12..12-16 DAYS-SUMMARY"),
    art("ART:wobbly-selfplay-PROBE-SETUP-2026-12-16", WOBBLY, "raw evidence: wobbly-raft self-play PROBE-SETUP (sp1..sp4)"),
    art("ART:wheel-RESULTS-2026-12-16", WHEEL, "raw evidence: wheel-r37c RESULTS.md (G2 gate + hidden receipt)"),
    art("ART:wheel-g2-panel-r37c-2026-12-16", WHEEL_G2, "raw evidence: wheel-r37c G2 panel JSON (candidate)"),
    art("ART:wheel-g2-panel-bg212-2026-12-16", WHEEL_BG, "raw evidence: wheel G2 panel JSON (reference bg_212)"),
    art("ART:sumo-RESULTS-current-2026-12-16", SUMO, "raw evidence: sumo RESULTS.md at its current bytes (includes fc1/ba120)"),
    art("ART:gpu-rush-PROBE-SETUP-2026-12-15", GPURUSH, "raw evidence: gpu-rush baseline probe PROBE-SETUP (blocked)"),
]

knowledge_new = [obs_cliff, clm_cliff, obs_wobbly, clm_wobbly, obs_wheel, clm_wheel,
                 obs_sumo, clm_sumo, obs_gpurush, clm_debt] + arts + attempts + leaderboards

# ---------------------------------------------------------------- relations
relations = [
    {"from": "EXP:cliff:selfplay-chain", "relation": "PRODUCES", "to": "RUN:cliff:final5"},
    {"from": "EXP:cliff:selfplay-chain", "relation": "PRODUCES", "to": "RUN:cliff:final6"},
    {"from": "EXP:wobbly:selfplay-chain-2026-12-16", "relation": "PRODUCES", "to": "RUN:wobbly:sp4"},
    {"from": "EXP:wheel:r37c-followup", "relation": "PRODUCES", "to": "RUN:wheel:r37c"},
    {"from": "EXP:sumo:fc1", "relation": "PRODUCES", "to": "RUN:sumo:fc1"},
    {"from": "EXP:sumo:ba120", "relation": "PRODUCES", "to": "RUN:sumo:ba120"},
    {"from": "RUN:wheel:r37c", "relation": "EXECUTED_VIA", "to": "EV:wheel:r37c:g2-s839"},
    {"from": "RUN:wheel:r37c", "relation": "EXECUTED_VIA", "to": "EV:wheel:r37c:hidden24"},
    {"from": "RUN:sumo:fc1", "relation": "EXECUTED_VIA", "to": "EV:sumo:fc1:camper-8-63"},
    {"from": "RUN:sumo:ba120", "relation": "EXECUTED_VIA", "to": "EV:sumo:ba120:camper-8-63"},
    {"from": "RES:wheel:r37c:g2-delta", "relation": "EVALUATED_ON", "to": "EV:wheel:r37c:g2-s839"},
    {"from": "RES:wheel:r37c:g2-delta", "relation": "EVALUATED_ON", "to": T_WHEEL},
    {"from": "RES:wheel:r37c:hidden", "relation": "EVALUATED_ON", "to": "EV:wheel:r37c:hidden24"},
    {"from": "RES:sumo:fc1:camper", "relation": "EVALUATED_ON", "to": "EV:sumo:fc1:camper-8-63"},
    {"from": "RES:sumo:ba120:camper", "relation": "EVALUATED_ON", "to": "EV:sumo:ba120:camper-8-63"},
    {"from": "RES:wobbly:sp4:rating", "relation": "EVALUATED_ON", "to": T_WOBBLY},
    {"from": "RES:cliff:final5:rating", "relation": "EVALUATED_ON", "to": T_CLIFF},
    {"from": "OBS:cliff:cliff-ranking-journey-2026-12-16", "relation": "SUPPORTS", "to": "CLM:cliff:selfplay-dual-gate-template-2026-12-16"},
    {"from": "OBS:cliff:cliff-ranking-journey-2026-12-16", "relation": "BOUND_TO", "to": T_CLIFF},
    {"from": "CLM:cliff:selfplay-dual-gate-template-2026-12-16", "relation": "DEPENDS_ON", "to": "ATT:cliff:2l2va58de560"},
    {"from": "ATT:cliff:2l2va58de560", "relation": "SUPPORTS", "to": "CLM:cliff:selfplay-dual-gate-template-2026-12-16"},
    {"from": "ATT:cliff:e2eeroyaxin3", "relation": "BOUND_TO", "to": T_CLIFF},
    {"from": "ATT:cliff:fzzmkzcp627o", "relation": "BOUND_TO", "to": T_CLIFF},
    {"from": "ATT:cliff:cfsfae83m1v7", "relation": "BOUND_TO", "to": T_CLIFF},
    {"from": "ATT:cliff:u1dg1erq1fwd", "relation": "BOUND_TO", "to": T_CLIFF},
    {"from": "ATT:cliff:2l2va58de560", "relation": "BOUND_TO", "to": T_CLIFF},
    {"from": "LB:cliff:2026-12-16", "relation": "BOUND_TO", "to": T_CLIFF},
    {"from": "LB:wobbly-raft:2026-12-16", "relation": "BOUND_TO", "to": T_WOBBLY},
    {"from": "LB:wheel:2026-12-16", "relation": "BOUND_TO", "to": T_WHEEL},
    {"from": "LB:sumo:2026-12-16", "relation": "BOUND_TO", "to": T_SUMO},
    {"from": "OBS:wobbly:sp4-gate-pass-2026-12-16", "relation": "SUPPORTS", "to": "CLM:wobbly:sp4-wup-lever-2026-12-16"},
    {"from": "OBS:wobbly:sp4-gate-pass-2026-12-16", "relation": "BOUND_TO", "to": T_WOBBLY},
    {"from": "CLM:wobbly:sp4-wup-lever-2026-12-16", "relation": "DEPENDS_ON", "to": "ATT:wobbly-raft:bfro33g9ckxd"},
    {"from": "ATT:wobbly-raft:bfro33g9ckxd", "relation": "SUPPORTS", "to": "CLM:wobbly:sp4-wup-lever-2026-12-16"},
    {"from": "ATT:wobbly-raft:bfro33g9ckxd", "relation": "BOUND_TO", "to": T_WOBBLY},
    {"from": "OBS:wheel:r37c-local-gate-pass-not-on-board-2026-12-16", "relation": "SUPPORTS", "to": "CLM:wheel:local-gate-vs-hidden-gap-2026-12-16"},
    {"from": "OBS:wheel:r37c-local-gate-pass-not-on-board-2026-12-16", "relation": "BOUND_TO", "to": T_WHEEL},
    {"from": "RES:wheel:r37c:g2-delta", "relation": "SUPPORTS", "to": "CLM:wheel:local-gate-vs-hidden-gap-2026-12-16"},
    {"from": "RES:wheel:r37c:hidden", "relation": "SUPPORTS", "to": "CLM:wheel:local-gate-vs-hidden-gap-2026-12-16"},
    {"from": "ATT:wheel:h6yclfb3kvkv", "relation": "BOUND_TO", "to": T_WHEEL},
    {"from": "ATT:wheel:h6yclfb3kvkv", "relation": "SUPPORTS", "to": "CLM:wheel:local-gate-vs-hidden-gap-2026-12-16"},
    {"from": "OBS:sumo:fc1-and-ba120-rejected-2026-12-16", "relation": "SUPPORTS", "to": "CLM:sumo:pool-missing-archetype-overestimate-2026-12-16"},
    {"from": "OBS:sumo:fc1-and-ba120-rejected-2026-12-16", "relation": "BOUND_TO", "to": T_SUMO},
    {"from": "RES:sumo:fc1:camper", "relation": "SUPPORTS", "to": "CLM:sumo:pool-missing-archetype-overestimate-2026-12-16"},
    {"from": "RES:sumo:ba120:camper", "relation": "SUPPORTS", "to": "CLM:sumo:pool-missing-archetype-overestimate-2026-12-16"},
    {"from": "ATT:sumo:pvl1vjvewbyn", "relation": "BOUND_TO", "to": T_SUMO},
    {"from": "OBS:gpu-rush:baseline-blocked-2026-12-15", "relation": "SUPPORTS", "to": "CLM:campaign:2026-12-16-rounds-gpt-debt"},
    {"from": "CLM:campaign:2026-12-16-rounds-gpt-debt", "relation": "DEPENDS_ON", "to": "CLM:cliff:selfplay-dual-gate-template-2026-12-16"},
    {"from": "CLM:campaign:2026-12-16-rounds-gpt-debt", "relation": "DEPENDS_ON", "to": "CLM:wobbly:sp4-wup-lever-2026-12-16"},
    {"from": "CLM:campaign:2026-12-16-rounds-gpt-debt", "relation": "DEPENDS_ON", "to": "CLM:wheel:local-gate-vs-hidden-gap-2026-12-16"},
    {"from": "CLM:campaign:2026-12-16-rounds-gpt-debt", "relation": "DEPENDS_ON", "to": "CLM:sumo:pool-missing-archetype-overestimate-2026-12-16"},
]

# artifact SUPPORTS links
art_targets = {
    "ART:K77-2026-12-16-campaign-results": ["OBS:cliff:cliff-ranking-journey-2026-12-16",
                                             "OBS:wobbly:sp4-gate-pass-2026-12-16",
                                             "OBS:wheel:r37c-local-gate-pass-not-on-board-2026-12-16",
                                             "OBS:sumo:fc1-and-ba120-rejected-2026-12-16",
                                             "OBS:gpu-rush:baseline-blocked-2026-12-15"],
    "ART:cliff-RESULTS-2026-12-16": ["OBS:cliff:cliff-ranking-journey-2026-12-16"],
    "ART:cliff-DAYS-SUMMARY-2026-12-16": ["OBS:cliff:cliff-ranking-journey-2026-12-16"],
    "ART:wobbly-selfplay-PROBE-SETUP-2026-12-16": ["OBS:wobbly:sp4-gate-pass-2026-12-16"],
    "ART:wheel-RESULTS-2026-12-16": ["OBS:wheel:r37c-local-gate-pass-not-on-board-2026-12-16"],
    "ART:wheel-g2-panel-r37c-2026-12-16": ["OBS:wheel:r37c-local-gate-pass-not-on-board-2026-12-16"],
    "ART:wheel-g2-panel-bg212-2026-12-16": ["OBS:wheel:r37c-local-gate-pass-not-on-board-2026-12-16"],
    "ART:sumo-RESULTS-current-2026-12-16": ["OBS:sumo:fc1-and-ba120-rejected-2026-12-16"],
    "ART:gpu-rush-PROBE-SETUP-2026-12-15": ["OBS:gpu-rush:baseline-blocked-2026-12-15"],
}
for art_id, targets in art_targets.items():
    for t in targets:
        relations.append({"from": art_id, "relation": "SUPPORTS", "to": t})

# ---------------------------------------------------------------- write
def existing_ids():
    ids = set()
    for name in ("domain", "assets", "experiments", "evaluations", "knowledge", "learning"):
        p = KB / f"{name}.jsonl"
        if not p.exists():
            continue
        with open(p, "rb") as fh:
            for raw in fh:
                if not raw.strip():
                    continue
                e = factlayer.loads_line(raw)
                ids.add(e.get("id"))
    return ids


def append_new(path: Path, records: list[dict], existing: set[str]) -> None:
    missing = [r for r in records if r["id"] not in existing]
    if not missing:
        print(f"{path.name}: nothing new")
        return
    with open(path, "a", encoding="utf-8") as fh:
        for r in missing:
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")
    print(f"{path.name}: appended {len(missing)}")


def upsert_small(path: Path, records: list[dict]) -> None:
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
    path.write_text("".join(out))
    print(f"{path.name}: {len(lines)} -> {len(out)} lines (replaced {replaced}, appended {len(mine) - replaced})")


def upsert_relations(records: list[dict]) -> None:
    path = KB / "relations.jsonl"
    lines = path.read_text().splitlines(keepends=True) if path.exists() else []
    seen, out, dropped = set(), [], 0
    for line in lines:
        if not line.strip():
            continue
        r = json.loads(line)
        key = (r["from"], r["relation"], r["to"])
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


existing = existing_ids()
append_new(KB / "knowledge.jsonl", knowledge_new, existing)
upsert_small(KB / "experiments.jsonl", [exp_cliff, exp_wobbly, exp_wheel, exp_sumo_fc1, exp_sumo_ba120, exp_gpurush])
upsert_small(KB / "evaluations.jsonl", runs + evals + results)
upsert_relations(relations)
print("registered K77")
