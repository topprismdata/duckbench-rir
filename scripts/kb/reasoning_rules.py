#!/usr/bin/env python3
"""Graph-reasoning rules (T2): three lessons that lived in prose, now executable.

Each rule is a pure function returning (warning_or_None, detail). Encoded from
KB-registered falsifications:
  R1 pool-class-coverage        <- K75/K77 (pool missing an opponent class => TS overestimates;
                                   fired on ba120, fc1, and the 12-14 round)
  R2 transfer-evidence          <- experiments/sumo-2026-12-14 (v7: local panel gain without
                                   board-side evidence failed 1-5, 1-5) — CEX:sumo:local-hard-gain-transfer
  R3 tied-checkpoint-divergence <- K75 (TS-tied checkpoints diverged 0.075/0.142 on gate pools)

Mutation-tested in test_reasoning_rules.py: flipping any rule's comparison must break the suite.
"""
import json


def rule_pool_class_coverage(eval_field_classes, registered_classes):
    """eval_field_classes: list[str] of opponent classes the TS/eval pool actually contains.
    registered_classes: list[str] of opponent classes known to matter on the board.
    Warns when a registered class is missing from the eval field."""
    missing = sorted(set(registered_classes) - set(eval_field_classes))
    if not missing:
        return None, dict(coverage='full', missing=[])
    return (f'eval pool is missing registered opponent class(es): {missing} — '
            f'TS scores overestimate board readiness (K75; ba120 camper 0.705)'), dict(
        coverage='partial', missing=missing,
        eval_field=sorted(set(eval_field_classes)), registered=sorted(set(registered_classes)))


def rule_transfer_evidence(local_gain, board_side_evidence):
    """local_gain: bool — a local panel shows a gain for the candidate.
    board_side_evidence: bool — evidence exists that the gain survives the
    board distribution (rated replay, opponent-class panel, or prior deployment).
    Warns when a local gain is presented without any board-side evidence (v7)."""
    if not local_gain:
        return None, dict(gate='no local gain claimed; transfer risk n/a')
    if board_side_evidence:
        return None, dict(gate='local gain accompanied by board-side evidence')
    return ('local panel gain WITHOUT board-side evidence: transfer failure precedent '
            '(v7: local hard +10.3pp -> board 1-5, 1-5)'), dict(
        local_gain=True, board_side_evidence=False, precedent='CEX:sumo:local-hard-gain-transfer')


def rule_tied_checkpoint_divergence(ts_scores, gate_pool_scores, tol=0.01):
    """ts_scores: [float] per-checkpoint TS dev scores; gate_pool_scores: [float] the same
    checkpoints on the gate pool. Warns when TS ranks checkpoints tied (spread <= tol)
    but the gate pool separates them by more than tol (K75: 0.8646 vs 0.075 divergence)."""
    if len(ts_scores) != len(gate_pool_scores) or len(ts_scores) < 2:
        return None, dict(gate='insufficient checkpoints for divergence check')
    ts_spread = max(ts_scores) - min(ts_scores)
    gp_spread = max(gate_pool_scores) - min(gate_pool_scores)
    if ts_spread > tol:
        return None, dict(gate='TS already separates checkpoints', ts_spread=round(ts_spread, 4))
    if gp_spread > tol:
        return (f'TS-tied checkpoints (spread {ts_spread:.4f}) diverge on the gate pool '
                f'({gp_spread:.4f}) — tied dev score is not evidence of equal quality'), dict(
            ts_spread=round(ts_spread, 4), gate_spread=round(gp_spread, 4), tol=tol)
    return None, dict(gate='tied on both pools', ts_spread=round(ts_spread, 4),
                      gate_spread=round(gp_spread, 4))


RULES = {
    'pool-class-coverage': rule_pool_class_coverage,
    'transfer-evidence': rule_transfer_evidence,
    'tied-checkpoint-divergence': rule_tied_checkpoint_divergence,
}


def run_all(inputs: dict) -> dict:
    out = {}
    for name, fn in RULES.items():
        if name in inputs:
            warning, detail = fn(*inputs[name])
            out[name] = dict(warning=warning, detail=detail)
    return out


if __name__ == '__main__':
    print(json.dumps(run_all({
        'pool-class-coverage': [['house:medium'], ['house:medium', 'camper', 'house:hard']],
        'transfer-evidence': [True, False],
        'tied-checkpoint-divergence': [[0.8646, 0.8646], [0.754, 0.829]],
    }), indent=1))
