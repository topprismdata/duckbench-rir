#!/usr/bin/env python3
"""Register the R5 round-closeout verdict (GPT) and our disposition of it.

Idempotent. Digests are computed from the real bytes at run time.

Policy notes (kb/SOP-round-close-gpt-2026-12-12.md §3, policy DEC:KB-POLICY-01):
  * the GPT verdict is an EXTERNAL artifact with evidence level CROSS_MODEL_CHALLENGED -
    a method review by another model, not an independent experimental measurement;
  * a claim taken from that verdict carries the ORIGINAL TEXT under kb/external/ and a
    YIELDS_KNOWLEDGE edge from the LearningResource that holds it (R9);
  * our own settlement of the verdict (the tier table, the governance disposition and
    the next-step list) is a separate OBS, sourced to both the verdict and our own
    measurement artifacts.
"""
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
KB = ROOT / "kb" / "data"
NOW = "2026-12-13T10:05:00Z"

VERDICT_MD = "duck-rl/docs/sprint-r5-closeout-gpt-verdict-v1-2026-12-13.md"
VERDICT_TXT = "duck-rl/docs/sprint-r5-closeout-gpt-verdict-v1-2026-12-13.raw.txt"
VERDICT_EXT = "kb/external/sprint-r5-closeout-gpt-verdict-v1.raw.md"
PKT = "duck-rl/docs/sprint-r5-closeout-gpt-consult-packet-v1-2026-12-12.md"
EV = "duck-rl/kb/evidence/a2r-assembly-2026-12-13"
V6 = "experiments/sprint-r6-v6-freeze-2026-12-13"


def sha(path: str) -> str:
    p = ROOT / path
    if not p.exists():
        raise SystemExit(f"missing artifact, refusing to register: {path}")
    return hashlib.sha256(p.read_bytes()).hexdigest()


def ref(path: str, note: str | None = None) -> dict:
    r = {"kind": "REPOSITORY_FILE", "path": path, "sha256": sha(path), "verification": "VERIFIED"}
    if note:
        r["note"] = note
    return r


# ------------------------------------------------------------------ the verdict

art_verdict = {
    "id": "ART:sprint-gpt-r5-closeout-review-v1-2026-12-13",
    "type": "EvidenceArtifact", "schema_version": "0.2.0",
    "label": "raw evidence: the R5 round-closeout review verdict (GPT, verbatim)",
    "recorded_at": NOW, "created_by": "agent",
    "origin": "EXTERNAL",
    "source_refs": [
        ref(VERDICT_MD),
        ref(VERDICT_TXT, "the raw text of the same verdict"),
        ref(VERDICT_EXT, "the same verbatim text under kb/external/, required by policy DEC:KB-POLICY-01 for advice-derived claims"),
    ],
    "data": {"path": VERDICT_MD, "sha256": sha(VERDICT_MD), "verification": "VERIFIED",
             "evidence_level": "CROSS_MODEL_CHALLENGED",
             "verification_note": ("verbatim GPT verdict text; registered as EXTERNAL per "
                                   "kb/SOP-round-close-gpt-2026-12-12.md §3. GPT is a method review, not an "
                                   "independent experimental evidence source. The reply was obtained in a "
                                   "temporary chat session on the user's logged-in account, is echoed verbatim "
                                   "and opens with the requested marker R5CLOSE-1.")},
}

lr_verdict = {
    "id": "LR:sprint-r5-closeout-gpt-verdict-v1",
    "type": "LearningResource", "schema_version": "0.2.0",
    "label": "R5 round-closeout review verdict (GPT, verbatim text)",
    "recorded_at": NOW, "created_by": "agent", "origin": "EXTERNAL",
    "source_refs": [ref(VERDICT_EXT)],
    "data": {"resource_kind": "GPT_VERDICT_TEXT", "artifact_ref": VERDICT_EXT, "version": "v1"},
}

clm_verdict = {
    "id": "CLM:sprint:r5-closeout-final-verdict",
    "type": "Claim", "schema_version": "0.2.0",
    "label": "R5 round-closeout ruling (GPT): close with an open hypothesis; the 38 ms attribution stays retracted; A2R's pre-registered gate is not confirmed; the new-donor and two-instance lines go with gates",
    "recorded_at": NOW, "created_by": "agent", "origin": "CAMPAIGN",
    "source_refs": [
        ref(VERDICT_EXT, "the original text of the advice this claim is taken from"),
        ref(VERDICT_MD),
        ref(PKT, "the consultation packet the verdict answers"),
    ],
    "data": {
        "statement": ("The R5 closeout review returns: overall CLOSE_WITH_OPEN_HYPOTHESIS; the 38 ms instance-switch "
                      "attribution RETRACTED; DG-1's A2R success gate NOT_CONFIRMED; 'the finish segment is learnable' "
                      "SUPPORTED_ON_TESTED_PANEL; 'the finish segment can close the champion gap' NOT_ESTABLISHED; '18 ms "
                      "is the A2R ceiling' NOT_ESTABLISHED; unconditional extra A2R dose HOLD; zero-training transfer check "
                      "GO; DG-14's current search protocol CLOSED_NEGATIVE_AT_BUDGET; new-donor and two-instance specialised "
                      "assemblies GO_WITH_GATES; three-or-more-instance training and confirmation-band spend HOLD; the A2R "
                      "launch authorisation FAIL. Strategic order given as: new donor > two-instance specialised assembly > "
                      "conditional A2R distribution redesign > more dose on the old recipe > the closed DG-14 search."),
        "scope": ("Sprint R6 round closeout: the A2R (DG-1) arm and the DG-14 black-box ES arm on the comparison band 8-39 "
                  "and the search band 32-63; the confirmation band 2002-2385 stays untouched"),
        "evidence_level": "CROSS_MODEL_CHALLENGED",
        "origin": "EXTERNAL_ADVICE",
        "limitations": ("a method review by another model, not an independent measurement; the falls count moved 18 -> 23 "
                        "while both arms finished 32/32, so the review asks for a finish-window event distribution before "
                        "any stability claim; the review also does not accept an unconditional 'the technical validity is "
                        "unaffected' wording and splits the run into technical usability (USABLE_WITH_DISCLOSURE), launch "
                        "protocol compliance (FAIL), retroactive authorisation (NOT PERMITTED) and the next-round admission "
                        "rule (prior authorisation required)"),
    },
}

obs_disposition = {
    "id": "OBS:sprint:r5-closeout-disposition",
    "type": "Observation", "schema_version": "0.2.0",
    "label": "our settlement of the R5 closeout verdict: what we accept, what we register as failures, and what runs next",
    "recorded_at": NOW, "created_by": "agent", "origin": "CAMPAIGN",
    "source_refs": [
        ref(VERDICT_MD), ref(PKT), ref(f"{EV}/verdict_prereg.txt"), ref(f"{V6}/decision.json"),
    ],
    "data": {
        "statement": ("We accept the verdict's reading of our own measurements: the 38 ms attribution stays retracted, the "
                      "A2R arm is NOT_CONFIRMED against its pre-registered gate (+18.0 ms measured, CI [+17.7, +23.3] ms), "
                      "the finish-segment learnability is supported only on the tested panel, and DG-14 is closed negative at "
                      "budget. We also accept the stricter governance disposition: the r6_a2r run is technically usable with "
                      "disclosure, its launch protocol compliance is FAIL, retroactive authorisation is NOT PERMITTED, and any "
                      "future training requires prior authorisation. Open items carried forward: a zero-training transfer check "
                      "for the 18 ms effect, a finish-window event distribution for the falls change (18 -> 23), the new-donor "
                      "line with gates, and the two-instance specialised assembly with gates. The confirmation band 2002-2385 "
                      "stays untouched."),
        "observed_at": NOW,
        "source_refs": [VERDICT_MD, f"{EV}/verdict_prereg.txt"],
    },
}


def upsert(path: Path, records: list[dict]) -> None:
    existing = [json.loads(l) for l in path.read_text().splitlines() if l.strip()] if path.exists() else []
    by_id = {r["id"]: r for r in existing}
    for r in records:
        by_id[r["id"]] = r
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        for r in by_id.values():
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")
    print(f"{path.name}: {len(existing)} -> {len(by_id)} records")


def upsert_relations(records: list[dict]) -> None:
    path = KB / "relations.jsonl"
    existing = [json.loads(l) for l in path.read_text().splitlines() if l.strip()] if path.exists() else []
    seen = {(r["from"], r["relation"], r["to"]) for r in existing}
    added = 0
    for r in records:
        key = (r["from"], r["relation"], r["to"])
        if key not in seen:
            existing.append(r)
            seen.add(key)
            added += 1
    with open(path, "w", encoding="utf-8") as fh:
        for r in existing:
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")
    print(f"relations.jsonl: +{added} (total {len(existing)})")


def add_verdict_ref_to_hyp() -> None:
    """Cite the verdict from the open hypothesis and correct a stale 'untested' status.

    The hypothesis is NOT closed: the round closes with it open (CLOSE_WITH_OPEN_HYPOTHESIS).
    """
    path = KB / "knowledge.jsonl"
    rows = [json.loads(l) for l in path.read_text().splitlines() if l.strip()]
    for r in rows:
        if r["id"] != "HYP:sprint:finish-phase-speed-hold":
            continue
        refs = r.setdefault("source_refs", [])
        if not any(s.get("path") == VERDICT_MD for s in refs):
            refs.append(ref(VERDICT_MD, "the round-closeout verdict that leaves this hypothesis open "
                                         "(supported on the tested panel, not closed)"))
        data = r.setdefault("data", {})
        data["status"] = "SUPPORTED_ON_TESTED_PANEL_OPEN"
        data.setdefault("status_note", ("the R5 closeout review (2026-12-13) supports the hypothesis on the tested "
                                        "comparison band only; it is not closed, and the arm's pre-registered success "
                                        "gate was not met (+18.0 ms against a 20 ms gate)"))
        print("HYP status set to SUPPORTED_ON_TESTED_PANEL_OPEN (still open)")
    with open(path, "w", encoding="utf-8") as fh:
        for r in rows:
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")


def main() -> None:
    upsert(KB / "knowledge.jsonl", [art_verdict, lr_verdict, clm_verdict, obs_disposition])
    add_verdict_ref_to_hyp()
    upsert_relations([
        {"from": "LR:sprint-r5-closeout-gpt-verdict-v1", "relation": "YIELDS_KNOWLEDGE", "to": "CLM:sprint:r5-closeout-final-verdict"},
        {"from": "ART:sprint-gpt-r5-closeout-review-v1-2026-12-13", "relation": "SUPPORTS", "to": "OBS:sprint:r5-closeout-disposition"},
        {"from": "CLM:sprint:r5-closeout-final-verdict", "relation": "SUPPORTS", "to": "ART:sprint-r6-a2r-assembly-2026-12-13"},
        {"from": "OBS:sprint:r5-closeout-disposition", "relation": "SUPPORTS", "to": "CLM:sprint:r5-closeout-final-verdict"},
        {"from": "OBS:sprint:r5-closeout-disposition", "relation": "REVISES", "to": "OBS:sprint:r6-p1-authorisation-gap"},
        {"from": "OBS:sprint:r5-closeout-disposition", "relation": "SUPPORTS", "to": "HYP:sprint:finish-phase-speed-hold"},
    ])
    print("registered")


if __name__ == "__main__":
    main()
