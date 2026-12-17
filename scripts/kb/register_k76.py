#!/usr/bin/env python3
"""Register the 2026-12-16 sumo round (K76) into the knowledge registry.

Idempotent by id (same upsert discipline as register_k75.py): re-running replaces the
same ids instead of duplicating them, and it APPENDS only the records it owns.

Content (K76 + the same-day verdicts):
  - the architecture fact: the duel policy obs carries nothing of the opponent
    (duck_rl/duel_env.py module doc); opponent info reaches the policy only via the
    duckscript's node routing and the feed -> command slots (obs[48:61])
  - the canonical ba60-vs-camper loss decomposition (rerun, seed-deterministic 78/26/8)
  - the program-lever sweep: prog1..prog5 and the pu1 training arm, all refuted on the
    pre-registered 112-round (seeds 8-63) points panels
  - the race-vs-hold lesson from the traced 32-round run (run 20261216-100203-34fe4e,
    run.json copied into the repo evidence dir)
"""
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
KB = ROOT / "kb" / "data"
NOW = "2026-12-16T18:20:00+08:00"  # README 纪律 5: new rows carry an explicit offset

EXP = "experiments/sumo-2026-12-16"
K76 = "kb/K76-sumo-opponent-blind-camper-archetype-2026-12-16.md"
TRACED = f"{EXP}/evidence/traced-camper-run-20261216-100203-34fe4e-run.json"


def sha(path: str) -> str:
    return hashlib.sha256((ROOT / path).read_bytes()).hexdigest()


def ref(path: str, note: str | None = None) -> dict:
    out = {"kind": "REPOSITORY_FILE", "path": path, "sha256": sha(path), "verification": "VERIFIED"}
    if note:
        out["note"] = note
    return out


k76_refs = [ref(K76), ref(f"{EXP}/RESULTS.md"), ref(TRACED)]

# ---------------------------------------------------------------- entities
obs_blind = {
    "id": "OBS:sumo:policy-opponent-blind",
    "type": "Observation", "schema_version": "0.2.0",
    "label": "duel 训练策略的 61 维 obs 不含对手：对手信息只经节点路由与 feed→command 槽进入",
    "recorded_at": NOW, "created_by": "agent", "origin": "CAMPAIGN",
    "source_refs": [ref("duck-rl/duck_rl/duel_env.py",
                        "module doc: 'obs: the learner's own 61-dim policy obs (the TS runner's; "
                        "nothing of the opponent: the duckscript's steering on target_* / goal_* "
                        "reaches the policy through the command block)'"), ref(K76)],
    "data": {
        "statement": (
            "The walk-stand duel policy's 61-dim observation is 48 lab columns of the learner's own "
            "duck (heading/spawn frames/joints/actions/command/t) plus the 13 command slots "
            "(obs[48:61]); it contains nothing of the opponent. Opponent awareness reaches the "
            "policy through exactly two channels: the duckscript's node routing (which node runs) "
            "and the node feed written into the command slots. The critic alone sees both "
            "centre distances (the sumo adapter's 6 priv extras). Consequence: training a policy "
            "to counter a specific opponent archetype directly is impossible; the feasible levers "
            "are the program layer (routing/feed), the contact-distribution layer (opponent mix in "
            "the training field) and the reward layer (priv-distance shaping, which can only bias "
            "the average gait, not condition on the opponent's position)."
        ),
        "observed_at": NOW,
        "method": "read the obs assembly contract in the repo's own duel_env.py module doc",
        "source_refs": [ref("duck-rl/duck_rl/duel_env.py"), ref(K76)],
    },
}

obs_decomp = {
    "id": "OBS:sumo:ba60-camper-loss-decomposition",
    "type": "Observation", "schema_version": "0.2.0",
    "label": "ba60 vs camper 26 败的真实分解：摔先 15/26 是最大败桶，不是超时（10/26）",
    "recorded_at": NOW, "created_by": "agent", "origin": "CAMPAIGN",
    "source_refs": [ref(TRACED, "traced 32-round run (both sides, per-node event timelines)"),
                    ref(f"{EXP}/RESULTS.md"), ref(K76)],
    "data": {
        "statement": (
            "Rerunning the canonical ba60-vs-camper panel (seeds 8-63, 112 rounds, official CLI) "
            "reproduces 78W/26L/8D (points 0.732) seed-for-seed. The authoritative per-episode "
            "decomposition from run.json (end reason, learner side) is: 17 timeout losses "
            "(ending node home 12 / face 2 / spin_l 2 / spin_r 1) + 6 fell_off + 2 red_zone + "
            "1 down; in 14 of the 26 lost rounds the learner fell at least once mid-round "
            "(including rounds lost to the timeout after recovering). The largest bucket is the "
            "timeout (17/26), 12 of them ending in the home stalemate press. Two earlier "
            "text-line readings of the CLI --brief lost buckets ('10 fell-first + 8 timeout' and "
            "'15 fell-first + 10 timeout') were both wrong: the --brief buckets count the round's "
            "FIRST fall's node regardless of who fell, and must not be read as learner "
            "fell-first counts. In the traced 32-round run the 21 wins are 11 fell-off "
            "conversions (7 from the plain home press, 4 from push) plus 10 timeout wins in "
            "which the camper never fell - the slow-arrival press keeps the camper physically "
            "outside and wins on distance."
        ),
        "observed_at": NOW,
        "method": "official CLI simulate --brief loss-bucket lines over seeds 8-63; per-node event "
                  "timelines from the traced run's match episodes",
        "source_refs": [ref(TRACED), ref(f"{EXP}/RESULTS.md")],
    },
}

clm_push_edges = {
    "id": "CLM:sumo:anchored-phase-no-push-edge",
    "type": "Claim", "schema_version": "0.2.0",
    "label": "锚定相无 push 入边：push 的两条入边都要求 outward，对锚定中心的对手恒假",
    "recorded_at": NOW, "created_by": "agent", "origin": "CAMPAIGN",
    "source_refs": [ref("duck-rl/submissions/sumo-ba60/program.json",
                        "home/face 各一条 push 入边，条件均含 outward"), ref(K76), ref(TRACED)],
    "data": {
        "statement": (
            "In ba60's program both push entries (home and face, one each) require `outward` "
            "= od > cd + 0.03 (its second clause is dead code: abs(wrap(x)) < 3.2 is always true). "
            "During the first ~8 s the camper is still walking, outward holds transiently and push "
            "does enter (seed 8: pushes at 0.9/2.2/4.8/7.8 s) but the target is a moving duck and "
            "nothing converts. Once the camper anchors at the centre (t >~ 8 s, od ~0.02-0.04 < "
            "cd ~0.10-0.13), outward is permanently false, no push edge can fire, and the round "
            "degenerates into the home press (touching continuously 7-13 s without a node switch) "
            "until the timeout distance loss. An earlier draft's 'push never triggers' is "
            "withdrawn: push triggers early, it just never converts, and the anchored phase has "
            "no push edge at all."
        ),
        "scope": "SCP:sumo:camper-gate",
        "evidence_level": "REPLICATED",
        "limitations": "ba60's program only; a differently-gated program would have different edges",
        "origin": "SELF_GENERATED",
        "form": "DECLARATIVE",
        "acquisition": "EXPERIENCE",
        "epistemic_status": "SUPPORTED",
        "source_refs": [ref("duck-rl/submissions/sumo-ba60/program.json"), ref(K76), ref(TRACED)],
    },
}

clm_levers = {
    "id": "CLM:sumo:program-levers-and-init-arms-falsified",
    "type": "Claim", "schema_version": "0.2.0",
    "label": "程序手术 5 连 + 20min --init 臂 3 连全部不优于 ba60（112 轮 points 口径）",
    "recorded_at": NOW, "created_by": "agent", "origin": "CAMPAIGN",
    "source_refs": [ref(f"{EXP}/RESULTS.md"), ref(K76)],
    "data": {
        "statement": (
            "On the pre-registered 112-round (seeds 8-63) points panels (points = (W + 0.5 D)/112), "
            "against ba60's camper 0.732 / hard 0.839: prog1 (remove the outward gate) camper "
            "0.596; prog2 (late push) 0.679; prog3 (face->home deadband) 0.705; prog4 (sprint-to-"
            "centre race) 0.630 with hard 0.857 (better on hard, disqualified on camper); prog5 "
            "(rhythmic press-break) 0.732 with byte-identical loss buckets - a perfect null. pu1 "
            "(w_up 0.2 + w_push 4.0, 20 min --init ba60) fails all three pre-registered legs: "
            "camper 0.736 (<0.78), hard 0.799 (<0.82), vs ba60 0.531 (<0.55), and its TS best "
            "0.9023 is below ba60's 0.9297 on the same field. sp1/sp2 (20 min --init self-play "
            "fields) peaked near init likewise. Conclusion: the binding constraint is the trained "
            "gait's contact quality, not node routing/gating; and 20-minute --init arms do not "
            "produce gains on this task."
        ),
        "scope": "SCP:sumo:camper-gate",
        "evidence_level": "REPLICATED",
        "limitations": (
            "All readings are local deterministic panels on seeds 8-63 (plus TS 100-131 for the "
            "training arms); no rated-match submission was made from any refuted arm; prog1's "
            "hard/vs-ba60 points are early win-rate conversions (exact points not retained)."
        ),
        "origin": "SELF_GENERATED",
        "form": "DECLARATIVE",
        "acquisition": "EXPERIENCE",
        "epistemic_status": "SUPPORTED",
        "source_refs": [ref(f"{EXP}/RESULTS.md"), ref(K76)],
    },
}

clm_race_hold = {
    "id": "CLM:sumo:race-win-does-not-hold",
    "type": "Claim", "schema_version": "0.2.0",
    "label": "赢抢中心≠赢在持守：冲刺到场的 face 旋转基座不稳被推出，超时败 14→25",
    "recorded_at": NOW, "created_by": "agent", "origin": "CAMPAIGN",
    "source_refs": [ref(f"{EXP}/RESULTS.md"), ref(TRACED), ref(K76)],
    "data": {
        "statement": (
            "prog4 (sprint open to cd<0.07, settle 0.12 s, fast far-home approach) wins the race "
            "to the centre but loses the camper gate 0.630 vs ba60's 0.732: arriving first leaves "
            "the duck in `face`, whose spin-at-approach behaviour is an unstable base; the "
            "arriving camper shoves it out and the timeout-ended losses grow from 17 to 25 "
            "(new buckets: 5 ended-in-face, 4 ended-in-spin_l, 1 ended-in-spin_r). ba60's slow "
            "arrival and standing press is a local "
            "optimum of the shoving game; the timeout wins without any opponent fall (10 of 21 in "
            "the traced run) come from exactly that press holding the camper outside."
        ),
        "scope": "SCP:sumo:camper-gate",
        "evidence_level": "SUPPORTED",
        "limitations": "single variant (prog4) on the camper and hard pools; the holding behaviour "
                       "was not isolated from the sprint speed itself",
        "origin": "SELF_GENERATED",
        "form": "DECLARATIVE",
        "acquisition": "EXPERIENCE",
        "epistemic_status": "SUPPORTED",
        "source_refs": [ref(f"{EXP}/RESULTS.md"), ref(TRACED)],
    },
}

exp_sweep = {
    "id": "EXP:sumo:camper-gate-sweep",
    "type": "Experiment", "schema_version": "0.2.0",
    "label": "Sumo camper 门控扫荡：5 个程序变体 + 3 个训练臂 vs ba60（2026-12-16）",
    "recorded_at": NOW, "created_by": "agent", "origin": "CAMPAIGN",
    "source_refs": k76_refs,
    "data": {
        "purpose": "find any lever (program routing/gating, reward shaping, --init fine-tune, "
                   "field mix) that materially beats the standing sumo entry ba60 on the board's "
                   "dominant loss archetype (a centred camper) without regressing the house pools",
        "design_kind": "variant_sweep_with_pre_registered_gate",
        "arms": ["prog1..prog5 (program edits on ba60's skeleton)",
                 "pu1 (20 min --init, w_up 0.2 + w_push 4.0)",
                 "sp1/sp2 (20 min --init, self-play fields)",
                 "fc1 (60 min from stock, camper 0.2 in field + w_endgame) - in flight at "
                 "registration time"],
        "primary_endpoint": "112-round (seeds 8-63) points panels: camper gate, house:hard, "
                            "head-to-head vs ba60; pre-registered continuation gate camper >= 0.78 "
                            "AND hard >= 0.82 AND h2h >= 0.55",
        "success_criteria": "an arm must clear all three pre-registered legs; TS is a development "
                            "pool and never a verdict",
        "stop_criteria": "single-variable program edits; no re-selection on the gate pools",
        "source_refs": k76_refs,
    },
}

art_k76 = {
    "id": "ART:K76-sumo-opponent-blind-camper-archetype-2026-12-16.md",
    "type": "EvidenceArtifact", "schema_version": "0.2.0",
    "label": "raw evidence: K76 - the 2026-12-16 sumo round in the knowledge base",
    "recorded_at": NOW, "created_by": "agent", "origin": "CAMPAIGN",
    "source_refs": [ref(K76)],
    "data": {"path": K76, "sha256": sha(K76), "verification": "VERIFIED"},
}
art_results = {
    "id": "ART:sumo-2026-12-16-RESULTS.md",
    "type": "EvidenceArtifact", "schema_version": "0.2.0",
    "label": "raw evidence: the sumo campaign ledger (RESULTS.md) with all panel outputs",
    "recorded_at": NOW, "created_by": "agent", "origin": "CAMPAIGN",
    "source_refs": [ref(f"{EXP}/RESULTS.md")],
    "data": {"path": f"{EXP}/RESULTS.md", "sha256": sha(f"{EXP}/RESULTS.md"), "verification": "VERIFIED"},
}
art_traced = {
    "id": "ART:sumo-traced-camper-run-20261216-100203-34fe4e",
    "type": "EvidenceArtifact", "schema_version": "0.2.0",
    "label": "raw evidence: the traced 32-round ba60-vs-camper match run (per-node event timelines)",
    "recorded_at": NOW, "created_by": "agent", "origin": "CAMPAIGN",
    "source_refs": [ref(TRACED)],
    "data": {"path": TRACED, "sha256": sha(TRACED), "verification": "VERIFIED",
             "verification_note": "run.json copied from .duckbench-home/runs into the repo "
                                  "evidence dir; trajectories remain in the run dir"},
}

# ---------------------------------------------------------------- relations
relations = [
    {"from": "EXP:sumo:camper-gate-sweep", "relation": "PRODUCES", "to": "OBS:sumo:ba60-camper-loss-decomposition"},
    {"from": "OBS:sumo:policy-opponent-blind", "relation": "SUPPORTS", "to": "CLM:sumo:program-levers-and-init-arms-falsified"},
    {"from": "CLM:sumo:anchored-phase-no-push-edge", "relation": "SUPPORTS", "to": "CLM:sumo:program-levers-and-init-arms-falsified"},
    {"from": "CLM:sumo:race-win-does-not-hold", "relation": "SUPPORTS", "to": "CLM:sumo:program-levers-and-init-arms-falsified"},
    {"from": "OBS:sumo:ba60-camper-loss-decomposition", "relation": "SUPPORTS", "to": "CLM:sumo:anchored-phase-no-push-edge"},
    {"from": "ART:K76-sumo-opponent-blind-camper-archetype-2026-12-16.md", "relation": "SUPPORTS", "to": "OBS:sumo:policy-opponent-blind"},
    {"from": "ART:K76-sumo-opponent-blind-camper-archetype-2026-12-16.md", "relation": "SUPPORTS", "to": "CLM:sumo:anchored-phase-no-push-edge"},
    {"from": "ART:K76-sumo-opponent-blind-camper-archetype-2026-12-16.md", "relation": "SUPPORTS", "to": "CLM:sumo:race-win-does-not-hold"},
    {"from": "ART:sumo-2026-12-16-RESULTS.md", "relation": "SUPPORTS", "to": "CLM:sumo:program-levers-and-init-arms-falsified"},
    {"from": "ART:sumo-traced-camper-run-20261216-100203-34fe4e", "relation": "SUPPORTS", "to": "OBS:sumo:ba60-camper-loss-decomposition"},
    {"from": "ART:sumo-traced-camper-run-20261216-100203-34fe4e", "relation": "SUPPORTS", "to": "CLM:sumo:race-win-does-not-hold"},
]


def upsert(path: Path, records: list[dict]) -> None:
    lines = path.read_text().splitlines(keepends=True) if path.exists() else []
    mine = {r["id"]: json.dumps(r, ensure_ascii=False) + "\n" for r in records}
    out, replaced, seen = [], 0, set()
    for line in lines:
        if not line.strip():
            continue
        rid = json.loads(line).get("id")
        if rid in mine:
            if rid not in seen:
                out.append(mine[rid])
                seen.add(rid)
                replaced += 1
            continue
        out.append(line if line.endswith("\n") else line + "\n")
    for rid, text in mine.items():
        if rid not in seen:
            out.append(text)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("".join(out))
    print(f"{path.name}: {len(lines)} -> {len(out)} lines (replaced {replaced}, appended {len(mine) - replaced})")


def upsert_relations(records: list[dict]) -> None:
    path = KB / "relations.jsonl"
    lines = path.read_text().splitlines(keepends=True) if path.exists() else []
    seen, out, dropped = set(), [], 0
    for line in lines:
        if not line.strip():
            continue
        r = json.loads(line)
        key = (r["from"], r["relation"], r["to"])
        if key in seen:
            dropped += 1
            continue
        seen.add(key)
        out.append(line if line.endswith("\n") else line + "\n")
    added = 0
    for r in records:
        key = (r["from"], r["relation"], r["to"])
        if key not in seen:
            out.append(json.dumps(r, ensure_ascii=False) + "\n")
            seen.add(key)
            added += 1
    path.write_text("".join(out))
    print(f"relations.jsonl: +{added}, dropped {dropped} duplicate line(s) (total {len(seen)})")


upsert(KB / "knowledge.jsonl",
       [obs_blind, obs_decomp, clm_push_edges, clm_levers, clm_race_hold, art_k76, art_results, art_traced])
upsert(KB / "experiments.jsonl", [exp_sweep])
upsert_relations(relations)
print("registered K76")
