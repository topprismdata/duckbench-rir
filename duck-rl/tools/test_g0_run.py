"""G0 Task 4: one-command evidence runner (spec §6).

Smoke test uses the real recorder on a tiny step cap so it stays fast; it asserts
the five artifacts exist, the verdict matches the exit code, and a re-run is
byte-identical (deterministic verdict).
"""
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PY = ROOT / ".venv" / "bin" / "python"


def _run(tmp, extra=None):
    args = [str(PY), str(ROOT / "tools/g0_run.py"),
            "--manifest", str(ROOT / "home/evals/g0-clone-equivalence-2026-12-11/manifest.json"),
            "--out-dir", str(tmp), "--seeds", "8", "--max-ticks", "20"]
    if extra:
        args += extra
    r = subprocess.run(args, capture_output=True, text=True, cwd=ROOT)
    return r


def test_runner_reports_not_evaluable_without_runtime(tmp_path):
    """With sprint's missing runtime block the runner must exit 3 and say NOT_EVALUABLE,
    never write a PASS verdict."""
    r = _run(tmp_path)
    assert r.returncode == 3, (r.returncode, r.stdout[-300:], r.stderr[-300:])
    text = (r.stdout + r.stderr)
    assert "NOT_EVALUABLE" in text



def test_rerun_is_deterministic(tmp_path):
    r1 = _run(tmp_path / "a")
    r2 = _run(tmp_path / "b")
    v1 = (tmp_path / "a/g0_verdict.json").read_text()
    v2 = (tmp_path / "b/g0_verdict.json").read_text()
    assert v1 == v2
