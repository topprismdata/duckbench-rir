#!/bin/bash
cd /Users/guohongbin/.omp/wt/graph-decisions-duckbench-rir-e09-launch/duck-rl
while kill -0 57004 2>/dev/null; do sleep 15; done
if grep -q "\[duck-rl\] done:" logs/r9_clip25a.log; then
  echo "=== A finished OK at $(date), starting B ==="
  .venv/bin/python train.py --config configs/sprint/r9_clip28.py --label r9_clip28 --minutes 30 --seed 1209 --learner cpu > logs/r9_clip28.log 2>&1
  echo "=== B exit=$? at $(date) ==="
else
  echo "=== A did not reach done: — NOT starting B (INVALID arm per prereg) at $(date) ==="
fi
