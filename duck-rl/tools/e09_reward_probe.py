"""E09-P2 reward counterfactual audit (GPT lever 2).

Replay a submission's policy in the training env (same MuJoCo physics as TS, same harness as
m0_replay), run the replayed state vectors through the config's reward_fn, and test whether the
reward is speed-aligned or induces conservatism.

PRIMARY test (per-step): sn3's episode finish times span only ~2.28-2.35 s, so an episode-level
return-vs-finish_time correlation has ~zero variance and can only yield a null. The real question
is whether the reward RISES WITH FORWARD SPEED, which is measured per-step: vx swings 0 -> cruise
within every episode. Pool every step's total reward against its forward velocity (Pearson +
quartile bins).

SECONDARY (episode-level): per-term reward totals, return vs finish time, and falls -- kept, but
weak here because sn3 neither falls nor varies much in speed.

SHAPING note: the fall term is front-loaded (-(fall_pen + w_time*(RACE_S-t))*fell/0.02), so a
launch-time fall costs far more per step than a late one. A replay of a non-falling policy reads
"aligned" and cannot see that shaping; the probe prints the fall penalty at t=0/15/30 so the
launch risk-aversion is quantified, not assumed.

Verdict rule (frozen before running):
  - per-step reward rises with vx            => reward is speed-aligned at the step level.
  - per-step reward flat/falls with vx       => the reward does not push speed; look elsewhere.
  - a fall at launch is heavily penalized    => launch risk-aversion is a real shaping force; a
    faster/falling gait (not sn3) is needed to test whether it suppressed the launch.

    uv run python tools/e09_reward_probe.py --submission submissions/r38_sprint_sn3 \
        --config configs/sprint/sn_chain.py --seeds 8-39 [--json out.json]

Python-env numbers (not the TS sim's): same physics, for the reward audit, not for scoring.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE / "tools"))

import numpy as np  # noqa: E402

import train  # noqa: E402
from duck_rl.duel import load_runner  # noqa: E402
from duck_rl.env import DT, columns, make_unpack  # noqa: E402
from lab.duck import LAYOUT  # noqa: E402
from m0_replay import replay_one  # noqa: E402


def parse_seeds(text: str) -> list[int]:
    out = []
    for part in text.split(","):
        part = part.strip()
        if "-" in part:
            a, b = part.split("-", 1)
            out.extend(range(int(a), int(b) + 1))
        elif part:
            out.append(int(part))
    return out


def rollout(env_cfg, runner, cols, fell_i, seed: int, scale_cur: float = 1.0):
    """Replay one episode through m0_replay.replay_one (the instrumented stock loop; the copied
    physics loop is retired per plan Task 1). Return the full state rows + episode telemetry.

    scale_cur is passed straight through to m0_replay.replay_one, which scales the firmware
    current limit (bam.P[5]); the default 1.0 is the unmodified physics.
    """
    S = []

    def on_transition(st, term, trunc):
        S.append(st.copy())  # rows are retained: copy per the hook contract

    rec = replay_one(env_cfg, runner, cols, fell_i, seed, scale_cur, on_transition=on_transition)
    stacked = np.stack(S)
    ft = float(stacked[-1][cols["finish_t"]]) if "finish_t" in cols else float("nan")
    fell = bool(np.any(stacked[:, fell_i] > 0.5))
    return stacked, rec["n"] * DT, ft, fell


def audit_episode(info, cfg_mod, params, S: np.ndarray):
    """The term_names reward pattern over a full episode. Returns (record, per_step, vel)."""
    unpacked = make_unpack(info)(S)
    terms = train.reward_fn(cfg_mod, params)(unpacked)
    per_step = np.sum(np.stack([terms[k] for k in terms]), axis=0)
    vel = (unpacked["disp"][:, 0] - unpacked["prev_disp"][:, 0]) / DT
    rec = {"n": int(S.shape[0]),
           "return": float(per_step.sum()),
           "return_per_step": float(per_step.mean()),
           "terms": {k: float(terms[k].sum()) for k in terms}}
    return rec, per_step, vel


def trainer_weights(cfg_mod, names):
    """move.weights(0.0) equivalent (train.py:2294-2295): {name: 1.0} plus any curriculum stage
    active at frac 0.0. sn_chain has no CURRICULUM -> all 1.0."""
    w = {n: 1.0 for n in names}
    for start, stage in getattr(cfg_mod, "CURRICULUM", []):
        if 0.0 >= start:
            w.update(stage)
    return w


def score_reward(state_rows, unpack, reward_terms, weights, *, dt, gamma, early_fall_component=None):
    """Score one trajectory's reward exactly as training composes it (lab/learn.py:61-84):
    r_k = dt * sum_i weights[i] * term_i(s_k, a_k, s_{k+1}).

    state_rows are the post-transition states training passed to reward (the SAME rows; no reward
    after termination). Returns per-term integrated (undiscounted logged return) and discounted
    (sum gamma^k r_k) totals for the current trajectory and, when early_fall_component is set, the
    offline alternate. early_fall_component = {"term", "w_time", "race_s"}: the alternate adds back
    w_time * max(0, race_s - t_k) * fell_k / dt to the designated term, removing the remaining-time
    fall penalty (the /dt matches the source term's /0.02 scale - sign and dimensions verified, not
    the formula's appearance alone). verdict: SCORED (no component), UNRESOLVED (component set but
    no contrast: no falls or zero delta), CONTRAST_PRESENT. Reward-only discounted return, not a
    PPO advantage or timeout-bootstrap target."""
    duck = unpack(state_rows)
    terms = reward_terms(duck)
    n = int(state_rows.shape[0])
    disc = gamma ** np.arange(n)
    fell = np.asarray(duck["fell"], dtype=np.float64)
    t = np.asarray(duck["t"], dtype=np.float64)

    def _totals(term_dict):
        integ, disc_tot = {}, {}
        for name, v in term_dict.items():
            w = float(weights.get(name, 1.0))
            rv = w * np.asarray(v, dtype=np.float64) * dt
            integ[name] = float(rv.sum())
            disc_tot[name] = float((disc * rv).sum())
        return integ, disc_tot

    cur_integ, cur_disc = _totals(terms)
    alternate = None
    if early_fall_component is not None:
        spec = early_fall_component
        name = spec["term"]
        if name not in terms:
            raise KeyError(f"early_fall_component term {name!r} not in reward terms {sorted(terms)}")
        add = spec["w_time"] * np.maximum(0.0, spec["race_s"] - t) * fell / dt
        alt_terms = {k: np.asarray(v, dtype=np.float64).copy() for k, v in terms.items()}
        alt_terms[name] = alt_terms[name] + add
        alt_integ, alt_disc = _totals(alt_terms)
        alternate = {
            "per_term_integrated": alt_integ,
            "per_term_discounted": alt_disc,
            "return_undiscounted": float(sum(alt_integ.values())),
            "return_discounted": float(sum(alt_disc.values())),
            "delta_discounted": float(sum(alt_disc.values()) - sum(cur_disc.values())),
        }

    n_falls = int(np.count_nonzero(fell > 0.5))
    if early_fall_component is None:
        verdict = "SCORED"
    elif n_falls == 0 or alternate["delta_discounted"] == 0.0:
        verdict = "UNRESOLVED"
    else:
        verdict = "CONTRAST_PRESENT"

    return {
        "n_ticks": n,
        "falls": n_falls,
        "per_term_integrated": cur_integ,
        "per_term_discounted": cur_disc,
 "return_undiscounted": float(sum(cur_integ.values())),
        "return_discounted": float(sum(cur_disc.values())),
        "alternate": alternate,
        "verdict": verdict,
    }


def analyze_contrast(trajs):
    """H-R1/H-R2 stratified analysis over scored trajectories (Task 2, BLK-04).

    Each traj: {"score": score_reward result, "seed": int, "first_meter_s": float|None,
    "finish_s": float|None, "fell": bool, "finished": bool}.
    Strata: clean_finish (finished and not fell), fall_dnf (fell and not finished), fall_finished.
    A DNF (fast prefix but fell, did not finish) NEVER enters the clean-finisher H-R1 pairing.
    H-R1 (clean pairs): same-seed pairs with a consistent objective-speed ordering (earlier first
    meter AND earlier finish); an inversion is when the current and alternate reward returns order
    the faster/slower pair oppositely. H-R2 (fall stratum): the same over fall trajectories.
    verdict: UNRESOLVED when no trajectory fell (no contrast to identify the fall-vs-speed
    tradeoff), else CONTRAST_PRESENT. Per-step vx bins stay descriptive; an offline inversion is an
    objective preference on sampled trajectories, not proof of why PPO learned the gait
    (PPO_CAUSAL_ATTRIBUTION = NOT_IDENTIFIED is legal)."""
    clean = [t for t in trajs if t["finished"] and not t["fell"]]
    dnf = [t for t in trajs if t["fell"] and not t["finished"]]
    fall_fin = [t for t in trajs if t["fell"] and t["finished"]]
    any_fall = any(t["fell"] for t in trajs)

    def _alt_return(t):
        a = t["score"].get("alternate")
        return a["return_discounted"] if a else t["score"]["return_discounted"]

    def _inversions(group):
        pairs = inv = 0
        by_seed = {}
        for t in group:
            by_seed.setdefault(t["seed"], []).append(t)
        for ts in by_seed.values():
            for i in range(len(ts)):
                for j in range(i + 1, len(ts)):
                    a, b = ts[i], ts[j]
                    if None in (a["first_meter_s"], b["first_meter_s"], a["finish_s"], b["finish_s"]):
                        continue
                    a_faster = a["first_meter_s"] < b["first_meter_s"] and a["finish_s"] < b["finish_s"]
                    b_faster = b["first_meter_s"] < a["first_meter_s"] and b["finish_s"] < a["finish_s"]
                    if not (a_faster or b_faster):
                        continue
                    pairs += 1
                    fast, slow = (a, b) if a_faster else (b, a)
                    cur_flip = fast["score"]["return_discounted"] < slow["score"]["return_discounted"]
                    alt_flip = _alt_return(fast) < _alt_return(slow)
                    if cur_flip != alt_flip:
                        inv += 1
        return pairs, inv

    p1, i1 = _inversions(clean)
    p2, i2 = _inversions(dnf + fall_fin)
    return {
        "strata": {"clean_finish": sorted(t["seed"] for t in clean),
                   "fall_dnf": sorted(t["seed"] for t in dnf),
                   "fall_finished": sorted(t["seed"] for t in fall_fin)},
        "excluded_dnf_from_hr1": sorted(t["seed"] for t in dnf),
        "hr1": {"pairs": p1, "inversions": i1, "resolvable": p1 > 0},
        "hr2": {"pairs": p2, "inversions": i2, "resolvable": p2 > 0},
        "verdict": "UNRESOLVED" if not any_fall else "CONTRAST_PRESENT",
    }


def per_step_speed_alignment(per_steps, vels):
    """PRIMARY test: is the per-step reward aligned with forward speed?

    Pool every step's total reward against its forward velocity (Pearson + quartile bins).
    The episode-level view cannot answer this: sn3's episode finish times span only ~2.28-2.35 s,
    so an episode-level return-vs-finish_time correlation has ~zero variance and can only yield a
    null. Returns {"n_steps", "pearson_r", "bins", "verdict"}; pearson_r is None when there is
    not enough variance to correlate.
    """
    rs = np.concatenate(per_steps) if len(per_steps) else np.array([])
    vs = np.concatenate(vels) if len(vels) else np.array([])
    if len(rs) < 10 or float(np.std(vs)) == 0:
        return {"n_steps": int(len(rs)), "pearson_r": None, "bins": [],
                "verdict": "not enough variance to correlate"}
    corr = float(np.corrcoef(rs, vs)[0, 1])
    q = np.quantile(vs, [0.25, 0.5, 0.75])
    bins = []
    for lo, hi, lab in ((-np.inf, q[0], "slow"), (q[0], q[2], "mid"), (q[2], np.inf, "fast")):
        m = (vs > lo) & (vs <= hi) if lo > -np.inf else (vs <= hi)
        if m.sum():
            bins.append({"label": lab, "mean_vx": float(vs[m].mean()),
                         "mean_reward": float(rs[m].mean()), "n": int(m.sum())})
    verdict = ("reward RISES with speed (speed-aligned at the step level)" if corr > 0.05 else
               ("reward FALLS with speed (conservative shaping)" if corr < -0.05 else
                "reward ~flat in speed (no step-level speed push)"))
    return {"n_steps": int(len(rs)), "pearson_r": corr, "bins": bins, "verdict": verdict}


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--submission", required=True)
    ap.add_argument("--config", required=True)
    ap.add_argument("--seeds", default="8-39")
    ap.add_argument("--json", default=None)
    ap.add_argument("--program", default=None)
    a = ap.parse_args()

    cfg_path = Path(a.config).resolve()
    cfg_mod = train.load_config(cfg_path)
    if callable(getattr(cfg_mod, "after_set", None)):
        cfg_mod.after_set()
    challenge = train.config_challenge(cfg_mod, cfg_path)
    prog_path = train.resolve(a.program or cfg_mod.PROGRAM)
    compiled = train.compile_program(challenge, prog_path,
                                     HERE / "home" / "m0_replay" / f"compiled-{Path(prog_path).stem}.json")
    env_cfg = train.env_config(cfg_mod, challenge, compiled)
    runner = load_runner((Path(a.submission) / "policy.mlp.json").resolve())
    params = dict(getattr(cfg_mod, "REWARD_PARAMS", {}))
    info = env_cfg["info"]
    cols = columns(info)
    fell_i = LAYOUT["fell"][0]

    seeds = parse_seeds(a.seeds)
    episodes, per_steps, vels, S_list = [], [], [], []
    for s in seeds:
        S, total_t, ft, fell = rollout(env_cfg, runner, cols, fell_i, s)
        rec, ps, v = audit_episode(info, cfg_mod, params, S)
        rec.update(seed=s, total_t=total_t, finished=bool(ft < 29.9), fell=fell)
        episodes.append(rec)
        per_steps.append(ps)
        vels.append(v)
        S_list.append(S)

    term_names = sorted(episodes[0]["terms"].keys()) if episodes else []
    fin = [e for e in episodes if e["finished"]]
    nfall = sum(1 for e in episodes if e["fell"])

    print(f"== E09-P2 reward audit: {a.submission} on {a.config} ==")
    print(f"{len(episodes)} seeds, finished {len(fin)}/{len(episodes)}, falls {nfall}/{len(episodes)}\n")

    # PRIMARY: per-step reward vs forward velocity (pooled over all steps of all episodes)
    al = per_step_speed_alignment(per_steps, vels)
    if al["pearson_r"] is None:
        print("PER-STEP reward vs vx: not enough variance to correlate")
    else:
        print(f"PER-STEP reward vs vx (n={al['n_steps']} steps): Pearson r = {al['pearson_r']:+.3f}")
        print("  vx quartile bins (m/s): ")
        for b in al["bins"]:
            print(f"  {b['label']:>4} vx {b['mean_vx']:+.2f} m/s -> mean reward/step {b['mean_reward']:+8.2f} (n={b['n']})")
        print(f"  => {al['verdict']}")

    # SECONDARY: per-episode term breakdown
    print(f"\nPER-EPISODE reward terms (totals; {'finished' if fin else ''}):")
    print(f"{'seed':>5}{'total_t':>9}{'fin':>5}{'fell':>6}{'return':>10}   " + "  ".join(f"{t:>9}" for t in term_names))
    for e in episodes:
        print(f"{e['seed']:>5}{e['total_t']:>9.3f}{str(e['finished'])[0]:>5}{str(e['fell'])[0]:>6}"
              f"{e['return']:>10.1f}   " + "  ".join(f"{e['terms'][t]:>9.1f}" for t in term_names))

    if len(fin) >= 3:
        r = np.array([e["return"] for e in fin])
        t = np.array([e["total_t"] for e in fin])
        if np.std(t) > 0 and np.std(r) > 0:
            print(f"\nepisode-level return vs total_t (finished, n={len(fin)}): Pearson r = "
                  f"{float(np.corrcoef(r, t)[0, 1]):+.3f}  (weak here: sn3 finish times barely vary)")
        else:
            print("\nepisode-level return vs total_t: zero variance (sn3 finish times identical) -- null by construction")

    # SHAPING: the front-loaded fall penalty, quantified from REWARD_PARAMS (not measured)
    race_s = float(getattr(cfg_mod, "RACE_S", 30.0))
    print(f"\nFALL-term shaping (front-loaded; fall_pen={params.get('fall_pen')}, w_time={params.get('w_time')}, RACE_S={race_s:g}):")
    for tt in (0.0, 15.0, race_s):
        pen = -(params["fall_pen"] + params["w_time"] * max(0.0, race_s - tt)) / 0.02
        print(f"  a fall at t={tt:5.1f}s costs {pen:9.1f} per step while fell=1")
    if nfall == 0:
        print("  CAVEAT: sn3 never falls, so this launch risk-aversion is invisible in the replay above; it could")
        print("  still have shaped a conservative launch gait. Testing it needs a faster/fall-prone gait, not sn3.")

    # TASK 2 (BLK-04): score_reward current vs alternate (fall remaining-time removed) + H-R1/H-R2.
    gamma = float(getattr(cfg_mod, "GAMMA", 0.99))
    comp = {"term": "fall", "w_time": params.get("w_time", 0.5), "race_s": race_s}
    reward_terms = train.reward_fn(cfg_mod, params)
    weights = trainer_weights(cfg_mod, term_names)
    unpack = make_unpack(info)
    trajs = []
    for S, e in zip(S_list, episodes):
        duck = unpack(S)
        # Canonical first-meter criterion (m0_replay.first_meter_bracket: metric >= bar, t_at = the
        # crossing tick's time). H-R1's "earlier first meter" ordering binds to this same identity.
        cross = np.where(duck["metric"] >= 1.0)[0]
        first_meter_s = float(duck["t"][cross[0]]) if len(cross) else None
        sc = score_reward(S, unpack, reward_terms, weights, dt=DT, gamma=gamma, early_fall_component=comp)
        trajs.append({"score": sc, "seed": e["seed"], "first_meter_s": first_meter_s,
                      "finish_s": e["total_t"] if e["finished"] else None,
                      "fell": e["fell"], "finished": e["finished"]})
    an = analyze_contrast(trajs)
    print(f"\nTASK 2 scorer (BLK-04): current vs alternate (fall remaining-time removed, RACE_S={race_s:g}, gamma={gamma}):")
    for tr in trajs:
        sc = tr["score"]
        alt_d = sc["alternate"]["delta_discounted"] if sc["alternate"] else 0.0
        fm = tr["first_meter_s"]
        fm_s = f"{fm:.3f}s" if fm is not None else "  n/a"
        print(f"  seed {tr['seed']:>3}: return_disc {sc['return_discounted']:+9.3f}  delta {alt_d:+8.3f}  "
              f"falls {sc['falls']}  1st-meter {fm_s}  verdict {sc['verdict']}")
    print(f"  strata: clean_finish {an['strata']['clean_finish']}  fall_dnf {an['strata']['fall_dnf']}  fall_finished {an['strata']['fall_finished']}")
    print(f"  H-R1 (clean pairs): {an['hr1']['inversions']} inversions / {an['hr1']['pairs']} pairs (resolvable {an['hr1']['resolvable']})")
    print(f"  H-R2 (fall stratum): {an['hr2']['inversions']} inversions / {an['hr2']['pairs']} pairs (resolvable {an['hr2']['resolvable']})")
    print(f"  => {an['verdict']}  (DNF excluded from H-R1: {an['excluded_dnf_from_hr1']})")
    if a.json:
        Path(a.json).write_text(json.dumps({"seeds": seeds, "params": params, "episodes": episodes}, indent=1))
        print(f"\n-> {a.json}")
    return 0


if __name__ == "__main__":
    sys.exit(main())