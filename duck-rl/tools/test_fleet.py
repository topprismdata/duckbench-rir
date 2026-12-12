"""Fleet framework — behaviour tests (no network; fake transport).

Covers the four capabilities the champion campaign needs from three machines:
  registry   — machine roster with per-host transport settings, no secrets in the repo
  status     — one call shows every box: reachability, our python/node processes, GPU load
  panel      — file-in/file-out scoring with a per-seed result ledger
  ledger     — append-only record of every remote action with artifact digests

The remote shells are the documented traps (PowerShell 5.1 has no `&&`, sshd throttles
re-auth, node stdout must never be parsed through PowerShell), so the command builders are
tested byte-for-byte rather than assumed.
"""
from __future__ import annotations

import json
import subprocess
import tempfile
import unittest
from pathlib import Path

import fleet  # noqa: E402  (same directory)

TOOLS = Path(__file__).resolve().parent
REGISTRY = TOOLS.parent / "fleet" / "machines.json"


class FakeTransport:
    """Stands in for SSH; returns canned stdout keyed by a substring of the argv."""

    def __init__(self, responses: dict[str, str] | None = None, raises: set[str] | None = None):
        self.responses = responses or {}
        self.raises = raises or set()
        self.calls: list[list[str]] = []
        self.scp_calls: list[tuple[str, str]] = []
        self.files: dict[str, bytes] = {}

    def run(self, argv: list[str], timeout: int = 120, env=None) -> str:
        self.calls.append(argv)
        joined = " ".join(argv)
        for key in self.raises:
            if key in joined:
                raise subprocess.TimeoutExpired(argv, timeout, output="", stderr="timeout")
        for key, value in self.responses.items():
            if key in joined:
                return value
        if "EncodedCommand" in joined:
            return "WORKDIR_OK"
        return ""

    def scp(self, argv: list[str], timeout: int = 300, env=None) -> None:
        self.calls.append(argv)
        a, b = argv[-2], argv[-1]
        remote, local = (a, b) if self._is_remote(a) else (b, a)
        self.scp_calls.append((remote, local))
        if remote in self.files:
            Path(local).write_bytes(self.files[remote])
        elif remote.endswith("out_panel.json"):
            payload = self.responses.get("__panel_json__")
            if payload is not None:
                Path(local).write_text(payload, encoding="utf-8")

    @staticmethod
    def _is_remote(path: str) -> bool:
        return "@" in path and ":" in path.split("@", 1)[1]


PANEL_JSON = {
    "valid": True,
    "result": 2.2263,
    "seed_set": "32-63",
    "seeds": [
        {"seed": 32, "result": 2.10, "finished": True, "finish_t": 2.10},
        {"seed": 33, "result": 2.20, "finished": True, "finish_t": 2.20},
        {"seed": 34, "result": 30.0, "finished": False, "finish_t": None},
    ],
}


class Registry(unittest.TestCase):
    def test_loads_machine_roster(self):
        machines = fleet.load_registry(REGISTRY)
        self.assertGreaterEqual(len(machines), 3)
        names = {m.name for m in machines}
        self.assertIn("mac", names)
        for m in machines:
            self.assertTrue(m.host)
            self.assertTrue(m.platform in ("mac", "windows"))
            self.assertFalse(m.password, "secrets must not live in the registry file")

    def test_rejects_incomplete_machine_entry(self):
        with tempfile.TemporaryDirectory() as td:
            bad = Path(td) / "m.json"
            bad.write_text(json.dumps({"machines": [{"name": "x", "host": "h"}]}))
            with self.assertRaises(fleet.RegistryError):
                fleet.load_registry(bad)


class Status(unittest.TestCase):
    def test_reports_processes_and_gpu_per_machine(self):
        ps_out = (
            "$ProgressPreference='SilentlyContinue'; Get-CimInstance Win32_Process | "
            "Where-Object {$_.Name -match 'python|node'} | ForEach-Object { "
            '"PROC|$($_.ProcessId)|$($_.Name)|$($_.CommandLine)" }; '
            "nvidia-smi --query-gpu=name,utilization.gpu,memory.used --format=csv,noheader"
        )
        payload = (
            "PROC|53452|python.exe|C:\\Users\\ghb\\dg14\\dg14_es.py --mode search\n"
            "PROC|51568|node.exe|node main.js simulate sprint strategy.json --seeds 32-63\n"
            "NVIDIA GeForce RTX 3080 Ti, 42 %, 1697 MiB\n"
        )
        tr = FakeTransport(responses={"EncodedCommand": payload})
        st = fleet.status(machines=fleet.load_registry(REGISTRY), transport=tr)
        by_name = {s["name"]: s for s in st}
        self.assertTrue(by_name["win187"]["reachable"])
        self.assertEqual(by_name["win187"]["gpu"]["utilization_pct"], 42)
        self.assertEqual(len(by_name["win187"]["processes"]), 2)
        self.assertIn("dg14_es.py", by_name["win187"]["processes"][0]["command"])

    def test_unreachable_machine_is_reported_not_raised(self):
        tr = FakeTransport(raises={"192.168.31.187": ""})
        st = fleet.status(machines=fleet.load_registry(REGISTRY), transport=tr)
        by_name = {s["name"]: s for s in st}
        self.assertFalse(by_name["win187"]["reachable"])
        self.assertIn("error", by_name["win187"])
        self.assertTrue(by_name["mac"]["reachable"])

    def test_status_command_uses_powershell_encoded_command(self):
        tr = FakeTransport(responses={"EncodedCommand": ""})
        fleet.status(machines=fleet.load_registry(REGISTRY), transport=tr)
        argv = [a for a in tr.calls if "EncodedCommand" in " ".join(a)][0]
        encoded = argv[-1].split()[-1]
        self.assertEqual(fleet.decode_powershell(encoded).count("Get-CimInstance"), 1)


class Panel(unittest.TestCase):
    def _fleet(self, transport, td):
        machines = fleet.load_registry(REGISTRY)
        return fleet.Fleet(machines=machines, transport=transport, workdir_local=Path(td))

    def test_panel_scores_and_records_per_seed_ledger(self):
        with tempfile.TemporaryDirectory() as td:
            strategy = Path(td) / "strat"
            strategy.mkdir()
            (strategy / "strategy.json").write_text("{}")
            (strategy / "policy.mlp.bin").write_bytes(b"\x00\x01")
            tr = FakeTransport(responses={"--json": json.dumps(PANEL_JSON), "__panel_json__": json.dumps(PANEL_JSON)})
            fl = self._fleet(tr, td)
            out = Path(td) / "out.json"
            res = fl.panel(machine="dell58", seeds="32-63", strategy_dir=strategy, out=out)
            self.assertTrue(res["ok"], res)
            self.assertEqual(res["result"], 2.2263)
            self.assertEqual(len(res["seeds"]), 3)
            self.assertTrue(out.exists())
            self.assertTrue(res["artifact_sha256"])

    def test_panel_refuses_to_parse_node_stdout_through_powershell(self):
        """The documented trap: node stdout must never be parsed by PowerShell.

        The remote side writes the JSON to a file; we fetch that file. A run whose
        remote command pipes stdout into PowerShell parsing is rejected.
        """
        with tempfile.TemporaryDirectory() as td:
            strategy = Path(td) / "strat"
            strategy.mkdir()
            (strategy / "strategy.json").write_text("{}")
            tr = FakeTransport(responses={"--json": json.dumps(PANEL_JSON), "__panel_json__": json.dumps(PANEL_JSON)})
            fl = self._fleet(tr, td)
            fl.panel(machine="dell58", seeds="32-63", strategy_dir=strategy, out=Path(td) / "o.json")
            remote_cmds = [a for a in tr.calls if "simulate" in " ".join(a)]
            self.assertTrue(remote_cmds)
            for argv in remote_cmds:
                joined = " ".join(argv)
                self.assertIn("> out", joined)          # redirected to a file
                self.assertNotIn("ConvertFrom-Json", joined)

    def test_upload_direction_is_local_to_remote(self):
        """A reversed scp pulls the stale remote copy over the local one and scores the wrong file."""
        with tempfile.TemporaryDirectory() as td:
            strategy = Path(td) / "strat"
            strategy.mkdir()
            (strategy / "strategy.json").write_text(json.dumps({
                "format": "duck-strategy/1", "program": "program.json",
                "moves": [{"nodes": ["run"], "move": "policy.mlp.json"}]}))
            (strategy / "program.json").write_text("{}")
            (strategy / "policy.mlp.json").write_text("{}")
            tr = FakeTransport(responses={"--json": json.dumps(PANEL_JSON), "__panel_json__": json.dumps(PANEL_JSON)})
            fl = self._fleet(tr, td)
            fl.panel(machine="dell58", seeds="32-63", strategy_dir=strategy, out=Path(td) / "o.json")
            uploads = [(r, l) for r, l in tr.scp_calls if not r.endswith("out_panel.json")]
            self.assertGreaterEqual(len(uploads), 3)
            for remote, local in uploads:
                self.assertIn("@", remote, "upload target must be the remote path")
                self.assertTrue(Path(local).exists(), "local source must still exist after upload")
                self.assertNotIn("/Users/guohongbin", remote, "no Mac path may reach the remote side")
            fetches = [(r, l) for r, l in tr.scp_calls if r.endswith("out_panel.json")]
            self.assertEqual(len(fetches), 1)
            self.assertTrue(fetches[0][1].endswith(".json"))

    def test_cross_machine_compare_flags_seed_level_divergence(self):
        a = {"seeds": [{"seed": 1, "result": 2.1, "finish_t": 2.1}, {"seed": 2, "result": 2.2, "finish_t": 2.2}]}
        b = {"seeds": [{"seed": 1, "result": 2.1, "finish_t": 2.1}, {"seed": 2, "result": 30.0, "finish_t": None}]}
        cmp = fleet.compare_panels(a, b)
        self.assertEqual(cmp["seeds_compared"], 2)
        self.assertEqual(cmp["mismatched_seeds"], [2])
        self.assertEqual(cmp["identical"], False)


class Ledger(unittest.TestCase):
    def test_append_is_durable_and_hash_stamped(self):
        with tempfile.TemporaryDirectory() as td:
            ledger = Path(td) / "fleet-ledger.jsonl"
            art = Path(td) / "a.json"
            art.write_text('{"x":1}')
            fleet.append_ledger(ledger, {"machine": "dell58", "task": "panel", "result": 2.2263})
            fleet.append_ledger(ledger, {"machine": "dell58", "task": "panel",
                                         "artifact": str(art), "artifact_sha256": fleet.sha256_file(art)})
            rows = [json.loads(l) for l in ledger.read_text().splitlines() if l.strip()]
            self.assertEqual(len(rows), 2)
            self.assertTrue(all("ts" in r and "machine" in r for r in rows))
            self.assertEqual(rows[-1]["artifact_sha256"], fleet.sha256_file(art))

    def test_ledger_never_truncates_existing_records(self):
        with tempfile.TemporaryDirectory() as td:
            ledger = Path(td) / "l.jsonl"
            ledger.write_text('{"machine":"x","task":"old"}\n')
            fleet.append_ledger(ledger, {"machine": "y", "task": "new"})
            text = ledger.read_text()
            self.assertIn('"old"', text)
            self.assertIn('"new"', text)


class CommandBuilders(unittest.TestCase):
    def test_windows_command_uses_cmd_quoting_for_chaining(self):
        """PowerShell 5.1 rejects `&&`; the remote command must run under cmd /c with quotes."""
        cmd = fleet.windows_chain_cmd("C:/Users/ghb/fleet", "node main.js simulate sprint strategy.json --seeds 32-63 --json > out.json")
        self.assertIn("cmd /c", cmd)
        self.assertIn("cd /d C:/Users/ghb/fleet", cmd)
        self.assertIn("&&", cmd)

    def test_powershell_payload_is_utf16le_base64(self):
        script = "Get-CimInstance Win32_Process"
        encoded = fleet.encode_powershell(script)
        self.assertEqual(fleet.decode_powershell(encoded), script)

    def test_strategy_upload_uses_bare_filenames(self):
        """Absolute Mac paths break on Windows; the shipped dir must be self-contained."""
        with tempfile.TemporaryDirectory() as td:
            strategy = Path(td) / "s"
            strategy.mkdir()
            (strategy / "strategy.json").write_text("{}")
            (strategy / "policy.mlp.bin").write_bytes(b"x")
            names = fleet.strategy_filenames(strategy)
            self.assertEqual(sorted(names), ["policy.mlp.bin", "strategy.json"])
            for n in names:
                self.assertNotIn("/", n)


if __name__ == "__main__":
    unittest.main(verbosity=2)
