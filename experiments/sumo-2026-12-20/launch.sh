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

# R3e-03: the FIRST freeze is authoritative and immutable. Later stages must not
# rewrite it; S1 comes FROM the frozen record and an env override mismatch refuses.
if [ -f "$EXP/run_record.json" ]; then
  FROZEN_S1=$(.venv/bin/python -c "import json;print(json.load(open('$EXP/run_record.json'))['S1'])")
  [ "$S1" = "$FROZEN_S1" ] || { echo "refuse: S1=$S1 conflicts with frozen run_record S1=$FROZEN_S1 (first freeze is immutable)" >&2; exit 2; }
else
  .venv/bin/python - "$S1" "$EXP" <<'PY'
import json, sys, hashlib, os
S1, EXP = sys.argv[1], sys.argv[2]
def full(p): return hashlib.sha256(open(p, 'rb').read()).hexdigest()
rec = dict(S1=int(S1), frozen_at=os.popen('date -u +%FT%TZ').read().strip(),
  ctrl_config_sha256=full('configs/sumo/board_aligned.py'),
  r1_config_sha256=full('configs/sumo/raw_host.py'),
  program_sha256=full('programs/sumo-roles.json'),
  gate_contract_sha256=full(os.path.join(EXP, 'contracts/gate_contract.json')),
  experiment_contract_sha256=full(os.path.join(EXP, 'contracts/experiment_contract.json')),
  seed_registry_sha256=full(os.path.join(EXP, 'contracts/seed_registry.json')),
  runtime_identity_sha256=full(os.path.join(EXP, 'contracts/runtime_identity.json')))
json.dump(rec, open(os.path.join(EXP, 'run_record.json'), 'w'), indent=1)
print(json.dumps(rec, indent=1))
PY
fi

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

stage_ctrl() {
  uv run python train.py --config configs/sumo/board_aligned.py --label sumo-ctrl --seed "$S1" \
    --minutes 60 --model glm-5.3-flash --detach
  echo "[stage-ctrl] launched; poll home/runs/sumo-ctrl/status.json, then run: launch.sh stage-r1"
}

stage_r1() {
  st=$(wait_terminal sumo-ctrl)
  [ "$st" = "done" ] || { echo "refuse: CTRL terminal state '$st' - R1 not launched" >&2; exit 2; }
  check_backend home/runs/sumo-ctrl || { echo "refuse: CTRL backend drift - R1 not launched (INVALID_BACKEND_DRIFT)" >&2; exit 2; }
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
