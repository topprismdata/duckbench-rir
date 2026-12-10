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


def rollout(env_cfg, runner, cols, fell_i, seed: int):
    """Replay one episode through m0_replay.replay_one (the instrumented stock loop; the copied
    physics loop is retired per plan Task 1). Return the full state rows + episode telemetry."""
    S = []

    def on_transition(st, term, trunc):
        S.append(st.copy())  # rows are retained: copy per the hook contract

    rec = replay_one(env_cfg, runner, cols, fell_i, seed, on_transition=on_transition)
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
    episodes, per_steps, vels = [], [], []
    for s in seeds:
        S, total_t, ft, fell = rollout(env_cfg, runner, cols, fell_i, s)
        rec, ps, v = audit_episode(info, cfg_mod, params, S)
        rec.update(seed=s, total_t=total_t, finished=bool(ft < 29.9), fell=fell)
        episodes.append(rec)
        per_steps.append(ps)
        vels.append(v)

    term_names = sorted(episodes[0]["terms"].keys()) if episodes else []
    fin = [e for e in episodes if e["finished"]]
    nfall = sum(1 for e in episodes if e["fell"])

    print(f"== E09-P2 reward audit: {a.submission} on {a.config} ==")
    print(f"{len(episodes)} seeds, finished {len(fin)}/{len(episodes)}, falls {nfall}/{len(episodes)}\n")

    # PRIMARY: per-step reward vs forward velocity (pooled over all steps of all episodes)
    rs = np.concatenate(per_steps)
    vs = np.concatenate(vels)
    if len(rs) >= 10 and np.std(vs) > 0:
        corr = float(np.corrcoef(rs, vs)[0, 1])
        q = np.quantile(vs, [0.25, 0.5, 0.75])
        print(f"PER-STEP reward vs vx (n={len(rs)} steps): Pearson r = {corr:+.3f}")
        print(f"  vx quartile bins (m/s): " + ", ".join(f"[{vs[vs <= q[0]].mean():.2f}]" if False else "" for _ in []))
        for lo, hi, lab in ((-np.inf, q[0], "slow"), (q[0], q[2], "mid"), (q[2], np.inf, "fast")):
            m = (vs > lo) & (vs <= hi) if lo > -np.inf else (vs <= hi)
            if m.sum():
                print(f"  {lab:>4} vx {vs[m].mean():+.2f} m/s -> mean reward/step {rs[m].mean():+8.2f} (n={m.sum()})")
        verdict = "reward RISES with speed (speed-aligned at the step level)" if corr > 0.05 else (
            "reward FALLS with speed (conservative shaping)" if corr < -0.05 else "reward ~flat in speed (no step-level speed push)")
        print(f"  => {verdict}")
    else:
        print("PER-STEP reward vs vx: not enough variance to correlate")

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

    if a.json:
        Path(a.json).write_text(json.dumps({"seeds": seeds, "params": params, "episodes": episodes}, indent=1))
        print(f"\n-> {a.json}")
    return 0


if __name__ == "__main__":
    sys.exit(main())