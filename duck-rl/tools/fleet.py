"""Fleet — a thin, boring control plane for the champion campaign's three machines.

Scope (deliberately small): registry, status, panel scoring, artifact fetch, append-only ledger.
No queues, no daemons, no agents on the Windows side — every remote action is one ssh/scp
invocation, so a failed step leaves a readable command in the ledger instead of an orphan job.

Documented traps this module encodes (all hit for real on 2026-12-11/12):
  * PowerShell 5.1 has no `&&` — chained remote commands go through `cmd /c "..."` quoting.
  * sshd throttles re-auth — one multiplexed ControlMaster per host, reused for every call.
  * node stdout must never be parsed through PowerShell (truncation, BOM, mangled arrows) —
    the remote side writes JSON to a file and we fetch that file.
  * strategy dirs must contain bare filenames; absolute Mac paths resolve against the Windows CWD.
  * Secrets never live here: passwords come from the environment, the registry stores only paths.
"""
from __future__ import annotations

import base64
import hashlib
import json
import os
import shutil
import subprocess
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

REPO = Path(__file__).resolve().parents[2]
DEFAULT_REGISTRY = REPO / "duck-rl" / "fleet" / "machines.json"
DEFAULT_LEDGER = REPO / "duck-rl" / "fleet" / "fleet-ledger.jsonl"
STRATEGY_FILES = ("strategy.json", "program.json", "policy.mlp.json", "policy.mlp.bin")
# Multi-move assemblies need more than one weight in the dir (e.g. run + finish policies).
STRATEGY_PATTERNS = ("policy", "move_")

PS_STATUS_SCRIPT = (
    "$ProgressPreference='SilentlyContinue'; "
    "Get-CimInstance Win32_Process | Where-Object {$_.Name -match 'python|node'} | ForEach-Object { "
    '"PROC|$($_.ProcessId)|$($_.Name)|$($_.CommandLine)" }; '
    "nvidia-smi --query-gpu=name,utilization.gpu,memory.used --format=csv,noheader"
)


class RegistryError(ValueError):
    """The roster file is unusable — refusing to guess a host or a path."""


def _decode_windows(data: bytes) -> str:
    """Windows consoles answer in the OEM code page (GBK here); UTF-8 first, then GBK."""
    if not data:
        return ""
    for enc in ("utf-8", "gbk", "latin-1"):
        try:
            return data.decode(enc)
        except UnicodeDecodeError:
            continue
    return data.decode("utf-8", errors="replace")


@dataclass
class Machine:
    name: str
    platform: str
    host: str
    user: str
    role: str = "worker"
    control_path: str = ""
    note: str = ""
    password: str = ""
    extra: dict[str, Any] = field(default_factory=dict)

    @property
    def is_windows(self) -> bool:
        return self.platform == "windows"

    @property
    def target(self) -> str:
        return f"{self.user}@{self.host}"


@dataclass
class SSHTransport:
    """Real transport: one multiplexed master per host, reused for every call."""

    def run(self, argv: list[str], timeout: int = 120, env: dict[str, str] | None = None) -> str:
        # Windows consoles emit GBK/CLIXML, not UTF-8 — decode defensively rather than crash.
        proc = subprocess.run(argv, capture_output=True, timeout=timeout, env=env)
        out = _decode_windows(proc.stdout)
        err = _decode_windows(proc.stderr)
        if proc.returncode != 0:
            raise subprocess.CalledProcessError(proc.returncode, argv, out, err)
        return out

    def scp(self, argv: list[str], timeout: int = 300, env: dict[str, str] | None = None) -> None:
        proc = subprocess.run(argv, capture_output=True, timeout=timeout, env=env)
        if proc.returncode != 0:
            raise subprocess.CalledProcessError(proc.returncode, argv,
                                                _decode_windows(proc.stdout), _decode_windows(proc.stderr))


def load_registry(path: Path | str = DEFAULT_REGISTRY) -> list[Machine]:
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    out: list[Machine] = []
    for entry in data.get("machines", []):
        missing = [k for k in ("name", "platform", "host", "user") if not entry.get(k)]
        if missing:
            raise RegistryError(f"machine entry missing {missing}: {entry}")
        if entry["platform"] not in ("mac", "windows"):
            raise RegistryError(f"unknown platform {entry['platform']!r} for {entry['name']}")
        out.append(Machine(
            name=entry["name"], platform=entry["platform"], host=entry["host"], user=entry["user"],
            role=entry.get("role", "worker"), control_path=entry.get("control_path", ""),
            note=entry.get("note", ""), password=os.environ.get(entry.get("password_env", ""), ""),
            extra={k: v for k, v in entry.items()
                   if k not in ("name", "platform", "host", "user", "role", "control_path", "note")},
        ))
    if not out:
        raise RegistryError("registry contains no machines")
    return out


def registry_paths(path: Path | str = DEFAULT_REGISTRY) -> dict[str, dict[str, str]]:
    return json.loads(Path(path).read_text(encoding="utf-8")).get("paths", {})


def sha256_file(path: Path | str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 16), b""):
            h.update(chunk)
    return h.hexdigest()


def append_ledger(ledger: Path | str, record: dict[str, Any]) -> dict[str, Any]:
    row = {"ts": time.strftime("%Y-%m-%dT%H:%M:%S%z"), **record}
    p = Path(ledger)
    p.parent.mkdir(parents=True, exist_ok=True)
    with open(p, "a", encoding="utf-8") as fh:
        fh.write(json.dumps(row, ensure_ascii=False) + "\n")
    return row


def encode_powershell(script: str) -> str:
    return base64.b64encode(script.encode("utf-16le")).decode()


def decode_powershell(encoded: str) -> str:
    return base64.b64decode(encoded).decode("utf-16le")


def windows_chain_cmd(workdir: str, command: str) -> str:
    """Chain on Windows without relying on PowerShell 5.1's missing `&&`."""
    return f'cmd /c "cd /d {workdir} && {command}"'


def strategy_filenames(strategy_dir: Path | str) -> list[str]:
    """Only bare filenames ship — absolute Mac paths break against the Windows CWD."""
    d = Path(strategy_dir)
    return sorted(p.name for p in d.iterdir()
                  if p.is_file() and (p.name in STRATEGY_FILES or p.name.startswith(STRATEGY_PATTERNS)))


def stage_strategy(strategy_dir: Path | str, local_stage: Path | str) -> list[str]:
    """Copy a strategy to a flat dir, resolving every referenced file by its real path.

    Builders (a2_assemble_eval.py and friends) reference their program and moves by
    absolute Mac path. We copy those exact bytes in under their basename, so the
    remote box sees a self-contained directory with bare filenames.
    """
    src = Path(strategy_dir)
    stage = Path(local_stage)
    # A reused staging dir would ship the PREVIOUS run's files under today's names.
    if stage.exists():
        shutil.rmtree(stage)
    stage.mkdir(parents=True, exist_ok=True)
    sp = src / "strategy.json"
    if not sp.exists():
        raise ValueError(f"no strategy.json in {src}")
    strat = json.loads(sp.read_text(encoding="utf-8-sig"))

    refs: list[str] = []
    program = strat.get("program")
    if isinstance(program, str) and program:
        refs.append(program)
    for mv in strat.get("moves") or []:
        ref = mv.get("move")
        if isinstance(ref, str) and ref:
            refs.append(ref)

    staged: list[str] = []
    for ref in refs:
        candidate = Path(ref)
        source = candidate if candidate.is_absolute() else (src / candidate)
        if not source.exists():
            raise ValueError(f"strategy.json references {ref!r} which does not exist locally")
        base = source.name
        if not (stage / base).exists():
            shutil.copy2(source, stage / base)
        staged.append(base)

    shutil.copy2(sp, stage / "strategy.json")
    staged.append("strategy.json")
    for name in strategy_filenames(src):
        if name == "strategy.json":
            continue
        if not (stage / name).exists():
            shutil.copy2(src / name, stage / name)
        if name not in staged:
            staged.append(name)
    return sorted(set(staged))


def normalize_strategy_paths(strategy_dir: Path | str) -> dict[str, str]:
    """Rewrite strategy.json to bare filenames before it crosses to a Windows box.

    Builders (e.g. tools/a2_assemble_eval.py) write absolute Mac paths into
    "program" and "moves[].move"; on Windows those resolve against the remote CWD
    and the remote simulate dies with "the strategy's program ... is missing".
    Every referenced file must exist in the same dir, or we refuse loudly.
    """
    d = Path(strategy_dir)
    sp = d / "strategy.json"
    if not sp.exists():
        raise ValueError(f"no strategy.json in {d}")
    strat = json.loads(sp.read_text(encoding="utf-8-sig"))
    changed: dict[str, str] = {}

    program = strat.get("program")
    if isinstance(program, str) and program:
        base = Path(program).name
        if not (d / base).exists():
            raise ValueError(f"strategy.json program {program!r} -> {base!r} is not in {d}")
        if program != base:
            changed["program"] = program
            strat["program"] = base

    for mv in strat.get("moves") or []:
        ref = mv.get("move")
        if not isinstance(ref, str) or not ref:
            continue
        base = Path(ref).name
        if not (d / base).exists():
            raise ValueError(f"strategy.json move {ref!r} -> {base!r} is not in {d}")
        if ref != base:
            changed[ref] = base
            mv["move"] = base

    if changed:
        sp.write_text(json.dumps(strat, indent=1, ensure_ascii=False), encoding="utf-8")
    return changed


def compare_panels(a: dict[str, Any], b: dict[str, Any]) -> dict[str, Any]:
    """Seed-level diff of two panel runs. Divergence is reported per seed, never averaged away."""
    sa = {int(r["seed"]): r for r in a.get("seeds", []) if r.get("seed") is not None}
    sb = {int(r["seed"]): r for r in b.get("seeds", []) if r.get("seed") is not None}
    common = sorted(set(sa) & set(sb))
    mismatched = []
    for seed in common:
        ra, rb = sa[seed], sb[seed]
        if ra.get("result") != rb.get("result"):
            mismatched.append(seed)
    return {
        "seeds_compared": len(common),
        "mismatched_seeds": mismatched,
        "identical": not mismatched and set(sa) == set(sb),
        "result_a": a.get("result"),
        "result_b": b.get("result"),
    }


class Fleet:
    """Control plane over the roster. All remote effects go through `transport`."""

    def __init__(self, machines: list[Machine], transport: Any, workdir_local: Path | str | None = None,
                 ledger: Path | str = DEFAULT_LEDGER, registry_path: Path | str = DEFAULT_REGISTRY):
        self.machines = {m.name: m for m in machines}
        self.transport = transport
        self.workdir_local = Path(workdir_local) if workdir_local else Path("/tmp") / "fleet-work"
        self.ledger = Path(ledger)
        self.paths = registry_paths(registry_path)

    # ---------- low-level remote calls ----------

    def _ssh_argv(self, m: Machine, remote_cmd: str) -> list[str]:
        """Every call can (re)create the master: ControlMaster=auto + a password via sshpass.

        `-S <sock>` alone dies the moment the ControlPersist window lapses — the framework
        would then be the same manual re-auth chore it replaced.
        """
        argv = []
        password = m.password or os.environ.get("FLEET_PASS", "")
        if password:
            argv += ["sshpass", "-e"]
        argv += ["ssh"]
        if m.control_path:
            argv += ["-o", "ControlMaster=auto", "-o", f"ControlPath={m.control_path}",
                     "-o", "ControlPersist=1800"]
        argv += ["-o", "ConnectTimeout=15", m.target, remote_cmd]
        return argv

    def _env_for(self, m: Machine) -> dict[str, str]:
        password = m.password or os.environ.get("FLEET_PASS", "")
        return dict(os.environ, SSHPASS=password) if password else dict(os.environ)

    def _scp_argv(self, m: Machine, remote: str, local: Path) -> list[str]:
        """Fetch direction: remote -> local."""
        return self._scp_base(m) + [remote, str(local)]

    def _scp_upload_argv(self, m: Machine, local: Path, remote: str) -> list[str]:
        """Upload direction: local -> remote (the reverse silently overwrites the local copy)."""
        return self._scp_base(m) + [str(local), remote]

    def _scp_base(self, m: Machine) -> list[str]:
        argv = []
        password = m.password or os.environ.get("FLEET_PASS", "")
        if password:
            argv += ["sshpass", "-e"]
        argv += ["scp"]
        if m.control_path:
            argv += ["-o", "ControlMaster=auto", "-o", f"ControlPath={m.control_path}",
                     "-o", "ControlPersist=1800"]
        return argv

    def _remote(self, m: Machine, remote_cmd: str, timeout: int = 120) -> str:
        env = self._env_for(m)
        return self._with_retry(lambda: self.transport.run(self._ssh_argv(m, remote_cmd), timeout=timeout, env=env))

    def _with_retry(self, call):
        """A dead ControlMaster looks like a random auth failure — re-establish once, then retry."""
        try:
            return call()
        except Exception:
            self.ensure_master()
            return call()

    def ensure_master(self) -> None:
        """(Re)open the multiplexed SSH master for every host that needs one."""
        for m in self.machines.values():
            if not m.control_path or not m.is_windows:
                continue
            sock = Path(m.control_path)
            if sock.exists():
                continue
            password = m.password or os.environ.get("FLEET_PASS", "")
            if not password:
                continue  # no credential in the environment: the operator must re-auth
            argv = ["sshpass", "-e", "ssh",
                    "-o", "PreferredAuthentications=password", "-o", "PubkeyAuthentication=no",
                    "-o", "IdentityAgent=none", "-o", "NumberOfPasswordPrompts=1",
                    "-o", "ConnectTimeout=20", "-o", "StrictHostKeyChecking=no",
                    "-o", "ControlMaster=yes", "-o", f"ControlPath={m.control_path}",
                    "-o", "ControlPersist=1800", "-fN", m.target]
            env = dict(os.environ, SSHPASS=password)
            subprocess.run(argv, env=env, capture_output=True, timeout=60)

    @staticmethod
    def _local_ps() -> str:
        """The controller reads its own process table directly — ssh-to-self is refused."""
        return subprocess.run(["ps", "-axo", "pid,command"], capture_output=True, text=True).stdout

    def _ensure_workdir(self, m: Machine, workdir: str) -> None:
        """Create the remote work dir through PowerShell (cmd quoting loses to the default shell)."""
        if not m.is_windows:
            Path(workdir).mkdir(parents=True, exist_ok=True)
            return
        script = (f"$ProgressPreference='SilentlyContinue'; "
                  f"New-Item -ItemType Directory -Force -Path '{workdir}' | Out-Null; "
                  f"if (Test-Path '{workdir}') {{ 'WORKDIR_OK' }} else {{ 'WORKDIR_MISSING' }}")
        out = self._remote(m, f"powershell -NoProfile -EncodedCommand {encode_powershell(script)}")
        if "WORKDIR_OK" not in out:
            raise RuntimeError(f"workdir not created on {m.name}: {out[:200]}")

    # ---------- status ----------

    def status(self) -> list[dict[str, Any]]:
        out = []
        for m in self.machines.values():
            entry: dict[str, Any] = {"name": m.name, "host": m.host, "role": m.role, "reachable": False}
            try:
                if m.is_windows:
                    raw = self._remote(m, f"powershell -NoProfile -EncodedCommand {encode_powershell(PS_STATUS_SCRIPT)}")
                    entry.update(self._parse_windows_status(raw))
                else:
                    raw = self._local_ps()
                    entry["processes"] = [
                        {"pid": ln.split(None, 1)[0], "name": "proc", "command": ln.split(None, 1)[1] if len(ln.split(None, 1)) > 1 else ""}
                        for ln in raw.splitlines()[1:] if "python" in ln or "node" in ln
                    ]
                    entry["gpu"] = None
                entry["reachable"] = True
            except Exception as exc:  # a dead box is a fact, not a crash
                entry["error"] = str(exc)[:300]
            out.append(entry)
        return out

    @staticmethod
    def _parse_windows_status(raw: str) -> dict[str, Any]:
        procs, gpu = [], None
        for line in raw.splitlines():
            line = line.strip()
            if line.startswith("PROC|"):
                parts = line.split("|", 3)
                if len(parts) == 4:
                    procs.append({"pid": parts[1], "name": parts[2], "command": parts[3]})
            elif line and "," in line and not line.startswith("PROC"):
                f = [x.strip() for x in line.split(",")]
                if len(f) == 3:
                    try:
                        gpu = {"name": f[0], "utilization_pct": int(f[1].replace("%", "").strip()),
                               "memory_used": f[2]}
                    except ValueError:
                        gpu = {"name": f[0], "utilization_pct": None, "memory_used": f[2]}
        return {"processes": procs, "gpu": gpu}

    # ---------- panel scoring ----------

    def panel(self, machine: str, seeds: str, strategy_dir: Path | str,
              out: Path | str | None = None, task: str = "panel") -> dict[str, Any]:
        m = self.machines[machine]
        strategy = Path(strategy_dir)
        files = strategy_filenames(strategy)
        if not files:
            raise ValueError(f"no strategy files in {strategy} (expected some of {STRATEGY_FILES})")
        local_stage = self.workdir_local / machine
        files = stage_strategy(strategy, local_stage)
        normalize_strategy_paths(local_stage)

        workdir = self.paths.get("workdir", {}).get(machine, f"C:/Users/{m.user}/fleet")
        cli = self.paths.get("cli", {}).get(machine, "C:/Users/ghb/duckbench/node_modules/duckbench/dist/main.js")

        self._ensure_workdir(m, workdir)
        for name in files:
            self.transport.scp(self._scp_upload_argv(m, local_stage / name, f"{m.user}@{m.host}:{workdir}/{name}"), env=self._env_for(m))

        remote_json = "out_panel.json"
        # No inner quotes: the path has no spaces, and nested quotes break cmd /c "...".
        remote_cmd = windows_chain_cmd(
            workdir,
            f'node {cli} simulate sprint strategy.json --seeds {seeds} --json > {remote_json} 2> err_panel.txt',
        )
        self._remote(m, remote_cmd, timeout=600)

        local_json = Path(out) if out else (local_stage / remote_json)
        self.transport.scp(self._scp_argv(m, f"{m.user}@{m.host}:{workdir}/{remote_json}", local_json), env=self._env_for(m))
        payload = json.loads(Path(local_json).read_text(encoding="utf-8-sig"))
        seeds_rows = payload.get("seeds", []) or payload.get("results", [])
        res = {
            "ok": bool(payload.get("valid", True)),
            "machine": machine,
            "seeds": seeds_rows,
            "result": payload.get("result"),
            "seed_set": payload.get("seed_set", seeds),
            "artifact": str(local_json),
            "artifact_sha256": sha256_file(local_json),
        }
        append_ledger(self.ledger, {"machine": machine, "task": task, "seed_set": seeds,
                                    "result": res["result"], "ok": res["ok"],
                                    "artifact": res["artifact"], "artifact_sha256": res["artifact_sha256"]})
        return res

    # ---------- fetch ----------

    def fetch(self, machine: str, remote_path: str, local: Path | str, task: str = "fetch") -> dict[str, Any]:
        m = self.machines[machine]
        local = Path(local)
        local.parent.mkdir(parents=True, exist_ok=True)
        self.transport.scp(self._scp_argv(m, f"{m.user}@{m.host}:{remote_path}", local), env=self._env_for(m))
        row = append_ledger(self.ledger, {"machine": machine, "task": task, "artifact": str(local),
                                          "artifact_sha256": sha256_file(local)})
        return row


def status(machines: list[Machine], transport: Any, registry_path: Path | str = DEFAULT_REGISTRY) -> list[dict[str, Any]]:
    """Module-level convenience: status for a roster without constructing a Fleet."""
    return Fleet(machines=machines, transport=transport, registry_path=registry_path).status()


def _cli() -> None:
    import argparse

    ap = argparse.ArgumentParser(prog="fleet", description="multi-machine control plane")
    ap.add_argument("--registry", default=str(DEFAULT_REGISTRY))
    ap.add_argument("--ledger", default=str(DEFAULT_LEDGER))
    sub = ap.add_subparsers(dest="cmd", required=True)

    sub.add_parser("status", help="one line per machine: reachability, our processes, GPU load")

    p = sub.add_parser("panel", help="score a strategy dir on a remote machine")
    p.add_argument("--machine", required=True)
    p.add_argument("--seeds", default="32-63")
    p.add_argument("--strategy-dir", required=True)
    p.add_argument("--out", default=None)

    f = sub.add_parser("fetch", help="copy a remote artifact back and hash it")
    f.add_argument("--machine", required=True)
    f.add_argument("--remote-path", required=True)
    f.add_argument("--local", required=True)

    sub.add_parser("ledger", help="print the ledger tail")

    args = ap.parse_args()
    machines = load_registry(args.registry)
    fl = Fleet(machines=machines, transport=SSHTransport(), ledger=args.ledger, registry_path=args.registry)

    if args.cmd == "status":
        print(json.dumps(fl.status(), ensure_ascii=False, indent=2))
    elif args.cmd == "panel":
        out = fl.panel(args.machine, args.seeds, args.strategy_dir, args.out)
        print(json.dumps({k: v for k, v in out.items() if k != "seeds"}, ensure_ascii=False, indent=2))
    elif args.cmd == "fetch":
        print(json.dumps(fl.fetch(args.machine, args.remote_path, args.local), ensure_ascii=False))
    elif args.cmd == "ledger":
        rows = [json.loads(l) for l in Path(args.ledger).read_text().splitlines() if l.strip()]
        for r in rows[-20:]:
            print(json.dumps(r, ensure_ascii=False))


if __name__ == "__main__":
    _cli()
