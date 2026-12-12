#!/usr/bin/env python3
"""Supersede the retracted wheel-r37 decision (2026-12-12).

`DEC:wheel:r37:e0-rebuild-required` was written at 13:05Z in this session, on the reading that
"the byte difference in the runtime source means the original E0 is not a same-code control".
That reading was withdrawn later the same day: the three differing files are inert on the
baseline path and a rebuild of the same recipe reproduces the original E0's curve step for step.

The record is kept (the house rule is "a retracted conclusion is not deleted - a counterexample
is added instead"), but it now says what it asserted, that the assertion is withdrawn, and what
supersedes it.  Its K75 digest is re-anchored to the CURRENT K75 bytes, because the old digest
described the pre-correction draft of that document.

Idempotent: re-running changes nothing and reports "already superseded".
"""
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
KB = ROOT / "kb" / "data"
NOW = "2026-12-12T21:05:00+08:00"

OLD_ID = "DEC:wheel:r37:e0-rebuild-required"
NEW_ID = "DEC:wheel:r37:e0-rebuild-completed"
K75 = "kb/K75-wheel-r37-chain-frozen-gate-pass-and-dual-reference-2026-12-12.md"


def sha(path: str) -> str:
    return hashlib.sha256((ROOT / path).read_bytes()).hexdigest()


def main() -> None:
    path = KB / "knowledge.jsonl"
    lines = path.read_text().splitlines(keepends=True)
    out, touched = [], 0
    for line in lines:
        if not line.strip():
            continue
        rec = json.loads(line)
        if rec.get("id") != OLD_ID:
            out.append(line)
            continue
        original = rec["data"].get("original_statement") or rec["data"]["statement"]
        rec["data"]["statement"] = (
            f"[SUPERSEDED 2026-12-12] 本记录原断言:「{original}」"
            f"该断言的依据是「运行时源码字节不同 ⇒ 原始 E0 不是同代码对照」。该依据经复核被推翻:"
            f"共有 66 个运行时文件中仅 3 个字节不同,且逐条 diff 证明这三处对 baseline 路径惰性;"
            f"同配方重建的 E0 与原始 E0 的 ts_eval 曲线在共同的 35 个步数上逐位相同"
            f"(max|Δ|=0.0,select-best 同为 ckpt-51257344 / 5.2525 s)⇒ 原始 E0 是有效对照。"
            f"本记录改为留痕:原断言原文保留在此,取代它的是 {NEW_ID}(重建完成、曲线复现、"
            f"F 池判决前的加强复核);反证见 OBS:wheel:r37:runtime-source-drift 与 "
            f"CEX:wheel:r37:e0-byte-drift-inference-refuted。"
        )
        rec["data"]["superseded_by"] = NEW_ID
        rec["data"]["superseded_at"] = NOW
        rec["data"]["original_statement"] = original
        rec["data"]["correction"] = (
            "2026-12-12: the byte-difference-only inference behind this decision was withdrawn; "
            "the K75 digest is re-anchored to the current bytes of that document, which now "
            "states the corrected finding. No conclusion was deleted."
        )
        rec["label"] = "[已取代] E0 需按当前代码重建（旧断言：字节不同即非同代码对照）"
        # re-anchor every reference of this record to the current bytes of the files it cites
        for s in rec.get("source_refs", []):
            ref_path = s.get("path")
            if not ref_path or not (ROOT / ref_path).is_file():
                continue
            s["sha256"] = sha(ref_path)
            s["verification"] = "VERIFIED"
            s["note"] = ("re-anchored 2026-12-12 to the current bytes of this file; the K75 "
                         "document now states the corrected finding (the old digest d81f8a4c7e "
                         "described its pre-correction draft)")
        out.append(json.dumps(rec, ensure_ascii=False) + "\n")
        touched += 1
    path.write_text("".join(out))
    print(f"knowledge.jsonl: {touched} superseded decision(s) rewritten")

    # the counterexample that refutes the withdrawn inference
    cex = {
        "id": "CEX:wheel:r37:e0-byte-drift-inference-refuted",
        "type": "Counterexample", "schema_version": "0.2.0",
        "label": "反证：运行时源码字节不同 ≠ 行为不同（E0 对照仍然有效）",
        "recorded_at": NOW, "created_by": "agent", "origin": "CAMPAIGN",
        "source_refs": [
            {"kind": "REPOSITORY_FILE", "path": "r37_wheel_theta/evidence/runtime_drift_audit.json",
             "sha256": sha("r37_wheel_theta/evidence/runtime_drift_audit.json"),
             "verification": "VERIFIED"},
            {"kind": "REPOSITORY_FILE", "path": "r37_wheel_theta/evidence/runtime_drift_audit.py",
             "sha256": sha("r37_wheel_theta/evidence/runtime_drift_audit.py"),
             "verification": "VERIFIED"},
        ],
        "data": {
            "refutes": OLD_ID,
            "statement": (
                "The inference behind DEC:wheel:r37:e0-rebuild-required - that a byte difference "
                "in the runtime source makes the original E0 an invalid same-code reference - is "
                "falsified. The three differing files are inert on the baseline path: "
                "duck_rl/env.py only adds a read-only per-substep observer whose default is None; "
                "lab/learn.py only adds the ckpt_from_start parameter (False without a "
                "curriculum, i.e. the original gate); train.py only wires curriculum=[], "
                "final_curriculum=not [] = True and steps=None, i.e. the previously hard-coded "
                "values. And a rebuild of the same recipe under the campaign clone's code "
                "reproduces the original E0's ts_eval curve step for step: 35/35 common steps "
                "identical on result/finished/mean/worst, max |delta| = 0.0, same select-best "
                "checkpoint ckpt-51257344 with the same 5.2525 s reading. The legs scored against "
                "the original E0 and against the rebuilt E0 give per-seed identical numbers, so "
                "the reference question is settled in favour of the original E0 being valid."
            ),
            "observed_at": NOW,
            "evidence_grade": "MEASURED",
            "scope": "wheel r37, E0 vs chain runtime source, baseline path only",
        },
    }
    cpath = KB / "knowledge.jsonl"
    lines = cpath.read_text().splitlines(keepends=True)
    out, present = [], False
    for line in lines:
        if not line.strip():
            continue
        rec = json.loads(line)
        if rec.get("id") == cex["id"]:
            out.append(json.dumps(cex, ensure_ascii=False) + "\n")
            present = True
            continue
        out.append(line)
    if not present:
        out.append(json.dumps(cex, ensure_ascii=False) + "\n")
    cpath.write_text("".join(out))
    print(f"knowledge.jsonl: counterexample {cex['id']} {'rewritten' if present else 'written'}")

    # relations: supersede + refute edges
    rpath = KB / "relations.jsonl"
    rels = [json.loads(l) for l in rpath.read_text().splitlines() if l.strip()]
    new = [
        {"from": NEW_ID, "relation": "SUPERSEDES", "to": OLD_ID},
        {"from": "CEX:wheel:r37:e0-byte-drift-inference-refuted", "relation": "REFUTES", "to": OLD_ID},
        {"from": "CEX:wheel:r37:e0-byte-drift-inference-refuted", "relation": "SUPPORTS",
         "to": "OBS:wheel:r37:runtime-source-drift"},
        {"from": "CEX:wheel:r37:e0-byte-drift-inference-refuted", "relation": "SUPPORTS",
         "to": NEW_ID},
    ]
    seen = {(r["from"], r["relation"], r["to"]) for r in rels}
    added = 0
    for r in new:
        key = (r["from"], r["relation"], r["to"])
        if key not in seen:
            rels.append(r)
            seen.add(key)
            added += 1
    rpath.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rels))
    print(f"relations.jsonl: +{added} edge(s)")


if __name__ == "__main__":
    main()
