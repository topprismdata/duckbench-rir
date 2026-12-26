#!/bin/bash
# Wheel P1 gate panels (PREREG s3): candidate + champion reference, S pool 1360-1487,
# official CLI, isolated DUCKBENCH_HOME + DUCKBENCH_NO_UPLOAD=1. Zero upload, zero quota.
# Usage: bash gate_run.sh <candidate-submission-dir>
set -e
CAND="${1:?candidate submission dir}"
ROOT="/Users/guohongbin/.omp/wt/graph-decisions-duckbench-rir-e09-launch"
KIT="$ROOT/duck-rl"
EXP="$ROOT/experiments/wheel-p1-push-2026-12-26"
CLI="$HOME/.duckbench-player/cli/node_modules/.bin/duckbench"
SEEDS="1360-1423 1424-1487"
export DUCKBENCH_HOME=/tmp/wheel-p1-gate-home
export DUCKBENCH_NO_UPLOAD=1
mkdir -p "$DUCKBENCH_HOME" "$EXP/gate"

REF="$EXP/gate/ref-champion"
if [ ! -f "$REF/submission.json" ]; then
  mkdir -p "$REF"
  cp "$KIT/submissions/r37_wheel_chain_champ/policy.mlp.json" "$KIT/submissions/r37_wheel_chain_champ/policy.mlp.bin" "$REF/"
  cp "$KIT/programs/wheel-run.json" "$REF/program.json"
  python3 - "$REF" <<'PY'
import json, hashlib, sys, pathlib
ref = pathlib.Path(sys.argv[1])
pin = "mv_" + hashlib.sha256((ref/"policy.mlp.bin").read_bytes()).hexdigest()[:12]
assert pin == "mv_d1c7ce1fb098", pin
out = {"format":"duck-strategy/1",
       "challenge":{"id":"wheel","version":2,"world":"sha256:fbe4f49751a9ae29f9878f411b2a226c0f04bc4b385e0061d25c9fa76b09c50b"},
       "program":"program.json","moves":[{"nodes":["run"],"move":"policy.mlp.json","pin":pin}],
       "notes":"P1 gate reference = standing champion (rebuilt, pin-verified)"}
(ref/"submission.json").write_text(json.dumps(out, indent=1)+"\n")
print("ref built, pin", pin)
PY
fi

for HALF in $SEEDS; do
  echo "=== reference panel ($HALF) ==="
  "$CLI" simulate wheel "$REF/submission.json" --seeds "$HALF" --json > "$EXP/gate/panel-ref-$HALF.json"
  echo "=== candidate panel ($HALF) ==="
  "$CLI" simulate wheel "$CAND/submission.json" --seeds "$HALF" --json > "$EXP/gate/panel-cand-$HALF.json"
done
echo "panels written to $EXP/gate/"
