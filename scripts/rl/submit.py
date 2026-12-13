#!/usr/bin/env python3.12
"""Controlled entry point for a formal DuckBench submission.

Task 6 of ``docs/plans/2026-12-12-graph-decisions.md``.

What this module guarantees
---------------------------
* A submission is a **separate authorization use**.  The decision that authorizes it
  must carry ``purpose == "SUBMIT"`` and must be a formal ``RUN``.  A ``PILOT`` is a
  screening arm and may never submit (R8-P: a pilot only screens).
* The submission is bound to the **actual artifacts**: the submission file, the program
  file, every move file and every move binary are re-hashed and compared with the
  digests frozen in the decision.  A binary that was swapped next to the weights is
  refused, and the executed move pin must be the frozen one.
* The independent evaluation is **recomputed** from the raw panel records against the
  frozen protocol (``scripts/rl/panel_evidence.py``).  A panel that does not cover the
  frozen seed universe, that carries a duplicated seed, that was scored by an unknown
  rule, that executed a different pin or whose pool is contaminated is refused, and a
  failing gate is refused.
* The submission rests on a **settled formal run**: the training action it cites must
  be a settled ``RUN``/``TRAIN`` action.  A pilot, an unsettled run or a run of
  another task cannot carry a submission.
* The pre-flight makes **zero external calls**: it never touches the official CLI.
  Only the execute phase runs the CLI, and it runs it with a **fixed argv** -- there is
  no free pass-through of flags.
* The quota and the in-flight check are re-checked before the CLI runs.
* Publication is a separate decision: a public duckscript and public weights each need
  their own owner approval.  Without it the submission stays private.
* An unknown receipt **locks** the action for verification and is **never retried**.
  A timeout looks for the receipt; it does not submit again.

Scope of the promise
--------------------
This module guards the in-repo controlled entry point.  It does **not** claim that no
bypass exists: another terminal, the official CLI used directly, an edited source
tree or another host are outside its reach (design §4).  What it promises is that the
*checked* path -- this entry point -- refuses what the checks above detect.

Frozen contract of the decision
-------------------------------
The submission decision's frozen ``invocation`` must carry (all keys required)::

    {
      "challenge": "wheel",
      "challenge_version": 2,
      "submission": {"path": "<repo relative>", "sha256": "<hex>"},
      "program":   {"path": "<repo relative>", "sha256": "<hex>"},
      "moves": [
        {"nodes": ["run"], "file": "policy.mlp.json", "sha256": "<hex>",
         "binary": "policy.mlp.bin", "binary_sha256": "<hex>", "pin": "mv_<12 hex>"}
      ],
      "evaluation": {
        "protocol": {<the frozen protocol>},
        "protocol_sha256": "<hex of the canonical JSON of the protocol>",
        "panels": [{"role": "candidate", "path": "<repo relative>", "sha256": "<hex>"},
                   {"role": "reference", "path": "<repo relative>", "sha256": "<hex>"}]
      },
      "basis": {"action_id": "ACT-...", "decision_id": "DEC:..."},
      "visibility": "private",
      "publish_weights": false
    }

The owner-side policy file (``<owner state dir>/submission-policy.json``) carries the
daily quota and the publication approvals::

    {"daily_submit_limit": 20,
     "approvals": {"<decision id>": {"public": true, "publish_weights": true,
                                     "by": "<owner>", "at": "<instant>"}}}

Public API
----------
``submit(root: Path, decision_id: str, execute: bool = False) -> dict``
    Pre-flight (and, with ``execute``, perform) one controlled submission.
"""
from __future__ import annotations

import hashlib
import importlib
import json
import re
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
KB_DIR = HERE.parent / "kb"

__all__ = ["CHECKS", "submit"]

#: The kit record that pins the official CLI (never a user-supplied path).
KIT_FILE = "duck-rl/duckbench-kit.json"
#: The owner-side policy file inside the owner-provisioned authorization directory.
OWNER_POLICY_FILE = "submission-policy.json"
#: The wall-clock cap of the official CLI call.
CLI_TIMEOUT_S = 180.0

#: The authorization block of ``decide.verify`` (the frozen interface ruling).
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

#: The states of the action store's state machine that are *not* terminal.
NON_TERMINAL_STATES = ("RESERVED", "STARTED", "PENDING_SETTLEMENT", "PENDING_VERIFY")

#: Refusals that make the remaining checks meaningless (the input they read is not
#: usable); the pre-flight stops there instead of piling up follow-up errors.
_FATAL_CODES = ("authorization_incomplete", "authorization_mismatch",
                "invocation_incomplete", "path_escape")


# --------------------------------------------------------------------------- helpers
def _canonical(obj) -> bytes:
    """Canonical JSON bytes (sorted keys, compact separators, UTF-8)."""
    return json.dumps(obj, sort_keys=True, separators=(",", ":"),
                      ensure_ascii=False).encode("utf-8")


def _sha256_bytes(payload: bytes) -> str:
    return hashlib.sha256(payload).hexdigest()


def _sha256_file(path: Path) -> str:
    return _sha256_bytes(Path(path).read_bytes())


def _now() -> str:
    return datetime.now(timezone.utc).astimezone().isoformat(timespec="seconds")


def _refusal(code: str, detail: str) -> dict:
    return {"code": code, "detail": detail}


def _load_decide():
    """The decision layer (trusted sibling module)."""
    if str(KB_DIR) not in sys.path:
        sys.path.insert(0, str(KB_DIR))
    return importlib.import_module("decide")


def _load_action_store():
    """The action store (trusted sibling module)."""
    if str(HERE) not in sys.path:
        sys.path.insert(0, str(HERE))
    return importlib.import_module("action_store")


def _load_brief():
    """The snapshot reader of the fact layer (trusted sibling module)."""
    if str(KB_DIR) not in sys.path:
        sys.path.insert(0, str(KB_DIR))
    return importlib.import_module("brief")


def _resolve_inside(root: Path, relative: str) -> Path:
    """Resolve a repository-relative path and refuse to leave the repository."""
    candidate = Path(relative)
    if candidate.is_absolute():
        raise ValueError(f"{relative!r} is not a repository-relative path")
    resolved = (root / candidate).resolve()
    try:
        resolved.relative_to(root)
    except ValueError:
        raise ValueError(f"{relative!r} leaves the repository") from None
    return resolved


# --------------------------------------------------------------------------- events
def _action_index(events) -> dict:
    """Fold the audit trail into one record per action.

    The last event of an action carries its current state; the reservation event
    carries the authorizing kind (``decision``) and the use (``usage``).
    """
    index = {}
    for event in events or []:
        action_id = event.get("action_id")
        if not action_id:
            continue
        record = index.setdefault(action_id, {
            "action_id": action_id,
            "decision_id": event.get("decision_id"),
            "state": None,
            "decision": None,
            "usage": None,
            "at": event.get("at"),
        })
        if event.get("state"):
            record["state"] = event["state"]
        if event.get("at"):
            record["at"] = event["at"]
        detail = event.get("detail") or {}
        if isinstance(detail, dict):
            if event.get("kind") == "RESERVED":
                record["round_plan"] = detail.get("round_plan")
                record["task_id"] = detail.get("task_id")
            if detail.get("decision"):
                record["decision"] = detail["decision"]
            if detail.get("usage"):
                record["usage"] = detail["usage"]
    return index


def _today_utc(at: str) -> str:
    """The UTC day of an ISO instant (the quota window)."""
    try:
        return datetime.fromisoformat(str(at)).astimezone(timezone.utc).date().isoformat()
    except (TypeError, ValueError):
        return ""


# --------------------------------------------------------------------------- receipt
_ATTEMPT_PATTERNS = (
    re.compile(r"/attempts/([A-Za-z0-9_-]{6,})"),
    re.compile(r"\battempt[\s:_\-]*(?:id)?[\s:=\-]*([A-Za-z0-9_-]{6,})", re.IGNORECASE),
)


def _parse_receipt(text: str) -> dict:
    """Extract the attempt id from the CLI output.

    An output that carries no attempt id is an **unknown** receipt: the caller has to
    lock the action for verification, it may not assume success.
    """
    raw = text or ""
    try:
        data = json.loads(raw)
    except ValueError:
        data = None
    if isinstance(data, dict):
        for key in ("attempt_id", "attemptId", "attempt"):
            value = data.get(key)
            if isinstance(value, str) and value.strip():
                return {"attempt_id": value.strip(), "parsed": data}
    for pattern in _ATTEMPT_PATTERNS:
        match = pattern.search(raw)
        if match:
            return {"attempt_id": match.group(1), "parsed": None}
    return {"attempt_id": None, "parsed": None}


# --------------------------------------------------------------------------- CLI seam
def _resolve_cli(root: Path) -> list:
    """The official CLI argv prefix, taken from the kit record (never from argv)."""
    kit = Path(root) / KIT_FILE
    if not kit.is_file():
        raise ValueError(f"the kit record {KIT_FILE} is missing")
    data = json.loads(kit.read_text(encoding="utf-8"))
    cli = data.get("cli")
    if not isinstance(cli, list) or not cli or \
            not all(isinstance(part, str) and part for part in cli):
        raise ValueError(f"{KIT_FILE} carries no usable cli record")
    return list(cli)


def _run_cli(argv, timeout: float, cwd: Path) -> dict:
    """Run the official CLI.  The only place where an external process is started."""
    proc = subprocess.run([str(a) for a in argv], capture_output=True, text=True,
                          timeout=timeout, cwd=str(cwd))
    return {"returncode": proc.returncode, "stdout": proc.stdout or "",
            "stderr": proc.stderr or ""}


# --------------------------------------------------------------------------- checks
def _check_authorization_shape(ctx) -> list:
    """The authorization block must exist and carry every frozen field."""
    auth = ctx.get("auth") or {}
    block = auth.get("authorization")
    if not isinstance(block, dict):
        return [_refusal("authorization_incomplete",
                         "the decision layer returned no 'authorization' block")]
    problems = []
    for field in _AUTHORIZATION_FIELDS:
        if field not in block:
            problems.append(f"missing {field}")
    if problems:
        return [_refusal("authorization_incomplete", "; ".join(problems))]
    for field in ("decision_id", "task_id", "hypothesis_id", "plan_id"):
        if not isinstance(block[field], str) or not block[field]:
            problems.append(f"{field} is not a non-empty string")
    if block["decision"] not in ("RUN", "PILOT"):
        problems.append("decision is not RUN/PILOT")
    if block["purpose"] not in ("TRAIN", "SUBMIT"):
        problems.append("purpose is not TRAIN/SUBMIT")
    for field in ("budget_minutes", "plan_budget_minutes"):
        value = block[field]
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            problems.append(f"{field} is not a number")
    if problems:
        return [_refusal("authorization_incomplete", "; ".join(problems))]
    if block["decision_id"] != ctx["decision_id"]:
        return [_refusal("authorization_mismatch",
                         f"the authorization names {block['decision_id']!r}, "
                         f"{ctx['decision_id']!r} was requested")]
    return []


def _check_purpose_is_submit(ctx) -> list:
    """A submission needs its own authorization use."""
    block = (ctx.get("auth") or {}).get("authorization") or {}
    if block.get("purpose") != "SUBMIT":
        return [_refusal("purpose_not_submit",
                         f"the decision authorizes {block.get('purpose')!r}, a submission "
                         "needs the purpose SUBMIT")]
    return []


def _check_not_a_pilot(ctx) -> list:
    """R8-P: a pilot only screens, it may never submit."""
    block = (ctx.get("auth") or {}).get("authorization") or {}
    if block.get("decision") != "RUN":
        return [_refusal("pilot_cannot_submit",
                         f"the decision is {block.get('decision')!r}; only a formal RUN "
                         "may submit (a PILOT is screening only)")]
    return []


def _check_invocation_shape(ctx) -> list:
    """The frozen invocation must bind everything the submission rests on."""
    invocation = ctx.get("invocation") or {}
    problems = []
    for key in ("challenge", "challenge_version", "submission", "program", "moves",
                "evaluation", "basis"):
        if key not in invocation:
            problems.append(f"missing {key}")
    if problems:
        return [_refusal("invocation_incomplete", "; ".join(problems))]
    for key in ("submission", "program"):
        spec = invocation[key]
        if not isinstance(spec, dict) or "path" not in spec or "sha256" not in spec:
            problems.append(f"{key} needs a path and a sha256")
    moves = invocation["moves"]
    if not isinstance(moves, list) or not moves:
        problems.append("moves must be a non-empty list")
    else:
        for move in moves:
            if not isinstance(move, dict):
                problems.append("a move is not an object")
                break
            for key in ("nodes", "file", "sha256", "binary", "binary_sha256", "pin"):
                if key not in move:
                    problems.append(f"a move has no {key!r}")
                    break
            nodes = move.get("nodes")
            if not isinstance(nodes, list) or not nodes or \
                    not all(isinstance(node, str) and node for node in nodes):
                problems.append("a move needs a non-empty list of nodes")
                break
    evaluation = invocation["evaluation"]
    if not isinstance(evaluation, dict):
        problems.append("evaluation must be an object")
    else:
        for key in ("protocol", "protocol_sha256", "panels"):
            if key not in evaluation:
                problems.append(f"evaluation has no {key!r}")
        panels = evaluation.get("panels")
        if not isinstance(panels, list) or not panels:
            problems.append("evaluation.panels must be a non-empty list")
        else:
            for panel in panels:
                if not isinstance(panel, dict) or \
                        not {"role", "path", "sha256"} <= set(panel):
                    problems.append("an evaluation panel needs role, path and sha256")
                    break
    basis = invocation["basis"]
    if not isinstance(basis, dict) or not basis.get("action_id"):
        problems.append("basis needs an action_id")
    visibility = invocation.get("visibility", "private")
    if visibility not in ("private", "public"):
        problems.append("visibility must be private or public")
    if problems:
        return [_refusal("invocation_incomplete", "; ".join(problems))]
    return []


def _check_paths_inside_root(ctx) -> list:
    """Every declared path must stay inside the repository."""
    invocation = ctx["invocation"]
    relatives = [invocation["submission"]["path"], invocation["program"]["path"]]
    for move in invocation["moves"]:
        relatives.append(move["file"])
        relatives.append(move["binary"])
    for panel in invocation["evaluation"]["panels"]:
        relatives.append(panel["path"])
    problems = []
    for relative in relatives:
        try:
            _resolve_inside(ctx["root"], relative)
        except ValueError as exc:
            problems.append(str(exc))
    if problems:
        return [_refusal("path_escape", "; ".join(problems))]
    return []


def _check_artifact_digests(ctx) -> list:
    """The artifacts must still be the bytes the decision froze."""
    invocation = ctx["invocation"]
    problems = []
    targets = [(invocation["submission"]["path"], invocation["submission"]["sha256"],
                "submission"),
               (invocation["program"]["path"], invocation["program"]["sha256"], "program")]
    for move in invocation["moves"]:
        targets.append((move["file"], move["sha256"], f"move {move['file']}"))
        targets.append((move["binary"], move["binary_sha256"], f"move binary {move['binary']}"))
    for panel in invocation["evaluation"]["panels"]:
        targets.append((panel["path"], panel["sha256"], f"panel {panel['role']}"))
    for relative, expected, label in targets:
        try:
            path = _resolve_inside(ctx["root"], relative)
        except ValueError as exc:
            problems.append(str(exc))
            continue
        if not path.is_file():
            problems.append(f"{label}: {relative} is missing")
            continue
        actual = _sha256_file(path)
        if actual != expected:
            problems.append(f"{label}: {relative} hashes to {actual}, the decision "
                            f"freezes {expected}")
    protocol = invocation["evaluation"]["protocol"]
    declared = invocation["evaluation"]["protocol_sha256"]
    actual = _sha256_bytes(_canonical(protocol))
    if actual != declared:
        problems.append(f"protocol: hashes to {actual}, the decision freezes {declared}")
    if problems:
        return [_refusal("artifact_digest_mismatch", "; ".join(problems))]
    return []


def _check_submission_binding(ctx) -> list:
    """The submission file must be the one the decision names."""
    invocation = ctx["invocation"]
    problems = []
    path = _resolve_inside(ctx["root"], invocation["submission"]["path"])
    try:
        submission = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        return [_refusal("submission_unreadable", str(exc))]
    if not isinstance(submission, dict):
        return [_refusal("submission_unreadable", "the submission file is not an object")]
    if submission.get("format") != "duck-strategy/1":
        problems.append(f"the submission format is {submission.get('format')!r}")
    challenge = submission.get("challenge")
    if not isinstance(challenge, dict) or \
            challenge.get("id") != invocation["challenge"] or \
            challenge.get("version") != invocation["challenge_version"]:
        problems.append(f"the submission names the challenge {challenge!r}, the decision "
                        f"freezes {invocation['challenge']!r} "
                        f"v{invocation['challenge_version']}")
    program_name = Path(invocation["program"]["path"]).name
    if submission.get("program") != program_name:
        problems.append(f"the submission binds the program {submission.get('program')!r}, "
                        f"the decision freezes {program_name!r}")
    moves = submission.get("moves")
    if not isinstance(moves, list) or len(moves) != len(invocation["moves"]):
        problems.append("the submission does not carry the frozen number of moves")
    else:
        by_node = {}
        for frozen in invocation["moves"]:
            for node in frozen["nodes"]:
                by_node[node] = frozen
        for move in moves:
            if not isinstance(move, dict):
                problems.append("a submission move is not an object")
                break
            nodes = move.get("nodes")
            nodes = list(nodes) if isinstance(nodes, list) else [move.get("node")]
            frozen = None
            for node in nodes:
                if node in by_node:
                    frozen = by_node[node]
                    break
            if frozen is None:
                problems.append(f"the submission carries the unknown node(s) {nodes!r}")
                break
            if move.get("pin") != frozen["pin"]:
                problems.append(f"the submission pins the node(s) {nodes!r} as "
                                f"{move.get('pin')!r}, the decision freezes "
                                f"{frozen['pin']!r}")
            if Path(str(move.get("move"))).name != Path(frozen["file"]).name:
                problems.append(f"the submission binds the move file {move.get('move')!r}, "
                                f"the decision freezes {frozen['file']!r}")
    if problems:
        return [_refusal("submission_binding_mismatch", "; ".join(problems))]
    return []


def _check_move_binary_digest(ctx) -> list:
    """The executed pin must be the pin of the binary that is actually there.

    This is the "weights were swapped next to the file" check: the pin is the digest
    of the move binary, so a replaced binary no longer matches its pin.
    """
    problems = []
    for move in ctx["invocation"]["moves"]:
        binary = _resolve_inside(ctx["root"], move["binary"])
        if not binary.is_file():
            problems.append(f"the move binary {move['binary']} is missing")
            continue
        digest = _sha256_file(binary)
        if digest != move["binary_sha256"]:
            problems.append(f"the move binary {move['binary']} hashes to {digest}, the "
                            f"decision freezes {move['binary_sha256']}")
            continue
        expected_pin = "mv_" + digest[:12]
        if move["pin"] != expected_pin:
            problems.append(f"the move binary {move['binary']} carries the pin "
                            f"{move['pin']!r}, its own digest gives {expected_pin!r}")
    if problems:
        return [_refusal("pin_mismatch", "; ".join(problems))]
    return []


def _check_evaluation(ctx) -> list:
    """Re-evaluate the panels against the frozen protocol and require a pass."""
    panel_evidence = _load_panel_evidence()
    invocation = ctx["invocation"]
    evaluation = invocation["evaluation"]
    panels = []
    for spec in evaluation["panels"]:
        path = _resolve_inside(ctx["root"], spec["path"])
        try:
            panel = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, ValueError) as exc:
            return [_refusal("panel_unreadable", f"{spec['path']}: {exc}")]
        if not isinstance(panel, dict):
            return [_refusal("panel_unreadable", f"{spec['path']}: not an object")]
        panel["role"] = spec["role"]
        panels.append(panel)
    report = panel_evidence.evaluate_panels(evaluation["protocol"], panels)
    ctx["evaluation"] = report
    if report["status"] != "OK":
        codes = ", ".join(sorted({item["code"] for item in report["refusals"]}))
        return [_refusal("evaluation_refused", f"the independent evaluation refused the "
                                               f"panels: {codes}")]
    if report.get("verdict") != "PASS":
        return [_refusal("evaluation_not_passed",
                         f"the frozen gate does not pass (mean delta "
                         f"{report.get('mean_delta')!r}, verdict {report.get('verdict')!r})")]
    return []


def _check_basis_settled(ctx) -> list:
    """The submission must rest on a settled formal run."""
    basis = ctx["invocation"]["basis"]
    actions = ctx["actions"]
    record = actions.get(basis["action_id"])
    if record is None:
        return [_refusal("basis_not_found",
                         f"the cited training action {basis['action_id']!r} is not in the "
                         "audit trail")]
    problems = []
    if record.get("decision") != "RUN":
        problems.append(f"the cited action is a {record.get('decision')!r}")
    if record.get("usage") != "TRAIN":
        problems.append(f"the cited action has the use {record.get('usage')!r}")
    if record.get("state") != "SETTLED":
        problems.append(f"the cited action is {record.get('state')!r}, not SETTLED")
    if not basis.get("decision_id") or record.get("decision_id") != basis["decision_id"]:
        problems.append(f"the cited action belongs to {record.get('decision_id')!r}")
    if problems:
        return [_refusal("basis_not_settled", "; ".join(problems))]
    # Only the reservation predates training. Never read the target from the
    # later submission decision or from a self-reported settlement.
    invocation = ctx["invocation"]
    plan = record.get("round_plan")
    protocol = invocation["evaluation"]["protocol"]
    report = ctx.get("evaluation")
    if not report or report.get("verdict") != "PASS":
        return [_refusal("round_plan_mismatch", "no passing independent evaluation")]
    challenge, version = invocation["challenge"], invocation["challenge_version"]
    task = f"TASK:duckbench:{challenge}:v{version}"
    if (record.get("task_id") != task or ctx["auth"]["authorization"]["task_id"] != task
            or protocol["challenge"] != {"id": challenge, "version": version}
            or not isinstance(plan, dict) or plan.get("metric") != "best_k_s"
            or plan.get("direction") != "lower"):
        return [_refusal("round_plan_mismatch", "missing preregistration, wrong task or unsupported metric")]
    if (set(plan["confirm_seeds"]) != set(protocol["pool"]["seeds"])
            or plan["best_k"] != protocol["best_k"] or plan["dnf_s"] != protocol["dnf_s"]
            or plan["control"] != protocol["roles"]["reference"]["expected_pin"]
            or protocol["roles"]["candidate"]["expected_pin"] not in
               {move["pin"] for move in invocation["moves"]}):
        return [_refusal("round_plan_mismatch", "panel, scoring rule or executed policy differs")]
    if not -report["best_k_delta"] >= plan["min_gain"] > 0:
        return [_refusal("round_plan_mismatch", "paired panel misses the preregistered best-k gain")]
    return []


def _check_no_prior_attempt(ctx) -> list:
    """One decision, one action: a used or locked decision is never re-submitted."""
    records = [record for record in ctx["actions"].values()
               if record.get("decision_id") == ctx["decision_id"]]
    if not records:
        return []
    record = records[-1]
    state = record.get("state")
    if state in NON_TERMINAL_STATES:
        return [_refusal("receipt_locked",
                         f"the action {record['action_id']!r} of this decision is {state!r}; "
                         "an unknown receipt is verified, never retried")]
    return [_refusal("already_submitted",
                     f"the decision was already submitted (action {record['action_id']!r}, "
                     f"{state!r})")]


def _check_submission_in_flight(ctx) -> list:
    """No other submission may be in flight."""
    in_flight = []
    for record in ctx["actions"].values():
        if record.get("usage") != "SUBMIT":
            continue
        if record.get("decision_id") == ctx["decision_id"]:
            continue
        if record.get("state") in NON_TERMINAL_STATES:
            in_flight.append(f"{record['action_id']} ({record.get('state')})")
    if in_flight:
        return [_refusal("submission_in_flight",
                         "another submission is in flight: " + ", ".join(sorted(in_flight)))]
    return []


def _check_quota(ctx) -> list:
    """The owner's daily submission quota must not be exhausted."""
    policy = ctx.get("policy")
    if not isinstance(policy, dict):
        return [_refusal("owner_policy_missing",
                         "the owner-side submission policy is missing")]
    limit = policy.get("daily_submit_limit")
    if isinstance(limit, bool) or not isinstance(limit, int) or limit < 1:
        return [_refusal("quota_limit_missing",
                         "the owner policy states no usable daily_submit_limit")]
    today = datetime.now(timezone.utc).date().isoformat()
    used = 0
    for record in ctx["actions"].values():
        if record.get("usage") != "SUBMIT" or record.get("state") != "SETTLED":
            continue
        if _today_utc(record.get("at")) == today:
            used += 1
    if used >= limit:
        return [_refusal("quota_exhausted",
                         f"{used} of {limit} submissions of {today} are already settled")]
    ctx["quota"] = {"limit": limit, "used": used}
    return []


def _check_publication_approval(ctx) -> list:
    """Publication needs its own owner approval; without it nothing is published."""
    invocation = ctx["invocation"]
    policy = ctx.get("policy") or {}
    approvals = policy.get("approvals")
    approvals = approvals if isinstance(approvals, dict) else {}
    entry = approvals.get(ctx["decision_id"])
    entry = entry if isinstance(entry, dict) else {}
    problems = []
    visibility = invocation.get("visibility", "private")
    if visibility == "public" and not entry.get("public"):
        problems.append("a public duckscript needs the owner's public approval")
    if invocation.get("publish_weights") and not entry.get("publish_weights"):
        problems.append("publishing the weights needs the owner's own approval")
    if problems:
        return [_refusal("publication_not_approved", "; ".join(problems))]
    return []


#: The named pre-flight checks.  The order is the order of execution.
CHECKS = {
    "authorization_shape": _check_authorization_shape,
    "purpose_is_submit": _check_purpose_is_submit,
    "not_a_pilot": _check_not_a_pilot,
    "invocation_shape": _check_invocation_shape,
    "paths_inside_root": _check_paths_inside_root,
    "artifact_digests": _check_artifact_digests,
    "submission_binding": _check_submission_binding,
    "move_binary_digest": _check_move_binary_digest,
    "evaluation": _check_evaluation,
    "basis_settled": _check_basis_settled,
    "no_prior_attempt": _check_no_prior_attempt,
    "submission_in_flight": _check_submission_in_flight,
    "quota": _check_quota,
    "publication_approval": _check_publication_approval,
}


def _load_panel_evidence():
    if str(HERE) not in sys.path:
        sys.path.insert(0, str(HERE))
    return importlib.import_module("panel_evidence")


# --------------------------------------------------------------------------- entry point
def _planned_argv(root: Path, invocation: dict, cli: list) -> list:
    """The fixed argv of the official submit call.

    There is no free pass-through: the challenge and the submission file come from the
    frozen decision, and the only flags are the two visibility flags the owner's
    approval allows.
    """
    submission_path = str(_resolve_inside(root, invocation["submission"]["path"]))
    argv = list(cli) + ["submit", invocation["challenge"], submission_path]
    if invocation.get("visibility", "private") == "private":
        argv.append("--private")
    if invocation.get("publish_weights"):
        argv.append("--publish-weights")
    return argv


def submit(root: Path, decision_id: str, execute: bool = False) -> dict:
    """Pre-flight (and, with ``execute``, perform) one controlled submission.

    The pre-flight never calls the official CLI; the report's ``external_calls`` is
    ``0`` for every pre-flight.  With ``execute`` the CLI is called exactly once with
    the fixed argv, and an unknown receipt locks the action instead of retrying.
    """
    root = Path(root).resolve()
    report = {
        "status": "REFUSED",
        "decision_id": decision_id,
        "checked_at": _now(),
        "checks": [],
        "refusals": [],
        "external_calls": 0,
        "argv": [],
        "action_id": None,
        "receipt": None,
        "evaluation": None,
        "visibility": None,
    }
    ctx = {
        "root": root,
        "decision_id": decision_id,
        "entity": None,
        "invocation": {},
        "auth": {},
        "actions": {},
        "policy": {},
        "evaluation": None,
    }

    decide = _load_decide()
    action_store = _load_action_store()
    brief = _load_brief()

    # 1. the frozen decision --------------------------------------------------
    try:
        snapshot = brief.snapshot(root)
    except Exception as exc:
        report["refusals"].append(_refusal("snapshot_error",
                                            f"{type(exc).__name__}: {exc}"))
        return report
    if snapshot.get("query_status") != "OK":
        report["refusals"].append(_refusal("snapshot_error",
                                            str((snapshot.get("error") or {}).get("code"))))
        return report
    entity = (snapshot.get("entities") or {}).get(decision_id)
    if not isinstance(entity, dict):
        report["refusals"].append(_refusal("decision_not_found",
                                            f"{decision_id!r} is not in the graph"))
        return report
    ctx["entity"] = entity
    invocation = (entity.get("data") or {}).get("invocation")
    if not isinstance(invocation, dict):
        report["refusals"].append(_refusal("invocation_incomplete",
                                            "the frozen decision carries no invocation"))
        return report
    ctx["invocation"] = invocation

    # 2. the permission is recomputed, never remembered -----------------------
    try:
        ctx["auth"] = decide.verify(root, decision_id, invocation)
    except Exception as exc:
        reason = getattr(exc, "reason", "denied")
        report["refusals"].append(_refusal("decision_denied",
                                            f"{reason}: {exc}"))
        return report

    # 3. the audit trail and the owner policy ---------------------------------
    try:
        ctx["actions"] = _action_index(action_store.events(root))
    except Exception as exc:
        report["refusals"].append(_refusal("authorization_unavailable",
                                            f"{type(exc).__name__}: {exc}"))
        return report
    try:
        policy_path = Path(action_store.authorization_dir()) / OWNER_POLICY_FILE
        ctx["policy"] = json.loads(policy_path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        ctx["policy"] = {}
    except Exception as exc:
        report["refusals"].append(_refusal("owner_policy_unreadable",
                                            f"{type(exc).__name__}: {exc}"))
        return report

    # 4. the pre-flight checks (no external call happens here) ----------------
    for name, check in CHECKS.items():
        report["checks"].append(name)
        try:
            found = check(ctx)
        except Exception as exc:
            found = [_refusal("check_error", f"{name}: {type(exc).__name__}: {exc}")]
        if found:
            report["refusals"].extend(found)
            if any(item["code"] in _FATAL_CODES for item in found):
                # the input the later checks read is not usable; stopping keeps the
                # report honest instead of piling up follow-up errors
                break
    report["evaluation"] = ctx.get("evaluation")
    report["visibility"] = invocation.get("visibility", "private")

    if report["refusals"]:
        report["status"] = "REFUSED"
        return report

    # 5. the fixed argv -------------------------------------------------------
    try:
        cli = _resolve_cli(root)
        report["argv"] = _planned_argv(root, invocation, cli)
    except (OSError, ValueError) as exc:
        report["refusals"].append(_refusal("cli_unavailable", str(exc)))
        report["status"] = "REFUSED"
        return report

    if not execute:
        report["status"] = "PRECHECK_OK"
        return report

    # 6. the permit ------------------------------------------------------------
    try:
        action_id = action_store.reserve(root, decision_id, invocation)
    except Exception as exc:
        report["refusals"].append(_refusal("permit_denied",
                                            f"{getattr(exc, 'reason', 'denied')}: {exc}"))
        report["status"] = "REFUSED"
        return report
    report["action_id"] = action_id
    try:
        action_store.record(action_id, "STARTED",
                            {"stage": "submit", "argv": report["argv"]})
    except Exception:
        pass  # the state stays RESERVED; the receipt below still decides the outcome

    # 7. the in-flight check, repeated after the permit was taken -------------
    try:
        ctx["actions"] = _action_index(action_store.events(root))
    except Exception:
        ctx["actions"] = {}
    in_flight = CHECKS["submission_in_flight"](ctx)
    if in_flight:
        report["refusals"].extend(in_flight)
        report["status"] = "REFUSED"
        try:
            action_store.record(action_id, "VOID",
                                {"stage": "submit", "reason": in_flight[0]["detail"]})
        except Exception:
            pass
        return report

    # 8. the one external call ------------------------------------------------
    report["external_calls"] += 1
    try:
        outcome = _run_cli(report["argv"], CLI_TIMEOUT_S, root)
    except subprocess.TimeoutExpired as exc:
        partial = exc.stdout or ""
        if isinstance(partial, bytes):
            partial = partial.decode("utf-8", "replace")
        receipt = _parse_receipt(partial)
        report["receipt"] = {"status": "UNKNOWN_TIMEOUT", "attempt_id": receipt["attempt_id"]}
        if receipt["attempt_id"]:
            # look the receipt up -- never submit a second time
            report["external_calls"] += 1
            lookup = _run_cli(list(cli) + ["result", receipt["attempt_id"]], CLI_TIMEOUT_S, root)
            report["receipt"]["lookup"] = {
                "returncode": lookup["returncode"],
                "attempt_id": receipt["attempt_id"],
                "stdout": lookup["stdout"][:2000],
            }
        report["status"] = "RECEIPT_UNKNOWN"
        try:
            action_store.record(action_id, "PENDING_VERIFY",
                                {"stage": "submit", "reason": "the receipt is unknown; "
                                                            "the action is locked, not retried"})
        except Exception:
            pass
        return report

    receipt = _parse_receipt(outcome["stdout"])
    attempt_id = receipt["attempt_id"]
    if outcome["returncode"] == 0 and attempt_id:
        report["receipt"] = {"status": "CONFIRMED", "attempt_id": attempt_id}
        report["status"] = "SUBMITTED"
        try:
            action_store.record(action_id, "PENDING_SETTLEMENT",
                                {"stage": "submit", "attempt_id": attempt_id})
        except Exception:
            pass
        return report
    if outcome["returncode"] != 0:
        report["receipt"] = {"status": "FAILED", "attempt_id": attempt_id,
                             "returncode": outcome["returncode"],
                             "stderr": (outcome["stderr"] or "")[:2000]}
        report["status"] = "FAILED"
        try:
            action_store.record(action_id, "PENDING_SETTLEMENT",
                                {"stage": "submit", "returncode": outcome["returncode"],
                                 "attempt_id": attempt_id})
        except Exception:
            pass
        return report
    # exit code 0 but no attempt id: the outcome is unknown -- lock, do not retry
    report["receipt"] = {"status": "UNKNOWN", "attempt_id": None,
                         "stdout": (outcome["stdout"] or "")[:2000]}
    report["status"] = "RECEIPT_UNKNOWN"
    try:
        action_store.record(action_id, "PENDING_VERIFY",
                            {"stage": "submit", "reason": "the CLI exited 0 without an "
                                                        "attempt id; the action is locked"})
    except Exception:
        pass
    return report


# --------------------------------------------------------------------------- CLI
def main(argv=None) -> int:
    """The controlled entry point.  Only three flags exist; nothing is passed through."""
    import argparse

    ap = argparse.ArgumentParser(
        description="pre-flight (and with --execute perform) one controlled submission")
    ap.add_argument("--decision-id", required=True, help="the frozen submission decision")
    ap.add_argument("--execute", action="store_true",
                    help="actually submit (the default only checks)")
    ap.add_argument("--report", help="write the JSON report to this path")
    args = ap.parse_args(argv)

    report = submit(Path(__file__).resolve().parents[2], args.decision_id, args.execute)
    text = json.dumps(report, indent=2, sort_keys=True, ensure_ascii=False)
    if args.report:
        Path(args.report).write_text(text + "\n", encoding="utf-8")
    print(text)
    return 0 if report["status"] in ("PRECHECK_OK", "SUBMITTED") else 1


if __name__ == "__main__":
    raise SystemExit(main())
