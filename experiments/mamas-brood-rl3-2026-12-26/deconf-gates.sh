#!/bin/sh
# Official-CLI gates for mamas-brood-c0-3tier (PREREG-DECONF.md).
# Uses submission.json (duck-strategy/1). Isolated DUCKBENCH_HOME (no login), NO_UPLOAD=1.
L=/Users/guohongbin/.omp/wt/graph-decisions-duckbench-rir-e09-launch
E="$L/experiments/mamas-brood-rl3-2026-12-26"
D="$L/duck-rl"
OUT="$E/deconf-gates"
mkdir -p "$OUT"
export DUCKBENCH_HOME=/tmp/gate-iso-home
export DUCKBENCH_NO_UPLOAD=1
export DUCKBENCH_SYNC_DETACHED=1
export PATH="/Users/guohongbin/.duckbench-player/cli/node_modules/.bin:/Users/guohongbin/.local/bin:/opt/homebrew/bin:$PATH"
cd "$D" || exit 1
LOG="$E/deconf-gates.txt"
: > "$LOG"
echo "# RLR3 deconf gates (mamas-brood-c0-3tier) $(date)" >> "$LOG"
for spec in "cal easy 400-431" "conf easy 116-179" "cal hard 400-431" "conf hard 116-179"; do
  set -- $spec
  pool=$1; tier=$2; seeds=$3
  f="$OUT/subject-$pool-$tier.json"
  duckbench simulate mamas-brood submissions/mamas-brood-c0-3tier/submission.json \
    --opponent "house:$tier" --seeds "$seeds" --json > "$f" 2> "$OUT/subject-$pool-$tier.err"
  rc=$?
  rid=$(python3 -c "import json;j=json.load(open('$f'));print(j.get('run_id',''))" 2>/dev/null)
  summ=$(python3 -c "import json;j=json.load(open('$f'));print(j.get('summary',''))" 2>/dev/null)
  echo "c0b $pool $tier rc=$rc run_id=$rid $summ" >> "$LOG"
  if [ -n "$rid" ] && [ -f "/tmp/gate-iso-home/runs/$rid/run.json" ]; then
    cp "/tmp/gate-iso-home/runs/$rid/run.json" "$OUT/run-$pool-$tier.json"
  fi
done
# R2 baselines (3-tier reward arm, submission exists): same pools/tiers for reward single-delta (C0-3tier vs R2)
for spec in "cal easy 400-431" "conf easy 116-179" "cal hard 400-431" "conf hard 116-179"; do
  set -- $spec
  pool=$1; tier=$2; seeds=$3
  f="$OUT/r2-$pool-$tier.json"
  duckbench simulate mamas-brood submissions/mamas-brood-rl2-pbrs/submission.json \
    --opponent "house:$tier" --seeds "$seeds" --json > "$f" 2> "$OUT/r2-$pool-$tier.err"
  rc=$?
  rid=$(python3 -c "import json;j=json.load(open('$f'));print(j.get('run_id',''))" 2>/dev/null)
  summ=$(python3 -c "import json;j=json.load(open('$f'));print(j.get('summary',''))" 2>/dev/null)
  echo "r2 $pool $tier rc=$rc run_id=$rid $summ" >> "$LOG"
  if [ -n "$rid" ] && [ -f "/tmp/gate-iso-home/runs/$rid/run.json" ]; then
    cp "/tmp/gate-iso-home/runs/$rid/run.json" "$OUT/run-r2-$pool-$tier.json"
  fi
done
echo "GATES_DONE $(date)" >> "$LOG"
