#!/bin/bash
# E05: conditional Run@2 continuation (30 min), queued after the E03/E04 chain.
set -u
ROOT=/Users/guohongbin/1-Projects/duckbench-rir
cd "$ROOT/duck-rl"
export PATH="$ROOT/sources/dbcli/node_modules/.bin:$PATH"
export DUCKBENCH_HOME="$ROOT/.duckbench-home"

# wait for the E03/E04 chain to finish
while pgrep -f "chain_e03_e04" >/dev/null; do sleep 15; done
# and for any running training
while pgrep -f "label r28_hop3|label r28_lowcharge" >/dev/null; do sleep 10; done

LAST=$(ls -t home/runs/r28_run2_30/ckpt-*.pt | head -1)
echo "E05 resume from $LAST"
uv run python train.py --config configs/e4/capA_run2.py --label r28_run2_60 --minutes 30 --seed 921 \
    --workers 8 --per-worker 32 --resume "$LAST" --model deepseek-v4.1-flash > "$ROOT/r28_run2_60.out" 2>&1

duckbench simulate sprint submissions/r28_run2_60/submission.json --seeds 8-39 --json > "$ROOT/r28_run2_60_8_39.json" 2>/dev/null
duckbench simulate sprint submissions/r28_run2_60/submission.json --seeds 8-71 --json > "$ROOT/r28_run2_60_8_71.json" 2>/dev/null
python3 - <<'PY'
import json
for tag in ["8_39", "8_71"]:
    try:
        d = json.load(open(f"/Users/guohongbin/1-Projects/duckbench-rir/r28_run2_60_{tag}.json"))
        print(f"E05 run2@60min {tag}: {d['result']} {d.get('finished')}", flush=True)
    except Exception as e:
        print(f"E05 {tag}: ERR {e}", flush=True)
PY
echo "E05 CHAIN DONE"
