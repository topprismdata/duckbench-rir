#!/bin/bash
C=/Users/guohongbin/.omp/wt/graph-decisions-duckbench-rir-e09-launch/duck-rl
D=/Users/guohongbin/1-Projects/duckbench-rir/sources/dbcli/node_modules/duckbench/dist/main.js
cd "$C"
: > /tmp/sprint_sweep/results.tsv
for f in /tmp/sprint_sweep/p_*.json; do
  tag=$(basename "$f" .json | sed 's/p_//')
  node "$D" kit eval --challenge sprint --program "$f" \
    --policy finish=submissions/r7_dg11r_finish/policy.mlp.json \
    --policy drive=submissions/r7_dg11r_finish/base-0.mlp.json \
    --seeds 8-39 --out "/tmp/sprint_sweep/o_$tag.json" >/dev/null 2>/tmp/sprint_sweep/err_$tag.log
  m=$(.venv/bin/python -c "import json;d=json.load(open('/tmp/sprint_sweep/o_$tag.json'));print(f'{d[\"mean_result\"]:.4f}')" 2>/dev/null)
  echo -e "$tag\t$m" >> /tmp/sprint_sweep/results.tsv
done
echo "SWEEP2-DONE $(grep -c . /tmp/sprint_sweep/results.tsv) points"
