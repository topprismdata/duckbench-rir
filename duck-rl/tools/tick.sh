#!/usr/bin/env bash
# Campaign arm ticker: one status snapshot per interval, for ${TICK_ITERS} iterations.
#
# Copied verbatim in behaviour from the sprint campaign's /tmp/ssh187/rep/tick.sh (2026-12-12):
# the original ran 18 iterations x 600 s and its last snapshot showed all eight arms DONE.
# Only the knobs were opened up (the original hard-coded both numbers) so a later round can
# re-use it without editing the file; the defaults reproduce the original run exactly.
#
#   TICK_ITERS     iterations            (default 18)
#   TICK_INTERVAL  seconds between runs  (default 600)
#   SNAP           snapshot script       (default: snap.py next to this file)
set -u
export LC_ALL=C
ITERS=${TICK_ITERS:-18}
INTERVAL=${TICK_INTERVAL:-600}
HERE=$(cd "$(dirname "$0")" && pwd)
SNAP=${SNAP:-$HERE/snap.py}
for i in $(seq 1 "$ITERS"); do
  python3 "$SNAP" 2>&1
  sleep "$INTERVAL"
done
