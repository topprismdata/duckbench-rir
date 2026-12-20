#!/bin/bash
# SUMO H-E round launcher (owner-signed 2026-12-20: route A; GPT loop must clear R5 first)
# R3i structure (reviewer-prescribed): init -> seed contract -> lock -> functions -> ONE dispatch.
#   --dry-run   freeze a PREVIEW record (isolated, never the formal one) and verify it
#   stage-ctrl  formal first-freeze (S1=1201 forced) + identity + launch CTRL (--detach)
#   stage-r1    verify frozen record + seed match + CTRL done + CTRL backend + identity,
#               then launch R1 (--detach), wait, finish with R1 backend + identity
set -euo pipefail

# 1. paths / stage
KIT="/Users/guohongbin/.omp/wt/graph-decisions-duckbench-rir-e09-launch/duck-rl"
EXP="/Users/guohongbin/.omp/wt/graph-decisions-duckbench-rir-e09-launch/experiments/sumo-2026-12-20"
IDENTITY="$EXP/scripts/check_identity.py"
STAGE="${1:-}"
LOCK="$EXP/.launch.lock"
cd "$KIT"   # the kit's relative paths (home/runs, configs) resolve from here

# 2. seed contract (R3i-02): the FROZEN record is authoritative. The env may propose
#    S1 once (first freeze); a mismatch with the signed seed refuses. An env S1 that
#    contradicts an existing frozen record refuses EVERYWHERE (F15), before any launch.
SIGNED_S1=1201
PROPOSED_S1="${S1:-}"
if [ -f "$EXP/run_record.json" ]; then
  S1=$(.venv/bin/python -c "import json;print(json.load(open('$EXP/run_record.json'))['S1'])")
  if [ "$PROPOSED_S1" != "" ] && [ "$PROPOSED_S1" != "$S1" ]; then
    echo "refuse: env seed $PROPOSED_S1 conflicts with frozen record S1=$S1 (F15) - no arm will be launched" >&2
    exit 2
  fi
else
  if [ "$PROPOSED_S1" != "" ] && [ "$PROPOSED_S1" != "$SIGNED_S1" ]; then
    echo "refuse: proposed first-freeze seed $PROPOSED_S1 != signed $SIGNED_S1 (F07)" >&2
    exit 2
  fi
  S1="$SIGNED_S1"
fi

# R4-01 (P1-R4-01): on FORMAL stages the record path is fixed to run_record.json.
# A SUMO_RUN_RECORD override is refused before anything else runs (prevents pointing
# the "formal" record at a substitute file to bypass the frozen identity/seed).
FORMAL_RECORD="$EXP/run_record.json"
if [ "$STAGE" = "stage-ctrl" ] || [ "$STAGE" = "stage-r1" ]; then
  if [ "${SUMO_RUN_RECORD:-}" != "" ] && [ "$SUMO_RUN_RECORD" != "$FORMAL_RECORD" ]; then
    echo "refuse: SUMO_RUN_RECORD override on a formal stage (P1-R4-01) - path must be $FORMAL_RECORD" >&2
    exit 2
  fi
  unset SUMO_RUN_RECORD
fi

# 3. lock + exit handling (held across the launch; removed on clean exit)
if [ -e "$LOCK" ]; then
  echo "refuse: $LOCK exists (a launch may be running); remove only after verifying no train.py alive" >&2
  exit 2
fi
trap '[ -n "${LAUNCH_STARTED:-}" ] && touch "$LOCK.done"; rm -f "$LOCK"' EXIT

# 4. shared functions (ALL defined before the single dispatch — R3i-01)
verify_identity() {
  .venv/bin/python "$IDENTITY"
}

wait_terminal() {
  local label="$1" tries=0
  while [ "$tries" -lt 400 ]; do
    st=$(.venv/bin/python -c "import json;print(json.load(open('home/runs/$label/status.json'))['state'])" 2>/dev/null || echo missing)
    if [ "$st" != "running" ] && [ "$st" != "missing" ]; then echo "$st"; return 0; fi
    tries=$((tries+1)); sleep 15
  done
  echo "timeout"
}

check_backend() {
  .venv/bin/python "$EXP/scripts/check_backend.py" "$1"
}

launch_arm() {  # launch_arm <label> <config> — --seed comes from the frozen contract path
  local label="$1" config="$2"
  uv run python train.py --config "$config" --label "$label" --seed "$S1" \
    --minutes 60 --model glm-5.3-flash --detach
}

# 5. the ONLY stage dispatch
case "$STAGE" in
  --dry-run)
    export SUMO_RUN_RECORD="$EXP/run_record.preview.json"
    rm -f "$SUMO_RUN_RECORD"
    .venv/bin/python "$IDENTITY" --create "$S1" || exit 2
    .venv/bin/python "$IDENTITY" || exit 2
    echo "[dry-run] preview freeze + verify OK (isolated record; no training launched)."
    exit 0 ;;

  stage-ctrl)
    .venv/bin/python "$IDENTITY" --create "$S1" || exit 2
    .venv/bin/python "$IDENTITY" || exit 2
    touch "$LOCK"; LAUNCH_STARTED=1
    launch_arm sumo-ctrl configs/sumo/board_aligned.py
    echo "[stage-ctrl] launched; poll home/runs/sumo-ctrl/status.json, then: launch.sh stage-r1"
    exit 0 ;;

  stage-r1)
    [ -f "$FORMAL_RECORD" ] || { echo "refuse: no frozen run_record - run stage-ctrl first" >&2; exit 2; }
    .venv/bin/python "$IDENTITY" || { echo "refuse: identity check failed" >&2; exit 2; }
    st=$(wait_terminal sumo-ctrl)
    [ "$st" = "done" ] || { echo "refuse: CTRL terminal state '$st' - R1 not launched" >&2; exit 2; }
    check_backend home/runs/sumo-ctrl || { echo "refuse: CTRL backend drift - R1 not launched (INVALID_BACKEND_DRIFT)" >&2; exit 2; }
    .venv/bin/python "$IDENTITY" || { echo "refuse: identity drift after CTRL - R1 not launched (F08)" >&2; exit 2; }
    touch "$LOCK"; LAUNCH_STARTED=1
    launch_arm sumo-r1 configs/sumo/raw_host.py
    st1=$(wait_terminal sumo-r1)
    [ "$st1" = "done" ] || { echo "refuse: R1 terminal state '$st1'" >&2; exit 3; }
    check_backend home/runs/sumo-r1
    .venv/bin/python "$IDENTITY" || { echo "refuse: identity drift after R1" >&2; exit 2; }
    echo "[stage-r1] R1 finished with clean backend + identity; proceed to panels."
    exit 0 ;;

  *)
    echo "usage: launch.sh [--dry-run|stage-ctrl|stage-r1]   (S1_ENV proposes a first-freeze seed)" >&2
    exit 2 ;;
esac
