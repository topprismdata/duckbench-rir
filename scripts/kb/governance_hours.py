#!/usr/bin/env python3.12
"""F5 P3 governance-attributed session activity proxy (BOUNDED_PROXY_ESTIMATE).

Reads omp session JSONL transcripts (``sessions/**/*.jsonl``, including nested
subagent session files) and computes a bounded proxy of observable *agent
session activity* attributed to governance work.  It is NOT human labor time
and NOT a precise cost estimate.  Metric name: Governance-attributed Session
Activity Proxy.

Method (frozen by experiments/f5-cost-accounting-2026-12-18/p3/PREREG.md):

A. activity proxy
   * only ``type=="message"`` records with ``role`` in {user, assistant} count;
     the timestamp is the record's **top-level** ``timestamp``; records without
     a parseable timestamp are excluded and disclosed in ``coverage``;
   * consecutive messages of one session are connected when the gap is <= 5 min
     (frozen; 3 and 10 min reported as sensitivity); every connected pair
     [t_i, t_{i+1}] is one attributed interval labelled by message i (a user
     message inherits the class of the assistant message that answers it);
   * intervals are unioned with a sweep line, split at local-day boundaries in
     the chosen timezone, so overlapping sessions are never double counted;
   * an atomic span covered by several distinct classes is MIXED (governance
     plus business); overlapping governance sub-types are assigned by priority
     repair > development > maintenance; categories therefore partition the
     unioned time exactly (sum == total, each day <= 24 h).

B. attribution -- by what a toolCall *targets*, never by what it writes
   * target fields per tool: read/write/lsp -> ``path``; edit -> ``path``, the
     ``[path#TAG]`` / ``@@:open`` / ``*** Update File:`` header of ``input``,
     or the ``file`` of a JSON ``edit`` argument; a continuation edit without a
     header inherits the file of the previous edit in the session;
     grep/glob -> ``path``/``paths``; bash -> ``command``; eval -> ``code``;
   * content payloads (``content``, ``old_string``, ``new_string``, ``text``,
     ``memory``, ``context``, ``html``) never take part: a /tmp report quoting
     a ``kb/K87`` link is not governance work;
   * session bookkeeping tools with no touched path (todo, context_notes, ask,
     wait, learn, retain, ...) are neutral: they are neither governance nor
     business, so "edit scripts/kb + todo" is one governance action;
   * governance markers: ``scripts/kb/``, ``scripts/rl/``, ``sop-package/``,
     ``papers/methodology*``, ``kb/data/``, ``kb/K*``, ``AGENT_INSTRUCTIONS.md``;
   * classes: a turn with both governance and business targets -> MIXED; only
     business targets -> BUSINESS; no target-bearing call -> UNKNOWN;
     governance turn whose intent (``i``/``intent``) matches a repair word
     (word-boundary for English) -> GOV_FAULT_REPAIR; write/edit of a
     governance code or rule surface, or a bash redirect/tee/sed -i onto one
     -> GOV_DEVELOPMENT; any other governance touch -> GOV_MAINTENANCE.

C. cross-checks (none of them is a lower bound of A and none is asserted
   relative to A)
   * ``model_busy_union``: union of [timestamp - message.duration, timestamp]
     over assistant messages -- model wall-clock with no gap cap; concurrent
     calls are unioned, not summed; a long call before a session's first
     counted message is invisible to A but visible here;
   * ``model_usage`` breakdown by ``purpose`` with background purposes named:
     main-turn coverage of ``model_usage`` varies with the omp runtime version
     (older runtimes record the main turn only in ``message.duration``);
   * ``session_attributed_minutes``: per-class interval minutes before the
     union (concurrent sessions double counted) -- the upper side of the band
     each class can occupy.

Exit 1 if any local day exceeds 24 h or the category sum exceeds the total
(both are necessary conditions, not a proof of correctness).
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
#: governance code and rule surfaces: writing one is development.  Writing a
#: knowledge record (kb/K*, kb/data/*) is maintenance.
DEV_MARKERS = (
    "scripts/kb/",
    "scripts/rl/",
    "sop-package/",
    "papers/methodology",
    "AGENT_INSTRUCTIONS.md",
)
CATEGORIES = (
    "GOV_DEVELOPMENT",
    "GOV_MAINTENANCE",
    "GOV_FAULT_REPAIR",
    "MIXED",
    "BUSINESS",
    "UNKNOWN",
)
GOV_PRIORITY = ("GOV_FAULT_REPAIR", "GOV_DEVELOPMENT", "GOV_MAINTENANCE")
#: tools whose arguments name no touched path: session bookkeeping.  Neutral
#: for attribution (neither governance nor business).
NEUTRAL_TOOLS = frozenset({
    "todo", "context_notes", "ask", "wait", "learn", "retain", "recall", "reflect",
    "memory_edit", "manage_skill", "web_search", "task", "new_context", "checkpoint",
    "rewind", "debug", "tool",
})
#: argument keys that name what the call touches (content payloads excluded).
PATH_TOOLS = ("read", "write", "lsp")
SEARCH_TOOLS = ("grep", "glob", "ast_grep")
DEV_TOOLS = ("write", "edit", "ast_edit")
BG_PURPOSES = frozenset({
    "title", "title-fork", "memory", "job-widget", "job-caption",
    "composer-prediction", "recap", "image-question", "skill-description",
    "web-search", "auto-graph", "auto-thinking", "compaction:handoff",
    "compaction:soft", "compaction:remote", "compaction:advisor",
    "discarded-turn", "find", "task-completion-probe",
})
#: repair words, matched against the toolCall intent only.  English words use
#: word boundaries so "prefix" and "fixture" never fire.
_REPAIR_RE = re.compile(
    r"(修复|故障|报错|勘误|回归|排障|"
    r"\b(fix|fixes|fixed|fixing|bug|bugs|debug|debugging|broken|repair|repairs|"
    r"repaired|regression|regressions)\b)", re.IGNORECASE)
#: a bash write whose target is a governance code surface: redirect, tee or
#: in-place sed onto the path (cannot cross a newline or a command separator).
_BASH_WRITE_RE = re.compile(
    r"(?:>{1,2}|(?<![\w-])tee\s|sed\s+-i\S*\s+)[^\n|;&>]*?"
    r"(scripts/kb/|scripts/rl/|sop-package/|papers/methodology|AGENT_INSTRUCTIONS\.md)")
_TAG_RE = re.compile(r"#[0-9A-Fa-f]{3,8}\]?$")


def _parse_ts(value) -> datetime | None:
    if not isinstance(value, str) or not value:
        return None
    try:
        return datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        return None


def _tool_calls(message: dict) -> list[tuple[str, object]]:
    out = []
    content = message.get("content")
    if not isinstance(content, list):
        return out
    for item in content:
        if isinstance(item, dict) and item.get("type") == "toolCall":
            out.append((str(item.get("name", "")), item.get("arguments")))
    return out


def _text(args, key) -> str:
    if isinstance(args, dict):
        value = args.get(key)
        if isinstance(value, str):
            return value
        if isinstance(value, (list, tuple)):
            return " ".join(str(v) for v in value)
    if isinstance(args, str) and key == "command":
        return args
    return ""


def _intent(args) -> str:
    return f"{_text(args, 'i')} {_text(args, 'intent')}".strip()


def _strip_tag(value: str) -> str:
    value = value.strip().strip("[").strip("]")
    return _TAG_RE.sub("", value).strip()


def _edit_path(args, last_path: str | None) -> str | None:
    """the file an edit touches, from whichever shape the argument takes."""
    if isinstance(args, str):
        return _strip_tag(args.split("\n", 1)[0]) if args.lstrip().startswith(("[", "@@:open")) else last_path
    if not isinstance(args, dict):
        return None
    direct = args.get("path")
    if isinstance(direct, str) and direct.strip():
        return _strip_tag(direct) if direct.strip().startswith("[") else direct.strip()
    body = args.get("input")
    if isinstance(body, str) and body.strip():
        head = body.strip().split("\n", 1)[0].strip()
        if head.startswith(("[/", "[~", "[.")):
            return _strip_tag(head)
        if head.startswith("@@:open "):
            return head[len("@@:open "):].strip()
        m = re.match(r"\*{3}\s*(?:Update|Add|Delete)\s+File:\s*(.+)$", head)
        if m:
            return m.group(1).strip()
        return last_path  # continuation edit: no header of its own
    nested = args.get("edit")
    if isinstance(nested, str):
        try:
            obj = json.loads(nested)
        except Exception:
            return None
        if isinstance(obj, dict) and isinstance(obj.get("file"), str):
            return obj["file"].strip()
    return last_path


def _target(name: str, args, last_edit: list) -> tuple[str | None, str | None]:
    """(target text, resolved path).  ``(None, None)`` = neutral call."""
    if name in PATH_TOOLS:
        path = _text(args, "path").strip()
        return (path or None), (path or None)
    if name in ("edit", "ast_edit"):
        path = _edit_path(args, last_edit[0])
        if path is not None:
            last_edit[0] = path
        return (path, path)
    if name in SEARCH_TOOLS:
        text = " ".join(filter(None, (_text(args, "path"), _text(args, "paths"))))
        return (text or None), None
    if name == "bash":
        command = _text(args, "command").strip()
        return (command or None), None
    if name == "eval":
        code = _text(args, "code").strip()
        return (code or None), None
    return None, None


def _classify_message(message: dict, last_edit: list) -> str:
    role = message.get("role")
    if role != "assistant":
        return "USER"
    calls = _tool_calls(message)
    if not calls:
        return "UNKNOWN"
    gov = business = 0
    repair = dev = False
    for name, args in calls:
        target, path = _target(name, args, last_edit)
        if target is None:
            continue  # bookkeeping or an edit with no known file: no evidence
        if any(m in target for m in GOV_MARKERS):
            gov += 1
            if _REPAIR_RE.search(_intent(args)):
                repair = True
            if name in DEV_TOOLS and path is not None and any(m in path for m in DEV_MARKERS):
                dev = True
            elif name == "bash" and _BASH_WRITE_RE.search(target):
                dev = True
        else:
            business += 1
    if gov and business:
        return "MIXED"
    if not gov:
        return "BUSINESS" if business else "UNKNOWN"
    if repair:
        return "GOV_FAULT_REPAIR"
    if dev:
        return "GOV_DEVELOPMENT"
    return "GOV_MAINTENANCE"


def scan_file(path: Path, since_utc: datetime | None) -> dict:
    """stream one session file: attributed messages, model-busy spans, usage."""
    msgs, busy, usage = [], [], []
    failed = missing_ts = bad_ts = with_duration = 0
    last_edit = [None]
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
                ts = _parse_ts(rec.get("timestamp"))
                if isinstance(dur, (int, float)) and not isinstance(dur, bool) and ts is not None:
                    usage.append((ts, str(rec.get("purpose") or "unknown"), float(dur)))
                continue
            if rtype != "message":
                continue
            message = rec.get("message")
            if not isinstance(message, dict) or message.get("role") not in ("user", "assistant"):
                continue
            ts = _parse_ts(rec.get("timestamp"))
            if ts is None:
                if rec.get("timestamp") is None:
                    missing_ts += 1
                else:
                    bad_ts += 1
                continue
            if message.get("role") == "assistant":
                dur = message.get("duration")
                if isinstance(dur, (int, float)) and not isinstance(dur, bool) and dur >= 0:
                    busy.append((ts - timedelta(milliseconds=float(dur)), ts))
                    with_duration += 1
            if since_utc is not None and ts < since_utc:
                continue
            msgs.append((ts, _classify_message(message, last_edit)))
    msgs.sort(key=lambda x: x[0])
    busy.sort()
    return {"msgs": msgs, "busy": busy, "usage": usage, "failed": failed,
            "missing_ts": missing_ts, "bad_ts": bad_ts, "with_duration": with_duration,
            "sha256": h.hexdigest()}


def _intervals(msgs, gap_minutes: float) -> list[tuple[datetime, datetime, str]]:
    """connect consecutive messages within ``gap_minutes``; label by message i."""
    gap = timedelta(minutes=gap_minutes)
    out = []
    for i in range(len(msgs) - 1):
        t0, c0 = msgs[i]
        t1, c1 = msgs[i + 1]
        if t1 - t0 > gap or t1 <= t0:
            continue
        cls = c1 if c0 == "USER" else c0
        out.append((t0, t1, "UNKNOWN" if cls == "USER" else cls))
    return out


def _split_days(intervals, tz: ZoneInfo):
    """cut every interval at local midnight; returns (start, end, label)."""
    out = []
    for s, e, label in intervals:
        cur = s
        while cur < e:
            local = cur.astimezone(tz)
            next_mid = local.replace(hour=0, minute=0, second=0, microsecond=0) + timedelta(days=1)
            cut = min(e, next_mid.astimezone(cur.tzinfo))
            out.append((cur, cut, label))
            cur = cut
    return out


def _union_spans(intervals, tz: ZoneInfo):
    """sweep line over interval endpoints: O(n log n), no double counting.

    Returns elementary spans (start, end, day, classes) covered by >= 1
    interval.  A span is cut at every endpoint, so a class is never absorbed
    by a long merged block.
    """
    pieces = _split_days(intervals, tz)
    if not pieces:
        return []
    events = []
    for s, e, label in pieces:
        events.append((s, 1, label))
        events.append((e, -1, label))
    # at equal times an end (-1) sorts before a start (+1); the span ending at
    # t is emitted before either is applied, so it keeps its class
    events.sort(key=lambda x: (x[0], x[1]))
    active = Counter()
    out = []
    prev = None
    for t, delta, label in events:
        if prev is not None and t > prev and active:
            classes = {c for c, n in active.items() if n > 0}
            if classes:
                out.append((prev, t, prev.astimezone(tz).date().isoformat(), classes))
        active[label] += delta
        if active[label] <= 0:
            del active[label]
        prev = t
    return out


def _span_class(classes: set) -> str:
    """the class of an atomic span from the set of classes covering it.

    UNKNOWN carries no path evidence, so it never outvotes a class that has
    some: governance over an unknown-only concurrent session stays governance.
    MIXED means governance and *business* evidence share the wall clock (or one
    turn targeted both).  Overlapping governance sub-types take the priority
    repair > development > maintenance.
    """
    if len(classes) == 1:
        return next(iter(classes))
    gov = {c for c in classes if c.startswith("GOV_")}
    if "MIXED" in classes:
        return "MIXED"
    if gov:
        if "BUSINESS" in classes:
            return "MIXED"
        return next(c for c in GOV_PRIORITY if c in gov)
    return "BUSINESS" if "BUSINESS" in classes else "UNKNOWN"


def aggregate(intervals, tz: ZoneInfo):
    total = 0.0
    by_cat = Counter()
    by_day = defaultdict(lambda: {"active": 0.0, "cats": Counter()})
    for a, b, _day, classes in _union_spans(intervals, tz):
        mins = (b - a).total_seconds() / 60.0
        cat = _span_class(classes)
        total += mins
        by_cat[cat] += mins
        by_day[a.astimezone(tz).date().isoformat()]["active"] += mins
        by_day[a.astimezone(tz).date().isoformat()]["cats"][cat] += mins
    daily = [{"date": day,
              "active_minutes": round(d["active"], 3),
              "by_category": {k: round(v, 3) for k, v in sorted(d["cats"].items())},
              "assertion_le_24h": d["active"] <= 1440.0 + 1e-6}
             for day, d in sorted(by_day.items())]
    return {"active_minutes": round(total, 3),
            "by_category": {k: round(by_cat.get(k, 0.0), 3) for k in CATEGORIES},
            "_raw_active": total, "_raw_by_category": dict(by_cat)}, daily


def _union_minutes(spans, tz: ZoneInfo):
    """union minutes of unlabelled (start, end) spans, split by local day."""
    total = 0.0
    by_day = Counter()
    for a, b, day, _classes in _union_spans([(s, e, "X") for s, e in spans], tz):
        mins = (b - a).total_seconds() / 60.0
        total += mins
        by_day[day] += mins
    return total, by_day


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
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
        since_utc = datetime.fromisoformat(args.since).replace(tzinfo=tz).astimezone(ZoneInfo("UTC"))
    root = Path(args.sessions).expanduser()
    files = sorted(root.rglob("*.jsonl"))

    manifest = []
    cov = Counter()
    per_file = []       # messages per file, kept for the 3/10 min re-cuts
    all_intervals = []
    all_busy = []
    all_usage = []
    attributed = Counter()
    for path in files:
        res = scan_file(path, since_utc)
        cov["files_scanned"] += 1
        cov["user_assistant_messages"] += len(res["msgs"])
        cov["lines_parse_failed"] += res["failed"]
        cov["missing_timestamp"] += res["missing_ts"]
        cov["invalid_timestamp"] += res["bad_ts"]
        if res["msgs"] or res["usage"] or res["busy"]:
            manifest.append({"path": str(path), "project": path.parent.name,
                             "sha256": res["sha256"],
                             "user_assistant_messages": len(res["msgs"])})
        if len(res["msgs"]) < args.min_messages:
            continue
        per_file.append(res["msgs"])
        all_busy.extend(res["busy"])
        all_usage.extend(res["usage"])
        for a, b, cls in _intervals(res["msgs"], args.gap):
            all_intervals.append((a, b, cls))
            attributed[cls] += (b - a).total_seconds() / 60.0

    totals, daily = aggregate(all_intervals, tz)
    busy_total, busy_by_day = _union_minutes(all_busy, tz)
    for d in daily:
        d["model_busy_minutes"] = round(busy_by_day.get(d["date"], 0.0), 3)

    sensitivity = {}
    for cap in (3.0, 5.0, 10.0):
        intervals = [iv for msgs in per_file for iv in _intervals(msgs, cap)]
        t_cap, _ = aggregate(intervals, tz)
        sensitivity[str(int(cap))] = {k: v for k, v in t_cap.items() if not k.startswith("_")}

    purposes = defaultdict(lambda: {"count": 0, "minutes": 0.0})
    included = 0.0
    for _ts, purpose, ms in all_usage:
        purposes[purpose]["count"] += 1
        purposes[purpose]["minutes"] += ms / 60000.0
        if purpose not in BG_PURPOSES:
            included += ms / 60000.0

    cats = totals["by_category"]
    pure = round(cats["GOV_DEVELOPMENT"] + cats["GOV_MAINTENANCE"] + cats["GOV_FAULT_REPAIR"], 3)
    violations = [f"day {d['date']} active {d['active_minutes']} > 1440"
                  for d in daily if not d["assertion_le_24h"]]
    raw_sum = sum(totals["_raw_by_category"].values())
    if raw_sum > totals["_raw_active"] + 1e-6:
        violations.append(f"category sum {raw_sum} > total {totals['_raw_active']}")

    result = {
        "kind": "Governance-attributed Session Activity Proxy",
        "label": "BOUNDED_PROXY_ESTIMATE",
        "method_version": "p3-v2",
        "params": {
            "sessions": str(root), "tz": args.tz, "since": args.since, "gap_minutes": args.gap,
            "gov_markers": list(GOV_MARKERS), "dev_markers": list(DEV_MARKERS),
            "neutral_tools": sorted(NEUTRAL_TOOLS), "background_purposes": sorted(BG_PURPOSES),
        },
        "coverage": {
            "files_scanned": cov["files_scanned"], "files_reported": len(manifest),
            "user_assistant_messages": cov["user_assistant_messages"],
            "lines_parse_failed": cov["lines_parse_failed"],
            "missing_timestamp": cov["missing_timestamp"],
            "invalid_timestamp": cov["invalid_timestamp"],
            "assistant_messages_with_duration": sum(1 for _ in all_busy),
        },
        "totals": {k: v for k, v in totals.items() if not k.startswith("_")},
        "daily": daily,
        "sensitivity": sensitivity,
        "governance_attributed": {
            "pure_lower_minutes": pure,
            "mixed_minutes": cats["MIXED"],
            "upper_minutes": round(pure + cats["MIXED"], 3),
        },
        "session_attributed_minutes": {k: round(attributed.get(k, 0.0), 3) for k in CATEGORIES},
        "session_attributed_note": (
            "per-class interval minutes BEFORE the union: concurrent sessions are "
            "counted once each, so these sum above the unioned total and bound each "
            "class from above; the unioned by_category bounds it from below"),
        "model_busy_union_minutes": round(busy_total, 3),
        "model_busy_note": (
            "union of [timestamp - message.duration, timestamp] over assistant "
            "messages: model wall-clock with no gap cap; not a lower bound of, and "
            "not asserted against, the gap-capped activity proxy"),
        "model_usage_crosscheck": {
            "note": ("model_usage breakdown by purpose; main-turn coverage varies "
                     "with the omp runtime version (older runtimes record the main "
                     "turn only in message.duration); not a lower bound of A"),
            "included_minutes": round(included, 3),
            "background_purposes": sorted(BG_PURPOSES),
            "purposes": {k: {"count": v["count"], "minutes": round(v["minutes"], 3)}
                         for k, v in sorted(purposes.items(), key=lambda x: -x[1]["minutes"])},
        },
        "assertions": {
            "single_day_le_24h": not any(d["date"] in v for d in daily for v in violations if v.startswith("day")),
            "category_sum_le_total": raw_sum <= totals["_raw_active"] + 1e-6,
            "violations": violations,
        },
        "files": manifest,
    }
    result["assertions"]["single_day_le_24h"] = all(d["assertion_le_24h"] for d in daily)

    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(result, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(json.dumps({"out": str(out), "active_minutes": totals["active_minutes"],
                      "by_category": cats, "governance": result["governance_attributed"],
                      "model_busy_union_minutes": result["model_busy_union_minutes"],
                      "coverage": result["coverage"], "violations": violations},
                     ensure_ascii=False))
    return 1 if violations else 0


if __name__ == "__main__":
    sys.exit(main())
