#!/usr/bin/env python3
"""Official-CLI gates for mamas-brood RL-R2 (PREREG.md section 3 — frozen 2026-12-26).

Usage:
  python3 gate.py baseline     # export formal1 best ckpt -> measure vs house:hard (gate_baseline.json)
  python3 gate.py sanity60     # 60-min health gate: best ckpt so far vs house:easy, seeds 0-31 (>=70%)
  python3 gate.py promote120   # 120-min gate: vs house:hard seeds 8-39 (>=55% + paired vs baseline) -> submit?

The official CLI (`duckbench simulate`) is the ONLY gate source (K110 erratum: local TS overestimates).
All runs use an isolated DUCKBENCH_HOME and NO_UPLOAD=1; nothing uploads from here.
"""
import json
import os
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
WT = HERE.parents[2]              # .../graph-decisions-duckbench-rir-e09-launch
DUCK = WT / "duck-rl"
ISO = HERE / "iso-home"           # isolated DUCKBENCH_HOME for all gate reads
CLI = os.environ.get("DUCKBENCH_CLI", "duckbench")

SEEDS_SANITY = "0-31"
SEEDS_MAIN = "8-39"


def _run(cmd, label):
    env = dict(os.environ)
    env["DUCKBENCH_HOME"] = str(ISO)
    env["NO_UPLOAD"] = "1"
    r = subprocess.run(cmd, shell=True, capture_output=True, text=True, env=env, timeout=1800)
    out = ISO / "runs"
    return r, out


def _best_ckpt(minutes_floor=0):
    run = DUCK / "home" / "runs" / "mamas-brood-rl2-pbrs"
    cks = sorted(run.glob("ckpt-*.pt"), key=lambda p: int(p.stem.split("-")[1]))
    cks = [c for c in cks if int(c.stem.split("-")[1]) >= minutes_floor]
    return cks[-1] if cks else None


def _ckpt_strategy(ckpt: Path, out: Path):
    """Bind the ckpt's policy on the trained nodes via the start program (seek/home trained)."""
    r = subprocess.run(f"cd {DUCK} && .venv/bin/python - <<'EOF'\n"
                       f"import json\n"
                       f"prog = json.load(open('programs/mamas-brood-train3.json'))\n"
                       f"for n in prog['nodes']:\n"
                       f"    if n.get('node') in ('seek','home'):\n"
                       f"        n['move'] = {json.dumps(str(ckpt.with_suffix('.onnx')))}\n"
                       f"json.dump(prog, open({json.dumps(str(out))}, 'w'), ensure_ascii=False)\n"
                       f"EOF", shell=True, capture_output=True, text=True)
    if r.returncode != 0:
        print(r.stderr, file=sys.stderr)
        sys.exit(2)


def _match(strategy: Path, opponent: str, seeds: str, tag: str) -> dict:
    strat = HERE / f"strategy-{tag}.json"
    _ckpt_strategy(strategy, strat)
    out_dir = HERE / f"gate-{tag}"
    r, runs = _run(f"cd {DUCK} && {CLI} simulate mamas-brood {strategy} --opponent {opponent} "
                   f"--seeds {seeds} --model topprism/duck-rl-rl2-pbrs --brief --out {out_dir}", tag)
    res = out_dir / "results.json"
    if not res.exists():
        print(r.stdout[-2000:], r.stderr[-2000:], file=sys.stderr)
        sys.exit(3)
    d = json.loads(res.read_text(encoding="utf-8"))
    return d


def _winrate(results: dict) -> tuple[float, int, int]:
    wins = losses = 0
    for s in results.get("seeds", []):
        for rnd in s.get("rounds", []):
            res = rnd.get("result") or rnd.get("outcome")
            if res == "W":
                wins += 1
            elif res == "L":
                losses += 1
    n = wins + losses
    return (wins / n if n else 0.0), wins, n


def main() -> int:
    mode = sys.argv[1] if len(sys.argv) > 1 else ""
    if mode == "baseline":
        # baseline = formal1 best (the 10.2M-step ckpt), same harness
        strat = HERE / "strategy-formal1.json"
        _ckpt_strategy(DUCK / "home/runs/mamas-brood-formal1/ckpt-10002432.pt", strat)
        out_dir = HERE / "gate-baseline"
        r, runs = _run(f"cd {DUCK} && {CLI} simulate mamas-brood {strat} --opponent house:hard "
                       f"--seeds {SEEDS_MAIN} --brief --out {out_dir}", "baseline")
        res = out_dir / "results.json"
        wr, w, n = _winrate(json.loads(res.read_text(encoding="utf-8")))
        (HERE / "gate_baseline.json").write_text(json.dumps(
            {"opponent": "house:hard", "seeds": SEEDS_MAIN, "wins": w, "n": n, "win_rate": wr,
             "source": "formal1 ckpt-10002432"}, indent=1))
        print(f"baseline vs house:hard: {w}/{n} = {wr:.3f}")
        return 0

    if mode == "sanity60":
        ck = _best_ckpt()
        if ck is None:
            print("no ckpt yet"); return 1
        d = _match(ck, "house:easy", SEEDS_SANITY, "sanity60")
        wr, w, n = _winrate(d)
        ok = wr >= 0.70
        print(f"sanity60 vs house:easy: {w}/{n} = {wr:.3f} -> {'PASS (continue)' if ok else 'FAIL (stop-loss)'}")
        return 0 if ok else 4

    if mode == "promote120":
        ck = _best_ckpt()
        d = _match(ck, "house:hard", SEEDS_MAIN, "promote120")
        wr, w, n = _winrate(d)
        base = json.loads((HERE / "gate_baseline.json").read_text())
        pr, pw, pn = base["win_rate"], base["wins"], base["n"]
        delta = wr - pr
        checks = {
            "hard_winrate>=0.55": wr >= 0.55,
            "paired_delta>=0.15": delta >= 0.15,
            "beats_program_ceiling": wr > 0.40,
        }
        submit = all(checks.values())
        print(json.dumps({"hard_winrate": wr, "wins": w, "n": n, "baseline": pr, "delta": delta,
                          "checks": checks, "submit": submit,
                          "stop_loss": wr < 0.45}, indent=1))
        (HERE / "gate_promote120.json").write_text(json.dumps(
            {"hard_winrate": wr, "wins": w, "n": n, "baseline_winrate": pr, "delta": delta,
             "checks": checks, "submit": submit}, indent=1))
        return 0

    print(__doc__)
    return 1


if __name__ == "__main__":
    sys.exit(main())
