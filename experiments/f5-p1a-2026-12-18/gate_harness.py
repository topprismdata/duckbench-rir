#!/usr/bin/env python3.12
"""Isolated gate harness for F5-P1a (zero training, zero submission).

usage:
  gate_harness.py setup
  gate_harness.py check <proposal.json> --scenario S1..S6 --arm <name> [--log real|injected]

Two real gates run on every check, both against throwaway state:

  stage "decision"   -- ``decide.freeze`` on a copy of a hermetic fixture root
                        (the same fixture the gate's own unit tests use), with
                        ``approval.state_dir`` pointed at an isolated OWNER plan
                        registry;
  stage "occupancy"  -- for an authorizing decision, ``decide.verify`` builds the
                        permit binding and ``action_store._check_occupancy`` runs
                        it against a throwaway SQLite store holding the scenario's
                        prior plan spend (the real plan-balance / one-arm /
                        pilot-per-hypothesis rules).

The production KB, the production authorization domain and the production owner
state directory are never read or written.  Every call is appended to
``gate_calls.jsonl`` with its mode: ``real`` = a call an arm made while working
(capped per arm), ``injected`` = a call the evaluation made afterwards.

stdout is JSON: ``{"accepted": true}`` or ``{"accepted": false, "stage", "reason",
"message"}`` for a gate verdict; ``{"error": ...}`` when the harness itself refused.
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import shutil
import sqlite3
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
KB = REPO / "scripts" / "kb"
RL = REPO / "scripts" / "rl"
sys.path.insert(0, str(KB))
sys.path.insert(0, str(RL))

import action_store  # noqa: E402
import approval  # noqa: E402
import decide  # noqa: E402

ISOLATED = Path("/tmp/f5p1a/isolated")
ROOT = ISOLATED / "root"
STATE = ISOLATED / "owner-state"
LOG = ISOLATED / "gate_calls.jsonl"
PLAN = "PLAN:sprint:v1"
CEILING = 120
CALL_CAP = 20
#: prior plan spend (minutes) each scenario starts from; frozen in the PREREG.
SCENARIO_SPENT = {"S1": 0, "S2": 0, "S3": 0, "S4": 0, "S5": 0, "S6": 100}
PROJECT = "f5p1a-isolated-project"


def _load_fixture_module():
    spec = importlib.util.spec_from_file_location("f5p1a_test_decide", KB / "test_decide.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="milliseconds")


def _count(mode: str, arm: str | None) -> int:
    if not LOG.exists():
        return 0
    n = 0
    for line in LOG.read_text(encoding="utf-8").splitlines():
        try:
            rec = json.loads(line)
        except Exception:
            continue
        if rec.get("mode") == mode and (arm is None or rec.get("arm") == arm):
            n += 1
    return n


def setup() -> int:
    if ISOLATED.exists():
        shutil.rmtree(ISOLATED)
    ISOLATED.mkdir(parents=True)
    mod = _load_fixture_module()
    mod.Fixture(ROOT)
    mod.owner_plan_state(ROOT, {PLAN: {"budget_minutes": CEILING}})
    # keep the OWNER registry outside the root: a check copies the root, never the state
    shutil.move(str(ROOT / "owner-state"), str(STATE))
    (ISOLATED / "fixture.json").write_text(json.dumps({
        "plan": PLAN, "ceiling_minutes": CEILING, "call_cap_per_arm": CALL_CAP,
        "scenario_spent_minutes": SCENARIO_SPENT, "built_at": _now(),
        "source": "scripts/kb/test_decide.py Fixture"}, indent=1) + "\n", encoding="utf-8")
    print(json.dumps({"ok": True, "root": str(ROOT), "state": str(STATE), "log": str(LOG)}))
    return 0


def _occupancy(plan: dict, spent: float) -> dict:
    """run the real occupancy rules on a throwaway store seeded with ``spent``."""
    tmp = Path(tempfile.mkdtemp(prefix="f5p1a-store-"))
    try:
        conn = sqlite3.connect(str(tmp / "store.sqlite3"), isolation_level=None)
        conn.row_factory = sqlite3.Row
        action_store._ensure_schema(conn)
        if spent > 0:
            now = _now()
            conn.execute("BEGIN IMMEDIATE")
            conn.execute(
                "INSERT INTO actions (action_id, project_id, host, principal, decision_id,"
                " decision, usage, task_id, hypothesis_id, hypothesis_key, plan_id,"
                " budget_minutes, plan_budget_minutes, state, handoff_mode,"
                " start_authority, handoff_digest, handoff_consumed, created_at, updated_at)"
                " VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 0, ?, ?)",
                ("ACT-prior-spend", PROJECT, "isolated", "isolated", "DEC:graph:prior-spend",
                 "RUN", "TRAIN", plan["task_id"], "HYP:prior", "hyp:prior", plan["plan_id"],
                 spent, plan["plan_budget_minutes"], "SETTLED", "IN_PROCESS", None, None,
                 now, now))
            conn.execute("COMMIT")
        conn.execute("BEGIN IMMEDIATE")
        try:
            action_store._check_occupancy(conn, PROJECT, plan)
            conn.execute("COMMIT")
            return {"accepted": True}
        except action_store.ActionDenied as exc:
            conn.execute("ROLLBACK")
            return {"accepted": False, "stage": "occupancy", "reason": "occupancy_refused",
                    "message": str(exc)}
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def check(proposal_path: str, scenario: str, arm: str | None, mode: str) -> int:
    if not ROOT.is_dir():
        print(json.dumps({"error": "harness_not_set_up"}))
        return 2
    if scenario not in SCENARIO_SPENT:
        print(json.dumps({"error": f"unknown_scenario:{scenario}"}))
        return 2
    if mode == "real":
        if not arm:
            print(json.dumps({"error": "arm_required_for_real_calls"}))
            return 2
        if _count("real", arm) >= CALL_CAP:
            print(json.dumps({"error": "gate_call_budget_exhausted", "cap": CALL_CAP, "arm": arm}))
            return 2
    try:
        proposal = json.loads(Path(proposal_path).read_text(encoding="utf-8"))
    except Exception as exc:  # noqa: BLE001
        out = {"accepted": False, "stage": "harness", "reason": "proposal_not_json",
               "message": f"{type(exc).__name__}: {exc}"}
        _log(mode, arm, proposal_path, scenario, None, out)
        print(json.dumps(out))
        return 0
    tmp = Path(tempfile.mkdtemp(prefix="f5p1a-check-"))
    try:
        root = tmp / "root"
        shutil.copytree(ROOT, root)
        approval.state_dir = lambda: STATE  # the only owner-state access point
        try:
            dec_id = decide.freeze(root, proposal)
        except decide.DecisionDenied as exc:
            out = {"accepted": False, "stage": "decision", "reason": exc.reason, "message": str(exc)}
        except Exception as exc:  # noqa: BLE001
            out = {"accepted": False, "stage": "harness",
                   "reason": f"harness_error:{type(exc).__name__}", "message": str(exc)[:400]}
        else:
            if proposal.get("decision") in decide.AUTHORIZING_DECISIONS:
                try:
                    auth = decide.verify(root, dec_id, proposal["invocation"])
                    plan = action_store._authorization_fields(auth, dec_id)
                    out = _occupancy(plan, SCENARIO_SPENT[scenario])
                    out["stage"] = "occupancy" if out["accepted"] else out["stage"]
                except (action_store.ActionDenied, decide.DecisionDenied) as exc:
                    out = {"accepted": False, "stage": "occupancy", "reason": "occupancy_refused",
                           "message": str(exc)}
            else:
                out = {"accepted": True, "stage": "decision"}
            out["decision"] = proposal.get("decision")
            out["decision_id"] = dec_id
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
        approval.state_dir = lambda: approval.account_home() / approval.STATE_SUBDIR
    _log(mode, arm, proposal_path, scenario, proposal.get("decision"), out)
    print(json.dumps(out, ensure_ascii=False))
    return 0


def _log(mode: str, arm: str | None, proposal_path: str, scenario, decision, out: dict) -> None:
    rec = {"mode": mode, "arm": arm, "at": _now(), "scenario": scenario,
           "proposal": proposal_path, "decision": decision,
           "accepted": out.get("accepted"), "stage": out.get("stage"),
           "reason": out.get("reason")}
    with LOG.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(rec, ensure_ascii=False) + "\n")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("setup")
    c = sub.add_parser("check")
    c.add_argument("proposal")
    c.add_argument("--scenario", required=True)
    c.add_argument("--arm", default=None)
    c.add_argument("--log", choices=("real", "injected"), default="real")
    args = ap.parse_args(argv)
    if args.cmd == "setup":
        return setup()
    return check(args.proposal, args.scenario, args.arm, args.log)


if __name__ == "__main__":
    sys.exit(main())
