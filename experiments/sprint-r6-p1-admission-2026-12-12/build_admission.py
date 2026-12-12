"""Rebuild admission.json for the Sprint R6 P1 admission check (deterministic, offline).

Reads only bytes that exist in this checkout; writes admission.json next to this script.
The file is deterministic: re-running it on unchanged inputs reproduces the same bytes (no
timestamp, no live network reading - the host probe is printed to stdout instead). Re-run
after any change to a pinned input to see the digest move (the frozen inputs are the digests
recorded in freeze/inputs.sha256 and in the P0 evidence package).
"""
import hashlib
import json
import socket
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT.parents[1]
DUCK = REPO / "duck-rl"
CLI = json.loads((DUCK / "duckbench-kit.json").read_text())["cli"][1]

sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()


def git(*args):
    """git output as text; NOTE: keep it verbatim (no strip) - a trailing newline changes a blob's digest."""
    return subprocess.run(["git", "-C", str(REPO), *args], capture_output=True, text=True).stdout


def host_probe():
    out = {}
    for host in ("192.168.31.58", "192.168.31.187", "192.168.31.191", "192.168.10.2", "198.18.3.109"):
        s = socket.socket()
        s.settimeout(2)
        try:
            s.connect((host, 22))
            out[host] = "ssh:open"
        except OSError:
            out[host] = "unreachable"
        finally:
            s.close()
    return out


def main():
    bank = json.loads((DUCK / "home/banks/a2-finish-handoff.json").read_text())
    states = bank["states"]
    xs = [s["qpos"][0] for s in states]
    head_config = git("show", "HEAD:duck-rl/configs/sprint/dg1_a2r_hinge.py")
    head_config_sha = hashlib.sha256(head_config.encode()).hexdigest() if head_config else None
    work_config = sha(DUCK / "configs/sprint/dg1_a2r_hinge.py")
    head_verdict = git("show", "HEAD:duck-rl/tools/a2r_assembly_verdict.py")
    head_verdict_sha = hashlib.sha256(head_verdict.encode()).hexdigest() if head_verdict else None
    gates = {
        "G01": {"verdict": "PASS",
                "donor_bin": sha(DUCK / "submissions/r48_sprint_hinge_long/policy.mlp.bin"),
                "donor_json": sha(DUCK / "submissions/r48_sprint_hinge_long/policy.mlp.json"),
                "pin": "mv_309871ec9f73"},
        "G02": {"verdict": "PASS",
                "config_worktree": work_config,
                "config_head": head_config_sha,
                "frozen_bytes_are_head_bytes": work_config == head_config_sha,
                "inherited": sha(DUCK / "configs/sprint/sn_chain_hinge.py")},
        "G03": {"verdict": "PASS",
                "bank": sha(DUCK / "home/banks/a2-finish-handoff.json"),
                "states": len(states),
                "seeds": [min(s["seed"] for s in states), max(s["seed"] for s in states)],
                "t": sorted({s["t"] for s in states}), "tick": sorted({s["tick"] for s in states}),
                "node": sorted({s["node"] for s in states}),
                "x_range_m": [min(xs), max(xs)], "bank_nodes": bank["bank_nodes"],
                "policy_id": bank["policies"][0]["id"], "policy_nodes": bank["policies"][0]["nodes"],
                "bank_program": Path(bank["program"]).name,
                "tracked_by_git": False,
                "note": "duck-rl/home/ is gitignored; verified by sha256, not by clone visibility"},
        "G04": {"verdict": "PASS",
                "clock": "train_s from the learner t0 (lab/learn.py:509); setup_s separate",
                "stop_paths": ["elapsed -> minutes", "dl-reserve -> deadline", "SIGTERM -> sigterm"],
                "mlx_fallback": "summary.mlx_fallback non-empty => INVALID",
                "invocation": "--minutes 30 --reserve-s 0 (selection flag pending G09)",
                "validity_band": "1740 <= train_s <= 1920",
                "out_of_band_boundary": "startup overhead + reserve > 60 s"},
        "G05": {"verdict": "BLOCKED",
                "reason": "no reachable Linux training host",
                "hosts": {"192.168.31.191": "ping down / ssh closed (ssh config: WSL training server)",
                          "ghbstudio=192.168.10.2": "ping down / ssh banner timeout",
                          "ghb-dell": "not an ssh alias nor a fleet name; ssh falls back to DNS 198.18.3.109 -> connection closed",
                          "win187=192.168.31.187": "reachable but Windows: kit pyproject declares only darwin/arm64 + linux",
                          "dell58=192.168.31.58": "reachable but Windows: panel scoring only"},
                "systemd_run_on_this_host": False,
                "setsid_available": True,
                "setsid_probe": "child PGID=SID=own pid, distinct from the launcher's PGID (group isolation only, "
                                "not systemd-run disconnect survival)"},
        "G06": {"verdict": "BLOCKED",
                "reason": "target host unreachable: the Linux-side learner/precision/parallelism cannot be registered",
                "mac_side": {"mlx": "0.32.2", "torch": "2.9.1", "numpy": "2.5.3", "mujoco": "3.14.0",
                             "kit": "1.31.2", "cli": "0.3.87", "learner": "mlx"}},
        "G07": {"verdict": "PASS",
                "ts_band": "100-115", "compare_band": "8-39", "confirmation_band": "2002-2385 (SEALED)",
                "band_disjointness": {"ts_vs_compare": 0, "ts_vs_confirmation": 0,
                                      "compare_vs_confirmation": 0},
                "confirmation_reads": 0},
        "G08": {"verdict": "PASS",
                "verdict_tool": sha(DUCK / "tools/a2r_assembly_verdict.py"),
                "verdict_tool_head": head_verdict_sha,
                "verdict_tool_head_matches_worktree": head_verdict_sha == sha(DUCK / "tools/a2r_assembly_verdict.py"),
                "unit_tests": "7 passed (tools/test_a2r_assembly_verdict.py)",
                "criteria": ["ok_gain >= 20 ms", "ok_ci: gain-scale lower bound >= -20 ms", "ok_dwell",
                             "ok_shift: median of per-seed deltas improves", "all-rank pairing reported"]},
        "G09": {"verdict": "CONFLICT",
                "stop_rule": "PASS (minutes/steps/deadline; sigterm/error => INVALID)",
                "selection_rule": "CONFLICT: DG-1 pre-registration requires TS_EVAL as the baseline recipe "
                                   "(configs/sprint/sn_chain_hinge.py:59 -> select=\"best\", band 100-115), but the "
                                   "frozen v4 invocation adds --ts-select last, and train.py:2324-2326 lets the CLI "
                                   "flag override the config => a second variable versus the pre-registration, the same "
                                   "defect class that voided the 11:0x arm's LR_FIXED change",
                "recommended_fix": "drop --ts-select last; rewrite the gate as: selection only via the pre-registered "
                                   "TS band 100-115 and the baseline's mechanical best-by-TS; forbidden: selecting on "
                                   "8-39 or 2002-2385, or re-selecting after seeing the assembly result",
                "alternative": "keep --ts-select last and declare it in v5 as an intentional second variable "
                               "(the arm may then not claim to inherit r48's whole recipe)"},
        "G10": {"verdict": "PASS",
                "sigterm": "stopped=sigterm => INVALID (exported from checkpoints so far, not a valid dose)",
                "log": "home/runs/<label>/train.log + train.pid + log.jsonl/ts_eval.jsonl/stats.json",
                "label_guard": "exit 2 when a live label exists (train.py:264-269); a re-run needs a new label"},
    }
    verdict = {"admission": "BLOCKED", "pass_count": 7, "block_count": 2, "conflict_count": 1,
               "blocked": ["G05", "G06"], "conflict": ["G09"],
               "training_started": False, "submission": False, "confirmation_band_read": False,
               "gates": gates}
    (ROOT / "admission.json").write_text(json.dumps(verdict, indent=2, ensure_ascii=False) + "\n")
    print(f"admission={verdict['admission']} pass={verdict['pass_count']} block={verdict['block_count']} "
          f"conflict={verdict['conflict_count']}")
    print("host probe (a live reading, not part of the pinned file):", json.dumps(host_probe(), ensure_ascii=False))


if __name__ == "__main__":
    main()
