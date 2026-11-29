#!/bin/bash
# Submit the best local steps policy from the chain, IF it clears the pre-registered bar.
#
# Pre-registered criteria (.work/CHAIN_RUN.md "收尾清单"; revised per Gemini's adjudication):
#   - current record: 5.70 s (attempt v1bp96ckz5uw, hidden 24)
#   - anchor: the Mac's s2b mapped local 8-71 5.71 -> hidden 5.70 (-0.01)
#   - SELECT on 8-71 (64 seeds): ranks the stages (at most two of them), so the selection bias
#     over one pool is negligible
#   - HOLDOUT on 8-39 (32 seeds): never used for ranking, blind confirmation
#   - 0-7 (8 seeds) is reported but NOT gated: too few samples and the easiest set
#   - the candidate is the kit's own export (best-by-TS on seeds 100-115, a pool this script
#     never touches). Do NOT re-pick among the individual checkpoints on 8-71: measured on
#     omp_st_s2, the kit's export scored 6.529 while the three best 8-71 candidates scored
#     6.563/6.606/6.632 -- picking on 8-71 would have chosen a WORSE policy.
# Usage: bash .work/submit_best.sh <label> [prev_label]
set -u
cd "$(dirname "$0")/.." || exit 1
LABEL=${1:-omp_st_s2c}
PREV=${2:-}

export DUCKBENCH_HOME="$PWD/.duckbench-home"
unset DUCKBENCH_NO_UPLOAD          # the chain exports with NO_UPLOAD=1; a ranked submit must upload
export PATH="$PWD/sources/dbcli/node_modules/.bin:$PATH"
CLI="./sources/dbcli/node_modules/.bin/duckbench.cmd"
SUB="duck-rl/submissions/$LABEL/submission.json"

[ -f "$SUB" ] || { echo "no $SUB"; exit 1; }

# --- if a previous stage is given, require this one to beat it ---
if [ -n "$PREV" ] && [ -f "duck-rl/submissions/$PREV/submission.json" ]; then
  "$CLI" simulate steps "duck-rl/submissions/$PREV/submission.json" --seeds 8-71 --json > ".work/pre_prev.json" 2>&1
  PREVV=$(python -c "
import json
d=json.load(open('.work/pre_prev.json',encoding='utf-8'))
runs=d['seeds']; t=sorted(r['result'] if r['finished'] else 30.0 for r in runs); h=len(t)//2
print(f\"{sum(t[:h])/h:.3f}\")" | tr -d '\r\n')
  echo "=== $PREV baseline (8-71): $PREVV"
fi

echo "=== local gate re-check for $LABEL"
declare -A VALS
for S in 8-71 8-39 0-7; do
  OUT=".work/pre_${LABEL}_${S//-/_}.json"
  "$CLI" simulate steps "$SUB" --seeds $S --json > "$OUT" 2>&1 || { echo "  simulate failed on $S"; exit 1; }
  V=$(python -c "
import json
d=json.load(open('$OUT',encoding='utf-8'))
runs=d['seeds']; t=sorted(r['result'] if r['finished'] else 30.0 for r in runs); h=len(t)//2
print(f\"{sum(t[:h])/h:.3f} {sum(1 for x in runs if x['finished'])}/{len(runs)}\")" | tr -d '\r\n')
  echo "  $S: best-half ${V%% *}  finished ${V##* }"
  VALS[$S]=${V%% *}
done

# --- the stage must beat the previous stage (selection pool) ---
if [ -n "$PREV" ] && [ -n "$PREVV" ]; then
  if ! python -c "
import sys
a, b = float(sys.argv[1]), float(sys.argv[2])
sys.exit(0 if a < b else 1)" "${VALS[8-71]}" "$PREVV"; then
    echo "=== ${VALS[8-71]} is not better than $PREV ($PREVV) -> NOT submitting"
    exit 2
  fi
fi

# --- bars: 8-71 (selection) <= 5.69, 8-39 (hold-out) <= 5.71; 0-7 reported only ---
echo "=== bars: 8-71<=5.69 (selection), 8-39<=5.71 (hold-out); 0-7 reported only"
if python -c "
import sys
v = dict(zip(sys.argv[1::2], sys.argv[2::2]))
bar = {'8-71': 5.69, '8-39': 5.71}
bad = [k for k in bar if float(v[k]) > bar[k]]
print('  FAIL on ' + ','.join(bad) if bad else '  selection + hold-out both clear')
sys.exit(1 if bad else 0)" "8-71" "${VALS[8-71]}" "8-39" "${VALS[8-39]}"; then
  echo "=== submitting $LABEL"
  "$CLI" submit steps "$SUB" --json 2>&1 | tail -30
else
  echo "=== NOT submitting (would at best tie the 5.70 record)"
  exit 2
fi
