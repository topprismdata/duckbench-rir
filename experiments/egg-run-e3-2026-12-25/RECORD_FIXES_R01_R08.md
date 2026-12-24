# E3 record fixes E3-R01..R08 (from EGG-RUN-E0-E2-CLOSE-1, 2026-12-25)

Corrections only; no re-run of E0-E2, frozen verdicts unchanged.

## E3-R01 (P1) equivalence matrix with field evidence
| config | go.feed.vx | submission.moves[0].command.go.vx | effective vx | traj sha vs base |
|---|---:|---:|---:|---|
| base feed038 (`experiments/egg-run-2026-12-24/candidates/feed038`) | 0.38 | 0.45 | 0.38 | — (32/32 source) |
| EQ-01 `E0/eq-nofeed-cmd038` | absent | 0.38 | 0.38 | 32/32 identical |
| EQ-02 `E0/eq-feed038-cmd0.30` | 0.38 | 0.30 | 0.38 (feed authoritative) | 32/32 identical |
| EQ-03 `E0/eq-feed038-cmd0.65` | 0.38 | 0.65 | 0.38 (feed authoritative) | 32/32 identical |
| NC-01 vx030 E1 vs vx038 E1 (128 ep) | 0.30 vs 0.38 | 0.45 both | 0.30 vs 0.38 | 0/128 identical |
| NC-02 vx042 E1 vs vx038 E1 (128 ep) | 0.42 vs 0.38 | 0.45 both | 0.42 vs 0.38 | 0/128 identical |
Evidence: field values dumped from `program.json`/`submission.json`; hashes from `E0/e0_4_equivalence.json`; negatives from `E1/e1_run_log.json` `traj_sha256`.
The prose "vs feed-fixed 0.30/0.65" was a mislabel — it means feed fixed 0.38, command varied.

## E3-R02 (P1) competing events vs administrative censoring
- Terminal events are competing: E2 CONFIRMATION vx042 256 ep = 195 finished_first (177 ≤4.65 + 18 late) + 61 cracked; ref = 232 finished_first (73 ≤4.65 + 159 late) + 24 cracked. No separate administrative timeout in CONFIRMATION; "censored_finish" count equals egg cracks exactly (61/24).
- E1 DISCOVERY closures (128 ep/arm): finished_first + cracked + timeout_both_lose: vx030 125/3/0; vx034 126/2/0; vx036 119/9/0; vx038 114/14/0; vx040 110/16/2; vx042 102/23/3; vx044 92/36/0; vx046 91/36/1; vx048 69/58/1; vx052 41/86/1; dyn 117/11/0.
- Naming contract going forward: `terminal_event ∈ {FINISH_INTACT, EGG_CRACK, TIMEOUT_BOTH_LOSE}`; cracked is a competing failure counted 0 in S(τ), not right-censoring.

## E3-R03 (P2) t25 share and -0.012 wording
- `t25_change_share = (1.50-1.42)/(5.08-4.70) = 0.2105` (DISCOVERY vx030→vx038 median segment-time change share), NOT t25/tfinish.
- CONFIRMATION `-0.0123` is paired seed mean difference of t25 (candidate mean 1.4131 vs ref 1.4254), not difference of rounded medians.

## E3-R04 (P2) Pareto definition
YAML: `objectives: [maximize_S_4.65, maximize_finish_by_deadline, minimize_egg_crack_rate]; dominance: weak_all_strict_at_least_one; comparison_values: unrounded; scope: DISCOVERY_ONLY; uncertainty_adjusted: false`.

## E3-R05 (P2) H-E01 split
Original pre-registered H-E01 (fbd as operationalization) stays NOT SUPPORTED. Register: H-E01a HIGHER_VX_IMPROVES_S_TAU SUPPORTED (vx042 S(4.65) 0.703 vs 0.289); H-E01b higher vx improves final finish rate NOT SUPPORTED; H-E01c free improvement NOT SUPPORTED; H-E01d fixed model has exploitable competitive speed potential OPEN.

## E3-R06 (P2) H-E02 split
Original H-E02 NOT SUPPORTED as stated (non-monotone 0.30→0.34 dip). Register H-E05a..d as E3-A/B hypotheses; no re-labeling.

## E3-R07 (P2) dyn vs vx036 wording
DISCOVERY: dyn fbd 0.914 vs vx036 0.930 (not equal); S(4.65) 0.289 vs 0.039; crack 0.086 vs 0.070. "closest-to-dyn fbd" = vx036.

## E3-R08 (P2) 3×3 paired migration (CONFIRMATION 5128-5255, 256 paired episodes)
rows=ref feed038 {S≤4.65, late, crack}, cols=vx042:
| ref \ vx042 | S | late | crack |
|---|---:|---:|---:|
| S (73) | 58 | 3 | 12 |
| late (159) | 109 | 12 | 38 |
| crack (24) | 10 | 3 | 11 |
Marginals: vx042 S 177 / late 18 / crack 61; ref 73 / 159 / 24. Matches GPT's反推 integer counts (177/73/61/24).
Secondary paired CIs (seed bootstrap): fbd −0.1445 [−0.1992,−0.0898]; crack +0.1445 [+0.0898,+0.1992]; t25 −0.0123 [−0.0143,−0.0103]; egg_off p95 +0.0132 [+0.0073,+0.0194].
