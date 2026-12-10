#!/usr/bin/env python3
"""Regenerate and prove the DNF-penalised E09 launch-timing screen evidence.

Spec line 18: a DNF (or a fall) is scored as 30 s for the total-score summaries, so a fall can
never enter the gates as a fast early stop. The screen run itself produced the raw per-seed
records (``screen_evidence.json``); this script re-scores those SAME records with the shipped
gate code and owns two products:

  screen_evidence_v2_scored.json  the penalised gate values. This script is its only producer;
                                   ``--emit`` refuses to overwrite an existing product.
  reproof.json                    the reproduction proof: the sha256 of the input, of the archived
                                   product, of the recomputed product, their byte-identity, and
                                   the sha256 of the scoring module and of this generator.

It consumes ZERO episodes: the input is the stored per-seed records, never a new simulation.

Usage:
  python tools/e09_rescore_evidence.py --package DIR --emit
  python tools/e09_rescore_evidence.py --package DIR --check
"""
import argparse
import hashlib
import json
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import e09_launch_timing as elt  # noqa: E402  (path must be set first)

RAW_NAME = "screen_evidence.json"
SCORED_NAME = "screen_evidence_v2_scored.json"
REPROOF_NAME = "reproof.json"
CONTROL_ARM = "sn3"
EPISODE_CAP = 136


def _sha256_bytes(b):
    return hashlib.sha256(b).hexdigest()


def _sha256_file(p):
    return _sha256_bytes(Path(p).read_bytes())


def _clean(obj):
    """JSON has no NaN/Infinity: render every non-finite float as null.

    Python's json writes bare `NaN`, which jq and Python read but strict parsers
    (JSON.parse, Go, Rust) reject - an authoritative artifact must be readable by standard
    tooling. `null` here means "not measured" (the duck never reached that boundary).
    """
    if isinstance(obj, float):
        return obj if math.isfinite(obj) else None
    if isinstance(obj, dict):
        return {k: _clean(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [_clean(v) for v in obj]
    return obj


def canonical(obj):
    """The one serialisation this generator ever writes (sorted keys, 2-space indent)."""
    return (json.dumps(_clean(obj), indent=2, sort_keys=True, default=float) + "\n").encode("utf-8")


def _scored_rows(rows):
    """The stored rows plus the penalised scoring the gates actually used."""
    out = []
    for r in rows:
        first_meter, tail, total = elt._scored(r)
        row = dict(r)
        row["scored"] = {"first_meter": first_meter, "tail": tail, "total": total}
        row["dnf_penalised"] = elt.is_dnf(r)
        out.append(row)
    return out


def build_scored(raw, raw_sha, code_sha, generator_sha):
    """Re-score the stored per-seed records with the shipped gates. No simulation happens here."""
    ctrl = raw["historical_arms"][CONTROL_ARM]
    schedules = []
    for s in raw["schedules"]:
        rows = s["per_seed"]
        ev = elt._evaluate(rows, ctrl)
        ev["schedule"] = s["schedule"]
        ev["per_seed"] = _scored_rows(rows)
        ev["qualifies"] = bool(ev["all_finish"] and ev["zero_pre_finish_falls"]
                               and ev["l1_l2_efficacy"] and ev["gates"]["passed"])
        schedules.append(ev)

    qualifying = [s for s in schedules if s["qualifies"]]
    n_seeds = len(raw["dev_seeds"])
    return {
        "schema": "e09-launch-screen-evidence/2",
        "campaign_id": raw["campaign_id"],
        "experiment_id": raw["experiment_id"],
        "dev_seeds": raw["dev_seeds"],
        "grid": raw["grid"],
        "selection_rule": raw["selection_rule"],
        "selection_rule_hash": raw["selection_rule_hash"],
        "scoring": ("DNF-penalised (spec line 18): a seed that did not finish or that fell is "
                    "scored as 30 s total (tail = 30 - first_meter); first_meter stays NaN when "
                    "the duck never reached the 1 m boundary, which fails the first-meter gate "
                    "closed. Both sides of every pair are scored this way."),
        "generated_from": {"file": RAW_NAME, "sha256": raw_sha},
        "code": {"module": "tools/e09_launch_timing.py", "sha256": code_sha,
                 "generator": "tools/e09_rescore_evidence.py", "generator_sha256": generator_sha},
        "ci_coefficients": {str(k): v for k, v in sorted(elt._CI_COEF.items())},
        "dnf_total_s": elt.DNF_TOTAL_S,
        "historical_arms": {arm: _scored_rows(rows)
                            for arm, rows in raw["historical_arms"].items()},
        "schedules": schedules,
        "summary": {
            "schedules_evaluated": len(schedules),
            "qualifying_schedules": len(qualifying),
            "terminal_verdict": "NO_SIGNAL_IN_GRID" if not qualifying else "CANDIDATE_EXISTS",
            "episodes": {
                "historical_arms": len(raw["historical_arms"]) * n_seeds,
                "screen": len(raw["historical_arms"]) * n_seeds + len(schedules) * n_seeds,
                "confirm": 0,
                "cap": EPISODE_CAP,
            },
            "episodes_consumed_by_this_rescore": 0,
        },
    }


def build_reproof(package, raw_sha, product_sha, recomputed_sha, byte_identical,
                  code_sha, generator_sha):
    return {
        "schema": "e09-launch-rescore-reproof/1",
        "claim": ("the DNF-penalised screen gates are a pure re-scoring of the stored per-seed "
                  "records; no episode was consumed and no simulation was re-run"),
        "input": {"file": RAW_NAME, "sha256": raw_sha},
        "product": {"file": SCORED_NAME, "sha256": product_sha},
        "recomputed_sha256": recomputed_sha,
        "byte_identical": bool(byte_identical),
        "code": {"module": "tools/e09_launch_timing.py", "sha256": code_sha,
                 "generator": "tools/e09_rescore_evidence.py", "generator_sha256": generator_sha},
        "ci_coefficients": {str(k): v for k, v in sorted(elt._CI_COEF.items())},
        "dnf_total_s": elt.DNF_TOTAL_S,
        "episodes_consumed": 0,
        "result": "PASS" if byte_identical else "FAIL",
    }


def _write_stable(path, data):
    """Write a product, or prove it is already there byte-for-byte. Never silently overwrites."""
    path = Path(path)
    if path.exists():
        if path.read_bytes() != data:
            raise SystemExit(f"refusing to overwrite {path} with different bytes")
        return False
    path.write_bytes(data)
    return True


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--package", required=True, help="the evidence package directory")
    ap.add_argument("--emit", action="store_true", help="write the scored product")
    ap.add_argument("--check", action="store_true", help="prove byte-identity and write the reproof")
    args = ap.parse_args(argv)
    if args.emit == args.check:
        ap.error("exactly one of --emit / --check")

    package = Path(args.package)
    raw_path = package / RAW_NAME
    if not raw_path.exists():
        raise SystemExit(f"missing input {raw_path}")

    raw = json.loads(raw_path.read_text(encoding="utf-8"))
    raw_sha = _sha256_file(raw_path)
    code_sha = _sha256_file(HERE / "e09_launch_timing.py")
    generator_sha = _sha256_file(Path(__file__).resolve())

    scored = build_scored(raw, raw_sha, code_sha, generator_sha)
    payload = canonical(scored)
    scored_path = package / SCORED_NAME

    if args.emit:
        if scored_path.exists():
            existing = scored_path.read_bytes()
            if existing != payload:
                raise SystemExit(f"refusing to overwrite {scored_path}: the archived product differs "
                                 "from what this generator computes")
            print(f"already present, byte-identical: {scored_path}")
        else:
            scored_path.write_bytes(payload)
            print(f"wrote {scored_path} ({_sha256_bytes(payload)})")
        return 0

    if not scored_path.exists():
        raise SystemExit(f"missing archived product {scored_path}; run --emit first")
    archived = scored_path.read_bytes()
    byte_identical = archived == payload
    reproof = build_reproof(package, raw_sha, _sha256_bytes(archived),
                             _sha256_bytes(payload), byte_identical, code_sha, generator_sha)
    reproof_path = package / REPROOF_NAME
    wrote = _write_stable(reproof_path, canonical(reproof))
    print(f"byte_identical={byte_identical} reproof={'written' if wrote else 'unchanged'} "
          f"product_sha256={_sha256_bytes(archived)}")
    if not byte_identical:
        raise SystemExit("FAIL: the recomputed product differs from the archived bytes")
    return 0


if __name__ == "__main__":
    sys.exit(main())
