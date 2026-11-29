import json, pathlib
TS = "2026-11-29T05:40:00Z"
K26 = {"kind": "REPOSITORY_FILE", "path": "kb/K26-steps-chain-rebuilt-on-windows.md",
       "sha256": None, "verification": "UNVERIFIED"}
records, relations = [], []
def rec(i, t, label, data, refs=None, origin="NATIVE"):
    records.append({"id": i, "type": t, "schema_version": "0.1.0", "label": label, "recorded_at": TS,
                    "created_by": "agent", "origin": origin, "source_refs": refs or [K26], "data": data})
def rel(f, r, t): relations.append({"from": f, "relation": r, "to": t})

# the MLflow run ledger, one resource per experiment
rec("LR:mlflow:steps-chain", "LearningResource", "the MLflow run ledger of this chain (4 stages)",
    {"resource_kind": "RUN_LEDGER", "artifact_ref": "mlflow.db", "version": "3.18.0",
     "origin_ref": "MLflow 3.18.0, local SQLite backend (sqlite:///mlflow.db), artifacts under "
                   ".work/mlflow_artifacts; written by scripts/rl/track_run.py",
     "topic": "params, metrics and artifacts for every training stage of the Steps chain",
     "role": "the ledger of RUNS; the knowledge ledger stays the authority on KNOWLEDGE",
     "not_a_truth_layer": "MLflow holds no claims; the KB records each run_id as an artifact reference",
     "experiments": ["duckbench-steps"]}, [K26])

# per-stage: the mlflow run id + the numbers that are now comparable
STAGES = {
    "omp_st_t0": ("864ae5b5d57d4f1997592be4224ce8f3", 1312, 2430, 1.8333, 2.0, 6.747, 2),
    "omp_st_s2": ("a88414b25bf64914950bb4d488bc4b92", 1240, 2297, 1.8571, 2.0, 6.529, 4),
    "omp_st_s2b": ("ad438caccb4944ea89fa95d4e71a8aad", 4830, 12886, 2.3000, 3.9, 5.867, 9),
    "omp_st_s2c": ("77c3f6d1f6674aff83c4e2fbb8d47d1f", 10520, 26996, 2.4000, 4.2, 5.257, 4),
}
for label, (rid, iters, wall, p50, p90, best, fails) in STAGES.items():
    rec(f"ART:mlflow:{label}", "EvidenceArtifact", f"the MLflow run record of {label}",
        {"path": "mlflow.db", "sha256": None, "verification": "UNVERIFIED",
         "mlflow_run_id": rid, "mlflow_experiment": "duckbench-steps",
         "mlflow_uri": f"sqlite:///D:/duckbench-rir/mlflow.db (run {rid})",
         "metrics": {"iters_done": iters, "wall_clock_s": wall,
                     "rate_p50_s_per_iter": p50, "rate_p90_s_per_iter": p90,
                     "8-71_best_half": best, "8-71_n_failed": fails},
         "note": "the run ledger is local (gitignored); the durable reference is this record plus "
                 "the hashed artefacts it points at"}, [K26])
    rel("LR:mlflow:steps-chain", "YIELDS_KNOWLEDGE", f"ART:mlflow:{label}")
    rel(f"ART:mlflow:{label}", "SUPPORTS", f"RUN:{label}" if label != "omp_st_s2c" else "RUN:omp_st_s2c")

pathlib.Path(".work/kb_spec_mlflow.json").write_text(
    json.dumps({"records": records, "relations": relations}, ensure_ascii=False, indent=1), encoding="utf-8")
print(f"  spec: {len(records)} records, {len(relations)} relations")
