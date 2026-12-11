#!/usr/bin/env bash
# Open (or reuse) the multiplexed SSH master to the campaign box.
#
# Runtime state lives in the repo's .runtime/ dir, never in /tmp: /tmp is wiped, and a wiped
# control socket makes every remote probe look like "nothing is running" (the arms print
# "(no log)" instead of an error). The box's host key is the campaign's own known_hosts file -
# the entry in ~/.ssh/known_hosts for the same address is a different key.
#
#   DUCK_RUNTIME  runtime dir (default: <repo>/.runtime)
#   DUCK_SSH_HOST box host      (default: ghb@192.168.31.187)
#   DUCK_SSH_PASSWORD box password (default: 1234, the campaign box)
set -u
HERE=$(cd "$(dirname "$0")" && pwd)
REPO=$(cd "$HERE/../../.." && pwd)
RUNTIME=${DUCK_RUNTIME:-$REPO/.runtime}
KH=$RUNTIME/known_hosts
CP=$RUNTIME/ctrl
HOST=${DUCK_SSH_HOST:-ghb@192.168.31.187}
PASS=${DUCK_SSH_PASSWORD:-1234}
mkdir -p "$RUNTIME"
[ -f "$KH" ] || cp "$HERE/known_hosts" "$KH" 2>/dev/null || true
for i in 1 2 3 4 5; do
  if ssh -o ControlPath="$CP" -S "$CP" -O check "$HOST" >/dev/null 2>&1; then echo "master already up"; exit 0; fi
  sshpass -p "$PASS" ssh -o UserKnownHostsFile="$KH" -o StrictHostKeyChecking=no \
    -o PreferredAuthentications=password -o PubkeyAuthentication=no -o IdentityAgent=none \
    -o NumberOfPasswordPrompts=1 -o ConnectTimeout=20 \
    -o ControlMaster=yes -o ControlPath="$CP" -o ControlPersist=1800 -fN "$HOST" && sleep 2 \
    && ssh -o ControlPath="$CP" -O check "$HOST" && { echo "master up (try $i)"; exit 0; }
  echo "retry $i after auth failure"; sleep 8
done
echo "master failed"; exit 1
