#!/usr/bin/env python3
"""K92 addendum (2026-12-20): register the FINAL seesaw-race ladder snapshot.

The K92 registration (register_k92_2026_12_20.py) recorded LB:seesaw-race:2026-12-20
at the 1560 / 9-8-3 intermediate snapshot of the hourly ladder log.  RESULTS.md then
logged one more match that same day (a draw): the final same-day state is

    @topprism v4  1558  9-8-4  #1   (quacker 1545, scrooge 1522)

appended in RESULTS.md's "KB 登记（2026-12-20）" section.  The K92 doc's
"最新核实 1560，9–8–3" line is therefore a stale intermediate, not the final state.

House rule (kb/README.md): a superseded record is not deleted; a new entity plus a
SUPERSEDES edge is added.  This script appends, idempotent by id / edge key:

  LB    LB:seesaw-race:2026-12-20:late   (final same-day snapshot)
  edge  LB:seesaw-race:2026-12-20:late SUPERSEDES LB:seesaw-race:2026-12-20
  edge  LB:seesaw-race:2026-12-20:late SUPPORTS   CLM:seesaw:p0-rl-port-2026-12-20

The earlier entity stays byte-unchanged; the SUPERSEDES edge carries the correction
through the query layer.

Both stores are APPEND-ONLY: existing bytes are never rewritten or deduplicated.
(the first draft of this script rewrote relations.jsonl with a (from, relation, to)
dedup, which deleted committed edges that carry a distinguishing "kind" field, e.g.
the attribution-ledger "decisive"/"supporting (...)" DERIVES_FROM variants; those
were restored and the key now includes "kind".)
"""
import hashlib
import json
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
KB = ROOT / "kb" / "data"
sys.path.insert(0, str(ROOT / "scripts" / "kb"))
import factlayer  # noqa: E402

NOW = datetime.now(timezone(timedelta(hours=8))).isoformat(timespec="seconds")
RESULTS = "experiments/seesaw-rl-2026-12-19/RESULTS.md"

OLD_LB = "LB:seesaw-race:2026-12-20"
NEW_LB = "LB:seesaw-race:2026-12-20:late"
CLM = "CLM:seesaw:p0-rl-port-2026-12-20"


def sha(path):
    return hashlib.sha256((ROOT / path).read_bytes()).hexdigest()


def ref(path, note=None):
    o = {"kind": "REPOSITORY_FILE", "path": path, "sha256": sha(path), "verification": "VERIFIED"}
    if note:
        o["note"] = note
    return o


entities = [
    {"id": NEW_LB, "type": "LeaderboardSnapshot", "schema_version": "0.2.0",
     "label": ("seesaw-race leaderboard 2026-12-20 final: @topprism v4 1558 #1 "
               "(9-8-4 W-L-D); quacker 1545, scrooge 1522"),
     "recorded_at": NOW, "created_by": "agent", "origin": "CAMPAIGN",
     "source_refs": [ref(RESULTS, "KB 登记（2026-12-20） section: final same-day snapshot "
                                 "1558 9-8-4 #1 (post-draw); supersedes the 1560 9-8-3 intermediate")],
     "data": {
         "challenge": "seesaw-race",
         # exact match time is not logged separately; RESULTS.md mtime is the source
         # write point by which the final snapshot was recorded.
         "observed_at": "2026-12-20T06:29:57+08:00",
         "observed_at_basis": "RESULTS.md file mtime (source write point; hourly ladder log is prose-only)",
         "record_value": None,
         "holder": "topprism",
         "note": ("final same-day snapshot; supersedes the 1560 9-8-3 intermediate "
                  f"({OLD_LB}). W-L-D basis: one added draw D, rating 1560->1558; "
                  "#2 quacker-yyc 1545; #3 scrooge 1522. Rating still #1."),
         "our_rating": 1558,
         "our_record": "9-8-4",
         "our_rank": 1,
         "supersedes_snapshot": OLD_LB,
     }},
]

relations = [
    {"from": NEW_LB, "relation": "SUPERSEDES", "to": OLD_LB},
    {"from": NEW_LB, "relation": "SUPPORTS", "to": CLM},
]


def existing_ids(wanted):
    """Line-prefix scan of the JSONL stores (no full parse of giant Decision lines)."""
    need = {w.encode() for w in wanted}
    found = set()
    for name in ("domain", "assets", "experiments", "evaluations", "knowledge", "learning"):
        p = KB / f"{name}.jsonl"
        if not p.exists():
            continue
        with open(p, "rb") as fh:
            for raw in fh:
                head = raw[:600]
                for n in list(need):
                    if n in head:
                        try:
                            d = factlayer.loads_line(raw)
                        except Exception:
                            continue
                        if d.get("id") in wanted:
                            found.add(d["id"])
                            need.discard(n)
                if not need:
                    return found
    return found


def main():
    wanted = {e["id"] for e in entities}
    have = existing_ids(wanted)
    missing = [e for e in entities if e["id"] not in have]
    if missing:
        with open(KB / "knowledge.jsonl", "a", encoding="utf-8") as fh:
            for e in missing:
                fh.write(json.dumps(e, ensure_ascii=False) + "\n")
    print("knowledge.jsonl: appended", len(missing), "of", len(entities))

    # relations: append-only; existing bytes are never rewritten.
    rp = KB / "relations.jsonl"
    data = rp.read_bytes() if rp.exists() else b""
    if data and not data.endswith(b"\n"):
        data += b"\n"
    existing = set()
    for raw in data.split(b"\n"):
        line = raw.decode().strip()
        if not line:
            continue
        r = json.loads(line)
        existing.add((r["from"], r["relation"], r["to"], r.get("kind")))
    added_lines = []
    for r in relations:
        key = (r["from"], r["relation"], r["to"], r.get("kind"))
        if key not in existing:
            added_lines.append(json.dumps(r, ensure_ascii=False))
            existing.add(key)
    if added_lines:
        with open(rp, "ab") as fh:
            for line in added_lines:
                fh.write((line + "\n").encode())
    print("relations.jsonl: +%d (append-only)" % len(added_lines))


if __name__ == "__main__":
    main()