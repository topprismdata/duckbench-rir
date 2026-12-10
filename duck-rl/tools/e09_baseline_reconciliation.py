#!/usr/bin/env python3
"""Reconcile the E09 screen's historical arms against the archived authenticated M0 records.

The screen replayed three historical arms (sn3, a1, b1) on the dev seeds before running any
intervention. The claim that this replay is faithful ("24/24 bit-exact against the
authenticated M0") is only worth as much as its source, so the authenticated M0 records are
archived next to the evidence and this script re-derives the comparison from them.

It consumes ZERO episodes: both sides are stored records.

Usage:
  python tools/e09_baseline_reconciliation.py --package DIR            # write the proof
  python tools/e09_baseline_reconciliation.py --package DIR --check    # recompute, compare bytes
"""
import argparse
import hashlib
import json
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

RAW_NAME = "screen_evidence.json"
GOLDEN_DIR = "golden"
OUT_NAME = "baseline_reconciliation.json"
ARMS = ("sn3", "a1", "b1")
FIELDS = ("first_meter", "total", "finished", "falls")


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


def _golden_rows(path):
    """The authenticated M0 per-seed records: first metre, total, finished, fall count."""
    doc = json.loads(Path(path).read_text(encoding="utf-8"))
    rows = {}
    for ep in doc["episodes"]:
        splits = ep["splits"]
        start = splits.get("start") or {}
        rows[int(ep["seed"])] = {
            "first_meter": float(start.get("t_at", float("nan"))),
            "total": float(splits["total_t"]),
            "finished": bool(splits["finished"]),
            "falls": len(ep.get("falls") or []),
        }
    return rows


def _arm_rows(rows):
    out = {}
    for r in rows:
        out[int(r["seed"])] = {
            "first_meter": float(r["first_meter"]),
            "total": float(r["total"]),
            "finished": bool(r["finished"]),
            "falls": int(r["falls"]),
        }
    return out


def _same(a, b):
    """Bit-exact on the floats, exact on the booleans and the counts."""
    for f in FIELDS:
        va, vb = a[f], b[f]
        if isinstance(va, float) and isinstance(vb, float):
            if va != va and vb != vb:      # NaN == NaN for this comparison
                continue
            if va != vb:
                return False
        elif va != vb:
            return False
    return True


def reconcile(package):
    package = Path(package)
    raw_path = package / RAW_NAME
    raw = json.loads(raw_path.read_text(encoding="utf-8"))
    arms = {}
    total_exact = 0
    total_compared = 0
    mismatches = []
    for arm in ARMS:
        golden_path = package / GOLDEN_DIR / f"{arm}_m0.json"
        golden = _golden_rows(golden_path)
        replayed = _arm_rows(raw["historical_arms"][arm])
        exact = 0
        compared = 0
        arm_mismatches = []
        for seed in sorted(replayed):
            compared += 1
            if seed not in golden:
                arm_mismatches.append({"seed": seed, "reason": "seed absent from the golden M0"})
                continue
            if _same(replayed[seed], golden[seed]):
                exact += 1
            else:
                arm_mismatches.append({"seed": seed, "replayed": replayed[seed],
                                       "golden": golden[seed]})
        arms[arm] = {
            "seeds_compared": compared,
            "exact_matches": exact,
            "mismatched_seeds": [m["seed"] for m in arm_mismatches],
            "mismatch_detail": arm_mismatches,
            "golden_file": f"{GOLDEN_DIR}/{arm}_m0.json",
            "golden_sha256": _sha256_file(golden_path),
        }
        total_exact += exact
        total_compared += compared
        mismatches += arm_mismatches
    return {
        "schema": "e09-launch-baseline-reconciliation/1",
        "claim": ("the screen's replay of the three historical arms is bit-exact against the "
                  "archived authenticated M0 records, seed by seed"),
        "compared_fields": list(FIELDS),
        "evidence": {"file": RAW_NAME, "sha256": _sha256_file(raw_path)},
        "golden_dir": GOLDEN_DIR,
        "arms": arms,
        "seeds_compared": total_compared,
        "exact_matches": total_exact,
        "all_exact": total_compared > 0 and total_exact == total_compared,
        "episodes_consumed": 0,
    }


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--package", required=True)
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args(argv)

    package = Path(args.package)
    out_path = package / OUT_NAME
    payload = canonical(reconcile(package))
    if args.check:
        if not out_path.exists():
            raise SystemExit(f"missing {out_path}; run without --check first")
        if out_path.read_bytes() != payload:
            raise SystemExit("FAIL: the recomputed reconciliation differs from the archived bytes")
        doc = json.loads(payload)
        print(f"recomputed bytes identical; all_exact={doc['all_exact']} "
              f"({doc['exact_matches']}/{doc['seeds_compared']} exact)")
        return 0
    if out_path.exists():
        if out_path.read_bytes() != payload:
            raise SystemExit(f"refusing to overwrite {out_path} with different bytes")
        print(f"already present, byte-identical: {out_path}")
        return 0
    out_path.write_bytes(payload)
    doc = json.loads(payload)
    print(f"wrote {out_path} all_exact={doc['all_exact']} "
          f"({doc['exact_matches']}/{doc['seeds_compared']} exact)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
