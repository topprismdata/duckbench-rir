#!/usr/bin/env python3
"""The tests of the training gate (``scripts/rl/train_gate.py``) and of its wiring in
``duck-rl/train.py``.

Task 5 of ``docs/plans/2026-12-12-graph-decisions.md`` (design §38, §43, §45).

The doubles
-----------
This suite ships its **own** doubles for the two modules it consumes -- a file-backed
permit store and a frozen-decision reader, both implementing the frozen interfaces of
``shared-interfaces.md`` (``reserve`` / ``handoff`` / ``record`` / ``events`` and
``verify``).  It therefore does not depend on whether ``scripts/rl/action_store.py`` and
``scripts/kb/decide.py`` have finished their own rounds; the integration cases that need
the real ones are listed in the task report.

The offline probe
-----------------
No test trains and no test touches the network.  Every integration case runs in an
**isolated copy** of the kit (a temp directory) whose ``train.py`` is patched:

* the heavy imports (numpy / torch / lab.learn) become inert stand-ins;
* the Challenge info (a TS subprocess) becomes a fixture;
* the learner and the site announcement (``duck_rl.bridge.post_done``) become probes that
  append ``LEARN`` / ``SITE`` to a log, and the network is blocked (a probe records any
  attempt).

A positive case reaches the learning boundary **exactly once**; every negative case
reaches it **zero** times, moves no run directory, announces nothing and writes no
budget record.  The mutation cases then delete one check at a time in the copy and show
that the corresponding negative case stops refusing -- so each negative is load-bearing,
not decorative.

Run:  python3.12 scripts/rl/test_train_gate.py
"""
from __future__ import annotations

import base64
import importlib.util
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
KIT = REPO / "duck-rl"
sys.path.insert(0, str(HERE))

import train_gate  # noqa: E402

# --------------------------------------------------------------------------- the doubles
FAKE_STORE_SOURCE = r'''
"""A stand-in for scripts/rl/action_store.py (test fixture only).

Implements the frozen interface -- reserve / handoff / record / events -- with the rules
the gate depends on: one permit per decision, a single-use handoff credential kept only
as a digest, and forward-only state transitions.
"""
import hashlib
import hmac
import json
import os
import uuid
from pathlib import Path

def _state_path():
    return Path(os.environ["FAKE_STORE_STATE"])


def _events_path():
    return Path(os.environ["FAKE_EVENTS"])

EDGES = {
    "RESERVED": {"STARTED", "PENDING_SETTLEMENT", "PENDING_VERIFY", "VOID"},
    "STARTED": {"PENDING_SETTLEMENT", "PENDING_VERIFY", "VOID"},
    "PENDING_SETTLEMENT": {"SETTLED", "VOID"},
    "PENDING_VERIFY": {"SETTLED", "VOID"},
    "SETTLED": set(),
    "VOID": set(),
}


class ActionDenied(RuntimeError):
    pass


def _state():
    path = _state_path()
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else {"actions": {}}


def _save(state):
    _state_path().write_text(json.dumps(state, indent=1, sort_keys=True), encoding="utf-8")


def _note(kind, **fields):
    with _events_path().open("a", encoding="utf-8") as handle:
        handle.write(json.dumps({"kind": kind, **fields}, sort_keys=True) + "\n")


def reserve(root, decision_id, invocation, *, handoff_secret=None):
    import decide as _decide  # the same frozen reader the gate uses

    state = _state()
    try:
        answer = _decide.verify(root, decision_id, invocation)
    except Exception as exc:
        _note("REJECTED", decision_id=decision_id, reason=str(exc))
        raise ActionDenied("verification denied: " + str(exc)) from exc
    task = (answer.get("authorization") or {}).get("task_id")
    for action, row in state["actions"].items():
        if row["decision_id"] == decision_id:
            _note("REJECTED", decision_id=decision_id, reason="the decision is occupied already")
            raise ActionDenied("decision " + decision_id + " is occupied already")
        if task is not None and row.get("task_id") == task and row["state"] not in ("SETTLED", "VOID"):
            _note("REJECTED", decision_id=decision_id, reason="the task still owes a settlement")
            raise ActionDenied("the task still owes a settlement")
    action = "ACT-" + uuid.uuid4().hex
    digest = hashlib.sha256(bytes(handoff_secret)).hexdigest() if handoff_secret is not None else None
    state["actions"][action] = {
        "decision_id": decision_id,
        "task_id": task,
        "state": "RESERVED",
        "handoff_digest": digest,
        "handoff_consumed": False,
        "history": ["RESERVED"],
        "invocation": invocation,
    }
    _save(state)
    _note("RESERVED", action=action, decision_id=decision_id)
    return action


def handoff(action, proof, *, root=None):
    state = _state()
    row = state["actions"].get(action)
    if row is None:
        raise ActionDenied("unknown action " + action)
    if row["handoff_consumed"]:
        raise ActionDenied("the credential of " + action + " was consumed already")
    if not row["handoff_digest"]:
        raise ActionDenied(action + " has no handoff credential bound")
    if not hmac.compare_digest(hashlib.sha256(bytes(proof)).hexdigest(), row["handoff_digest"]):
        _note("HANDOFF_REJECTED", action=action)
        raise ActionDenied("the credential does not match")
    row["handoff_consumed"] = True
    row["state"] = "STARTED"
    row["history"].append("STARTED")
    _save(state)
    _note("HANDOFF", action=action)


def record(action, state, details, *, root=None):
    state_doc = _state()
    row = state_doc["actions"].get(action)
    if row is None:
        raise ActionDenied("unknown action " + action)
    if state not in EDGES:
        raise ActionDenied("unknown state " + state)
    if state == row["state"]:
        return
    if state not in EDGES[row["state"]]:
        raise ActionDenied("illegal transition " + row["state"] + " -> " + state)
    row["state"] = state
    row["history"].append(state)
    _save(state_doc)
    _note("STATE", action=action, state=state, details=details)


def record_training_exit(action, details, *, root=None):
    reserved = _state()["actions"][action]["state"] == "RESERVED"
    record(action, "VOID" if reserved else "PENDING_SETTLEMENT", details, root=root)


def events(root=None):
    out = []
    path = _events_path()
    if path.exists():
        for line in path.read_text(encoding="utf-8").splitlines():
            if line.strip():
                out.append(json.loads(line))
    return out
'''

FAKE_DECIDE_SOURCE = r'''
"""A stand-in for scripts/kb/decide.py (test fixture only).

The frozen interface: verify(root, decision_id, invocation) -> dict, raising
DecisionDenied(reason, detail) when the decision does not authorize the invocation.  The
frozen decisions live in a JSON file (FAKE_DECIDE_FROZEN): decision id -> {"invocation",
"authorization"}; the events go to the shared event log (FAKE_EVENTS).
"""
import json
import os
from pathlib import Path

def _frozen_path():
    return Path(os.environ["FAKE_DECIDE_FROZEN"])


def _events_path():
    return Path(os.environ["FAKE_EVENTS"])


class DecisionDenied(Exception):
    def __init__(self, reason, detail=""):
        super().__init__(reason + ": " + detail)
        self.reason = reason
        self.detail = detail


def _note(kind, **fields):
    with _events_path().open("a", encoding="utf-8") as handle:
        handle.write(json.dumps({"kind": kind, **fields}, sort_keys=True) + "\n")


def verify(root, decision_id, invocation):
    path = _frozen_path()
    frozen = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
    _note("VERIFY", decision_id=decision_id)
    if decision_id not in frozen:
        raise DecisionDenied("unknown_decision", "no decision " + decision_id)
    row = frozen[decision_id]
    if json.dumps(row["invocation"], sort_keys=True) != json.dumps(invocation, sort_keys=True):
        raise DecisionDenied("invocation_mismatch", "the invocation is not the frozen one")
    authorization = dict(row["authorization"])
    authorization["decision_id"] = decision_id
    return {"decision_id": decision_id, "authorized": True, "authorization": authorization}
'''


# --------------------------------------------------------------------------- fixtures
CONFIG_TEMPLATE = '''
CHALLENGE = "gate-test"
PROGRAM = {program!r}
TRAINED_NODE = "walk"
'''

#: The heavy import block of duck-rl/train.py (the probe replaces it in the copy).
HEAVY_IMPORTS = '''import functools  # noqa: E402
import numpy as np  # noqa: E402
import torch  # noqa: E402

import lab.learn as L  # noqa: E402
from lab.spec import Move  # noqa: E402
from duck_rl.controller import COMMAND_SLOTS, command_vector  # noqa: E402
from duck_rl.env import ChallengePool, make_env, make_unpack  # noqa: E402
from duck_rl.duel_env import END_REASONS as DUEL_END_REASONS  # noqa: E402  (a duel Challenge's episode ends)'''

PROBE_BLOCK = '''# --- the offline probe, part 2: the heavy imports become inert stand-ins ---
import functools  # noqa: E402

np = _Any("np")
torch = _Any("torch")
L = _Any("L")
L.UPD_KEYS = ()
L.LR_ANNEAL_MODES = (None, "linear", "cos3")
L.PoolVecEnv = type("PoolVecEnv", (object,), {})
L.FastPool = type("FastPool", (object,), {})
L.unpack = lambda *a, **k: None
Move = type("Move", (object,), {})
COMMAND_SLOTS = (0,)
command_vector = lambda *a, **k: [0] * 13
ChallengePool = type("ChallengePool", (object,), {})
make_env = lambda *a, **k: None
make_unpack = lambda *a, **k: None
DUEL_END_REASONS = ()

# the site announcement is a probe: it must never fire
import duck_rl.bridge as _bridge
_bridge.post_done = lambda *a, **k: _probe("SITE")

# the Challenge info would come from the TS side (a subprocess and the network): a fixture
import duck_rl as _duck_rl
_duck_rl.load_info = lambda challenge: {"id": challenge, "challenge": {"id": challenge, "version": 1}}
'''

#: Inserted before ``import duck_rl``: numpy and torch are stand-ins, so the kit imports
#: without them, and the network is blocked before anything can use it.
PROBE_PRELOAD = '''# --- the offline probe, part 1: the stand-ins must exist before the kit imports numpy ---
import socket as _socket
import sys as _sys

_PROBE_LOG = os.environ["PROBE_LOG"]


def _probe(event):
    with open(_PROBE_LOG, "a", encoding="utf-8") as _h:
        _h.write(event + "\\n")
        _h.flush()


class _Any:
    def __init__(self, name="stub"):
        self._name = name

    def __getattr__(self, item):
        return _Any(self._name + "." + item)

    def __call__(self, *a, **k):
        return _Any(self._name + "()")

    def __iter__(self):
        return iter(())


_sys.modules.setdefault("numpy", _Any("numpy"))
_sys.modules.setdefault("torch", _Any("torch"))


def _no_network(*a, **k):
    _probe("NETWORK")
    raise OSError("the network is blocked in the offline probe")


_socket.socket.connect = _no_network
_socket.create_connection = _no_network


import duck_rl  # noqa: E402  (paths, lab home)'''

#: The anchor the preload is inserted in front of.
PRELOAD_ANCHOR = "import duck_rl  # noqa: E402  (paths, lab home)"

#: The gate call in duck-rl/train.py's __main__ (the block the mutation replaces).
GATE_BLOCK = '''        try:
            ACTION = train_gate.preflight(sys.argv[1:], handoff_secret=HANDOFF_SECRET)
        except train_gate.GateDenied as exc:
            print(f"[duck-rl] refused: {exc}", file=sys.stderr, flush=True)
            sys.exit(3)
'''

MUTATED_GATE_BLOCK = '''        try:
            ACTION = train_gate.preflight(sys.argv[1:], handoff_secret=HANDOFF_SECRET)
        except train_gate.GateDenied as exc:
            print(f"[duck-rl] refused: {exc}", file=sys.stderr, flush=True)
            # MUTATION: the refusal and the effective check no longer stop the run
            import action_store as _A
            import decide as _D

            _D.verify = lambda root, decision_id, invocation: {"authorization": {"task_id": "T-MUTATED"}}
            ACTION = _A.reserve(train_gate.ROOT, "DEC-MUTATED", {"command": "train"})
            train_gate.runtime_facts = lambda action, **observed: dict(observed)
            train_gate.check_effective = lambda action, effective: None
'''

EFFECTIVE_BLOCK = '''        train_gate.check_effective(ACTION, effective)
        train_gate.record_state(ACTION, "STARTED", {"label": a.label, "challenge": challenge})
'''

PROBED_EFFECTIVE_BLOCK = '''        train_gate.check_effective(ACTION, effective)
        if os.environ.get("PROBE_STOP_AFTER_START"):
            train_gate.record_state(ACTION, "STARTED", {"label": a.label, "challenge": challenge})
            raise KeyboardInterrupt
        LEARNED = True  # the offline probe stands in for the learner from here on
        train_gate.record_state(ACTION, "STARTED", {"label": a.label, "challenge": challenge})
        _probe("LEARN")
        raise SystemExit(0)
'''

MUTATED_EFFECTIVE_BLOCK = '''        LEARNED = True  # MUTATION: the effective check is gone
        train_gate.record_state(ACTION, "STARTED", {"label": a.label, "challenge": challenge})
        _probe("LEARN")
        raise SystemExit(0)
'''


def _write_doubles(directory: Path) -> None:
    directory.mkdir(parents=True, exist_ok=True)
    (directory / "action_store.py").write_text(FAKE_STORE_SOURCE, encoding="utf-8")
    (directory / "decide.py").write_text(FAKE_DECIDE_SOURCE, encoding="utf-8")


def _load_module(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


def _read_events(path: Path) -> list[dict]:
    if not path.exists():
        return []
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def _read_probe(path: Path) -> list[str]:
    if not path.exists():
        return []
    return [line for line in path.read_text(encoding="utf-8").splitlines() if line]


# --------------------------------------------------------------------------- the unit tests
class GateUnitTest(unittest.TestCase):
    """The gate itself, with the doubles: what it refuses, what it binds, what it settles."""

    @classmethod
    def setUpClass(cls) -> None:
        cls.tmp = Path(tempfile.mkdtemp(prefix="gate-unit-"))
        doubles = cls.tmp / "doubles"
        _write_doubles(doubles)
        cls.store = _load_module("action_store", doubles / "action_store.py")
        cls.decide = _load_module("decide", doubles / "decide.py")
        cls.config = cls.tmp / "config.py"
        cls.program = cls.tmp / "program.json"
        cls.program.write_text('{"nodes": {}}', encoding="utf-8")
        cls.config.write_text(CONFIG_TEMPLATE.format(program=str(cls.program)), encoding="utf-8")

    @classmethod
    def tearDownClass(cls) -> None:
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def setUp(self) -> None:
        self.case = Path(tempfile.mkdtemp(prefix="case-", dir=self.tmp))
        os.environ["FAKE_STORE_STATE"] = str(self.case / "store.json")
        os.environ["FAKE_EVENTS"] = str(self.case / "events.jsonl")
        os.environ["FAKE_DECIDE_FROZEN"] = str(self.case / "frozen.json")
        train_gate._BOUND.clear()

    def tearDown(self) -> None:
        shutil.rmtree(self.case, ignore_errors=True)

    # ---------------------------------------------------------------- helpers
    def argv(self, *extra: str, init: Path | None = None, label: str = "gate-test-1") -> list[str]:
        argv = ["--config", str(self.config), "--label", label, "--seed", "7", "--learner", "cpu",
                "--minutes", "20", "--plan-id", "P-1", "--hypothesis-id", "H-1"]
        if init is not None:
            argv += ["--init", str(init)]
        return argv + list(extra)

    def freeze(self, argv: list[str], decision_id: str = "DEC-1", purpose: str = "TRAIN",
               decision: str = "RUN", budget: float = 30.0) -> None:
        facts = train_gate.effective_facts([a for a in argv if not a.startswith("--decision-id")])
        frozen = json.loads(Path(os.environ["FAKE_DECIDE_FROZEN"]).read_text()) \
            if Path(os.environ["FAKE_DECIDE_FROZEN"]).exists() else {}
        frozen[decision_id] = {
            "invocation": train_gate.build_invocation(facts),
            "authorization": {"decision": decision, "purpose": purpose, "task_id": "T-1",
                              "hypothesis_id": "H-1", "plan_id": "P-1", "budget_minutes": budget,
                              "plan_budget_minutes": 120.0},
        }
        Path(os.environ["FAKE_DECIDE_FROZEN"]).write_text(json.dumps(frozen, indent=1))

    def actions(self) -> dict:
        path = Path(os.environ["FAKE_STORE_STATE"])
        return json.loads(path.read_text())["actions"] if path.exists() else {}

    def events(self, kind: str | None = None) -> list[dict]:
        rows = _read_events(Path(os.environ["FAKE_EVENTS"]))
        return [r for r in rows if kind is None or r["kind"] == kind]

    def bound(self, action: str) -> dict:
        return dict(train_gate._BOUND[action]["facts"])

    # ---------------------------------------------------------------- the decision flag
    def test_a_training_without_a_decision_is_refused(self) -> None:
        with self.assertRaises(train_gate.GateDenied) as caught:
            train_gate.preflight(self.argv())
        self.assertIn("--decision-id", str(caught.exception))
        self.assertEqual(self.actions(), {})
        self.assertEqual(self.events("RESERVED"), [])

    def test_the_abbreviated_decision_flag_is_refused(self) -> None:
        self.freeze(self.argv())
        with self.assertRaises(train_gate.GateDenied) as caught:
            train_gate.preflight(self.argv("--decision", "DEC-1"))
        self.assertIn("--decision-id", str(caught.exception))
        self.assertEqual(self.actions(), {})

    def test_an_unknown_option_is_refused(self) -> None:
        self.freeze(self.argv())
        with self.assertRaises(train_gate.GateDenied):
            train_gate.preflight(self.argv("--decision-id", "DEC-1", "--inject-evil", "1"))
        self.assertEqual(self.actions(), {})

    # ---------------------------------------------------------------- the decision
    def test_an_unfrozen_decision_is_refused(self) -> None:
        with self.assertRaises(train_gate.GateDenied) as caught:
            train_gate.preflight(self.argv("--decision-id", "DEC-NOPE"))
        self.assertIn("does not authorize", str(caught.exception))
        self.assertEqual(self.actions(), {})

    def test_a_submission_decision_never_trains(self) -> None:
        self.freeze(self.argv(), purpose="SUBMIT")
        with self.assertRaises(train_gate.GateDenied) as caught:
            train_gate.preflight(self.argv("--decision-id", "DEC-1"))
        self.assertIn("SUBMIT", str(caught.exception))
        self.assertEqual(self.actions(), {})

    def test_a_positive_preflight_occupies_one_permit(self) -> None:
        self.freeze(self.argv())
        action = train_gate.preflight(self.argv("--decision-id", "DEC-1"))
        actions = self.actions()
        self.assertEqual(list(actions), [action])
        self.assertEqual(actions[action]["state"], "RESERVED")
        self.assertEqual(len(self.events("RESERVED")), 1)

    # ---------------------------------------------------------------- the bound facts
    def _init_fixture(self) -> Path:
        run = self.case / "run"
        run.mkdir()
        init = run / "ckpt-1000.pt"
        init.write_bytes(b"checkpoint-bytes")
        (run / "opt-1000.pt").write_bytes(b"optimizer-bytes")
        return init

    def test_a_substituted_init_checkpoint_is_refused(self) -> None:
        init = self._init_fixture()
        self.freeze(self.argv(init=init))
        init.write_bytes(b"another-checkpoint")  # the bytes changed, the name did not
        with self.assertRaises(train_gate.GateDenied) as caught:
            train_gate.preflight(self.argv("--decision-id", "DEC-1", init=init))
        self.assertIn("does not authorize", str(caught.exception))
        self.assertEqual(self.actions(), {})

    def test_a_substituted_optimizer_sidecar_is_refused(self) -> None:
        init = self._init_fixture()
        self.freeze(self.argv(init=init))
        (init.parent / "opt-1000.pt").write_bytes(b"another-optimizer")
        with self.assertRaises(train_gate.GateDenied):
            train_gate.preflight(self.argv("--decision-id", "DEC-1", init=init))
        self.assertEqual(self.actions(), {})

    def test_the_identity_is_the_content_not_the_name(self) -> None:
        init = self._init_fixture()
        self.freeze(self.argv(init=init))
        moved = self.case / "moved"
        shutil.copytree(init.parent, moved)  # the same bytes at another path (the run dir moved aside)
        action = train_gate.preflight(self.argv("--decision-id", "DEC-1", init=moved / "ckpt-1000.pt"))
        self.assertIn(action, self.actions())
        self.assertEqual(self.actions()[action]["state"], "RESERVED")

    # ---------------------------------------------------------------- the effective check
    def _observed(self, action: str, **over) -> dict:
        facts = self.bound(action)
        out = {k: v for k, v in facts.items() if k not in train_gate.CONSTANT_KEYS}
        out.update(over)
        return out

    def test_every_fact_is_checked(self) -> None:
        self.freeze(self.argv())
        action = train_gate.preflight(self.argv("--decision-id", "DEC-1"))
        train_gate.check_effective(action, train_gate.runtime_facts(action, **self._observed(action)))  # the same run passes
        mutations = {
            "config_sha256": "0" * 64,
            "config_effective_sha256": "1" * 64,
            "program_sha256": "2" * 64,
            "challenge": "another-challenge",
            "eval_challenge": "another-eval-challenge",
            "overrides": {"DESIRED_KL": 0.5},
            "init_kind": "resume",
            "init_sha256": "3" * 64,
            "init_opt_sha256": "4" * 64,
            "warm_ref": "another-move",
            "warm_sha256": "5" * 64,
            "seed": 8,
            "ts_select": "last",
            "ts_seeds": "900-915",
            "learner": "mlx",
            "minutes": 10_000.0,
            "prior_best_sha256": "6" * 64,
        }
        for key, value in mutations.items():
            with self.subTest(fact=key):
                with self.assertRaises(train_gate.GateDenied):
                    train_gate.check_effective(action, train_gate.runtime_facts(action, **self._observed(action, **{key: value})))

    def test_a_shorter_run_is_allowed_a_longer_one_is_not(self) -> None:
        argv = ["--config", str(self.config), "--label", "gate-test-1", "--seed", "7", "--learner", "cpu",
                "--minutes", "20", "--plan-id", "P-1", "--hypothesis-id", "H-1"]
        self.freeze(argv)
        action = train_gate.preflight(argv + ["--decision-id", "DEC-1"])
        train_gate.check_effective(action, train_gate.runtime_facts(action, **self._observed(action, minutes=5.0)))
        with self.assertRaises(train_gate.GateDenied):
            train_gate.check_effective(action, train_gate.runtime_facts(action, **self._observed(action, minutes=25.0)))

    def test_the_permit_budget_is_the_ceiling(self) -> None:
        argv = ["--config", str(self.config), "--label", "gate-test-1", "--seed", "7", "--learner", "cpu",
                "--minutes", "20", "--plan-id", "P-1", "--hypothesis-id", "H-1"]
        self.freeze(argv, budget=10.0)
        with self.assertRaises(train_gate.GateDenied) as caught:
            train_gate.preflight(argv + ["--decision-id", "DEC-1"])
        self.assertIn("the decision allows", str(caught.exception))
        self.assertEqual(self.actions(), {})  # refused before the permit was occupied

    def test_an_unknown_permit_cannot_be_checked(self) -> None:
        with self.assertRaises(train_gate.GateDenied):
            train_gate.check_effective("ACT-NOPE", {})
        with self.assertRaises(train_gate.GateDenied):
            train_gate.runtime_facts("ACT-NOPE", seed=1)

    def test_an_incomplete_observation_cannot_be_checked(self) -> None:
        self.freeze(self.argv())
        action = train_gate.preflight(self.argv("--decision-id", "DEC-1"))
        with self.assertRaises(train_gate.GateDenied) as caught:
            train_gate.runtime_facts(action, seed=7)
        self.assertIn("seed", str(caught.exception))

    # ---------------------------------------------------------------- parent and child
    def test_the_child_claims_the_credential_then_reverifies_by_itself(self) -> None:
        self.freeze(self.argv())
        secret = os.urandom(32)
        action = train_gate.preflight(self.argv("--decision-id", "DEC-1"), handoff_secret=secret)
        read_fd, write_fd = os.pipe()
        os.write(write_fd, json.dumps({"action": action, "secret": base64.b64encode(secret).decode()}).encode())
        os.close(write_fd)
        claimed = train_gate.preflight(self.argv("--decision-id", "DEC-1", "--duck-rl-handoff-fd", str(read_fd)))
        self.assertEqual(claimed, action)
        kinds = [row["kind"] for row in self.events()]
        self.assertEqual(kinds.count("HANDOFF"), 1)
        # the child re-verifies the decision *after* it claims the credential
        self.assertLess(kinds.index("HANDOFF"), len(kinds) - 1 - kinds[::-1].index("VERIFY"))
        self.assertEqual(self.actions()[action]["state"], "STARTED")

    def test_a_second_claim_is_refused(self) -> None:
        self.freeze(self.argv())
        secret = os.urandom(32)
        action = train_gate.preflight(self.argv("--decision-id", "DEC-1"), handoff_secret=secret)
        for _ in range(2):
            read_fd, write_fd = os.pipe()
            os.write(write_fd, json.dumps({"action": action, "secret": base64.b64encode(secret).decode()}).encode())
            os.close(write_fd)
            if _ == 0:
                train_gate.preflight(self.argv("--decision-id", "DEC-1", "--duck-rl-handoff-fd", str(read_fd)))
            else:
                with self.assertRaises(train_gate.GateDenied):
                    train_gate.preflight(self.argv("--decision-id", "DEC-1", "--duck-rl-handoff-fd", str(read_fd)))
        self.assertEqual(self.actions()[action]["history"].count("STARTED"), 1)

    def test_a_fake_child_is_refused(self) -> None:
        self.freeze(self.argv())
        with self.assertRaises(train_gate.GateDenied):
            train_gate.preflight(self.argv("--decision-id", "DEC-1", "--duck-rl-handoff-fd", "999"))
        self.assertEqual(self.actions(), {})

    def test_a_child_whose_decision_fails_after_handoff_owes_review(self) -> None:
        self.freeze(self.argv())
        secret = os.urandom(32)
        action = train_gate.preflight(self.argv("--decision-id", "DEC-1"), handoff_secret=secret)
        # the decision is withdrawn between the parent's reservation and the child's re-check
        frozen = json.loads(Path(os.environ["FAKE_DECIDE_FROZEN"]).read_text())
        frozen["DEC-1"]["invocation"]["effective"]["seed"] = 999
        Path(os.environ["FAKE_DECIDE_FROZEN"]).write_text(json.dumps(frozen))
        read_fd, write_fd = os.pipe()
        os.write(write_fd, json.dumps({"action": action, "secret": base64.b64encode(secret).decode()}).encode())
        os.close(write_fd)
        with self.assertRaises(train_gate.GateDenied):
            train_gate.preflight(self.argv("--decision-id", "DEC-1", "--duck-rl-handoff-fd", str(read_fd)))
        row = self.actions()[action]
        self.assertEqual(row["history"], ["RESERVED", "STARTED", "PENDING_SETTLEMENT"])

    # ---------------------------------------------------------------- one action, one permit
    def test_a_decision_is_consumed_once(self) -> None:
        self.freeze(self.argv())
        train_gate.preflight(self.argv("--decision-id", "DEC-1"))
        with self.assertRaises(train_gate.GateDenied):  # a --resume may not ride on the same decision
            train_gate.preflight(self.argv("--decision-id", "DEC-1", "--resume", "x.pt"))

    def test_a_resume_is_a_new_action_after_the_first_segment_settles(self) -> None:
        """--resume (and a later --init) need a new decision, and the earlier segment settled first."""
        resume = self.argv("--resume", str(self.case / "run" / "last.pt"))
        self.freeze(self.argv(), decision_id="DEC-1")
        self.freeze(resume, decision_id="DEC-2")
        first = train_gate.preflight(self.argv("--decision-id", "DEC-1"))
        # the same decision cannot carry the resume
        with self.assertRaises(train_gate.GateDenied):
            train_gate.preflight(resume + ["--decision-id", "DEC-1"])
        # the new decision cannot start while the first segment owes a settlement
        with self.assertRaises(train_gate.GateDenied) as caught:
            train_gate.preflight(resume + ["--decision-id", "DEC-2"])
        self.assertIn("owes a settlement", str(caught.exception))
        train_gate.record_state(first, "PENDING_SETTLEMENT", {})
        train_gate.record_state(first, "SETTLED", {})
        second = train_gate.preflight(resume + ["--decision-id", "DEC-2"])
        self.assertNotEqual(first, second)
        self.assertEqual(self.actions()[first]["state"], "SETTLED")
        self.assertEqual(self.actions()[second]["state"], "RESERVED")


# --------------------------------------------------------------------------- the isolated copy
class TrainingEntryTest(unittest.TestCase):
    """duck-rl/train.py, in an isolated copy, with the offline probes."""

    LABEL = "gate-entry"

    @classmethod
    def setUpClass(cls) -> None:
        cls.tmp = Path(tempfile.mkdtemp(prefix="gate-entry-"))
        cls.base = cls.tmp / "base"
        _build_copy(cls.base)

    @classmethod
    def tearDownClass(cls) -> None:
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def setUp(self) -> None:
        self.case = Path(tempfile.mkdtemp(prefix="case-", dir=self.tmp))
        self.iso = self.case / "iso"
        shutil.copytree(self.base, self.iso)
        self.kit = self.iso / "duck-rl"
        self.home = self.case / "home"
        self.home.mkdir()
        self.probe = self.case / "probe.log"
        self.events = self.case / "events.jsonl"
        self.frozen = self.case / "frozen.json"
        self.store = self.case / "store.json"
        self.config = self.iso / "config.py"
        self.program = self.iso / "program.json"
        self.program.write_text('{"nodes": {}}', encoding="utf-8")
        self.config.write_text(CONFIG_TEMPLATE.format(program=str(self.program)), encoding="utf-8")

    def tearDown(self) -> None:
        shutil.rmtree(self.case, ignore_errors=True)

    # ---------------------------------------------------------------- helpers
    def env(self, **extra: str) -> dict:
        env = {
            "PATH": os.environ.get("PATH", "/usr/bin:/bin"),
            "HOME": str(self.home),
            "PYTHONUNBUFFERED": "1",
            "PROBE_LOG": str(self.probe),
            "FAKE_STORE_STATE": str(self.store),
            "FAKE_EVENTS": str(self.events),
            "FAKE_DECIDE_FROZEN": str(self.frozen),
        }
        env.update(extra)
        return env

    def run_entry(self, *args: str, timeout: float = 120, **env: str) -> subprocess.CompletedProcess:
        return subprocess.run([sys.executable, str(self.kit / "train.py"), *args], cwd=str(self.iso),
                              env=self.env(**env), capture_output=True, text=True, timeout=timeout)

    def argv(self, *extra: str) -> list[str]:
        return ["--config", str(self.config), "--label", self.LABEL, "--seed", "7",
                "--learner", "cpu", "--minutes", "1", "--plan-id", "P-1", "--hypothesis-id", "H-1", *extra]

    def invocation(self, argv: list[str]) -> dict:
        """The invocation the copy's own gate computes (the CLI, read-only)."""
        result = subprocess.run([sys.executable, str(self.iso / "scripts" / "rl" / "train_gate.py"), "invocation", *argv],
                                cwd=str(self.iso), env=self.env(), capture_output=True, text=True, timeout=60)
        self.assertEqual(result.returncode, 0, result.stderr)
        return json.loads(result.stdout)

    def freeze(self, decision_id: str, argv: list[str], purpose: str = "TRAIN", decision: str = "RUN",
               budget: float = 30.0) -> None:
        frozen = json.loads(self.frozen.read_text()) if self.frozen.exists() else {}
        frozen[decision_id] = {
            "invocation": self.invocation(argv),
            "authorization": {"decision": decision, "purpose": purpose, "task_id": "T-1",
                              "hypothesis_id": "H-1", "plan_id": "P-1", "budget_minutes": budget,
                              "plan_budget_minutes": 120.0},
        }
        self.frozen.write_text(json.dumps(frozen, indent=1))

    def stored(self) -> dict:
        return json.loads(self.store.read_text())["actions"] if self.store.exists() else {}

    def old_run_dir(self) -> Path:
        """The run directory of an earlier session of the same label, with a marker in it."""
        old = self.kit / "home" / "runs" / self.LABEL
        old.mkdir(parents=True, exist_ok=True)
        (old / "marker.txt").write_text("the earlier session", encoding="utf-8")
        return old

    def assert_nothing_started(self, old: Path, result: subprocess.CompletedProcess) -> None:
        self.assertEqual(result.returncode, 3, result.stdout + result.stderr)  # a refusal, not a success
        self.assertEqual(_read_probe(self.probe), [])  # no learner, no announcement, no network
        self.assertEqual(list(old.parent.glob(f"{self.LABEL}.old-*")), [])  # the run dir did not move aside
        self.assertTrue((old / "marker.txt").is_file())
        self.assertFalse((self.kit / "home" / "budget-runs").exists())  # the budget record was never opened
        self.assertEqual(self.stored(), {})  # no permit was occupied
        self.assertIn("refused", result.stderr)

    # ---------------------------------------------------------------- the positive case
    def test_a_positive_run_reaches_the_learning_boundary_once(self) -> None:
        argv = self.argv("--decision-id", "DEC-1")
        self.freeze("DEC-1", self.argv())
        result = self.run_entry(*argv)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual(_read_probe(self.probe), ["LEARN"])
        actions = self.stored()
        self.assertEqual(len(actions), 1)
        self.assertEqual(list(actions.values())[0]["state"], "PENDING_SETTLEMENT")  # settled before os._exit
        self.assertEqual(list(actions.values())[0]["decision_id"], "DEC-1")

    def test_interrupt_after_start_before_learning_owes_review(self) -> None:
        self.freeze("DEC-1", self.argv())
        result = self.run_entry(*self.argv("--decision-id", "DEC-1"), PROBE_STOP_AFTER_START="1")
        self.assertEqual(result.returncode, 130, result.stdout + result.stderr)
        self.assertEqual(_read_probe(self.probe), [])
        row, = self.stored().values()
        self.assertEqual(row["history"], ["RESERVED", "STARTED", "PENDING_SETTLEMENT"])
        self.assertFalse(_read_events(self.events)[-1]["details"]["learned"])

    def test_the_help_text_starts_nothing(self) -> None:
        result = self.run_entry("--help")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("--decision-id", result.stdout)
        self.assertEqual(_read_probe(self.probe), [])
        self.assertEqual(self.stored(), {})
        self.assertFalse((self.kit / "home" / "budget-runs").exists())

    # ---------------------------------------------------------------- the negative cases
    def test_a_training_without_a_decision_runs_unconstrained(self) -> None:
        result = self.run_entry(*self.argv())
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual(_read_probe(self.probe), ["LEARN"])  # no decision: plain training run
        self.assertEqual(self.stored(), {})  # no permit occupied

    def test_the_abbreviated_decision_flag_starts_nothing(self) -> None:
        self.freeze("DEC-1", self.argv())
        old = self.old_run_dir()
        result = self.run_entry(*self.argv("--decision", "DEC-1"))
        self.assert_nothing_started(old, result)
        self.assertIn("--decision-id", result.stderr)

    def test_a_substituted_init_checkpoint_starts_nothing(self) -> None:
        init = self.iso / "init" / "ckpt-1000.pt"
        init.parent.mkdir()
        init.write_bytes(b"checkpoint-bytes")
        (init.parent / "opt-1000.pt").write_bytes(b"optimizer-bytes")
        frozen_argv = [*self.argv(), "--init", str(init)]
        self.freeze("DEC-1", frozen_argv)
        init.write_bytes(b"swapped-checkpoint")  # the substitution
        old = self.old_run_dir()
        result = self.run_entry(*frozen_argv, "--decision-id", "DEC-1")
        self.assert_nothing_started(old, result)

    def test_a_fake_child_starts_nothing(self) -> None:
        self.freeze("DEC-1", self.argv())
        old = self.old_run_dir()
        result = self.run_entry(*self.argv("--decision-id", "DEC-1", "--duck-rl-handoff-fd", "999"))
        self.assert_nothing_started(old, result)

    def test_a_submission_decision_starts_nothing(self) -> None:
        self.freeze("DEC-1", self.argv(), purpose="SUBMIT")
        old = self.old_run_dir()
        result = self.run_entry(*self.argv("--decision-id", "DEC-1"))
        self.assert_nothing_started(old, result)

    # ---------------------------------------------------------------- the detached pair
    def test_detach_occupies_one_permit_and_reaches_the_boundary_once(self) -> None:
        argv = self.argv("--decision-id", "DEC-1", "--detach")
        self.freeze("DEC-1", self.argv())
        result = self.run_entry(*argv)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("detached", result.stdout)
        deadline = time.time() + 120
        while time.time() < deadline and _read_probe(self.probe) != ["LEARN"]:
            time.sleep(0.2)
        self.assertEqual(_read_probe(self.probe), ["LEARN"])  # one learner start, in the child
        actions = self.stored()
        self.assertEqual(len(actions), 1)  # one permit for the pair
        row = list(actions.values())[0]
        self.assertEqual(row["history"][0], "RESERVED")
        self.assertIn("STARTED", row["history"])  # the child claimed the credential
        self.assertEqual(row["state"], "PENDING_SETTLEMENT")
        self.assertEqual([e["kind"] for e in _read_events(self.events)].count("HANDOFF"), 1)

    def test_detach_without_a_decision_runs_unconstrained(self) -> None:
        result = self.run_entry(*self.argv("--detach"))
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("detached", result.stdout)
        deadline = time.time() + 120
        while time.time() < deadline and _read_probe(self.probe) != ["LEARN"]:
            time.sleep(0.2)
        self.assertEqual(_read_probe(self.probe), ["LEARN"])  # no decision: plain detached training run
        self.assertEqual(self.stored(), {})

    # ---------------------------------------------------------------- the mutations
    def _mutate(self, old: str, new: str) -> None:
        """Rewrite one block of the copy (train.py or the gate) -- and only one."""
        for path in (self.kit / "train.py", self.iso / "scripts" / "rl" / "train_gate.py"):
            text = path.read_text(encoding="utf-8")
            if old in text:
                path.write_text(text.replace(old, new, 1), encoding="utf-8")
                return
        self.fail("the mutation anchor was not found")

    def test_the_gate_is_load_bearing(self) -> None:
        """Remove the gate's refusal: an unfrozen decision reaches the learner."""
        self._mutate(GATE_BLOCK, MUTATED_GATE_BLOCK)
        old = self.old_run_dir()
        result = self.run_entry(*self.argv("--decision-id", "DEC-NOPE"))  # unknown decision: refused by the gate
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual(_read_probe(self.probe), ["LEARN"])  # the mutation let the learner start

    def test_the_abbreviation_check_is_load_bearing(self) -> None:
        """Allow abbreviations and drop the explicit check: --decision reaches the learner."""
        argv = self.argv("--decision", "DEC-1")
        self.freeze("DEC-1", self.argv())
        self._mutate("ap = argparse.ArgumentParser(add_help=False, allow_abbrev=False)",
                     "ap = argparse.ArgumentParser(add_help=False, allow_abbrev=True)")
        self._mutate("    _reject_abbreviated_decision(argv)\n", "    _reject_abbreviated_decision = lambda *a: None\n")
        old = self.old_run_dir()
        result = self.run_entry(*argv)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual(_read_probe(self.probe), ["LEARN"])

    def test_the_effective_check_is_load_bearing(self) -> None:
        """Delete the effective check: a config whose after_set() moves under it reaches the learner."""
        argv = self._moving_argv()
        self.freeze("DEC-1", argv)
        self._mutate(PROBED_EFFECTIVE_BLOCK, MUTATED_EFFECTIVE_BLOCK)
        old = self.old_run_dir()
        result = self.run_entry(*argv, "--decision-id", "DEC-1")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual(_read_probe(self.probe), ["LEARN"])

    def test_the_after_set_change_is_caught_and_the_permit_settled(self) -> None:
        """The config's after_set() moves the program between the gate's reading and the live run: refused.

        The refusal comes *after* the permit was occupied, so the accounting is kept: one VOID action.
        """
        argv = self._moving_argv()
        self.freeze("DEC-1", argv)
        old = self.old_run_dir()
        result = self.run_entry(*argv, "--decision-id", "DEC-1")
        self.assertEqual(result.returncode, 3, result.stdout + result.stderr)  # a refusal, not a success
        self.assertIn("refused: program_sha256 changed under the decision", result.stderr)
        self.assertEqual(_read_probe(self.probe), [])  # the learner never started
        self.assertEqual(list(old.parent.glob(f"{self.LABEL}.old-*")), [])  # the run dir did not move
        actions = self.stored()
        self.assertEqual(len(actions), 1)  # the accounting is kept, not rolled back
        self.assertEqual(list(actions.values())[0]["state"], "VOID")

    def _moving_argv(self) -> list[str]:
        config = self.iso / "moving.py"
        counter = self.iso / "moving-count.txt"
        config.write_text(MOVING_CONFIG.format(program=str(self.program), counter=str(counter)), encoding="utf-8")
        return ["--config", str(config), "--label", self.LABEL, "--seed", "7", "--learner", "cpu", "--minutes", "1",
                "--plan-id", "P-1", "--hypothesis-id", "H-1"]


MOVING_CONFIG = '''
"""A config whose after_set() moves the program on its third reading -- after the freeze and
after the gate's own reading, so only the live run sees the change (the after_set case)."""
CHALLENGE = "gate-test"
PROGRAM = {program!r}
TRAINED_NODE = "walk"
_COUNTER = {counter!r}


def after_set():
    path = _COUNTER
    calls = int(open(path).read()) + 1 if __import__("os").path.exists(path) else 1
    with open(path, "w", encoding="utf-8") as handle:
        handle.write(str(calls))
    if calls >= 3:
        with open(PROGRAM, "a", encoding="utf-8") as handle:
            handle.write("0")
'''


def _build_copy(base: Path) -> None:
    """A copy of the kit, the gate and the doubles: nothing outside is touched."""
    kit = base / "duck-rl"
    kit.mkdir(parents=True)
    shutil.copy2(KIT / "train.py", kit / "train.py")
    shutil.copy2(KIT / "duckbench-kit.json", kit / "duckbench-kit.json")
    for name in ("duck_rl", "lab"):
        shutil.copytree(KIT / name, kit / name, ignore=shutil.ignore_patterns("__pycache__"))
    _write_doubles(base / "scripts" / "rl")
    (base / "scripts" / "kb").mkdir(parents=True)
    shutil.copy2(HERE / "train_gate.py", base / "scripts" / "rl" / "train_gate.py")
    text = (kit / "train.py").read_text(encoding="utf-8")
    if HEAVY_IMPORTS not in text:
        raise AssertionError("the heavy import block of duck-rl/train.py was not found: the probe cannot be installed")
    if EFFECTIVE_BLOCK not in text:
        raise AssertionError("the effective check block of duck-rl/train.py was not found")
    if GATE_BLOCK not in text:
        raise AssertionError("the gate block of duck-rl/train.py's __main__ was not found")
    if PRELOAD_ANCHOR not in text:
        raise AssertionError("the duck_rl import of duck-rl/train.py was not found: the preload cannot be installed")
    text = text.replace(PRELOAD_ANCHOR, PROBE_PRELOAD, 1)
    text = text.replace(HEAVY_IMPORTS, PROBE_BLOCK, 1)
    text = text.replace(EFFECTIVE_BLOCK, PROBED_EFFECTIVE_BLOCK, 1)
    # a no-decision run reaches the learner at the same point: probe it as well
    text = text.replace("    mine = DETACHED is not None and Path(DETACHED) == out",
        "    if ACTION is None:\n        LEARNED = True\n        _probe(\"LEARN\")\n        raise SystemExit(0)\n"
        "    mine = DETACHED is not None and Path(DETACHED) == out", 1)
    (kit / "train.py").write_text(text, encoding="utf-8")


class TheCopyIsProbedTest(unittest.TestCase):
    """The probes really are installed in the copy (a copy that lost them proves nothing)."""

    def test_the_copy_carries_the_probes_and_blocks_the_network(self) -> None:
        tmp = Path(tempfile.mkdtemp(prefix="gate-copy-"))
        try:
            _build_copy(tmp / "base")
            text = (tmp / "base" / "duck-rl" / "train.py").read_text(encoding="utf-8")
            for needle in ('_probe("LEARN")', '_probe("SITE")', "_socket.create_connection = _no_network",
                           'raise SystemExit(0)'):
                self.assertIn(needle, text)
            self.assertNotIn("import torch  # noqa: E402", text)
        finally:
            shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    unittest.main(verbosity=2)
