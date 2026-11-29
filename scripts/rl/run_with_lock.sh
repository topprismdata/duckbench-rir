#!/usr/bin/env bash
# run_with_lock.sh -- run a long resource-bound job under an explicit lock.
#
# The lock file is what ~/.omp/agent/extensions/resource-guard.ts watches: while it exists and
# its process is alive, the guard denies every non-read-only command, so the agent's own
# evaluations cannot steal the CPU the job needs. Without this, a 5.5-hour chain silently
# under-trained (2960 of 3631 iterations) because the agent ran batch evals next to it.
#
# Usage:  bash run_with_lock.sh <label> <command...>
# Env:    OMP_LOCK_DIR   (default ~/.omp/run-locks)
#         OMP_LOCK_PROJECT (default: the current directory's basename)
#
# The lock is removed on exit (normal exit, failure, or signal), so a crashed run does not
# leave the machine locked.
set -u

LABEL=${1:-job}
shift || true
if [ $# -eq 0 ]; then
	echo "usage: bash run_with_lock.sh <label> <command...>" >&2
	exit 2
fi

LOCK_DIR=${OMP_LOCK_DIR:-}
if [ -z "$LOCK_DIR" ]; then
	# HOME is not always exported (this shell on Windows does not), so fall back explicitly
	HOME_BASE="${HOME:-${USERPROFILE:-}}"
	if [ -z "$HOME_BASE" ]; then
		HOME_BASE="$PWD"
		while [ "$HOME_BASE" != "/" ] && [ ! -d "$HOME_BASE/.omp" ] && [ "$HOME_BASE" != "." ]; do
			HOME_BASE=$(dirname "$HOME_BASE")
		done
	fi
	LOCK_DIR="$HOME_BASE/.omp/run-locks"
fi
mkdir -p "$LOCK_DIR"
PID=$$
LOCK="$LOCK_DIR/$PID.json"

cleanup() {
	rm -f "$LOCK"
}
trap cleanup EXIT INT TERM

CMD="$*"
cat > "$LOCK" <<EOF
{
  "pid": $PID,
  "pgid": $PID,
  "cmd": "$LABEL: $CMD",
  "project": "${OMP_LOCK_PROJECT:-$(basename "$PWD")}",
  "start_ts": $(date +%s)
}
EOF

echo "[lock] $LOCK  ($LABEL)"
"$@"
rc=$?
exit $rc
