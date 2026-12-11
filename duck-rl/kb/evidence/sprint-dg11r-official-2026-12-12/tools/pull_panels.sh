#!/usr/bin/env bash
# pull panel out dirs from the server -> /tmp/ssh187/panels_local/<label>/panel_*.json
set -u
KH=/tmp/ssh187/known_hosts; CP=/tmp/ssh187/ctrl
R="ssh -o ControlPath=$CP ghb@192.168.31.187"
mkdir -p /tmp/ssh187/panels_local
labels="$*"
for l in $labels; do
  rm -rf /tmp/ssh187/panels_local/$l; mkdir -p /tmp/ssh187/panels_local/$l
  timeout 200 $R "powershell -NoProfile -Command \"Set-Location C:\\Users\\ghb\\panels\\$l\\out; tar -czf C:\\Users\\ghb\\panels\\$l.tar.gz panel_*.json\"" >/dev/null 2>&1
  timeout 200 sshpass -p 1234 scp -o UserKnownHostsFile=$KH -o StrictHostKeyChecking=no -o PreferredAuthentications=password -o PubkeyAuthentication=no -o IdentityAgent=none -o ControlPath=$CP ghb@192.168.31.187:C:/Users/ghb/panels/$l.tar.gz /tmp/ssh187/panels_local/$l/ >/dev/null 2>&1
  if [ -f /tmp/ssh187/panels_local/$l/$l.tar.gz ]; then
    tar -xzf /tmp/ssh187/panels_local/$l/$l.tar.gz -C /tmp/ssh187/panels_local/$l/ 2>/dev/null
    rm -f /tmp/ssh187/panels_local/$l/$l.tar.gz
  fi
  echo "pulled $l: $(ls /tmp/ssh187/panels_local/$l/panel_*.json 2>/dev/null | wc -l) chunk files"
done
