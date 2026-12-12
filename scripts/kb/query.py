#!/usr/bin/env python3
"""Small query CLI over kb/generated/graph.sqlite.

  query.py support <id>    what SUPPORTS/REFUTES this id, and where that support comes from
  query.py open            hypotheses still OPEN
  query.py exclusions      active exclusions and reopen conditions
  query.py chain <id>      DERIVES_FROM chain up to 5 hops

The four commands above are human-facing text.  They are not a machine admission
interface.  The machine interface is structured and reads the authoritative JSONL
fact layer (never the derived SQLite):

  query.py claim <topic>                      structured topic lookup
  query.py brief --task <id> --cutoff <instant> [--candidate file] [--limit N] [--offset N]

Both print one JSON object and exit non-zero when the fact layer is broken.

`support` prints the direct supporters AND their provenance (the evaluation run that
produced the measurement and the artifacts it depends on). A supporter that is a bare
MetricResult is not "checkable evidence" -- a reader has to be able to walk from the
claim down to the file that was measured.
"""
import json, sqlite3, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DB = ROOT / "kb/generated/graph.sqlite"


def label(con, eid):
    row = con.execute("SELECT type,label FROM entities WHERE id=?", (eid,)).fetchone()
    return f"{row[0] if row else '?'}: {row[1] if row else ''}"


def provenance(con, eid, depth=0):
    """the measurement chain behind a supporter: EV --PRODUCES--> RES, and EV --DEPENDS_ON--> ART.
    Both directions matter: the evaluation run points BACK at the result it produced and
    FORWARD at the files it read."""
    out = []
    for src, rel in con.execute("SELECT src,rel FROM relations WHERE dst=? AND rel IN "
                                 "('PRODUCES','EVALUATED_ON')", (eid,)):
        out.append((rel, src))
        if depth < 2:
            out.extend((f"{rel}/{r2}", s2) for r2, s2 in provenance(con, src, depth + 1))
    for dst, rel in con.execute("SELECT dst,rel FROM relations WHERE src=? AND rel IN "
                                 "('DEPENDS_ON','USES_RESOURCE')", (eid,)):
        out.append((rel, dst))
    return out


def _emit(payload, code=0):
    print(json.dumps(payload, ensure_ascii=False, indent=2, sort_keys=True))
    return code


def _cmd_claim(argv):
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from brief import snapshot, claim
    if not argv:
        return _emit({"query_status": "EMPTY", "topic": None, "items": [],
                      "blockers": ["missing_topic"], "complete": True})
    snap = snapshot(ROOT)
    payload = claim(snap, " ".join(argv))
    return _emit(payload, 0 if payload["query_status"] in ("OK", "EMPTY") else 1)


def _cmd_brief(argv):
    import argparse
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from brief import snapshot, brief, paginate
    ap = argparse.ArgumentParser(prog="query.py brief", add_help=True)
    ap.add_argument("--task", required=True)
    ap.add_argument("--cutoff", required=True)
    ap.add_argument("--candidate", default=None)
    ap.add_argument("--limit", type=int, default=None)
    ap.add_argument("--offset", type=int, default=0)
    args = ap.parse_args(argv)
    snap = snapshot(ROOT)
    candidate = None
    if args.candidate:
        try:
            candidate = json.loads(Path(args.candidate).read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            return _emit({"query_status": "ERROR", "blockers": ["candidate_unreadable"],
                          "error": {"code": "candidate_unreadable", "detail": str(exc)}},
                         1)
    payload = brief(snap, args.task, args.cutoff, candidate)
    payload = paginate(payload, args.limit, args.offset)
    return _emit(payload, 0 if payload["query_status"] in ("OK", "EMPTY") else 1)


def main():
    if len(sys.argv) < 2:
        print(__doc__); return
    cmd = sys.argv[1]
    if cmd == "claim":
        return _cmd_claim(sys.argv[2:])
    if cmd == "brief":
        return _cmd_brief(sys.argv[2:])
    con = sqlite3.connect(DB)
    cmd = sys.argv[1]
    if cmd == "support" and len(sys.argv) > 2:
        i = sys.argv[2]
        for src, rel in con.execute("SELECT src, rel FROM relations WHERE dst=? AND rel IN ('SUPPORTS','REFUTES','EQUIVALENT_TO')", (i,)):
            print(f"{rel:9s} {src}  {label(con, src)}")
            for r2, s2 in provenance(con, src):
                print(f"{'':9s} └─ {r2:22s} {s2}  {label(con, s2)}")
    elif cmd == "open":
        # NB: the loop variable must not be named `label` -- that would shadow the helper above
        for i, lbl, data in con.execute("SELECT id,label,data FROM entities WHERE type='Hypothesis'"):
            d = json.loads(data)
            if d.get("status") == "OPEN":
                print(f"{i}  {d['statement']}  (falsifier: {d.get('falsifier')})")
    elif cmd == "exclusions":
        for i, data in con.execute("SELECT id,data FROM entities WHERE type='Exclusion'"):
            d = json.loads(data)
            print(f"{i}: {d['route']} — reopen if {d['reopen_condition']}")
    elif cmd == "chain" and len(sys.argv) > 2:
        cur, seen = sys.argv[2], set()
        for _ in range(5):
            nxt = con.execute("SELECT dst FROM relations WHERE src=? AND rel='DERIVES_FROM'", (cur,)).fetchone()
            if not nxt or nxt[0] in seen: break
            seen.add(nxt[0]); print(f"{cur} ← {nxt[0]}"); cur = nxt[0]
    else:
        print(__doc__)


if __name__ == "__main__":
    raise SystemExit(main() or 0)
