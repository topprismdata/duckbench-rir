#!/usr/bin/env python3
"""Durable per-arm training-attempt claim (R4-02/R4-03, reviewer group A).

One-shot consumption authority for the CTRL and R1 training arms:

    UNUSED -> CLAIMED -> LAUNCHED -> TERMINAL

CLAIMED is an ATOMIC exclusive create of attempts/<arm>.json (O_CREAT|O_EXCL),
bound to the frozen run_record hash, arm, seed, config hash and a unique attempt
id.  Once CLAIMED, no failure path returns the arm to UNUSED: a crash between
claim and launch, a missing status file, a command failure, or a deleted status
all stay consumed.

verify-terminal binds the arm's terminal evidence to THIS attempt:
  - status.json must exist;
  - its started_at must be >= claimed_at (a stale done from an older run refuses);
  - its pid, when present, must match the pid recorded at launch (train.pid);
  - the status+summary identities are registered (full sha256).
"""
import argparse, hashlib, json, os, sys, tempfile, time, uuid

HERE = os.path.dirname(os.path.abspath(__file__))
EXP = os.path.dirname(HERE)
ATTEMPTS = os.path.join(EXP, 'attempts')
ARMS = ('ctrl', 'r1')


def _iso(epoch):
    return time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime(epoch))


def _parse_iso(s):
    if not isinstance(s, str):
        return None
    try:
        import calendar
        return calendar.timegm(time.strptime(s, '%Y-%m-%dT%H:%M:%SZ'))
    except Exception:
        return None


def _sha256(path):
    try:
        return hashlib.sha256(open(path, 'rb').read()).hexdigest()
    except OSError:
        return None


def _path(arm):
    if arm not in ARMS:
        print(f'refuse: unknown arm {arm!r}'); sys.exit(2)
    return os.path.join(ATTEMPTS, f'{arm}.json')


def _atomic_write(path, rec):
    d = os.path.dirname(path) or '.'
    fd, tmp = tempfile.mkstemp(dir=d, prefix='.attempt.', suffix='.tmp')
    try:
        with os.fdopen(fd, 'w') as f:
            json.dump(rec, f, indent=1)
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp, path)
    finally:
        if os.path.exists(tmp):
            try: os.unlink(tmp)
            except OSError: pass


def cmd_claim(args):
    os.makedirs(ATTEMPTS, exist_ok=True)
    p = _path(args.arm)
    rec_sha = _sha256(args.record)
    if rec_sha is None:
        print('refuse: frozen run_record missing/unreadable'); sys.exit(2)
    cfg_sha = _sha256(args.config)
    if cfg_sha is None:
        print('refuse: config missing/unreadable'); sys.exit(2)
    now = int(time.time())
    rec = dict(arm=args.arm, state='CLAIMED', attempt_id=uuid.uuid4().hex,
               claimed_at=now, claimed_at_iso=_iso(now),
               seed=args.seed, record_sha256=rec_sha, config_path=args.config,
               config_sha256=cfg_sha, label=args.label)
    try:
        fd = os.open(p, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o644)
    except FileExistsError:
        prev = json.load(open(p))
        print(json.dumps(dict(refused=True, reason=f'arm {args.arm} already claimed '
                              f'(state={prev.get("state")}, attempt={prev.get("attempt_id")})',
                              state=prev.get('state'))))
        sys.exit(2)
    with os.fdopen(fd, 'w') as f:
        json.dump(rec, f, indent=1)
        f.flush()
        os.fsync(f.fileno())
    print(json.dumps(dict(claimed=True, arm=args.arm, attempt_id=rec['attempt_id'])))
    return 0


def cmd_mark_launched(args):
    p = _path(args.arm)
    if not os.path.exists(p):
        print('refuse: no claim to mark launched'); sys.exit(2)
    rec = json.load(open(p))
    if rec.get('state') != 'CLAIMED':
        print(f'refuse: state {rec.get("state")!r}, mark-launched needs CLAIMED'); sys.exit(2)
    rec['state'] = 'LAUNCHED'
    rec['launched_at'] = int(time.time())
    rec['launched_at_iso'] = _iso(rec['launched_at'])
    if args.pid:
        rec['pid'] = args.pid
    _atomic_write(p, rec)
    print(json.dumps(dict(launched=True, arm=args.arm, attempt_id=rec['attempt_id'])))


def cmd_verify_terminal(args):
    p = _path(args.arm)
    if not os.path.exists(p):
        print('refuse: no attempt claim - cannot verify a terminal'); sys.exit(2)
    rec = json.load(open(p))
    if rec.get('state') == 'TERMINAL':
        # R4c-A (T17): re-verification — EVERY registered terminal evidence file must
        # still exist and byte-match. A missing file is a refusal (never skipped).
        term = rec.get('terminal') or {}
        for filename, field in (('status.json', 'status_sha256'),
                                ('summary.json', 'summary_sha256')):
            expected = term.get(field)
            actual = _sha256(os.path.join(args.run_dir, filename))
            if expected is None or actual is None:
                print(f'refuse: terminal evidence missing: {filename} (expected={expected is not None}, actual={actual is not None})'); sys.exit(2)
            if actual != expected:
                print(f'refuse: terminal evidence changed: {filename}'); sys.exit(2)
        print(json.dumps(dict(terminal=True, arm=args.arm, state=term.get('state'), reverified=True)))
        return 0
    if rec.get('state') != 'LAUNCHED':
        print(f'refuse: state {rec.get("state")!r}, verify-terminal needs LAUNCHED'); sys.exit(2)
    rundir = args.run_dir
    sp = os.path.join(rundir, 'status.json')
    if not os.path.exists(sp):
        print(f'refuse: status.json missing in {rundir} (attempt consumed, no terminal evidence)'); sys.exit(2)
    try:
        st = json.load(open(sp))
    except Exception as e:
        print(f'refuse: status.json unreadable/corrupt ({type(e).__name__})'); sys.exit(2)
    started = _parse_iso(st.get('started_at'))
    if started is None:
        print('refuse: status.json has no valid started_at - cannot bind to this attempt'); sys.exit(2)
    if started < rec['claimed_at']:
        print(f'refuse: status.started_at {st.get("started_at")} predates this attempt claim '
              f'{rec["claimed_at_iso"]} (stale terminal from an older run)'); sys.exit(2)
    # R4c-A (T18): when a launch pid is registered, status.pid MUST be present AND
    # equal. The kit's status.json always writes pid (duck_rl/status.py), so a
    # status without pid is not a legitimate terminal record for a detached run.
    if rec.get('pid') is not None:
        if st.get('pid') is None:
            print(f'refuse: attempt registered pid {rec["pid"]} but status.json has no pid '
                  f'(identity not bound - see duck_rl/status.py, status always carries pid)'); sys.exit(2)
        if st.get('pid') != rec['pid']:
            print(f'refuse: status.pid {st.get("pid")} != launch pid {rec["pid"]}'); sys.exit(2)
    # R4c-A: summary.json is part of the terminal evidence: its absence refuses
    # (a terminal without a backend summary cannot be verified).
    sump = os.path.join(rundir, 'summary.json')
    if not os.path.exists(sump):
        print(f'refuse: summary.json missing in {rundir} (terminal evidence incomplete)'); sys.exit(2)
    rec['state'] = 'TERMINAL'
    rec['terminal'] = dict(
        state=st.get('state'), status_path=os.path.abspath(sp),
        status_sha256=_sha256(sp), started_at=st.get('started_at'), pid=st.get('pid'),
        summary_path=os.path.abspath(sump),
        summary_sha256=_sha256(sump),
        verified_at=_iso(int(time.time())))
    _atomic_write(p, rec)
    print(json.dumps(dict(terminal=True, arm=args.arm, state=st.get('state'),
                          status_sha256=rec['terminal']['status_sha256'][:16],
                          summary_sha256=rec['terminal']['summary_sha256'][:16])))
    return 0


def cmd_show(args):
    p = _path(args.arm) if args.arm else None
    if p and os.path.exists(p):
        print(json.dumps(json.load(open(p)), indent=1))
    else:
        print(json.dumps(dict(state='UNUSED', arm=args.arm)))


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest='cmd', required=True)
    c = sub.add_parser('claim'); c.add_argument('--arm', required=True)
    c.add_argument('--record', required=True); c.add_argument('--seed', type=int, required=True)
    c.add_argument('--config', required=True); c.add_argument('--label', required=True)
    c.set_defaults(fn=cmd_claim)
    m = sub.add_parser('mark-launched'); m.add_argument('--arm', required=True)
    m.add_argument('--pid', type=int); m.set_defaults(fn=cmd_mark_launched)
    v = sub.add_parser('verify-terminal'); v.add_argument('--arm', required=True)
    v.add_argument('--run-dir', required=True); v.set_defaults(fn=cmd_verify_terminal)
    s = sub.add_parser('show'); s.add_argument('--arm'); s.set_defaults(fn=cmd_show)
    a = ap.parse_args()
    rc = a.fn(a)
    sys.exit(rc or 0)


if __name__ == '__main__':
    main()
