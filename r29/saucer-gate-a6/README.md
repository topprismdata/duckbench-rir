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
