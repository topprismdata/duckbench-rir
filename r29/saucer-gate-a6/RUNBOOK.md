# Saucer a6 post-training runbook (r37_saucer_a6)

Pre-registered 2026-12-08 (r29/decisions.tsv). Gate method = K43 paired bootstrap,
script `duck-rl/tools/gate_saucer_paired.py` (validated: positive control reproduces
K43 S/HF CIs; negative control FAILs). Baselines frozen in `baseline/` (SHA256SUMS).

**Do NOT run any of this while training is alive** (训练期间不另起仿真). The watcher
fires on status.json state != running; only then proceed.

## 0. Confirm training ended and export exists

```bash
cd ~/1-Projects/duckbench-rir/duck-rl
cat home/runs/r37_saucer_a6/status.json          # state: done/stopped (not running/crashed)
tail -2 home/runs/r37_saucer_a6/train.log        # last line "[duck-rl] exit <code>"
ls submissions/r37_saucer_a6/                    # submission.json + policy.mlp.* + last.pt must exist
```

If state is `crashed` or the export is missing: STOP, read train.log error, do not gate.

## 1. Did a6 beat the inherited floor? (in-loop TS, seeds 100-115)

```bash
grep "TS eval" home/runs/r37_saucer_a6/train.log | grep -oE "best 8 of 16 [0-9.]+ rpm" | sort -t' ' -k5 -rn | head -1
```

Floor = 65.402 (a5 whole-run best, inherited into a6 run-best as `ckpt-247939072`). The
in-loop best is a necessary condition, but the decisive check is the **exported artifact
identity**: if session 5 never beat the floor, the export is a copy of the inherited a5
artifact, and gating/submitting it would be re-submitting the same工件 (PLAN P0 forbids).
Verify before any gate/eval:

```bash
python3 -c "
import json
a6=json.load(open('submissions/r37_saucer_a6/policy.mlp.json'))
A5='f7fd7fc8c424e26520314665752cb7ec3a7389b534b4456b43e1b9028c2b9777'
src=a6['source_onnx_sha256']
print('export source:', a6['meta']['source'])
print('STOP: identical to a5 export (inherited artifact, no new工件)' if src==A5 else 'OK: new session-5工件, proceed')
"
```

Only proceed if the export source is a session-5 checkpoint (steps > 304,545,792) AND
`source_onnx_sha256` differs from the a5 export above.

## 2. Official eval on both frozen pools (writes JSON for the gate)

```bash
export DUCKBENCH_HOME=$PWD/../.duckbench-home
CLI=../sources/dbcli/node_modules/.bin/duckbench
$CLI kit eval --submission submissions/r37_saucer_a6 --seeds "8-39" \
    --out home/evals/saucer-gate-a6/a6_S.json
$CLI kit eval --submission submissions/r37_saucer_a6 --seeds "640-703,768-831" \
    --out home/evals/saucer-gate-a6/a6_HF.json
```

## 3. Gate vs frozen a5 (K43 method; exit 0 = PASS)

```bash
.venv/bin/python tools/gate_saucer_paired.py \
    --candidate home/evals/saucer-gate-a6/a6_S.json \
    --baseline  home/evals/saucer-gate-a6/baseline/a5_S.json  --pool S \
    --json home/evals/saucer-gate-a6/gate-S.json
.venv/bin/python tools/gate_saucer_paired.py \
    --candidate home/evals/saucer-gate-a6/a6_HF.json \
    --baseline  home/evals/saucer-gate-a6/baseline/a5_HF.json --pool HF \
    --json home/evals/saucer-gate-a6/gate-HF.json
```

Gate = best_half delta >= 0.10 rpm AND paired-bootstrap 95% CI lower > 0, on BOTH pools.
Mean/median deltas reported but the pre-registered decision is best_half + CI.

## 4. Decision (pre-registered)

- Both pools PASS **and** a6 official best_half >= current board leader (quacker-yyc 65.45,
  attempt wo3irn6n1phs) -> candidate to reclaim #1. Submission is a SEPARATE authorization
  step (consumes daily quota, replaces the entry); report to the user before submitting.
- Either pool FAIL -> a6 does not displace a5; keep a5 (ibsyzm3swq0w) as champion, record
  the negative result, rotate to the next Saucer hypothesis.
- Never re-submit the a5 artifact itself (PLAN P0: 不重新提交相同工件).

## Reference numbers (K43, a5 vs a3 — positive control target)

| pool | a5 best_half | a3 best_half | delta | CI95 | wins |
|------|-------------|-------------|-------|------|------|
| S (8-39) | 65.408 | 62.895 | +2.513 | [2.06, 3.10] | 30/32 |
| HF (640-703,768-831) | 65.437 | 62.765 | +2.672 | [2.53, 2.81] | 122/128 |

Board calibration (advisory 2026-12-08): a5 TS best-8/16 65.402 -> official best-12/24
65.3576, optimism ~0.045 rpm. To clear quacker-yyc 65.45 need official >= ~65.46, i.e.
a6 TS margin over a5 > ~0.15 for confidence. The 0.10 gate is the pre-registered floor,
not the board-clearing bar.
