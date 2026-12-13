#!/usr/bin/env python3
"""Validate a long-run compute contract before it is allowed to start.

Why: a training stage's wall-clock budget IS its learning budget. "Give it N minutes" only
means "give it M steps" through a rate that drifts (cold start -> thermal saturation) and that
is easily measured wrong (a polluted instantaneous sample, or the log's tail which sits after
the final evaluation and export). This validator refuses to let a stage start unless the
declared contract is arithmetically able to deliver the declared steps.

Rules enforced (each one is a real way this went wrong in duckbench-rir, 2026-11-28):

  R1  the rate sample must drop a cold-start window (warmup_dropped_minutes >= 20),
      so a cold machine's speed cannot size a hot run;
  R2  the rate sample must exclude the tail events (ts_eval / final_export), so the
      post-training segment cannot be mistaken for training speed;
  R3  the sample window must be large enough (sample_window_iters >= 200);
  R4  the declared p90_sec_per_iter must match the value recomputed from the source log
      (within 5%), and the source log must exist;
  R5  wall_clock_minutes must cover target_steps at the P90 floor rate plus 10% headroom;
  R6  init_from must point at a checkpoint that exists (a chain that cannot resume is not a plan);
  R7  concurrent_load_verified must be true -- a rate measured while something else was
      running is not a floor rate;
  R8  a plan must say what each segment is FOR: REPRODUCE_BASELINE (re-deriving a number
      that is already known) or TEST_HYPOTHESIS (the segment that can produce new knowledge).
      The hypothesis segments must not be starved by the baseline ones -- on a slow machine,
      re-deriving a known baseline is the classic way to spend the whole budget on nothing new.

Usage:  python validate_budget.py [--manifest run_manifest.json] [--log-root <dir>]
Exit 0 = the contract holds; exit 1 = it does not (each failure is printed).
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

# The R8-P gate (the controlled screening pilot) lives with the decision
# machinery, so the budget entry and the decision freezer cannot drift apart.
# scripts/kb is the trusted sibling directory of scripts/rl.
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "kb"))

import approval  # noqa: E402
import decide  # noqa: E402

#: the machine rules of R8-P (JSON content in a .yaml file, per the repo convention)
PILOT_RULES_REL = "sop-package/rules/R8P-screening-pilot.yaml"

#: the segment purpose that declares a screening pilot in a run manifest.  The
#: manifest carries the pilot request itself; validate() runs the R8-P gate on
#: it (an operator flag is not a gate).
PILOT_PURPOSE = "SCREENING_ONLY"

# --- contract thresholds (the "hard constraints" of the gate) ---
MIN_WARMUP_MINUTES = 20
MIN_SAMPLE_ITERS = 200
RATE_MATCH_TOLERANCE = 0.05
SAFETY_HEADROOM = 1.10
REQUIRED_TAIL_EVENTS = ("ts_eval", "final_export")

IT_LINE = re.compile(r"it +(\d+) steps +(\d+) t +(\d+)s sps +(\d+)")
# markers that mark the end of the training loop (the tail that must not be sampled)
TAIL_MARKERS = {
    "ts_eval": re.compile(r"TS eval ckpt-|<- best run"),
    "final_export": re.compile(r"'final': True|SIGTERM during|exporting|submission\.json"),
}


def percentile(values: list[float], q: float) -> float:
    """Nearest-rank percentile (no interpolation): the floor rate is a real observed rate."""
    if not values:
        raise ValueError("no samples")
    ordered = sorted(values)
    k = max(0, min(len(ordered) - 1, int(round(q * len(ordered) + 0.5)) - 1))
    return ordered[k]


def parse_log(path: Path, warmup_minutes: int, tail_events: list[str]) -> dict:
    """Recompute the rate from the log, dropping the cold start and the tail events."""
    text = path.read_text(encoding="utf-8", errors="replace")
    lines = text.splitlines()

    # where does the tail begin? the last line matching any declared tail marker
    cut = len(lines)
    for i, line in enumerate(lines):
        for ev in tail_events:
            if ev in TAIL_MARKERS and TAIL_MARKERS[ev].search(line):
                cut = i
    head = lines[:cut] if cut < len(lines) else lines

    pts = []
    for line in head:
        m = IT_LINE.search(line)
        if m:
            pts.append((int(m.group(1)), int(m.group(2)), int(m.group(3))))
    pts.sort(key=lambda p: p[0])

    warm = [p for p in pts if p[2] >= warmup_minutes * 60]
    rates = []
    for (a, sa, ta), (b, sb, tb) in zip(warm, warm[1:]):
        if sb > sa and tb > ta:
            rates.append((tb - ta) / ((sb - sa) / 8192.0))
    return {
        "lines_total": len(lines),
        "tail_cut_at_line": cut,
        "iter_points": len(pts),
        "warm_points": len(warm),
        "intervals": len(rates),
        # the log prints one line per 10 iterations, so the window has to be measured in
        # ITERATIONS covered, not in log lines
        "window_iters": (warm[-1][0] - warm[0][0]) if len(warm) >= 2 else 0,
        "p90_sec_per_iter": percentile(rates, 0.90) if rates else None,
        "median_sec_per_iter": percentile(rates, 0.50) if rates else None,
        "max_sec_per_iter": max(rates) if rates else None,
    }


def validate(manifest: dict, log_root: Path) -> list[str]:
    errs: list[str] = []

    hw = manifest.get("hardware_profile")
    if not hw:
        errs.append("[R0] manifest.hardware_profile is required (say which machine profile the rates came from)")

    segments = manifest.get("segments") or []
    if not segments:
        errs.append("[R0] manifest.segments is empty")
        return errs

    # outputs that a LATER segment may legitimately point at (produced by an earlier segment)
    pending_outputs = {f"duck-rl/home/runs/{s.get('run_label')}/ckpt.pt" for s in segments if s.get("run_label")}

    for seg in segments:
        name = seg.get("name", "?")
        if (seg.get("purpose") or "").upper() == PILOT_PURPOSE:
            # A screening pilot is a bounded exception, not a formal training
            # stage: R1-R7 size a long run from a floor rate and do not apply
            # to it.  R8-P governs the pilot (15-minute cap, approval, quota,
            # owner-side plan ceiling) and is gated below.
            continue
        cal = seg.get("rate_calibration") or {}

        # R7: concurrency flag
        if cal.get("concurrent_load_verified") is not True:
            errs.append(f"[R7] {name}: rate_calibration.concurrent_load_verified must be true "
                        f"(a rate measured while something else ran is not a floor rate)")

        # R1: cold-start window
        warm = cal.get("warmup_dropped_minutes")
        if not isinstance(warm, int) or warm < MIN_WARMUP_MINUTES:
            errs.append(f"[R1] {name}: warmup_dropped_minutes must be an int >= {MIN_WARMUP_MINUTES} "
                        f"(got {warm!r}); a cold-machine speed cannot size a hot run")

        # R2: tail events
        tail = cal.get("tail_dropped_events")
        if not isinstance(tail, list) or not tail:
            errs.append(f"[R2] {name}: tail_dropped_events must list the events excluded from the rate "
                        f"window (at least {list(REQUIRED_TAIL_EVENTS)})")
        else:
            missing = [e for e in REQUIRED_TAIL_EVENTS if e not in tail]
            if missing:
                errs.append(f"[R2] {name}: tail_dropped_events is missing {missing}")

        # R3: sample size (measured in ITERATIONS covered by the window, not log lines)
        declared_window = cal.get("sample_window_iters")

        # R4: the declared rate must match the source log
        src = cal.get("source_log")
        declared = cal.get("p90_sec_per_iter")
        if not src or not isinstance(declared, (int, float)):
            errs.append(f"[R4] {name}: rate_calibration.source_log and p90_sec_per_iter are required")
        else:
            log_path = log_root / src
            if not log_path.exists():
                errs.append(f"[R4] {name}: source log not found: {log_path}")
            else:
                try:
                    got = parse_log(log_path, int(warm or 0), tail or [])
                except Exception as e:  # noqa: BLE001
                    errs.append(f"[R4] {name}: could not parse {log_path}: {e}")
                else:
                    if got["p90_sec_per_iter"] is None:
                        errs.append(f"[R4] {name}: no rate samples in {log_path} after the declared drops")
                    else:
                        rel = abs(got["p90_sec_per_iter"] - declared) / declared
                        if rel > RATE_MATCH_TOLERANCE:
                            errs.append(
                                f"[R4] {name}: declared p90_sec_per_iter={declared} but the log yields "
                                f"{got['p90_sec_per_iter']:.3f} ({rel * 100:.1f}% off, tolerance "
                                f"{RATE_MATCH_TOLERANCE * 100:.0f}%); median={got['median_sec_per_iter']:.2f}, "
                                f"max={got['max_sec_per_iter']:.2f}, intervals={got['intervals']}")
                    if got["window_iters"] < MIN_SAMPLE_ITERS:
                        errs.append(f"[R3] {name}: the rate window covers only {got['window_iters']} iterations "
                                    f"(need >= {MIN_SAMPLE_ITERS}); a short window is not a floor rate")
                    if isinstance(declared_window, int) and got["window_iters"] and declared_window > got["window_iters"]:
                        errs.append(f"[R3] {name}: declared sample_window_iters={declared_window} exceeds the "
                                    f"{got['window_iters']} iterations the log actually covers")

        # R5: the arithmetic
        target = seg.get("target_steps")
        wall = seg.get("wall_clock_minutes")
        if not isinstance(target, int) or target <= 0:
            errs.append(f"[R5] {name}: target_steps must be a positive int (got {target!r})")
        if not isinstance(wall, (int, float)) or wall <= 0:
            errs.append(f"[R5] {name}: wall_clock_minutes must be positive (got {wall!r})")
        if isinstance(target, int) and isinstance(declared, (int, float)) and isinstance(wall, (int, float)):
            need = target * declared / 60.0 * SAFETY_HEADROOM
            if wall < need:
                errs.append(f"[R5] {name}: under-allocated -- {target} steps at the {declared} s/iter floor "
                            f"needs {need:.1f} min (with {SAFETY_HEADROOM:.2f} headroom), but only "
                            f"{wall:.1f} min is planned (short by {need - wall:.1f} min)")

        # R6: the init chain must resolve. A later segment's init is BY CONSTRUCTION the
        # previous segment's output, which does not exist yet -- that is not a typo. A path
        # that is neither on disk nor a declared earlier segment's output IS a typo.
        init = seg.get("init_from")
        if init and init.lower() != "none":
            norm = init.replace("\\", "/")
            if not (log_root / init).exists() and norm not in pending_outputs:
                errs.append(f"[R6] {name}: init_from does not exist and is not the output of an earlier "
                            f"segment: {log_root / init}")

    # R8: the hypothesis must not be starved by baseline reproduction
    hyp = base = 0.0
    for seg in segments:
        p = (seg.get("purpose") or "").upper()
        if p == PILOT_PURPOSE:
            continue  # screening time is neither hypothesis nor baseline evidence
        if p not in ("REPRODUCE_BASELINE", "TEST_HYPOTHESIS"):
            errs.append(f"[R8] {seg.get('name', '?')}: purpose must be REPRODUCE_BASELINE "
                        f"(re-deriving a known number) or TEST_HYPOTHESIS (can produce new knowledge); got {p!r}")
            continue
        w = seg.get("wall_clock_minutes")
        if not isinstance(w, (int, float)):
            continue
        if p == "TEST_HYPOTHESIS":
            hyp += float(w)
        else:
            base += float(w)
    if hyp and base and hyp < base:
        errs.append(f"[R8] the hypothesis is starved: TEST_HYPOTHESIS segments get {hyp:.0f} min but "
                    f"REPRODUCE_BASELINE segments get {base:.0f} min; on a slow machine, re-deriving an "
                    f"already-known baseline is how the whole budget gets spent on nothing new")

    errs.extend(_manifest_pilot_gate(segments, Path(log_root)))
    return errs


def _manifest_pilot_gate(segments: list, root: Path) -> list[str]:
    """R8-P on the manifest itself: a declared screening pilot is gated here.

    The manifest carries the pilot request in its SCREENING_ONLY segment, so
    the gate runs in validate() with no operator flag; a pilot labelled as a
    formal segment (TEST_HYPOTHESIS / REPRODUCE_BASELINE) is refused, and a
    SCREENING_ONLY segment without its pilot block is refused too.
    """
    errs: list[str] = []
    pilot_segs, masquerade = [], []
    for seg in segments:
        if not isinstance(seg, dict):
            continue
        purpose = str(seg.get("purpose") or "").upper()
        if purpose == PILOT_PURPOSE:
            pilot_segs.append(seg)
            if not isinstance(seg.get("pilot"), dict):
                errs.append(f"[R8-P] {seg.get('name', '?')}: a {PILOT_PURPOSE} segment "
                            "must carry its pilot block (the R8-P request)")
        elif isinstance(seg.get("pilot"), dict):
            masquerade.append(str(seg.get("name", "?")))
    if not pilot_segs and not masquerade:
        return errs
    rules_path = root / PILOT_RULES_REL
    try:
        rules = load_pilot_rules(rules_path)
    except (OSError, ValueError) as exc:
        return errs + [f"[R8-P] the R8-P rules are unreadable ({rules_path}): {exc}"]
    applicability = rules.get("applicability") or {}
    declared = applicability.get("manifest") or {}
    labels = applicability.get("result_labels") or []
    forbidden = declared.get("forbidden_purposes") or ["TEST_HYPOTHESIS", "REPRODUCE_BASELINE"]
    if PILOT_PURPOSE not in labels:
        errs.append(f"[R8-P] rule drift: the screening label {PILOT_PURPOSE!r} is not in "
                    f"result_labels {list(labels)}")
    for name in masquerade:
        errs.append(f"[R8-P] {name}: a screening pilot may not be labelled a formal "
                    f"segment ({'/'.join(forbidden)}); declare it {PILOT_PURPOSE}, and "
                    "a pilot's result is never validation evidence")
    for seg in pilot_segs:
        block = seg.get("pilot")
        if not isinstance(block, dict):
            continue
        request = {"purpose": "TRAIN", "pilot": block}
        try:
            decide.check_pilot_request(request, rules=rules)
        except decide.DecisionDenied as exc:
            errs.append(f"[R8-P] {seg.get('name', '?')}: {exc.reason}: {exc.detail}")
        except approval.ApprovalDenied as exc:
            errs.append(f"[R8-P] {seg.get('name', '?')}: {exc.reason}: {exc.detail}")
    return errs


def load_pilot_rules(rules_path: Path) -> dict:
    """the machine rules of R8-P (JSON content in a .yaml file)."""
    raw = Path(rules_path).read_bytes()
    return json.loads(raw.decode("utf-8"))


def validate_pilot(request: dict, rules: dict) -> list[str]:
    """the R8-P gate at the budget entry.

    A screening pilot may only enter the budget when the nine preflight
    fields are there, the wall clock stays inside the 15-minute cap, the
    allocation fits the plan budget (including the pilots already spent on
    that plan), the hypothesis has not spent its one pilot, the approver is
    not the decision owner, and an independent approver signed the frozen
    request for this purpose with a trusted key.
    """
    try:
        decide.check_pilot_request(request, rules=rules)
    except decide.DecisionDenied as exc:
        return [f"[R8-P] {exc.reason}: {exc.detail}"]
    except approval.ApprovalDenied as exc:
        return [f"[R8-P] {exc.reason}: {exc.detail}"]
    return []


def main() -> int:
    ap = argparse.ArgumentParser()
    here = Path(__file__).resolve().parent
    ap.add_argument("--manifest", default=str(here / "run_manifest.json"))
    ap.add_argument("--log-root", default=str(here.parents[1]))  # the repo root: manifest paths are repo-relative
    ap.add_argument("--pilot", default=None,
                    help="a screening-pilot request (JSON): the R8-P gate runs on it")
    ap.add_argument("--pilot-rules", default=None,
                    help=f"the R8-P machine rules (default: <repo root>/{PILOT_RULES_REL})")
    a = ap.parse_args()
    mpath = Path(a.manifest)
    if not mpath.exists():
        print(f"no manifest: {mpath}")
        return 1
    manifest = json.loads(mpath.read_text(encoding="utf-8"))
    errs = validate(manifest, Path(a.log_root))
    if errs:
        print(f"[budget-contract] REJECTED {mpath.name}: {len(errs)} violation(s)")
        for e in errs:
            print("  - " + e)
    else:
        print(f"[budget-contract] OK {mpath.name}: "
              f"{len(manifest.get('segments') or [])} segment(s) hold their contracts")

    if a.pilot:
        rules_path = Path(a.pilot_rules) if a.pilot_rules else \
            Path(a.log_root) / PILOT_RULES_REL
        try:
            rules = load_pilot_rules(rules_path)
        except (OSError, ValueError) as exc:
            print(f"[R8-P] rules unreadable: {exc}")
            return 1
        request = json.loads(Path(a.pilot).read_text(encoding="utf-8"))
        perrs = validate_pilot(request, rules)
        if perrs:
            print(f"[R8-P] REJECTED {Path(a.pilot).name}: {len(perrs)} violation(s)")
            for e in perrs:
                print("  - " + e)
            return 1
        print(f"[R8-P] OK {Path(a.pilot).name}: the screening pilot may enter the budget")
    return 1 if errs else 0


if __name__ == "__main__":
    sys.exit(main())
