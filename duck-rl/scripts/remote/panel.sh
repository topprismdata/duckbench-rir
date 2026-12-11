#!/usr/bin/env bash
# Run the official-seed scoring panel (16 chunks x 24 seeds = 472-855) for one policy directory
# on the campaign box, then pull the chunk JSONs back.
#   usage: panel.sh <label> <dir-with-strategy-and-policy-files>
#
# The staging tarball and the pulled output live in <repo>/.runtime, not in /tmp.
set -u
HERE=$(cd "$(dirname "$0")" && pwd)
REPO=$(cd "$HERE/../../.." && pwd)
RUNTIME=${DUCK_RUNTIME:-$REPO/.runtime}
LAB=$1
SRC=$2
KH=$RUNTIME/known_hosts
CP=$RUNTIME/ctrl
HOST=${DUCK_SSH_HOST:-ghb@192.168.31.187}
mkdir -p "$RUNTIME"
SC="sshpass -p 1234 scp -o UserKnownHostsFile=$KH -o StrictHostKeyChecking=no -o PreferredAuthentications=password -o PubkeyAuthentication=no -o IdentityAgent=none -o ControlPath=$CP"
R="ssh -o ControlPath=$CP $HOST"
tar -czf "$RUNTIME/$LAB.tar.gz" -C "$(dirname "$SRC")" "$(basename "$SRC")"
timeout 120 $SC "$RUNTIME/$LAB.tar.gz" "$HOST:C:/Users/ghb/" >/dev/null 2>&1
b=$(printf '$ProgressPreference="SilentlyContinue"; Set-Location C:\\Users\\ghb; tar -xzf %s.tar.gz; Set-Location %s\\%s; New-Item -ItemType Directory -Force -Path out | Out-Null; foreach($s in 0..15){ $a=472+$s*24; $z=$a+23; $o=& node C:\\Users\\ghb\\duckbench\\node_modules\\duckbench\\dist\\main.js simulate sprint strategy.json --seeds "$a-$z" --brief --json 2>&1; $o | Out-File -Encoding utf8 ("out\\panel_"+$a+".json") }; "CALLS=" + (Get-ChildItem out\\panel_*.json).Count' "$LAB" "$LAB" "$(basename "$SRC")" | iconv -f UTF-8 -t UTF-16LE | base64 | tr -d '\n')
timeout 280 $R "powershell -NoProfile -EncodedCommand $b" 2>&1 | tr -d '\r' | tail -2
timeout 180 $SC "$HOST:C:/Users/ghb/$LAB/out/" "$RUNTIME/${LAB}_out_tmp" -r >/dev/null 2>&1 || \
  timeout 180 $R "Set-Location C:\\Users\\ghb\\$(basename "$SRC"); tar -czf C:\\Users\\ghb\\${LAB}_out.tar.gz out"
echo "panel[$LAB] local files: $(ls "$RUNTIME/${LAB}_out_tmp" 2>/dev/null | wc -l)"
