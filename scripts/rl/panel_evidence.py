#!/usr/bin/env python3.12
"""Independent re-evaluation of official-CLI panels against a FROZEN protocol.

Task 6 of ``docs/plans/2026-12-12-graph-decisions.md``.

Why this module exists
----------------------
A panel is a JSON file produced by the official CLI.  A panel's own numbers are not
evidence: they are whatever the CLI wrote down.  Before a panel may support a formal
submission it has to be recomputed *from the raw per-seed records* against a protocol
that was frozen **before** the panel existed.  The protocol is the only authority for

* the seed universe (the full set of seeds the pool must contain),
* the DNF value (a run that never finishes),
* the role of every panel (candidate / reference) and the control relation,
* the challenge version and the scoring metric ("unknown scoring" is refused),
* the *actual* executed move pin (a swapped binary is not the frozen arm),
* the R-tail disclosure that has to be published for every group.

Every check is a separate, named function in :data:`CHECKS`.  A check that is removed
from the registry stops blocking, which is exactly how the tests prove that each
negative case is killed by the check it claims to exercise (see
``scripts/rl/test_submit.py::test_checks_are_load_bearing``).

Fail-closed rules
-----------------
* a missing or malformed protocol field is a refusal, never a default;
* a missing seed on **either** side is a refusal -- an intersection-only verdict is
  never produced (a seed that both sides missed must not become a silent "paired"
  subset, and a seed missing on one side only must not shrink the denominator);
* a duplicated seed is a refusal;
* a seed outside the frozen pool is a refusal (a contaminated pool);
* a panel whose scoring text, challenge version or executed pin does not match the
  frozen protocol is a refusal ("unknown scoring").

Percentile convention
---------------------
``p90``/``p95`` use the **nearest-rank** definition: the value at 1-based rank
``ceil(p * n)`` of the sorted sample.  The convention is part of the contract and is
documented here because a different convention would silently move the published
numbers.

Public API
----------
``evaluate_panels(protocol: dict, panels: list[dict]) -> dict``
    Re-evaluate the panels against the frozen protocol.  Returns a report whose
    ``status`` is ``"OK"`` or ``"REFUSED"``; the ``verdict`` (``"PASS"`` / ``"FAIL"``)
    is only meaningful when the status is ``"OK"``.
"""
from __future__ import annotations

import math
from pathlib import Path

__all__ = [
    "CHECKS",
    "evaluate_panels",
    "nearest_rank",
    "percentile",
]


# --------------------------------------------------------------------------- protocol
#: The protocol fields that must be present, with the type they must have.  A missing
#: field is a refusal; the module never falls back to a default.
_PROTOCOL_SHAPE = {
    "protocol_id": str,
    "challenge": dict,
    "pool": dict,
    "dnf_s": (int, float),
    "best_k": int,
    "metric": dict,
    "roles": dict,
    "gate": dict,
}

#: The R-tail disclosure that has to be published for **every** group (design §5).
REQUIRED_DISCLOSURE = ("n", "mean", "median", "p90", "p95", "max", "fail_rate")

#: The panel publishes its headline number rounded to milliseconds, so the recomputed
#: best-k mean may differ by at most half of the last published digit.  A panel that
#: was scored with another k, another DNF or another seed set differs far more.
_METRIC_TOLERANCE = 5e-4

#: The panel fields the re-evaluation reads.  A panel that does not carry them cannot
#: be re-evaluated at all.
_PANEL_FIELDS = ("seeds", "ranked_by", "metric", "challenge", "run_id", "valid", "moves")


def _refusal(code: str, detail: str) -> dict:
    return {"code": code, "detail": detail}


# --------------------------------------------------------------------------- statistics
def nearest_rank(values, p: float) -> float:
    """Nearest-rank percentile: the value at 1-based rank ``ceil(p * n)``.

    ``p`` is a fraction in ``(0, 1]``.  This is the convention the frozen R-tail
    disclosure of this campaign was computed with.
    """
    ordered = sorted(values)
    n = len(ordered)
    if n == 0:
        raise ValueError("no values")
    rank = max(1, min(n, math.ceil(p * n)))
    return float(ordered[rank - 1])


def percentile(values, percent: float) -> float:
    """Nearest-rank percentile given in percent (``90`` -> ``p90``)."""
    return nearest_rank(values, percent / 100.0)


def describe(values, dnf_seeds) -> dict:
    """The R-tail disclosure of one group."""
    n = len(values)
    if n == 0:
        raise ValueError("no values")
    dnf = sorted(dnf_seeds or [])
    return {
        "n": n,
        "mean": sum(values) / n,
        "median": float(sorted(values)[n // 2]) if n % 2 else (
            (sorted(values)[n // 2 - 1] + sorted(values)[n // 2]) / 2.0),
        "p90": percentile(values, 90),
        "p95": percentile(values, 95),
        "max": float(max(values)),
        "fail_rate": len(dnf) / n,
        "dnf": len(dnf),
        "dnf_seeds": dnf,
    }


def best_k_mean(values, k: int) -> float:
    """The panel's headline metric: the mean of the ``k`` best (lowest) values."""
    ordered = sorted(values)
    if k <= 0 or k > len(ordered):
        raise ValueError(f"best_k {k} does not fit {len(ordered)} values")
    return sum(ordered[:k]) / k


# --------------------------------------------------------------------------- t quantile
def _betacf(a: float, b: float, x: float) -> float:
    """Continued fraction for the incomplete beta function (Lentz's method)."""
    maxit, eps, fpmin = 300, 3e-16, 1e-300
    qab, qap, qam = a + b, a + 1.0, a - 1.0
    c, d = 1.0, 1.0 - qab * x / qap
    if abs(d) < fpmin:
        d = fpmin
    d = 1.0 / d
    h = d
    for m in range(1, maxit + 1):
        m2 = 2 * m
        aa = m * (b - m) * x / ((qam + m2) * (a + m2))
        d = 1.0 + aa * d
        if abs(d) < fpmin:
            d = fpmin
        c = 1.0 + aa / c
        if abs(c) < fpmin:
            c = fpmin
        d = 1.0 / d
        h *= d * c
        aa = -(a + m) * (qab + m) * x / ((a + m2) * (qap + m2))
        d = 1.0 + aa * d
        if abs(d) < fpmin:
            d = fpmin
        c = 1.0 + aa / c
        if abs(c) < fpmin:
            c = fpmin
        d = 1.0 / d
        delta = d * c
        h *= delta
        if abs(delta - 1.0) < eps:
            break
    return h


def _betai(a: float, b: float, x: float) -> float:
    """Regularized incomplete beta function ``I_x(a, b)``."""
    if x <= 0.0:
        return 0.0
    if x >= 1.0:
        return 1.0
    lbeta = (math.lgamma(a + b) - math.lgamma(a) - math.lgamma(b)
             + a * math.log(x) + b * math.log(1.0 - x))
    front = math.exp(lbeta)
    if x < (a + 1.0) / (a + b + 2.0):
        return front * _betacf(a, b, x) / a
    return 1.0 - math.exp(math.lgamma(a + b) - math.lgamma(a) - math.lgamma(b)
                           + b * math.log(1.0 - x) + a * math.log(x)) * _betacf(b, a, 1.0 - x) / b


def _t_cdf(t: float, df: float) -> float:
    """CDF of Student's t distribution."""
    x = df / (df + t * t)
    p = 0.5 * _betai(df / 2.0, 0.5, x)
    return 1.0 - p if t > 0 else p


def t_ppf(p: float, df: int) -> float:
    """Two-sided 95 % quantile of Student's t (bisection, same solver family as the
    frozen gate panels)."""
    if df < 1:
        raise ValueError("df must be >= 1")
    if not 0.0 < p < 1.0:
        raise ValueError("p must be in (0, 1)")
    lo, hi = -1e3, 1e3
    for _ in range(200):
        mid = (lo + hi) / 2.0
        if _t_cdf(mid, df) < p:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2.0


def paired_stats(cand: dict, ref: dict) -> dict:
    """Paired statistics over the intersection of two seed->value maps."""
    seeds = sorted(set(cand) & set(ref))
    deltas = [cand[s] - ref[s] for s in seeds]
    n = len(deltas)
    out = {
        "pairs": n,
        "seeds": seeds,
        "mean_delta": (sum(deltas) / n) if n else None,
        "cand_faster": sum(1 for d in deltas if d < 0),
        "cand_slower": sum(1 for d in deltas if d > 0),
        "deltas": deltas,
    }
    if n > 1:
        mean = out["mean_delta"]
        var = sum((d - mean) ** 2 for d in deltas) / (n - 1)
        se = math.sqrt(var / n)
        tcrit = t_ppf(0.975, n - 1)
        out.update({"sd": math.sqrt(var), "se": se, "t_crit": tcrit,
                    "t95ci": [mean - tcrit * se, mean + tcrit * se]})
    return out


# --------------------------------------------------------------------------- checks
def _check_protocol_shape(ctx) -> list:
    protocol = ctx["protocol"]
    problems = []
    for key, kind in _PROTOCOL_SHAPE.items():
        if key not in protocol:
            problems.append(f"missing {key}")
            continue
        if not isinstance(protocol[key], kind) or isinstance(protocol[key], bool):
            problems.append(f"{key} has the wrong type")
    if problems:
        return [_refusal("protocol_incomplete", "; ".join(problems))]
    pool = protocol["pool"]
    seeds = pool.get("seeds")
    if not isinstance(seeds, list) or not seeds or \
            not all(isinstance(s, int) and not isinstance(s, bool) for s in seeds):
        return [_refusal("protocol_incomplete", "pool.seeds must be a non-empty list of ints")]
    if len(set(seeds)) != len(seeds):
        return [_refusal("protocol_incomplete", "pool.seeds contains duplicates")]
    if not isinstance(protocol["dnf_s"], (int, float)) or protocol["dnf_s"] <= 0:
        return [_refusal("protocol_incomplete", "dnf_s must be a positive number")]
    if protocol["best_k"] < 1 or protocol["best_k"] > len(seeds):
        return [_refusal("protocol_incomplete", "best_k does not fit the seed universe")]
    for key in ("id", "version"):
        if key not in protocol["challenge"]:
            return [_refusal("protocol_incomplete", f"challenge.{key} is missing")]
    for key in ("ranked_by", "metric"):
        if not isinstance(protocol["metric"].get(key), str) or not protocol["metric"][key]:
            return [_refusal("protocol_incomplete", f"metric.{key} is missing")]
    if not isinstance(protocol["roles"], dict) or not protocol["roles"]:
        return [_refusal("protocol_incomplete", "roles must be a non-empty object")]
    for role, spec in protocol["roles"].items():
        if not isinstance(spec, dict):
            return [_refusal("protocol_incomplete", f"roles.{role} must be an object")]
        if not isinstance(spec.get("expected_pin"), str) or not spec["expected_pin"]:
            return [_refusal("protocol_incomplete", f"roles.{role}.expected_pin is missing")]
    kind = protocol["gate"].get("kind")
    if kind not in ("direction", "threshold"):
        return [_refusal("protocol_incomplete", f"unsupported gate kind {kind!r}")]
    if kind == "threshold":
        thr = protocol["gate"].get("threshold_s")
        if not isinstance(thr, (int, float)) or isinstance(thr, bool):
            return [_refusal("protocol_incomplete", "gate.threshold_s is missing")]
    disclosure = protocol.get("disclosure")
    if not isinstance(disclosure, list) or \
            any(field not in disclosure for field in REQUIRED_DISCLOSURE):
        return [_refusal("protocol_incomplete",
                         "the protocol must require the R-tail disclosure "
                         + ", ".join(REQUIRED_DISCLOSURE))]
    return []


def _check_roles(ctx) -> list:
    """Exactly one panel per declared role; unknown or duplicated roles are refused."""
    protocol = ctx["protocol"]
    problems = []
    seen = {}
    for index, panel in enumerate(ctx["panels"]):
        if not isinstance(panel, dict):
            problems.append(_refusal("panel_shape", f"panel {index} is not an object"))
            continue
        role = panel.get("role")
        if role is None:
            problems.append(_refusal("role_missing", f"panel {index} declares no role"))
            continue
        if role not in protocol["roles"]:
            problems.append(_refusal("role_unknown", f"panel {index} declares role {role!r}"))
            continue
        if role in seen:
            problems.append(_refusal("role_duplicate", f"role {role!r} is claimed twice"))
            continue
        seen[role] = panel
    for role in protocol["roles"]:
        if role not in seen:
            problems.append(_refusal("role_missing", f"no panel carries the role {role!r}"))
    return problems


def _check_panel_shape(ctx) -> list:
    """Every panel must carry the fields the re-evaluation reads."""
    problems = []
    for role, panel in ctx["by_role"].items():
        for field in _PANEL_FIELDS:
            if field not in panel:
                problems.append(_refusal("panel_shape",
                                         f"{role}: the panel has no {field!r} field"))
        if not isinstance(panel.get("seeds"), list):
            problems.append(_refusal("panel_shape", f"{role}: seeds is not a list"))
            continue
        for entry in panel["seeds"]:
            if not isinstance(entry, dict):
                problems.append(_refusal("panel_shape", f"{role}: a seed entry is not an object"))
                break
            for field in ("seed", "result", "finished"):
                if field not in entry:
                    problems.append(_refusal("panel_shape",
                                             f"{role}: a seed entry has no {field!r}"))
                    break
    return problems


def _check_challenge_version(ctx) -> list:
    """The panel must be the frozen challenge *version*."""
    protocol = ctx["protocol"]
    problems = []
    for role, panel in ctx["by_role"].items():
        raw = panel.get("challenge")
        if not isinstance(raw, str):
            problems.append(_refusal("version_mismatch", f"{role}: no challenge string"))
            continue
        parts = raw.split()
        ident = parts[0] if parts else ""
        version = None
        if len(parts) > 1 and parts[1].startswith("v"):
            try:
                version = int(parts[1][1:])
            except ValueError:
                version = None
        if ident != protocol["challenge"]["id"] or version != protocol["challenge"]["version"]:
            problems.append(_refusal(
                "version_mismatch",
                f"{role}: the panel is {raw!r}, the protocol freezes "
                f"{protocol['challenge']['id']!r} v{protocol['challenge']['version']}"))
    return problems


def _check_duplicate_seed(ctx) -> list:
    """A seed may appear only once per panel."""
    problems = []
    for role, panel in ctx["by_role"].items():
        seen = set()
        for entry in panel.get("seeds") or []:
            if not isinstance(entry, dict) or "seed" not in entry:
                continue
            seed = entry["seed"]
            if seed in seen:
                problems.append(_refusal("duplicate_seed", f"{role}: seed {seed!r} appears twice"))
            seen.add(seed)
    return problems


def _check_seed_out_of_pool(ctx) -> list:
    """No seed outside the frozen pool (a contaminated pool)."""
    universe = set(ctx["protocol"]["pool"]["seeds"])
    problems = []
    for role, panel in ctx["by_role"].items():
        for entry in panel.get("seeds") or []:
            if not isinstance(entry, dict) or "seed" not in entry:
                continue
            seed = entry["seed"]
            if seed not in universe:
                problems.append(_refusal("seed_out_of_pool",
                                         f"{role}: seed {seed!r} is not in the frozen pool"))
    return problems


def _check_seed_missing(ctx) -> list:
    """The frozen seed universe must be complete on **both** sides.

    An intersection-only verdict is never produced: a seed that both sides missed and
    a seed that only one side missed are both refusals.
    """
    universe = set(ctx["protocol"]["pool"]["seeds"])
    problems = []
    for role, panel in ctx["by_role"].items():
        present = {entry["seed"] for entry in panel.get("seeds") or []
                   if isinstance(entry, dict) and "seed" in entry}
        missing = sorted(universe - present)
        if missing:
            problems.append(_refusal(
                "seed_missing",
                f"{role}: {len(missing)} of {len(universe)} frozen seeds are missing "
                f"(first: {missing[:5]})"))
    return problems


def _check_dnf_value(ctx) -> list:
    """A run that never finishes counts as the frozen DNF value -- no other value."""
    dnf = float(ctx["protocol"]["dnf_s"])
    problems = []
    for role, panel in ctx["by_role"].items():
        for entry in panel.get("seeds") or []:
            if not isinstance(entry, dict):
                continue
            if entry.get("finished"):
                continue
            result = entry.get("result")
            if not isinstance(result, (int, float)) or isinstance(result, bool):
                problems.append(_refusal("dnf_value_mismatch",
                                         f"{role}: seed {entry.get('seed')!r} has no numeric result"))
            elif float(result) != dnf:
                problems.append(_refusal(
                    "dnf_value_mismatch",
                    f"{role}: seed {entry.get('seed')!r} did not finish but counts as "
                    f"{result!r}, the protocol freezes {dnf!r}"))
    return problems


def _check_unknown_scoring(ctx) -> list:
    """The panel must be scored exactly as the protocol freezes it."""
    protocol = ctx["protocol"]
    problems = []
    for role, panel in ctx["by_role"].items():
        if panel.get("valid") is not True:
            problems.append(_refusal("unknown_scoring", f"{role}: the panel is not valid"))
        if panel.get("ranked_by") != protocol["metric"]["ranked_by"]:
            problems.append(_refusal(
                "unknown_scoring",
                f"{role}: the panel is ranked by {panel.get('ranked_by')!r}, the protocol "
                f"freezes {protocol['metric']['ranked_by']!r}"))
        if panel.get("metric") != protocol["metric"]["metric"]:
            problems.append(_refusal(
                "unknown_scoring",
                f"{role}: the panel metric {panel.get('metric')!r} is not the frozen metric"))
    return problems


def _check_panel_metric(ctx) -> list:
    """The panel's own headline number must be the recomputed best-k mean."""
    protocol = ctx["protocol"]
    dnf = float(protocol["dnf_s"])
    k = int(protocol["best_k"])
    problems = []
    for role, values in ctx["values"].items():
        if not values:
            continue
        try:
            recomputed = best_k_mean(list(values.values()), k)
        except ValueError as exc:
            problems.append(_refusal("panel_metric_mismatch", f"{role}: {exc}"))
            continue
        claimed = ctx["by_role"][role].get("result")
        if not isinstance(claimed, (int, float)) or isinstance(claimed, bool):
            problems.append(_refusal("panel_metric_mismatch",
                                     f"{role}: the panel has no numeric headline result"))
            continue
        if abs(float(claimed) - recomputed) > _METRIC_TOLERANCE:
            problems.append(_refusal(
                "panel_metric_mismatch",
                f"{role}: the panel reports {claimed!r}, the frozen protocol recomputes "
                f"{recomputed!r} (best {k} of {len(values)}, DNF {dnf!r})"))
    return problems


def _check_pin(ctx) -> list:
    """The panel must have executed the frozen move pin."""
    protocol = ctx["protocol"]
    problems = []
    for role, panel in ctx["by_role"].items():
        expected = protocol["roles"][role]["expected_pin"]
        executed = " ".join(str(m) for m in (panel.get("moves") or []))
        if expected not in executed:
            problems.append(_refusal(
                "pin_mismatch",
                f"{role}: the panel executed {executed!r}, the protocol freezes the pin "
                f"{expected!r}"))
    return problems


def _check_control_independence(ctx) -> list:
    """The reference must be an independent control, not the candidate's twin."""
    protocol = ctx["protocol"]
    problems = []
    candidate = ctx["by_role"].get("candidate")
    reference = ctx["by_role"].get("reference")
    if candidate is None or reference is None:
        return problems
    if candidate.get("run_id") == reference.get("run_id"):
        problems.append(_refusal("control_not_independent",
                                 "the candidate and the reference share the run id "
                                 f"{candidate.get('run_id')!r}"))
    cand_moves = " ".join(str(m) for m in (candidate.get("moves") or []))
    ref_moves = " ".join(str(m) for m in (reference.get("moves") or []))
    if cand_moves and cand_moves == ref_moves:
        problems.append(_refusal("control_not_independent",
                                 "the candidate and the reference executed the same moves"))
    control_of = protocol["roles"].get("reference", {}).get("control_of")
    if control_of is not None:
        if control_of not in ctx["by_role"]:
            problems.append(_refusal("control_not_independent",
                                     f"the reference names an unknown control {control_of!r}"))
        elif protocol["roles"].get(control_of, {}).get("expected_pin") == \
                protocol["roles"]["reference"].get("expected_pin"):
            problems.append(_refusal(
                "control_not_independent",
                f"the reference carries the same frozen pin as {control_of!r}"))
    return problems


#: The named checks.  The order is the order of execution; each check is a pure
#: function of the context and returns a list of refusals (empty when it passes).
CHECKS = {
    "protocol_shape": _check_protocol_shape,
    "roles": _check_roles,
    "panel_shape": _check_panel_shape,
    "challenge_version": _check_challenge_version,
    "duplicate_seed": _check_duplicate_seed,
    "seed_out_of_pool": _check_seed_out_of_pool,
    "seed_missing": _check_seed_missing,
    "dnf_value": _check_dnf_value,
    "unknown_scoring": _check_unknown_scoring,
    "pin": _check_pin,
    "control_independence": _check_control_independence,
    "panel_metric": _check_panel_metric,
}


# --------------------------------------------------------------------------- entry point
def _parse_challenge(raw: str):
    parts = raw.split()
    ident = parts[0] if parts else ""
    version = None
    if len(parts) > 1 and parts[1].startswith("v"):
        try:
            version = int(parts[1][1:])
        except ValueError:
            version = None
    return ident, version


def _build_context(protocol: dict, panels) -> dict:
    ctx = {
        "protocol": protocol,
        "panels": list(panels or []),
        "by_role": {},
        "values": {},
        "dnf": {},
    }
    dnf = float(protocol.get("dnf_s") or 0.0)
    roles = protocol.get("roles") or {}
    for panel in ctx["panels"]:
        if not isinstance(panel, dict):
            continue
        role = panel.get("role")
        if role is None or role not in roles or role in ctx["by_role"]:
            continue
        ctx["by_role"][role] = panel
        values, dnfs = {}, []
        for entry in panel.get("seeds") or []:
            if not isinstance(entry, dict) or "seed" not in entry:
                continue
            seed = entry["seed"]
            if seed in values:
                continue
            if entry.get("finished"):
                result = entry.get("result")
                if not isinstance(result, (int, float)) or isinstance(result, bool):
                    continue
                values[seed] = float(result)
            else:
                values[seed] = dnf
                dnfs.append(seed)
        ctx["values"][role] = values
        ctx["dnf"][role] = dnfs
    return ctx


def evaluate_panels(protocol: dict, panels: list) -> dict:
    """Re-evaluate ``panels`` against the frozen ``protocol``.

    ``panels`` is a list of raw panel dictionaries; every panel must carry a ``role``
    key naming the role it plays under the protocol.  The result is a report:

    ``{"status": "OK"|"REFUSED", "refusals": [...], "verdict": "PASS"|"FAIL"|None,
       "pairs": int, "mean_delta": float, "best_k_delta": float,
       "first_k_delta": float, "groups": {role: disclosure}, ...}``
    """
    if not isinstance(protocol, dict):
        return {
            "status": "REFUSED",
            "verdict": None,
            "refusals": [_refusal("protocol_incomplete", "the protocol is not an object")],
            "checks_run": [],
            "groups": {},
        }
    if not isinstance(panels, (list, tuple)):
        panels = [panels]

    ctx = _build_context(protocol, panels)
    refusals = []
    checks_run = []
    for name, check in CHECKS.items():
        checks_run.append(name)
        try:
            found = check(ctx)
        except Exception as exc:  # a check that crashes is a refusal, not a pass
            found = [_refusal("check_error", f"{name}: {type(exc).__name__}: {exc}")]
        if found:
            refusals.extend(found)

    report = {
        "status": "REFUSED" if refusals else "OK",
        "verdict": None,
        "refusals": refusals,
        "checks_run": checks_run,
        "protocol_id": protocol.get("protocol_id"),
        "pairs": 0,
        "mean_delta": None,
        "best_k": protocol.get("best_k"),
        "best_k_delta": None,
        "first_k_delta": None,
        "cand_faster": 0,
        "cand_slower": 0,
        "t95ci": None,
        "groups": {},
        "dnf": {},
    }

    # The statistics are always computed (they are the honest recompute); the verdict
    # is only published when nothing was refused.
    cand = ctx["values"].get("candidate") or {}
    ref = ctx["values"].get("reference") or {}
    if cand and ref:
        stats = paired_stats(cand, ref)
        report["pairs"] = stats["pairs"]
        report["mean_delta"] = stats["mean_delta"]
        report["cand_faster"] = stats["cand_faster"]
        report["cand_slower"] = stats["cand_slower"]
        report["t95ci"] = stats.get("t95ci")
        k = int(protocol.get("best_k") or 0)
        if k and stats["pairs"]:
            try:
                report["best_k_delta"] = (best_k_mean(list(cand.values()), k)
                                          - best_k_mean(list(ref.values()), k))
            except ValueError:
                report["best_k_delta"] = None
            first = stats["seeds"][:k]
            if first:
                report["first_k_delta"] = sum(cand[s] - ref[s] for s in first) / len(first)
    for role, values in ctx["values"].items():
        if values:
            report["groups"][role] = describe(list(values.values()), ctx["dnf"].get(role))
        report["dnf"][role] = sorted(ctx["dnf"].get(role) or [])

    if not refusals and report["mean_delta"] is not None:
        report["verdict"] = _apply_gate(protocol["gate"], report)
    return report


def _apply_gate(gate: dict, report: dict) -> str:
    """Apply the frozen gate rule.  The threshold gate may additionally require the
    upper end of the 95 % interval of the paired mean to be below zero."""
    kind = gate.get("kind")
    delta = report.get("mean_delta")
    if delta is None:
        return "FAIL"
    if kind == "direction":
        return "PASS" if delta < 0 else "FAIL"
    threshold = float(gate.get("threshold_s"))
    passed = delta <= -threshold
    if passed and gate.get("require_ci_upper_negative"):
        ci = report.get("t95ci")
        if not ci or ci[1] >= 0:
            passed = False
    return "PASS" if passed else "FAIL"


def main(argv=None) -> int:
    """Read panels and a protocol from disk and print the report (no network, no CLI)."""
    import argparse
    import json

    ap = argparse.ArgumentParser(description="re-evaluate panels against a frozen protocol")
    ap.add_argument("--protocol", required=True, help="path to the frozen protocol JSON")
    ap.add_argument("--panel", action="append", default=[], metavar="ROLE=PATH",
                    help="a panel file with its role (repeatable)")
    args = ap.parse_args(argv)

    protocol = json.loads(Path(args.protocol).read_text(encoding="utf-8"))
    panels = []
    for spec in args.panel:
        if "=" not in spec:
            print(f"--panel needs ROLE=PATH, got {spec!r}")
            return 2
        role, _, path = spec.partition("=")
        panel = json.loads(Path(path).read_text(encoding="utf-8"))
        panel["role"] = role
        panels.append(panel)
    report = evaluate_panels(protocol, panels)
    print(json.dumps(report, indent=2, sort_keys=True))
    return 0 if report["status"] == "OK" else 1


if __name__ == "__main__":
    raise SystemExit(main())
