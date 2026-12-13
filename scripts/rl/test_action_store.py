#!/usr/bin/env python3
"""Tests for the single-use action store (scripts/rl/action_store.py).

Covers the plan's Task 4 acceptance points:

* ``test_races`` -- two processes, two worktrees, two permits for one task and a
  renumbered hypothesis must never occupy a permit twice; the loser is refused and is
  **not** retried.
* ``test_lost_handoff`` -- a failed handoff, a forged environment, a second claim, the
  death of the holding process and the advance of the clock must not release a permit.
* an unauthorized trial start leaves a trace (a REJECTED event, no permit).
* the binding layer reads ``auth["authorization"]`` and nothing else -- the frozen
  interface ruling of 2026-12-13 (``shared-interfaces.md``).
* ``RealDecideTest`` -- a *real* ``scripts/kb/decide.py`` freezes a real Decision on an
  isolated fixture root and the store occupies it.  This is the case that keeps the
  store and the decision layer from drifting apart (a fake stand-in cannot).

Run:  python3.12 scripts/rl/test_action_store.py
"""
from __future__ import annotations

import importlib.util
import json
import os
import pwd
import shutil
import signal
import socket
import sqlite3
import subprocess
import sys
import tempfile
import threading
import time
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
KB_DIR = REPO / "scripts" / "kb"
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(KB_DIR))

import action_store as A  # noqa: E402
import approval  # noqa: E402  (the owner-side plan registry lives in this module)

#: The unpatched resolver: the tests patch ``A.authorization_dir`` to an isolated root,
#: so the environment-independence check has to call the original.
REAL_AUTHORIZATION_DIR = A.authorization_dir

#: Has Task 3 landed the ``authorization`` block in ``decide.verify``'s answer yet?
#:
#: While this is ``False`` the real-``decide`` test has to supply the block itself (in
#: exactly the shape the ruling fixes, derived from the frozen record) and says so
#: loudly in the test output.  The moment Task 3 lands, this flag must be flipped to
#: ``True`` and **this file must be re-run unchanged** -- the test then asserts
#: ``answer["authorization"] == expected`` and fails loudly on any deviation from the
#: frozen provenance.  The fallback is a temporary scaffold, never a substitute for
#: the contract.
TASK3_AUTHORIZATION_LANDED = True

#: The banner the test prints while the fallback is in use (or once Task 3 has landed
#: and the flag is still stale).
TASK3_BANNER = r"""
===============================================================================
  TASK 3 HAS NOT LANDED THE 'authorization' BLOCK YET.
  scripts/kb/decide.py returns no 'authorization' key, so this test supplies the
  block itself (derived from the real frozen record, in the shape the ruling fixes).
  This is a TEMPORARY scaffold: when Task 3 lands, flip TASK3_AUTHORIZATION_LANDED
  to True in this file and RE-RUN THIS FILE UNCHANGED.
===============================================================================
"""

TASK3_LANDED_BANNER = r"""
===============================================================================
  TASK 3 HAS LANDED: decide.verify now returns the 'authorization' block and this
  test used it unchanged (answer['authorization'] == expected was asserted).
  The fallback scaffold below is inert; it must stay dead code from now on.
===============================================================================
"""


# --------------------------------------------------------------------------- stand-ins
FAKE_DECIDE_SOURCE = r'''
"""Minimal stand-in for scripts/kb/decide.py (test fixture only).

Contract mirrored from the frozen interface ruling:
  verify(root, decision_id, invocation) -> dict   raises DecisionDenied when unauthorized
  graph_lock(root)                                exclusive context manager (graph lock)
The stand-in also *enforces* that verify is called while the graph lock is held, which is
what the real implementation requires (verify is read-only and must not re-lock).

The payload it returns follows the frozen shape: the permit binding lives under the
single key ``authorization``.
"""
import contextlib
import fcntl
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
_LOCK_DEPTH = 0


class DecisionDenied(Exception):
    """The frozen decision does not authorize this invocation."""

    def __init__(self, reason="denied", detail=""):
        super().__init__(reason if not detail else f"{reason}: {detail}")
        self.reason = reason
        self.detail = detail


def _fixture():
    return json.loads((HERE / "fixture.json").read_text(encoding="utf-8"))


@contextlib.contextmanager
def graph_lock(root):
    global _LOCK_DEPTH
    path = Path(root) / ".runtime" / "graph.lock"
    path.parent.mkdir(parents=True, exist_ok=True)
    handle = open(path, "a+")
    try:
        fcntl.flock(handle.fileno(), fcntl.LOCK_EX)
        _LOCK_DEPTH += 1
        try:
            yield path
        finally:
            _LOCK_DEPTH -= 1
    finally:
        try:
            fcntl.flock(handle.fileno(), fcntl.LOCK_UN)
        finally:
            handle.close()


def verify_settlement(root, action, state):
    # This decision double models approved closeouts for state-machine tests.
    # The real denial and recovery paths are exercised in test_real_chains.
    if not action.startswith("ACT-") or state not in ("VOID", "SETTLED"):
        raise DecisionDenied("invalid settlement")


def verify(root, decision_id, invocation):
    if _LOCK_DEPTH <= 0:
        raise DecisionDenied("verify_called_without_lock")
    entry = _fixture().get("decisions", {}).get(decision_id)
    if entry is None:
        raise DecisionDenied("decision_not_found", str(decision_id))
    if entry.get("authorized") is False:
        raise DecisionDenied("decision_authorizes_nothing")
    expected = entry.get("expect_invocation")
    if expected is not None and expected != invocation:
        raise DecisionDenied("configuration_drift", "the invocation does not match")
    return entry.get("payload", {})
'''

RESERVE_RUNNER_SOURCE = r'''
import importlib.util
import json
import sys
import time
from pathlib import Path

root = Path(sys.argv[1])
state_dir = Path(sys.argv[2])
fake_dir = Path(sys.argv[3])
decision = sys.argv[4]
invocation = json.loads(sys.argv[5])
start_at = float(sys.argv[6])
rl_dir = sys.argv[7]

sys.path.insert(0, rl_dir)
import action_store as A

A.authorization_dir = lambda: state_dir
spec = importlib.util.spec_from_file_location("decide", str(fake_dir / "decide.py"))
mod = importlib.util.module_from_spec(spec)
sys.modules["decide"] = mod
spec.loader.exec_module(mod)

while time.time() < start_at:
    time.sleep(0.005)
try:
    action = A.reserve(root, decision, invocation)
    print(json.dumps({"status": "RESERVED", "action": action}))
except Exception as exc:  # noqa: BLE001 - the runner reports any refusal
    print(json.dumps({"status": "DENIED", "error": str(exc), "type": type(exc).__name__}))
'''

HOLDER_RUNNER_SOURCE = r'''
"""Reserve a permit and then die without settling it (a crashed holder)."""
import importlib.util
import json
import os
import sys
import time
from pathlib import Path

root = Path(sys.argv[1])
state_dir = Path(sys.argv[2])
fake_dir = Path(sys.argv[3])
decision = sys.argv[4]
rl_dir = sys.argv[5]

sys.path.insert(0, rl_dir)
import action_store as A

A.authorization_dir = lambda: state_dir
spec = importlib.util.spec_from_file_location("decide", str(fake_dir / "decide.py"))
mod = importlib.util.module_from_spec(spec)
sys.modules["decide"] = mod
spec.loader.exec_module(mod)

action = A.reserve(root, decision, {"cmd": "train"})
print(json.dumps({"status": "RESERVED", "action": action}), flush=True)
time.sleep(300)
'''

HANDOFF_RUNNER_SOURCE = r'''
import importlib.util
import json
import os
import sys
from pathlib import Path

state_dir = Path(sys.argv[1])
fake_dir = Path(sys.argv[2])
action = sys.argv[3]
fd = int(sys.argv[4])
rl_dir = sys.argv[5]

sys.path.insert(0, rl_dir)
import action_store as A

A.authorization_dir = lambda: state_dir
spec = importlib.util.spec_from_file_location("decide", str(fake_dir / "decide.py"))
mod = importlib.util.module_from_spec(spec)
sys.modules["decide"] = mod
spec.loader.exec_module(mod)

with os.fdopen(fd, "rb") as fh:
    proof = fh.read()
try:
    A.handoff(action, proof)
    print(json.dumps({"status": "HANDED_OFF"}))
except Exception as exc:  # noqa: BLE001
    print(json.dumps({"status": "DENIED", "error": str(exc), "type": type(exc).__name__}))
'''


RECORD_RUNNER_SOURCE = r'''
"""Record a state transition in its own process, with a rendezvous on the first read.

The runner wraps the store's connection so that it publishes a marker file right after
the action row was read and (for the first writer) waits for the other writer's marker.
Both writers therefore saw the *same* state before either of them wrote -- which is
exactly the window the pre-fix implementation read outside its transaction.
"""
import importlib.util
import json
import sys
import time
from pathlib import Path

state_dir = Path(sys.argv[1])
action = sys.argv[2]
target = sys.argv[3]
rendezvous = Path(sys.argv[4])
tag = sys.argv[5]
rl_dir = sys.argv[6]

sys.path.insert(0, rl_dir)
import action_store as A

# Use the same decision authority in both competing writers as in reserve().
sys.path.insert(0, sys.argv[7])
import decide

A.authorization_dir = lambda: state_dir
_real_open = A._open_domain


def open_domain(root=None):
    conn, identity = _real_open(root)

    class Proxy:
        def __getattr__(self, name):
            return getattr(conn, name)

        def execute(self, sql, *args, **kwargs):
            result = conn.execute(sql, *args, **kwargs)
            if sql.lstrip().upper().startswith("SELECT * FROM ACTIONS"):
                (rendezvous / ("read-" + tag)).write_text("x", encoding="utf-8")
                if tag == "0":
                    other = rendezvous / "read-1"
                    deadline = time.time() + 2.0
                    while not other.exists() and time.time() < deadline:
                        time.sleep(0.005)
            return result

    return Proxy(), identity


A._open_domain = open_domain

try:
    A.record(action, target, {"writer": tag})
    print(json.dumps({"status": "OK", "state": target}))
except Exception as exc:  # noqa: BLE001 - the runner reports any refusal
    print(json.dumps({"status": "DENIED", "error": str(exc), "type": type(exc).__name__}))
'''

START_RUNNER_SOURCE = r'''
"""Try to start a permit from another process (it may not)."""
import importlib.util
import json
import sys
from pathlib import Path

state_dir = Path(sys.argv[1])
action = sys.argv[2]
rl_dir = sys.argv[3]

sys.path.insert(0, rl_dir)
import action_store as A

A.authorization_dir = lambda: state_dir

try:
    A.record(action, "STARTED", {"by": "another process"})
    print(json.dumps({"status": "OK"}))
except Exception as exc:  # noqa: BLE001
    print(json.dumps({"status": "DENIED", "error": str(exc), "type": type(exc).__name__}))
'''

HANDOFF_RACE_RUNNER_SOURCE = r'''
"""Consume a handoff credential while another writer advances the same action.

The runner publishes a marker right after the action row was read and waits until the
concurrent writer has committed, so the credential is consumed *after* the action has
already moved on.
"""
import importlib.util
import json
import sys
import time
from pathlib import Path

state_dir = Path(sys.argv[1])
action = sys.argv[2]
proof = bytes.fromhex(sys.argv[3])
rendezvous = Path(sys.argv[4])
rl_dir = sys.argv[5]

sys.path.insert(0, rl_dir)
import action_store as A

A.authorization_dir = lambda: state_dir
_real_open = A._open_domain


def open_domain(root=None):
    conn, identity = _real_open(root)

    class Proxy:
        def __getattr__(self, name):
            return getattr(conn, name)

        def execute(self, sql, *args, **kwargs):
            result = conn.execute(sql, *args, **kwargs)
            if sql.lstrip().upper().startswith("SELECT * FROM ACTIONS"):
                (rendezvous / "handoff-read").write_text("x", encoding="utf-8")
                done = rendezvous / "record-committed"
                deadline = time.time() + 2.0
                while not done.exists() and time.time() < deadline:
                    time.sleep(0.005)
            return result

    return Proxy(), identity


A._open_domain = open_domain

try:
    A.handoff(action, proof)
    print(json.dumps({"status": "HANDED_OFF"}))
except Exception as exc:  # noqa: BLE001
    print(json.dumps({"status": "DENIED", "error": str(exc), "type": type(exc).__name__}))
'''


def authorization(decision_id, task_id="task-A", hypothesis_id="H:1", plan_id="PLAN:1",
                  kind="RUN", purpose="TRAIN", budget_minutes=30.0,
                  plan_budget_minutes=10000.0):
    """The frozen ``authorization`` block of the ruling (and nothing else).

    ``kind`` is the authorizing kind (RUN / PILOT); ``purpose`` is the use
    (TRAIN / SUBMIT).  The two axes are separate and the store keeps them apart.
    """
    return {
        "decision_id": decision_id,
        "decision": kind,
        "purpose": purpose,
        "task_id": task_id,
        "hypothesis_id": hypothesis_id,
        "plan_id": plan_id,
        "budget_minutes": budget_minutes,
        "plan_budget_minutes": plan_budget_minutes,
    }


def payload(decision_id, **kwargs):
    """The full ``decide.verify`` payload of the frozen interface ruling."""
    block = authorization(decision_id, **kwargs)
    return {
        "decision_id": decision_id,
        "decision": block["decision"],
        "purpose": block["purpose"],
        "task_id": block["task_id"],
        "task_version": "v1",
        "authorized": True,
        "decided_at": "2026-12-12T00:00:00+00:00",
        "verified_at": "2026-12-12T00:00:00+00:00",
        "fingerprint": "0" * 64,
        "evidence": ["OBS:x"],
        "counter": [],
        "positive_edges": ["OBS:x"],
        "budget": {"minutes": block["budget_minutes"],
                   "plan_budget_minutes": block["plan_budget_minutes"]},
        "artifacts": {},
        "brief_digest": "b" * 64,
        "authorization": block,
    }


class ActionStoreTest(unittest.TestCase):
    """Shared fixture: one owner-provisioned authorization domain, one git project."""

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="action-store-"))
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)

        self.state_dir = self.tmp / "state" / "graph-decisions"
        self.state_dir.mkdir(parents=True)

        self.repo = self.tmp / "repo"
        self.repo.mkdir()
        self._git(self.repo, "init", "-q")
        self._git(self.repo, "-c", "user.email=t@example.com", "-c", "user.name=test",
                  "commit", "-q", "--allow-empty", "-m", "init")

        self.fake_dir = self.tmp / "fake"
        self.fake_dir.mkdir()
        (self.fake_dir / "decide.py").write_text(FAKE_DECIDE_SOURCE, encoding="utf-8")
        self.set_decisions({})

        self.write_identity(self.state_dir, self.repo)

        self._patch = self._patch_dir(self.state_dir)
        self._patch.start()
        self.addCleanup(self._patch.stop)

    # ------------------------------------------------------------------ helpers
    @staticmethod
    def _git(cwd, *args):
        return subprocess.run(["git", *args], cwd=str(cwd), capture_output=True, text=True,
                              check=True)

    @staticmethod
    def _patch_dir(state_dir):
        from unittest import mock
        return mock.patch.object(A, "authorization_dir", lambda: state_dir)

    def write_identity(self, state_dir, project_root, **overrides):
        identity = {
            "schema": 1,
            "project": A.project_key(project_root),
            "host": socket.gethostname(),
            "principal": pwd.getpwuid(os.getuid()).pw_name,
        }
        identity.update(overrides)
        state_dir.mkdir(parents=True, exist_ok=True)
        (state_dir / "identity.json").write_text(json.dumps(identity, indent=2), encoding="utf-8")
        return identity

    def set_decisions(self, decisions):
        (self.fake_dir / "fixture.json").write_text(
            json.dumps({"decisions": decisions}, indent=2), encoding="utf-8")

    def install_fake_decide(self):
        spec = importlib.util.spec_from_file_location("decide", str(self.fake_dir / "decide.py"))
        mod = importlib.util.module_from_spec(spec)
        sys.modules["decide"] = mod
        spec.loader.exec_module(mod)
        self.addCleanup(self._restore_decide)
        return mod

    @staticmethod
    def _restore_decide():
        sys.modules.pop("decide", None)

    def authorize(self, decision_id, **kwargs):
        self.set_decisions({decision_id: {"payload": payload(decision_id, **kwargs)}})

    def reserve(self, root=None, decision="DEC:ok", invocation=None, secret=None, **kwargs):
        root = self.repo if root is None else root
        invocation = {"cmd": "train", "steps": 100} if invocation is None else invocation
        self.authorize(decision, **kwargs)
        return A.reserve(root, decision, invocation, handoff_secret=secret)

    def db(self):
        conn = sqlite3.connect(str(self.state_dir / "actions.sqlite3"))
        conn.row_factory = sqlite3.Row
        return conn

    def rows(self, table="actions"):
        with self.db() as conn:
            return [dict(r) for r in conn.execute(f"SELECT * FROM {table} ORDER BY rowid")]

    def action_row(self, action):
        with self.db() as conn:
            row = conn.execute("SELECT * FROM actions WHERE action_id = ?",
                               (action,)).fetchone()
        return dict(row) if row else None

    def spawn_reserve(self, root, decision, invocation, start_at):
        runner = self.tmp / f"runner_{time.time_ns()}.py"
        runner.write_text(RESERVE_RUNNER_SOURCE, encoding="utf-8")
        return subprocess.Popen(
            [sys.executable, str(runner), str(root), str(self.state_dir), str(self.fake_dir),
             decision, json.dumps(invocation), str(start_at), str(HERE)],
            stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)

    @staticmethod
    def _read(proc):
        out, err = proc.communicate(timeout=120)
        assert proc.returncode == 0, err[-2000:]
        lines = [ln for ln in out.splitlines() if ln.strip()]
        assert lines, out + err
        return json.loads(lines[-1])

    def _start_in_another_process(self, action):
        """Try to start ``action`` from a separate interpreter; report what happened."""
        runner = self.tmp / f"start_runner_{time.time_ns()}.py"
        runner.write_text(START_RUNNER_SOURCE, encoding="utf-8")
        proc = subprocess.Popen(
            [sys.executable, str(runner), str(self.state_dir), action, str(HERE)],
            stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        return self._read(proc)

    def _clone_row(self, action, **over):
        """Insert a raw copy of an action row (bypassing the store's checks)."""
        row = self.action_row(action)
        values = {k: row[k] for k in row}
        values.update(over)
        columns = ", ".join(values)
        marks = ", ".join("?" for _ in values)
        with self.db() as conn:
            conn.execute(f"INSERT INTO actions ({columns}) VALUES ({marks})",
                         list(values.values()))

    # ------------------------------------------------------------------ basics
    def test_reserve_records_the_full_state_machine(self):
        self.install_fake_decide()
        action = self.reserve(task_id="task-A", hypothesis_id="H:wheel:g3")
        self.assertTrue(action.startswith("ACT-"))

        row = self.action_row(action)
        self.assertEqual(row["state"], "RESERVED")
        self.assertEqual(row["decision_id"], "DEC:ok")
        self.assertEqual(row["task_id"], "task-A")
        self.assertEqual(row["decision"], "RUN")
        self.assertEqual(row["usage"], "TRAIN")
        self.assertEqual(self.rows("settlements")[0]["action_id"], action)
        self.assertIsNone(self.rows("settlements")[0]["closed_at"])

        A.record(action, "STARTED", {"pid": 4242})
        A.record(action, "PENDING_SETTLEMENT", {"reads": 3})
        A.record(action, "SETTLED", {"summary": "ok"})

        self.assertEqual(self.action_row(action)["state"], "SETTLED")
        settlement = self.rows("settlements")[0]
        self.assertEqual(settlement["outcome"], "SETTLED")
        self.assertIsNotNone(settlement["closed_at"])

        trail = A.events(self.repo)
        kinds = [(e["kind"], e["state"]) for e in trail]
        self.assertIn(("RESERVED", "RESERVED"), kinds)
        self.assertIn(("STATE", "STARTED"), kinds)
        self.assertIn(("STATE", "PENDING_SETTLEMENT"), kinds)
        self.assertIn(("STATE", "SETTLED"), kinds)
        first = [e for e in trail if e["action_id"] == action][0]
        self.assertEqual(first["decision_id"], "DEC:ok")

    def test_illegal_transition_is_refused(self):
        self.install_fake_decide()
        action = self.reserve()
        with self.assertRaises(A.ActionDenied):
            A.record(action, "SETTLED", {})  # RESERVED -> SETTLED is not a legal edge
        with self.assertRaises(A.ActionDenied):
            A.record(action, "NOT_A_STATE", {})
        A.record(action, "STARTED", {})
        A.record(action, "PENDING_VERIFY", {"reason": "receipt lost"})
        A.record(action, "SETTLED", {})
        with self.assertRaises(A.ActionDenied):
            A.record(action, "STARTED", {})  # terminal

    def test_unauthorized_trial_start_leaves_a_trace(self):
        self.install_fake_decide()
        self.set_decisions({"DEC:denied": {"authorized": False}})
        with self.assertRaises(A.ActionDenied):
            A.reserve(self.repo, "DEC:denied", {"cmd": "train"})
        with self.assertRaises(A.ActionDenied):
            A.reserve(self.repo, "DEC:unknown", {"cmd": "train"})

        self.assertEqual(self.rows(), [], "a refused attempt must not create a permit")
        trail = A.events(self.repo)
        rejected = [e for e in trail if e["kind"] == "REJECTED"]
        self.assertEqual(len(rejected), 2, trail)
        self.assertTrue(all(e["action_id"] is None for e in rejected))
        self.assertIn("verification denied", rejected[0]["detail"]["reason"])
        self.assertEqual(rejected[0]["decision_id"], "DEC:denied")

    # ------------------------------------------------------------------ the binding layer
    def test_binding_is_read_only_from_the_authorization_block(self):
        """A payload without the ``authorization`` key is refused -- no guessing."""
        self.install_fake_decide()
        # the shape the store used to guess at: everything at the top level
        legacy_shape = {
            "decision_id": "DEC:legacy",
            "decision": "RUN",
            "purpose": "TRAIN",
            "task_id": "task-A",
            "budget": {"minutes": 30},
            "budget_minutes": 30.0,
            "plan_budget_minutes": 100.0,
            "hypothesis_id": "H:1",
            "plan_id": "PLAN:1",
        }
        self.set_decisions({"DEC:legacy": {"payload": legacy_shape}})
        with self.assertRaises(A.ActionDenied) as ctx:
            A.reserve(self.repo, "DEC:legacy", {"cmd": "train"})
        self.assertIn("authorization", str(ctx.exception))
        self.assertEqual(self.rows(), [], "no permit may be occupied")

    def test_every_missing_authorization_field_is_named(self):
        self.install_fake_decide()
        for field in ("decision_id", "decision", "purpose", "task_id", "hypothesis_id",
                      "plan_id", "budget_minutes", "plan_budget_minutes"):
            with self.subTest(field=field):
                block = authorization("DEC:x")
                block.pop(field)
                self.set_decisions({"DEC:x": {"payload": {"authorization": block}}})
                with self.assertRaises(A.ActionDenied) as ctx:
                    A.reserve(self.repo, "DEC:x", {"cmd": "train"})
                self.assertIn(field, str(ctx.exception))
        self.assertEqual(self.rows(), [])

    def test_authorization_block_must_match_the_requested_decision(self):
        self.install_fake_decide()
        block = authorization("DEC:other")
        self.set_decisions({"DEC:x": {"payload": {"authorization": block}}})
        with self.assertRaises(A.ActionDenied) as ctx:
            A.reserve(self.repo, "DEC:x", {"cmd": "train"})
        self.assertIn("DEC:other", str(ctx.exception))

    def test_the_two_axes_are_kept_apart(self):
        """``decision`` is the authorizing kind, ``purpose`` is the use."""
        self.install_fake_decide()
        action = self.reserve(decision="DEC:pilot", kind="PILOT", purpose="TRAIN",
                              task_id="task-P", hypothesis_id="H:pilot",
                              budget_minutes=10.0)
        row = self.action_row(action)
        self.assertEqual(row["decision"], "PILOT")
        self.assertEqual(row["usage"], "TRAIN")

        # a submission is a use, not a kind
        action = self.reserve(decision="DEC:submit", purpose="SUBMIT",
                              task_id="task-S", hypothesis_id="H:submit")
        row = self.action_row(action)
        self.assertEqual(row["decision"], "RUN")
        self.assertEqual(row["usage"], "SUBMIT")

    def test_a_pilot_can_never_authorize_a_submission(self):
        self.install_fake_decide()
        with self.assertRaises(A.ActionDenied) as ctx:
            self.reserve(decision="DEC:p", kind="PILOT", purpose="SUBMIT", budget_minutes=10.0)
        self.assertIn("pilot", str(ctx.exception).lower())

    def test_pilot_is_capped_at_fifteen_minutes(self):
        self.install_fake_decide()
        with self.assertRaises(A.ActionDenied) as ctx:
            self.reserve(decision="DEC:p", kind="PILOT", budget_minutes=16.0)
        self.assertIn("15", str(ctx.exception))
        # the cap is keyed on the authorizing kind, not on the use
        self.reserve(decision="DEC:run", budget_minutes=60.0)

    # ------------------------------------------------------------------ occupancy
    def test_task_debt_blocks_the_next_permit(self):
        self.install_fake_decide()
        first = self.reserve(decision="DEC:1", task_id="task-A", hypothesis_id="H:1")
        with self.assertRaises(A.ActionDenied) as ctx:
            self.reserve(decision="DEC:2", task_id="task-A", hypothesis_id="H:2")
        self.assertIn("task-A", str(ctx.exception))

        A.record(first, "STARTED", {})
        A.record(first, "PENDING_SETTLEMENT", {})
        with self.assertRaises(A.ActionDenied):
            self.reserve(decision="DEC:3", task_id="task-A", hypothesis_id="H:3")

        A.record(first, "SETTLED", {})
        second = self.reserve(decision="DEC:4", task_id="task-A", hypothesis_id="H:4")
        self.assertNotEqual(first, second)

    def test_a_decision_is_consumed_exactly_once(self):
        self.install_fake_decide()
        first = self.reserve(decision="DEC:once", task_id="task-A", hypothesis_id="H:1")
        A.record(first, "STARTED", {})
        A.record(first, "PENDING_SETTLEMENT", {})
        A.record(first, "SETTLED", {})
        with self.assertRaises(A.ActionDenied) as ctx:
            self.reserve(decision="DEC:once", task_id="task-B", hypothesis_id="H:2")
        self.assertIn("already consumed", str(ctx.exception))

    def test_hypothesis_renumbering_cannot_double_occupy(self):
        self.install_fake_decide()
        # RUN: a renumbered hypothesis of the same plan may not run twice at the same time.
        first = self.reserve(decision="DEC:1", task_id="task-A", hypothesis_id="H:wheel:g3-01",
                             plan_id="PLAN:1")
        with self.assertRaises(A.ActionDenied):
            self.reserve(decision="DEC:2", task_id="task-B", hypothesis_id="H:wheel:g3-02",
                         plan_id="PLAN:1")
        A.record(first, "STARTED", {})
        A.record(first, "PENDING_SETTLEMENT", {})
        A.record(first, "SETTLED", {})
        # once settled the plan may run again, but only under a new decision.
        self.reserve(decision="DEC:3", task_id="task-A", hypothesis_id="H:wheel:g3-03",
                     plan_id="PLAN:1")

        # PILOT (R8-P): one pilot per hypothesis, renumbering included, ever.
        pilot = self.reserve(decision="DEC:p1", task_id="task-C", hypothesis_id="H:pilot-01",
                             plan_id="PLAN:2", kind="PILOT", budget_minutes=10.0)
        A.record(pilot, "STARTED", {})
        A.record(pilot, "PENDING_SETTLEMENT", {})
        A.record(pilot, "SETTLED", {})
        with self.assertRaises(A.ActionDenied):
            self.reserve(decision="DEC:p2", task_id="task-D", hypothesis_id="H:pilot-02",
                         plan_id="PLAN:2", kind="PILOT", budget_minutes=10.0)

    def test_plan_budget_balance(self):
        self.install_fake_decide()
        first = self.reserve(decision="DEC:1", task_id="task-A", hypothesis_id="H:1",
                             plan_id="PLAN:1", budget_minutes=90.0, plan_budget_minutes=100.0)
        A.record(first, "STARTED", {})
        A.record(first, "PENDING_SETTLEMENT", {})
        A.record(first, "SETTLED", {})
        with self.assertRaises(A.ActionDenied) as ctx:
            self.reserve(decision="DEC:2", task_id="task-B", hypothesis_id="H:2",
                         plan_id="PLAN:1", budget_minutes=60.0, plan_budget_minutes=100.0)
        self.assertIn("PLAN:1", str(ctx.exception))

    def test_the_plan_balance_check_applies_to_a_run_too(self):
        """Amendment item 8: RUN is not exempt from the remaining-quota re-check."""
        self.install_fake_decide()
        first = self.reserve(decision="DEC:run1", task_id="task-A", hypothesis_id="H:1",
                             plan_id="PLAN:r", kind="RUN", budget_minutes=90.0,
                             plan_budget_minutes=100.0)
        self.assertEqual(self.action_row(first)["decision"], "RUN")
        A.record(first, "STARTED", {})
        A.record(first, "PENDING_SETTLEMENT", {})
        A.record(first, "SETTLED", {})
        with self.assertRaises(A.ActionDenied) as ctx:
            self.reserve(decision="DEC:run2", task_id="task-B", hypothesis_id="H:2",
                         plan_id="PLAN:r", kind="RUN", budget_minutes=30.0,
                         plan_budget_minutes=100.0)
        self.assertIn("PLAN:r", str(ctx.exception))
        self.assertIn("100", str(ctx.exception))

    def test_the_plan_balance_check_applies_to_a_pilot_too(self):
        self.install_fake_decide()
        first = self.reserve(decision="DEC:pil1", task_id="task-A", hypothesis_id="H:p1",
                             plan_id="PLAN:p", kind="PILOT", budget_minutes=10.0,
                             plan_budget_minutes=15.0)
        A.record(first, "STARTED", {})
        A.record(first, "PENDING_SETTLEMENT", {})
        A.record(first, "SETTLED", {})
        with self.assertRaises(A.ActionDenied) as ctx:
            self.reserve(decision="DEC:pil2", task_id="task-B", hypothesis_id="H:p2",
                         plan_id="PLAN:p", kind="PILOT", budget_minutes=10.0,
                         plan_budget_minutes=15.0)
        self.assertIn("PLAN:p", str(ctx.exception))

    def test_started_abort_does_not_refund_the_plan(self):
        self.install_fake_decide()
        first = self.reserve(decision="DEC:1", task_id="task-A", hypothesis_id="H:1",
                             plan_id="PLAN:1", budget_minutes=90.0, plan_budget_minutes=100.0)
        A.record(first, "STARTED", {})
        A.record(first, "VOID", {"reason": "aborted"})
        with self.assertRaisesRegex(A.ActionDenied, "minutes used"):
            self.reserve(decision="DEC:2", task_id="task-B", hypothesis_id="H:2",
                         plan_id="PLAN:1", budget_minutes=60.0, plan_budget_minutes=100.0)

    def test_a_voided_action_returns_its_minutes_to_the_plan(self):
        """VOID means *proven not started* (design §45), so nothing was spent.

        A voided permit therefore frees its minutes; a retry still needs a NEW
        decision (the decision-consumed-once rule), which the plan balance does not
        replace.
        """
        self.install_fake_decide()
        first = self.reserve(decision="DEC:1", task_id="task-A", hypothesis_id="H:1",
                             plan_id="PLAN:1", budget_minutes=90.0, plan_budget_minutes=100.0)
        A.record(first, "VOID", {"reason": "never started"})

        # 90 minutes are back in the plan, so 60 more fit into the 100-minute ceiling
        action = self.reserve(decision="DEC:2", task_id="task-B", hypothesis_id="H:2",
                              plan_id="PLAN:1", budget_minutes=60.0,
                              plan_budget_minutes=100.0)
        self.assertEqual(self.action_row(action)["budget_minutes"], 60.0)

    def test_a_submission_does_not_charge_the_training_balance(self):
        """A SUBMIT decision repeats the training minutes; it must not pay them again.

        A settled RUN spends 90 of a 100-minute plan.  The frozen SUBMIT decision
        that follows carries the same 90 minutes as its ``budget_minutes`` (the
        training time the submission is based on).  Before the fix the balance
        summed every row of the plan, so 90 + 90 crossed the ceiling and a
        legitimate submission was refused.
        """
        self.install_fake_decide()
        run = self.reserve(decision="DEC:run1", task_id="task-A", hypothesis_id="H:1",
                           plan_id="PLAN:1", budget_minutes=90.0, plan_budget_minutes=100.0)
        A.record(run, "STARTED", {})
        A.record(run, "PENDING_SETTLEMENT", {})
        A.record(run, "SETTLED", {})

        submit = self.reserve(decision="DEC:sub1", task_id="task-S", hypothesis_id="H:sub1",
                              plan_id="PLAN:1", purpose="SUBMIT", budget_minutes=90.0,
                              plan_budget_minutes=100.0)
        self.assertEqual(self.action_row(submit)["usage"], "SUBMIT")

        # the submission neither refills nor charges the training ledger:
        with self.assertRaises(A.ActionDenied) as ctx:
            self.reserve(decision="DEC:run2", task_id="task-B", hypothesis_id="H:2",
                         plan_id="PLAN:1", budget_minutes=20.0,
                         plan_budget_minutes=100.0)
        self.assertIn("PLAN:1", str(ctx.exception))
        self.assertIn("90", str(ctx.exception))

    def test_the_store_uses_the_frozen_ceiling_verbatim(self):
        """The ceiling is owner state: the store consumes it, it never re-derives it.

        The store owns the *consumption* side (how much the plan already spent); the
        owner owns the ceiling.  So the balance check must use exactly the ceiling the
        frozen record carries -- not a store-local copy of an older one, and not a
        widened one.
        """
        self.install_fake_decide()
        # the plan spent 90 of its 100 minutes
        self.reserve(decision="DEC:1", task_id="task-A", hypothesis_id="H:1",
                     plan_id="PLAN:1", budget_minutes=90.0, plan_budget_minutes=100.0)
        # a ceiling that is still 100 leaves no room -> refused
        with self.assertRaises(A.ActionDenied) as ctx:
            self.reserve(decision="DEC:2", task_id="task-B", hypothesis_id="H:2",
                         plan_id="PLAN:1", budget_minutes=60.0, plan_budget_minutes=100.0)
        self.assertIn("100", str(ctx.exception))
        # a ceiling the owner raised leaves room -> allowed, and the store used the
        # ceiling of the frozen record, not the older one
        action = self.reserve(decision="DEC:3", task_id="task-C", hypothesis_id="H:3",
                              plan_id="PLAN:1", budget_minutes=60.0,
                              plan_budget_minutes=200.0)
        self.assertEqual(self.action_row(action)["plan_budget_minutes"], 200.0)
        # and the store did not consume anything by the refused attempt
        self.assertEqual(len(self.rows()), 2, self.rows())

    # ------------------------------------------------------------------ domain / identity
    def test_missing_authorization_domain_is_refused_and_never_created(self):
        self.install_fake_decide()
        missing = self.tmp / "absent-state"
        with self._patch_dir(missing):
            with self.assertRaises(A.AuthorizationUnavailable):
                A.reserve(self.repo, "DEC:ok", {"cmd": "train"})
        self.assertFalse(missing.exists(), "the store must never create an authorization domain")

    def test_identity_mismatch_is_refused(self):
        self.install_fake_decide()
        for field, value in (("project", "0" * 64), ("host", "some-other-host"),
                             ("principal", "some-other-user")):
            with self.subTest(field=field):
                self.write_identity(self.state_dir, self.repo, **{field: value})
                with self.assertRaises(A.AuthorizationUnavailable):
                    A.reserve(self.repo, "DEC:ok", {"cmd": "train"})
        self.write_identity(self.state_dir, self.repo)
        (self.state_dir / "identity.json").unlink()
        with self.assertRaises(A.AuthorizationUnavailable):
            A.reserve(self.repo, "DEC:ok", {"cmd": "train"})

    def test_an_outdated_state_database_is_refused(self):
        """An older database keyed its indexes on ``purpose`` -- it must not be used."""
        self.install_fake_decide()
        db = self.state_dir / "actions.sqlite3"
        conn = sqlite3.connect(str(db))
        conn.execute(
            "CREATE TABLE actions (action_id TEXT PRIMARY KEY, project_id TEXT, "
            "host TEXT, principal TEXT, decision_id TEXT, task_id TEXT, "
            "hypothesis_id TEXT, hypothesis_key TEXT, plan_id TEXT, purpose TEXT, "
            "budget_minutes REAL, state TEXT, handoff_digest TEXT, "
            "handoff_consumed INTEGER, created_at TEXT, updated_at TEXT)")
        conn.commit()
        conn.close()
        with self.assertRaises(A.AuthorizationUnavailable) as ctx:
            A.reserve(self.repo, "DEC:ok", {"cmd": "train"})
        self.assertIn("outdated schema", str(ctx.exception))

    def test_authorization_dir_ignores_the_environment(self):
        home = Path(pwd.getpwuid(os.getuid()).pw_dir)
        self.assertEqual(REAL_AUTHORIZATION_DIR(),
                         home / ".local" / "state" / "duckbench-rir" / "graph-decisions")
        old = os.environ.get("HOME")
        os.environ["HOME"] = "/tmp/not-a-real-home"
        try:
            self.assertEqual(REAL_AUTHORIZATION_DIR(),
                             home / ".local" / "state" / "duckbench-rir" / "graph-decisions")
        finally:
            if old is None:
                os.environ.pop("HOME", None)
            else:
                os.environ["HOME"] = old

    def test_a_new_worktree_does_not_create_a_new_authorization_domain(self):
        """One project, one domain: a second worktree shares it, it does not fork it."""
        self.install_fake_decide()
        wt = self.tmp / "wt2"
        self._git(self.repo, "worktree", "add", "-q", "-b", "wt2", str(wt))
        self.assertEqual(A.project_key(wt), A.project_key(self.repo))

        self.authorize("DEC:wt", task_id="task-W", hypothesis_id="H:wt", plan_id="PLAN:wt")
        A.reserve(wt, "DEC:wt", {"cmd": "train"})

        identities = [p.name for p in self.state_dir.iterdir() if p.name == "identity.json"]
        self.assertEqual(identities, ["identity.json"], "the domain must not fork")
        self.assertEqual(len(self.rows()), 1, "one project, one state database")
        trail = A.events(self.repo)
        self.assertEqual(len([e for e in trail if e["kind"] == "RESERVED"]), 1, trail)

    # ------------------------------------------------------------------ races
    def test_races(self):
        """Two processes, two worktrees, two permits for one task, renumbered hypothesis."""
        self.install_fake_decide()

        # (1) two processes, same worktree, same decision -> exactly one permit.
        self.authorize("DEC:race", task_id="task-A", hypothesis_id="H:race", plan_id="PLAN:r1")
        start_at = time.time() + 0.8
        procs = [self.spawn_reserve(self.repo, "DEC:race", {"cmd": "train"}, start_at)
                 for _ in range(2)]
        outs = [self._read(p) for p in procs]
        self.assertEqual([o["status"] for o in outs].count("RESERVED"), 1, outs)
        self.assertEqual(len(self.rows()), 1, outs)

        # (2) two worktrees of the same project, same decision -> exactly one permit.
        wt = self.tmp / "wt2"
        self._git(self.repo, "worktree", "add", "-q", "-b", "wt2", str(wt))
        self.assertEqual(A.project_key(wt), A.project_key(self.repo),
                         "worktrees of one project must share the authorization domain")
        self.authorize("DEC:wt", task_id="task-B", hypothesis_id="H:wt", plan_id="PLAN:r2")
        start_at = time.time() + 0.8
        procs = [self.spawn_reserve(root, "DEC:wt", {"cmd": "train"}, start_at)
                 for root in (self.repo, wt)]
        outs = [self._read(p) for p in procs]
        self.assertEqual([o["status"] for o in outs].count("RESERVED"), 1, outs)

        # (3) two different permits for the same task -> exactly one permit.
        self.authorize("DEC:t1", task_id="task-C", hypothesis_id="H:t1", plan_id="PLAN:r3")
        self.authorize("DEC:t2", task_id="task-C", hypothesis_id="H:t2", plan_id="PLAN:r3")
        start_at = time.time() + 0.8
        procs = [self.spawn_reserve(self.repo, decision, {"cmd": "train"}, start_at)
                 for decision in ("DEC:t1", "DEC:t2")]
        outs = [self._read(p) for p in procs]
        self.assertEqual([o["status"] for o in outs].count("RESERVED"), 1, outs)

        # (4) the same hypothesis renumbered must not occupy a second time.
        self.authorize("DEC:h1", task_id="task-D", hypothesis_id="H:hyp-01", plan_id="PLAN:r4")
        self.authorize("DEC:h2", task_id="task-E", hypothesis_id="H:hyp-02", plan_id="PLAN:r4")
        start_at = time.time() + 0.8
        procs = [self.spawn_reserve(self.repo, decision, {"cmd": "train"}, start_at)
                 for decision in ("DEC:h1", "DEC:h2")]
        outs = [self._read(p) for p in procs]
        self.assertEqual([o["status"] for o in outs].count("RESERVED"), 1, outs)

        live = [r for r in self.rows() if r["state"] not in ("SETTLED", "VOID")]
        self.assertEqual(len(live), 4, live)  # one permit per race, never two

        # the losers were refused and NOT retried: one RESERVED and one REJECTED per race
        trail = A.events(self.repo)
        reserved = [e for e in trail if e["kind"] == "RESERVED"]
        rejected = [e for e in trail if e["kind"] == "REJECTED"]
        self.assertEqual(len(reserved), 4, trail)
        self.assertEqual(len(rejected), 4, trail)

    # ------------------------------------------------------------------ handoff
    def test_lost_handoff(self):
        """Failed handoff, forged environment, second claim, dead process, clock advance."""
        self.install_fake_decide()
        secret = os.urandom(32)

        # (1) a failed handoff keeps the permit occupied and changes nothing.
        action = self.reserve(task_id="task-A", hypothesis_id="H:lost", secret=secret)
        with self.assertRaises(A.ActionDenied):
            A.handoff(action, b"not-the-secret")
        row = self.action_row(action)
        self.assertEqual(row["state"], "RESERVED")
        self.assertEqual(row["handoff_consumed"], 0)
        with self.assertRaises(A.ActionDenied):
            self.reserve(decision="DEC:again", task_id="task-A", hypothesis_id="H:lost2")

        # (2) a forged environment must not unlock the permit.
        forged = os.urandom(32)
        os.environ["FAKE_HANDOFF"] = forged.hex()
        try:
            with self.assertRaises(A.ActionDenied):
                A.handoff(action, bytes.fromhex(os.environ["FAKE_HANDOFF"]))
        finally:
            os.environ.pop("FAKE_HANDOFF", None)
        blob = (self.state_dir / "actions.sqlite3").read_bytes()
        self.assertNotIn(forged, blob, "the credential must never be stored in the clear")

        # (3) the real credential is consumed exactly once.
        A.handoff(action, secret)
        with self.assertRaises(A.ActionDenied) as ctx:
            A.handoff(action, secret)
        self.assertIn("consumed", str(ctx.exception).lower())
        row = self.action_row(action)
        self.assertEqual(row["handoff_consumed"], 1)
        self.assertEqual(row["state"], "STARTED")

        # (4) the death of the holding process must not release the permit.
        runner = self.tmp / "holder.py"
        runner.write_text(HOLDER_RUNNER_SOURCE, encoding="utf-8")
        self.authorize("DEC:dead", task_id="task-Z", hypothesis_id="H:dead", plan_id="PLAN:d")
        holder = subprocess.Popen(
            [sys.executable, str(runner), str(self.repo), str(self.state_dir),
             str(self.fake_dir), "DEC:dead", str(HERE)],
            stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        line = holder.stdout.readline()
        if not line:
            holder.kill()
            self.fail(f"the holder did not reserve: {holder.stderr.read()[-2000:]}")
        dead_action = json.loads(line)["action"]
        holder.send_signal(signal.SIGKILL)
        holder.wait(timeout=30)
        self.assertEqual(self.action_row(dead_action)["state"], "RESERVED")
        with self.assertRaises(A.ActionDenied):
            self.reserve(decision="DEC:dead2", task_id="task-Z", hypothesis_id="H:dead2",
                         plan_id="PLAN:d")

        # (5) the advance of the clock must not release the permit.
        original = A._now
        A._now = lambda: "2031-01-01T00:00:00+00:00"
        try:
            with self.assertRaises(A.ActionDenied):
                self.reserve(decision="DEC:dead3", task_id="task-Z", hypothesis_id="H:dead3",
                             plan_id="PLAN:d")
        finally:
            A._now = original

    def test_handoff_credential_cannot_be_reused_on_another_action(self):
        """A credential is bound to its action: cross-action reuse is refused."""
        self.install_fake_decide()
        secret = os.urandom(32)
        first = self.reserve(decision="DEC:1", task_id="task-A", hypothesis_id="H:1",
                             plan_id="PLAN:1", secret=secret)
        second = self.reserve(decision="DEC:2", task_id="task-B", hypothesis_id="H:2",
                              plan_id="PLAN:1", secret=os.urandom(32))
        with self.assertRaises(A.ActionDenied):
            A.handoff(second, secret)
        self.assertEqual(self.action_row(second)["handoff_consumed"], 0)
        A.handoff(first, secret)
        self.assertEqual(self.action_row(first)["handoff_consumed"], 1)

    def test_handoff_does_not_rewind_a_running_action(self):
        """A late handoff must not pull a pending action back to STARTED."""
        self.install_fake_decide()
        secret = os.urandom(32)
        action = self.reserve(task_id="task-A", hypothesis_id="H:1", secret=secret)
        A.record(action, "STARTED", {})
        A.record(action, "PENDING_SETTLEMENT", {})
        A.handoff(action, secret)
        self.assertEqual(self.action_row(action)["state"], "PENDING_SETTLEMENT")

    def test_handoff_credential_is_stored_as_a_digest_only(self):
        self.install_fake_decide()
        secret = os.urandom(32)
        action = self.reserve(secret=secret)
        row = self.action_row(action)
        self.assertEqual(len(row["handoff_digest"]), 64)  # sha256 hex
        self.assertNotIn(secret.hex(), str(row))
        blob = (self.state_dir / "actions.sqlite3").read_bytes()
        self.assertNotIn(secret, blob)
        self.assertNotIn(secret.hex().encode(), blob)
        for event in A.events(self.repo):
            self.assertNotIn(secret.hex(), json.dumps(event))

    def test_handoff_over_a_private_pipe_succeeds(self):
        """The credential travels over a private pipe, never through the environment."""
        self.install_fake_decide()
        secret = os.urandom(32)
        action = self.reserve(secret=secret)

        runner = self.tmp / "handoff_runner.py"
        runner.write_text(HANDOFF_RUNNER_SOURCE, encoding="utf-8")
        read_fd, write_fd = os.pipe()
        proc = subprocess.Popen(
            [sys.executable, str(runner), str(self.state_dir), str(self.fake_dir), action,
             str(read_fd), str(HERE)],
            pass_fds=(read_fd,), stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        os.close(read_fd)
        os.write(write_fd, secret)
        os.close(write_fd)
        out, err = proc.communicate(timeout=120)
        self.assertEqual(proc.returncode, 0, err[-2000:])
        payload_out = json.loads([ln for ln in out.splitlines() if ln.strip()][-1])
        self.assertEqual(payload_out["status"], "HANDED_OFF", payload_out)
        self.assertEqual(self.action_row(action)["handoff_consumed"], 1)

    # ------------------------------------------------------------------ review round 1
    def test_reserved_cannot_jump_straight_to_a_pending_state(self):
        """The frozen chain is RESERVED -> STARTED -> PENDING_* -> SETTLED/VOID.

        A pending state may not be reached from RESERVED: the STARTED record (and with
        it the single consumption of the permit) may not be skipped.
        """
        self.install_fake_decide()
        action = self.reserve(decision="DEC:jump", task_id="task-A", hypothesis_id="H:jump")
        for state in ("PENDING_SETTLEMENT", "PENDING_VERIFY"):
            with self.subTest(state=state):
                with self.assertRaises(A.ActionDenied) as ctx:
                    A.record(action, state, {})
                self.assertIn("illegal transition", str(ctx.exception))
        self.assertEqual(self.action_row(action)["state"], "RESERVED")
        trail = A.events(self.repo)
        self.assertEqual([e for e in trail if e["kind"] == "STATE"], [], trail)

    def test_two_concurrent_terminal_records_leave_exactly_one_terminal_state(self):
        """Two writers, two different terminal states: exactly one may win.

        Both writers read the same state (the rendezvous in the runner makes that
        window deterministic), so the loser must be refused -- it may not overwrite
        the winner and leave two contradictory terminal events behind.
        """
        self.install_fake_decide()
        action = self.reserve(decision="DEC:term", task_id="task-A", hypothesis_id="H:term")
        A.record(action, "STARTED", {})
        A.record(action, "PENDING_SETTLEMENT", {})

        rendezvous = self.tmp / "rendezvous"
        rendezvous.mkdir()
        runner = self.tmp / "record_runner.py"
        runner.write_text(RECORD_RUNNER_SOURCE, encoding="utf-8")
        procs = [
            subprocess.Popen(
                [sys.executable, str(runner), str(self.state_dir), action, target,
                 str(rendezvous), tag, str(HERE), str(self.fake_dir)],
                stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
            for tag, target in (("0", "SETTLED"), ("1", "VOID"))
        ]
        outs = [self._read(p) for p in procs]
        statuses = [o["status"] for o in outs]
        self.assertEqual(statuses.count("OK"), 1, outs)
        self.assertEqual(statuses.count("DENIED"), 1, outs)

        trail = A.events(self.repo)
        terminal = [e for e in trail
                    if e["kind"] == "STATE" and e["state"] in ("SETTLED", "VOID")]
        self.assertEqual(len(terminal), 1, trail)
        state = self.action_row(action)["state"]
        self.assertIn(state, ("SETTLED", "VOID"), trail)
        self.assertEqual(terminal[0]["state"], state)
        settlement = self.rows("settlements")[0]
        self.assertEqual(settlement["outcome"], state)
        self.assertIsNotNone(settlement["closed_at"])

    def test_a_handoff_never_rewinds_a_concurrently_advanced_action(self):
        """A handoff that races with a state transition must not rewind the action.

        The handoff reads the action, the concurrent writer moves it to
        PENDING_SETTLEMENT, and only then the credential is consumed: the action must
        stay where the concurrent writer put it.
        """
        self.install_fake_decide()
        secret = os.urandom(32)
        action = self.reserve(decision="DEC:rewind", task_id="task-A",
                              hypothesis_id="H:rewind", secret=secret)

        rendezvous = self.tmp / "rendezvous"
        rendezvous.mkdir()
        runner = self.tmp / "handoff_race.py"
        runner.write_text(HANDOFF_RACE_RUNNER_SOURCE, encoding="utf-8")
        proc = subprocess.Popen(
            [sys.executable, str(runner), str(self.state_dir), action, secret.hex(),
             str(rendezvous), str(HERE)],
            stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)

        marker = rendezvous / "handoff-read"
        deadline = time.time() + 60
        while not marker.exists() and time.time() < deadline:
            time.sleep(0.005)
        self.assertTrue(marker.exists(), "the handoff never read the action row")

        # the concurrent writer moves the action on and commits
        A.record(action, "STARTED", {})
        A.record(action, "PENDING_SETTLEMENT", {})
        (rendezvous / "record-committed").write_text("x", encoding="utf-8")

        out, err = proc.communicate(timeout=120)
        self.assertEqual(proc.returncode, 0, err[-2000:])
        payload = json.loads([ln for ln in out.splitlines() if ln.strip()][-1])
        self.assertIn(payload["status"], ("HANDED_OFF", "DENIED"), payload)

        self.assertEqual(self.action_row(action)["state"], "PENDING_SETTLEMENT",
                         "the handoff rewound the action")
        trail = A.events(self.repo)
        states = [e["state"] for e in trail if e["kind"] == "STATE"]
        self.assertEqual(states[-1], "PENDING_SETTLEMENT", trail)
        if "STARTED" in states:
            self.assertLess(states.index("STARTED"), states.index("PENDING_SETTLEMENT"), trail)

    def test_only_the_reserving_process_may_start_a_permit(self):
        """The database alone never starts a permit.

        A permit without a handoff credential is an IN_PROCESS permit: there is no
        child, the work runs in the process that reserved it, and the database alone
        is not enough to start it.
        """
        self.install_fake_decide()
        action = self.reserve(decision="DEC:inproc", task_id="task-A",
                              hypothesis_id="H:inproc")
        row = self.action_row(action)
        self.assertEqual(row["handoff_mode"], "IN_PROCESS")
        self.assertIsNone(row["handoff_digest"])
        with self.assertRaises(A.ActionDenied) as ctx:
            A.handoff(action, b"anything")
        self.assertIn("no handoff credential", str(ctx.exception))

        other = self._start_in_another_process(action)
        self.assertEqual(other["status"], "DENIED", other)
        self.assertEqual(self.action_row(action)["state"], "RESERVED")

        A.record(action, "STARTED", {})
        self.assertEqual(self.action_row(action)["state"], "STARTED")

        # a permit with a credential is a CREDENTIAL permit -- and it is just as
        # unstartable from a foreign process
        secret = os.urandom(32)
        credentialed = self.reserve(decision="DEC:cred", task_id="task-B",
                                    hypothesis_id="H:cred", secret=secret)
        self.assertEqual(self.action_row(credentialed)["handoff_mode"], "CREDENTIAL")
        other = self._start_in_another_process(credentialed)
        self.assertEqual(other["status"], "DENIED", other)
        self.assertEqual(self.action_row(credentialed)["state"], "RESERVED")

    def test_the_hypothesis_key_strips_at_most_one_ordinal(self):
        """``g3-01``/``g3-02`` are one hypothesis; ``2024``/``2025`` are two."""
        self.assertEqual(A._hypothesis_key("H:wheel:g3-01"), A._hypothesis_key("H:wheel:g3-02"))
        self.assertEqual(A._hypothesis_key("H:wheel:g3-01"), "h:wheel:g3")
        # a year is not an ordinal
        self.assertNotEqual(A._hypothesis_key("H:exp:2024"), A._hypothesis_key("H:exp:2025"))
        self.assertNotEqual(A._hypothesis_key("H:exp-2024"), A._hypothesis_key("H:exp-2025"))
        # at most one trailing segment is removed
        self.assertEqual(A._hypothesis_key("H:a-01-02"), "h:a-01")
        # a one-digit ordinal is an ordinal as well
        self.assertEqual(A._hypothesis_key("H:wheel:g3-1"), A._hypothesis_key("H:wheel:g3-2"))

    def test_a_busy_database_refuses_the_attempt_without_retrying(self):
        """A busy database is refused once -- with a trace -- and never retried."""
        from unittest import mock

        self.install_fake_decide()
        self.authorize("DEC:busy", task_id="task-B", hypothesis_id="H:busy", plan_id="PLAN:b")
        # the schema exists now, so the busy database can only hit the attempt itself
        self.reserve(decision="DEC:warm", task_id="task-W", hypothesis_id="H:warm")

        holder = sqlite3.connect(str(self.state_dir / "actions.sqlite3"),
                                  isolation_level=None, check_same_thread=False)
        holder.execute("PRAGMA busy_timeout = 5000")
        holder.execute("BEGIN IMMEDIATE")  # holds the write lock

        def release():
            time.sleep(0.6)
            try:
                holder.execute("ROLLBACK")
            except sqlite3.OperationalError:
                pass
            holder.close()

        keeper = threading.Thread(target=release)
        keeper.start()
        try:
            with mock.patch.object(A, "BUSY_TIMEOUT_MS", 150):
                with self.assertRaises(A.ActionDenied) as ctx:
                    A.reserve(self.repo, "DEC:busy", {"cmd": "train"})
        finally:
            keeper.join()

        self.assertIn("busy", str(ctx.exception).lower())
        self.assertIn("not retried", str(ctx.exception))

        trail = A.events(self.repo)
        rejected = [e for e in trail if e["kind"] == "REJECTED"]
        self.assertEqual(len(rejected), 1, trail)
        self.assertIn("busy", rejected[0]["detail"]["reason"].lower())
        self.assertEqual([e for e in trail
                          if e["kind"] == "RESERVED" and e["decision_id"] == "DEC:busy"], [],
                         "the busy attempt must not occupy a permit")

    def test_a_malformed_credential_leaves_a_rejected_trace(self):
        """A bad credential is a refused attempt, so it leaves a trace."""
        self.install_fake_decide()
        self.authorize("DEC:bad", task_id="task-B", hypothesis_id="H:bad")
        with self.assertRaises(A.ActionDenied) as ctx:
            A.reserve(self.repo, "DEC:bad", {"cmd": "train"}, handoff_secret="not-hex")
        self.assertIn("hex", str(ctx.exception).lower())
        self.assertEqual(self.rows(), [], "a refused attempt must not create a permit")
        trail = A.events(self.repo)
        rejected = [e for e in trail if e["kind"] == "REJECTED"]
        self.assertEqual(len(rejected), 1, trail)
        self.assertIn("hex", rejected[0]["detail"]["reason"].lower())

    def test_the_occupancy_rules_are_enforced_by_unique_indexes_too(self):
        """The second layer: the unique indexes refuse what the checks refuse.

        The rows are inserted directly, bypassing the store's checks, so only the
        indexes can refuse them.
        """
        self.install_fake_decide()
        action = self.reserve(decision="DEC:1", task_id="task-A", hypothesis_id="H:1",
                              plan_id="PLAN:1")
        # every clone differs from the original in *exactly* the column its index is
        # about, so only that one index can refuse it
        with self.subTest("the decision id"):
            with self.assertRaises(sqlite3.IntegrityError):
                self._clone_row(action, action_id="ACT-clone-1", decision_id="DEC:1",
                                task_id="task-Z", plan_id="PLAN:z", hypothesis_key="h:z")
        with self.subTest("the task debt"):
            with self.assertRaises(sqlite3.IntegrityError):
                self._clone_row(action, action_id="ACT-clone-2", decision_id="DEC:2",
                                plan_id="PLAN:z", hypothesis_key="h:z")
        with self.subTest("the hypothesis in flight"):
            with self.assertRaises(sqlite3.IntegrityError):
                self._clone_row(action, action_id="ACT-clone-3", decision_id="DEC:3",
                                task_id="task-B")

        pilot = self.reserve(decision="DEC:p", task_id="task-C", hypothesis_id="H:pilot-01",
                             plan_id="PLAN:2", kind="PILOT", budget_minutes=10.0)
        with self.subTest("the pilot quota"):
            with self.assertRaises(sqlite3.IntegrityError):
                self._clone_row(pilot, action_id="ACT-clone-4", decision_id="DEC:p2",
                                task_id="task-D", hypothesis_key=A._hypothesis_key("H:pilot-02"))


# --------------------------------------------------------------------------- real decide
TASK = "TASK:duckbench:sprint:v1"
OBS = "OBS:sprint:clean"
EXC = "EXC:sprint:eval-noise"
CLEAN_DOC = b"# clean measurement\n\nthe observation this record points at\n"


def _ent(eid, etype, label, recorded, data, refs=None):
    return {
        "id": eid,
        "type": etype,
        "schema_version": "0.2.0",
        "label": label,
        "recorded_at": recorded,
        "created_by": "test",
        "origin": "NATIVE",
        "source_refs": refs if refs is not None else [],
        "data": data,
    }


def real_proposal(**over):
    """A proposal the *real* freezer accepts (the 12 decision fields + the invocation)."""
    base = {
        "task_id": TASK,
        "purpose": "TRAIN",
        "decision": "RUN",
        "evidence_refs": [OBS],
        "invocation": {"mechanism": "m1", "control": "c1", "seed": 202,
                       "plan_id": "PLAN:sprint:1", "hypothesis_id": "H:wheel:g3-01"},
        "statement": "run the m1 mechanism on the sprint task",
        "hypothesis": "the m1 mechanism still helps after the noise floor",
        "expected_observation": "the p90 improves by more than the noise floor",
        "round_plan": {"baseline_ref": OBS, "baseline": 1.23, "metric": "p90_s",
                       "direction": "lower", "min_gain": 0.01, "confirm_seeds": [5, 6],
                       "change": {"m1": ["off", "on"]}},
        "disconfirming_condition": "the p90 does not move beyond the noise floor",
        "alternatives": ["hold the current recipe and spend no budget"],
        "stop_condition": "stop after 30 minutes or at the first clean evaluation",
        "budget": {"minutes": 30, "plan_budget_minutes": 100},
        "risk_checks": ["the noise floor is re-measured before the comparison"],
        "owner": "agent-1",
        "control": "c1",
        "scope": "SCP:sprint:v1",
        "evidence_dispositions": [
            {"id": OBS,
             "impact": "sets the mechanism choice: the measurement is the baseline",
             "disposition": "ACCEPTED"},
            {"id": EXC,
             "impact": "the noise floor is re-measured first",
             "disposition": "CONDITIONAL"},
        ],
        "strongest_counter": EXC,
    }
    base.update(over)
    return base


def contract_authorization(decide, root: Path, decision_id: str) -> dict:
    """The ``authorization`` block of the frozen ruling, derived from the frozen record.

    This is the provenance the ruling prescribes: the binding comes from the frozen
    Decision record, never from the caller's invocation.
    """
    snap = decide.snapshot(Path(root))
    entity = (snap.get("entities") or {}).get(decision_id)
    if not isinstance(entity, dict):
        raise AssertionError(f"the frozen decision {decision_id} is not in the graph")
    data = entity.get("data") or {}

    def need(container, key, where):
        if not isinstance(container, dict) or key not in container:
            raise AssertionError(f"the frozen record lacks {where}[{key!r}]")
        return container[key]

    decision = data.get("decision")
    if decision == "PILOT":
        pilot = data.get("pilot") or {}
        hypothesis_id = need(pilot, "canonical_hypothesis_id", "pilot")
        plan_id = need(pilot, "plan_id", "pilot")
        budget_minutes = need(pilot, "allocated_budget_minutes", "pilot")
        plan_budget_minutes = need(pilot, "plan_budget_minutes", "pilot")
    else:
        invocation = data.get("invocation") or {}
        hypothesis_id = need(invocation, "hypothesis_id", "invocation")
        plan_id = need(invocation, "plan_id", "invocation")
        budget = data.get("budget") or {}
        budget_minutes = need(budget, "minutes", "budget")
        plan_budget_minutes = need(budget, "plan_budget_minutes", "budget")
    return {
        "decision_id": decision_id,
        "decision": decision,
        "purpose": data.get("purpose"),
        "task_id": data.get("task_id"),
        "hypothesis_id": hypothesis_id,
        "plan_id": plan_id,
        "budget_minutes": float(budget_minutes),
        "plan_budget_minutes": float(plan_budget_minutes),
    }


class RealDecideTest(unittest.TestCase):
    """The store against the *real* ``scripts/kb/decide.py`` (no fake in the loop)."""

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="action-store-real-"))
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)

        self.state_dir = self.tmp / "state" / "graph-decisions"
        self.state_dir.mkdir(parents=True)

        # an isolated fixture root: a hermetic graph the real freezer can freeze into
        self.root = self.tmp / "repo"
        (self.root / "kb" / "data").mkdir(parents=True)
        (self.root / "kb" / "decision-policy").mkdir(parents=True)
        (self.root / "kb" / "docs").mkdir(parents=True)
        (self.root / "sop-package" / "rules").mkdir(parents=True)
        (self.root / "kb" / "docs" / "clean.md").write_bytes(CLEAN_DOC)
        (self.root / "sop-package" / "manifest.yaml").write_text(
            "methodology:\n  id: constrained-agent-engineering\n", encoding="utf-8")
        for rule in ("R-graph-decisions.yaml", "R8P-screening-pilot.yaml"):
            shutil.copyfile(REPO / "sop-package" / "rules" / rule,
                            self.root / "sop-package" / "rules" / rule)
        (self.root / "kb" / "decision-policy" / "reviews.jsonl").write_text("", encoding="utf-8")
        (self.root / "kb" / "decision-policy" / "time-corrections.json").write_text(
            json.dumps({"convention": "test", "entries": []}), encoding="utf-8")

        # the real decision module, imported from the trusted sibling directory
        spec = importlib.util.spec_from_file_location("decide", str(KB_DIR / "decide.py"))
        self.decide = importlib.util.module_from_spec(spec)
        sys.modules["decide"] = self.decide
        spec.loader.exec_module(self.decide)
        self.addCleanup(self._restore_decide)

        clean_sha = self.decide.sha256_bytes(CLEAN_DOC)
        self._write("domain", [
            _ent(TASK, "Task", "sprint v1", "2026-12-01T00:00:00Z",
                 {"challenge_key": "sprint", "task_version": "v1",
                  "objective": "measure the sprint mechanism", "task_mode": "TRAIN"}),
            _ent("SCP:sprint:v1", "Scope", "sprint scope", "2026-12-01T00:00:00Z",
                 {"task_ref": TASK, "conditions": {"world": "sprint"}}),
        ])
        for name in ("assets", "experiments", "evaluations", "learning"):
            self._write(name, [])
        self._write("knowledge", [
            _ent(OBS, "Observation", "clean measurement", "2026-12-01T00:00:00Z",
                 {"task_ref": TASK, "observed_at": "2026-12-01T00:00:00Z", "value": 1.23,
                  "statement": "the p90 of the reference run",
                  "source_refs": [{"kind": "REPOSITORY_FILE", "path": "kb/docs/clean.md",
                                   "sha256": clean_sha, "verification": "VERIFIED"}]},
                 [{"kind": "REPOSITORY_FILE", "path": "kb/docs/clean.md",
                   "sha256": clean_sha, "verification": "VERIFIED"}]),
            _ent(EXC, "Exclusion", "eval noise", "2026-12-01T00:00:00Z",
                 {"task_ref": TASK, "route": "m1", "reason_ref": OBS,
                  "reopen_condition": "a noise floor below 0.01 s is measured",
                  "statement": "the evaluation noise hides the effect"}),
        ])
        self._write("relations", [])

        # the authorization domain: the owner-provisioned state of this isolated project
        identity = {
            "schema": 1,
            "project": A.project_key(self.root),
            "host": socket.gethostname(),
            "principal": pwd.getpwuid(os.getuid()).pw_name,
        }
        (self.state_dir / "identity.json").write_text(json.dumps(identity, indent=2),
                                                       encoding="utf-8")
        # The owner-side plan registry: the ceiling comes from here (never from the
        # request), and both RUN and PILOT take it from the same place.
        (self.state_dir / "plan-budgets.json").write_text(
            json.dumps({"plans": {"PLAN:sprint:1": {"budget_minutes": 100.0}}}),
            encoding="utf-8")
        self._patch = self._patch_dir(self.state_dir)
        self._patch.start()
        self.addCleanup(self._patch.stop)

    # ------------------------------------------------------------------ helpers
    def _write(self, name, rows):
        path = self.root / "kb" / "data" / f"{name}.jsonl"
        path.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows),
                        encoding="utf-8")

    @staticmethod
    def _patch_dir(state_dir):
        from unittest import mock

        class _Both:
            """Patch the store's domain resolver AND the owner-side trust root.

            The real freezer now takes every plan ceiling from the owner state
            (``approval.state_dir``), so the isolated fixture must own that
            directory too -- otherwise the freeze would read the operator's real
            state, or fail because it was never provisioned.
            """

            def __init__(self):
                self._store = mock.patch.object(A, "authorization_dir", lambda: state_dir)
                self._owner = mock.patch.object(approval, "state_dir", lambda: state_dir)

            def start(self):
                self._store.start()
                self._owner.start()
                return self

            def stop(self):
                self._owner.stop()
                self._store.stop()

        return _Both()

    @staticmethod
    def _restore_decide():
        sys.modules.pop("decide", None)

    def db(self):
        conn = sqlite3.connect(str(self.state_dir / "actions.sqlite3"))
        conn.row_factory = sqlite3.Row
        return conn

    def _store_verify(self):
        """The real verify, plus the ``authorization`` block of the frozen ruling.

        When the decision layer already ships the block, it is used unchanged (and the
        test then asserts it equals the block derived from the frozen record).  Until
        Task 3 lands it, the block is supplied here in exactly the shape the ruling
        fixes, so the store still consumes the *real* permission answer -- and the
        fallback announces itself loudly, because it is a temporary scaffold and not a
        substitute for the contract.
        """
        real_verify = self.decide.verify

        def verify(root, decision_id, invocation):
            result = real_verify(root, decision_id, invocation)
            if "authorization" in result:
                return result
            print(TASK3_BANNER, file=sys.stderr, flush=True)
            result = dict(result)
            result["authorization"] = contract_authorization(self.decide, root, decision_id)
            return result

        return real_verify, verify

    # ------------------------------------------------------------------ the test
    def test_real_decide(self):
        """Freeze a real Decision with the real freezer, then occupy it with the store."""
        proposal = real_proposal()
        decision_id = self.decide.freeze(self.root, proposal)
        self.assertTrue(decision_id.startswith("DEC:graph:"), decision_id)

        # the real permission answer
        answer = self.decide.verify(self.root, decision_id, proposal["invocation"])
        self.assertTrue(answer["authorized"])
        self.assertEqual(answer["decision_id"], decision_id)
        self.assertEqual(answer["decision"], "RUN")
        self.assertEqual(answer["purpose"], "TRAIN")
        self.assertEqual(answer["task_id"], TASK)
        self.assertEqual(answer["budget"]["minutes"], 30)

        # the binding the ruling prescribes, derived from the frozen record
        expected = contract_authorization(self.decide, self.root, decision_id)
        self.assertEqual(expected["decision_id"], decision_id)
        self.assertEqual(expected["decision"], "RUN")
        self.assertEqual(expected["purpose"], "TRAIN")
        self.assertEqual(expected["task_id"], TASK)
        self.assertEqual(expected["hypothesis_id"], "H:wheel:g3-01")
        self.assertEqual(expected["plan_id"], "PLAN:sprint:1")
        self.assertEqual(expected["budget_minutes"], 30.0)
        self.assertEqual(expected["plan_budget_minutes"], 100.0)

        if "authorization" in answer:
            # the decision layer already ships the block: it must be exactly this one
            self.assertEqual(answer["authorization"], expected)
            print(TASK3_LANDED_BANNER, file=sys.stderr, flush=True)
        else:
            # the fallback is in use -- it must announce itself (see TASK3_BANNER)
            self.assertFalse(TASK3_AUTHORIZATION_LANDED,
                             "the block is missing but the flag says Task 3 has landed")

        # the store consumes the real permission answer
        real_verify, verify = self._store_verify()
        self.decide.verify = verify
        try:
            action = A.reserve(self.root, decision_id, proposal["invocation"])
        finally:
            self.decide.verify = real_verify

        self.assertTrue(action.startswith("ACT-"))
        with self.db() as conn:
            row = conn.execute("SELECT * FROM actions WHERE action_id = ?", (action,)).fetchone()
        row = dict(row)
        self.assertEqual(row["decision_id"], decision_id)
        self.assertEqual(row["decision"], "RUN")
        self.assertEqual(row["usage"], "TRAIN")
        self.assertEqual(row["task_id"], TASK)
        self.assertEqual(row["hypothesis_id"], "H:wheel:g3-01")
        self.assertEqual(row["plan_id"], "PLAN:sprint:1")
        self.assertEqual(row["budget_minutes"], 30.0)
        self.assertEqual(row["plan_budget_minutes"], 100.0)
        self.assertEqual(row["state"], "RESERVED")

        # the real decision may not be occupied twice
        self.decide.verify = verify
        try:
            with self.assertRaises(A.ActionDenied):
                A.reserve(self.root, decision_id, proposal["invocation"])
        finally:
            self.decide.verify = real_verify


if __name__ == "__main__":
    unittest.main(verbosity=2)
