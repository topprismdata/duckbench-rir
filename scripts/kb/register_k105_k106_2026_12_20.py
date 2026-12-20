#!/usr/bin/env python3
"""Register K105 (P0b version bindings) + K106 (Sumo R5 §5.2 offline diagnostics) append-only,
and re-anchor only the fresh K103/K104-era entities whose refs point at K104 / sumo RESULTS
current bytes (changed by the OPEN-02/03 errata edits). K92 historical entities are NOT touched."""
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
K105 = "kb/K105-2026-12-20-p0b-historical-version-bindings.md"
K106 = "kb/K106-2026-12-20-sumo-r5-offline-diagnostics.md"
LEDGER = "experiments/seesaw-rl-2026-12-19/K92-version-binding-2026-12-20.json"
SNAP = "experiments/seesaw-rl-2026-12-19/RESULTS.pre-p15-append.sha964da850.md"
P0B_PY = "experiments/seesaw-rl-2026-12-19/p0b_version_binding.py"
DIAG_JSON = "experiments/sumo-2026-12-20/diagnostics/R5-offline-diagnostics.json"
DIAG_MD = "experiments/sumo-2026-12-20/diagnostics/R5-offline-diagnostics.md"
DIAG_PY = "experiments/sumo-2026-12-20/diagnostics/r5_offline_diagnostics.py"
CHAL = "experiments/sumo-2026-12-20/diagnostics/sumo_challenge_v3_official.json"
K104 = "kb/K104-2026-12-20-sumo-r5-closeout.md"
SUMORES = "experiments/sumo-2026-12-20/RESULTS.md"
K103 = "kb/K103-2026-12-20-sprint-p15-official-1.md"


def sha(p):
    return hashlib.sha256((ROOT / p).read_bytes()).hexdigest()


def ref(p, note=None):
    o = {"kind": "REPOSITORY_FILE", "path": p, "sha256": sha(p), "verification": "VERIFIED"}
    if note:
        o["note"] = note
    return o


def base(eid, typ, label, refs, data):
    return {"id": eid, "type": typ, "schema_version": "0.2.0", "label": label,
            "recorded_at": NOW, "created_by": "agent", "origin": "CAMPAIGN",
            "source_refs": refs, "data": data}


ents = [
    base("ART:K105-2026-12-20-p0b-version-bindings", "EvidenceArtifact",
         "raw evidence: K105 - P0b historical version bindings (20 K92 RESULTS drifts -> reconstructed snapshot; 9 K103/K104 drifts -> git commits)",
         [ref(K105), ref(LEDGER), ref(SNAP), ref(P0B_PY)],
         {"path": K105, "sha256": sha(K105), "verification": "VERIFIED",
          "verification_note": "reconstruction sha256==recorded 964da850; git blobs recomputed per commit"}),
    base("ART:p0b-results-pre-p15-snapshot-2026-12-20", "EvidenceArtifact",
         "reconstructed historical snapshot: experiments/seesaw-rl-2026-12-19/RESULTS.md pre-p15-append bytes (sha 964da850...)",
         [ref(SNAP), ref(P0B_PY), ref(LEDGER)],
         {"path": SNAP, "sha256": sha(SNAP), "verification": "VERIFIED",
          "verification_note": "sha256(snapshot) == 964da8505350... == recorded sha of 20 K92 entities; reconstruction = current RESULTS.md[0:33436] before '## KB 登记（2026-12-20）' minus one newline"}),
    base("OBS:sprint:p15-p0b-version-binding-map-2026-12-20", "Observation",
         "P0b version-binding map: 20 K92 entities (21 fields) -> snapshot sha 964da850; 9 fresh K103/K104 entities (11 fields) -> git commits 6ac2a18/6087cd0/8cf65e0/94ccf6b; no bulk hash replacement",
         [ref(K105), ref(LEDGER), ref(SNAP)],
         {"statement": "P0b (SPRINT-P15-CLOSE-1 REQUIRED, OPEN_INTEGRITY_DEBT): (A) 20 K92 entities / 21 stored sha fields reference experiments/seesaw-rl-2026-12-19/RESULTS.md at sha 964da850..., which is not a git blob (first commit 4d89bf0 already holds the 35385-byte 8314bd3b... file); reconstructed by content-anchored truncation current[0:33436] -> sha256 == 964da850..., stored as RESULTS.pre-p15-append.sha964da850.md. (B) 9 fresh K103/K104 entities / 11 stored sha fields recorded K103/K104/sumo-RESULTS at 6ac2a18 bytes; each old sha binds to a git commit blob (6ac2a18 e778f5f7/f15194b0/0074b454; 6087cd0 398aa5b0; 8cf65e0 86fc888a/bcb82f0d/3858e36b; 94ccf6b f43b47ec current). Old hashes left in place (not bulk-replaced); fresh entities re-anchored to current bytes.",
          "observed_at": NOW, "source_refs": [K105, LEDGER, SNAP],
          "counts": {"A_entities": 20, "A_stored_fields": 21, "B_entities": 9, "B_stored_fields": 11}}),
    base("CLM:sprint:p15-p0b-integrity-debt-closed-2026-12-20", "Claim",
         "P0b remediation complete: every historical evidence-ref hash drift is bound to verifiable historical bytes (snapshot or git commit); no bulk hash replacement performed",
         [ref(K105), ref(LEDGER), ref(SNAP)],
         {"statement": "All historical reference drifts listed in OBS:sprint:p15-open-integrity-debt-2026-12-20 and OBS:sprint:p15-k103-version-binding-2026-12-20 are now bound to independently verifiable historical bytes: 21 stored fields across 20 K92 entities -> reconstructed snapshot sha 964da850... (recomputed); 11 stored fields across 9 fresh entities -> git blob commits. Old entity sha fields remain unchanged, so refresh_refs still reports the 20 K92 RESULTS.md refs as drifted; the binding ledger maps each old sha to historical bytes. Verdict NOT_EVALUABLE / training-chain statuses unchanged.",
          "scope": "KB history drift remediation only; sprint p15 and sumo R5 closeouts unaffected",
          "evidence_level": "MEASURED",
          "limitations": "external observers must consult the ledger for drift-vs-bound mapping; refresh_refs --dry still reports the 20 unfixed old refs by design"}),
    base("ART:K106-2026-12-20-sumo-r5-offline-diagnostics", "EvidenceArtifact",
         "raw evidence: K106 - Sumo HE R5 existing-artifact offline diagnostics (SUMO-R5-CLOSE-1 §5.2)",
         [ref(K106), ref(DIAG_JSON), ref(DIAG_MD), ref(DIAG_PY)],
         {"path": K106, "sha256": sha(K106), "verification": "VERIFIED",
          "verification_note": "zero training/simulation/submission; verdict NOT_EVALUABLE unchanged"}),
    base("ART:r5-offline-diagnostics-json-2026-12-20", "EvidenceArtifact",
         "R5 offline diagnostics machine-readable output (deterministic; rng seed 20261220)",
         [ref(DIAG_JSON), ref(DIAG_PY)],
         {"path": DIAG_JSON, "sha256": sha(DIAG_JSON), "verification": "VERIFIED"}),
    base("ART:r5-offline-diagnostics-md-2026-12-20", "EvidenceArtifact",
         "R5 offline diagnostics human-readable report",
         [ref(DIAG_MD), ref(DIAG_PY)],
         {"path": DIAG_MD, "sha256": sha(DIAG_MD), "verification": "VERIFIED"}),
    base("ART:r5-offline-diagnostics-script-2026-12-20", "EvidenceArtifact",
         "R5 offline diagnostics generator script (read-only over existing artifacts)",
         [ref(DIAG_PY)],
         {"path": DIAG_PY, "sha256": sha(DIAG_PY), "verification": "VERIFIED"}),
    base("ART:sumo-challenge-v3-official-snapshot-2026-12-20", "EvidenceArtifact",
         "official sumo challenge v3 JSON snapshot (CLI get-challenge sumo --json)",
         [ref(CHAL)],
         {"path": CHAL, "sha256": sha(CHAL), "verification": "VERIFIED",
          "verification_note": "sumo v3; what_counts and example ring formula 0.5 - 0.04 * max(t - 15, 0)"}),
    base("OBS:sumo:r5-anomaly-ordinal-errata-2026-12-20", "Observation",
         "Sumo R5 OPEN-03 errata: anomaly numbers 39/41/48/28 are episode ordinals, actual seeds 151/152/156/146 (all within 132-167); mislabel only",
         [ref(DIAG_JSON), ref(K106), ref(K104)],
         {"statement": "selection_outcome.json and selection_derived.json list parser anomalies as 'seeds 39/41/48' (CTRL.final hard) and 'seed 28' (R1.final hard). These are episode ordinals (0..71). Actual seeds: ord 39=151 (swapped true), 41=152 (true), 48=156 (false), 28=146 (false); all in the frozen SELECTION pool 132-167; all 14 anomalies across camper/hard/h2h and all arms have actual seeds within 132-167. Counts per arm unchanged (CTRL.final hard 3, R1.final hard 1). Frozen contract files keep original wording; K104 §8 and sumo RESULTS.md §7 add errata.",
          "observed_at": NOW, "source_refs": [DIAG_JSON, K106, K104]}),
    base("OBS:sumo:r5-open02-red-zone-semantics-2026-12-20", "Observation",
         "Sumo R5 OPEN-02 semantic finding: official sumo v3 allows red_zone end at any t in (15,20]; frozen parser 'non-timeout t>=19.5 -> anomaly' is an over-strict reverse implication; verdict stays NOT_EVALUABLE",
         [ref(DIAG_JSON), ref(CHAL), ref(K106)],
         {"statement": "Official sumo v3 rules (challenge JSON what_counts; CLI bundle chunk-A3CEHNGJ.js ringRadiusAt L8089, redFrom L8799, red_zone condition L8959; TICKS_PER_S=50 L665) shrink the safe ring 0.5 m -> 0.3 m over t=15..20 s and declare red_zone at any t > 15 s with body centre outside current radius (legal at t in [19.5, 20], including t=20.0). Corpus: 69 red_zone ends across SELECTION panels, t in [15.02, 20.0], 13 with t>=19.5. Trajectory cross-check: for the 4 hard anomalies the loser's centre first exceeds the official current ring radius exactly at recorded end.t. Therefore the frozen parser rule (reason != timeout AND t >= 19.5 -> anomaly) rests on the false reverse implication t>=19.5 => timeout. Per SUMO-R5-CLOSE-1 / OPEN-02: anomalies are NOT deleted, pair remains INVALID, research verdict remains NOT_EVALUABLE.",
          "observed_at": NOW, "source_refs": [DIAG_JSON, CHAL, K106]}),
    base("OBS:sumo:r5-v52-offline-diagnostics-2026-12-20", "Observation",
         "Sumo R5 §5.2 offline diagnostics: camper CTRL->R1 matrix (W->D 17 / W->L 17 of 50 wins), R1 timeout ends 67/72, trajectory push/home/delta-d, dual-axis curves, seed bootstrap R1-CTRL CI [-56,-8]",
         [ref(DIAG_JSON), ref(DIAG_MD), ref(K106)],
         {"statement": "Existing-artifact offline diagnostics (zero training/simulation/submission): camper CTRL.final->R1.final transition W->W 16, W->D 17, W->L 17, D->W 5, D->D 3, D->L 1, L->W 5, L->D 5, L->L 3 (hp 109->77, -32); end buckets R1 timeout ends 67/72 (own timeout losses 18 vs 9) own falls 13->6; trajectories (official DUCKTRJ2, row r=t*50, paired 72 rounds) own push seconds 3.30->6.07, home 4.78->2.90, end d_centre 0.218->0.096, end delta_d -0.141->+0.007 (camper; hard similar); training curves CTRL best 0.9336@21.25M steps/2708.6 s vs R1 best 0.8242@19.51M/2834.3 s, equal-wall-clock 3600 s CTRL 0.9143 vs R1 0.7428; camper valid-panel seed bootstrap (10k, rng 20261220) R1-CTRL -32 hp CI [-56,-8], CTRL-ba60 +12 CI [-8,+32].",
          "observed_at": NOW, "source_refs": [DIAG_JSON, DIAG_MD, K106]}),
    base("CLM:sumo:r5-offline-diagnostics-2026-12-20", "Claim",
         "Sumo R5 offline diagnostics complete without changing the frozen NOT_EVALUABLE verdict: OPEN-03 mislabel corrected, OPEN-02 parser over-strictness documented, descriptive results show R1 more conservative (fewer falls, more timeouts, more centre-distance advantage at end) but far fewer wins",
         [ref(K106), ref(DIAG_JSON), ref(DIAG_MD)],
         {"statement": "Under SUMO-R5-CLOSE-1 §5.2, existing-artifact diagnostics resolved OPEN-03 (ordinals not seeds; all actual seeds in 132-167) and documented OPEN-02 (official rule permits late red_zone; parser reverse implication over-strict; verdict NOT_EVALUABLE retained). Descriptive mechanism-compatible findings: R1 camper 26-21-25 vs CTRL 50-13-9, 6 vs 13 own falls, timeout ends 67 vs 31, own push seconds 6.07 vs 3.30, end d_centre 0.096 vs 0.218, end delta_d +0.007 vs -0.141. Mechanism causality (OPEN-01 raw push forward command) still untested; R6 requires new hypothesis + new prereg + new authorization (verdict §5.3).",
          "scope": "Sumo HE R5, SELECTION panels seeds 132-167 (sumo v3), existing trajectories/curves only",
          "evidence_level": "MEASURED",
          "limitations": "descriptive finite-panel analysis; single training seed; no FINAL consumption; no new simulation; does not change NOT_EVALUABLE; ba60 camper comparisons are descriptive (2 parser anomalies on ba60 camper)."}),
]

rels = [
    {"from": "ART:K105-2026-12-20-p0b-version-bindings", "relation": "SUPPORTS", "to": "OBS:sprint:p15-p0b-version-binding-map-2026-12-20"},
    {"from": "ART:K105-2026-12-20-p0b-version-bindings", "relation": "SUPPORTS", "to": "CLM:sprint:p15-p0b-integrity-debt-closed-2026-12-20"},
    {"from": "ART:p0b-results-pre-p15-snapshot-2026-12-20", "relation": "SUPPORTS", "to": "OBS:sprint:p15-p0b-version-binding-map-2026-12-20"},
    {"from": "OBS:sprint:p15-p0b-version-binding-map-2026-12-20", "relation": "REVISES", "to": "OBS:sprint:p15-open-integrity-debt-2026-12-20"},
    {"from": "CLM:sprint:p15-p0b-integrity-debt-closed-2026-12-20", "relation": "REVISES", "to": "OBS:sprint:p15-open-integrity-debt-2026-12-20"},
    {"from": "ART:K106-2026-12-20-sumo-r5-offline-diagnostics", "relation": "SUPPORTS", "to": "OBS:sumo:r5-v52-offline-diagnostics-2026-12-20"},
    {"from": "ART:K106-2026-12-20-sumo-r5-offline-diagnostics", "relation": "SUPPORTS", "to": "OBS:sumo:r5-anomaly-ordinal-errata-2026-12-20"},
    {"from": "ART:K106-2026-12-20-sumo-r5-offline-diagnostics", "relation": "SUPPORTS", "to": "OBS:sumo:r5-open02-red-zone-semantics-2026-12-20"},
    {"from": "ART:K106-2026-12-20-sumo-r5-offline-diagnostics", "relation": "SUPPORTS", "to": "CLM:sumo:r5-offline-diagnostics-2026-12-20"},
    {"from": "ART:r5-offline-diagnostics-json-2026-12-20", "relation": "SUPPORTS", "to": "OBS:sumo:r5-v52-offline-diagnostics-2026-12-20"},
    {"from": "ART:r5-offline-diagnostics-json-2026-12-20", "relation": "SUPPORTS", "to": "CLM:sumo:r5-offline-diagnostics-2026-12-20"},
    {"from": "ART:sumo-challenge-v3-official-snapshot-2026-12-20", "relation": "SUPPORTS", "to": "OBS:sumo:r5-open02-red-zone-semantics-2026-12-20"},
    {"from": "OBS:sumo:r5-anomaly-ordinal-errata-2026-12-20", "relation": "REVISES", "to": "OBS:sumo:r5-selection-outcome-2026-12-20"},
    {"from": "OBS:sumo:r5-anomaly-ordinal-errata-2026-12-20", "relation": "REVISES", "to": "CLM:sumo:r5-research-not-evaluable-2026-12-20"},
    {"from": "OBS:sumo:r5-open02-red-zone-semantics-2026-12-20", "relation": "REVISES", "to": "CLM:sumo:r5-research-not-evaluable-2026-12-20"},
    {"from": "CLM:sumo:r5-offline-diagnostics-2026-12-20", "relation": "SUPPORTS", "to": "CLM:sumo:r5-research-not-evaluable-2026-12-20"},
    {"from": "CLM:sumo:r5-offline-diagnostics-2026-12-20", "relation": "EVALUATED_ON", "to": "TASK:duckbench:sumo:v3"},
]

# fresh entities whose refs point at K104 / sumo RESULTS (edited by OPEN-02/03 errata) -> re-anchor
REANCHOR = {
    "ART:K104-2026-12-20-sumo-r5-closeout",
    "ART:sumo-r5-closeout-gpt-verdict-raw-2026-12-20",
    "CLM:sumo:r5-gpt-verdict-close-with-open-hypothesis-2026-12-20",
    "OBS:sumo:r5-verdict-revision-2026-12-20",
    "OBS:sumo:r5-selection-outcome-2026-12-20",
    "CLM:sumo:r5-research-not-evaluable-2026-12-20",
    "OBS:sprint:p15-k103-version-binding-2026-12-20",
    "ART:K104-2026-12-20-sumo-r5-closeout",
}
CUR = {K104: sha(K104), SUMORES: sha(SUMORES), K103: sha(K103)}


def reanchor():
    kp = KB / "knowledge.jsonl"
    lines = kp.read_text(encoding="utf-8").splitlines()
    changed = 0
    out = []
    for line in lines:
        if not line.strip():
            continue
        if '"id"' in line[:80]:
            eid = json.loads(line).get("id")
            if eid in REANCHOR:
                d = json.loads(line)
                touched = False
                for r in d.get("source_refs") or []:
                    if isinstance(r, dict) and r.get("path") in CUR and r.get("sha256") != CUR[r["path"]]:
                        r["sha256"] = CUR[r["path"]]
                        r["verification"] = "VERIFIED"
                        touched = True
                dp = d.get("data") or {}
                if d.get("type") == "EvidenceArtifact" and dp.get("path") in CUR and dp.get("sha256") != CUR[dp["path"]]:
                    dp["sha256"] = CUR[dp["path"]]
                    dp["verification"] = "VERIFIED"
                    touched = True
                if touched:
                    out.append(json.dumps(d, ensure_ascii=False))
                    changed += 1
                    continue
        out.append(line)
    if changed:
        kp.write_text("\n".join(out) + "\n", encoding="utf-8")
    return changed


def main():
    ids = set()
    for name in ("domain", "assets", "experiments", "evaluations", "knowledge", "learning"):
        p = KB / f"{name}.jsonl"
        if p.exists():
            with open(p, "rb") as fh:
                for raw in fh:
                    if b'"id"' in raw[:40]:
                        try:
                            ids.add(factlayer.loads_line(raw)["id"])
                        except Exception:
                            pass
    miss = [e for e in ents if e["id"] not in ids]
    with open(KB / "knowledge.jsonl", "a", encoding="utf-8") as fh:
        for e in miss:
            fh.write(json.dumps(e, ensure_ascii=False) + "\n")
    rp = KB / "relations.jsonl"
    lines = rp.read_text().splitlines()
    seen = {(json.loads(l)["from"], json.loads(l)["relation"], json.loads(l)["to"]) for l in lines if l.strip()}
    added = 0
    for r in rels:
        k = (r["from"], r["relation"], r["to"])
        if k not in seen:
            lines.append(json.dumps(r, ensure_ascii=False))
            seen.add(k)
            added += 1
    rp.write_text("\n".join(lines) + "\n")
    ch = reanchor()
    print("appended", len(miss), "entities, +", added, "relations, re-anchored", ch, "fresh entities")
    print("current hashes: K104", CUR[K104][:12], "SUMO", CUR[SUMORES][:12], "K103", CUR[K103][:12])


if __name__ == "__main__":
    main()
