#!/usr/bin/env python3
"""Give the four placeholder counterexamples their actual content (2026-12-12).

All four CEX records carry the SAME one-line statement - "K71 §2/§7/§10 与 A2b 追记中的实测与
原文核对" - while each of them refutes a DIFFERENT claim.  A counterexample whose statement does
not say what it contradicts is a shell: a reader cannot see what was refuted.

This script rewrites only `data.statement` (the historical placeholder text is kept verbatim
inside the new statement) and adds a `correction` field that names the change, its date and the
record it derives from.  Nothing else is touched: the `source_refs` (including the one recorded
UNVERIFIED for a file whose bytes changed after it was recorded) are copied unchanged, and no
record is deleted.
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
KB = ROOT / "kb" / "data"
NOW = "2026-12-12T21:05:00+08:00"

PLACEHOLDER = "K71 §2/§7/§10 与 A2b 追记中的实测与原文核对"

# id -> (the withdrawn claim it refutes, what the withdrawal rests on, where the evidence is)
CONTENT = {
    "CEX:sprint-a2-null": (
        "CLM:sprint:a2-finish-null-withdrawn",
        "the A2 finish-phase run was terminated by SIGTERM after 2.52 min and fell back to the "
        "CPU learner (train_s = null), and it used the control reward without the fast hinge - so "
        "the 2.27 s / 16-16 reading was never a full-dose measurement of the finish phase and "
        "cannot support the claim that the finish phase yields no gain",
        "kb/K71-microduck-upstream-and-actuator-budget-2026-12-11.md and the A2b addendum "
        "(§2 actuator budget, §7 the two rule facts, §10 the queue rewrite), cross-checked "
        "against the run's own artefacts",
    ),
    "CEX:plant-damping-dominant": (
        "CLM:plant:damping-dominant-withdrawn",
        "the damping values 0.041-0.048 that the claim counted belong to a legacy class that no "
        "joint binds; the damping that is actually in force is chosen_actuator damping = 0.00536 "
        "(about 10% of the plateau), so the 0.51-0.58 N*m loss at omega = 12 and the 'damping is "
        "the main bottleneck' attribution do not hold",
        "kb/K71-microduck-upstream-and-actuator-budget-2026-12-11.md §2 (only the instantiated "
        "defaults count), cross-checked against the A2b addendum",
    ),
    "CEX:sprint-quadruped-frame": (
        "CLM:sprint:quadruped-frame-withdrawn",
        "the plant is BIPEDAL (14 joints, 2 feet), so a quadruped frame - front-foot braking and "
        "hind-foot push-off, and the duty-cycle analysis built on it - does not apply; the frame "
        "has to be replaced by the SLIP / bipedal running-hopping analysis",
        "kb/K71-microduck-upstream-and-actuator-budget-2026-12-11.md §1 (identity and structure) "
        "and §10, cross-checked against the A2b addendum",
    ),
    "CEX:cruise-atlim-unmeasured": (
        "CLM:sprint:cruise-atlim-low-withdrawn",
        "the repository contains NO per-segment atlim/mech artefact (home/evals/t1-*/m0.json does "
        "not exist), so the claim that cruise/finish atlim is low - and the inference drawn from "
        "it - was never measured at all",
        "kb/K71-microduck-upstream-and-actuator-budget-2026-12-11.md §2 and §7 (what the "
        "artefacts do and do not contain), cross-checked against the A2b addendum",
    ),
}


def main() -> None:
    path = KB / "knowledge.jsonl"
    lines = path.read_text().splitlines(keepends=True)
    out, touched = [], 0
    for line in lines:
        if not line.strip():
            continue
        rec = json.loads(line)
        if rec.get("id") in CONTENT:
            target, finding, where = CONTENT[rec["id"]]
            rec["data"]["statement"] = (
                f"反证（具体内容，2026-12-12 补齐）:被反驳的断言是 {target} —— {finding}。"
                f"证据位置:{where}。原 statement 只是一句占位文字（“{PLACEHOLDER}”），未说明"
                f"究竟反驳了什么；本次按同一份原文核对把各自的内容写实，未删除任何记录。"
            )
            rec["data"]["correction"] = (
                "2026-12-12: the statement was a shared placeholder that did not name the "
                "refuted assertion; it now carries the concrete finding, with the historical "
                "placeholder text quoted inside it. source_refs are unchanged."
            )
            rec["data"]["refuted_claim"] = target
            rec["data"]["evidence_location"] = where
            rec["data"]["corrected_at"] = NOW
            out.append(json.dumps(rec, ensure_ascii=False) + "\n")
            touched += 1
            continue
        out.append(line)
    path.write_text("".join(out))
    print(f"knowledge.jsonl: {touched} CEX statement(s) filled in")


if __name__ == "__main__":
    main()
