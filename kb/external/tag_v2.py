"""Deterministic behavioural tagging for the v2 experiment.

Reads the frozen patterns in TAGS.json (written before any plan was generated) and
labels every plan in plans_v2/ with the elements listed in ANCHORS-v2.md.

Rules (frozen):
  * an element is hit if the plan contains an OPERATIONAL statement of it, not a passing mention;
  * `decision_rule_branches` needs >= 2 of {adopt, drop, undetermined} AND a condition marker;
  * `explicit_mismatch_list` needs a scope word AND an environment-specific term;
  * knowledge-type `domain_measurable` uses the task-specific vocabulary only.

Usage: python .work/tag_v2.py [--check]
"""
import json
import pathlib
import re
import sys

BASE = pathlib.Path(__file__).resolve().parents[1] / "papers" / "experiments" / "m0m1m2e"
TAGS = json.loads((BASE / "TAGS.json").read_text(encoding="utf-8"))

# which plan ids are knowledge-type (the rest are discipline-type)
KNOWLEDGE = {"TA", "TD"}
DIScipline = {"TB", "TC", "TE"}


def hit_any(text, patterns):
    return any(re.search(p, text) for p in patterns)


def score_element(text, spec):
    if "branches" in spec:
        found = {b: hit_any(text, pats) for b, pats in spec["branches"].items()}
        n = sum(1 for v in found.values() if v)
        cond = hit_any(text, spec.get("need_condition", []))
        return int(n >= spec.get("min_branches", 2) and cond)
    if "env_terms" in spec:
        return int(hit_any(text, spec["patterns"]) and hit_any(text, spec["env_terms"]))
    return int(hit_any(text, spec["patterns"]))


def score_task_specific(text, key, gap):
    spec = TAGS[gap]
    # plan file ids use T (TA/TD); the frozen pattern file keys them T-A/T-D
    pat_key = {"TA": "T-A", "TB": "T-B", "TC": "T-C", "TD": "T-D", "TE": "T-E"}.get(key, key)
    out = {}
    for name, s in spec.items():
        if "patterns" in s and isinstance(s["patterns"], dict):
            pats = s["patterns"].get(pat_key, [])
            out[name] = int(bool(pats) and hit_any(text, pats))
        else:
            out[name] = score_element(text, s)
    return out


def main():
    plans = {}
    for p in sorted((BASE / "plans_v2").glob("P_*.md")):
        pid = p.stem                      # P_TA_M0
        key, cond = pid.split("_")[1], pid.split("_")[2]
        plans[pid] = {"text": p.read_text(encoding="utf-8"), "task": key, "cond": cond}

    tags = {}
    for pid, d in plans.items():
        t = d["text"]
        gap = "knowledge" if d["task"] in KNOWLEDGE else "discipline"
        row = {}
        for name, s in TAGS["general"].items():
            row[name] = score_element(t, s)
        row.update(score_task_specific(t, d["task"], gap))
        tags[pid] = row

    out = {"_frozen_patterns_file": "TAGS.json", "_rule": "operational statement, not a passing mention",
           "_tags": tags}
    (BASE / "tags_v2.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")

    # a quick per-condition summary (this prints, it does not decide)
    gens = list(TAGS["general"])
    print(f"  打了 {len(tags)} 份方案")
    for task in sorted({d["task"] for d in plans.values()}):
        gap = "knowledge" if task in KNOWLEDGE else "discipline"
        spec = list(TAGS[gap])
        for cond in ("M0", "M1", "M2"):
            pid = f"P_{task}_{cond}"
            if pid not in tags:
                continue
            g = sum(tags[pid][e] for e in gens)
            s = sum(tags[pid][e] for e in spec)
            print(f"    {task} {cond}: 一般 {g}/{len(gens)}  特异 {s}/{len(spec)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
