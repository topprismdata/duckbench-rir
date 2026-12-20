#!/bin/bash
# SUMO H-E round launcher (owner-signed 2026-12-20: route A; GPT loop must still clear R5 first)
# Staged orchestration (R3c-06): stage-ctrl -> wait_terminal -> check_backend -> stage-r1 -> wait_terminal -> check_backend.
# Usage:
#   bash launch.sh --dry-run     freeze run_record + print the stage order (no training)
#   bash launch.sh stage-ctrl    freeze identity, then launch CTRL (--detach)
#   bash launch.sh stage-r1      ONLY after CTRL done + clean backend: launch R1 (--detach)
set -euo pipefail
KIT="/Users/guohongbin/.omp/wt/graph-decisions-duckbench-rir-e09-launch/duck-rl"
EXP="/Users/guohongbin/.omp/wt/graph-decisions-duckbench-rir-e09-launch/experiments/sumo-2026-12-20"
S1="${S1:-1201}"  # user-signed 2026-12-20 (route A, auto-submit on all-green)
STAGE="${1:-}"
cd "$KIT"
sha_full() { shasum -a 256 "$1" | awk '{print $1}'; }
LOCK="$EXP/.launch.lock"
if [ -e "$LOCK" ]; then echo "refuse: $LOCK exists (a launch may be running); remove only after verifying no train.py alive" >&2; exit 2; fi
trap '[ -n "${LAUNCH_STARTED:-}" ] && touch "$LOCK.done"; rm -f "$LOCK"' EXIT

# R3h-01: stage-specific freeze lifecycle via the SINGLE authority
# (scripts/check_identity.py). launch.sh never writes run_record itself.
#   --dry-run   : isolated preview record (create + verify, then discarded)
#   stage-ctrl  : formal first-freeze (if absent) + verify, then launch CTRL
#   stage-r1    : verify the EXISTING formal record ONLY (no creation), then chain
IDENTITY="$EXP/scripts/check_identity.py"
case "$STAGE" in
  --dry-run)
    export SUMO_RUN_RECORD="$EXP/run_record.preview.json"
    rm -f "$SUMO_RUN_RECORD"
    .venv/bin/python "$IDENTITY" --create "$S1" || exit 2
    .venv/bin/python "$IDENTITY" || exit 2
    echo "[dry-run] preview freeze + verify OK (no training launched)."
    exit 0 ;;
  stage-ctrl)
    unset SUMO_RUN_RECORD
    .venv/bin/python "$IDENTITY" --create "$S1" || exit 2
    .venv/bin/python "$IDENTITY" || exit 2
    touch "$LOCK"; LAUNCH_STARTED=1
    uv run python train.py --config configs/sumo/board_aligned.py --label sumo-ctrl --seed "$S1" \
      --minutes 60 --model glm-5.3-flash --detach
    echo "[stage-ctrl] launched; poll home/runs/sumo-ctrl/status.json, then: launch.sh stage-r1"
    exit 0 ;;
  stage-r1)
    unset SUMO_RUN_RECORD
    [ -f "$EXP/run_record.json" ] || { echo "refuse: no frozen run_record - run stage-ctrl first (R3h-01)" >&2; exit 2; }
    .venv/bin/python "$IDENTITY" || exit 2
    st=$(wait_terminal sumo-ctrl)
    [ "$st" = "done" ] || { echo "refuse: CTRL terminal state '$st' - R1 not launched" >&2; exit 2; }
    check_backend home/runs/sumo-ctrl || { echo "refuse: CTRL backend drift - R1 not launched (INVALID_BACKEND_DRIFT)" >&2; exit 2; }
    .venv/bin/python "$IDENTITY" || { echo "refuse: identity drift after CTRL - R1 not launched (F08)" >&2; exit 2; }
    touch "$LOCK"; LAUNCH_STARTED=1
    uv run python train.py --config configs/sumo/raw_host.py --label sumo-r1 --seed "$S1" \
      --minutes 60 --model glm-5.3-flash --detach
    st1=$(wait_terminal sumo-r1)
    [ "$st1" = "done" ] || { echo "refuse: R1 terminal state '$st1'" >&2; exit 3; }
    check_backend home/runs/sumo-r1
    .venv/bin/python "$IDENTITY" || { echo "refuse: identity drift after R1" >&2; exit 2; }
    echo "[stage-r1] R1 finished with clean backend + identity; proceed to panels."
    exit 0 ;;
  *) echo "usage: launch.sh [--dry-run|stage-ctrl|stage-r1]" >&2; exit 2 ;;
esac
LAUNCH_STARTED=1
touch "$LOCK"

wait_terminal() {  # echo the run's terminal state; refuses to loop forever
  local label="$1" tries=0
  while [ "$tries" -lt 400 ]; do
    st=$(.venv/bin/python -c "import json;print(json.load(open('home/runs/$label/status.json'))['state'])" 2>/dev/null || echo missing)
    if [ "$st" != "running" ] && [ "$st" != "missing" ]; then echo "$st"; return 0; fi
    tries=$((tries+1)); sleep 15
  done
  echo "timeout"
}

check_backend() {  # the independent script is the ONLY backend authority (R3c-06)
  .venv/bin/python "$EXP/scripts/check_backend.py" "$1"
}

verify_identity() {
  .venv/bin/python "$EXP/scripts/check_identity.py"
}

stage_ctrl() {
  verify_identity
  uv run python train.py --config configs/sumo/board_aligned.py --label sumo-ctrl --seed "$S1" \
    --minutes 60 --model glm-5.3-flash --detach
  echo "[stage-ctrl] launched; poll home/runs/sumo-ctrl/status.json, then run: launch.sh stage-r1"
}

stage_r1() {
  st=$(wait_terminal sumo-ctrl)
  [ "$st" = "done" ] || { echo "refuse: CTRL terminal state '$st' - R1 not launched" >&2; exit 2; }
  check_backend home/runs/sumo-ctrl || { echo "refuse: CTRL backend drift - R1 not launched (INVALID_BACKEND_DRIFT)" >&2; exit 2; }
  verify_identity || { echo "refuse: identity drift after CTRL - R1 not launched (F08)" >&2; exit 2; }
  uv run python train.py --config configs/sumo/raw_host.py --label sumo-r1 --seed "$S1" \
    --minutes 60 --model glm-5.3-flash --detach
  st1=$(wait_terminal sumo-r1)
  [ "$st1" = "done" ] || { echo "refuse: R1 terminal state '$st1'" >&2; exit 3; }
  check_backend home/runs/sumo-r1
  # cross-stage identity: the frozen record still matches the tree (no drift between stages)
  .venv/bin/python - "$EXP" <<'PY'
import json, sys, hashlib, os
EXP = sys.argv[1]
rec = json.load(open(os.path.join(EXP, 'run_record.json')))
def full(p): return hashlib.sha256(open(p, 'rb').read()).hexdigest()
cur = dict(r1_config_sha256=full('configs/sumo/raw_host.py'),
           program_sha256=full('programs/sumo-roles.json'))
for k, v in cur.items():
    if rec.get(k) != v:
        print(f'refuse: cross-stage identity drift on {k}', file=sys.stderr); sys.exit(2)
print('[stage-r1] identity check OK; R1 backend OK')
PY
}

case "$STAGE" in
  --dry-run)
    echo "[dry-run] run_record written (incl. runtime_identity_sha256); NO training launched."
    echo "[dry-run] stage order: stage-ctrl -> wait_terminal -> check_backend -> stage-r1 -> wait_terminal -> check_backend"
    echo "[dry-run] failure at any stage stops the chain (set -e + explicit refusals)."
    exit 0 ;;
  stage-ctrl) stage_ctrl ;;
  stage-r1)   stage_r1 ;;
  *) echo "usage: launch.sh [--dry-run|stage-ctrl|stage-r1]" >&2; exit 2 ;;
esac
