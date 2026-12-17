#!/usr/bin/env python3
"""Register K80: 2026-12-17 live reconciliation (10 challenges, planet of live captures),
gpu-rush offline observation, and the dated LeaderboardSnapshots.

Idempotent by id: new records are appended to knowledge.jsonl only if absent;
relations are deduped by (from, relation, to). The 3.8 GB knowledge.jsonl is
appended to, never rewritten.
"""
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
KB = ROOT / "kb" / "data"
sys.path.insert(0, str(ROOT / "scripts" / "kb"))
import factlayer  # noqa: E402

NOW = "2026-12-17T14:15:00+08:00"
OBS_AT = "2026-12-17T14:11:00+08:00"
CAP = "experiments/live-reconciliation-2026-12-17/cli-live-capture-2026-12-17.txt"
META = "experiments/live-reconciliation-2026-12-17/web-challenge-meta-2026-12-17.txt"
SKILL = "experiments/live-reconciliation-2026-12-17/official-skill-version-2026-12-17.txt"
SUMS = "experiments/live-reconciliation-2026-12-17/SHA256SUMS"
K80 = "kb/K80-2026-12-17-live-reconciliation-and-gpu-rush-offline.md"
TASK_FMT = "TASK:duckbench:{c}:{v}"
TASK = "TASK:duckbench:cliff:v1"


def sha(path: str) -> str:
    return hashlib.sha256((ROOT / path).read_bytes()).hexdigest()


def ref(path: str, note: str | None = None) -> dict:
    out = {"kind": "REPOSITORY_FILE", "path": path, "sha256": sha(path), "verification": "VERIFIED"}
    if note:
        out["note"] = note
    return out


# (challenge, task version, snapshot id, label, data dict)
BOARDS = [
    ("cliff", "v1", "LB:cliff:2026-12-17",
     "cliff leaderboard 2026-12-17: @topprism v8 2473 #1 (28-0-0, entry 2l2va58de560); 4 players",
     {"challenge": "cliff", "observed_at": OBS_AT, "record_value": None, "holder": "topprism",
      "note": "duel rating board (Bradley-Terry, Arena bot medium fixed 1200, no single record); our entry 2l2va58de560 v8 rating 2473 28-0-0 #1 of 4 (drifted from 2539 provisional recorded 2026-12-16); #2 quacker-yyc v12 2073",
      "our_rating": 2473, "our_record": "28-0-0", "our_entry": "2l2va58de560", "our_rank": 1, "of": 4,
      "reader": "duckbench CLI 0.3.87 leaderboard cliff + result 2l2va58de560"}),
    ("wobbly-raft", "v5", "LB:wobbly-raft:2026-12-17",
     "wobbly-raft leaderboard 2026-12-17: @topprism v8 1943 #1 (24-0-4, entry bfro33g9ckxd); 7 players",
     {"challenge": "wobbly-raft", "observed_at": OBS_AT, "record_value": None, "holder": "topprism",
      "note": "duel rating board; our entry bfro33g9ckxd v8 rating 1943 24-0-4 #1 of 7 (drifted from 2090 3-0-0 provisional recorded 2026-12-16, now 28 rated matches, not provisional); #2 quacker-yyc v4 1901",
      "our_rating": 1943, "our_record": "24-0-4", "our_entry": "bfro33g9ckxd", "our_rank": 1, "of": 7,
      "reader": "duckbench CLI 0.3.87 leaderboard wobbly-raft + result bfro33g9ckxd"}),
    ("sumo", "v3", "LB:sumo:2026-12-17",
     "sumo leaderboard 2026-12-17: @topprism v8 1530 #5 (13-11-3, entry pvl1vjvewbyn); #1 @rosclaw 1794; 10 players",
     {"challenge": "sumo", "observed_at": OBS_AT, "record_value": 1794, "holder": "rosclaw",
      "note": "duel rating board; our entry pvl1vjvewbyn v8 rating 1530 13-11-3 #5 of 10 (27 rated matches; drifted from 1569 1-2-0 recorded 2026-12-16)",
      "our_rating": 1530, "our_record": "13-11-3", "our_entry": "pvl1vjvewbyn", "our_rank": 5, "of": 10,
      "reader": "duckbench CLI 0.3.87 leaderboard sumo + result pvl1vjvewbyn"}),
    ("wheel", "v2", "LB:wheel:2026-12-17",
     "wheel leaderboard 2026-12-17: record 4.53 s @quacker-yyc; us 5.08 s #3 (lko98p6zbtvt)",
     {"challenge": "wheel", "observed_at": OBS_AT, "record_value": 4.53, "holder": "quacker-yyc",
      "our_value": 5.08, "our_attempt": "lko98p6zbtvt", "our_rank": 3, "of": 5,
      "note": "live record 4.53 s @quacker-yyc (8ut9f0b6pifw); our standing attempt lko98p6zbtvt 5.08 s (23/24 finished, worst 15.00 s test run 2); r37c submit h6yclfb3kvkv 5.15 s not on board; #2 shpq 4.60 s",
      "reader": "duckbench CLI 0.3.87 leaderboard wheel + result lko98p6zbtvt"}),
    ("sprint", "v6", "LB:sprint:2026-12-17",
     "sprint leaderboard 2026-12-17: record 2.17 s @quacker-yyc; us 2.22 s #3 (4kbudvner71w)",
     {"challenge": "sprint", "observed_at": OBS_AT, "record_value": 2.17, "holder": "quacker-yyc",
      "our_value": 2.22, "our_attempt": "4kbudvner71w", "our_rank": 3, "of": 12,
      "note": "live record 2.17 s @quacker-yyc (attempt 4k2cu6fd2ukn; #2 bonuck 2.17 s earlier submission); our attempt 4kbudvner71w 2.22 s #3 of 12 (24/24, worst 2.27); PLAN previously showed 2.233 #4 of 12",
      "reader": "duckbench CLI 0.3.87 leaderboard sprint + result 4kbudvner71w"}),
    ("saucer", "v1", "LB:saucer:2026-12-17",
     "saucer leaderboard 2026-12-17: record 65.86 rpm @topprism #1 (d3d1t889953h); #2 quacker-yyc 65.45",
     {"challenge": "saucer", "observed_at": OBS_AT, "record_value": 65.86, "holder": "topprism",
      "our_value": 65.86, "our_attempt": "d3d1t889953h", "our_rank": 1, "of": 6,
      "note": "unchanged since 2026-12-10; #2 quacker-yyc 65.45 rpm (wo3irn6n1phs)",
      "reader": "duckbench CLI 0.3.87 leaderboard saucer + result d3d1t889953h"}),
    ("steps", "v4", "LB:steps:2026-12-17",
     "steps leaderboard 2026-12-17: record 4.08 s @topprism #1 (rptnzds81vr8, 17/24 finished)",
     {"challenge": "steps", "observed_at": OBS_AT, "record_value": 4.08, "holder": "topprism",
      "our_value": 4.08, "our_attempt": "rptnzds81vr8", "our_rank": 1, "of": 6,
      "note": "17/24 finished, worst 30.00 s (test run 5 DNF); #2 quacker-yyc 4.11 s (mzar8j9k9rhk)",
      "reader": "duckbench CLI 0.3.87 leaderboard steps + result rptnzds81vr8"}),
    ("egg-run", "v1", "LB:egg-run:2026-12-17",
     "egg-run leaderboard 2026-12-17: @topprism v3 1170 #4 (3-388-11); #1 @quacker-yyc 1665; 4 players",
     {"challenge": "egg-run", "observed_at": OBS_AT, "record_value": 1665, "holder": "quacker-yyc",
      "our_rating": 1170, "our_record": "3-388-11", "our_rank": 4, "of": 4,
      "note": "first live rating read for this account (PLAN said rating not obtained); entry version @topprism v3; Arena hard yardstick 1117",
      "reader": "duckbench CLI 0.3.87 leaderboard egg-run"}),
    ("mamas-brood", "v2", "LB:mamas-brood:2026-12-17",
     "mamas-brood leaderboard 2026-12-17: @topprism v3 1408 #4 (42-304-55); #1 @quacker-yyc 1661; 4 players",
     {"challenge": "mamas-brood", "observed_at": OBS_AT, "record_value": 1661, "holder": "quacker-yyc",
      "our_rating": 1408, "our_record": "42-304-55", "our_rank": 4, "of": 4,
      "note": "first live rating read for this account; Arena hard yardstick 1512",
      "reader": "duckbench CLI 0.3.87 leaderboard mamas-brood"}),
    ("seesaw-race", "v1", "LB:seesaw-race:2026-12-17",
     "seesaw-race leaderboard 2026-12-17: @topprism v2 1218 #3 (6-252-11); #1 @quacker-yyc 1511; 3 players",
     {"challenge": "seesaw-race", "observed_at": OBS_AT, "record_value": 1511, "holder": "quacker-yyc",
      "our_rating": 1218, "our_record": "6-252-11", "our_rank": 3, "of": 3,
      "note": "first live rating read for this account; Arena hard yardstick 1211",
      "reader": "duckbench CLI 0.3.87 leaderboard seesaw-race"}),
]

entities = [
    {"id": "ART:live-reconciliation-2026-12-17-cli-capture", "type": "EvidenceArtifact",
     "schema_version": "0.2.0",
     "label": "raw evidence: DuckBench live CLI capture 2026-12-17 (whoami, challenges, 10 leaderboards, 8 results)",
     "recorded_at": NOW, "created_by": "agent", "origin": "CAMPAIGN",
     "source_refs": [ref(CAP), ref(SUMS, "checksums of the three capture files")],
     "data": {"path": CAP, "sha256": sha(CAP), "verification": "VERIFIED",
              "verification_note": "verbatim duckbench CLI 0.3.87 / kit 1.31.2 output for account @topprism; re-runnable",
              "task_ref": TASK}},
    {"id": "ART:live-reconciliation-2026-12-17-web-meta", "type": "EvidenceArtifact",
     "schema_version": "0.2.0",
     "label": "raw evidence: DuckBench challenge-page meta descriptions 2026-12-17 (8 challenges, gpu-rush 404)",
     "recorded_at": NOW, "created_by": "agent", "origin": "CAMPAIGN",
     "source_refs": [ref(META), ref(SKILL, "official skill.md version line: 0.3.87")],
     "data": {"path": META, "sha256": sha(META), "verification": "VERIFIED",
              "verification_note": "curl https://duckbench.app/challenges/<c> meta descriptions; gpu-rush http=404",
              "task_ref": TASK}},
    {"id": "ART:K80-2026-12-17-live-reconciliation", "type": "EvidenceArtifact",
     "schema_version": "0.2.0",
     "label": "raw evidence: K80 - live reconciliation 2026-12-17 and gpu-rush offline record",
     "recorded_at": NOW, "created_by": "agent", "origin": "CAMPAIGN",
     "source_refs": [ref(K80)],
     "data": {"path": K80, "sha256": sha(K80), "verification": "VERIFIED",
              "verification_note": "our reconciliation record; append-only to K77/K78", "task_ref": TASK}},
    {"id": "CLM:live:reconciliation-2026-12-17", "type": "Claim", "schema_version": "0.2.0",
     "label": "DuckBench live board 2026-12-17: cliff 2473 #1, wobbly 1943 #1, sumo 1530 #5, wheel 5.08 #3, sprint 2.22 #3, saucer/steps #1, egg-run/mamas/seesaw #4/#4/#3",
     "recorded_at": NOW, "created_by": "agent", "origin": "CAMPAIGN",
     "source_refs": [ref(CAP), ref(META), ref(K80)],
     "data": {
         "statement": "Live reconciliation on 2026-12-17 with duckbench CLI 0.3.87 (account @topprism): cliff entry 2l2va58de560 v8 rating 2473 28-0-0 #1 of 4; wobbly-raft entry bfro33g9ckxd v8 rating 1943 24-0-4 #1 of 7; sumo entry pvl1vjvewbyn v8 rating 1530 13-11-3 #5 of 10 (#1 rosclaw 1794); wheel standing attempt lko98p6zbtvt 5.08 s #3 of 5 (record 4.53 s @quacker-yyc), h6yclfb3kvkv 5.15 s not on board; sprint 4kbudvner71w 2.22 s #3 of 12 (record 2.17 s @quacker-yyc); saucer d3d1t889953h 65.86 rpm #1 of 6; steps rptnzds81vr8 4.08 s #1 of 6 (17/24 finished); egg-run @topprism v3 1170 #4 of 4; mamas-brood @topprism v3 1408 #4 of 4; seesaw-race @topprism v2 1218 #3 of 3. Duel ratings drifted since 2026-12-16 provisional readings (2539->2473, 2090->1943, 1569->1530). gpu-rush is not in the 10-challenge list and /challenges/gpu-rush returns 404.",
         "scope": "Live standings and receipts as of 2026-12-17 14:11 +08:00; no training or submission performed",
         "evidence_level": "MEASURED",
         "limitations": "Point-in-time snapshot; duel ratings drift with scheduled matches; rank/percentile changes as the attempt pool grows; sprint/saucer/steps receipt values agree with K77/PLAN records, duel ratings supersede provisional records only as dated drift (not a contradiction).",
         "task_ref": TASK}},
    {"id": "OBS:gpu-rush:offline-2026-12-17", "type": "Observation", "schema_version": "0.2.0",
     "label": "gpu-rush absent from DuckBench challenge list (404) on 2026-12-17; official CLI version still 0.3.87",
     "recorded_at": NOW, "created_by": "agent", "origin": "CAMPAIGN",
     "source_refs": [ref(CAP), ref(META), ref(SKILL), ref(K80)],
     "data": {
         "statement": "duckbench challenges lists 10 challenges and no gpu-rush; https://duckbench.app/challenges/gpu-rush returns http 404; official skill.md version line reads 0.3.87 matching local CLI 0.3.87 / kit 1.31.2, so no CLI/kit version change occurred since the 2026-12-15 asset-blocked probe. K78's reopen precondition (version change / asset availability) is not met and the challenge is unreachable; gpu-rush stays CLOSE, not counted as a training failure.",
         "observed_at": OBS_AT, "task_ref": "TASK:duckbench:cliff:v1",
         "source_refs": [CAP, META, SKILL, K80]}},
]

for c, v, sid, label, data in BOARDS:
    entities.append({
        "id": sid, "type": "LeaderboardSnapshot", "schema_version": "0.2.0",
        "label": label, "recorded_at": NOW, "created_by": "agent", "origin": "CAMPAIGN",
        "source_refs": [ref(CAP), ref(K80)],
        "data": dict(data, task_ref=TASK_FMT.format(c=c, v=v)),
    })

relations = [
    {"from": "ART:live-reconciliation-2026-12-17-cli-capture", "relation": "SUPPORTS", "to": "CLM:live:reconciliation-2026-12-17"},
    {"from": "ART:live-reconciliation-2026-12-17-web-meta", "relation": "SUPPORTS", "to": "CLM:live:reconciliation-2026-12-17"},
    {"from": "ART:live-reconciliation-2026-12-17-cli-capture", "relation": "SUPPORTS", "to": "OBS:gpu-rush:offline-2026-12-17"},
    {"from": "ART:live-reconciliation-2026-12-17-web-meta", "relation": "SUPPORTS", "to": "OBS:gpu-rush:offline-2026-12-17"},
    {"from": "ART:K80-2026-12-17-live-reconciliation", "relation": "SUPPORTS", "to": "CLM:live:reconciliation-2026-12-17"},
    {"from": "ART:K80-2026-12-17-live-reconciliation", "relation": "SUPPORTS", "to": "OBS:gpu-rush:offline-2026-12-17"},
]
for c, v, sid, _l, _d in BOARDS:
    relations.append({"from": sid, "relation": "BOUND_TO", "to": TASK_FMT.format(c=c, v=v)})
    relations.append({"from": sid, "relation": "SUPPORTS", "to": "CLM:live:reconciliation-2026-12-17"})


def existing_ids() -> set:
    ids = set()
    for name in ("domain", "assets", "experiments", "evaluations", "knowledge", "learning"):
        p = KB / f"{name}.jsonl"
        if not p.exists():
            continue
        with open(p, "rb") as fh:
            for raw in fh:
                if not raw.strip():
                    continue
                ids.add(factlayer.loads_line(raw).get("id"))
    return ids


def main() -> None:
    ids = existing_ids()
    missing = [e for e in entities if e["id"] not in ids]
    if missing:
        with open(KB / "knowledge.jsonl", "a", encoding="utf-8") as fh:
            for e in missing:
                fh.write(json.dumps(e, ensure_ascii=False) + "\n")
    print(f"knowledge.jsonl: appended {len(missing)}")
    rpath = KB / "relations.jsonl"
    lines = rpath.read_text().splitlines() if rpath.exists() else []
    seen, out = set(), []
    for line in lines:
        if not line.strip():
            continue
        r = json.loads(line)
        key = (r["from"], r["relation"], r["to"])
        if key in seen:
            continue
        seen.add(key)
        out.append(line)
    added = 0
    for r in relations:
        key = (r["from"], r["relation"], r["to"])
        if key not in seen:
            out.append(json.dumps(r, ensure_ascii=False))
            seen.add(key)
            added += 1
    rpath.write_text("\n".join(out) + "\n")
    print(f"relations.jsonl: +{added} (total {len(out)})")


if __name__ == "__main__":
    main()
