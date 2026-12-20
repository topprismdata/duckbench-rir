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
CLAIM="$EXP/scripts/attempt_claim.py"
STAGE="${1:-}"
LOCK="$EXP/.launch.lock"
cd "$KIT"   # the kit's relative paths (home/runs, configs) resolve from here

# 2. seed contract (R3i-02): the FROZEN record is authoritative. The env may propose
#    S1 once (first freeze); a mismatch with the signed seed refuses. An env S1 that
#    contradicts an existing frozen record refuses EVERYWHERE (F15), before any launch.
SIGNED_S1=1201
PROPOSED_S1="${S1:-}"
if [ -f "$EXP/run_record.json" ]; then
  # R4-06: a corrupt/truncated record must refuse cleanly here (the identity
  # authority would refuse too, but this read happens first).
  S1=$(.venv/bin/python -c "import json;d=json.load(open('$EXP/run_record.json'));assert type(d) is dict and type(d.get('S1')) is int;print(d['S1'])" 2>/dev/null) || {
    echo "refuse: frozen run_record unreadable/corrupt (R4-06)" >&2; exit 2; }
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

# 3. lock + exit handling (R4-02: mkdir is the ATOMIC acquisition - no
# check-then-touch window between concurrent invocations). Held across the
# launch; removed on clean exit. .done is left behind as a launch marker.
if ! mkdir "$LOCK" 2>/dev/null; then
  echo "refuse: $LOCK exists (a launch may be running); remove only after verifying no train.py alive" >&2
  exit 2
fi
trap '[ -n "${LAUNCH_STARTED:-}" ] && touch "$LOCK.done"; rmdir "$LOCK" 2>/dev/null' EXIT

# 4. shared functions (ALL defined before the single dispatch — R3i-01)
verify_identity() {
  .venv/bin/python "$IDENTITY"
}

wait_terminal() {
  local label="$1" tries=0 missing=0
  while [ "$tries" -lt 400 ]; do
    st=$(.venv/bin/python -c "import json;print(json.load(open('home/runs/$label/status.json'))['state'])" 2>/dev/null || echo missing)
    if [ "$st" != "running" ] && [ "$st" != "missing" ]; then echo "$st"; return 0; fi
    if [ "$st" = "missing" ]; then
      missing=$((missing+1))
      # R4-03: the attempt was already claimed+launched; a vanished status is NOT
      # "still starting" - give a short grace, then report missing (never hang).
      [ "$missing" -ge 3 ] && { echo missing; return 0; }
    else
      # stale-running: state=running but the launched pid is gone (crash leaving
      # "running" behind) -> report it instead of waiting the full budget.
      local pid=""
      pid=$(cat "home/runs/$label/train.pid" 2>/dev/null || true)
      if [ -n "$pid" ] && ! kill -0 "$pid" 2>/dev/null; then echo "stale-running"; return 0; fi
    fi
    tries=$((tries+1)); sleep 15
  done
  echo "timeout"
}

check_backend() {
  .venv/bin/python "$EXP/scripts/check_backend.py" "$1"
}

claim_arm() {  # claim_arm <ctrl|r1> <label> <config> — atomic O_EXCL, before uv
  local arm="$1" label="$2" config="$3"
  .venv/bin/python "$CLAIM" claim --arm "$arm" --record "$FORMAL_RECORD" --seed "$S1" \
    --config "$config" --label "$label"
}

mark_launched() {  # mark_launched <ctrl|r1> <label> — record the launch pid when present
  local arm="$1" label="$2" pid=""
  pid=$(cat "home/runs/$label/train.pid" 2>/dev/null || true)
  if [ -n "$pid" ]; then
    .venv/bin/python "$CLAIM" mark-launched --arm "$arm" --pid "$pid"
  else
    .venv/bin/python "$CLAIM" mark-launched --arm "$arm"
  fi
}

verify_terminal() {  # verify_terminal <ctrl|r1> <label> — bind terminal to THIS attempt
  local arm="$1" label="$2"
  .venv/bin/python "$CLAIM" verify-terminal --arm "$arm" --run-dir "home/runs/$label"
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
    # R4-03: a CTRL run already on disk (any terminal state, incl. error) means the
    # frozen record's CTRL attempt is consumed - relaunch would double-consume it.
    if [ -f home/runs/sumo-ctrl/status.json ]; then
      echo "refuse: home/runs/sumo-ctrl/status.json exists (CTRL attempt already consumed; stage-r1 may only proceed on state=done)" >&2
      exit 2
    fi
    # R4-02b: a pre-existing frozen record (frozen once, CTRL never launched) is
    # VERIFIED, not re-created (the freeze is immutable first-freeze-only). --create
    # runs only when the record is absent.
    if [ -f "$FORMAL_RECORD" ]; then
      .venv/bin/python "$IDENTITY" || exit 2
    else
      .venv/bin/python "$IDENTITY" --create "$S1" || exit 2
      .venv/bin/python "$IDENTITY" || exit 2
    fi
    # R4-02: durable atomic claim BEFORE any uv call (CLAIMED never reverts)
    claim_arm ctrl sumo-ctrl configs/sumo/board_aligned.py || { echo "refuse: ctrl attempt claim failed (R4-02)" >&2; exit 2; }
    LAUNCH_STARTED=1
    launch_arm sumo-ctrl configs/sumo/board_aligned.py
    mark_launched ctrl sumo-ctrl || { echo "refuse: ctrl mark-launched failed" >&2; exit 2; }
    echo "[stage-ctrl] launched; poll home/runs/sumo-ctrl/status.json, then: launch.sh stage-r1"
    exit 0 ;;

  stage-r1)
    [ -f "$FORMAL_RECORD" ] || { echo "refuse: no frozen run_record - run stage-ctrl first" >&2; exit 2; }
    .venv/bin/python "$IDENTITY" || { echo "refuse: identity check failed" >&2; exit 2; }
    st=$(wait_terminal sumo-ctrl)
    # R4-03: the terminal must belong to THIS attempt (started_at >= claim time, pid)
    verify_terminal ctrl sumo-ctrl || { echo "refuse: CTRL terminal not bound to this attempt - R1 not launched" >&2; exit 2; }
    [ "$st" = "done" ] || { echo "refuse: CTRL terminal state '$st' - R1 not launched" >&2; exit 2; }
    check_backend home/runs/sumo-ctrl || { echo "refuse: CTRL backend drift - R1 not launched (INVALID_BACKEND_DRIFT)" >&2; exit 2; }
    .venv/bin/python "$IDENTITY" || { echo "refuse: identity drift after CTRL - R1 not launched (F08)" >&2; exit 2; }
    # R4-03: R1 already on disk (any state) = its attempt is consumed; a re-run of
    # stage-r1 must NOT launch a second R1 (P1-R4-02/03 double-consumption).
    if [ -f home/runs/sumo-r1/status.json ]; then
      echo "refuse: home/runs/sumo-r1/status.json exists (R1 attempt already consumed; no relaunch)" >&2
      exit 2
    fi
    # R4-02: durable atomic claim BEFORE any uv call
    claim_arm r1 sumo-r1 configs/sumo/raw_host.py || { echo "refuse: r1 attempt claim failed (R4-02)" >&2; exit 2; }
    LAUNCH_STARTED=1
    launch_arm sumo-r1 configs/sumo/raw_host.py
    mark_launched r1 sumo-r1 || { echo "refuse: r1 mark-launched failed" >&2; exit 2; }
    st1=$(wait_terminal sumo-r1)
    verify_terminal r1 sumo-r1 || { echo "refuse: R1 terminal not bound to this attempt" >&2; exit 2; }
    [ "$st1" = "done" ] || { echo "refuse: R1 terminal state '$st1'" >&2; exit 3; }
    check_backend home/runs/sumo-r1
    .venv/bin/python "$IDENTITY" || { echo "refuse: identity drift after R1" >&2; exit 2; }
    echo "[stage-r1] R1 finished with clean backend + identity; proceed to panels."
    exit 0 ;;

  *)
    echo "usage: launch.sh [--dry-run|stage-ctrl|stage-r1]   (S1_ENV proposes a first-freeze seed)" >&2
    exit 2 ;;
esac
