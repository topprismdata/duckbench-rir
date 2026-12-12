#!/bin/bash
# r37_wheel_e0_rebuild watcher-kill (same contract as e0_watcher.sh, P0-FREEZE v0.2.4 §6.4):
# Stop the run when the FIRST ckpt with step count >= 75,000,000 appears and its .pt + .onnx
# sizes are stable across two samples (~5s apart); then `kill $(cat train.pid)` -> the kit
# writes the export from the checkpoints so far (train.py:307 kit-approved stop path).
# If the run ends by itself (status.json state != running, e.g. the 100min cap),
# exit without killing -> honest-report path.
#
# Rebuild rationale (2026-12-12): the original E0 run dir still exists in the OLD clone
# (/Users/guohongbin/1-Projects/duckbench-rir/duck-rl/home/runs/r37_wheel_e0), but this
# campaign's E2 chain ran in the -e09-launch clone, whose duck_rl/env.py differs from the
# old clone's by an inert read-only substep observer hook (6 lines; None -> stock behavior).
# Rebuilding E0 under the CURRENT clone's code gives a code-matched control for the
# E2-vs-E0 matched-steps reference leg and the G3 H/F pools.
set -u
RUN="/Users/guohongbin/1-Projects/duckbench-rir-e09-launch/duck-rl/home/runs/r37_wheel_e0_rebuild"
TARGET=75000000
LOG="/tmp/r37_e0_rebuild_watcher.log"
log() { echo "$(date -u +%FT%TZ) $*" >> "$LOG"; }
log "watcher start: target >= $TARGET steps; run=$RUN"
while true; do
  if [ ! -d "$RUN" ]; then sleep 5; continue; fi
  state=$(jq -r '.state // empty' "$RUN/status.json" 2>/dev/null || true)
  if [ -n "$state" ] && [ "$state" != "running" ]; then
    log "run ended by itself: state=$state (no kill)"
    exit 0
  fi
  hit=""
  for pt in "$RUN"/ckpt-*.pt; do
    [ -e "$pt" ] || continue
    name=$(basename "$pt" .pt)
    steps=$((10#${name#ckpt-}))
    if [ "$steps" -ge "$TARGET" ]; then
      onx="${pt%.pt}.onnx"
      [ -e "$onx" ] || continue
      a1=$(stat -f%z "$pt"); b1=$(stat -f%z "$onx")
      sleep 5
      a2=$(stat -f%z "$pt"); b2=$(stat -f%z "$onx")
      if [ "$a1" = "$a2" ] && [ "$b1" = "$b2" ]; then
        hit="$name ($steps steps, pt=$a1 onnx=$b1)"
        break
      fi
    fi
  done
  if [ -n "$hit" ]; then
    pid=$(cat "$RUN/train.pid" 2>/dev/null || true)
    if [ -n "$pid" ] && kill -0 "$pid" 2>/dev/null; then
      kill "$pid"
      log "KILLED pid=$pid at stable ckpt: $hit — kit writes export from checkpoints so far"
    else
      log "stable ckpt reached ($hit) but pid not alive — run finishing export on its own"
    fi
    exit 0
  fi
  sleep 10
done
