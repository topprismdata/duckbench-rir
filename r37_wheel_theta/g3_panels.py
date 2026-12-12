#!/usr/bin/env python3
"""Frozen-gate panel runner + paired per-seed stats for the r37 wheel campaign.

Protocol (P0-FREEZE v0.2.5 §4/§5, docs/P0-freeze-2026-12-01.md):
  * decision metric = deterministic local eval: S 8-39 (32 seeds, best-16-of-32),
    H 128-191 (64 seeds, best-32-of-64), F 256-319 (64 seeds, best-32-of-64);
    a run that never finishes counts 15 s.
  * G2 gate: 32 paired seeds, Δ̄ ≤ -0.084 s and 95% CI upper < 0; best-16 reported separately.
  * G3 H/F: direction gate Δ̄ < 0 vs the E0 matched-steps reference, full DNF disclosure.
  * TS 100-115 = dev/selection pool and the end-of-campaign regression check.

Every panel runs with an isolated HOME + DUCKBENCH_HOME + DUCKBENCH_SYNC_DETACHED=1 +
DUCKBENCH_NO_UPLOAD=1, so the panel reports on_site "no" (nothing is uploaded), and the
panel's own executed `moves` id is checked against sha256(policy.mlp.bin)[:12] (the skill's
weight-mixing check: a declared move and an executed move that disagree invalidate the arm).

Usage:
  python g3_panels.py --ckpt <ckpt.pt> --label <name> --pools S,H [--ref-ckpt <ckpt.pt> --ref-label <name>]
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import random
import shutil
import statistics as st
import subprocess
import sys
import tempfile
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
KIT = REPO / "duck-rl"
POOLS = {"S": ("8", 39, 16), "H": ("128", 191, 32), "F": ("256", 319, 32), "TS": ("100", 115, 8)}
DNF_S = 15.0
THRESHOLD_S = 0.084


def kit_cli() -> list[str]:
    return list(json.loads((KIT / "duckbench-kit.json").read_text())["cli"])


def pool_of(panel: dict) -> str:
    seeds = sorted(s["seed"] for s in panel["seeds"])
    lo, hi = seeds[0], seeds[-1]
    for name, (a, b, _k) in POOLS.items():
        if lo == int(a) and hi == int(b):
            return name
    return f"{lo}-{hi}"


def best_k_of(pool: str, n: int) -> int:
    if pool in POOLS:
        return POOLS[pool][2]
    return max(1, n // 2)


def build_submission(ckpt: Path, out_dir: Path, note: str) -> str:
    """Convert a checkpoint .pt to policy.mlp.json and wrap it in a duck-strategy/1 submission."""
    ckpt = ckpt.expanduser().resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    shutil.copy(KIT / "submissions/r37_wheel_chain/program.json", out_dir / "program.json")
    proc = subprocess.run(
        [str(KIT / ".venv/bin/python"), "tools/to_mlp.py", str(ckpt), str(out_dir / "policy.mlp.json")],
        cwd=KIT, check=True, capture_output=True, text=True,
    )
    digest = hashlib.sha256((out_dir / "policy.mlp.bin").read_bytes()).hexdigest()[:12]
    pin = f"mv_{digest}"
    sub = json.loads((KIT / "submissions/r37_wheel_chain/submission.json").read_text())
    sub["moves"][0]["pin"] = pin
    sub["notes"] = note
    (out_dir / "submission.json").write_text(json.dumps(sub, indent=1))
    print(f"  [{note}] to_mlp ok; pin {pin}")
    return pin


def run_panel(sub_dir: Path, seeds: str) -> dict:
    home = Path(tempfile.mkdtemp())
    env = dict(os.environ)
    env.update(
        HOME=str(home),
        DUCKBENCH_HOME=str(home / ".duckbench-player"),
        DUCKBENCH_SYNC_DETACHED="1",
        DUCKBENCH_NO_UPLOAD="1",
    )
    cmd = kit_cli() + ["simulate", "wheel", str(sub_dir / "submission.json"), "--seeds", seeds, "--json"]
    proc = subprocess.run(cmd, cwd=REPO, env=env, capture_output=True, text=True)
    if proc.returncode != 0:
        raise RuntimeError(f"panel failed ({proc.returncode}): {proc.stderr.strip()[:400]}")
    return json.loads(proc.stdout)


def check_panel(panel: dict, expected_pin: str | None) -> None:
    if panel.get("on_site") != "no":
        raise RuntimeError(f"panel on_site={panel.get('on_site')!r} (expected 'no': the run must not upload)")
    if expected_pin:
        executed = " ".join(panel.get("moves") or [])
        if expected_pin not in executed:
            raise RuntimeError(f"executed moves {executed!r} do not carry the expected pin {expected_pin}")


def per_seed(panel: dict) -> tuple[dict, list[int]]:
    values, dnfs = {}, []
    for s in panel["seeds"]:
        if s["finished"]:
            values[s["seed"]] = float(s["result"])
        else:
            values[s["seed"]] = DNF_S
            dnfs.append(s["seed"])
    return values, dnfs


def best_k(values: dict, k: int) -> float:
    return sum(sorted(values.values())[:k]) / k


def paired(cand: dict, base: dict, bootstrap_seed: int = 20261212, draws: int = 10000) -> dict:
    seeds = sorted(set(cand) & set(base))
    deltas = [cand[s] - base[s] for s in seeds]
    n = len(deltas)
    mean = st.mean(deltas)
    se = st.stdev(deltas) / math.sqrt(n)
    tcrit = 2.02 if n > 30 else 2.04
    rnd = random.Random(bootstrap_seed)
    boots = sorted(sum(deltas[rnd.randrange(n)] for _ in range(n)) / n for _ in range(draws))
    return {
        "n": n,
        "mean_delta": mean,
        "t95ci": (mean - tcrit * se, mean + tcrit * se),
        "boot95ci": (boots[int(0.025 * draws)], boots[int(0.975 * draws) - 1]),
        "cand_faster": sum(1 for d in deltas if d < 0),
        "cand_slower": sum(1 for d in deltas if d > 0),
    }


def describe(label: str, panel: dict) -> dict:
    pool = pool_of(panel)
    values, dnfs = per_seed(panel)
    k = best_k_of(pool, len(values))
    out = {
        "label": label,
        "run_id": panel["run_id"],
        "pool": pool,
        "result": panel["result"],
        "best_k": k,
        "best_k_mean": best_k(values, k),
        "finished": panel.get("finished"),
        "dnf_seeds": dnfs,
        "worst": max(values.values()),
        "on_site": panel.get("on_site"),
        "executed_moves": panel.get("moves"),
    }
    print(
        f"[{label}] pool {pool} run {panel['run_id']} | result {panel['result']} "
        f"| best-{k}-of-{len(values)} {out['best_k_mean']:.4f} | finished {out['finished']} "
        f"| DNF {dnfs or 'none'} | worst {out['worst']:.2f} | on_site {out['on_site']} "
        f"| executed {out['executed_moves']}"
    )
    return out


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--ckpt", type=Path, help="checkpoint .pt to evaluate (the candidate arm)")
    ap.add_argument("--label", default="candidate", help="label for the candidate arm")
    ap.add_argument("--pools", default="S", help="comma list of pools: S,H,F,TS")
    ap.add_argument("--ref-ckpt", type=Path, help="reference checkpoint .pt (E0 matched steps)")
    ap.add_argument("--ref-label", default="E0 matched-steps")
    ap.add_argument("--out-dir", type=Path, help="where to write the panel JSONs")
    args = ap.parse_args()

    out_dir = args.out_dir or Path(tempfile.mkdtemp())
    out_dir.mkdir(parents=True, exist_ok=True)
    pools = [p.strip() for p in args.pools.split(",") if p.strip()]

    arms: dict[str, dict[str, dict]] = {}
    panels: dict[tuple[str, str], dict] = {}

    for ckpt, label, pin_only in ((args.ckpt, args.label, False), (args.ref_ckpt, args.ref_label, True)):
        if not ckpt:
            continue
        sub = out_dir / f"sub-{label}"
        pin = build_submission(ckpt, sub, label)
        for pool in pools:
            seeds = f"{POOLS[pool][0]}-{POOLS[pool][1]}" if pool in POOLS else pool
            panel = run_panel(sub, seeds)
            check_panel(panel, pin)
            arms.setdefault(pool, {})[label] = describe(label, panel)
            panels[(pool, label)] = panel
            (out_dir / f"panel-{label}-{pool}-{panel['run_id']}.json").write_text(json.dumps(panel, indent=1))

    print("\n=== paired per-seed deltas (candidate - reference; DNF = 15 s) ===")
    for pool, arm_map in arms.items():
        if len(arm_map) < 2:
            continue
        ref_name = args.ref_label if args.ref_label in arm_map else list(arm_map)[-1]
        cand_name = next(n for n in arm_map if n != ref_name)
        cand_vals, cand_dnf = per_seed(panels[(pool, cand_name)])
        ref_vals, ref_dnf = per_seed(panels[(pool, ref_name)])
        stats = paired(cand_vals, ref_vals)
        stats["cand_dnf_seeds"] = cand_dnf
        stats["ref_dnf_seeds"] = ref_dnf
        if ref_dnf:
            keep = [s for s in sorted(cand_vals) if s not in set(ref_dnf)]
            stats["mean_delta_excluding_ref_dnf"] = st.mean([cand_vals[s] - ref_vals[s] for s in keep])
            stats["n_excluding_ref_dnf"] = len(keep)
        stats["best_k_delta"] = arm_map[cand_name]["best_k_mean"] - arm_map[ref_name]["best_k_mean"]
        print(f"\n[{pool}] {cand_name} vs {ref_name}")
        print(json.dumps(stats, indent=2, default=str))
        if pool == "S":
            verdict = "PASS" if (stats["mean_delta"] <= -THRESHOLD_S and stats["t95ci"][1] < 0) else "FAIL"
            print(f"  G2 gate (Δ̄ ≤ -{THRESHOLD_S} s and 95% CI upper < 0): {verdict}")
        else:
            verdict = "PASS" if stats["mean_delta"] < 0 else "FAIL"
            print(f"  {pool} direction gate (Δ̄ < 0): {verdict}  [DNF disclosure: candidate {cand_dnf or 'none'} | reference {ref_dnf or 'none'}]")
    return 0


if __name__ == "__main__":
    sys.exit(main())
