#!/usr/bin/env python3
"""Repo-wide integrity sweep: cross-document fact drift + dispatch timestamp provenance.

Why this exists (2026-12-12, after three reviewer-caught defects the gates missed):
  1. kb/PLAN.md named the voided confirmation band 2000-2383 (1096-seed union) while
     K73 section 4b.1 had moved it to 2002-2385 (1119). PLAN is what the next run reads.
  2. All four GPT dispatch records carried fabricated sent_at values (local wall-clock
     mislabeled Z, two of them after their own captured replies).
  3. The closeout selfcheck only gates the E09 campaign; these surfaces are repo-wide.

Framework search before building (2026-12-12):
  - SHACL (W3C REC-shacl-20170720): graph-internal shape validation. Already covered
    for JSONL by validate.py (types/required fields/closure gates); SHACL cannot see
    cross-document numbers or filesystem timestamps. Not adopted as a library.
  - Registered Reports / preregistration (COS; Lakens): the decision-layer pattern
    (stage-1 frozen protocol, confirmatory vs exploratory separation). Already the
    house method via frozen protocols and GPT R4 gates AT01-AT12; not a code tool.
  - context-drift (formerly ssot-check, github.com/conorbronsdon/context-drift):
    single-source-of-truth drift auditor -- one canonical locator + copy locators,
    one-capture-group regexes, exact typed comparison, file:line reporting, guards
    for superseded values. This is the pattern adopted here, re-implemented minimally
    because the upstream tool is in maintenance mode, its `fix` rewrites copies
    (this repo never silently rewrites), and dispatch timestamps need mtime
    comparisons it does not do. Facts are declared in-code below (manifest-as-code)
    in the same canonical/copy shape.
  - Agent evidence-tracing literature (arXiv:2606.04990 survey; arXiv:2610.00327):
    claim-support attribution -- a claim must bind to the evidence it cites. House
    form: CLM/CEX records with sha256-pinned source_refs; this sweep is the detector
    for the copies that pattern cannot reach (prose documents, dispatch metadata).

Exit 0 = in sync, 1 = drift found. Usage: python3 scripts/kb/sweep.py [--root DIR]
"""
import json
import re
import sys
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

# SSOT facts: canonical locator + copy locators, one capture group each (context-drift shape).
FACTS = [
    {
        "name": "dg14-confirmation-band",
        "canonical": ("kb/K73-sprint-dg14-black-box-search-and-arm-settlement-2026-12-12.md",
                      r"现在用 \*\*(\d{4}–\d{4})\*\*"),
        "copies": [("kb/PLAN.md", r"确认带改为未触碰的 (\d{4}–\d{4})\*\*")],
    },
    {
        "name": "dg14-used-seed-union-count",
        "canonical": ("kb/K73-sprint-dg14-black-box-search-and-arm-settlement-2026-12-12.md",
                      r"共 \*\*(\d+)\*\* 个种子"),
        "copies": [("kb/PLAN.md", r"已用种子并集[^）]*= (\d+) 颗")],
    },
]

failures = []


def find_one(text, pattern, where):
    ms = list(re.finditer(pattern, text))
    if len(ms) != 1:
        failures.append(f"{where}: locator matched {len(ms)} times (expected exactly 1): {pattern}")
        return None
    return ms[0].group(1)


def check_facts(root):
    for fact in FACTS:
        cfile, cpat = fact["canonical"]
        cpath = root / cfile
        if not cpath.exists():
            failures.append(f"{fact['name']}: canonical file missing {cfile}")
            continue
        cval = find_one(cpath.read_text(encoding="utf-8"), cpat, f"{cfile} (canonical)")
        if cval is None:
            continue
        for f, pat in fact["copies"]:
            p = root / f
            if not p.exists():
                failures.append(f"{fact['name']}: copy file missing {f}")
                continue
            v = find_one(p.read_text(encoding="utf-8"), pat, f"{f} (copy)")
            if v is not None and v != cval:
                failures.append(f"{fact['name']}: DRIFTED {f} says {v!r}, canonical ({cfile}) says {cval!r}")


def parse_ts(s):
    return datetime.fromisoformat(s.replace("Z", "+00:00"))


def check_dispatches(root):
    for dpath in sorted((root / "kb/external").glob("gpt-dg14-review-r*.dispatch.json")):
        rec = json.loads(dpath.read_text(encoding="utf-8"))
        name = dpath.name
        sent = rec.get("sent_at", "")
        try:
            sent_dt = parse_ts(sent)
        except ValueError:
            failures.append(f"{name}: sent_at unparseable: {sent!r}")
            continue
        if sent_dt.tzinfo is None:
            failures.append(f"{name}: sent_at carries no offset: {sent!r}")
        # Tiered re-derivation: the source claim is recomputed, not trusted. A merely
        # earlier fabricated timestamp (the original r1 defect) must fail here.
        src = str(rec.get("sent_at_source", ""))
        cid = str(rec.get("conversation_id", ""))
        prefix_epoch = None
        try:
            prefix_epoch = int(cid[:8], 16)
        except ValueError:
            pass
        if "prefix" in src and prefix_epoch is not None:
            if abs(sent_dt.timestamp() - prefix_epoch) > 300:
                failures.append(f"{name}: sent_at {sent} disagrees with the conversation-id prefix epoch it cites (>300s) -- fabricated-but-earlier timestamps must fail too")
        elif "create_time" in src:
            m = re.search(r"epoch (\d+(?:\.\d+)?)", src)
            if not m:
                failures.append(f"{name}: sent_at_source cites create_time but carries no epoch value to re-derive from")
            elif abs(sent_dt.timestamp() - float(m.group(1))) > 2:
                failures.append(f"{name}: sent_at {sent} disagrees with the create_time epoch it cites (>2s)")
        elif "mtime" in src:
            if prefix_epoch is not None and prefix_epoch - sent_dt.timestamp() > 0:
                failures.append(f"{name}: sent_at {sent} precedes its own conversation creation (prefix epoch {prefix_epoch})")
        else:
            failures.append(f"{name}: sent_at_source names no re-derivable machine source (prefix epoch / create_time epoch / mtime)")
        raw_rel = rec.get("verdict_path", "")
        raw = root / raw_rel
        if raw_rel and raw.exists():
            raw_dt = datetime.fromtimestamp(raw.stat().st_mtime).astimezone()
            if sent_dt.tzinfo is not None and sent_dt > raw_dt:
                failures.append(f"{name}: sent_at {sent} is after the captured reply {raw_rel} (mtime {raw_dt.isoformat()})")


def check_ledger_timestamps(root):
    bad = 0
    for f in sorted((root / "kb/data").glob("*.jsonl")):
        for i, line in enumerate(f.read_text(encoding="utf-8").splitlines(), 1):
            if not line.strip():
                continue
            rec = json.loads(line)
            ts = rec.get("recorded_at")
            if ts is None:
                continue
            try:
                parse_ts(ts)
            except ValueError:
                failures.append(f"{f.name}:{i} {rec.get('id')}: recorded_at unparseable: {ts!r}")
                bad += 1
    return bad


def main():
    root = ROOT
    if "--root" in sys.argv:
        root = Path(sys.argv[sys.argv.index("--root") + 1]).resolve()
    check_facts(root)
    check_dispatches(root)
    check_ledger_timestamps(root)
    if failures:
        print("SWEEP FAIL")
        for f in failures:
            print("  FAIL", f)
        print(f"{len(failures)} problem(s)")
        return 1
    print("SWEEP PASS: facts in sync, dispatch timestamps machine-sourced and precedes captures, ledger timestamps parseable")
    return 0


if __name__ == "__main__":
    sys.exit(main())
