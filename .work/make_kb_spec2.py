import json, pathlib

TS = "2026-11-29T02:00:00Z"
K26 = {"kind": "REPOSITORY_FILE", "path": "kb/K26-steps-chain-rebuilt-on-windows.md",
       "sha256": None, "verification": "UNVERIFIED"}
RUN = {"kind": "REPOSITORY_FILE", "path": ".work/CHAIN_RUN.md",
       "sha256": None, "verification": "UNVERIFIED"}

records, relations = [], []


def rec(i, t, label, data, refs=None):
    records.append({"id": i, "type": t, "schema_version": "0.1.0", "label": label,
                    "recorded_at": TS, "created_by": "agent", "origin": "NATIVE",
                    "source_refs": refs or [], "data": data})


def rel(f, r, t):
    relations.append({"from": f, "relation": r, "to": t})



# ---- the protocols these measurements were made under (each MetricResult needs one) ----
rec("EPR:rate-floor", "EvaluationProtocol", "training rate floor measurement",
    {"evaluator_version": "scripts/rl/validate_budget.py (parse_log)",
     "seed_role": "not-a-seed-set (a timing window of the training log)",
     "metric_set": ["MET:rate:p90-sec-per-iter:v1"],
     "selection_policy": "P90 of the per-iteration intervals after dropping the cold-start window "
                         "and the ts_eval/final_export tail"}, [K26])
rec("EPR:selection-bias", "EvaluationProtocol", "selection-bias check on the reporting pool",
    {"evaluator_version": ".work/batch_eval.py",
     "seed_role": "check (8-71) plus a separate hold-out",
     "metric_set": ["MET:steps:best-half:v1"],
     "selection_policy": "rank the candidates on 8-71, then hold out 8-39 and 0-7"}, [RUN])
rec("EPR:budget-ledger", "EvaluationProtocol", "machine time accounting from the budget ledger",
    {"evaluator_version": "duck_rl/budget.py (ledger)",
     "seed_role": "not-a-seed-set (wall-clock accounting)",
     "metric_set": ["MET:budget:minutes:v1"],
     "selection_policy": "wall-clock minutes charged per segment, split by the segment's purpose"},
    [RUN])

# ---- evidence: the measured floor rate (and the interference spikes) ----
rec("ART:rate:floor", "EvidenceArtifact", "steps training log, thermally saturated (rate source)",
    {"path": "scripts/rl/logs/steps_s2b_saturated.log", "sha256": None, "verification": "UNVERIFIED"}, [K26])
rec("EV:rate:floor", "EvaluationRun", "floor rate of the steps training on this box",
    {"run_key": "steps_s2b_saturated", "evaluation_role": "RATE_MEASUREMENT",
     "sample_count": 93, "valid_count": 93, "execution_status": "COMPLETED",
     "method": "per-iteration intervals after dropping the cold-start window (20 min) and the "
               "ts_eval/final_export tail; P90 (not the mean, not the max)"}, [K26])
rec("RES:rate:floor", "MetricResult", "P90 floor rate of the steps training",
    {"value": 4.75, "unit": "s/iteration", "n_total": 93, "n_valid": 93,
     "verification_status": "VERIFIED",
     "note": "median 3.50, max 15.10 in the same window"}, [K26])
rel("EV:rate:floor", "PRODUCES", "RES:rate:floor")
rel("RES:rate:floor", "EVALUATED_ON", "EPR:local-8-71")
rel("RES:rate:floor", "SUPPORTS", "CLM:K26:rate")
rel("EV:rate:floor", "DEPENDS_ON", "ART:rate:floor")

rec("ART:rate:interference", "EvidenceArtifact", "the same log, showing the agent-interference spikes",
    {"path": ".work/omp_st_s2b.log", "sha256": None, "verification": "UNVERIFIED"}, [K26])
rec("EV:rate:interference", "EvaluationRun", "rate degradation while the agent ran batch evaluations",
    {"run_key": "omp_st_s2b", "evaluation_role": "RATE_MEASUREMENT",
     "sample_count": 8, "valid_count": 8, "execution_status": "COMPLETED",
     "method": "the interval-rate sequence across the agent's own eval batches: "
               "2.70 3.00 2.70 3.10 2.90 2.80 2.70 2.60 2.80 3.20 2.70 2.40 4.00 4.25 4.00 3.50 3.70 4.30 ... 7.70 15.10 10.30 5.10"}, [K26])
rec("RES:rate:interference", "MetricResult", "worst per-iteration rate while evaluations ran",
    {"value": 15.1, "unit": "s/iteration", "n_total": 8, "n_valid": 8,
     "verification_status": "VERIFIED",
     "note": "the clean window right after was 2.2-2.9 s/iter; over 9.4 h of continuous load the "
             "steady rate did not decay (s2b#2 2.67 s/iter average, s2c 2.27 s/iter average)"}, [K26])
rel("EV:rate:interference", "PRODUCES", "RES:rate:interference")
rel("RES:rate:interference", "EVALUATED_ON", "EPR:rate-floor")
rel("RES:rate:interference", "SUPPORTS", "CLM:K26:interference")
rel("EV:rate:interference", "DEPENDS_ON", "ART:rate:interference")

# ---- evidence: picking on the reporting pool is worse than the toolkit's own pick ----
rec("ART:select:pick", "EvidenceArtifact", "candidate scores on 8-71 vs the toolkit's export",
    {"path": ".work/batch_eval_omp_st_s2.json", "sha256": None, "verification": "UNVERIFIED"}, [RUN])
rec("EV:select:pick", "EvaluationRun", "does picking a checkpoint on the reporting pool help?",
    {"run_key": "omp_st_s2", "evaluation_role": "SELECTION_BIAS_CHECK",
     "sample_count": 41, "valid_count": 41, "execution_status": "COMPLETED",
     "method": "score every candidate of omp_st_s2 on 8-71 and compare the best of them with the "
               "toolkit's own export (best-by-TS on seeds 100-115)"}, [RUN])
rec("RES:select:pick", "MetricResult", "how much worse the 8-71-selected candidate is",
    {"value": 0.034, "unit": "s (worse than the toolkit's own pick)", "n_total": 3, "n_valid": 3,
     "verification_status": "VERIFIED",
     "note": "toolkit export 6.529 on 8-71; the three best 8-71 candidates were 6.563 / 6.606 / 6.632"}, [RUN])
rel("EV:select:pick", "PRODUCES", "RES:select:pick")
rel("RES:select:pick", "EVALUATED_ON", "EPR:selection-bias")
rel("RES:select:pick", "SUPPORTS", "CLM:K26:select")
rel("EV:select:pick", "DEPENDS_ON", "ART:select:pick")

# ---- evidence: where the machine hours went ----
rec("ART:chain:spend", "EvidenceArtifact", "the chain's budget ledger",
    {"path": "duck-rl/budget-ledger.jsonl", "sha256": None, "verification": "UNVERIFIED"}, [RUN])
rec("EV:chain:spend", "EvaluationRun", "machine time spent per chain segment",
    {"run_key": "duckbench-rir-steps-chain-20261128", "evaluation_role": "BUDGET_ACCOUNTING",
     "sample_count": 4, "valid_count": 4, "execution_status": "COMPLETED",
     "method": "wall-clock minutes charged to the budget ledger per segment, and what each segment "
               "was for"}, [RUN])
rec("RES:chain:spend", "MetricResult", "machine minutes spent on baseline reproduction vs the hypothesis",
    {"value": 293.8, "unit": "min (REPRODUCE_BASELINE segments t0+s2)", "n_total": 3, "n_valid": 3,
     "verification_status": "VERIFIED",
     "note": "t0 40.5 + s2 38.3 = 78.8 min plus s2b 215 min; only s2c (the TEST_HYPOTHESIS segment) "
             "can produce a number that is not already published"}, [RUN])
rel("EV:chain:spend", "PRODUCES", "RES:chain:spend")
rel("RES:chain:spend", "EVALUATED_ON", "EPR:budget-ledger")
rel("RES:chain:spend", "SUPPORTS", "CLM:K26:budget")
rel("EV:chain:spend", "DEPENDS_ON", "ART:chain:spend")

pathlib.Path(".work/kb_spec_evidence.json").write_text(
    json.dumps({"records": records, "relations": relations}, ensure_ascii=False, indent=1), encoding="utf-8")
print(f"  spec: {len(records)} records, {len(relations)} relations")
