#!/usr/bin/env bash
# DG-2 (docs/decisions/2026-12-11-sprint-post-A3-gates.md): screen r52's unscored 40-min run.
# The published arm was `choice: last` with `ts_evals: []`, so "launch training cost 0.10 s"
# (K66 §9) is a verdict about ONE point on that trajectory, not about the trajectory.
#
# Refuses to run while a training lock exists (K62 §6.2 / K25 §9: a concurrent eval starves the
# run beside it). Run it after a3drv_r48_1101 finishes:
#   bash duck-rl/tools/r52_launch_screen.sh
set -euo pipefail
CH=sprint
SEEDS=${SEEDS:-8-39}                        # not 456-471 (A2/A3 in-loop selection set), not 72-455
REPO=$(cd "$(dirname "$0")/../.." && pwd)
cd "$REPO/duck-rl"
CLI=../sources/dbcli/node_modules/.bin/duckbench
PHASE3=$PWD/programs/sprint-phase3-r48.json   # drive+finish carry r48 built in -> bind launch only
SINGLE=$PWD/programs/sprint-fast.json         # one run node -> is the gait itself faster?
R48=$PWD/submissions/r48_sprint_hinge_long/policy.mlp.json
SRC=home/runs/r52_launch_full
OUT=home/evals/r52-launch-screen
TAPS="8257536 12500992 27000832 54050816"     # pre-declared: three intermediates + the published final

if ls "${OMP_LOCK_DIR:-$HOME/.omp/run-locks}"/*.json >/dev/null 2>&1; then
  echo "refusing: a run lock exists (training in progress):" >&2
  ls -1 "${OMP_LOCK_DIR:-$HOME/.omp/run-locks}" >&2; exit 3
fi
mkdir -p "$OUT"
strategy() { # strategy <program> <nodes-csv> <mlp> <file>
  python3 - "$OUT/$4" "$1" "$2" "$3" <<'PY'
import json,sys
dst,prog,nodes,mlp=sys.argv[1:5]
json.dump({"format":"duck-strategy/1","challenge":{"id":"sprint","version":6},"program":prog,
           "moves":[{"nodes":nodes.split(","),"move":mlp}]},open(dst,"w"))
PY
}

for s in $TAPS; do
  src=$SRC/ckpt-$s.onnx; mlp=$OUT/r52-ckpt-$s.mlp.json
  [ -f "$src" ] || { echo "missing $src" >&2; exit 2; }
  [ -f "$mlp" ] || .venv/bin/python tools/to_mlp.py "$src" "$mlp" --check   # --policy takes .mlp.json only
  strategy "$PHASE3" launch  "$mlp" "st-phase3-$s.json"
  strategy "$SINGLE" run     "$mlp" "st-single-$s.json"
done
strategy "$PHASE3" launch "$R48" st-ctrl-phase3.json    # control (a): r48 on the same 3-phase graph
strategy "$SINGLE" run    "$R48" st-ctrl-single.json    # control (b): r48 single node, the incumbent

for st in "$OUT"/st-*.json; do
  name=$(basename "$st" .json); tag=${name#st-}
  "$CLI" simulate $CH "$st" --seeds "$SEEDS" --json > "$OUT/res-$tag.json"
  echo "[$tag] done"
done

.venv/bin/python - "$OUT" <<'PY'
import json,sys,glob,os
out=sys.argv[1]
rows={}
for f in sorted(glob.glob(os.path.join(out,"res-*.json"))):
    d=json.load(open(f)); ps=d["seeds"]
    t=[float(p["finish_t"]) if p.get("finished") else 30.0 for p in ps]
    b=sorted(t); h=max(1,len(t)//2)
    rows[os.path.basename(f)[4:-5]]=(sum(b[:h])/h, sum(1 for p in ps if p.get("finished")), len(t), t)
base=rows.get("ctrl-single")
for k,(bh,n,t,_) in sorted(rows.items(), key=lambda kv: kv[1][0]):
    d="" if not base else f"  vs r48 single {bh-base[0]:+.4f}"
    print(f"{k:<18} best-half {bh:.4f}  finished {n}/{t}{d}")
print("\nalso report, per pair, from the same JSON: first_fall_t (pre- vs post-line falls),")
print("timeline node entries (was the loss at the 0.3 s handoff or after it?), and newly-lost vs")
print("newly-rescued seeds separately from best-half (K54 §3). A tap that beats final r52 but")
print("loses to r48 single-node is a CHECKPOINT-SELECTION finding, not a launch-phase gain.")
PY
