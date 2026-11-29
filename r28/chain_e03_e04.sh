#!/bin/bash
# E03/E04 family screens, run sequentially after E01 (run2 continuation) finishes.
set -u
ROOT=/Users/guohongbin/1-Projects/duckbench-rir
cd "$ROOT/duck-rl"
export PATH="$ROOT/sources/dbcli/node_modules/.bin:$PATH"
export DUCKBENCH_HOME="$ROOT/.duckbench-home"

while pgrep -f "label r28_run2_30" >/dev/null; do sleep 10; done

run_arm () {
  local cfg="$1" label="$2" name="$3"
  uv run python train.py --config "configs/e4/${cfg}.py" --label "$label" --minutes 10 --seed 921 \
      --workers 8 --per-worker 32 --model deepseek-v4.1-flash > "$ROOT/${label}.out" 2>&1
  duckbench simulate sprint "submissions/${label}/submission.json" --seeds 8-39 --json > "$ROOT/r28_${name}_8_39.json" 2>/dev/null
  duckbench simulate sprint "submissions/${label}/submission.json" --seeds 8-71 --json > "$ROOT/r28_${name}_8_71.json" 2>/dev/null
  python3 - "$ROOT" "$name" <<'PY'
import json, sys
root, name = sys.argv[1], sys.argv[2]
for tag in ["8_39", "8_71"]:
    try:
        d = json.load(open(f"{root}/r28_{name}_{tag}.json"))
        print(f"{name} {tag}: {d['result']} {d.get('finished')}", flush=True)
    except Exception as e:
        print(f"{name} {tag}: ERR {e}", flush=True)
PY
}

run_arm capA_hop3 r28_hop3 E03
run_arm capA_lowcharge r28_lowcharge E04
echo "CHAIN DONE"
