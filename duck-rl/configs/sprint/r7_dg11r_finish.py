"""R7 `dg11r` finish arm — the A2R recipe with ONLY the donor swapped.

Pre-registered in experiments/sprint-r7-donor-2026-12-13/prereg.md (Phase A, band 8-39,
zero training) and the Phase B design (docs/specs/2026-12-13-sprint-r7-new-donor-design.md).

  hypothesis      dg11r's own drive distribution hands off to a finish node that can be
                  trained to hold the last 1.8 s -> line faster than r48's, and the
                  assembly gain is attributable to the donor (single change: DONOR_ARM).
  single variable DONOR_ARM only. PROGRAM (the pinned deploy program, byte 61543689),
                  the reward (w_metric/w_prog/w_finish/w_time/fall_pen/w_head/w_smooth/
                  w_fast/fast_q), DESIRED_KL, LR schedule and TS_EVAL are byte-for-byte
                  the A2R recipe (configs/sprint/dg1_a2r_hinge.py). The warm start is the
                  DONOR's own policy (not r48): the donor arm must not import r48's gait
                  through the back door.
  why the handoff bank   a finish move never sees a spawn start; it must be trained on
                  the deployment state distribution (t=1.8). The bank is rebuilt FOR THIS
                  DONOR: capture triggers at `finish`, the first 1.8 s are driven by the
                  donor's own policy (`--policy drive=<donor>`), so the sampled states are
                  dg11r's, not r48's. The config self-check refuses to start if the bank's
                  policies[0].id != this donor's pin or its nodes != ["drive"].
  what may NOT gate it   training-side ret/success/metric stay perfect while the deployed
                  assembly loses time; only the official CLI's TS eval of the ASSEMBLED
                  strategy decides (tools/a2r_assembly_verdict.py, five-item conjunction,
                  unchanged).
  budget          30 min (train_s verified 1740<=train_s<=1920, MLX learner failures == 0)
                  + TS. Authorized under a frozen RUN decision (plan_id=r7-donor).
  TS band         100-115 (the baseline recipe's band; disjoint from the confirm band
                  8-39 and from 2002-2385 SEALED).
"""
import hashlib
import json
from pathlib import Path

import numpy as np

CHALLENGE = "sprint"
# the only mutable key (the single factor the decision authorizes)
DONOR_ARM = "submissions/dg11r_sc60"

PROGRAM = "../experiments/sprint-r7-donor-2026-12-13/program_sprint-a2-deploy.json"
TRAINED_NODE = "finish"
BASE_STRATEGY = "submissions/r7_dg11r_drive.json"  # donor weights bound to the deploy program's `drive` node
                                                 # (the donor's own move hangs on `run`, absent from the deploy program)
WARM_START = "alpha_walking"
WARM_MLP = f"../{DONOR_ARM}/policy.mlp.json"    # warm start from the donor itself, not r48
INIT_STD = 0.1
LR = 1e-4
DESIRED_KL = 0.01                               # A2R's schedule, NOT fixed LR
LR_FIXED = None

BANK = "home/banks/r7-dg11r-finish-handoff.json"
ENV = dict(start="handoff", bank=BANK, handoff_share=1.0,
           fall="tilt45", end_on_finish=True, act_rand=False)
RACE_S = 30.0
# r48's own recipe, verbatim (via A2R) — do not touch
REWARD_PARAMS = dict(w_metric=2.0, w_prog=3.0, w_finish=5.0, w_time=0.5, fall_pen=2.0, w_head=0.5,
                     w_smooth=0.1, w_fast=40.0, fast_q=2.35)


def reward(s, p):
    up = s["up32"]
    fwd = (s["disp"][:, 0] - s["prev_disp"][:, 0]) / 0.02
    return {
        "metric": p["w_metric"] * s["dmetric"] / 0.02,
        "progress": p["w_prog"] * up * np.clip(fwd, -0.5, 2.5),
        "finish": p["w_finish"] * s["finish_now"] / 0.02,
        "time": -p["w_time"] * (1.0 - s["finished"]),
        "fall": -(p["fall_pen"] + p["w_time"] * np.maximum(0.0, RACE_S - s["t"])) * s["fell"] / 0.02,
        "heading": -p["w_head"] * (1.0 - np.cos(s["hdg"])),
        "smooth": -p["w_smooth"] * np.sum((s["action"] - s["prev_action"]) ** 2, axis=1),
        "fast": p["w_fast"] * np.maximum(0.0, p["fast_q"] - s["finish_t"]) * s["finish_now"] / 0.02,
    }


TS_EVAL = dict(enabled=True, seeds="100-115", every_s=30.0, nice=10, select="best", final=True)

# byte-level identities the config refuses to run without (Task 7 self-check 3)
EXPECTED_DONOR_PIN = "mv_1eb43cdeffba"
EXPECTED_WARM_SHA = "dd1af460e71a0f877a5a593357634b8f11c774f71c10fd982b88fe2ccf498b81"


def _resolve(path):
    """Resolve a config-relative path the way duck-rl/train.py does (kit home fallback)."""
    p = Path(path).expanduser()
    if p.is_absolute():
        return p
    kit = Path(__file__).resolve().parents[2]          # duck-rl/
    for base in (kit, kit / "home"):
        cand = (base / p)
        if cand.exists():
            return cand.resolve()
    return (kit / p).resolve()


def after_set():
    """The three self-checks (Task 7 Step 2): raise on any mismatch.

    Named ``after_set`` so BOTH the gate (scripts/rl/train_gate.py) and train.py call
    it after the config is loaded and any --set overrides applied — a mismatch refuses
    the launch, not just a manual check. Not run at import (the gate imports the module
    to read its bytes; import-time failures would be opaque).
    """
    # (1) the bank belongs to THIS donor and was driven by the donor for the first 1.8 s
    bank = json.loads(_resolve(BANK).read_text(encoding="utf-8"))
    pol = (bank.get("policies") or [{}])[0]
    if pol.get("id") != EXPECTED_DONOR_PIN:
        raise SystemExit(f"{BANK}: policies[0].id={pol.get('id')!r} != donor pin {EXPECTED_DONOR_PIN!r}")
    if pol.get("nodes") != ["drive"]:
        raise SystemExit(f"{BANK}: policies[0].nodes={pol.get('nodes')!r} != ['drive'] "
                         "(writing finish= would drive with the stock walk before t=1.8)")
    if bank.get("bank_nodes") != ["finish"]:
        raise SystemExit(f"{BANK}: bank_nodes={bank.get('bank_nodes')!r} != ['finish']")
    if len(bank.get("states") or []) != 256:
        raise SystemExit(f"{BANK}: {len(bank.get('states') or [])} states != 256")
    # (2) TS selection is the baseline rule on the disjoint band
    if TS_EVAL.get("seeds") != "100-115" or TS_EVAL.get("select") != "best":
        raise SystemExit(f"TS_EVAL must be seeds=100-115 select=best, got {TS_EVAL!r}")
    # (3) the warm start is the donor's own policy, not r48's
    got = hashlib.sha256(_resolve(WARM_MLP).read_bytes()).hexdigest()
    if got != EXPECTED_WARM_SHA:
        raise SystemExit(f"WARM_MLP sha256={got} != donor {EXPECTED_WARM_SHA} (is this r48's 22b448ec?)")
