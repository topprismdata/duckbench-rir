#!/bin/bash
C=/Users/guohongbin/.omp/wt/graph-decisions-duckbench-rir-e09-launch/duck-rl
D=/Users/guohongbin/1-Projects/duckbench-rir/sources/dbcli/node_modules/duckbench/dist/main.js
cd "$C"
.venv/bin/python - <<'PYEOF'
import json, itertools, pathlib
prog = json.load(open('submissions/r7_dg11r_finish/program.json'))
out = pathlib.Path('/tmp/sprint_sweep')
for vx, hp, ts in itertools.product([0.17,0.19,0.21,0.23],[0.55,0.60,0.65],[1.6,1.8,2.0]):
    p = json.loads(json.dumps(prog))
    for node in ('drive','finish'):
        p['nodes'][node]['params'] = {'vx': vx, 'head_pitch': hp}
    for u in p['nodes']['drive']['until']:
        if 't >=' in u.get('if',''): u['if'] = f't >= {ts}'
    (out / f'p_{vx}_{hp}_{ts}.json').write_text(json.dumps(p))
print("36 variants written")
PYEOF
: > /tmp/sprint_sweep/results.tsv
for f in /tmp/sprint_sweep/p_*.json; do
  tag=$(basename "$f" .json | sed 's/p_//')
  node "$D" kit eval --challenge sprint --program "$f" \
    --policy finish=submissions/r7_dg11r_finish/policy.mlp.json drive=submissions/r7_dg11r_finish/base-0.mlp.json \
    --seeds 8-39 --out "/tmp/sprint_sweep/o_$tag.json" >/dev/null 2>&1
  m=$(.venv/bin/python -c "import json;d=json.load(open('/tmp/sprint_sweep/o_$tag.json'));print(f'{d[\"mean_result\"]:.4f}')" 2>/dev/null)
  echo -e "$tag\t$m" >> /tmp/sprint_sweep/results.tsv
done
echo "SWEEP-DONE"
sort -t$'\t' -k2 -n /tmp/sprint_sweep/results.tsv | head -8
