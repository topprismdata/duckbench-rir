#!/bin/sh
# RLR3 C-layer deconfound: C0-3tier (c0_control.py, 3-tier opponents, NO carry-init), then gates.
# PREREG: PREREG-DECONF.md (same dir). Authorized owner 2026-12-27 "去做去混杂补跑".
cd /Users/guohongbin/.omp/wt/graph-decisions-duckbench-rir-e09-launch/duck-rl || exit 1
export PATH="/Users/guohongbin/.duckbench-player/cli/node_modules/.bin:$PATH"
E=/Users/guohongbin/.omp/wt/graph-decisions-duckbench-rir-e09-launch/experiments/mamas-brood-rl3-2026-12-26
unset DUCKBENCH_CARRY_INIT
echo "[deconf] start $(date) carry-init=${DUCKBENCH_CARRY_INIT:-off}"
.venv/bin/python train.py --config configs/mamas-brood/c0_control.py --label mamas-brood-c0-3tier --minutes 120 --seed 1301 --init home/runs/mamas-brood-formal1/ckpt-10002432.pt
rc=$?
echo "[deconf] train exit=$rc $(date)"
if [ "$rc" -ne 0 ]; then echo "TRAIN_FAILED" > "$E/deconf-done.txt"; exit "$rc"; fi
sh "$E/deconf-gates.sh"
echo "[deconf] all done $(date)"
