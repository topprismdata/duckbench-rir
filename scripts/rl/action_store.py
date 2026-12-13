#!/usr/bin/env python3
"""Single-use action permits for controlled DuckBench runs.

Task 4 of ``docs/plans/2026-12-12-graph-decisions.md``.  The store answers one question:
*may this decision be executed now, exactly once, and what happened afterwards?*

The frozen interface (controller ruling 2026-12-13, ``shared-interfaces.md``)
---------------------------------------------------------------------------
``scripts/kb/decide.py`` returns a *permission* answer.  The permit's identity fields
(task / hypothesis / plan / budget) do not live in that answer's top level -- they live
in the frozen Decision record.  ``decide.verify`` therefore returns them under one
explicit key::

    "authorization": {
        "decision_id": str,
        "decision": "RUN" | "PILOT",     # the authorizing kind
        "purpose": "TRAIN" | "SUBMIT",   # the use
        "task_id": str,
        "hypothesis_id": str,             # canonical identity (plan-local, renumber-invariant)
        "plan_id": str,
        "budget_minutes": float,          # the minutes this action may consume
        "plan_budget_minutes": float,     # the plan's total budget (a ceiling, not a request)
    }

This module reads **only** ``auth["authorization"]``.  There is no field-name guessing:
a missing ``authorization`` key, a missing field inside it or a field of the wrong kind is
a refusal.  The two axes are kept apart: ``decision`` is the *authorizing kind*
(RUN / PILOT) and drives the occupancy rules; ``purpose`` is the *use* (TRAIN / SUBMIT)
and is only recorded.

Design boundaries (frozen contract, design §3/§4):

* A permit lives in an **owner-provisioned directory outside every worktree**:
  ``~/.local/state/duckbench-rir/graph-decisions``.  The path comes from the account
  database (``pwd``), never from ``HOME``/argv/environment.  A missing directory or an
  identity mismatch is a refusal -- the store never creates or re-provisions a domain.
* The identity file pins the domain to **project + host + principal**.  The project key is
  derived from the git *common* directory, so two worktrees of one project share one
  domain and one database (they must not be able to occupy a permit twice).
* Occupancy is atomic: the check and the insert happen inside one ``BEGIN IMMEDIATE``
  transaction taken under the graph lock that ``scripts/kb/decide.py`` owns.  The lock
  order is always *graph lock -> database*, the same order ``decide.publish`` uses.
* The state machine is recorded in full: ``RESERVED -> STARTED -> PENDING_SETTLEMENT /
  PENDING_VERIFY -> SETTLED / VOID``.  A refused attempt leaves a ``REJECTED`` event and
  consumes nothing.
* Every occupied permit opens a **settlement obligation**.  It is closed only by
  ``SETTLED`` or ``VOID``; while it is open the task may not start another round.
* A handoff credential is stored **only as a sha256 digest**, travels through a private
  pipe, and is consumed exactly once.  Its value is never written to the database, the
  events or the environment.  The credential is optional, but the *intent* is not: a
  permit is either a ``CREDENTIAL`` permit (a child may take it over) or an
  ``IN_PROCESS`` permit (there is no child -- the work runs in the process that
  reserved it).  The mode is recorded, and only the process that reserved the permit
  may start it: the database alone never starts a permit.
* A permit is never released by a dead process, by a failed handoff or by the advance of
  the clock: occupancy lives in the database, not in a process.
* ``plan_budget_minutes`` is a ceiling the requester cannot choose: it is read from the
  frozen record, which carries the owner's value.  The store uses it exactly as it is
  (never a default, never an inflated one), refuses when it is missing, and re-checks
  the plan balance against it inside the transaction -- for RUN as well as for PILOT.

Public API:

``reserve(root, decision_id, invocation) -> str``
    Re-verify the decision under the graph lock, then occupy a permit.  Returns the
    action id.  Raises :class:`ActionDenied` / :class:`AuthorizationUnavailable`.
``handoff(action, proof) -> None``
    Consume the single-use handoff credential of an action (one shot).
``record(action, state, details) -> None``
    Append a state transition to the action's history.
``events(root) -> list[dict]``
    The project's audit trail (reservations, refusals, handoffs, transitions).
"""
from __future__ import annotations

import hashlib
import hmac
import importlib
import json
import math
import os
import pwd
import re
import socket
import sqlite3
import subprocess
import sys
import time
import types
import uuid
from datetime import datetime
from pathlib import Path

__all__ = [
    "ActionDenied",
    "AuthorizationUnavailable",
    "PILOT_MAX_MINUTES",
    "authorization_dir",
    "events",
    "handoff",
    "project_key",
    "record",
    "reserve",
]

HERE = Path(__file__).resolve().parent
KB_DIR = HERE.parent / "kb"

#: R8-P: a screening pilot is capped at 15 minutes of wall clock (also enforced by the
#: approval path in ``scripts/kb/approval.py``; the store keeps the backstop).
PILOT_MAX_MINUTES = 15.0

#: The authorizing kinds (the ``decision`` axis of the authorization block).
AUTHORIZING_DECISIONS = ("RUN", "PILOT")
#: The uses (the ``purpose`` axis of the authorization block).
USES = ("TRAIN", "SUBMIT")

#: The trailing ordinal of a hypothesis id (``H:wheel:g3-01`` -> ``01``).  At most one
#: segment is removed and only when it looks like an ordinal (one or two digits); a
#: year-like suffix (``2024``) is not an ordinal.
_ORDINAL_TAIL = re.compile(r"^(?P<stem>.*)-(?P<ordinal>\d{1,2})$")

#: How the permit is started.  ``CREDENTIAL``: a child may take the permit over (the
#: single-use credential is bound).  ``IN_PROCESS``: there is no child at all -- the
#: work runs in the process that reserved the permit.
HANDOFF_MODES = ("CREDENTIAL", "IN_PROCESS")

#: The per-process **start authority**.  It is generated once per process and never
#: leaves it in the clear: the database only holds its digest.  A permit may therefore
#: only be started by the process that reserved it (or by a child that consumed the
#: handoff credential) -- the database alone is never enough.
def _process_start_token() -> bytes:
    """The start token of *this process*, stable across a double import.

    It is kept in ``sys.modules`` (one interpreter, one token) so that a caller which
    imports this module twice under two names still recognises itself as the process
    that reserved a permit.
    """
    name = "__duckbench_rir_action_store_start_token__"
    holder = sys.modules.get(name)
    if holder is None:
        holder = types.ModuleType(name)
        holder.token = os.urandom(32)
        sys.modules[name] = holder
    return holder.token


_PROCESS_START_TOKEN = _process_start_token()
_PROCESS_START_DIGEST = hashlib.sha256(_PROCESS_START_TOKEN).hexdigest()

#: How long a *permit attempt* waits for the shared database before it is refused.
BUSY_TIMEOUT_MS = 60_000
#: How long the refusal trace waits for the database.  A refusal caused by a busy
#: database must still be recorded, so this one is generous.
REFUSAL_BUSY_TIMEOUT_MS = 60_000

#: The exact fields of ``auth["authorization"]``.  No other spelling is accepted.
_AUTHORIZATION_FIELDS = (
    "decision_id",
    "decision",
    "purpose",
    "task_id",
    "hypothesis_id",
    "plan_id",
    "budget_minutes",
    "plan_budget_minutes",
)

_IDENTITY_FILE = "identity.json"
_DB_FILE = "actions.sqlite3"

#: Legal state transitions.  Forward only; ``SETTLED`` and ``VOID`` are terminal.
_EDGES: dict[str, frozenset[str]] = {
    "RESERVED": frozenset({"STARTED", "VOID"}),
    "STARTED": frozenset({"PENDING_SETTLEMENT", "PENDING_VERIFY", "VOID"}),
    "PENDING_SETTLEMENT": frozenset({"SETTLED", "VOID"}),
    "PENDING_VERIFY": frozenset({"SETTLED", "VOID"}),
    "SETTLED": frozenset(),
    "VOID": frozenset(),
}
_TERMINAL = frozenset({"SETTLED", "VOID"})

_SCHEMA = """
CREATE TABLE IF NOT EXISTS actions (
    action_id           TEXT PRIMARY KEY,
    project_id          TEXT NOT NULL,
    host                TEXT NOT NULL,
    principal           TEXT NOT NULL,
    decision_id         TEXT NOT NULL,
    decision            TEXT NOT NULL,   -- RUN | PILOT (the authorizing kind)
    usage               TEXT NOT NULL,   -- TRAIN | SUBMIT (the use)
    task_id             TEXT NOT NULL,
    hypothesis_id       TEXT NOT NULL,
    hypothesis_key      TEXT NOT NULL,
    plan_id             TEXT NOT NULL,
    budget_minutes      REAL NOT NULL,
    plan_budget_minutes REAL NOT NULL,
    state               TEXT NOT NULL,
    handoff_mode        TEXT NOT NULL,   -- CREDENTIAL | IN_PROCESS
    start_authority     TEXT,            -- sha256 of the reserving process' start token
    handoff_digest      TEXT,
    handoff_consumed    INTEGER NOT NULL DEFAULT 0,
    created_at          TEXT NOT NULL,
    updated_at          TEXT NOT NULL
);
CREATE UNIQUE INDEX IF NOT EXISTS ux_actions_decision
    ON actions(project_id, decision_id);
CREATE UNIQUE INDEX IF NOT EXISTS ux_actions_task_live
    ON actions(project_id, task_id)
    WHERE state NOT IN ('SETTLED', 'VOID');
CREATE UNIQUE INDEX IF NOT EXISTS ux_actions_run_hypothesis_live
    ON actions(project_id, plan_id, hypothesis_key)
    WHERE decision = 'RUN' AND state NOT IN ('SETTLED', 'VOID');
CREATE UNIQUE INDEX IF NOT EXISTS ux_actions_pilot_hypothesis
    ON actions(project_id, plan_id, hypothesis_key)
    WHERE decision = 'PILOT';

CREATE TABLE IF NOT EXISTS events (
    seq         INTEGER PRIMARY KEY AUTOINCREMENT,
    at          TEXT NOT NULL,
    project_id  TEXT NOT NULL,
    action_id   TEXT,
    decision_id TEXT,
    kind        TEXT NOT NULL,
    state       TEXT,
    detail      TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS settlements (
    settlement_id INTEGER PRIMARY KEY AUTOINCREMENT,
    action_id     TEXT NOT NULL UNIQUE,
    kind          TEXT NOT NULL,
    opened_at     TEXT NOT NULL,
    closed_at     TEXT,
    outcome       TEXT
);
"""


class ActionDenied(RuntimeError):
    """The action was refused.  No permit was consumed."""


class AuthorizationUnavailable(RuntimeError):
    """The authorization domain is missing, unreadable or does not match this project."""


# --------------------------------------------------------------------------- helpers
def _now() -> str:
    """Local wall clock as an ISO-8601 instant with an explicit offset."""
    return datetime.now().astimezone().isoformat(timespec="seconds")


def authorization_dir() -> Path:
    """The owner-provisioned shared authorization directory.

    The account home comes from the password database (``pwd``), not from ``HOME`` and
    not from argv or the environment: a caller cannot redirect the store somewhere else.
    """
    home = pwd.getpwuid(os.getuid()).pw_dir
    return Path(home) / ".local" / "state" / "duckbench-rir" / "graph-decisions"


def _git_common_dir(root: Path) -> str | None:
    """Absolute path of the git common directory of ``root``'s repository.

    All worktrees of one project share it, which is exactly the boundary the permit store
    needs: worktrees are one project and must share one authorization domain.
    """
    try:
        out = subprocess.run(
            ["git", "-C", str(root), "rev-parse", "--path-format=absolute", "--git-common-dir"],
            capture_output=True, text=True, timeout=30, check=True,
        ).stdout.strip()
    except (OSError, subprocess.SubprocessError):
        return None
    return os.path.realpath(out) if out else None


def project_key(root: Path) -> str:
    """Identity of the project that owns ``root`` (stable across its worktrees)."""
    root = Path(root).resolve()
    common = _git_common_dir(root)
    material = common if common else str(root)
    return hashlib.sha256(("duckbench-rir/project:" + material).encode("utf-8")).hexdigest()


def _hypothesis_key(hypothesis_id: str) -> str:
    """Renumber-invariant key of a hypothesis.

    ``H:wheel:g3-01`` and ``H:wheel:g3-02`` are the same hypothesis; R8-P forbids
    splitting one hypothesis into several numbered pilots to dodge the quota.  The key is
    therefore the identifier without its **trailing ordinal**.

    "Trailing ordinal" is narrow on purpose: at most **one** segment is removed, and
    only when it looks like an ordinal (one or two digits).  A year-like suffix is not
    an ordinal -- ``H:exp:2024`` and ``H:exp:2025`` are two different hypotheses and
    must not collapse into one key (that would refuse the second as a renumbering).
    """
    text = str(hypothesis_id).strip().lower().replace("_", "-")
    match = _ORDINAL_TAIL.match(text)
    if match:
        return match.group("stem") or text
    return text


def _load_decide():
    """Import the decision module of ``scripts/kb`` by bare name.

    The trusted sibling directory is inserted into ``sys.path`` first.  Resolution is
    lazy and uncached so a caller (or a test) can substitute the module.
    """
    kb = str(KB_DIR)
    if kb not in sys.path:
        sys.path.insert(0, kb)
    return importlib.import_module("decide")


def _secret_digest(secret) -> str | None:
    """sha256 of a handoff credential; the credential itself is never stored."""
    if secret is None:
        return None
    if isinstance(secret, (bytes, bytearray)):
        raw = bytes(secret)
    else:
        try:
            raw = bytes.fromhex(str(secret))
        except ValueError as exc:
            raise ActionDenied(f"handoff credential is not hex: {exc}") from exc
    if not raw:
        raise ActionDenied("handoff credential is empty")
    return hashlib.sha256(raw).hexdigest()


def _read_identity(domain: Path) -> dict:
    path = domain / _IDENTITY_FILE
    if not path.is_file():
        raise AuthorizationUnavailable(
            f"authorization domain {domain} has no {_IDENTITY_FILE}; "
            "the owner must provision it")
    try:
        identity = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        raise AuthorizationUnavailable(f"authorization identity unreadable: {exc}") from exc
    if not isinstance(identity, dict):
        raise AuthorizationUnavailable("authorization identity is not an object")
    for key in ("project", "host", "principal"):
        if not isinstance(identity.get(key), str) or not identity[key]:
            raise AuthorizationUnavailable(f"authorization identity lacks {key!r}")
    return identity


def _open_domain(root: Path | None = None) -> tuple[sqlite3.Connection, dict]:
    """Open the shared state database after checking the domain identity."""
    domain = authorization_dir()
    if not domain.is_dir():
        raise AuthorizationUnavailable(
            f"authorization domain {domain} does not exist; "
            "the owner must provision it (it is never created automatically)")
    identity = _read_identity(domain)
    host = socket.gethostname()
    if identity["host"] != host:
        raise AuthorizationUnavailable(
            f"authorization domain belongs to host {identity['host']!r}, this is {host!r}")
    principal = pwd.getpwuid(os.getuid()).pw_name
    if identity["principal"] != principal:
        raise AuthorizationUnavailable(
            f"authorization domain belongs to principal {identity['principal']!r}, "
            f"this is {principal!r}")
    if root is not None and identity["project"] != project_key(root):
        raise AuthorizationUnavailable("authorization domain belongs to a different project")
    conn = sqlite3.connect(str(domain / _DB_FILE), timeout=60.0, isolation_level=None)
    conn.row_factory = sqlite3.Row
    conn.execute(f"PRAGMA busy_timeout = {int(BUSY_TIMEOUT_MS)}")
    try:
        mode = str(conn.execute("PRAGMA journal_mode").fetchone()[0]).lower()
        if mode != "wal":
            conn.execute("PRAGMA journal_mode = WAL")
    except sqlite3.OperationalError:
        pass  # another writer is switching the journal mode; the default is fine
    conn.execute("PRAGMA synchronous = FULL")
    _ensure_schema(conn)
    return conn, identity


def _schema_present(conn: sqlite3.Connection) -> bool:
    """True when the three tables of this store already exist.

    The schema script is a *write*; running it against a database that is already
    correct would need the write lock and could fail on a busy database for no reason.
    """
    names = {row[0] for row in conn.execute(
        "SELECT name FROM sqlite_master WHERE type = 'table'")}
    return {"actions", "events", "settlements"} <= names


def _ensure_schema(conn: sqlite3.Connection) -> None:
    """Create the tables; two processes may race here, so retry a busy database.

    This is the **only** retry in the whole path: it is the schema creation, not the
    permit attempt.  A permit attempt is never retried.
    """
    # The shape is checked FIRST: an older database would make the schema script fail
    # with a confusing "no such column" instead of the actionable refusal.
    _check_schema_version(conn)
    if _schema_present(conn):
        return
    for attempt in range(10):
        try:
            conn.executescript(_SCHEMA)
            return
        except sqlite3.OperationalError as exc:
            if "locked" not in str(exc) and "busy" not in str(exc):
                raise
            time.sleep(0.05 * (attempt + 1))
    conn.executescript(_SCHEMA)


def _check_schema_version(conn: sqlite3.Connection) -> None:
    """Refuse a state database written by an older shape of this store.

    The occupancy rules are enforced by unique indexes over the ``decision`` column; an
    older database (which keyed them on ``purpose``) would silently accept a second
    permit.  A refusal is the only safe answer.
    """
    columns = {row["name"] for row in conn.execute("PRAGMA table_info(actions)")}
    if not columns:
        return
    missing = sorted({"decision", "usage", "plan_budget_minutes", "handoff_mode",
                      "start_authority"} - columns)
    if missing:
        raise AuthorizationUnavailable(
            f"the authorization state database has an outdated schema "
            f"(missing {', '.join(missing)}); the owner must migrate it before a "
            "permit may be occupied")


def _authorization_fields(auth: dict, decision_id: str) -> dict:
    """Read the permit binding from ``auth["authorization"]`` -- and nowhere else.

    The frozen ruling (controller, 2026-12-13): the binding lives in one explicit key.
    A missing key, a missing field or a field of the wrong kind is a refusal; nothing is
    guessed and nothing is defaulted.  The refusal names the field that is missing.
    """
    if not isinstance(auth, dict):
        raise ActionDenied("authorization payload is not an object")
    block = auth.get("authorization")
    if not isinstance(block, dict):
        raise ActionDenied(
            "authorization payload lacks the 'authorization' block; the decision layer "
            "must return the permit binding (" + ", ".join(_AUTHORIZATION_FIELDS) + ")")

    values: dict = {}
    for name in _AUTHORIZATION_FIELDS:
        if name not in block:
            raise ActionDenied(f"authorization payload lacks {name}")
        value = block[name]
        if value is None or (isinstance(value, str) and not value.strip()):
            raise ActionDenied(f"authorization payload lacks {name}")
        values[name] = value

    if values["decision_id"] != decision_id:
        raise ActionDenied(
            f"authorization payload is for decision {values['decision_id']!r}, "
            f"not {decision_id!r}")

    decision = str(values["decision"]).strip().upper()
    if decision not in AUTHORIZING_DECISIONS:
        raise ActionDenied(
            f"decision {decision!r} does not authorize an action "
            f"(expected one of {', '.join(AUTHORIZING_DECISIONS)})")
    usage = str(values["purpose"]).strip().upper()
    if usage not in USES:
        raise ActionDenied(
            f"purpose {usage!r} is not a known use (expected one of {', '.join(USES)})")
    if decision == "PILOT" and usage != "TRAIN":
        raise ActionDenied(
            "a screening pilot is a training exception; it can never authorize a "
            f"submission (purpose {usage!r})")

    budget = _number(values["budget_minutes"], "budget_minutes")
    plan_budget = _number(values["plan_budget_minutes"], "plan_budget_minutes")
    if plan_budget <= 0:
        raise ActionDenied("authorization payload has a non-positive plan budget")
    if decision == "PILOT" and budget > PILOT_MAX_MINUTES:
        raise ActionDenied(
            f"screening pilot asks for {budget} minutes, R8-P caps a pilot at "
            f"{PILOT_MAX_MINUTES} minutes")

    hypothesis_id = str(values["hypothesis_id"]).strip()
    return {
        "decision_id": decision_id,
        "decision": decision,
        "usage": usage,
        "task_id": str(values["task_id"]).strip(),
        "hypothesis_id": hypothesis_id,
        "hypothesis_key": _hypothesis_key(hypothesis_id),
        "plan_id": str(values["plan_id"]).strip(),
        "budget_minutes": budget,
        "plan_budget_minutes": plan_budget,
    }


def _number(value, label: str) -> float:
    """A budget field: a real number, finite and not negative."""
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ActionDenied(f"authorization payload has a malformed {label}: {value!r}")
    number = float(value)
    if not math.isfinite(number) or number < 0:
        raise ActionDenied(f"authorization payload has an invalid {label}: {value!r}")
    return number


def _record_event(conn: sqlite3.Connection, project_id: str, *, action_id: str | None,
                  decision_id: str | None, kind: str, state: str | None, detail: dict) -> None:
    conn.execute(
        "INSERT INTO events (at, project_id, action_id, decision_id, kind, state, detail) "
        "VALUES (?, ?, ?, ?, ?, ?, ?)",
        (_now(), project_id, action_id, decision_id, kind, state,
         json.dumps(detail, sort_keys=True, ensure_ascii=False)),
    )


def _refuse(conn: sqlite3.Connection, project_id: str, decision_id: str | None,
            reason: str, *, action_id: str | None = None) -> None:
    """Leave a trace of a refused attempt without consuming anything."""
    _record_event(conn, project_id, action_id=action_id, decision_id=decision_id,
                  kind="REJECTED", state=None, detail={"reason": reason})


def _plan_ceiling(plan: dict) -> float:
    """The plan's budget ceiling, as the frozen record carries it.

    The ceiling is owner state: ``decide.freeze`` records the ceiling that was in force
    at freeze time and ``decide.verify`` re-reads it, so the value that reaches the
    store is the owner's -- never the requester's.  The store's own duties towards it
    are exactly three: use it **as it is** (never substitute a default, never inflate
    it, never take ``max(...)`` with anything of its own), refuse when it is missing,
    and re-check the plan balance against it inside the transaction.

    The store keeps a copy of the ceiling **as it was in force at freeze time** (the
    ``plan_budget_minutes`` column of the action row).  That copy is a *record*, never
    an authority: the balance check always uses the ceiling of the permit that is being
    checked, because the owner is the only authority on it and a plan's ceiling may
    legitimately be raised between two decisions.  What the store owns is the
    *consumption* side -- how many minutes the plan has already spent -- and that is
    what the balance check is about.
    """
    return float(plan["plan_budget_minutes"])


def _check_occupancy(conn: sqlite3.Connection, project_id: str, plan: dict) -> None:
    """Re-check, inside the transaction, that this permit may be occupied."""
    row = conn.execute(
        "SELECT action_id FROM actions WHERE project_id = ? AND decision_id = ?",
        (project_id, plan["decision_id"]),
    ).fetchone()
    if row is not None:
        raise ActionDenied(
            f"decision {plan['decision_id']} was already consumed by action {row['action_id']}")

    row = conn.execute(
        "SELECT action_id, state FROM actions "
        "WHERE project_id = ? AND task_id = ? AND state NOT IN ('SETTLED', 'VOID')",
        (project_id, plan["task_id"]),
    ).fetchone()
    if row is not None:
        raise ActionDenied(
            f"task {plan['task_id']} still has an unsettled action {row['action_id']} "
            f"in state {row['state']}")

    if plan["decision"] == "PILOT":
        # R8-P: one screening pilot per hypothesis of a plan -- renumbering included,
        # and it stays unique across the settled states.
        row = conn.execute(
            "SELECT action_id FROM actions "
            "WHERE project_id = ? AND plan_id = ? AND hypothesis_key = ? "
            "AND decision = 'PILOT'",
            (project_id, plan["plan_id"], plan["hypothesis_key"]),
        ).fetchone()
        if row is not None:
            raise ActionDenied(
                f"hypothesis {plan['hypothesis_id']} already had a screening pilot "
                f"({row['action_id']}); R8-P allows one pilot per hypothesis")
    else:
        # A RUN: only one arm of a hypothesis may be in flight at a time.
        row = conn.execute(
            "SELECT action_id FROM actions "
            "WHERE project_id = ? AND plan_id = ? AND hypothesis_key = ? "
            "AND decision = 'RUN' AND state NOT IN ('SETTLED', 'VOID')",
            (project_id, plan["plan_id"], plan["hypothesis_key"]),
        ).fetchone()
        if row is not None:
            raise ActionDenied(
                f"hypothesis {plan['hypothesis_id']} is already running as action "
                f"{row['action_id']}")

    # The plan balance is a *training* ledger: only a TRAIN action consumes the
    # plan's minutes.  A SUBMIT decision repeats the training minutes it is based
    # on as its own ``budget_minutes`` (it does not spend new ones), so summing it
    # in would charge the plan twice and could refuse a legitimate submission; a
    # submission's quota belongs to the owner policy, not to this ledger.
    if plan["usage"] == "TRAIN":
        ceiling = _plan_ceiling(plan)
        used = conn.execute(
            "SELECT COALESCE(SUM(budget_minutes), 0) FROM actions "
            "WHERE project_id = ? AND plan_id = ? AND usage = 'TRAIN' "
            "AND (state <> 'VOID' OR EXISTS (SELECT 1 FROM events "
            "WHERE events.action_id = actions.action_id AND events.state = 'STARTED'))",
            (project_id, plan["plan_id"]),
        ).fetchone()[0]
        if used + plan["budget_minutes"] > ceiling + 1e-9:
            raise ActionDenied(
                f"plan {plan['plan_id']} has {used} of {ceiling} minutes used; "
                f"{plan['budget_minutes']} more do not fit")


# --------------------------------------------------------------------------- public API
def reserve(root: Path, decision_id: str, invocation: dict, *, handoff_secret=None) -> str:
    """Occupy the single permit of ``decision_id`` and return its action id.

    The decision is re-verified under the graph lock that ``scripts/kb/decide.py`` owns
    (``verify`` is read-only and must not take the lock again).  The occupancy check and
    the insert then happen in one ``BEGIN IMMEDIATE`` transaction, so two processes, two
    worktrees, two permits for one task or a renumbered hypothesis can never occupy the
    same permit twice.  A refusal is never retried.

    ``handoff_secret`` is the raw credential the parent process hands to its child
    through a private pipe.  The store keeps only its sha256 digest; the value is never
    written to the database, the events or the environment.  It is deliberately *not*
    part of ``invocation``: the invocation is the frozen, verified action description and
    must not carry a runtime secret.

    The credential is optional, but the *intent* is not: a permit reserved **with** a
    credential is a ``CREDENTIAL`` permit (a child may take it over through
    ``handoff``), a permit reserved **without** one is an ``IN_PROCESS`` permit (there
    is no child at all -- the work runs in the process that reserved it).  Both kinds
    record their mode, and only the process that reserved the permit may start it (see
    :data:`_PROCESS_START_DIGEST`): the database alone never starts a permit.
    """
    root = Path(root).resolve()
    if not isinstance(invocation, dict):
        raise ActionDenied("invocation must be an object")
    conn, identity = _open_domain(root)
    try:
        decide = _load_decide()

        # Lock order (shared with decide.publish): graph lock first, then the database.
        # The graph lock covers the whole transaction, so the graph cannot change between
        # the re-check and the reservation; verify itself never takes the lock again.
        with decide.graph_lock(root):
            action_id = "ACT-" + uuid.uuid4().hex
            in_tx = False
            try:
                conn.execute("BEGIN IMMEDIATE")
                in_tx = True
                # The credential is digested *inside* the transaction: a malformed one is
                # a refused attempt and must leave a REJECTED trace like every other.
                digest = _secret_digest(handoff_secret)
                mode = "CREDENTIAL" if digest is not None else "IN_PROCESS"
                auth = _verify(decide, root, decision_id, invocation)
                plan = _authorization_fields(auth, decision_id)
                _check_occupancy(conn, identity["project"], plan)
                now = _now()
                conn.execute(
                    "INSERT INTO actions (action_id, project_id, host, principal, decision_id,"
                    " decision, usage, task_id, hypothesis_id, hypothesis_key, plan_id,"
                    " budget_minutes, plan_budget_minutes, state, handoff_mode,"
                    " start_authority, handoff_digest, handoff_consumed, created_at,"
                    " updated_at)"
                    " VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 0, ?, ?)",
                    (action_id, identity["project"], identity["host"], identity["principal"],
                     plan["decision_id"], plan["decision"], plan["usage"], plan["task_id"],
                     plan["hypothesis_id"], plan["hypothesis_key"], plan["plan_id"],
                     plan["budget_minutes"], plan["plan_budget_minutes"], "RESERVED", mode,
                     _PROCESS_START_DIGEST, digest, now, now),
                )
                conn.execute(
                    "INSERT INTO settlements (action_id, kind, opened_at) VALUES (?, ?, ?)",
                    (action_id, "SETTLEMENT", now),
                )
                _record_event(conn, identity["project"], action_id=action_id,
                              decision_id=decision_id, kind="RESERVED", state="RESERVED",
                              detail={"task_id": plan["task_id"],
                                      "round_plan": auth.get("round_plan"),
                                      "hypothesis_id": plan["hypothesis_id"],
                                      "plan_id": plan["plan_id"],
                                      "decision": plan["decision"],
                                      "usage": plan["usage"],
                                      "budget_minutes": plan["budget_minutes"],
                                      "plan_budget_minutes": plan["plan_budget_minutes"],
                                      "handoff_mode": mode,
                                      "handoff_bound": digest is not None})
                conn.execute("COMMIT")
                in_tx = False
            except sqlite3.IntegrityError as exc:
                _rollback(conn, in_tx)
                in_tx = False
                _refuse(conn, identity["project"], decision_id, f"occupancy conflict: {exc}")
                raise ActionDenied(
                    f"decision {decision_id} was occupied concurrently: {exc}") from exc
            except sqlite3.OperationalError as exc:
                _rollback(conn, in_tx)
                in_tx = False
                if "locked" in str(exc) or "busy" in str(exc):
                    # The refusal must be recorded even though the database was busy:
                    # the trace waits for the lock, the *attempt* is never retried.
                    _set_busy_timeout(conn, REFUSAL_BUSY_TIMEOUT_MS)
                    _refuse(conn, identity["project"], decision_id,
                            f"the shared authorization state is busy: {exc}")
                    raise ActionDenied(
                        "the shared authorization state is busy; the attempt was not "
                        "retried") from exc
                raise
            except ActionDenied as exc:
                _rollback(conn, in_tx)
                in_tx = False
                _refuse(conn, identity["project"], decision_id, str(exc))
                raise
            except Exception as exc:
                _rollback(conn, in_tx)
                _refuse(conn, identity["project"], decision_id,
                        f"internal error: {type(exc).__name__}: {exc}")
                raise
        return action_id
    finally:
        conn.close()


def _rollback(conn: sqlite3.Connection, in_tx: bool) -> None:
    """Roll the transaction back, if there is one."""
    if not in_tx:
        return
    try:
        conn.execute("ROLLBACK")
    except sqlite3.OperationalError:
        pass  # the transaction was already closed by SQLite


def _set_busy_timeout(conn: sqlite3.Connection, milliseconds: int) -> None:
    """Change how long this connection waits for the database's write lock."""
    try:
        conn.execute(f"PRAGMA busy_timeout = {int(milliseconds)}")
    except sqlite3.OperationalError:
        pass  # the pragma is advisory; the default timeout still applies


def _verify(decide, root: Path, decision_id: str, invocation: dict) -> dict:
    """Call ``decide.verify`` and turn a refusal into an :class:`ActionDenied`.

    Only the decision layer's own refusal is translated; an unexpected error stays an
    error (it is not silently turned into a "no", and it is not retried).
    """
    denied = getattr(decide, "DecisionDenied", None)
    try:
        return decide.verify(root, decision_id, invocation)
    except Exception as exc:
        if denied is not None and isinstance(exc, denied):
            reason = getattr(exc, "reason", "denied")
            raise ActionDenied(
                f"verification denied for {decision_id} [{reason}]: {exc}") from exc
        raise


def handoff(action: str, proof: bytes, *, root: Path | None = None) -> None:
    """Consume the single-use handoff credential of ``action``.

    The credential travels through a private pipe and is presented here as raw bytes.
    Only its digest is stored, so a wrong credential simply does not match.  The second
    attempt fails: a handoff is consumed exactly once.  A successful handoff moves the
    action from ``RESERVED`` to ``STARTED`` -- the permit is now running somewhere.

    The row is read **inside** the transaction and the update is conditional on the
    state that was read: a handoff can therefore never rewind an action that a
    concurrent writer has already moved on.
    """
    if not isinstance(proof, (bytes, bytearray)):
        raise ActionDenied("handoff proof must be bytes")
    conn, identity = _open_domain(root)
    try:
        in_tx = False
        decision_id = None
        traced = False
        try:
            conn.execute("BEGIN IMMEDIATE")
            in_tx = True
            row = conn.execute(
                "SELECT * FROM actions WHERE action_id = ?", (action,)).fetchone()
            if row is None:
                raise ActionDenied(f"unknown action {action}")
            decision_id = row["decision_id"]
            if row["project_id"] != identity["project"]:
                raise ActionDenied(f"action {action} belongs to another project")
            if row["handoff_consumed"]:
                raise ActionDenied(f"handoff credential of action {action} was already consumed")
            if not row["handoff_digest"]:
                raise ActionDenied(
                    f"action {action} has no handoff credential bound; it was reserved "
                    f"for in-process execution (mode {row['handoff_mode']})")
            if row["state"] in _TERMINAL:
                raise ActionDenied(f"action {action} is already {row['state']}")
            digest = hashlib.sha256(bytes(proof)).hexdigest()
            if not hmac.compare_digest(digest, row["handoff_digest"]):
                _rollback(conn, in_tx)
                in_tx = False
                _record_event(conn, identity["project"], action_id=action,
                              decision_id=decision_id, kind="HANDOFF_REJECTED",
                              state=row["state"], detail={"reason": "credential mismatch"})
                traced = True
                raise ActionDenied(f"handoff credential of action {action} does not match")

            now = _now()
            # A handoff only moves a reserved permit into STARTED; it never rewinds an
            # action that is already running or pending settlement.
            new_state = "STARTED" if row["state"] == "RESERVED" else row["state"]
            cursor = conn.execute(
                "UPDATE actions SET handoff_consumed = 1, state = ?, updated_at = ? "
                "WHERE action_id = ? AND handoff_consumed = 0 AND state = ?",
                (new_state, now, action, row["state"]),
            )
            if cursor.rowcount != 1:
                raise ActionDenied(
                    f"action {action} changed concurrently; the handoff was not applied")
            _record_event(conn, identity["project"], action_id=action,
                          decision_id=decision_id, kind="HANDOFF", state=new_state,
                          detail={"consumed": True})
            conn.execute("COMMIT")
            in_tx = False
        except ActionDenied as exc:
            _rollback(conn, in_tx)
            in_tx = False
            if not traced:
                try:
                    _refuse(conn, identity["project"], decision_id, str(exc), action_id=action)
                except sqlite3.Error:
                    pass  # the trace is best effort; the refusal itself is not
            raise
        except Exception:
            _rollback(conn, in_tx)
            raise
    finally:
        conn.close()


def _check_start_authority(row, action: str) -> None:
    """The ``RESERVED -> STARTED`` transition needs a start authority.

    A permit is started by the process that reserved it (its per-process start token)
    or by a child that consumed the handoff credential (``handoff``).  The database
    alone is never enough: the token's *digest* is stored, the token itself never
    leaves the process that generated it.
    """
    expected = row["start_authority"]
    if not expected or not hmac.compare_digest(expected, _PROCESS_START_DIGEST):
        raise ActionDenied(
            f"action {action} was reserved by another process; only the process that "
            "reserved it (or a child that consumed its handoff credential) may start it")


def record(action: str, state: str, details: dict, *, root: Path | None = None) -> None:
    """Append a state transition to ``action``.

    Only the transitions of the frozen state machine are accepted; ``SETTLED`` and
    ``VOID`` are terminal.  Repeating the current state is a no-op, so a retried write
    cannot corrupt the history.  ``SETTLED``/``VOID`` close the settlement obligation the
    reservation opened.

    The row is read **inside** the transaction and the update is conditional on the
    state that was read: two concurrent writers can therefore never leave two
    contradictory terminal states behind -- the loser is refused, not silently
    overwritten.
    """
    if state not in _EDGES:
        raise ActionDenied(f"unknown state {state!r}")
    _record(action, state, details, root=root)


def record_training_exit(action: str, details: dict, *, root: Path | None = None) -> None:
    """Resolve exit under the same lock as handoff: only an unused reservation can be voided."""
    _record(action, None, details, root=root)


def _record(action: str, state: str | None, details: dict, *, root: Path | None) -> None:
    if not isinstance(details, dict):
        raise ActionDenied("details must be an object")
    conn, identity = _open_domain(root)
    try:
        in_tx = False
        decision_id = None
        try:
            conn.execute("BEGIN IMMEDIATE")
            in_tx = True
            row = conn.execute(
                "SELECT * FROM actions WHERE action_id = ?", (action,)).fetchone()
            if row is None:
                raise ActionDenied(f"unknown action {action}")
            decision_id = row["decision_id"]
            if row["project_id"] != identity["project"]:
                raise ActionDenied(f"action {action} belongs to another project")
            current = row["state"]
            if state is None:
                if row["usage"] != "TRAIN":
                    raise ActionDenied(f"not a training action: {action}")
                state = "VOID" if current == "RESERVED" else "PENDING_SETTLEMENT"
            if state == current:
                _rollback(conn, in_tx)
                in_tx = False
                return
            if state not in _EDGES[current]:
                raise ActionDenied(f"illegal transition {current} -> {state} for action {action}")
            if current == "RESERVED" and state == "STARTED":
                _check_start_authority(row, action)
            if row["usage"] == "TRAIN" and current != "RESERVED" and state in _TERMINAL:
                decide = _load_decide()
                try:
                    decide.verify_settlement(root, action, state)
                except decide.DecisionDenied as exc:
                    raise ActionDenied(str(exc)) from exc

            now = _now()
            cursor = conn.execute(
                "UPDATE actions SET state = ?, updated_at = ? WHERE action_id = ? AND state = ?",
                (state, now, action, current),
            )
            if cursor.rowcount != 1:
                raise ActionDenied(
                    f"action {action} changed concurrently; the transition to {state} "
                    "was not applied")
            if state in ("PENDING_SETTLEMENT", "PENDING_VERIFY"):
                conn.execute("UPDATE settlements SET kind = ? WHERE action_id = ?",
                             (state, action))
            elif state in _TERMINAL:
                conn.execute(
                    "UPDATE settlements SET closed_at = ?, outcome = ? WHERE action_id = ?",
                    (now, state, action),
                )
            _record_event(conn, identity["project"], action_id=action,
                          decision_id=decision_id, kind="STATE", state=state,
                          detail=dict(details))
            conn.execute("COMMIT")
            in_tx = False
        except ActionDenied as exc:
            _rollback(conn, in_tx)
            in_tx = False
            try:
                _refuse(conn, identity["project"], decision_id, str(exc), action_id=action)
            except sqlite3.Error:
                pass  # the trace is best effort; the refusal itself is not
            raise
        except Exception:
            _rollback(conn, in_tx)
            raise
    finally:
        conn.close()


def events(root: Path) -> list[dict]:
    """The project's audit trail, oldest first."""
    root = Path(root).resolve()
    conn, identity = _open_domain(root)
    try:
        rows = conn.execute(
            "SELECT seq, at, action_id, decision_id, kind, state, detail FROM events "
            "WHERE project_id = ? ORDER BY seq",
            (identity["project"],),
        ).fetchall()
        return [
            {
                "seq": row["seq"],
                "at": row["at"],
                "action_id": row["action_id"],
                "decision_id": row["decision_id"],
                "kind": row["kind"],
                "state": row["state"],
                "detail": json.loads(row["detail"]),
            }
            for row in rows
        ]
    finally:
        conn.close()
