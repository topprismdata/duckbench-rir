# PREREG_E7-CONFIRM (frozen 2026-12-25, after the E7 gate read, before any confirm run)

E7 gate (pool 6639-6702) failed ONLY on the CI-width clause: crack point +0.0078 (within +2 pp) but
paired CI95 upper +0.0234 (> +2 pp) — 1/128 cracks vs 0/128 on a small pool; t_finish −0.2233 s and
S(4.65) +0.1094 both passed. This is a power failure, not a point failure.

## Design (one-shot confirmatory read; E2 SELECTION->CONFIRMATION pattern)
- Candidate: the SAME E7 export (`duck-rl/submissions/egg-e7-vx44-egg3`), no retraining, no edits.
- Pool: 6715-6842 (128 fresh stand-still seeds; grep-checked unused for egg-run before this freeze).
- Control: E5 export (`experiments/egg-run-e5-2026-12-25/arms/e5-train`), same pool.
- Criteria: identical to PREREG_E7 (t_finish <= −0.05 s; S(4.65) point >= −5 pp; crack point <= +2 pp
  AND paired CI95 upper <= +2 pp), bootstrap 10,000, RNG 20261225.
- ONE read: pass -> submit the E7 export; fail -> the vx44+w_egg3 candidate is closed (no further
  re-reads of this candidate; next lever would be a new training arm with a new prereg).
