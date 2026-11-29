#!/usr/bin/env python3
"""track_run.py -- the run ledger: one MLflow run per training stage or evaluation.

Why this exists (2026-11-29):
The run records were scattered across four places: `.work/chain_progress.json` (gate
results), `duck-rl/budget-ledger.jsonl` (wall clock), `.work/<label>.log` (the training
log) and `.work/gate_<label>_<pool>.json` (per-pool evaluations). Comparing "which stage
actually moved the number" meant reading them by hand, and another agent working in the
same repository had the same problem with a different set of files.

MLflow is the right tool for exactly that layer: a uniform run record with params, metrics
and artifacts, comparable across runs and across agents.

**What MLflow is NOT here**: the truth layer. The knowledge ledger (kb/data/*.jsonl) keeps
the claims, the evidence chains, the applicability scopes and the content hashes; an MLflow
run id is recorded there as one more artifact reference. The rule:
  - MLflow = the ledger of RUNS (what was executed, with what parameters, what came out)
  - the KB   = the ledger of KNOWLEDGE (what we concluded, and how far it reaches)
Neither may silently replace the other, and the KB validator does not read MLflow.

Usage:
  python scripts/rl/track_run.py --label omp_st_s2c --manifest scripts/rl/run_manifest.json
  python scripts/rl/track_run.py --label omp_st_s2c --backfill     # from existing logs
  python scripts/rl/track_run.py --compare omp_st_s2b omp_st_s2c    # the comparison the
                                                                     # ledger used to forbid
"""
from __future__ import annotations

import argparse
import json
import os
import pathlib
import re
import sys

# GitPython (used by mlflow to stamp the code version onto every run) needs to be told which
# git executable to trust on this machine, and it must be set BEFORE mlflow is imported.
# Without it every run logs "Bad git executable" and the run carries no commit SHA -- i.e. the
# run ledger would not know which code produced the numbers.
_GIT_DIR = r"C:\Program Files\Git\cmd"
if os.path.isdir(_GIT_DIR):
    os.environ["GIT_PYTHON_GIT_EXECUTABLE"] = os.path.join(_GIT_DIR, "git.exe")
    os.environ["PATH"] = _GIT_DIR + os.pathsep + os.environ.get("PATH", "")

ROOT = pathlib.Path(__file__).resolve().parents[2]
WORK = ROOT / ".work"
# MLflow 3.x put the file store into maintenance mode; the supported local backend is SQLite.
# The DB is a local artefact -- the knowledge ledger holds the durable record (run_id + hashes).
MLFLOW_DB = ROOT / "mlflow.db"
MLFLOW_ARTIFACTS = WORK / "mlflow_artifacts"
TRACKING_URI = f"sqlite:///{MLFLOW_DB.as_posix()}"
EXPERIMENT = "duckbench-steps"

# the seeds pools, and which of them are gates vs reporting only
POOLS = {"8_71": "8-71", "8_39": "8-39", "0_7": "0-7"}
POOL_ROLE = {"8-71": "selection", "8-39": "blind hold-out", "0-7": "report only"}


def parse_log(path: pathlib.Path) -> dict:
    """pull the run facts out of the kit's training log"""
    facts: dict = {"iters": None, "wall_s": None, "rate_p50": None, "rate_p90": None,
                   "evals": [], "exported": None}
    if not path.exists():
        return facts
    txt = path.read_text(encoding="utf-8", errors="replace")
    rows = re.findall(r"it +(\d+) steps +\d+ t +(\d+)s sps +(\d+)", txt)
    if rows:
        facts["iters"] = int(rows[-1][0])
        facts["wall_s"] = int(rows[-1][1])
        # The "t" column is CUMULATIVE wall clock and the log prints every N iterations, so
        # the per-INTERVAL seconds are not the per-ITERATION seconds. Divide by the iteration
        # delta: a metric labelled s/iter that is actually s/10-iter is exactly the kind of
        # false number this project keeps having to delete.
        its = [int(r[0]) for r in rows]
        walls = [int(r[1]) for r in rows]
        rates = []
        for i in range(1, len(rows)):
            d_it = its[i] - its[i - 1]
            d_w = walls[i] - walls[i - 1]
            if d_it > 0 and d_w > 0:
                rates.append(d_w / d_it)
        if rates:
            rates.sort()
            facts["rate_p50"] = round(rates[len(rates) // 2], 4)
            facts["rate_p90"] = round(rates[min(len(rates) - 1, int(round(0.9 * len(rates))))], 4)
            facts["rate_min"] = round(rates[0], 4)
            facts["rate_max"] = round(rates[-1], 4)
    facts["evals"] = [float(x) for x in re.findall(r"best 8 of 16 ([0-9.]+) s", txt)]
    m = re.search(r"exported duck-strategy/1 (.+)", txt)
    if m:
        facts["exported"] = m.group(1).strip()
    return facts


def load_gates(label: str) -> dict:
    out = {}
    for tag, pool in POOLS.items():
        p = WORK / f"gate_{label}_{tag}.json"
        if not p.exists():
            continue
        d = json.loads(p.read_text(encoding="utf-8"))
        seeds = d.get("seeds") or []
        eff = [float(s["result"]) if (s.get("finished") and s.get("result") is not None) else 30.0
               for s in seeds]
        eff_sorted = sorted(eff)
        out[pool] = {
            "best_half": d.get("result"),
            "worst_result": d.get("worst_result"),
            "n": len(seeds),
            "n_failed": sum(1 for s in seeds if not s.get("finished")),
            "median": (eff_sorted[len(eff_sorted) // 2] if eff_sorted else None),
            "max": (eff_sorted[-1] if eff_sorted else None),
            "role": POOL_ROLE[pool],
            "path": str(p.relative_to(ROOT)),
        }
    return out


def log_run(label: str, manifest: dict | None, facts: dict, gates: dict, extra_tags: dict) -> tuple[str, str]:
    import mlflow

    mlflow.set_tracking_uri(TRACKING_URI)
    MLFLOW_ARTIFACTS.mkdir(parents=True, exist_ok=True)
    # the artefact location belongs to the experiment (set_experiment takes no such kwarg in 3.x)
    exp = mlflow.get_experiment_by_name(EXPERIMENT)
    if exp is None:
        exp_id = mlflow.create_experiment(EXPERIMENT, artifact_location=MLFLOW_ARTIFACTS.as_uri())
    else:
        exp_id = exp.experiment_id
    with mlflow.start_run(run_name=label, experiment_id=exp_id,
                          tags={**extra_tags, "label": label}) as run:
        # params: the contract's declared values (what we promised before running)
        for seg in (manifest or {}).get("segments", []):
            if seg.get("label") == label or not seg.get("label"):
                for k in ("purpose", "config", "seed", "init_from", "target_steps",
                          "wall_clock_minutes", "gate_seed_set", "p90_sec_per_iter",
                          "rate_source_log", "warmup_dropped_minutes", "concurrent_load_verified"):
                    if k in seg:
                        mlflow.log_param(k, seg[k])
                break
        mlflow.set_tags({"stage": label, **{k: str(v) for k, v in extra_tags.items()}})
        # metrics: what actually happened
        if facts.get("iters"):
            mlflow.log_metric("iters_done", facts["iters"])
        if facts.get("wall_s"):
            mlflow.log_metric("wall_clock_s", facts["wall_s"])
        for k in ("rate_p50", "rate_p90", "rate_min", "rate_max"):
            if facts.get(k) is not None:
                mlflow.log_metric(f"{k}_s_per_iter", facts[k])
        if facts.get("evals"):
            mlflow.log_metric("ts_eval_best_half_min", min(facts["evals"]))
            mlflow.log_metric("ts_eval_count", len(facts["evals"]))
        for pool, g in gates.items():
            for k in ("best_half", "worst_result", "median", "max", "n", "n_failed"):
                if g.get(k) is not None:
                    mlflow.log_metric(f"{pool}_{k}", g[k])
        # artifacts: the files that back the numbers
        for name in (f"{label}.log", f"gate_{label}_8_71.json", f"gate_{label}_8_39.json",
                     f"gate_{label}_0_7.json"):
            p = WORK / name
            if p.exists():
                mlflow.log_artifact(str(p), artifact_path=name)
        sub = ROOT / "duck-rl" / "submissions" / label / "submission.json"
        if sub.exists():
            mlflow.log_artifact(str(sub), artifact_path="submission.json")
        return run.info.run_id, run.info.experiment_id


def compare(labels: list[str]) -> None:
    """the comparison the scattered files used to forbid: same pools, full distributions"""
    rows = []
    for label in labels:
        gates = load_gates(label)
        facts = parse_log(WORK / f"{label}.log")
        rows.append((label, facts, gates))
    pools = [p for p in POOLS.values() if all(p in g for _, _, g in rows)]
    hdr = f"{'stage':<14}" + "".join(f"{p + ' best/med/max':<28}" for p in pools) + "iters"
    print(hdr)
    print("-" * len(hdr))
    for label, facts, gates in rows:
        line = f"{label:<14}"
        for p in pools:
            g = gates[p]
            line += f"{g['best_half']}/{g['median']}/{g['max']} ({g['n_failed']} fail)".ljust(28)
        line += str(facts.get("iters"))
        print(line)
    print("\n  (best = the leaderboard's best-half; med/max = the full distribution the "
          "leaderboard metric hides)")


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--label")
    ap.add_argument("--manifest", default=str(ROOT / "scripts/rl/run_manifest.json"))
    ap.add_argument("--backfill", action="store_true")
    ap.add_argument("--compare", nargs="*")
    args = ap.parse_args(argv)

    if args.compare:
        compare(list(args.compare))
        return 0
    if not args.label:
        ap.print_help()
        return 2

    manifest = None
    mp = pathlib.Path(args.manifest)
    if mp.exists():
        manifest = json.loads(mp.read_text(encoding="utf-8"))
    facts = parse_log(WORK / f"{args.label}.log")
    gates = load_gates(args.label)
    prog = json.loads((WORK / "chain_progress.json").read_text(encoding="utf-8"))
    stage = prog.get("stages", {}).get(args.label, {})
    tags = {"purpose": "TEST_HYPOTHESIS" if args.label.endswith("s2c") else "REPRODUCE_BASELINE",
            "backfill": "true"}
    if stage.get("local") is not None:
        tags["local_best_half"] = str(stage["local"])
    run_id, exp_id = log_run(args.label, manifest, facts, gates, tags)
    uri = f"{TRACKING_URI} (experiment {exp_id}, run {run_id})"
    print(f"  logged {args.label}: run_id={run_id}")
    print(f"  uri: {uri}")
    print(f"  -> record this run_id in the knowledge ledger as an artifact reference")
    (WORK / f"mlflow_{args.label}.json").write_text(
        json.dumps({"label": args.label, "run_id": run_id, "experiment_id": exp_id, "uri": uri,
                    "params_source": str(mp), "gates": gates}, ensure_ascii=False, indent=1),
        encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
