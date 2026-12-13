#!/usr/bin/env python3
"""The gate in front of the real training entry point.

Task 5 of ``docs/plans/2026-12-12-graph-decisions.md`` (design §38, §43, §45).

What this module is
-------------------
``duck-rl/train.py`` is the only entry point that trains.  This module is the gate in
front of it.  It answers one question -- *may this training start, and with which
configuration?* -- and it answers it **before** anything happens.  The order is fixed:

    the help text (nothing starts, nothing is charged)
      -> the decision is verified and the permit occupied
      -> the budget record (``budget.begin``)
      -> the old run directory moves aside
      -> the learner starts
      -> the site announcement

A refusal at any of those points starts nothing: no learning, no directory move, no
announcement, no budget record.  A refusal **after** the permit was occupied keeps the
accounting: the permit is settled honestly (``VOID`` when it is proven that nothing
started), never rolled back to look as if it never happened.

The two axes (frozen, ``shared-interfaces.md``)
----------------------------------------------
``decision`` is the authorizing kind (``RUN`` / ``PILOT``); ``purpose`` is the use
(``TRAIN`` / ``SUBMIT``).  A training needs a ``TRAIN`` purpose -- a decision that was
made to submit something never trains.  ``budget_minutes`` is the minutes this action
may consume; the run may use less (the budget deadline shortens a run), never more.

Parent and child
----------------
``--detach`` runs the training in its own session.  The parent occupies the permit
**once** and hands the child a single-use credential through a **private pipe** (never
the command line, never the environment).  The child claims the credential
(``handoff``) and then re-verifies the decision **by itself** (``decide.verify``, a
read-only path): it trusts neither the environment nor the parent's word.  One action,
one permit, two processes -- a second claim is refused.

The bound facts
---------------
A Decision freezes an *invocation*; this module builds that invocation from the command
line and the local inputs, and re-checks it against the live run before the learner
starts.  The facts are **content identities** (the sha256 of the bytes), never file
names: a run directory that moves aside (``--resume``'s checkpoint is repointed into the
``.old-`` directory by the parent) keeps exactly the same facts.  Every fact is read
twice -- once here, before the permit is occupied, and once in the live run, before the
learner starts -- and the two readings must agree.

The facts (the schema is frozen; ``runtime_facts`` takes exactly these):

=========================  =====================================================
``version``                the schema version
``command``                ``"train"``
``plan_id``                the plan the run belongs to
``hypothesis_id``          the hypothesis the run tests
``config_sha256``          the config file's bytes
``config_effective_sha256``  the config module's public values after ``--set`` and
                           ``after_set()`` (the derived knobs)
``program_sha256``         the duckscript's bytes
``challenge``              the training Challenge
``eval_challenge``         the Challenge the checkpoints are scored on
``overrides``              the ``--set`` values
``init_kind``              ``none`` / ``init`` / ``resume``
``init_sha256``            the init checkpoint's bytes
``init_opt_sha256``        the optimizer sidecars' bytes (``opt-*.pt``)
``warm_ref``               the warm move as the config names it
``warm_sha256``            the warm move's bytes (a local path only)
``seed``                   the training seed
``ts_select``              which checkpoint the export takes (``best`` / ``last``)
``ts_seeds``               the in-loop eval's seeds
``learner``                the backend (``mlx`` / ``cpu``)
``device``                 the requested machine (the permit binds the machine itself)
``minutes``                the wall-clock cap the decision binds
``prior_best_sha256``      the earlier session's best checkpoint (a ``--resume`` run)
``kit_version``            the kit's version
=========================  =====================================================

Public API
----------
``preflight(argv, *, handoff_secret=None) -> str``
    Verify the decision, occupy the permit, return its action id.  Raises
    :class:`GateDenied`; nothing else happens.
``check_effective(action, effective) -> None``
    Compare the live run's facts with the bound ones.  Raises :class:`GateDenied`.
``runtime_facts(action, **observed) -> dict``
    The facts as the live run sees them (every fact read again, nothing copied).
``effective_facts(argv) -> dict`` / ``build_invocation(facts) -> dict``
    The bound facts and the invocation a Decision must freeze.
``record_state(action, state, details) -> None``
    A state transition of the permit (the store's frozen API).

The module has no import-time side effects and no network, no training and no writes
outside the permit store.
"""
from __future__ import annotations

import argparse
import ast
import base64
import hashlib
import importlib.util
import inspect
import json
import os
import platform
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent          # scripts/rl
ROOT = HERE.parent.parent                        # the repository root
KB_DIR = HERE.parent / "kb"                      # scripts/kb
KIT = ROOT / "duck-rl"                           # the kit (the training script's home)

__all__ = [
    "GateDenied",
    "build_invocation",
    "check_effective",
    "config_digest",
    "effective_facts",
    "file_digest",
    "optimizer_digest",
    "preflight",
    "prior_best_digest",
    "record_state",
    "runtime_facts",
    "ts_selection",
    "warm_facts",
]

#: The internal flag the detached child carries (the file descriptor of the private
#: pipe the credential arrives through).  It is not part of the bound invocation.
HANDOFF_FD_FLAG = "--duck-rl-handoff-fd"
#: The flag that names the decision.
DECISION_FLAG = "--decision-id"
#: The facts schema version.
FACTS_VERSION = 1
#: The facts that are constants (everything else is observed twice).
CONSTANT_KEYS = ("version", "command", "kit_version")
#: The facts, in the order they are reported.
FACT_KEYS = (
    "version",
    "command",
    "plan_id",
    "hypothesis_id",
    "config_sha256",
    "config_effective_sha256",
    "program_sha256",
    "challenge",
    "eval_challenge",
    "overrides",
    "init_kind",
    "init_sha256",
    "init_opt_sha256",
    "warm_ref",
    "warm_sha256",
    "seed",
    "ts_select",
    "ts_seeds",
    "learner",
    "device",
    "minutes",
    "prior_best_sha256",
    "kit_version",
)

#: The bound facts of the permits this process holds: action id -> {"facts", "authorization"}.
_BOUND: dict[str, dict] = {}


class GateDenied(RuntimeError):
    """The gate refused.  Nothing started: no learning, no announcement, no move."""


# --------------------------------------------------------------------------- helpers
def _sibling(name: str):
    """A sibling module by bare name (``scripts/rl`` first, then ``scripts/kb``).

    The import is lazy on purpose: the module has no import-time side effects, and a
    caller (a test) may put its own double in ``sys.modules`` first.
    """
    if name in sys.modules:
        return sys.modules[name]
    for directory in (KB_DIR, HERE):  # HERE last -> it ends up first on sys.path
        if str(directory) not in sys.path:
            sys.path.insert(0, str(directory))
    import importlib

    return importlib.import_module(name)


def _call(fn, *args, **kwargs):
    """Call a store function, passing ``root`` explicitly when it takes one and is not bound yet."""
    try:
        params = inspect.signature(fn).parameters
    except (TypeError, ValueError):  # pragma: no cover - a C function
        return fn(*args, **kwargs)
    if "root" in params and "root" not in kwargs:
        positional = [name for name, p in params.items()
                      if p.kind in (p.POSITIONAL_ONLY, p.POSITIONAL_OR_KEYWORD)]
        if "root" in positional and positional.index("root") >= len(args):
            kwargs["root"] = ROOT
    return fn(*args, **kwargs)


def _canonical(value) -> str:
    """A canonical JSON text (sorted keys, no spacing) for a value."""
    return json.dumps(value, sort_keys=True, separators=(",", ":"), default=str)


def file_digest(path) -> str | None:
    """The sha256 of a file's bytes (``None`` when it is not there)."""
    try:
        return hashlib.sha256(Path(path).read_bytes()).hexdigest()
    except (OSError, TypeError):
        return None


def _digest_of_files(paths) -> str | None:
    """The sha256 over several files' bytes (name and content, in order)."""
    h = hashlib.sha256()
    seen = False
    for path in sorted((Path(p) for p in paths), key=lambda p: str(p)):
        try:
            data = path.read_bytes()
        except OSError:
            continue
        seen = True
        h.update(str(path.name).encode())
        h.update(b"\0")
        h.update(data)
        h.update(b"\0")
    return h.hexdigest() if seen else None


def _public_values(module) -> dict:
    """The config module's public values (the upper-case names), canonicalized.

    Callables and modules are left out: their repr carries a memory address, which
    would make the digest differ between two readings of the same file.  The config
    file's own bytes are bound separately, so nothing is lost.
    """
    out = {}
    for name in dir(module):
        if not name.isupper():
            continue
        value = getattr(module, name)
        if callable(value) or isinstance(value, type(sys)):
            continue
        try:
            json.dumps(value)
        except (TypeError, ValueError):
            value = f"<{type(value).__name__}>"
        out[name] = value
    return out


def config_digest(module) -> str:
    """The digest of a loaded config module's effective values (after ``after_set()``)."""
    return hashlib.sha256(_canonical(_public_values(module)).encode("utf-8")).hexdigest()


def ts_selection(cli_select, cfg_ts_eval: dict, enabled: bool = True) -> tuple[str, str]:
    """The (selection, seeds) the run will use: the CLI wins, then the config, then the kit.

    The kit's defaults are mirrored from ``duck-rl/train.py`` (``TS_EVAL_DEFAULTS``);
    the duel defaults only change the eval's cadence, not the selection or the seeds.
    With no in-loop eval (``--no-ts-eval``) the export takes the last weights, so the
    effective selection is ``last``.
    """
    cfg = cfg_ts_eval if isinstance(cfg_ts_eval, dict) else {}
    seeds = cfg.get("seeds")
    seeds = seeds if seeds is not None else "100-115"
    if not enabled:
        return "last", str(seeds)
    select = cli_select if cli_select is not None else cfg.get("select")
    select = select if select is not None else "best"
    return str(select), str(seeds)


def default_learner() -> str:
    """The backend the run would pick on its own (mirrors ``lab.overlap.mlx_available``)."""
    try:
        mlx = importlib.util.find_spec("mlx") is not None
    except (ImportError, ValueError):  # pragma: no cover - a broken mlx install
        mlx = False
    return "mlx" if (sys.platform == "darwin" and platform.machine() == "arm64" and mlx) else "cpu"


def _standalone() -> bool:
    """A player's kit (it has ``duckbench-kit.json``); mirrors ``duck_rl.bridge``."""
    return (KIT / "duckbench-kit.json").exists()


def _kit_version() -> str:
    """The kit's version (read from the file, not by importing the kit)."""
    try:
        text = (KIT / "duck_rl" / "__init__.py").read_text(encoding="utf-8")
    except OSError:
        return ""
    m = re.search(r'^KIT_VERSION\s*=\s*"([^"]+)"', text, re.M)
    return m.group(1) if m else ""


def _kit_home() -> Path:
    """The kit's home (where the runs live); mirrors ``duck_rl/__init__.py``."""
    return Path(os.environ.get("DUCK_RL_HOME") or KIT / "home").expanduser()


def _kit_repo() -> Path | None:
    """The repo the kit is linked to (``None`` in a player's kit); mirrors ``duck_rl.bridge``."""
    if _standalone():
        return None
    rp = KIT / "REPO_PATH"
    if rp.exists():
        try:
            return Path(rp.read_text(encoding="utf-8").strip()).expanduser()
        except OSError:
            pass
    parents = KIT.parents
    return (parents[2] if len(parents) > 2 else KIT.anchor)


def _resolve(path) -> Path:
    """A config path: absolute, else relative to the kit, the repo or the home.

    The same order as ``duck-rl/train.py``'s ``resolve()``.
    """
    p = Path(path).expanduser()
    if p.is_absolute():
        return p
    for base in (KIT, _kit_repo(), _kit_home()):
        if base is not None and (base / p).exists():
            return (base / p).resolve()
    return (KIT / p).resolve()


# --------------------------------------------------------------------------- the command line
def build_parser() -> argparse.ArgumentParser:
    """The gate's own parser: a strict mirror of ``duck-rl/train.py``'s command line.

    ``allow_abbrev=False`` on purpose: ``--decision`` must never be taken for
    ``--decision-id`` (the decision is verified, never guessed).  An option the gate
    does not know is refused -- a new training flag has to be bound here before it may
    run under a decision.
    """
    ap = argparse.ArgumentParser(add_help=False, allow_abbrev=False)
    ap.add_argument("--config", required=True)
    ap.add_argument("--label", required=True)
    ap.add_argument("--minutes", type=float, default=1e9)
    ap.add_argument("--reserve-s", dest="reserve_s", type=float, default=25.0)
    ap.add_argument("--workers", type=int, default=None)
    ap.add_argument("--per-worker", dest="per_worker", type=int, default=None)
    ap.add_argument("--nice", type=int, default=10)
    ap.add_argument("--seed", type=int, default=None)
    ap.add_argument("--init", default=None)
    ap.add_argument("--resume", default=None)
    ap.add_argument("--set", dest="sets", action="append", default=[], metavar="NAME=VALUE")
    ap.add_argument("--ckpt-every", dest="ckpt_every", type=int, default=250000)
    ap.add_argument("--learner", default=None, choices=["mlx", "cpu"])
    ap.add_argument("--learner-threads", dest="learner_threads", type=int, default=None)
    ap.add_argument("--no-ts-eval", dest="no_ts_eval", action="store_true")
    ap.add_argument("--ts-seeds", dest="ts_seeds", default=None)
    ap.add_argument("--ts-every-s", dest="ts_every_s", type=float, default=None)
    ap.add_argument("--ts-select", dest="ts_select", default=None, choices=["best", "last"])
    ap.add_argument("--model", default=None)
    ap.add_argument("--device", default=None)
    ap.add_argument("--save-runs", dest="save_runs", default=None, choices=["improved", "all", "off"])
    ap.add_argument("--no-save-runs", dest="save_runs", action="store_const", const="off")
    ap.add_argument("--rollout", default=None, choices=["fast", "stock"])
    ap.add_argument("--detach", action="store_true")
    ap.add_argument(DECISION_FLAG, dest="decision_id", default=None)
    ap.add_argument("--plan-id", dest="plan_id", default=None, metavar="ID")
    ap.add_argument("--hypothesis-id", dest="hypothesis_id", default=None, metavar="ID")
    ap.add_argument(HANDOFF_FD_FLAG, dest="handoff_fd", type=int, default=None, help=argparse.SUPPRESS)
    return ap


def _reject_abbreviated_decision(argv: list[str]) -> None:
    """``--decision`` (and every other spelling) is not ``--decision-id``."""
    for token in argv:
        if not token.startswith("--"):
            continue
        name = token.split("=", 1)[0]
        if name == DECISION_FLAG or name == HANDOFF_FD_FLAG:
            continue
        if name.startswith("--decision"):
            raise GateDenied(f"{name!r} is not {DECISION_FLAG!r}: write the decision flag in full")


def parse_argv(argv: list[str]) -> argparse.Namespace:
    """The gate's parse: strict, no abbreviations, no unknown options."""
    _reject_abbreviated_decision(argv)
    try:
        args, unknown = build_parser().parse_known_args(list(argv))
    except SystemExit as exc:  # argparse's own error (exit 2)
        raise GateDenied(f"the command line is not understood: {exc}") from exc
    if unknown:
        raise GateDenied(f"unknown option(s) {unknown}: an unbound option may not run under a decision")
    return args


# --------------------------------------------------------------------------- the facts
def _config_path(value) -> Path:
    path = Path(value).expanduser()
    if not path.is_absolute():
        path = (Path.cwd() / path).resolve()
    return path


def _load_config(path: Path):
    """The config module (the same way ``duck-rl/train.py`` loads it)."""
    spec = importlib.util.spec_from_file_location("duck_rl_gate_config", path)
    if spec is None or spec.loader is None:
        raise GateDenied(f"the config {path} cannot be loaded")
    module = importlib.util.module_from_spec(spec)
    try:
        spec.loader.exec_module(module)
    except Exception as exc:  # a config that does not import is a config that cannot run
        raise GateDenied(f"the config {path} does not import: {type(exc).__name__}: {exc}") from exc
    return module


def _apply_overrides(module, sets: list[str]) -> dict:
    """``--set NAME=VALUE``: the same rule as ``duck-rl/train.py``."""
    out: dict = {}
    for item in sets or []:
        name, sep, raw = item.partition("=")
        name = name.strip()
        if not sep or not re.fullmatch(r"[A-Z][A-Z0-9_]*", name):
            raise GateDenied(f"--set {item!r}: want NAME=VALUE with an upper-case config name")
        try:
            value = ast.literal_eval(raw.strip())
        except (ValueError, SyntaxError):
            value = raw.strip()
        setattr(module, name, value)
        out[name] = value
    return out


def _challenge(module, cfg_path: Path) -> str:
    return getattr(module, "CHALLENGE", None) or getattr(module, "DARE", None) or cfg_path.parent.name


def _eval_challenge(module, challenge: str) -> str:
    return getattr(module, "EVAL_CHALLENGE", None) or getattr(module, "EVAL_DARE", None) or challenge


def _program(module) -> str:
    program = getattr(module, "PROGRAM", None)
    if not program:
        raise GateDenied("the config names no PROGRAM: there is nothing to train")
    return str(program)


def _init_path(args) -> Path | None:
    value = args.resume or args.init
    if not value:
        return None
    path = Path(value).expanduser()
    if not path.is_absolute():
        path = (Path.cwd() / path).resolve()
    return path


def optimizer_digest(init: Path | None) -> str | None:
    """The optimizer sidecars next to the init checkpoint (``opt.pt``, ``opt-<steps>.pt``)."""
    if init is None:
        return None
    return _digest_of_files(init.parent.glob("opt*.pt"))


def warm_facts(module) -> tuple[str | None, str | None]:
    """The warm move: as the config names it, and its bytes when it is a local path."""
    ref = getattr(module, "WARM_MLP", None)
    if not ref:
        return None, None
    ref = str(ref)
    looks_local = ref.endswith(".json") or "/" in ref or os.sep in ref
    if not looks_local:
        return ref, None
    path = _resolve(ref)
    return ref, file_digest(path)


def prior_best_digest(init: Path | None) -> str | None:
    """The earlier session's best checkpoint of a ``--resume`` run, by content.

    The files the earlier session's best consists of (the run's ``run_best`` files, or
    the submission's) plus the metadata that names them.
    """
    if init is None:
        return None
    directory = init.parent
    names: list[str] = []
    for meta_file, key in ((directory / "stats.json", None), (directory / "submission.json", "train")):
        if not meta_file.is_file():
            continue
        try:
            meta = json.loads(meta_file.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        meta = meta.get(key) if key else meta
        if not isinstance(meta, dict):
            continue
        best = meta.get("run_best") if isinstance(meta.get("run_best"), dict) else None
        if best:
            names += [str(n) for n in (best.get("files") or [])]
        names.append(meta_file.name)
    if not names:
        return None
    return _digest_of_files([directory / n for n in sorted(set(names))])


def _device(args, module) -> str | None:
    """The machine the run reports (``train.device``), resolved the way the run resolves it.

    ``duck_rl.device.resolve`` is the one authority (--device, then DUCKBENCH_DEVICE, then
    the config's DEVICE, then detection); when the kit cannot be imported the requested
    value is used and the check reports the difference rather than guessing.
    """
    try:
        if str(KIT) not in sys.path:
            sys.path.insert(0, str(KIT))  # the same kit the run imports, so both resolve the same machine
        from duck_rl import device as device_mod  # noqa: PLC0415
    except Exception:  # pragma: no cover - a kit that cannot be imported
        device_mod = None
    if device_mod is not None:
        return device_mod.resolve(args.device, getattr(module, "DEVICE", None))
    requested = args.device if args.device is not None else getattr(module, "DEVICE", None)
    return str(requested) if requested is not None else None


def effective_facts(argv: list[str]) -> dict:
    """The bound facts of a training invocation: what a Decision must freeze.

    Every fact is a content identity (the sha256 of the bytes), never a file name, so
    a run directory that moves aside keeps the same facts.
    """
    args = parse_argv(argv)
    cfg_path = _config_path(args.config)
    if not cfg_path.is_file():
        raise GateDenied(f"the config {cfg_path} does not exist")
    module = _load_config(cfg_path)
    overrides = _apply_overrides(module, args.sets)
    if callable(getattr(module, "after_set", None)):
        module.after_set()
    challenge = _challenge(module, cfg_path)
    program = _resolve(_program(module))
    if not program.is_file():
        raise GateDenied(f"the program {program} does not exist")
    init = _init_path(args)
    warm_ref, warm_sha = warm_facts(module)
    ts_select, ts_seeds = ts_selection(args.ts_select, getattr(module, "TS_EVAL", {}) or {},
                                      enabled=not args.no_ts_eval)
    if args.seed is None:
        if _standalone():
            raise GateDenied("the seed default is random in a player's kit: pass --seed so the decision can bind it")
        seed = 1  # the monorepo default (duck-rl/train.py)
    else:
        seed = int(args.seed)
    device = _device(args, module)
    plan_id = str(args.plan_id or "").strip()
    hypothesis_id = str(args.hypothesis_id or "").strip()
    if not plan_id or not hypothesis_id:
        # decide.freeze binds a RUN's plan and hypothesis from the invocation (shared-interfaces.md
        # ruling 9); a run that cannot name them could never match a frozen decision
        raise GateDenied("--plan-id and --hypothesis-id are required: the decision binds both")
    return {
        "version": FACTS_VERSION,
        "command": "train",
        "config_sha256": file_digest(cfg_path),
        "config_effective_sha256": config_digest(module),
        "program_sha256": file_digest(program),
        "plan_id": plan_id,
        "hypothesis_id": hypothesis_id,
        "challenge": challenge,
        "eval_challenge": _eval_challenge(module, challenge),
        "overrides": overrides,
        "init_kind": "resume" if args.resume else ("init" if args.init else "none"),
        "init_sha256": file_digest(init) if init else None,
        "init_opt_sha256": optimizer_digest(init),
        "warm_ref": warm_ref,
        "warm_sha256": warm_sha,
        "seed": seed,
        "ts_select": ts_select,
        "ts_seeds": ts_seeds,
        "learner": args.learner if args.learner is not None else default_learner(),
        "device": str(device) if device is not None else None,
        "minutes": float(args.minutes),
        "prior_best_sha256": prior_best_digest(init) if args.resume else None,
        "kit_version": _kit_version(),
    }


def build_invocation(facts: dict) -> dict:
    """The invocation a Decision must freeze for this command line.

    ``plan_id`` and ``hypothesis_id`` sit at the top level because that is where
    ``decide.freeze`` binds a RUN's identity (``invocation["plan_id"]``); the facts carry
    them too, so the live run's check compares them as well.
    """
    return {"command": "train", "plan_id": facts["plan_id"], "hypothesis_id": facts["hypothesis_id"],
            "effective": facts}


# --------------------------------------------------------------------------- the permit
def _verify(decision_id: str, invocation: dict) -> dict:
    """The decision layer's own answer (read-only): the authorization block."""
    decide = _sibling("decide")
    denied = getattr(decide, "DecisionDenied", None)
    try:
        auth = decide.verify(ROOT, decision_id, invocation)
    except Exception as exc:
        if denied is not None and isinstance(exc, denied):
            reason = getattr(exc, "reason", "denied")
            raise GateDenied(f"the decision {decision_id} does not authorize this run [{reason}]: {exc}") from exc
        raise
    block = auth.get("authorization") if isinstance(auth, dict) else None
    if not isinstance(block, dict):
        raise GateDenied(f"the decision {decision_id} returned no authorization block")
    return block


def _check_purpose(authorization: dict) -> None:
    """A training needs a TRAIN purpose and an authorizing kind."""
    purpose = authorization.get("purpose")
    if purpose != "TRAIN":
        raise GateDenied(f"the decision authorizes {purpose!r}, not a training")
    kind = authorization.get("decision")
    if kind not in ("RUN", "PILOT"):
        raise GateDenied(f"the decision's kind is {kind!r}: it authorizes no run")


def _check_budget(authorization: dict, minutes: float) -> None:
    """The run may not ask for more wall-clock than the permit allows."""
    budget = authorization.get("budget_minutes")
    if not isinstance(budget, (int, float)) or isinstance(budget, bool):
        raise GateDenied("the decision carries no budget_minutes: the run cannot be bounded")
    if float(minutes) > float(budget) + 1e-9:
        raise GateDenied(f"the run asks for {float(minutes):.2f} min, the decision allows {float(budget):.2f} min")


def _reserve(decision_id: str, invocation: dict, secret: bytes | None) -> str:
    """Occupy the permit (the store's frozen API); its refusal is the gate's refusal."""
    store = _sibling("action_store")
    denied = getattr(store, "ActionDenied", None)
    kwargs: dict = {}
    if secret is not None:
        try:
            params = inspect.signature(store.reserve).parameters
        except (TypeError, ValueError):  # pragma: no cover
            params = {}
        if "handoff_secret" not in params:
            raise GateDenied("the permit store cannot bind a handoff credential: a detached run cannot be authorized")
        kwargs["handoff_secret"] = secret
    try:
        return _call(store.reserve, ROOT, decision_id, invocation, **kwargs)
    except Exception as exc:
        if denied is not None and isinstance(exc, denied):
            raise GateDenied(f"the permit was refused: {exc}") from exc
        raise


def _handoff(action: str, proof: bytes) -> None:
    """Claim the parent's credential (once)."""
    store = _sibling("action_store")
    denied = getattr(store, "ActionDenied", None)
    try:
        _call(store.handoff, action, bytes(proof))
    except Exception as exc:
        if denied is not None and isinstance(exc, denied):
            raise GateDenied(f"the handoff credential was refused: {exc}") from exc
        raise


def _read_pipe(fd: int) -> dict:
    """The credential the parent wrote into the private pipe."""
    try:
        with os.fdopen(fd, "rb") as handle:
            raw = handle.read(8192)
    except OSError as exc:
        raise GateDenied(f"the handoff pipe is not readable: {exc}") from exc
    try:
        payload = json.loads(raw.decode("utf-8"))
    except (UnicodeDecodeError, ValueError) as exc:
        raise GateDenied(f"the handoff pipe carries no credential: {exc}") from exc
    if not isinstance(payload, dict) or "action" not in payload or "secret" not in payload:
        raise GateDenied("the handoff pipe carries no credential")
    return payload


def record_exit(action: str, details: dict) -> None:
    """Record the process exit; the store decides whether review is owed."""
    _call(_sibling("action_store").record_training_exit, action, details)


def preflight(argv: list[str], *, handoff_secret: bytes | None = None) -> str:
    """Verify the decision, occupy the permit, and return its action id.

    This is the *only* thing that happens before the budget record, the run directory
    move, the learner and the site announcement.  A refusal raises :class:`GateDenied`
    and leaves the tree as it was.
    """
    args = parse_argv(list(argv))
    decision_id = (args.decision_id or "").strip()
    if not decision_id:
        raise GateDenied(f"no {DECISION_FLAG}: a controlled training runs under a decision")
    facts = effective_facts(list(argv))
    invocation = build_invocation(facts)
    if args.handoff_fd is not None:
        return _claim(args.handoff_fd, decision_id, invocation, facts)
    authorization = _verify(decision_id, invocation)
    _check_purpose(authorization)
    _check_budget(authorization, facts["minutes"])
    action = _reserve(decision_id, invocation, None if handoff_secret is None else bytes(handoff_secret))
    _BOUND[action] = {"facts": facts, "authorization": authorization}
    return action


def _claim(fd: int, decision_id: str, invocation: dict, facts: dict) -> str:
    """The detached child: claim the credential, then re-verify the decision itself."""
    payload = _read_pipe(fd)
    try:
        secret = base64.b64decode(payload["secret"], validate=True)
    except (ValueError, TypeError) as exc:
        raise GateDenied(f"the handoff credential is malformed: {exc}") from exc
    action = str(payload["action"])
    _handoff(action, secret)
    try:
        authorization = _verify(decision_id, invocation)
        _check_purpose(authorization)
        _check_budget(authorization, facts["minutes"])
    except GateDenied as exc:
        # Claiming the handoff already recorded STARTED, even if re-verification fails.
        try:
            record_exit(action, {"reason": "the child refused the decision", "detail": str(exc),
                                 "learned": False, "exit_code": 3})
        except Exception as failure:
            raise GateDenied(f"{exc}; failed to record exit for {action}: {failure}") from failure
        raise
    _BOUND[action] = {"facts": facts, "authorization": authorization}
    return action


def runtime_facts(action: str, **observed) -> dict:
    """The facts as the live run sees them.

    The facts the run observed are read again here (the digests, the seed, the backend,
    the minutes); only the constants come from the bound set, so :func:`check_effective`
    compares two independent readings of the same run.
    """
    bound = _BOUND.get(action)
    if bound is None:
        raise GateDenied(f"the permit {action} carries no bound configuration")
    missing = [k for k in FACT_KEYS if k not in CONSTANT_KEYS and k not in observed]
    if missing:
        raise GateDenied(f"the run observed no {missing}: the effective check would be incomplete")
    facts = dict(bound["facts"])
    facts.update(observed)
    return facts


def check_effective(action: str, effective: dict) -> None:
    """Compare the live run's facts with the bound ones.

    Raises :class:`GateDenied` on any difference: a substituted init checkpoint or
    optimizer sidecar, a changed seed, another Challenge, another warm move, another
    selection, another backend, a longer run than the decision allows.
    """
    bound = _BOUND.get(action)
    if bound is None:
        raise GateDenied(f"the permit {action} carries no bound configuration: it cannot be checked")
    facts = bound["facts"]
    for key in FACT_KEYS:
        if key not in effective:
            raise GateDenied(f"the run reported no {key}: the effective check is incomplete")
        wanted, live = facts.get(key), effective[key]
        if key == "minutes":
            if float(live) > float(wanted) + 1e-9:
                raise GateDenied(f"the run would train {float(live):.2f} min, the decision binds {float(wanted):.2f} min")
            continue
        if key == "device" and wanted is None:
            continue  # the machine is bound by the permit, not by the name it reports
        if _canonical(wanted) != _canonical(live):
            raise GateDenied(f"{key} changed under the decision: bound {wanted!r}, live {live!r}")


def record_state(action: str, state: str, details: dict) -> None:
    """A state transition of the permit (the store's frozen API)."""
    store = _sibling("action_store")
    _call(store.record, action, state, details)


# --------------------------------------------------------------------------- the CLI
def main(argv=None) -> int:
    """``train_gate.py invocation <the training's argv>``: the invocation to freeze.

    Read-only: it computes the facts and prints them; it never occupies a permit.
    """
    args = list(sys.argv[1:] if argv is None else argv)
    if args and args[0] == "invocation":
        facts = effective_facts(args[1:])
        print(json.dumps(build_invocation(facts), indent=1, sort_keys=True))
        return 0
    print("usage: train_gate.py invocation --config <config.py> --label <label> --plan-id <id> "
          "--hypothesis-id <id> --seed <n> ...",
          file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main())
