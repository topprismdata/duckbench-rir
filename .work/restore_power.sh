#!/bin/bash
# Restore the Windows power settings after the Steps chain finishes.
#
# Why this exists: the chain runs for hours with standby/hibernate disabled (Windows idles on
# *input*, so a fully loaded machine still sleeps, and a sleeping trainer freezes the process
# while the wall clock keeps running). If the session ends before the restore runs, the
# user's machine would never sleep again. This script makes the restore automatic, so the
# safety net does not depend on me being around.
#
# TWO environment facts this script must survive (both learned the hard way here):
#  1. A detached/nohup'd shell on this box is WSL2 (Linux), where the Windows drive is
#     /mnt/c — so "C:/Windows/..." and "/c/Windows/..." do NOT resolve, only /mnt/c does.
#     Hence the resolution fallback chain below, and the startup self-check.
#  2. `powercfg /change` takes MINUTES while `powercfg /q` prints SECONDS. The machine's
#     originals were standby-ac 1200 s (20 min), hibernate-ac 1860 s (31 min),
#     hibernate-dc 1800 s (30 min); standby-dc was already 0 (never) and is left alone.
#     Passing the raw second counts would set a 20-HOUR sleep timer instead of 20 minutes.

# --- resolve the repo (relative first: proven to work in the detached shell) ---
# The project moved to D: on 2026-11-29, so the old C: fallback is dead -- but the
# relative path is resolved first and is the one that matters.
REPO=""
for cand in "$(cd "$(dirname "$0")/.." 2>/dev/null && pwd)" \
            "/mnt/d/duckbench-rir" \
            "/mnt/c/Users/ghb/projects/duckbench-rir" \
            "$(pwd)"; do
  [ -n "$cand" ] && [ -f "$cand/.work/chain_progress.json" ] && { REPO="$cand"; break; }
done
if [ -z "$REPO" ]; then
  echo "[restore] FAILED to locate the repo (.work/chain.out not found); nothing restored" >&2
  exit 1
fi
cd "$REPO" || exit 1
CHAIN_OUT="$REPO/.work/chain.out"
PROGRESS="$REPO/.work/chain_progress.json"

# --- how do we know the chain is over? ---
# NOT by grepping chain.out for "chain finished": the driver was restarted mid-chain and its
# stdout never reached that file, so that marker never appears and the waiter would sit for
# its full 20-hour budget. The reliable signals are the ones the driver writes itself:
# the progress file gets the last stage, and the three gate files appear.
chain_ended() {
	grep -qE "chain finished|stopping the chain" "$CHAIN_OUT" 2>/dev/null && return 0
	[ -f "$PROGRESS" ] && grep -q '"omp_st_s2c"' "$PROGRESS" 2>/dev/null && return 0
	local f
	for f in "$REPO/.work/gate_omp_st_s2c_8_71.json" "$REPO/.work/gate_omp_st_s2c_8_39.json" \
	         "$REPO/.work/gate_omp_st_s2c_0_7.json"; do
		[ -f "$f" ] || return 1
	done
	return 0
}

# --- resolve powercfg (fallback chain; the first that runs wins) ---
PC=""
for cand in "$(command -v powercfg 2>/dev/null)" \
            "/mnt/c/Windows/System32/powercfg.exe" \
            "/mnt/c/Windows/Sysnative/powercfg.exe" \
            "C:/Windows/System32/powercfg.exe"; do
  if [ -n "$cand" ] && "$cand" /? >/dev/null 2>&1; then PC="$cand"; break; fi
done

# --- STARTUP SELF-CHECK: make "can this actually work" visible now, not 2 hours from now ---
echo "[restore] repo  : $REPO"
echo "[restore] powercfg: ${PC:-<NOT FOUND>}"
if [ -z "$PC" ]; then
  echo "[restore] FAILED: no working powercfg in this environment; the power settings were NOT restored" >&2
  exit 1
fi
echo "[restore] self-check: powercfg runs here ->"
"$PC" /q SCHEME_CURRENT SUB_SLEEP STANDBYIDLE 2>&1 | tail -3
echo "[restore] self-check: chain signals -> $(grep -cE 'chain finished|stopping the chain' "$CHAIN_OUT" 2>/dev/null) end-markers in chain.out, last stage in the progress file: $(grep -c '"omp_st_s2c"' "$PROGRESS" 2>/dev/null)"
echo "[restore] waiting for the chain to end..."

# --- wait for the chain to end, either way ---
for i in $(seq 1 1200); do
  chain_ended && break
  sleep 60
done

sleep 45   # a moment for the chain's last writes

# --- restore (minute values!) ---
RC=0
"$PC" /change standby-timeout-ac 20   || RC=1
"$PC" /change hibernate-timeout-ac 31 || RC=1
"$PC" /change hibernate-timeout-dc 30 || RC=1
# standby-timeout-dc was already 0 (never) and was never changed: leave it.

# --- verify by reading back, and only then claim success ---
AC=$( "$PC" /q SCHEME_CURRENT SUB_SLEEP STANDBYIDLE 2>&1 | grep -oE '0x[0-9a-f]{8}' | tail -2 | head -1 )
HAC=$( "$PC" /q SCHEME_CURRENT SUB_SLEEP HIBERNATEIDLE 2>&1 | grep -oE '0x[0-9a-f]{8}' | tail -2 | head -1 )
HDC=$( "$PC" /q SCHEME_CURRENT SUB_SLEEP HIBERNATEIDLE 2>&1 | grep -oE '0x[0-9a-f]{8}' | tail -1 )
echo "[restore] readback: standby-ac=$AC (want 0x000004b0=1200s)  hibernate-ac=$HAC (want 0x00000744=1860s)  hibernate-dc=$HDC (want 0x00000708=1800s)"
if [ "$RC" -eq 0 ] && [ "$AC" = "0x000004b0" ] && [ "$HAC" = "0x00000744" ] && [ "$HDC" = "0x00000708" ]; then
  # quote the format: an unquoted "%Y-%m-%d %H:%M:%S" is split by the shell and date then
  # complains "extra operand" -- which is what happened the first time this ran
  echo "[restore] OK: power settings restored at $(date "+%Y-%m-%d %H:%M:%S")"
else
  echo "[restore] FAILED: rc=$RC, readback did not match the originals (AC=$AC HAC=$HAC HDC=$HDC)" >&2
  exit 1
fi
