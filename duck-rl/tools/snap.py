#!/usr/bin/env python3
"""One status snapshot for all arms: one ssh round-trip, parsed locally.

Copied from the sprint campaign's /tmp/ssh187/rep/snap.py (2026-12-12, the run that watched
tw_*/cu_* until all eight arms settled). The parsing is unchanged; the hard-coded values became
environment overrides, because the original paths live in /tmp and the arm set changes per round:

    DUCK_SSH_CTRL         ssh ControlPath master socket (default: the campaign's /tmp/ssh187/ctrl)
    DUCK_ARMS             space-separated arm labels     (default: the eight sprint arms)
    DUCK_SSH_HOST         ssh host                       (default: ghb@192.168.31.187)
    DUCK_SSH_KNOWN_HOSTS  known_hosts file (default: the campaign's /tmp/ssh187/known_hosts;
                          the box's key is NOT in ~/.ssh/known_hosts - see the note below)
    DUCK_SSH_PASSWORD     box password; when set and the multiplexed master is down, this script
                          re-opens the master itself (sshpass) instead of failing

The original printed "(no log)" for every arm when the ssh multiplexed master had died - a broken
connection read exactly like an idle fleet. Fixed here: ssh failures are reported on stderr and
the run exits non-zero, and the master is re-opened when a password is available.

Note on the host key: the campaign's known_hosts holds the key the box presents today. The entry
in ~/.ssh/known_hosts for the same address is a different key, so a plain `ssh` to that address
fails with "REMOTE HOST IDENTIFICATION HAS CHANGED" unless the campaign's file is used.

Output: one line per arm (iteration, steps, elapsed, sps, best in-loop eval, done marker) and
the aggregate sps of all arms - the same shape the campaign's ticker printed.
"""
import base64
import datetime
import os
import re
import subprocess
import sys

ARMS = os.environ.get(
    "DUCK_ARMS",
    "tw_ctl tw_cand tw_zero tw_ctl_s1202 cu_ctl cu_cand cu_zero cu_ctl_s1202",
).split()
# Runtime state lives in the repo's .runtime dir, not in /tmp: /tmp is wiped, and a wiped control
# socket makes every arm look idle (the original printed "(no log)" for all of them).
_DEFAULT_RUNTIME = Path(__file__).resolve().parents[2] / ".runtime"
CP = os.environ.get("DUCK_SSH_CTRL", str(_DEFAULT_RUNTIME / "ctrl"))
HOST = os.environ.get("DUCK_SSH_HOST", "ghb@192.168.31.187")
KH = os.environ.get("DUCK_SSH_KNOWN_HOSTS", str(_DEFAULT_RUNTIME / "known_hosts"))
PASSWORD = os.environ.get("DUCK_SSH_PASSWORD", "")

SSH_OPTS = ["-o", "ControlPath=" + CP, "-o", "ServerAliveInterval=20"]
if os.path.exists(KH):
    SSH_OPTS += ["-o", "UserKnownHostsFile=" + KH, "-o", "StrictHostKeyChecking=no"]


def _master_up() -> bool:
    r = subprocess.run(
        ["ssh", "-o", "ControlPath=" + CP, "-O", "check", HOST],
        capture_output=True,
        text=True,
    )
    return r.returncode == 0


def _open_master() -> bool:
    """Re-open the multiplexed master (password auth) when a password is available."""
    if not PASSWORD:
        return False
    cmd = [
        "sshpass",
        "-p",
        PASSWORD,
        "ssh",
        "-o",
        "UserKnownHostsFile=" + KH,
        "-o",
        "StrictHostKeyChecking=no",
        "-o",
        "PreferredAuthentications=password",
        "-o",
        "PubkeyAuthentication=no",
        "-o",
        "IdentityAgent=none",
        "-o",
        "NumberOfPasswordPrompts=1",
        "-o",
        "ConnectTimeout=20",
        "-o",
        "ControlMaster=yes",
        "-o",
        "ControlPath=" + CP,
        "-o",
        "ControlPersist=1800",
        "-fN",
        HOST,
    ]
    r = subprocess.run(cmd, capture_output=True, text=True)
    return r.returncode == 0 and _master_up()


ps = ["$ProgressPreference='SilentlyContinue';"]
for a in ARMS:
    ps.append(
        '$f="C:\\Users\\ghb\\%s.log"; if(Test-Path $f){ "###ARM %s"; Get-Content $f | '
        'Select-String -Pattern "it\\s+\\d+ steps|TS eval ckpt-|done:|Start -> trained|'
        'Training didn\'t help" | ForEach-Object { $_.Line } }' % (a, a)
    )
enc = base64.b64encode("".join(ps).encode("utf-16-le")).decode()

if not _master_up() and not _open_master():
    print(
        "snap.py: ssh multiplexed master for %s is not up and could not be re-opened "
        "(DUCK_SSH_PASSWORD not set or wrong)." % HOST,
        file=sys.stderr,
    )
    sys.exit(2)

r = subprocess.run(
    ["ssh", *SSH_OPTS, HOST, "powershell -NoProfile -EncodedCommand " + enc],
    capture_output=True,
    timeout=240,
)
if r.returncode != 0:
    print("snap.py: ssh failed (rc=%d): %s" % (r.returncode, r.stderr.decode("utf-8", "replace")),
          file=sys.stderr)
    sys.exit(2)
out = r.stdout.decode("utf-8", "replace")

cur = None
data = {}
for line in out.splitlines():
    m = re.match(r"###ARM (\S+)", line)
    if m:
        cur = m.group(1)
        data[cur] = {"evals": [], "done": None, "verdict": None, "last": None}
        continue
    if cur is None:
        continue
    d = data[cur]
    m = re.search(r"it\s+(\d+)\s+steps\s+(\d+)\s+t\s+(\d+)s\s+sps\s+(\d+)", line)
    if m:
        d["last"] = tuple(int(x) for x in m.groups())
    m = re.search(r"TS eval ckpt-(\d+)\.onnx: best 8 of 16 ([0-9.]+) s", line)
    if m:
        d["evals"].append((int(m.group(1)), float(m.group(2))))
    m = re.search(r"done:\s+([0-9,]+) env steps", line)
    if m:
        d["done"] = int(m.group(1).replace(",", ""))
    m = re.search(r"Start -> trained \(same seeds[^)]*\):\s*([0-9.]+) s.*->\s*([0-9.]+) s", line)
    if m:
        d["verdict"] = ("start", float(m.group(1)), "trained", float(m.group(2)))
    m = re.search(r"Training didn't help:\s*start\s*([0-9.]+) s.*->\s*([0-9.]+) s", line)
    if m:
        d["verdict"] = ("start", float(m.group(1)), "trained", float(m.group(2)), "no-better")

ts = datetime.datetime.now().strftime("%H:%M:%S")
print(f"=== snapshot {ts} ===")
tot = 0
for a in ARMS:
    d = data.get(a)
    if not d:
        print(f"{a:14} (no log)")
        continue
    ev = d["evals"]
    best = min(ev, key=lambda r: r[1]) if ev else None
    l = d["last"]
    st = f"it={l[0]:<5} steps={l[1]:<11,} t={l[2]:<5}s sps={l[3]:<6}" if l else "starting"
    if l:
        tot += l[3]
    ex = f"best_inloop={best[1]:.2f}@{best[0]:,} evals={len(ev)}" if best else "evals=0"
    fin = ("DONE steps=%s %s" % (f"{d['done']:,}", d["verdict"])) if d["done"] else ""
    print(f"{a:14} {st} {ex:34} {fin}")
print(f"aggregate_sps={tot}")
