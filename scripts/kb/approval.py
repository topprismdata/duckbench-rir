#!/usr/bin/env python3.12
"""Owner-provisioned approval trust for controlled exceptions (R8-P).

Design: docs/specs/2026-12-12-graph-decisions-design.md §3 (R8-P) and
sop-package/rules/R8P-screening-pilot.yaml.

Why this module exists
----------------------
A screening pilot is the ONLY way to spend budget without qualified evidence.
The design therefore demands four things that a request must not be able to
fake:

  1. an independent approver -- the approver is not the decision owner;
  2. a trusted public key -- the key comes from a registry the project owner
     provisioned OUTSIDE every worktree, never from the request;
  3. a purpose namespace -- an approval signed for one purpose must not be
     replayed for another (the sshsig namespace carries the purpose);
  4. a validity window -- an expired approval is not an approval.

The trust root is the project owner's account home, resolved through ``pwd``
(the account database), NOT through ``$HOME`` from the environment and NOT
through an argument: a caller that could point the trust root somewhere else
could approve its own exception.

    <account home>/.local/state/duckbench-rir/graph-decisions/
        trusted-signers.json     the owner's registry (signer -> key + purposes)
        keys/<signer>.pub        the owner's public keys
        pilot-ledger.jsonl       consumed screening pilots (quota + budget)

A missing state directory is a refusal, never an invitation to create one:
this module never writes into a worktree and never bootstraps an authorization
domain.  Tests patch ``state_dir`` to an isolated temporary directory.

The signature format is the OpenSSH detached signature (PROTOCOL.sshsig):
the signed object is the frozen authorization content WITHOUT the signature
itself, the namespace is the purpose, and verification is delegated to
``ssh-keygen -Y verify`` (the message is fed on stdin, as upstream OpenSSH
reads it).
"""
from __future__ import annotations

import hashlib
import json
import os
import shutil
import subprocess
import tempfile
from datetime import datetime, timezone
from pathlib import Path

SCHEME = "graph-decisions/approval/1"

#: location of the owner-provisioned authorization state, relative to the
#: account home.  Deliberately outside every worktree: two worktrees of the
#: same project must share one authorization domain.
STATE_SUBDIR = Path(".local/state/duckbench-rir/graph-decisions")

#: the owner's registry of trusted signers (inside the state directory).
TRUSTED_SIGNERS_FILE = "trusted-signers.json"

#: the ledger of consumed screening pilots (inside the state directory).
PILOT_LEDGER_FILE = "pilot-ledger.jsonl"

class ApprovalDenied(Exception):
    """An approval could not be established.  Never swallowed by callers."""

    def __init__(self, reason: str, detail: str = ""):
        super().__init__(reason if not detail else f"{reason}: {detail}")
        self.reason = reason
        self.detail = detail


# ---------------------------------------------------------------------------
# canonical helpers (same convention as the rest of scripts/kb)
# ---------------------------------------------------------------------------
def canonical_json(obj) -> str:
    return json.dumps(obj, sort_keys=True, ensure_ascii=False,
                      separators=(",", ":"), allow_nan=False)


def canonical_sha256(obj) -> str:
    return hashlib.sha256(canonical_json(obj).encode("utf-8")).hexdigest()


def parse_instant(value):
    """offset-bearing instant -> aware datetime; None when unknown."""
    if not isinstance(value, str) or not value.strip():
        return None
    raw = value.strip()
    if raw.endswith("Z"):
        raw = raw[:-1] + "+00:00"
    try:
        dt = datetime.fromisoformat(raw)
    except ValueError:
        return None
    return dt if dt.tzinfo is not None else None


def now_utc() -> datetime:
    return datetime.now(timezone.utc)


# ---------------------------------------------------------------------------
# the owner-provisioned trust root
# ---------------------------------------------------------------------------
def account_home() -> Path:
    """the account home from the account database (``pwd``), never ``$HOME``."""
    import pwd
    return Path(pwd.getpwuid(os.getuid()).pw_dir)


def state_dir() -> Path:
    """the shared authorization state directory (owner-provisioned)."""
    return account_home() / STATE_SUBDIR


def _require_state_dir(state=None) -> Path:
    root = Path(state) if state is not None else state_dir()
    if not root.is_dir():
        raise ApprovalDenied(
            "authorization_state_missing",
            f"{root} does not exist; the owner must provision the shared "
            "authorization state (this module never creates it)")
    return root


def trusted_signers(state=None) -> dict:
    """the owner's registry: signer name -> {public_key_file, purposes, ...}."""
    root = _require_state_dir(state)
    path = root / TRUSTED_SIGNERS_FILE
    if not path.is_file():
        raise ApprovalDenied(
            "no_trusted_signer_registry",
            f"{path} is missing; without a trusted key the exception is not open")
    try:
        doc = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ApprovalDenied("trusted_signer_registry_unreadable", str(exc)) from exc
    signers = doc.get("signers") if isinstance(doc, dict) else None
    if not isinstance(signers, dict):
        raise ApprovalDenied("trusted_signer_registry_malformed",
                             "the registry has no 'signers' object")
    return signers


def _trusted_key_line(root: Path, entry: dict, principal: str) -> str:
    """the allowed_signers line for the trusted key of one signer."""
    rel = entry.get("public_key_file")
    if not isinstance(rel, str) or not rel.strip():
        raise ApprovalDenied("trusted_key_not_declared",
                             "the registry entry names no public_key_file")
    key_path = (root / rel).resolve()
    try:
        key_path.relative_to(root.resolve())
    except ValueError:
        raise ApprovalDenied("trusted_key_outside_state",
                             f"{rel} escapes the authorization state directory") from None
    if not key_path.is_file():
        raise ApprovalDenied("no_trusted_public_key",
                             f"the trusted public key {key_path} does not exist")
    for line in key_path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        parts = line.split()
        if len(parts) < 2:
            continue
        return f"{principal} {parts[0]} {parts[1]}"  # principal + keytype + keydata
    raise ApprovalDenied("trusted_key_malformed",
                         f"{key_path} holds no OpenSSH public key line")


# ---------------------------------------------------------------------------
# signature verification
# ---------------------------------------------------------------------------
def verify_signature(payload: bytes, signer: str, purpose: str,
                     signature: Path) -> None:
    """Verify a detached OpenSSH signature over ``payload``.

    payload   the frozen authorization content, WITHOUT the signature itself
    signer    the trusted signer's name (looked up in the owner's registry)
    purpose   the purpose namespace the signature must belong to
    signature path of the armored detached signature

    Raises ApprovalDenied when the approval cannot be established.  The
    request never chooses the trust source: the key comes from the owner's
    registry, the namespace comes from the caller's purpose, and the message
    is the exact payload.
    """
    if not isinstance(payload, (bytes, bytearray)):
        raise ApprovalDenied("payload_not_bytes", type(payload).__name__)
    if not isinstance(signer, str) or not signer.strip():
        raise ApprovalDenied("signer_not_declared", "no signer named")
    if not isinstance(purpose, str) or not purpose.strip():
        raise ApprovalDenied("purpose_not_declared", "no purpose namespace named")
    if purpose.strip() == "":
        raise ApprovalDenied("purpose_namespace_empty",
                             "the sshsig namespace must not be empty")
    signer = signer.strip()
    purpose = purpose.strip()

    root = _require_state_dir()
    signers = trusted_signers(root)
    entry = signers.get(signer)
    if not isinstance(entry, dict):
        raise ApprovalDenied("signer_not_trusted",
                             f"{signer} is not in the owner's trusted signer registry")
    purposes = entry.get("purposes")
    if not isinstance(purposes, list) or purpose not in purposes:
        raise ApprovalDenied(
            "purpose_not_trusted_for_signer",
            f"{signer} is not trusted for the purpose {purpose!r} "
            f"(trusted purposes: {sorted(purposes) if isinstance(purposes, list) else purposes})")

    signature = Path(signature)
    if not signature.is_file():
        raise ApprovalDenied("signature_missing", f"{signature} does not exist")
    tool = shutil.which("ssh-keygen")
    if not tool:
        raise ApprovalDenied("no_signature_tool",
                             "ssh-keygen is not available; signatures cannot be verified")

    allowed_line = _trusted_key_line(root, entry, signer)
    with tempfile.TemporaryDirectory(prefix="approval-") as tmp:
        tmpdir = Path(tmp)
        allowed = tmpdir / "allowed_signers"
        allowed.write_text(allowed_line + "\n", encoding="utf-8")
        message = tmpdir / "message"
        message.write_bytes(bytes(payload))
        with open(message, "rb") as stdin:
            proc = subprocess.run(
                [tool, "-Y", "verify", "-f", str(allowed), "-I", signer,
                 "-n", purpose, "-s", str(signature)],
                stdin=stdin, capture_output=True, text=True)
    if proc.returncode != 0:
        detail = (proc.stderr or proc.stdout or "").strip().splitlines()
        raise ApprovalDenied(
            "signature_verification_failed",
            f"{signer} / {purpose}: " + (detail[-1] if detail else "no diagnostic"))

    _check_validity(payload)


def _check_validity(payload: bytes) -> None:
    """an approval carries its own expiry; an expired approval is not one."""
    try:
        doc = json.loads(payload.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError):
        return  # not a structured approval: the caller checks its own fields
    if not isinstance(doc, dict):
        return
    valid_until = doc.get("valid_until")
    if valid_until is None:
        return
    dt = parse_instant(valid_until)
    if dt is None:
        raise ApprovalDenied("approval_validity_unknown",
                             "valid_until is not an offset-bearing instant")
    if now_utc() > dt:
        raise ApprovalDenied("approval_expired", f"valid_until {valid_until} has passed")


# ---------------------------------------------------------------------------
# pilot quota ledger (shared across worktrees, owner-provisioned)
# ---------------------------------------------------------------------------
def pilot_identity(request: dict) -> dict:
    """the canonical identity of a screening pilot.

    The identity is the PLAN + the canonical hypothesis identity + the
    mechanism + the task + the control.  A pilot that renumbers itself
    ("H-R2 pilot 2") keeps the same identity and therefore does not buy a
    second pilot.
    """
    def field(name):
        value = request.get(name)
        return value.strip() if isinstance(value, str) else ""

    return {
        "plan_id": field("plan_id"),
        "canonical_hypothesis_id": field("canonical_hypothesis_id") or field("hypothesis_id"),
        "mechanism": field("mechanism"),
        "task": field("task"),
        "control": field("control"),
    }


def pilot_ledger_path(state=None) -> Path:
    root = _require_state_dir(state)
    return root / PILOT_LEDGER_FILE


def pilot_consumptions(state=None) -> list[dict]:
    """every recorded pilot consumption (empty when nothing was consumed)."""
    path = pilot_ledger_path(state)
    if not path.is_file():
        return []
    out = []
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            row = json.loads(line)
        except json.JSONDecodeError:
            continue
        if isinstance(row, dict):
            out.append(row)
    return out


def record_pilot_consumption(entry: dict, state=None) -> dict:
    """append one pilot consumption to the shared ledger (idempotent by digest)."""
    if not isinstance(entry, dict):
        raise ApprovalDenied("pilot_entry_not_a_dict", type(entry).__name__)
    if not entry.get("identity"):
        raise ApprovalDenied("pilot_entry_without_identity",
                             "a consumption record must carry its identity")
    path = pilot_ledger_path(state)
    digest = canonical_sha256(entry)
    for row in pilot_consumptions(state):
        if row.get("digest") == digest:
            return row
    record = dict(entry)
    record["digest"] = digest
    record.setdefault("consumed_at", now_utc().isoformat())
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "a", encoding="utf-8") as fh:
        fh.write(canonical_json(record) + "\n")
    return record
