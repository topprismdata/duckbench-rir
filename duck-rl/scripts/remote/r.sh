#!/usr/bin/env bash
# Run one PowerShell command on the campaign box over the multiplexed channel.
#   usage: r.sh '<powershell one-liner>'
#
# Runtime state (control socket, known_hosts) lives in <repo>/.runtime, not in /tmp.
set -u
HERE=$(cd "$(dirname "$0")" && pwd)
REPO=$(cd "$HERE/../../.." && pwd)
RUNTIME=${DUCK_RUNTIME:-$REPO/.runtime}
CP=$RUNTIME/ctrl
HOST=${DUCK_SSH_HOST:-ghb@192.168.31.187}
b=$(printf '$ProgressPreference="SilentlyContinue"; %s' "$1" | iconv -f UTF-8 -t UTF-16LE | base64 | tr -d '\n')
ssh -o ControlPath="$CP" -o ControlMaster=no "$HOST" \
  "powershell -NoProfile -EncodedCommand $b" 2>&1 | tr -d '\r' | strings | grep -avi clixml
