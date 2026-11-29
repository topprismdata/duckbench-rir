"""Sweep a challenge's program command knobs locally (zero training) and rank the variants.

Usage: python sweep.py <challenge> <seedset> <seeds> <base_program.json> <move_alias> <node> <sweep.json>
sweep.json: {"node": "run", "grid": {"vy": [...], "wz": [...]}}  -- each key is a params key to vary
Prints one line per variant: result, then the best on top.
"""
import json
import subprocess
import sys
import tempfile
from pathlib import Path

CLI = str(Path("sources/dbcli/node_modules/.bin/duckbench").resolve())
# On Windows the .bin shim is a shell script, not an executable: call node on the real entry point.
NODE_CLI = ["node", str(Path("sources/dbcli/node_modules/duckbench/dist/main.js").resolve())]
if not Path(CLI).exists() or not CLI.lower().endswith(".exe"):
    CLI = None


def simulate(challenge, program, strategy_move, node, seeds):
    version = int(subprocess.run(
        (NODE_CLI if CLI is None else [CLI]) + ["get-challenge", challenge, "--json"],
        capture_output=True, text=True, timeout=300, cwd=".",
    ).stdout.partition('"version":')[2].partition(",")[0].strip() or 1)
    with tempfile.TemporaryDirectory() as td:
        prog = Path(td) / "program.json"
        strat = Path(td) / "strategy.json"
        prog.write_text(json.dumps(program, ensure_ascii=False), encoding="utf-8")
        strat.write_text(json.dumps({
            "format": "duck-strategy/1",
            "challenge": {"id": challenge, "version": version},
            "program": "program.json",
            "moves": [{"nodes": [node], "move": strategy_move}],
        }, ensure_ascii=False), encoding="utf-8")
        out = subprocess.run(
            (NODE_CLI if CLI is None else [CLI]) +
            ["simulate", challenge, str(strat), "--seeds", seeds, "--json"],
            capture_output=True, text=True, timeout=900, cwd=".",
        )
        txt = out.stdout
        i = txt.find("{")
        if i < 0:
            return None, (out.stderr or txt)[-300:]
        d = json.loads(txt[i:])
        return d.get("result"), d.get("summary", "")[:160]


def main():
    challenge, seeds, base, move, node, sweepf = sys.argv[1:7]
    program = json.loads(Path(base).read_text(encoding="utf-8"))
    sweep = json.loads(Path(sweepf).read_text(encoding="utf-8"))
    grid = sweep["grid"]
    keys = list(grid)
    results = []
    combos = [{}]
    for k in keys:
        combos = [dict(c, **{k: v}) for c in combos for v in grid[k]]
    print(f"# {challenge}: {len(combos)} variants on seeds {seeds}", flush=True)
    for combo in combos:
        p = json.loads(json.dumps(program))
        target = p["nodes"].get(sweep.get("node", node), {})
        params = dict(target.get("params", {}))
        params.update(combo)
        target["params"] = params
        res, note = simulate(challenge, p, move, node, seeds)
        if res is None:
            print(f"  {combo} -> ERROR {note}", flush=True)
            continue
        results.append((res, combo))
        print(f"  {json.dumps(combo, ensure_ascii=False):44s} -> {res}", flush=True)
    results.sort(key=lambda t: -t[0] if challenge not in ("wheel", "cliff") else t[0])
    print(f"# best: {results[0][1]} -> {results[0][0]}", flush=True)


if __name__ == "__main__":
    main()
