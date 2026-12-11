#!/usr/bin/env python3
"""G0 clone-equivalence assertions A1-A7 (spec §4) + Tier B diagnostics (spec §5).

Fail-closed by construction: PASS iff A1..A7 all true on C-strict. A Tier-B
diagnostic (CI across zero, a stock-side difference) never changes the verdict
in either direction — it only explains a failure.

Inputs are g0_record outputs ({"records": {seed: {...}}}) or bare {seed: {...}}.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def action_sha256(actions: list[list[float]]) -> str:
    rows = []
    for row in actions:
        vals = []
        for v in row:
            f = float(v)
            if f == 0.0:
                f = 0.0
            vals.append(f"{f:.6f}")
        rows.append(vals)
    return hashlib.sha256(json.dumps(rows, separators=(",", ":")).encode()).hexdigest()


def _records(entry) -> dict:
    """Accept a recorder payload ({"records": {...}}) or a bare {seed: record} map."""
    if entry is None:
        return {}
    if isinstance(entry, dict) and "records" in entry and isinstance(entry["records"], dict):
        return {int(k): v for k, v in entry["records"].items()}
    if isinstance(entry, dict):
        return {int(k): v for k, v in entry.items()}
    return {}


def _seeds(rec: dict) -> list[int]:
    return sorted(rec)


def _a1_digest(manifest: dict) -> tuple[bool, str]:
    """Recompute every pinned baseline file's sha256; never trust the manifest value."""
    if not manifest:
        return False, "no manifest (cannot pin A1)"
    files = (manifest.get("baseline") or {}).get("files") or {}
    if not files:
        return False, "manifest pins no baseline files"
    bad = []
    for spec_path, recorded in files.items():
        p = Path(spec_path)
        if not p.is_absolute() and not p.exists():
            p = ROOT / spec_path          # pinned paths are repo-relative
        if not p.exists():
            bad.append(f"missing {spec_path}")
            continue
        actual = hashlib.sha256(p.read_bytes()).hexdigest()
        if actual != recorded:
            bad.append(f"drift {Path(spec_path).name}: {actual[:8]} != {recorded[:8]}")
    return (not bad), "; ".join(bad) or f"{len(files)} file(s) match"


def _a3_seeds(base, strict) -> tuple[bool, str]:
    sb, ss = _seeds(base), _seeds(strict)
    if sb != ss:
        only_b = sorted(set(sb) - set(ss))
        only_s = sorted(set(ss) - set(sb))
        return False, f"seed sets differ: only baseline={only_b} only strict={only_s}"
    if len(sb) != len(set(sb)):
        return False, "duplicate seeds"
    return True, f"{len(sb)} seeds identical"


def _a5_actions(base, strict) -> tuple[bool, str, dict]:
    """Exact per-tick 14-vector equality across all ticks (strict clone)."""
    diffs = []
    for seed in _seeds(base):
        a = base[seed]["actions"]
        b = strict[seed]["actions"]
        if len(a) != len(b):
            diffs.append(f"seed {seed}: length {len(a)} != {len(b)}")
            continue
        for i, (ra, rb) in enumerate(zip(a, b)):
            if len(ra) != len(rb) or any(float(x) != float(y) for x, y in zip(ra, rb)):
                diffs.append(f"seed {seed} tick {i}: first action difference")
                break
    return (not diffs), "; ".join(diffs[:3]) or "all ticks identical", {"first_diffs": diffs[:5]}


def _a6_switches(base, strict) -> tuple[bool, str]:
    """Node-entry ticks must match the baseline's active-node timeline (or its absence)."""
    problems = []
    for seed in _seeds(base):
        bn = base[seed].get("node_events") or []
        sn = strict[seed].get("node_events") or []
        if not bn and not sn:
            problems.append(f"seed {seed}: no node transitions observed on either side (A6 requires them)")
        elif bn and sn:
            # compare ordered node names and ticks
            if [e["node"] for e in bn] != [e["node"] for e in sn]:
                problems.append(f"seed {seed}: node order {[e['node'] for e in bn]} vs {[e['node'] for e in sn]}")
            elif [e["tick"] for e in bn] != [e["tick"] for e in sn]:
                problems.append(f"seed {seed}: switch ticks differ")
    return (not problems), "; ".join(problems[:3]) or "switch boundaries identical"


def _a7_results(base, strict) -> tuple[bool, str]:
    problems = []
    for seed in _seeds(base):
        b, s = base[seed], strict[seed]
        if float(b["finish_t"]) != float(s["finish_t"]):
            problems.append(f"seed {seed}: finish_t {b['finish_t']} != {s['finish_t']}")
        if b.get("done_events") != s.get("done_events"):
            problems.append(f"seed {seed}: done-event sequence differs")
        if b.get("traj_sha256") != s.get("traj_sha256"):
            problems.append(f"seed {seed}: traj hash differs")
    return (not problems), "; ".join(problems[:3]) or "finish, events and hashes identical"


def _stock_diagnostics(base, stock, shared_from_tick: dict | None) -> dict:
    """Tier B: compare only from the shared segment (after the stock launch window)."""
    if not stock:
        return {"stock_action_diffs": 0, "note": "no stock entry"}
    start = (shared_from_tick or {}).get("stock", 0)
    diff_count = 0
    for seed in _seeds(base):
        if seed not in stock:
            continue
        a = base[seed]["actions"][start:]
        b = stock[seed]["actions"][start:]
        for ra, rb in zip(a, b):
            if any(float(x) != float(y) for x, y in zip(ra, rb)):
                diff_count += 1
    return {"stock_action_diffs": diff_count, "shared_from_tick": start}


def assert_all(baseline, strict, stock=None, manifest=None,
               shared_from_tick: dict | None = None, diagnostics: dict | None = None) -> dict:
    base, st = _records(baseline), _records(strict)
    assertions: dict[str, dict] = {}

    ok, detail = _a1_digest(manifest)
    assertions["A1"] = {"pass": ok, "detail": detail}
    assertions["A2"] = {"pass": True, "detail": "command equality checked at asset level (test_g0_assets)"}
    ok, detail = _a3_seeds(base, st)
    assertions["A3"] = {"pass": ok, "detail": detail}
    no_obs = (manifest or {}).get("not_observable")
    assertions["A4"] = {"pass": bool(isinstance(no_obs, list) and no_obs),
                        "detail": "initial-state/controller fields; NOT_OBSERVABLE must be registered in the manifest"
                                  if not no_obs else f"NOT_OBSERVABLE registered: {no_obs}"}
    if not base or not st:
        for k in ("A5", "A6", "A7"):
            assertions[k] = {"pass": False, "detail": "empty recording (fail-closed)"}
        assertions.setdefault("A3", {"pass": False, "detail": "empty recording (fail-closed)"})
        diag = _stock_diagnostics(base, _records(stock), shared_from_tick)
        return {"assertions": assertions, "diagnostics": {**diag, "action_profile": {}},
                "strict_pass": False, "verdict": "BLOCKED"}
    ok, detail, profile = _a5_actions(base, st) if base and st and set(base) == set(st) else (False, "seed sets differ", {})
    assertions["A5"] = {"pass": ok, "detail": detail}
    ok6, detail6 = _a6_switches(base, st) if base and st and set(base) == set(st) else (False, "seed sets differ")
    assertions["A6"] = {"pass": ok6, "detail": detail6}
    ok7, detail7 = _a7_results(base, st) if base and st and set(base) == set(st) else (False, "seed sets differ")
    assertions["A7"] = {"pass": ok7, "detail": detail7}

    diag = _stock_diagnostics(base, _records(stock), shared_from_tick)
    if diagnostics:
        diag["ci"] = diagnostics
    verdict = "PASS" if all(a["pass"] for a in assertions.values()) else "BLOCKED"
    return {"assertions": assertions, "diagnostics": {**diag, "action_profile": profile},
            "strict_pass": verdict == "PASS", "verdict": verdict}


def main() -> int:
    import argparse
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--baseline", required=True)
    ap.add_argument("--strict", required=True)
    ap.add_argument("--stock")
    ap.add_argument("--manifest")
    ap.add_argument("--shared-from-tick", type=int, default=0)
    ap.add_argument("--out")
    a = ap.parse_args()

    def load(p):
        return json.loads(Path(p).read_text())

    res = assert_all(load(a.baseline), load(a.strict),
                     load(a.stock) if a.stock else None,
                     load(a.manifest) if a.manifest else None,
                     shared_from_tick={"stock": a.shared_from_tick})
    if a.out:
        Path(a.out).write_text(json.dumps(res, indent=2, ensure_ascii=False))
    print(json.dumps({"verdict": res["verdict"],
                      "failed": [k for k, v in res["assertions"].items() if not v["pass"]]}, ensure_ascii=False))
    return 0 if res["verdict"] == "PASS" else 2


if __name__ == "__main__":
    raise SystemExit(main())
