#!/usr/bin/env python3
"""Build the E09 launch-timing closeout facts from the archived evidence package.

`closeout.json` is the machine-readable half of the P7 closeout: the numbers, the hashes, the
budget accounting and the per-schedule outcome. The prose half is the closeout document
(`duck-rl/docs/E09-launch-timing-closeout-v1-2026-12-10.md`) and the KB entry K56; both are
checked against this file by `tools/e09_closeout_selfcheck.py`.

Everything here is derived from the archived package - no episode is consumed, no simulation is
re-run.

Usage:
  python tools/e09_closeout_pack.py --package DIR [--check]
"""
import argparse
import hashlib
import json
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import e09_launch_timing as elt  # noqa: E402

PACKAGE_FILES = ("screen_evidence.json", "screen_evidence_v2_scored.json", "screen_verdict.json",
                 "reproof.json", "baseline_reconciliation.json")
GOLDEN_FILES = ("sn3_m0.json", "a1_m0.json", "b1_m0.json")
EPISODE_CAP = 136
CONFIRM_POOL = "16-39"


def _sha256_file(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def _clean(obj):
    """JSON has no NaN/Infinity: render every non-finite float as null (strict JSON)."""
    if isinstance(obj, float):
        return obj if math.isfinite(obj) else None
    if isinstance(obj, dict):
        return {k: _clean(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [_clean(v) for v in obj]
    return obj


def canonical(obj):
    return (json.dumps(_clean(obj), indent=2, sort_keys=True, default=float) + "\n").encode("utf-8")


def build(package):
    package = Path(package)
    raw = json.loads((package / "screen_evidence.json").read_text(encoding="utf-8"))
    scored = json.loads((package / "screen_evidence_v2_scored.json").read_text(encoding="utf-8"))
    recon = json.loads((package / "baseline_reconciliation.json").read_text(encoding="utf-8"))
    verdict = json.loads((package / "screen_verdict.json").read_text(encoding="utf-8"))
    reproof = json.loads((package / "reproof.json").read_text(encoding="utf-8"))

    per_schedule = []
    for s in scored["schedules"]:
        rows = s["per_seed"]
        falls = [r for r in rows if r["falls"] > 0]
        latencies = [float(r["total"]) for r in falls]
        per_schedule.append({
            "schedule": s["schedule"],
            "seeds": len(rows),
            "seeds_finished": sum(1 for r in rows if r["finished"]),
            "seeds_with_a_fall": len(falls),
            "all_finish": s["all_finish"],
            "zero_pre_finish_falls": s["zero_pre_finish_falls"],
            "l1_l2_efficacy": s["l1_l2_efficacy"],
            "fall_latency_s": {"min": min(latencies), "max": max(latencies)} if latencies else None,
            "mean_first_meter_s": s["mean_first_meter_s"],
            "mean_total_s": s["mean_total_s"],
            "gates": {k: {"mean": v["mean"], "ci_upper": v["ci_upper"], "passed": v["passed"]}
                      for k, v in s["gates"]["gates"].items()},
            "failed_gates": s["gates"]["failed_gates"],
            "degenerate_gates": s["gates"].get("degenerate_gates", []),
            "qualifies": s["qualifies"],
        })

    qualifying = [p for p in per_schedule if p["qualifies"]]
    policies = {arm: _sha256_file(path) for arm, path in elt.resolve_policies().items()}
    files = {name: _sha256_file(package / name) for name in PACKAGE_FILES}
    files.update({f"golden/{name}": _sha256_file(package / "golden" / name) for name in GOLDEN_FILES})

    return {
        "schema": "e09-launch-closeout/2",
        "campaign_id": scored["campaign_id"],
        "experiment_id": scored["experiment_id"],
        "stage_reached": "P4 SCREEN (P5 FREEZE not reached: no qualifying schedule)",
        "terminal_verdict": verdict["reason_code"],
        "reason_code": verdict["reason_code"],
        "screen_detail": verdict["detail"],
        "episodes_used": {
            "cap": EPISODE_CAP,
            "historical_replay": len(scored["historical_arms"]) * len(scored["dev_seeds"]),
            "screen_grid": len(scored["schedules"]) * len(scored["dev_seeds"]),
            "screen": scored["summary"]["episodes"]["screen"],
            "confirm": scored["summary"]["episodes"]["confirm"],
            "total": scored["summary"]["episodes"]["screen"],
            "new_training_steps": 0,
            "confirm_pool": CONFIRM_POOL,
            "confirm_pool_consumed": False,
        },
        "freeze_record_written": False,
        "candidate_frozen": False,
        "weight_submitted": False,
        "arms_policy_sha256": policies,
        "baseline_reconciliation": {
            "seeds_compared": recon["seeds_compared"],
            "exact_matches": recon["exact_matches"],
            "all_exact": recon["all_exact"],
            "proof": "baseline_reconciliation.json",
        },
        "per_schedule": per_schedule,
        "qualifying_schedules": len(qualifying),
        "total_gate_before_vs_after": [
            {"schedule": p["schedule"],
             "pre_penalty_total_mean_ms": raw_sched["gates"]["gates"]["total"]["mean"],
             "pre_penalty_total_passed": raw_sched["gates"]["gates"]["total"]["passed"],
             "post_penalty_total_mean_ms": p["gates"]["total"]["mean"],
             "post_penalty_total_passed": p["gates"]["total"]["passed"]}
            for p, raw_sched in zip(per_schedule, raw["schedules"])],
        "mechanism_facts": {
            "schedules": len(per_schedule),
            "schedules_where_every_seed_fell": sum(1 for p in per_schedule
                                                   if p["seeds_with_a_fall"] == p["seeds"]),
            "schedules_where_some_seed_finished": sum(1 for p in per_schedule
                                                      if p["seeds_finished"] > 0),
            "schedule_seeds": sum(p["seeds"] for p in per_schedule),
            "schedule_seeds_with_a_fall": sum(p["seeds_with_a_fall"] for p in per_schedule),
            "fall_latency_s": {
                "min": min(p["fall_latency_s"]["min"] for p in per_schedule if p["fall_latency_s"]),
                "max": max(p["fall_latency_s"]["max"] for p in per_schedule if p["fall_latency_s"]),
            },
            "intervention_efficacy_every_seed": all(p["l1_l2_efficacy"] for p in per_schedule),
        },
        "evidence_package": {
            "dir": "kb/evidence/e09-launch-timing-2026-12-10",
            # the package holds these files plus MANIFEST.sha256, which lists all the others
            "package_file_count": len(PACKAGE_FILES) + len(GOLDEN_FILES) + 3,
            "files_under_manifest": len(PACKAGE_FILES) + len(GOLDEN_FILES) + 2,
            "files_sha256": files,
            "generators": {
                "screen": "tools/e09_launch_timing.py",
                "rescore": "tools/e09_rescore_evidence.py",
                "reconciliation": "tools/e09_baseline_reconciliation.py",
                "closeout": "tools/e09_closeout_pack.py",
            },
            "reproduction": {
                "reproof": "reproof.json",
                "byte_identical": reproof["byte_identical"],
                "recomputed_sha256": reproof["recomputed_sha256"],
                "episodes_consumed_by_the_rescore": reproof["episodes_consumed"],
            },
        },
        "kg_ids": {
            "scope": "SCP:e09:launch-timing",
            "experiment": "EXP:e09:launch-timing",
            "protocol": "EPR:e09:launch-timing",
            "evaluation_run": "EV:e09:launch-timing:screen",
            "metric_results": ["RES:e09:launch-timing:qualifying", "RES:e09:launch-timing:fall-rate"],
            "claims": ["CLM:e09:launch-timing:no-signal",
                       "CLM:e09:launch-timing:phase-shift-intolerance"],
            "hypotheses": ["HYP:e09:launch-timing:timing-shift",
                           "HYP:e09:launch-timing:first-meter-lever"],
            "counterexample": "CEX:e09:launch-timing:phase-shift-lethal",
            "exclusion": "EXC:e09:launch-timing:timing-grid",
            "decision": "DEC:e09:launch-timing:closeout",
        },
    }


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--package", required=True)
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args(argv)

    package = Path(args.package)
    out_path = package / "closeout.json"
    payload = canonical(build(package))
    if args.check:
        if not out_path.exists():
            raise SystemExit(f"missing {out_path}")
        if out_path.read_bytes() != payload:
            raise SystemExit("FAIL: the recomputed closeout differs from the archived bytes")
        print(f"recomputed bytes identical: {out_path}")
        return 0
    if out_path.exists():
        if out_path.read_bytes() != payload:
            raise SystemExit(f"refusing to overwrite {out_path} with different bytes")
        print(f"already present, byte-identical: {out_path}")
        return 0
    out_path.write_bytes(payload)
    print(f"wrote {out_path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
