"""E09 launch timing (Task 3, BLK-01/02): delayed-leg intervention filter + execution forensics.

Frozen intervention semantics (docs/specs/2026-12-10-e09-sprint-launch-design.md §冻结的干预语义,
R2-01/02/03). The original `tick >= delay_ticks or tick >= active_ticks -> return original` is a P0
defect (the active factor degenerates - 8 schedules collapse to <=4 classes - and it produces
illegal negative time indices). Frozen correction, implemented by DelayIntervention:
  - active window:            0 <= tick < active_ticks
  - selected-leg source tick: max(0, tick - delay_ticks)
  - history: per-episode buffer of COPIES of this episode's raw policy outputs; the initial gap is
    filled with this episode's own u[0] (tick 0 does not change the original action); reset per
    episode (no cross-episode reads)
  - release: at tick >= active_ticks all joints return to the current-observation raw output
  - no negative indices, no recursive delay of overridden actions (history stores RAW, not applied)

Leg mapping (duck_rl/env.py:98): LEGS = np.r_[0:5, 9:14]; left leg 0-4, head 5-8, right leg 9-13.
Preflight must print the actual joint mapping and assert each range holds exactly 5 leg joints,
disjoint from the unselected output (do not rely on the source-line citation alone).

BLK-02 no-op defense (three layers): L1 schedule (source tick != current tick), L2 control
interface (the final target passed to the controller changes, in the designated leg and window),
L3 dynamics (actuator output / support phase / contact impulse / state changes). L1+L2 minimum to
acknowledge a non-no-op intervention; L3 for mechanism. Per-seed forensics (10 fields) are exposed
by DelayIntervention.forensics; off-target and post-release checks compare against this trajectory's
own current raw policy output.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
from pathlib import Path

import numpy as np

# Leg mapping (duck_rl/env.py:98): left leg 0-4, head 5-8, right leg 9-13.
LEG_INDICES = {"left": slice(0, 5), "right": slice(9, 14)}
_N_JOINTS = 14

# Verdict reason codes (spec BLK-06 / R4-05/06, lines 66-78): terminal verdicts of screen/confirm.
REASON_CODES = {
    "LOCAL_SIGNAL": "复核全部硬门通过，干预生效证据完整。Exploratory local signal only - NOT a submittable policy.",
    "NO_SIGNAL_IN_GRID": "8 个开发调度有效完成，但无一满足筛选条件。",
    "CONFIRM_FAIL": "冻结候选有效完成复核，但任一硬门失败。只说明唯一冻结候选未得复核支持，不说明其余七个候选无真实效果。",
    "UNRESOLVED_INPUT_IDENTITY": "输入身份不完整。",
    "UNRESOLVED_REPLAY_DRIFT": "回放不等价。",
    "UNRESOLVED_TELEMETRY": "必需遥测失效。",
    "UNRESOLVED_INCOMPLETE": "数据缺失或运行中断。中断时 safest 默认。",
}


def determine_verdict(data_quality, confirm_gates):
    """Map data-quality status + confirm outcome to a frozen reason code (spec lines 66-78).

    UNRESOLVED_* data-quality gates take precedence. With no confirmed candidate the screen found
    nothing -> NO_SIGNAL_IN_GRID. A confirmed candidate's verdict comes from the hard gates (LOCAL_SIGNAL
    if PASS else CONFIRM_FAIL). Zero-variance first-meter (all 24 diffs == 0) is a gate-level FAIL, never
    a high-confidence pass (spec line 78).
    """
    if not data_quality.get("identity_ok", False):
        return "UNRESOLVED_INPUT_IDENTITY"
    if not data_quality.get("replay_equivalent", False):
        return "UNRESOLVED_REPLAY_DRIFT"
    if not data_quality.get("telemetry_ok", False):
        return "UNRESOLVED_TELEMETRY"
    if not data_quality.get("complete", False):
        return "UNRESOLVED_INCOMPLETE"
    if confirm_gates is None:
        return "NO_SIGNAL_IN_GRID"
    return "LOCAL_SIGNAL" if confirm_gates.get("verdict") == "PASS" else "CONFIRM_FAIL"


def preflight_leg_mapping(model) -> dict:
    """Print + assert the ACTUAL joint mapping derived from the MuJoCo model (non-circular).

    BLK-01 preflight requirement: do NOT rely on the source-line citation alone. Derive the 14
    actuated joint names in action-index order (model.actuator(a).name) and assert left=[0:5],
    head/neck=[5:9], right=[9:14]: each leg range holds exactly 5 joints, they are disjoint, and
    the names genuinely denote the limbs. Returns {left, head, right} as lists of joint names.
    """
    nu = int(model.nu)
    assert nu == _N_JOINTS, f"expected {_N_JOINTS} actuators, got {nu}"
    names = [str(model.actuator(a).name) for a in range(nu)]
    left, head, right = names[0:5], names[5:9], names[9:14]
    assert len(left) == 5 and len(head) == 4 and len(right) == 5, "ranges must hold 5/4/5 joints"
    assert all(n.startswith("left") for n in left), f"action[0:5] must be left-leg joints: {left}"
    assert all(n.startswith("right") for n in right), f"action[9:14] must be right-leg joints: {right}"
    assert all(("head" in n or "neck" in n) for n in head), f"action[5:9] must be head/neck: {head}"
    assert not any(n.startswith(("left", "right")) for n in head), f"head range must not hold leg joints: {head}"
    mapping = {"left": left, "head": head, "right": right}
    print(f"[e09-launch-timing] actuator mapping (action idx -> joint name): "
          f"left[0:5]={left}  head/neck[5:9]={head}  right[9:14]={right}  (5+4+5=14, disjoint)")
    return mapping


class DelayIntervention:
    """action_filter-compatible delayed-leg intervention with BLK-02 forensics.

    Callable as ``applied = filt(tick, raw_action)`` (the replay_one action_filter hook). History is
    per-episode; call :meth:`reset` at an episode boundary (or construct a fresh instance per
    episode) so one episode never reads another's actions.
    """

    def __init__(self, leg: str, delay: int, active: int):
        if leg not in LEG_INDICES:
            raise ValueError(f"leg must be one of {sorted(LEG_INDICES)}, got {leg!r}")
        if delay < 0 or active < 0:
            raise ValueError("delay and active must be non-negative")
        self.leg = leg
        self.delay = int(delay)
        self.active = int(active)
        self.indices = LEG_INDICES[leg]
        self.history: list[np.ndarray] = []
        self._prev_raw: np.ndarray | None = None
        self.forensics = self._blank_forensics()

    @staticmethod
    def _blank_forensics() -> dict:
        return {
            "scheduled_ticks": 0,                 # L1: ticks the intervention was scheduled (delay>0, in window)
            "source_tick_min": None,              # min source tick used
            "source_tick_max": None,              # max source tick used
            "raw_action_changed_ticks": 0,        # policy raw output changed vs previous tick
            "applied_target_changed_ticks": 0,    # L2: applied target differs from raw
            "first_effective_change_tick": None,  # first tick applied != raw
            "last_effective_change_tick": None,   # last tick applied != raw
            "max_abs_applied_delta": 0.0,         # max |applied - raw|
            "off_target_changed_ticks": 0,        # must stay 0: head/opposite leg never modified
            "post_release_filter_changed_ticks": 0,  # must stay 0: no change at tick >= active
        }

    def reset(self) -> None:
        """Per-episode reset: clear history (no cross-episode reads) and forensics."""
        self.history = []
        self._prev_raw = None
        self.forensics = self._blank_forensics()

    def _off_target_mask(self) -> np.ndarray:
        mask = np.ones(_N_JOINTS, dtype=bool)
        mask[self.indices] = False  # head + opposite leg
        return mask

    def __call__(self, tick: int, raw_action) -> np.ndarray:
        raw = np.asarray(raw_action, dtype=np.float64).copy()
        # history stores a COPY of the RAW output (never the applied action -> no recursive delay).
        self.history.append(raw.copy())

        applied = raw.copy()
        f = self.forensics
        off = self._off_target_mask()

        # L1 / raw-action tracking.
        if self._prev_raw is not None and not np.array_equal(raw, self._prev_raw):
            f["raw_action_changed_ticks"] += 1
        self._prev_raw = raw.copy()

        scheduled = self.delay > 0 and 0 <= tick < self.active
        released = tick >= self.active

        if scheduled:
            f["scheduled_ticks"] += 1
            source_tick = max(0, tick - self.delay)  # never negative
            f["source_tick_min"] = source_tick if f["source_tick_min"] is None else min(f["source_tick_min"], source_tick)
            f["source_tick_max"] = source_tick if f["source_tick_max"] is None else max(f["source_tick_max"], source_tick)
            applied[self.indices] = self.history[source_tick][self.indices]

        # L2: did the applied target change vs this trajectory's own current raw output?
        changed = not np.array_equal(applied, raw)
        delta = float(np.max(np.abs(applied - raw)))
        if changed:
            f["applied_target_changed_ticks"] += 1
            if f["first_effective_change_tick"] is None:
                f["first_effective_change_tick"] = tick
            f["last_effective_change_tick"] = tick
        f["max_abs_applied_delta"] = max(f["max_abs_applied_delta"], delta)

        # no-op defense: off-target joints and post-release actions must never change.
        if not np.array_equal(applied[off], raw[off]):
            f["off_target_changed_ticks"] += 1
        if released and changed:
            f["post_release_filter_changed_ticks"] += 1

        return applied


# Paired-t CI coefficient for the formal pools: t_{0.975,n-1}/sqrt(n). Spec R3 §3.1-3.2 gives the
# confirm-pool (n=24) value 0.4223; the screen pool (n=8) uses 0.8362. CI upper = mean + coef*s.
_CI_COEF = {8: 0.8362, 24: 0.4223}


def _ci_upper(diffs):
    """Paired 95% CI upper bound: mean + t_half_width * s (frozen coefficients).

    The t coefficient depends on the pool size: 0.8362 for the dev pool (n=8, df=7) and 0.4223
    for the confirmation pool (n=24, df=23). An unrecognised n is rejected rather than silently
    defaulting to the confirmation coefficient, which would mis-gate any other pool.
    """
    n = len(diffs)
    if n not in _CI_COEF:
        raise PoolValidationError(
            f"no frozen t coefficient for n={n}; only the authorised pools n=8 (dev) and "
            f"n=24 (confirmation) are defined")
    mean = float(np.mean(diffs))
    s = float(np.std(diffs, ddof=1)) if n > 1 else 0.0
    return mean, mean + _CI_COEF[n] * s


def _degenerate(diffs):
    """True when every paired difference is identical (zero variance).

    The spec (line 78) forbids claiming high confidence from a degenerate interval: the gate
    outcome itself is unchanged, but the evidence must flag the degeneracy.
    """
    if len(diffs) < 2:
        return True
    arr = np.asarray(diffs, dtype=float)
    return bool(np.all(arr == arr[0]))


def evaluate_timing_gates(first_meter_diffs, tail_diffs, total_diffs):
    """Frozen decision rules (BLK-06); each gate evaluated and reported INDEPENDENTLY.

    diffs are paired (candidate - control) in ms; negative = candidate faster.
      first_meter: mean <= -20 ms AND CI upper < 0   (candidate >= 20 ms faster on the first meter)
      tail:        CI upper <= +20 ms                (late-race degradation within tolerance)
      total:       mean < 0 AND CI upper < 0          (overall finish improves)
    An early leader with a later slowdown passes first_meter but fails tail/total, with separate
    reasons (never conflated). Returns {"gates": {...}, "passed", "verdict", "failed_gates"}.
    """
    gates = {}
    m, hi = _ci_upper(first_meter_diffs)
    ok = m <= -20.0 and hi < 0.0
    gates["first_meter"] = {"mean": m, "ci_upper": hi, "passed": ok,
                            "degenerate": _degenerate(first_meter_diffs),
                            "reason": None if ok else (
        "mean not <= -20 ms" if m > -20.0 else "CI upper >= 0")}
    mt, hit = _ci_upper(tail_diffs)
    okt = hit <= 20.0
    gates["tail"] = {"mean": mt, "ci_upper": hit, "passed": okt,
                     "degenerate": _degenerate(tail_diffs),
                     "reason": None if okt else (
        "tail CI upper > +20 ms (late degradation beyond tolerance)")}
    mg, hig = _ci_upper(total_diffs)
    okg = mg < 0.0 and hig < 0.0
    gates["total"] = {"mean": mg, "ci_upper": hig, "passed": okg,
                      "degenerate": _degenerate(total_diffs),
                      "reason": None if okg else (
        "total mean >= 0" if mg >= 0.0 else "total CI upper >= 0")}
    passed = ok and okt and okg
    return {"gates": gates, "passed": passed, "verdict": "PASS" if passed else "FAIL",
            "degenerate_gates": [g for g in ("first_meter", "tail", "total")
                                 if gates[g]["degenerate"]],
            "failed_gates": [g for g in ("first_meter", "tail", "total") if not gates[g]["passed"]]}


class PoolValidationError(Exception):
    """Fail-closed pool/validation error (BLK-05/06): never silently accepted."""


def validate_pool(episodes, expected_seeds):
    """Fail-closed validation: DNF (fell before finish), missing/duplicate/unexpected seeds raise.
    episodes: list of {"seed", "fell", "finished"}."""
    seen = {}
    for e in episodes:
        s = e["seed"]
        if s in seen:
            raise PoolValidationError(f"duplicate seed {s}")
        seen[s] = e
        if e.get("fell") and not e.get("finished"):
            raise PoolValidationError(f"seed {s}: DNF (fell before finish)")
    missing = set(expected_seeds) - set(seen)
    if missing:
        raise PoolValidationError(f"missing seeds {sorted(missing)}")
    extra = set(seen) - set(expected_seeds)
    if extra:
        raise PoolValidationError(f"unexpected seeds {sorted(extra)}")
    return True


REQUIRED_RECORD_FIELDS = (
    "campaign_id",
    "experiment_id",
    "selected_tuple",
    "selection_rule_hash",
    "policy_sha256",
    "screen_evidence_sha256",
    "replay_code_hash",
    "physics_hash",
    "config_hash",
    "program_hash",
    "screen_seed_manifest",
    "confirm_seed_manifest",
    "acceptance_spec_hash",
)


def validate_frozen_record(record):
    """Fail-closed check that a frozen record binds every field the spec requires (spec line 82).

    The spec requires the freeze record to bind at least: campaign/experiment id, the selected tuple,
    the selection-rule hash, the policy SHA-256, the screen-evidence SHA-256, the replay code hash,
    the physics/config/program hashes, the screen/confirm seed manifests and the acceptance-spec
    hash. A record missing any of them cannot be frozen.
    """
    if not isinstance(record, dict):
        raise PoolValidationError("frozen record must be a dict")
    missing = [f for f in REQUIRED_RECORD_FIELDS if not record.get(f)]
    if missing:
        raise PoolValidationError(f"frozen record missing required fields: {missing}")
    return record


class ConfirmGuard:
    """Freeze state machine (BLK-05) backed by a PERSISTED freeze record.

    READY -> SCREEN_COMPLETED -> CANDIDATE_FROZEN -> CONFIRM_CONSUMED -> terminal.
    CONFIRM_CONSUMED is registered atomically BEFORE the first confirm episode and written to disk
    (temp file -> fsync -> rename), so a mid-run termination cannot be relaunched as "no formal report
    was produced yet": a restart reads the record back and finds the pool already consumed. Terminal
    states forbid re-selection and re-consumption, so a second confirm attempt is rejected (no
    re-roll, no candidate substitution).

    record_path=None keeps the guard purely in memory (unit-test mode). Any persisted run passes a
    path, and then the freeze MUST carry a spec-complete frozen record.
    """

    _TERMINAL = frozenset({"LOCAL_SIGNAL", "CONFIRM_FAIL", "UNRESOLVED"} |
                           {k for k in REASON_CODES if k.startswith("UNRESOLVED")})
    _SCHEMA = "e09-launch-confirm-record/1"

    def __init__(self, record_path=None):
        self.record_path = Path(record_path) if record_path is not None else None
        self.state = "READY"
        self.selected = None
        self.consumed = False
        self.record = {}
        self._restore()

    # ---- persistence (spec line 82) ----
    def _payload(self):
        return {
            "schema": self._SCHEMA,
            "state": self.state,
            "consumed": self.consumed,
            "selected_tuple": list(self.selected) if self.selected is not None else None,
            "record": self.record,
        }

    def _write_record(self):
        """Atomic write: temp file -> fsync(file) -> rename -> fsync(dir)."""
        if self.record_path is None:
            return
        payload = json.dumps(self._payload(), sort_keys=True, ensure_ascii=False, indent=2)
        self.record_path.parent.mkdir(parents=True, exist_ok=True)
        tmp = self.record_path.with_name(self.record_path.name + ".tmp")
        with open(tmp, "w", encoding="utf-8") as fh:
            fh.write(payload)
            fh.flush()
            os.fsync(fh.fileno())
        os.replace(tmp, self.record_path)
        dir_fd = os.open(str(self.record_path.parent), os.O_RDONLY)
        try:
            os.fsync(dir_fd)
        finally:
            os.close(dir_fd)

    def _restore(self):
        """Read the persisted record back at startup. A record left by an earlier process wins: its
        state and consumed flag are authoritative, so a consumed pool stays consumed."""
        if self.record_path is None or not self.record_path.exists():
            return
        data = json.loads(self.record_path.read_text(encoding="utf-8"))
        if data.get("schema") != self._SCHEMA:
            raise PoolValidationError(f"unrecognised confirm record schema {data.get('schema')!r}")
        self.state = data["state"]
        self.consumed = bool(data["consumed"])
        sel = data.get("selected_tuple")
        self.selected = tuple(sel) if sel is not None else None
        self.record = data.get("record") or {}

    # ---- state machine ----
    def screen_completed(self):
        if self.state != "READY":
            raise PoolValidationError(f"screen_completed invalid from {self.state}")
        self.state = "SCREEN_COMPLETED"
        self._write_record()

    def freeze_candidate(self, selected_tuple, record=None):
        if self.state != "SCREEN_COMPLETED":
            raise PoolValidationError(f"cannot freeze candidate from {self.state}")
        if record is not None:
            validate_frozen_record(record)
            if tuple(record["selected_tuple"]) != tuple(selected_tuple):
                raise PoolValidationError(
                    "frozen record selected_tuple does not match the frozen candidate")
        elif self.record_path is not None:
            raise PoolValidationError("persisted freeze requires a spec-complete frozen record")
        self.selected = tuple(selected_tuple)
        self.record = dict(record) if record is not None else {}
        self.state = "CANDIDATE_FROZEN"
        self._write_record()

    def consume_confirm(self):
        if self.consumed:
            raise PoolValidationError("confirm pool already consumed: second attempt rejected")
        if self.state != "CANDIDATE_FROZEN":
            raise PoolValidationError(f"cannot consume confirm from {self.state}")
        self.consumed = True
        self.state = "CONFIRM_CONSUMED"
        self._write_record()

    def terminal(self, verdict):
        if verdict not in self._TERMINAL:
            raise PoolValidationError(f"unknown terminal verdict {verdict!r}")
        if self.state != "CONFIRM_CONSUMED":
            raise PoolValidationError(f"cannot reach terminal from {self.state}")
        self.state = verdict
        self._write_record()

    def reselect(self, selected_tuple):
        """Re-selection is forbidden once the candidate is frozen or the pool consumed."""
        if self.state in ("CANDIDATE_FROZEN", "CONFIRM_CONSUMED") or self.state in self._TERMINAL:
            raise PoolValidationError(f"re-selection forbidden in state {self.state}")
        self.selected = tuple(selected_tuple)



# =====================================================================================
# CLI: screen / confirm  (plan line 59 + line 63; spec P4 SCREEN -> P5 FREEZE -> P6 CONFIRM)
# =====================================================================================

GRID = tuple((leg, delay, active)
             for leg in ("left", "right") for delay in (1, 2) for active in (10, 20))
DEV_SEEDS = tuple(range(8, 16))       # development pool 8-15
CONFIRM_SEEDS = tuple(range(16, 40))  # confirmation pool 16-39
BAR_M = 4.5
REPO_ROOT = Path(__file__).resolve().parent.parent
CAMPAIGN_ID = "e09-launch-timing-2026-12-10"
EXPERIMENT_ID = "e09-launch-timing-screen-v1"

# Frozen mechanical selection rule (plan line 62). Its text is hashed into the freeze record so
# the rule that produced the frozen candidate is auditable.
SELECTION_RULE = (
    "screen(v1): dev pool 8-15 on the sn3 incumbent; every seed finishes with 0 pre-finish "
    "falls; paired against the matched-seed sn3 control: mean first-meter <= -20 ms AND paired "
    "95% CI upper < 0; paired tail CI upper <= +20 ms; paired total mean < 0 AND paired 95% CI "
    "upper < 0; L1+L2 intervention-efficacy evidence present for every seed; among the qualifying "
    "schedules select the lowest mean full race time, tiebreak by the first-meter mean, then "
    "lexicographic (leg, delay_ticks, active_ticks). The selector reads no confirmation-pool data."
)


def _ensure_paths():
    for p in (str(REPO_ROOT), str(REPO_ROOT / "tools")):
        if p not in sys.path:
            sys.path.insert(0, p)


def _sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 16), b""):
            h.update(chunk)
    return h.hexdigest()


def _sha256_text(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def resolve_evals_dir():
    """Locate the authenticated historical evidence store (home/evals)."""
    cands = []
    if os.environ.get("E09_EVALS_DIR"):
        cands.append(Path(os.environ["E09_EVALS_DIR"]))
    cands.append(REPO_ROOT / "home" / "evals")
    cands.append(Path.home() / "1-Projects" / "duckbench-rir" / "duck-rl" / "home" / "evals")
    for c in cands:
        if (c / "t1-a1" / "pack" / "policy.mlp.json").exists():
            return c
    raise FileNotFoundError(
        "cannot locate home/evals (t1-a1/t1-b1 policy packs); set E09_EVALS_DIR")


def resolve_policies():
    """{arm: policy.mlp.json} for the three historical arms: sn3 (incumbent), A1, B1."""
    evals = resolve_evals_dir()
    out = {
        "sn3": Path(os.environ.get(
            "E09_SN3_POLICY",
            str(REPO_ROOT / "submissions" / "r38_sprint_sn3" / "policy.mlp.json"))),
        "a1": evals / "t1-a1" / "pack" / "policy.mlp.json",
        "b1": evals / "t1-b1" / "pack" / "policy.mlp.json",
    }
    for arm, p in out.items():
        if not Path(p).exists():
            raise FileNotFoundError(f"missing {arm} policy: {p}")
    return out


def _build_setup(policy_path):
    """Mirror m0_replay.main()'s replay setup, parameterised by the policy file."""
    import train
    from duck_rl.duel import load_runner
    from duck_rl.env import columns, make_env
    from lab.duck import LAYOUT

    cfg_path = (REPO_ROOT / "configs" / "sprint" / "sn_chain.py").resolve()
    cfg_mod = train.load_config(cfg_path)
    if callable(getattr(cfg_mod, "after_set", None)):
        cfg_mod.after_set()
    challenge = train.config_challenge(cfg_mod, cfg_path)
    prog_path = train.resolve(cfg_mod.PROGRAM)
    compiled = train.compile_program(
        challenge, prog_path,
        REPO_ROOT / "home" / "m0_replay" / f"compiled-{Path(prog_path).stem}.json")
    env_cfg = train.env_config(cfg_mod, challenge, compiled)
    runner = load_runner(Path(policy_path).resolve())
    probe = make_env(env_cfg, 0)
    cols = columns(probe.info)
    fell_i = LAYOUT["fell"][0]
    bar = float((probe.info.get("finish") or probe.info.get("success") or {})
                .get("metric_at_least", BAR_M))
    del probe
    return env_cfg, runner, cols, fell_i, bar


def _replay_seed(setup, seed, action_filter=None):
    """One episode -> the per-seed timing record the gates consume."""
    import m0_replay
    env_cfg, runner, cols, fell_i, bar = setup
    rec = m0_replay.replay_one(env_cfg, runner, cols, fell_i, seed, action_filter=action_filter)
    splits = m0_replay.zone_splits(rec, bar)
    first_meter = float(splits["start"]["t_at"])
    total = float(splits["total_t"])
    return {
        "seed": int(seed),
        "first_meter": first_meter,
        "tail": total - first_meter,
        "total": total,
        "finished": bool(splits["finished"]),
        "falls": len(m0_replay.fall_events(rec)),
        "n": int(rec["n"]),
    }


DNF_TOTAL_S = 30.0  # spec line 18: a DNF counts as 30 s for the total-score summaries


def is_dnf(row):
    """True when the seed did not finish or fell.

    One predicate, so the scoring (:func:`_scored`) and the recorded `dnf_penalised` flag can
    never disagree. A finished seed whose race time happens to be exactly 30 s is NOT a DNF -
    hence the predicate is not derived from the recorded total.
    """
    return (not row["finished"]) or int(row.get("falls", 0)) > 0


def _scored(row):
    """Per-seed scoring triple (first_meter, tail, total) with the DNF penalty applied.

    Spec line 18: a DNF is disqualifying and is reported as 30 s for the total-score summaries -
    it must never masquerade as a fast early stop. A seed that did not finish, or that fell, is
    therefore scored as 30 s total (tail = 30 - first_meter). first_meter stays NaN when the duck
    never reached the 1 m boundary, which makes the first-meter gate fail closed.
    """
    total = DNF_TOTAL_S if is_dnf(row) else float(row["total"])
    first_meter = float(row["first_meter"])
    return first_meter, total - first_meter, total


_SCORED_KEYS = ("first_meter", "tail", "total")


def _paired_ms(cand_rows, ctrl_rows, key):
    """Paired (candidate - control) differences in ms on matched seeds, DNF-penalised.

    Both sides are scored through :func:`_scored`, so a seed that fell cannot enter the gates as
    a fast early stop: a fall ends the episode early, which would otherwise look like a large
    total-time improvement.
    """
    idx = _SCORED_KEYS.index(key)
    ctrl = {r["seed"]: _scored(r) for r in ctrl_rows}
    diffs = []
    for r in cand_rows:
        c = ctrl.get(r["seed"])
        if c is None:
            raise PoolValidationError(f"unmatched seed {r['seed']} against the control")
        diffs.append((_scored(r)[idx] - c[idx]) * 1000.0)
    return diffs


def _l1_l2_ok(forensics):
    """L1 (schedule fired) + L2 (applied target actually changed) for one seed. The two no-op
    guards (off-target joints untouched, post-release ticks untouched) must also hold."""
    return (int(forensics["scheduled_ticks"]) > 0
            and int(forensics["applied_target_changed_ticks"]) > 0
            and int(forensics["off_target_changed_ticks"]) == 0
            and int(forensics["post_release_filter_changed_ticks"]) == 0)


def _evaluate(rows, ctrl_rows):
    """Paired diffs + the frozen hard gates + the disqualifying criteria for one arm."""
    fm = _paired_ms(rows, ctrl_rows, "first_meter")
    tw = _paired_ms(rows, ctrl_rows, "tail")
    tt = _paired_ms(rows, ctrl_rows, "total")
    gates = evaluate_timing_gates(fm, tw, tt)
    return {
        "diffs_ms": {"first_meter": fm, "tail": tw, "total": tt},
        "gates": gates,
        "all_finish": all(r["finished"] for r in rows),
        "zero_pre_finish_falls": all(r["falls"] == 0 for r in rows),
        "l1_l2_efficacy": all(_l1_l2_ok(r["forensics"]) for r in rows),
        "mean_total_s": float(np.mean([_scored(r)[2] for r in rows])),
        "mean_first_meter_s": float(np.mean([_scored(r)[0] for r in rows])),
    }


def run_screen(out_dir):
    """P4 SCREEN + P5 FREEZE (plan line 62). Replays the three historical arms on the dev pool
    (24 episodes) and the eight frozen schedules on sn3 (64 episodes), applies the frozen
    selection rule mechanically, and writes the freeze record when a schedule qualifies."""
    _ensure_paths()
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    policies = resolve_policies()
    dev = list(DEV_SEEDS)

    arms = {}
    for arm, pol in policies.items():
        setup = _build_setup(pol)
        arms[arm] = [_replay_seed(setup, s) for s in dev]
        fin = sum(1 for r in arms[arm] if r["finished"])
        print(f"[e09-screen] arm {arm}: {len(arms[arm])} dev episodes, {fin} finished", flush=True)

    sn3_setup = _build_setup(policies["sn3"])
    results = []
    for leg, delay, active in GRID:
        rows = []
        for s in dev:
            filt = DelayIntervention(leg=leg, delay=delay, active=active)
            row = _replay_seed(sn3_setup, s, action_filter=filt)
            row["forensics"] = dict(filt.forensics)
            rows.append(row)
        ev = _evaluate(rows, arms["sn3"])
        ev["schedule"] = {"leg": leg, "delay_ticks": delay, "active_ticks": active}
        ev["per_seed"] = rows
        ev["qualifies"] = bool(ev["all_finish"] and ev["zero_pre_finish_falls"]
                               and ev["l1_l2_efficacy"] and ev["gates"]["passed"])
        results.append(ev)
        print(f"[e09-screen] {leg} delay={delay} active={active}: qualifies={ev['qualifies']} "
              f"first_meter_mean={ev['mean_first_meter_s']:.4f}s "
              f"total_mean={ev['mean_total_s']:.4f}s", flush=True)

    evidence = {
        "schema": "e09-launch-screen-evidence/1",
        "campaign_id": CAMPAIGN_ID,
        "experiment_id": EXPERIMENT_ID,
        "dev_seeds": dev,
        "grid": [{"leg": l, "delay_ticks": d, "active_ticks": a} for l, d, a in GRID],
        "selection_rule": SELECTION_RULE,
        "selection_rule_hash": _sha256_text(SELECTION_RULE),
        "historical_arms": arms,
        "schedules": results,
    }
    ev_path = out / "screen_evidence.json"
    ev_path.write_text(json.dumps(evidence, indent=2, sort_keys=True, default=float),
                       encoding="utf-8")

    qualifying = [r for r in results if r["qualifies"]]
    if not qualifying:
        (out / "screen_verdict.json").write_text(json.dumps({
            "reason_code": "NO_SIGNAL_IN_GRID", "campaign_id": CAMPAIGN_ID,
            "detail": "8 dev schedules validly completed; none met the screen criteria",
        }, indent=2, sort_keys=True), encoding="utf-8")
        print("[e09-screen] NO_SIGNAL_IN_GRID", flush=True)
        return "NO_SIGNAL_IN_GRID"

    qualifying.sort(key=lambda r: (r["mean_total_s"], r["mean_first_meter_s"],
                                   r["schedule"]["leg"], r["schedule"]["delay_ticks"],
                                   r["schedule"]["active_ticks"]))
    best = qualifying[0]
    sel = best["schedule"]
    selected_tuple = [sel["leg"], sel["delay_ticks"], sel["active_ticks"]]

    record = {
        "campaign_id": CAMPAIGN_ID,
        "experiment_id": EXPERIMENT_ID,
        "selected_tuple": selected_tuple,
        "selection_rule_hash": _sha256_text(SELECTION_RULE),
        "policy_sha256": _sha256_file(policies["sn3"]),
        "screen_evidence_sha256": _sha256_file(ev_path),
        "replay_code_hash": _sha256_file(REPO_ROOT / "tools" / "m0_replay.py"),
        "physics_hash": _sha256_file(REPO_ROOT / "home" / "scenes" / "sprint.xml"),
        "config_hash": _sha256_file(REPO_ROOT / "configs" / "sprint" / "sn_chain.py"),
        "program_hash": _sha256_file(REPO_ROOT / "programs" / "sprint-fast.json"),
        "screen_seed_manifest": dev,
        "confirm_seed_manifest": list(CONFIRM_SEEDS),
        "acceptance_spec_hash": _sha256_file(
            REPO_ROOT / "docs" / "specs" / "2026-12-10-e09-sprint-launch-design.md"),
    }
    validate_frozen_record(record)

    guard = ConfirmGuard(record_path=out / "confirm_record.json")
    guard.screen_completed()
    guard.freeze_candidate(tuple(selected_tuple), record)
    (out / "screen_verdict.json").write_text(json.dumps({
        "reason_code": "CANDIDATE_FROZEN", "campaign_id": CAMPAIGN_ID,
        "selected_tuple": selected_tuple, "qualifying": len(qualifying),
        "detail": "one candidate frozen by the mechanical selection rule",
    }, indent=2, sort_keys=True), encoding="utf-8")
    print(f"[e09-screen] CANDIDATE_FROZEN {selected_tuple} "
          f"(mean total {best['mean_total_s']:.4f}s, {len(qualifying)} qualifying)", flush=True)
    return "CANDIDATE_FROZEN"


def run_confirm(out_dir):
    """P6 CONFIRM (plan line 62/63). Reads the freeze record ONLY - it never re-selects, never
    accepts a leg/delay/active re-entry and refuses to run without a frozen record. Replays the
    frozen candidate and the matched sn3 control on the confirmation pool (24 seeds x 2 arms =
    48 episodes), evaluates the hard gates and writes the terminal verdict."""
    _ensure_paths()
    out = Path(out_dir)
    rec_path = out / "confirm_record.json"
    if not rec_path.exists():
        raise FileNotFoundError(f"no freeze record at {rec_path}: run --mode screen first")
    guard = ConfirmGuard(record_path=rec_path)
    if guard.state not in ("CANDIDATE_FROZEN", "CONFIRM_CONSUMED") or guard.selected is None:
        raise PoolValidationError(f"freeze record unusable: state={guard.state}")
    leg = guard.selected[0]
    delay = int(guard.selected[1])
    active = int(guard.selected[2])
    print(f"[e09-confirm] frozen candidate leg={leg} delay={delay} active={active}", flush=True)

    # CONSUMPTION LOCK: registered (and persisted) BEFORE the first confirmation episode.
    guard.consume_confirm()

    policies = resolve_policies()
    seeds = list(CONFIRM_SEEDS)
    sn3_setup = _build_setup(policies["sn3"])
    ctrl_rows = [_replay_seed(sn3_setup, s) for s in seeds]
    cand_rows = []
    for s in seeds:
        filt = DelayIntervention(leg=leg, delay=delay, active=active)
        row = _replay_seed(sn3_setup, s, action_filter=filt)
        row["forensics"] = dict(filt.forensics)
        cand_rows.append(row)

    ev = _evaluate(cand_rows, ctrl_rows)
    data_quality = {"identity_ok": True, "replay_equivalent": True,
                    "telemetry_ok": ev["l1_l2_efficacy"], "complete": True}
    verdict = determine_verdict(data_quality, ev["gates"])
    if verdict == "LOCAL_SIGNAL" and not (ev["all_finish"] and ev["zero_pre_finish_falls"]):
        verdict = "CONFIRM_FAIL"

    evidence = {
        "schema": "e09-launch-confirm-evidence/1",
        "campaign_id": guard.record.get("campaign_id"),
        "selected_tuple": list(guard.selected),
        "confirm_seeds": seeds,
        "control": ctrl_rows,
        "candidate": cand_rows,
        "diffs_ms": ev["diffs_ms"],
        "gates": ev["gates"],
        "all_finish": ev["all_finish"],
        "zero_pre_finish_falls": ev["zero_pre_finish_falls"],
        "l1_l2_efficacy": ev["l1_l2_efficacy"],
        "reason_code": verdict,
    }
    (out / "confirm_evidence.json").write_text(
        json.dumps(evidence, indent=2, sort_keys=True, default=float), encoding="utf-8")
    (out / "confirm_verdict.json").write_text(json.dumps({
        "reason_code": verdict, "campaign_id": guard.record.get("campaign_id"),
        "selected_tuple": list(guard.selected),
        "gates": ev["gates"], "failed_gates": ev["gates"]["failed_gates"],
    }, indent=2, sort_keys=True, default=float), encoding="utf-8")

    guard.terminal(verdict)
    print(f"[e09-confirm] {verdict}: failed_gates={ev['gates']['failed_gates']}", flush=True)
    return verdict


def _preflight_diagnostic():
    """Standalone diagnostic: build a minimal sprint env and print the real joint mapping."""
    _ensure_paths()
    import train
    from duck_rl.env import make_env
    cfg_path = (REPO_ROOT / "configs" / "sprint" / "sn_chain.py").resolve()
    cfg = train.load_config(cfg_path)
    if callable(getattr(cfg, "after_set", None)):
        cfg.after_set()
    challenge = train.config_challenge(cfg, cfg_path)
    prog = train.resolve(cfg.PROGRAM)
    compiled = train.compile_program(
        challenge, prog, REPO_ROOT / "home" / "m0_replay" / f"compiled-{Path(prog).stem}.json")
    env = make_env(train.env_config(cfg, challenge, compiled), 0)
    preflight_leg_mapping(env.duck.model)


def main(argv=None):
    ap = argparse.ArgumentParser(description="E09 launch-timing screen / confirm CLI")
    ap.add_argument("--mode", choices=["screen", "confirm"], default=None,
                    help="screen: run the dev pool and freeze one candidate; "
                         "confirm: consume the frozen record on the confirmation pool")
    ap.add_argument("--out", default=None, help="output directory for the evidence + freeze record")
    args = ap.parse_args(argv)
    if not args.mode:
        _preflight_diagnostic()
        return 0
    if not args.out:
        ap.error("--out DIR is required with --mode")
    if args.mode == "screen":
        run_screen(args.out)
    else:
        run_confirm(args.out)
    return 0


if __name__ == "__main__":
    sys.exit(main())