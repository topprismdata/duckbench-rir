#!/usr/bin/env bash
# Poll the box until the DG-14 search prints DONE (or the deadline passes).
# The search itself writes to C:\Users\ghb\dg14 on the box; only the SSH path is local, and it
# lives in <repo>/.runtime - not in /tmp.
set -u
HERE=$(cd "$(dirname "$0")" && pwd)
REPO=$(cd "$HERE/../../.." && pwd)
RUNTIME=${DUCK_RUNTIME:-$REPO/.runtime}
CP=$RUNTIME/ctrl
HOST=${DUCK_SSH_HOST:-ghb@192.168.31.187}
LOG=${DUCK_WATCH_LOG:-C:\\Users\\ghb\\dg14\\search2.log}
for i in $(seq 1 90); do
  out=$(timeout 90 ssh -o ControlPath="$CP" "$HOST" \
        "powershell -NoProfile -Command \"Get-Content $LOG -Tail 2 -EA SilentlyContinue\"" 2>/dev/null | tr -d '\r')
  echo "--- poll $i $(date +%H:%M:%S) ---"
  echo "$out"
  if echo "$out" | grep -q "^DONE "; then echo "SEARCH FINISHED"; exit 0; fi
  sleep 150
done
echo "WATCHER DEADLINE (search still running)"
