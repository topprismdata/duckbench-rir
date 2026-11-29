#!/usr/bin/env bash
# watch_chain.sh -- block until the steps chain has finished, then print the outcome.
#
# What counts as "finished": the driver's progress file has an entry for the last stage
# (omp_st_s2c) -- the driver writes it only AFTER the three gates have run -- or no
# steps_chain.py process is alive any more.
#
# Two traps this script had to survive:
#  * `python` is not on this shell's PATH -> use the repo's venv interpreter.
#  * `tasklist //FI "PID eq N"` is mangled by the MSYS path conversion -> ask powershell.
#
# The earlier watcher grepped .work/steps_chain.log, but the driver was restarted and its
# stdout went elsewhere, so that file never gets the "chain finished" line: a watcher on
# the wrong file waits forever.
set -u
cd "$(dirname "$0")/.." || exit 1
PROG=.work/chain_progress.json
PY=duck-rl/.venv/Scripts/python.exe

stage_done() {
	"$PY" - "$PROG" <<'PYEOF'
import json, sys
try:
    p = json.load(open(sys.argv[1], encoding="utf-8"))
except Exception:
    sys.exit(1)
sys.exit(0 if "omp_st_s2c" in p.get("stages", {}) else 1)
PYEOF
}

driver_alive() {
	# the training writes a line every ~50 s, so a log that has not been touched for
	# 5 minutes means the stage is over. This cannot be fooled by a broken process query.
	local log=.work/omp_st_s2c.log
	[ -f "$log" ] || return 0
	local now last
	now=$(date +%s)
	last=$(stat -c %Y "$log" 2>/dev/null || echo "$now")
	[ $((now - last)) -lt 300 ]
}

while true; do
	if stage_done; then
		echo "[watch] the last stage is recorded in the progress file"
		break
	fi
	# the most robust signal of all: the driver writes one gate file per pool, and those
	# files exist for the three finished stages already -- pure file tests, no process
	# queries that can be fooled by a quoting mistake
	if [ -f .work/gate_omp_st_s2c_8_71.json ] && [ -f .work/gate_omp_st_s2c_8_39.json ] \
		&& [ -f .work/gate_omp_st_s2c_0_7.json ]; then
		echo "[watch] all three gate files for the last stage are there"
		break
	fi
	if ! driver_alive; then
		echo "[watch] no driver process is alive any more"
		break
	fi
	if [ -f .work/omp_st_s2c.log ]; then
		tail -1 .work/omp_st_s2c.log | sed 's/^/[watch] /'
	fi
	sleep 60
done

echo "[watch] final progress:"
"$PY" - <<'PYEOF'
import json
p = json.load(open(".work/chain_progress.json", encoding="utf-8"))
for k, v in p.get("stages", {}).items():
    print(f"  {k}: ok={v.get('ok')} local={v.get('local')} rec={v.get('recorded')} "
          f"iters={v.get('iters_done')}/{v.get('iters_target')} reason={v.get('reason')}")
    for pool in ("gate_8_71", "gate_8_39", "gate_0_7"):
        g = v.get(pool) or {}
        if g:
            print(f"      {pool}: best_half={g.get('best_half')} finished={g.get('finished')}")
PYEOF
echo "[watch] done"
