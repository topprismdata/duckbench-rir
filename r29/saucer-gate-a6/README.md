# Saucer a6 gate evidence (version-controlled backup)

The gate baseline + runbook live at execution time in `duck-rl/home/evals/saucer-gate-a6/`
(gitignored by repo design — `duck-rl/home/` is in .gitignore). That location is one
`git clean -fdx` from loss (the same failure mode that lost K43's /tmp raw evals and forced
reconstruction of gate_saucer_a5.py). This `r29/saucer-gate-a6/` directory is the tracked
backup of record, per the 2026-12-08 advisory.

Contents:
- `baseline/{a3,a5}_{S,HF}.json` — frozen official kit-eval JSONs (K43 pools: S=8-39 best-16,
  HF=640-703,768-831 best-64) + `SHA256SUMS` (self-verify 4/4 OK). These are the frozen
  reference the a6 gate compares against. Regenerable from frozen submissions a5/a3 via
  `duckbench kit eval` if ever lost, but committed here so they are not.
- `RUNBOOK.md` — post-training eval+gate+decision procedure (incl. export-identity guard).
- `positive-control-{S,HF}.json` — validation that gate_saucer_paired.py reproduces K43
  (S delta +2.513 CI[2.05,3.10]; HF +2.672 CI[2.531,2.809]); negative control FAILs; seed
  validation rejects missing/out-of-pool/duplicate/order-mismatch with true exit 1.

Gate script: `duck-rl/tools/gate_saucer_paired.py` (K43 paired-bootstrap method, reconstructed
+ validated; B=20000, BOOT_SEED=42 recorded in output for reproducibility).

a6 attribution caveat (r29/decisions.tsv 2026-12-08T16:31:57Z): a6 code state adds ACT_CLIP=5.0
(general action clamp, kb/K47) vs a5; assessed likely-inert for Saucer, so the a6-vs-a5 gate
comparison stands with that caveat.

## a6 result (r37_saucer_a6, 2026-12-08) — gate PASS, submission pending user auth

Export ckpt-395796480 (sha 14cab44b…, ≠ a5 f7fd7fc8…) = TS best of 144 evals (65.881).
Identity + optimality verified. In-loop TS 65.402 → 65.881 (> inherited floor → new artifact).

Gate (K43 paired bootstrap vs frozen a5; pre-registered best_half Δ≥0.10 + 95% CI lower>0):
- S (8-39):       a6 65.924 vs a5 65.408 · Δ+0.516 · CI[0.156,0.859] · wins 25/32 · PASS
- HF (640-703,768-831): a6 66.003 vs a5 65.437 · Δ+0.566 · CI[0.414,0.717] · wins 97/128 · PASS

Robustness caveat (verified from per-seed distributions, NOT the falls/worst-seed framing):
HF mean Δ = −0.557 (a6 62.537 < a5 63.094). Cause: a6 has more CATASTROPHIC low seeds —
6 below 30 rpm (a5: 4), 9 below 50 (a5: 4), bottom-quartile mean 53.23 vs 57.13 (−3.90).
ABOVE that tail a6 is uniformly better: percentiles 10–100 all +0.40…+0.84, top-half mean
+0.57, median +0.415. (a6 actually has FEWER falls 81 vs 82 and a HIGHER single worst 14.58
vs 14.12 — the regression is a low-score cluster, not extreme-tail falls.) The official
best-12/24 metric truncates the lower tail, so a6's stronger top half sets the score:
est official ~65.87–65.92 (K43 optimism bias ~0.05–0.08) > board leader quacker-yyc 65.45.
K43's fuller gate also wanted mean≥0.10 (HF would fail that line); the pre-registered gate
was best_half+CI only (K53 — no post-hoc goalpost move), so PASS stands. Net: a6 is more
polarized — higher peak, more catastrophic failures; the truncated official metric favors it.

ACT_CLIP confound: a6 code adds ACT_CLIP=5.0 vs a5 (Steps leak kb/K47); assessed inert
(bounded actions, a5 stable without, a6 curve smooth to 65.881@90%). Gate valid with caveat.
