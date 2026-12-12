#!/usr/bin/env python3
"""Tests for the scoped brief retrieval (scripts/kb/brief.py).

Covers the two hard requirements of the design:

* unlinked exclusions are still recalled  (EXC:sprint:eval-noise, EXC:saucer:reward-weights
  have no edges at all) and the wheel brief must hold G2 / H / F, the superseded E0
  record and the GPT round debt
* a broken fact layer is an ERROR, not an empty answer; only a genuine "nothing
  matches" is EMPTY

Run:  python3.12 scripts/kb/test_brief.py
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts" / "kb"))

import brief as B  # noqa: E402

CUTOFF = "2026-12-31T00:00:00+08:00"
FAILURES = []


def check(name, condition, detail=""):
    ok = bool(condition)
    print(f"{'PASS' if ok else 'FAIL'} {name}" + (f": {detail}" if not ok and detail else ""))
    if not ok:
        FAILURES.append(name)
    return ok


def copy_kb(tmp: Path) -> Path:
    shutil.copytree(ROOT / "kb", tmp / "kb")
    return tmp


def brief_for(root: Path, task: str, cutoff: str = CUTOFF, candidate=None):
    snap = B.snapshot(root)
    return B.brief(snap, task, cutoff, candidate), snap


def ids_of(payload):
    return [i["id"] for i in payload.get("items", [])]


def item_by_id(payload, eid):
    for i in payload.get("items", []):
        if i["id"] == eid:
            return i
    return None


# --------------------------------------------------------------- unlinked exclusions
def test_unlinked_exclusions():
    snap = B.snapshot(ROOT)
    check("snapshot reads the real fact layer", snap["query_status"] == "OK",
          str(snap.get("error")))
    check("snapshot is a consistent double read", snap.get("snapshot_id") is not None)
    check("the manifest carries the extra inputs as bytes",
          "sop-package/manifest.yaml" in snap.get("files", {})
          and isinstance(snap["files"]["sop-package/manifest.yaml"], bytes),
          str(list(snap.get("files", {}))[:6]))
    check("the R7 verification table is part of the manifest",
          "kb/r7/verification-events.jsonl" in snap.get("files", {}))
    expected_missing = [p for p in B.EXTRA_INPUT_GLOBS if not list(ROOT.glob(p))]
    check("every absent manifest input pattern is recorded, not omitted",
          sorted(snap.get("missing_inputs", [])) == sorted(expected_missing),
          f"{snap.get('missing_inputs')} vs {expected_missing}")
    with tempfile.TemporaryDirectory() as tmp:
        root = copy_kb(Path(tmp))          # no sop-package, no decision policy
        payload, _ = brief_for(root, "sprint")
        check("a missing normative input blocks the brief",
              "manifest_incomplete" in payload.get("blockers", []),
              str(payload.get("blockers")))
        check("a missing normative input surfaces as a caveat",
              any(c.startswith("manifest_inputs_missing")
                  for c in payload.get("required_caveats", [])),
              str(payload.get("required_caveats")))

    sprint, _ = brief_for(ROOT, "sprint")
    check("the brief reports scope_match as MATCH for a resolved task",
          sprint["scope_match"] == "MATCH", sprint.get("scope_match"))
    check("the items carry the raw entity data for the downstream judge",
          all("data" in i and "id" in i and "type" in i for i in sprint.get("items", [])))
    exc = item_by_id(sprint, "EXC:sprint:eval-noise")
    check("sprint brief recalls the edgeless exclusion EXC:sprint:eval-noise", exc is not None)
    if exc:
        check("EXC:sprint:eval-noise resolves its reason_ref",
              exc["reason_ref"] == "OBS:sprint:eval-deterministic", str(exc.get("reason_ref")))
        check("EXC:sprint:eval-noise exposes its reopen condition",
              bool(exc.get("reopen_condition")), str(exc.get("reopen_condition")))
        check("EXC:sprint:eval-noise is listed as adverse", exc["section"] == "adverse",
              exc.get("section"))

    saucer, _ = brief_for(ROOT, "saucer")
    exc2 = item_by_id(saucer, "EXC:saucer:reward-weights")
    check("saucer brief recalls the edgeless exclusion EXC:saucer:reward-weights",
          exc2 is not None)
    if exc2:
        check("EXC:saucer:reward-weights resolves its reason_ref",
              exc2["reason_ref"] == "CLM:K17:01", str(exc2.get("reason_ref")))
        check("EXC:saucer:reward-weights exposes its reopen condition",
              bool(exc2.get("reopen_condition")))
        check("cross-task reason reference is flagged, not silently accepted",
              any(c.get("kind") == "cross_task_reason_ref" for c in saucer.get("conflicts", [])),
              json.dumps(saucer.get("conflicts", []), ensure_ascii=False))

    wheel, _ = brief_for(ROOT, "wheel")
    wid = ids_of(wheel)
    for eid, label in (("CLM:wheel:r37:g2-pass", "G2 pass"),
                       ("CLM:wheel:r37:g3-h-direction-pass", "H direction pass"),
                       ("CLM:wheel:r37:g3-f-direction-fail", "F direction fail"),
                       ("DEC:wheel:r37:e0-rebuild-required", "superseded E0"),
                       ("DEC:wheel:r37:gpt-round-debt", "GPT round debt")):
        check(f"wheel brief carries {label} ({eid})", eid in wid)
    sup = item_by_id(wheel, "DEC:wheel:r37:e0-rebuild-required")
    check("the superseded E0 record is marked as superseded, not as current evidence",
          sup is not None and sup["kind"] == "superseded_record",
          str(sup.get("kind")) if sup else "missing")
    debt = item_by_id(wheel, "DEC:wheel:r37:gpt-round-debt")
    check("the GPT round debt is visible with its unlock condition source",
          debt is not None and bool(debt.get("source_refs")))
    f_item = item_by_id(wheel, "CLM:wheel:r37:g3-f-direction-fail")
    check("the F failure sits in the adverse section, not among the positive records",
          f_item is not None and f_item["section"] == "adverse", str(f_item.get("section")))
    check("the negative-result classification states its basis",
          f_item is not None and bool(f_item.get("negative_basis")),
          str(f_item.get("negative_basis")) if f_item else "missing")
    sections = [i["section"] for i in wheel.get("items", [])]
    check("adverse records are summarised before the positive ones",
          bool(sections) and sections[0] == "adverse", str(sections[:5]))
    check("the wheel brief reports scope_match MATCH",
          wheel["scope_match"] == "MATCH", wheel.get("scope_match"))


def test_exclusion_scoping():
    payload, _ = brief_for(ROOT, "sprint")
    item_ids = ids_of(payload)
    check("a task-scoped brief does not carry another task's exclusion as evidence",
          "EXC:multinode" not in item_ids, str([i for i in item_ids if i.startswith("EXC:")]))
    pending = [p["id"] for p in payload.get("pending_exclusions", [])]
    check("the off-task exclusions are listed for adjudication instead",
          "EXC:multinode" in pending, str(pending))
    check("pending exclusions are not silently dropped",
          len(pending) >= 1 and all(p.get("reopen_condition") for p in
                                    payload.get("pending_exclusions", [])),
          str(pending))
    reopen_ids = [r["id"] for r in payload.get("reopen_conditions", [])]
    check("reopen_conditions are task-scoped",
          "EXC:multinode" not in reopen_ids and "EXC:sprint:eval-noise" in reopen_ids,
          str(reopen_ids))


def test_cutoff_validation():
    payload = B.brief(B.snapshot(ROOT), "sprint", "not-a-time")
    check("an unparsable cutoff is an ERROR, not a disabled filter",
          payload["query_status"] == "ERROR" and "invalid_cutoff" in payload["blockers"],
          f"{payload['query_status']} {payload['blockers']}")
    check("the invalid-cutoff error still reports a contract scope_match",
          payload["scope_match"] in ("MATCH", "MISMATCH"), payload.get("scope_match"))

    with tempfile.TemporaryDirectory() as tmp:
        root = copy_kb(Path(tmp))
        path = root / "kb" / "data" / "knowledge.jsonl"
        lines = path.read_text(encoding="utf-8").splitlines()
        patched = []
        for line in lines:
            obj = json.loads(line)
            if obj["id"] == "OBS:sprint:eval-deterministic":
                obj["recorded_at"] = "2026-12-05T10:00:00"      # naive: unknown time
            patched.append(json.dumps(obj, ensure_ascii=False))
        path.write_text("\n".join(patched) + "\n", encoding="utf-8")
        payload, _ = brief_for(root, "sprint")
        check("a record with an unknown time does not pass a cutoff brief",
              "OBS:sprint:eval-deterministic" not in ids_of(payload))
        check("the unknown time is reported as an evidence gap",
              any(g.get("kind") == "unknown_recorded_at"
                  and g.get("id") == "OBS:sprint:eval-deterministic"
                  for g in payload.get("evidence_gaps", [])),
              str(payload.get("evidence_gaps", [])[:5]))


# ------------------------------------------------------------------ broken fact layer
def test_unreadable():
    with tempfile.TemporaryDirectory() as tmp:
        root = copy_kb(Path(tmp))

        # 1. malformed line
        bad = root / "kb" / "data" / "knowledge.jsonl"
        original = bad.read_text(encoding="utf-8")
        bad.write_text(original + '{"id": "X:1", "type":\n', encoding="utf-8")
        snap = B.snapshot(root)
        check("a malformed line is an ERROR, not an empty answer",
              snap["query_status"] == "ERROR" and snap["error"]["code"] == "bad_line",
              str(snap.get("error")))
        bad.write_text(original, encoding="utf-8")

        # 2. duplicate id
        dup = root / "kb" / "data" / "domain.jsonl"
        dup_text = dup.read_text(encoding="utf-8")
        dup.write_text(dup_text + dup_text.splitlines()[0] + "\n", encoding="utf-8")
        snap = B.snapshot(root)
        check("a duplicate id is an ERROR",
              snap["query_status"] == "ERROR" and snap["error"]["code"] == "duplicate_id",
              str(snap.get("error")))
        dup.write_text(dup_text, encoding="utf-8")

        # 3. dangling edge
        rels = root / "kb" / "data" / "relations.jsonl"
        rels_text = rels.read_text(encoding="utf-8")
        rels.write_text(rels_text +
                        json.dumps({"from": "CLM:K03:01", "relation": "SUPPORTS",
                                    "to": "CLM:does-not-exist"}) + "\n", encoding="utf-8")
        snap = B.snapshot(root)
        check("a dangling edge is an ERROR",
              snap["query_status"] == "ERROR" and snap["error"]["code"] == "dangling_edge",
              str(snap.get("error")))
        rels.write_text(rels_text, encoding="utf-8")

        # 4. file replaced between the two consistency passes
        mutated = set()

        def flaky_reader(r, relpath):
            text = (Path(r) / relpath).read_text(encoding="utf-8")
            if relpath.endswith("knowledge.jsonl") and relpath not in mutated:
                mutated.add(relpath)
                return text + "\n"          # the file changes under the first read
            return text

        snap = B.snapshot(root, reader=flaky_reader)
        check("a fact layer replaced between the two passes is an ERROR",
              snap["query_status"] == "ERROR" and snap["error"]["code"] == "changed_during_read",
              str(snap.get("error")))

        # 5. no fact layer at all
        with tempfile.TemporaryDirectory() as tmp2:
            snap = B.snapshot(Path(tmp2))
            check("a missing fact layer is an ERROR",
                  snap["query_status"] == "ERROR" and snap["error"]["code"] == "kb_missing",
                  str(snap.get("error")))
            payload = B.brief(snap, "sprint", CUTOFF)
            check("a brief over a missing fact layer reports ERROR, not EMPTY",
                  payload["query_status"] == "ERROR" and payload["blockers"], str(payload["blockers"]))
            check("the snapshot-error brief reports scope_match MISMATCH",
                  payload["scope_match"] == "MISMATCH", payload.get("scope_match"))
            check("the snapshot-error brief still carries the protocol fields",
                  "truncated" in payload and "required_caveats" in payload,
                  str(sorted(payload.keys())))

        # 6. stale derived database: the JSONL stays authoritative
        db = root / "kb" / "generated" / "graph.sqlite"
        db.parent.mkdir(parents=True, exist_ok=True)
        db.write_bytes(b"not a database")
        old = min((root / "kb" / "data" / f"{n}.jsonl").stat().st_mtime
                  for n in B.DATA_FILES) - 3600
        os.utime(db, (old, old))
        snap = B.snapshot(root)
        check("a stale derived database is reported, not trusted",
              snap["query_status"] == "OK" and snap["derived_db"]["state"] == "stale",
              str(snap.get("derived_db")))
        payload = B.brief(snap, "sprint", CUTOFF)
        check("the brief still answers from the JSONL fact layer",
              payload["query_status"] == "OK" and "EXC:sprint:eval-noise" in ids_of(payload))
        check("the derived database is never used as a source",
              snap["derived_db"].get("used") is False)

        # 7. an unknown task is a caller error, not "no knowledge"
        payload = B.brief(snap, "not-a-challenge", CUTOFF)
        check("an unknown task is an ERROR, not an empty success",
              payload["query_status"] == "ERROR" and payload["blockers"] == ["task_not_found"],
              f"{payload['query_status']} {payload['blockers']}")
        check("the unknown-task error reports scope_match MISMATCH",
              payload["scope_match"] == "MISMATCH", payload.get("scope_match"))
        check("a non-resolvable task id is an ERROR as well",
              B.brief(snap, "duckbench:sprint", CUTOFF)["query_status"] == "ERROR")

        # 8. the counterexample on the last page is not dropped
        payload = B.brief(snap, "wheel", CUTOFF)
        full = ids_of(payload)
        check("the last counterexample of the wheel brief is present",
              "CEX:wheel:r37:e0-byte-drift-inference-refuted" in full, str(full[-5:]))
        page = B.paginate(payload, limit=3, offset=0)
        check("a truncated page is marked as truncated",
              page["truncated"] is True and page["pagination"]["total"] == len(full),
              str(page.get("pagination")))
        check("a truncated brief cannot pass as a complete brief",
              page["truncated"] is True)


# ------------------------------------------------------------------- cutoff & paging
def test_cutoff_and_pagination():
    snap = B.snapshot(ROOT)
    early = B.brief(snap, "sprint", "2026-12-01T00:00:00+08:00")
    late = B.brief(snap, "sprint", CUTOFF)
    early_ids, late_ids = set(ids_of(early)), set(ids_of(late))
    dropped = late_ids - early_ids
    check("an early cutoff drops records registered after it",
          len(dropped) > 0, f"{len(early_ids)} vs {len(late_ids)}, dropped={len(dropped)}")
    check("the dropped records are the ones registered after the cutoff",
          all(any(g.get("kind") == "recorded_after_cutoff" and g.get("id") == eid
                  for g in early.get("evidence_gaps", [])) for eid in dropped),
          str(sorted(dropped)[:3]))
    check("records after the cutoff are listed as evidence gaps",
          any(g.get("kind") == "recorded_after_cutoff" for g in early.get("evidence_gaps", [])))
    check("the cutoff is reported in the brief",
          early.get("cutoff") == "2026-12-01T00:00:00+08:00", str(early.get("cutoff")))

    page = B.paginate(late, limit=5, offset=0)
    check("pagination is stable and reports the total",
          page["pagination"]["total"] == len(late_ids) and page["pagination"]["returned"] == 5)
    check("the unpaginated brief is never truncated", late["truncated"] is False)
    beyond = B.paginate(late, limit=5, offset=999)
    check("a page past the end of the set is not mistaken for a complete brief",
          beyond["truncated"] is True and beyond["items"] == [],
          f"truncated={beyond['truncated']} items={len(beyond['items'])}")
    beyond_unlimited = B.paginate(late, offset=999)
    check("an unlimited page past the end of the set is marked truncated as well",
          beyond_unlimited["truncated"] is True and beyond_unlimited["items"] == [],
          f"truncated={beyond_unlimited['truncated']}")
    tail = B.paginate(late, offset=2)
    check("an unlimited page with an offset is marked truncated",
          tail["truncated"] is True and len(tail["items"]) == len(late_ids) - 2,
          f"truncated={tail['truncated']} items={len(tail['items'])}")
    last_page = B.paginate(late, limit=2, offset=len(late_ids) - 2)
    check("a limited page that starts inside the set is marked truncated",
          last_page["truncated"] is True, f"truncated={last_page['truncated']}")
    whole = B.paginate(late, limit=len(late_ids), offset=0)
    check("a page that carries the whole set is not truncated",
          whole["truncated"] is False, f"truncated={whole['truncated']}")


# ------------------------------------------------------------------ candidate stage
def test_candidate_stage():
    snap = B.snapshot(ROOT)
    payload = B.brief(snap, "wheel", CUTOFF,
                      candidate={"mechanism": "w_rim", "protocol": "frozen gate",
                                 "seed_usage": "seeds 8-39"})
    check("the candidate stage adds matches", len(payload["items"]) > 0)
    check("the candidate matches are recorded on the item",
          any(i.get("candidate_match") for i in payload["items"]))


# ------------------------------------------------------------------------- CLI
def test_cli():
    env = {"PATH": "/usr/bin:/bin:/usr/local/bin"}
    r = subprocess.run([sys.executable, str(ROOT / "scripts" / "kb" / "query.py"), "brief",
                        "--task", "sprint", "--cutoff", CUTOFF],
                       capture_output=True, text=True, cwd=str(ROOT), env=env)
    check("query.py brief exits zero on a readable fact layer", r.returncode == 0, r.stderr[-300:])
    try:
        payload = json.loads(r.stdout)
        ok = payload["query_status"] == "OK" and "EXC:sprint:eval-noise" in ids_of(payload)
    except json.JSONDecodeError as exc:
        ok = False
        payload = {"err": str(exc)}
    check("query.py brief prints a structured brief", ok, r.stdout[-300:])

    r = subprocess.run([sys.executable, str(ROOT / "scripts" / "kb" / "query.py"), "claim",
                        "eval-noise"], capture_output=True, text=True, cwd=str(ROOT), env=env)
    check("query.py claim exits zero", r.returncode == 0, r.stderr[-300:])
    try:
        payload = json.loads(r.stdout)
        ok = payload["query_status"] in ("OK", "EMPTY") and "items" in payload
    except json.JSONDecodeError:
        ok = False
    check("query.py claim prints structured status", ok, r.stdout[-300:])
    try:
        payload = json.loads(r.stdout)
        ok = ("truncated" in payload and "required_caveats" in payload
              and payload["scope_match"] in ("MATCH", "MISMATCH"))
    except json.JSONDecodeError:
        ok = False
    check("the claim payload carries the full JSON protocol", ok, r.stdout[-300:])

    r = subprocess.run([sys.executable, str(ROOT / "scripts" / "kb" / "query.py"), "brief",
                        "--task", "no-such-challenge", "--cutoff", CUTOFF],
                       capture_output=True, text=True, cwd=str(ROOT), env=env)
    check("an unresolvable task exits non-zero", r.returncode != 0, str(r.returncode))
    r = subprocess.run([sys.executable, str(ROOT / "scripts" / "kb" / "query.py"), "brief",
                        "--task", "sprint", "--cutoff", "not-a-time"],
                       capture_output=True, text=True, cwd=str(ROOT), env=env)
    check("an invalid cutoff exits non-zero", r.returncode != 0, str(r.returncode))

    for legacy in (["support", "CLM:wheel:r37:g2-pass"], ["open"], ["exclusions"],
                   ["chain", "CLM:K17:01"]):
        r = subprocess.run([sys.executable, str(ROOT / "scripts" / "kb" / "query.py")] + legacy,
                           capture_output=True, text=True, cwd=str(ROOT), env=env)
        check(f"the legacy query command '{legacy[0]}' still works",
              r.returncode == 0 and r.stdout.strip() != "", r.stderr[-200:])


def main():
    test_unlinked_exclusions()
    test_exclusion_scoping()
    test_cutoff_validation()
    test_unreadable()
    test_cutoff_and_pagination()
    test_candidate_stage()
    test_cli()
    print()
    if FAILURES:
        print(f"{len(FAILURES)} FAILED: " + ", ".join(FAILURES))
        return 1
    print("all brief tests passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
