#!/usr/bin/env python3.12
"""F5 P3 governance-attributed session activity proxy (BOUNDED_PROXY_ESTIMATE).

Reads omp session JSONL transcripts (``sessions/*/*.jsonl``) and computes a
bounded proxy of observable *agent session activity* attributed to governance
work.  It is NOT human labor time and NOT a precise cost estimate.

Method (frozen by docs/specs/2026-12-18-f1b-f5-final-design.md):

* only ``type=="message"`` records with ``role`` in {user, assistant} count as
  activity; each message's timestamp is the record's **top-level** ``timestamp``
  (ISO-8601 UTC); records without a parseable timestamp are excluded and
  disclosed in ``coverage``;
* consecutive messages within a session are connected when the gap is <= 5 min
  (frozen; 3 and 10 min reported as sensitivity); connected span = active;
* intervals across all sessions are unioned per elementary sub-interval, split
  at local-day boundaries in the chosen timezone, so overlapping sessions are
  never double counted and category sums equal the total;
* attribution is by toolCall argument text touching governance paths (not cwd):
  ``scripts/kb/``, ``scripts/rl/``, ``sop-package/``, ``papers/methodology*``,
  ``kb/data/``, ``kb/K*``, ``AGENT_INSTRUCTIONS.md``;
* classification: repair keywords -> GOV_FAULT_REPAIR; write/edit of scripts/kb
  or scripts/rl -> GOV_DEVELOPMENT; other governance touch -> GOV_MAINTENANCE;
  a message with both governance and non-governance tool calls -> MIXED; a
  segment whose overlapping intervals carry different classes -> MIXED; no
  governance touch -> BUSINESS_OR_UNKNOWN;
* ``model_usage`` records provide an independent cross-check (A'): sum
  ``duration`` for non-background ``purpose`` values, including the list of
  excluded background purposes.

Output is JSON; exit 1 if any single local day exceeds 24h or the category
sum exceeds the total (both are necessary conditions, not sufficiency proof).
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from collections import Counter, defaultdict
from datetime import datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

GOV_MARKERS = (
    "scripts/kb/",
    "scripts/rl/",
    "sop-package/",
    "papers/methodology",
    "kb/data/",
    "kb/K",
    "AGENT_INSTRUCTIONS.md",
)
REPAIR_WORDS = (
    "修复", "故障", "报错", "错误", "bug", "Bug", "BUG", "fix", "Fix",
    "debug", "broken", "regression", "回归",
)
BG_PURPOSES = frozenset({
    "title", "title-fork", "memory", "job-widget", "job-caption",
    "composer-prediction", "recap", "image-question", "skill-description",
    "web-search", "auto-graph", "auto-thinking", "compaction:handoff",
    "compaction:soft", "compaction:remote", "compaction:advisor",
    "discarded-turn", "find",
})
CATEGORIES = (
    "GOV_DEVELOPMENT",
    "GOV_MAINTENANCE",
    "GOV_FAULT_REPAIR",
    "MIXED",
    "BUSINESS_OR_UNKNOWN",
)


def _parse_ts(value: str) -> datetime | None:
    if not isinstance(value, str) or not value:
        return None
    try:
        return datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        return None


def _tool_calls(message: dict) -> list[tuple[str, str]]:
    out = []
    content = message.get("content")
    if not isinstance(content, list):
        return out
    for item in content:
        if isinstance(item, dict) and item.get("type") == "toolCall":
            args = item.get("arguments")
            if isinstance(args, str):
                text = args
            else:
                text = json.dumps(args, ensure_ascii=False, sort_keys=True)
            out.append((str(item.get("name", "")), args))
    return out


_REPAIR_RE = re.compile(
    r"(修复|故障|报错|错误|勘误|回归|\b(fix|fixes|fixed|fixing|bug|bugs|debug|"
    r"debugging|broken|regression|regressions)\b)", re.IGNORECASE)
#: keys whose values are *searched* for repair markers.  Content/code/memory/
#: text/html payloads are what the agent writes, not the activity label, so a
#: "bug" inside a document body must never turn a dev write into FAULT_REPAIR.
_REPAIR_SEARCH_KEYS = ("i", "intent", "command", "path", "input", "file", "files")
_DEV_TOOLS = ("write", "edit", "ast_edit")


def _call_search_text(args) -> str:
    if isinstance(args, str):
        return args
    if isinstance(args, dict):
        parts = []
        for key in _REPAIR_SEARCH_KEYS:
            v = args.get(key)
            if isinstance(v, str):
                parts.append(v)
            elif isinstance(v, (list, tuple)):
                parts.extend(str(x) for x in v)
        return " ".join(parts)
    return str(args)


def _call_paths(args) -> list[str]:
    if isinstance(args, dict):
        return [str(v) for key in ("path", "input", "command", "file", "files")
                if isinstance((v := args.get(key)), str)]
    if isinstance(args, str):
        return [args]
    return [json.dumps(args, ensure_ascii=False)]


def _classify_message(message: dict) -> str:
    role = message.get("role")
    if role != "assistant":
        return "USER"
    calls = _tool_calls(message)
    if not calls:
        return "BUSINESS_OR_UNKNOWN"
    gov_hits = 0
    non_gov = 0
    repair = False
    dev_write = False
    for name, args in calls:
        text = json.dumps(args, ensure_ascii=False, sort_keys=True)
        touched = any(m in text for m in GOV_MARKERS)
        if touched:
            gov_hits += 1
            if _REPAIR_RE.search(_call_search_text(args)):
                repair = True
            if name in _DEV_TOOLS and any(
                    "scripts/kb/" in p or "scripts/rl/" in p for p in _call_paths(args)):
                dev_write = True
        else:
            non_gov += 1
    if gov_hits and non_gov:
        return "MIXED"
    if not gov_hits:
        return "BUSINESS_OR_UNKNOWN"
    if repair:
        return "GOV_FAULT_REPAIR"
    if dev_write:
        return "GOV_DEVELOPMENT"
    return "GOV_MAINTENANCE"


def scan_file(path: Path, tz: ZoneInfo, gap_minutes: float, since_utc: datetime | None):
    """Return per-file messages, intervals, usage and coverage stats."""
    msgs = []  # (ts_utc, class or USER)
    usage = []
    assistant_duration_ms = 0.0
    assistant_with_duration = 0
    failed = 0
    missing_ts = 0
    bad_ts = 0
    h = hashlib.sha256()
    with path.open("rb") as raw:
        for line in raw:
            h.update(line)
            stripped = line.lstrip()
            if not stripped.startswith(b"{"):
                continue
            try:
                rec = json.loads(line)
            except Exception:
                failed += 1
                continue
            rtype = rec.get("type")
            if rtype == "model_usage":
                dur = rec.get("duration")
                ts = _parse_ts(rec.get("timestamp", ""))
                if isinstance(dur, (int, float)) and ts is not None:
                    usage.append((ts, str(rec.get("purpose") or "unknown"), float(dur)))
                continue
            if rtype != "message":
                continue
            m = rec.get("message")
            if not isinstance(m, dict) or m.get("role") not in ("user", "assistant"):
                continue
            ts = _parse_ts(rec.get("timestamp", ""))
            if ts is None:
                if rec.get("timestamp") is None:
                    missing_ts += 1
                else:
                    bad_ts += 1
                continue
            if since_utc is not None and ts < since_utc:
                continue
            msgs.append((ts, _classify_message(m)))
            if m.get("role") == "assistant" and isinstance(m.get("duration"), (int, float)):
                assistant_duration_ms += float(m["duration"])
                assistant_with_duration += 1
    msgs.sort(key=lambda x: x[0])
    return {
        "msgs": msgs,
        "usage": usage,
        "assistant_duration_ms": assistant_duration_ms,
        "assistant_with_duration": assistant_with_duration,
        "failed": failed,
        "missing_ts": missing_ts,
        "bad_ts": bad_ts,
        "sha256": h.hexdigest(),
    }


def _intervals(msgs, gap_minutes: float):
    """Connect consecutive messages within ``gap_minutes``.

    A user message inherits the class of the following assistant message in the
    same connected span, so a user request is not mislabeled as business.
    """
    intervals = []  # (start, end, class)
    gap = timedelta(minutes=gap_minutes)
    for i in range(len(msgs) - 1):
        t0, c0 = msgs[i]
        t1, c1 = msgs[i + 1]
        if t1 - t0 > gap:
            continue
        cls = c1 if c0 == "USER" else c0
        if cls == "USER":
            cls = "BUSINESS_OR_UNKNOWN"
        intervals.append((t0, t1, cls))
    return intervals


def _union_spans(intervals, tz: ZoneInfo):
    """Split intervals into elementary spans at local-day boundaries and union.

    Sweep line over interval endpoints: O(n log n), never double counts
    overlapping sessions.  Returns list of (start, end, day_iso, classes).
    """
    if not intervals:
        return []
    pieces = []
    for s, e, cls in intervals:
        cur = s
        while cur < e:
            local = cur.astimezone(tz)
            next_mid = (local.replace(hour=0, minute=0, second=0, microsecond=0)
                        + timedelta(days=1))
            cut = min(e, next_mid.astimezone(cur.tzinfo))
            pieces.append((cur, cut, cls))
            cur = cut
    events = []
    for s, e, cls in pieces:
        events.append((s, 1, cls))
        events.append((e, -1, cls))
    events.sort(key=lambda x: (x[0], x[1]))
    out = []
    active = Counter()
    prev = None
    for t, delta, cls in events:
        if prev is not None and t > prev and active:
            classes = {c for c, n in active.items() if n > 0}
            if classes:
                out.append((prev, t, prev.astimezone(tz).date().isoformat(), classes))
        active[cls] += delta
        if active[cls] == 0:
            del active[cls]
        prev = t
    return out


def aggregate(intervals, tz: ZoneInfo):
    spans = _union_spans(intervals, tz)
    total = 0.0
    by_cat = Counter()
    by_day = defaultdict(lambda: {"active": 0.0, "cats": Counter()})
    for a, b, day, classes in spans:
        mins = (b - a).total_seconds() / 60.0
        total += mins
        cat = next(iter(classes)) if len(classes) == 1 else "MIXED"
        by_cat[cat] += mins
        by_day[day]["active"] += mins
        by_day[day]["cats"][cat] += mins
    daily = []
    for day in sorted(by_day):
        d = by_day[day]
        daily.append({
            "date": day,
            "active_minutes": round(d["active"], 3),
            "by_category": {k: round(v, 3) for k, v in sorted(d["cats"].items())},
            "assertion_le_24h": d["active"] <= 1440.0 + 1e-6,
        })
    return {
        "active_minutes": round(total, 3),
        "by_category": {k: round(by_cat.get(k, 0.0), 3) for k in CATEGORIES},
        "_raw_active": total,
        "_raw_by_category": dict(by_cat),
    }, daily


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--sessions", default=str(Path.home() / ".omp" / "agent" / "sessions"))
    ap.add_argument("--out", required=True)
    ap.add_argument("--tz", default="Asia/Shanghai")
    ap.add_argument("--since", default="2026-11-27")
    ap.add_argument("--gap", type=float, default=5.0)
    ap.add_argument("--min-messages", type=int, default=1)
    args = ap.parse_args(argv)

    tz = ZoneInfo(args.tz)
    since_utc = None
    if args.since:
        since_utc = datetime.fromisoformat(args.since).replace(tzinfo=tz).astimezone(
            ZoneInfo("UTC"))
    root = Path(args.sessions).expanduser()
    files = sorted(root.rglob("*.jsonl"))

    manifest = []
    cov = Counter()
    all_intervals = []
    all_usage = []
    per_file_msgs = []  # (msgs, count) for sensitivity re-cuts without rescanning
    for path in files:
        res = scan_file(path, tz, args.gap, since_utc)
        cov["files_scanned"] += 1
        cov["user_assistant_messages"] += len(res["msgs"])
        cov["lines_parse_failed"] += res["failed"]
        cov["missing_timestamp"] += res["missing_ts"]
        cov["invalid_timestamp"] += res["bad_ts"]
        if res["msgs"] or res["usage"]:
            manifest.append({
                "path": str(path),
                "project": path.parent.name,
                "sha256": res["sha256"],
                "user_assistant_messages": len(res["msgs"]),
            })
        cov["assistant_with_duration"] += res["assistant_with_duration"]
        cov["assistant_duration_ms"] += res["assistant_duration_ms"]
        if len(res["msgs"]) >= args.min_messages:
            all_intervals.extend(_intervals(res["msgs"], args.gap))
            per_file_msgs.append(res["msgs"])
        all_usage.extend(res["usage"])

    totals, daily = aggregate(all_intervals, tz)
    sensitivity = {}
    for cap in (3.0, 5.0, 10.0):
        intervals = []
        for msgs in per_file_msgs:
            intervals.extend(_intervals(msgs, cap))
        totals_cap, _ = aggregate(intervals, tz)
        sensitivity[str(int(cap))] = {k: v for k, v in totals_cap.items()
                                      if not k.startswith("_")}

    # A' model_usage cross-check
    purposes = defaultdict(lambda: {"count": 0, "minutes": 0.0})
    included = 0.0
    for ts, purpose, ms in all_usage:
        purposes[purpose]["count"] += 1
        purposes[purpose]["minutes"] += ms / 60000.0
        if purpose not in BG_PURPOSES:
            included += ms / 60000.0

    result = {
        "kind": "Governance-attributed Session Activity Proxy",
        "label": "BOUNDED_PROXY_ESTIMATE",
        "method_version": "p3-v1",
        "params": {
            "sessions": str(root),
            "tz": args.tz,
            "since": args.since,
            "gap_minutes": args.gap,
            "gov_markers": list(GOV_MARKERS),
            "background_purposes": sorted(BG_PURPOSES),
        },
        "coverage": {
            "files_scanned": cov["files_scanned"],
            "files_reported": len(manifest),
            "user_assistant_messages": cov["user_assistant_messages"],
            "lines_parse_failed": cov["lines_parse_failed"],
            "missing_timestamp": cov["missing_timestamp"],
            "invalid_timestamp": cov["invalid_timestamp"],
        },
        "totals": totals,
        "daily": daily,
        "sensitivity": sensitivity,
        "governance_attributed": {
            "pure_lower_minutes": round(
                totals["by_category"]["GOV_DEVELOPMENT"]
                + totals["by_category"]["GOV_MAINTENANCE"]
                + totals["by_category"]["GOV_FAULT_REPAIR"], 3),
            "mixed_minutes": totals["by_category"]["MIXED"],
            "upper_minutes": round(
                totals["by_category"]["GOV_DEVELOPMENT"]
                + totals["by_category"]["GOV_MAINTENANCE"]
                + totals["by_category"]["GOV_FAULT_REPAIR"]
                + totals["by_category"]["MIXED"], 3),
        },
        "assistant_model_duration_diagnostic": {
            "note": "sum of message.duration across assistant messages (per-call wall ms, NOT unioned; overlapping sessions double count); model_usage records in this corpus cover only utility/background calls",
            "calls": cov["assistant_with_duration"],
            "sum_minutes": round(cov["assistant_duration_ms"] / 60000.0, 3),
        },
        "model_usage_crosscheck": {
            "note": "model_usage records in this corpus are utility/background calls (title/memory/compaction/completion); non-background purposes are not a full activity bound",
            "included_minutes": round(included, 3),
            "background_purposes": sorted(BG_PURPOSES),
            "purposes": {k: {"count": v["count"], "minutes": round(v["minutes"], 3)}
                         for k, v in sorted(purposes.items(), key=lambda x: -x[1]["minutes"])},
        },
        "files": manifest,
    }

    # necessary-condition assertions
    violations = []
    for d in daily:
        if not d["assertion_le_24h"]:
            violations.append(f"day {d['date']} active {d['active_minutes']} > 1440")
    catsum = sum(totals["_raw_by_category"].values())
    if catsum > totals["_raw_active"] + 1e-6:
        violations.append(f"category sum {catsum} > total {totals['_raw_active']}")
    result["assertions"] = {
        "single_day_le_24h": all(d["assertion_le_24h"] for d in daily),
        "category_sum_le_total": catsum <= totals["_raw_active"] + 1e-6,
        "violations": violations,
    }

    totals_out = {k: v for k, v in totals.items() if not k.startswith("_")}
    result["totals"] = totals_out
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(result, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(json.dumps({
        "out": str(out),
        "active_minutes": totals["active_minutes"],
        "by_category": totals["by_category"],
        "coverage": result["coverage"],
        "violations": violations,
    }, ensure_ascii=False))
    return 1 if violations else 0


if __name__ == "__main__":
    sys.exit(main())
