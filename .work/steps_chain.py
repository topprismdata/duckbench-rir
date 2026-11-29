"""Steps v4 chain rebuilt on this machine: t0 -> s2 -> s2b -> s2c, gated stage by stage.

The r14 chain that set the 5.70 s record (r14/STEPS.md, kb/K03):

    t0  (e21_t0_s202)  5 Mac-min  head 0.6  from the library's steps-starter@1   -> 8-71  6.60
    s2  (r14_s2)       5 Mac-min  head 0.72 init t0                               -> 8-71  6.372
    s2b (r14_s2b)     20 Mac-min  head 0.72 init s2                               -> 8-71  5.71  (submitted 5.70)
    s2c (never run)   20 Mac-min  head 0.72 init s2b   <- the untried lever (kb/K03: longer
                                                          continuation is where the gain was)

The intermediate weights are not in the repo (.mlp.bin is gitignored), so the chain is rebuilt
from the library's steps-starter@1. Only `train.py` charges the budget (the local `duckbench
simulate` gate does not), and train.py's own deadline re-reads budget.json every iteration.

Why wall-clock and not steps: one PPO iteration = one batch (64 steps x 128 envs = 8192 env steps)
and the KL/LR schedule is off for these configs (no DESIRED_KL_END), so a stage's learning is
driven by iterations. The Mac's iterations per stage are the targets below; the wall-clock each
stage needs here depends on this box's per-iteration cost, which is measured, not assumed.

Gates: after every stage the exported policy is scored locally with the same CLI the Mac used
(`duckbench simulate steps <submission> --seeds 8-71`) and compared with the repo's recorded
value. A stage that does not improve on the previous stage aborts the chain (the premise of the
recipe is broken); a stage far from the Mac's number is flagged but continues (this box's CPU
learner is not the Mac's MLX one, so the same iteration count need not give the same policy).

Resumable: progress is written to .work/chain_progress.json after every stage, and a stage whose
checkpoint and passing gate are already on disk is skipped, so an interrupted chain resumes.

Usage:  python .work/steps_chain.py            # run the whole chain
        python .work/steps_chain.py --only s2c # one stage
"""
import argparse
import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
KIT = ROOT / "duck-rl"
PY = KIT / ".venv/Scripts/python.exe"
WORK = ROOT / ".work"
CLI = ROOT / "sources/dbcli/node_modules/.bin/duckbench.cmd"
PROGRESS = WORK / "chain_progress.json"
LOGDIR = WORK

# The Mac's per-stage iteration counts (its logged env steps / 8192 = one PPO iteration's batch) and
# its local 8-71 results (kb/K03, r14/STEPS.md).
STAGES = [
    dict(label="omp_st_t0", config="configs/e21/t0.py", seed=202, init=None,
         iters=1091, recorded=6.60, note="t0: head 0.6 from the library move"),
    dict(label="omp_st_s2", config="configs/e4/steps072.py", seed=702, init="omp_st_t0",
         iters=971, recorded=6.372, note="s2: head 0.72, 5-min fine-tune"),
    dict(label="omp_st_s2b", config="configs/e4/steps072.py", seed=711, init="omp_st_s2",
         iters=3631, recorded=5.71, note="s2b: 20-min continuation -> the 5.70 record"),
    dict(label="omp_st_s2c", config="configs/e4/steps072.py", seed=721, init="omp_st_s2b",
         iters=3631, recorded=None, note="s2c: another 20-min continuation (the untried lever)"),
]

# The Mac's in-loop TS eval sampled every ~151 iterations (every_s=50 wall-clock at its 0.33 s per
# iteration). The same sampling density here is every_s=275 at ~1.83 s per iteration: the same
# number of candidates per iteration, and a far smaller share of the box's CPU than a 19 s local
# eval every 50 wall-clock seconds would cost.
TS_EVERY_S = 275
CAL_MINUTES = 6.0        # the calibration run: this box's steady-state seconds per iteration
SAFETY = 1.20            # wall-clock margin over the measured rate (so the target iterations are reached
                         # even if the box slows down by up to 20% while training)

# Per-stage wall-clock override (minutes). The stage length is wall-clock only -- train.py has
# no step cap -- so the minutes decide how many iterations the stage actually gets. s2b was
# under-served once (2960 of the Mac's 3631 iterations, because the machine's rate degraded
# mid-run and the allocation had been fixed from the calibration) and s2c was over-allocated
# once (276 min, because the rate was read off the export tail). These overrides set the
# wall clock so each stage lands at or above the Mac's iteration count:
#   s2b: 170 min at ~2.0 s/iter -> ~5000 iterations (Mac: 3631)
#   s2c: 276 min at ~2.0 s/iter -> ~8000 iterations (Mac: 3631)
# Both are supersets of the Mac's stage, i.e. the continuation is at least as long as the
# recipe asks for; the actual iteration counts are recorded in chain_progress.json.
STAGE_MINUTES = {"omp_st_s2b": 215.0, "omp_st_s2c": 450.0}

# Per-stage checkpoint / eval cadence. Two separate concerns:
#  - Candidates: the kit exports the best-by-TS checkpoint, and picking "the best of N noisy
#    candidates" is a multiple-testing problem -- the more candidates, the likelier a lucky one.
#    The Mac's own s2b produced ~24 candidates per stage; aim for the same. Candidates per stage
#    = stage_iterations / (CKPT_EVERY / 8192).
#  - Eval freshness: the in-loop eval scores the newest checkpoint every TS_EVERY_S seconds, so
#    the checkpoint cadence must not be slower than the eval cadence or evals re-score a stale
#    checkpoint (wasting CPU that competes with the env workers).
# s2b is already running with --ckpt-every 1M (its candidates ~31); s2c is sized for ~24.
STAGE_CKPT_EVERY = {"omp_st_s2c": 2_750_000}
STAGE_TS_EVERY_S = {"omp_st_s2c": 1200}
CKPT_EVERY = 1_000_000


def log(msg):
    print(f"[chain] {msg}", flush=True)


def env():
    e = dict(os.environ)
    e["DUCKBENCH_HOME"] = str(ROOT / ".duckbench-home")
    e["DUCKBENCH_NO_UPLOAD"] = "1"
    e["PATH"] = str(ROOT / "sources/dbcli/node_modules/.bin") + os.pathsep + e.get("PATH", "")
    return e


def budget_left_s():
    """Seconds left under budget.json (the kit's own accounting, no charge for reading it)."""
    sys.path.insert(0, str(KIT))
    from duck_rl import budget
    return budget.left_s()


def read_log_tail(label):
    """The training log's iteration lines: [(it, steps, t)]."""
    p = LOGDIR / f"{label}.log"
    if not p.exists():
        return []
    out = []
    for m in re.finditer(r"it +(\d+) steps +(\d+) t +(\d+)s sps +(\d+)", p.read_text(encoding="utf-8", errors="replace")):
        out.append((int(m.group(1)), int(m.group(2)), int(m.group(3))))
    return out


def seconds_per_iter(label):
    """This box's steady-state seconds per iteration.

    Measured from the MIDDLE of the run, not its tail: the last log lines come after the
    final checkpoint export and the final TS eval, so the tail's rate is inflated (3.8 s/iter
    measured that way while the training itself was doing ~2.0). The median of the per-interval
    rates over the middle half of the run is robust to both ends.
    """
    rows = read_log_tail(label)
    if len(rows) < 4:
        return None
    lo = len(rows) // 4
    hi = max(lo + 1, (3 * len(rows)) // 4)
    rates = []
    for (_, s0, t0), (_, s1, t1) in zip(rows[lo:hi - 1], rows[lo + 1:hi]):
        if s1 > s0 and t1 > t0:
            rates.append((t1 - t0) / ((s1 - s0) / 8192.0))
    if not rates:
        return None
    rates.sort()
    return rates[len(rates) // 2]


def iters_done(label):
    """The iterations the run actually completed (the log's last 'it N')."""
    rows = read_log_tail(label)
    return rows[-1][0] if rows else None


def running_labels():
    """Labels of train.py runs that are still alive (a previous driver may have been killed
    mid-stage; its training must be adopted, not duplicated)."""
    ps = subprocess.run(
        ["powershell", "-NoProfile", "-Command",
         "Get-CimInstance Win32_Process -Filter \"Name='python.exe'\" | Where-Object { "
         "$_.CommandLine -like '*train.py*' } | ForEach-Object { $_.CommandLine }"],
        capture_output=True, text=True)
    out = []
    for line in (ps.stdout or "").splitlines():
        m = re.search(r"--label (\S+)", line)
        if m:
            out.append(m.group(1))
    return out


def wait_for_stage(label, timeout_s=4 * 3600):
    """Wait until a train.py for `label` is gone."""
    t0 = time.time()
    while time.time() - t0 < timeout_s:
        if label not in running_labels():
            return True
        time.sleep(30)
    return False


def run_train(label, config, seed, init, minutes):
    cmd = [str(PY), "train.py", "--config", config, "--label", label,
           "--minutes", f"{minutes:.1f}", "--seed", str(seed), "--learner-threads", "4",
           "--ts-every-s", str(STAGE_TS_EVERY_S.get(label, TS_EVERY_S)),
           "--ckpt-every", str(STAGE_CKPT_EVERY.get(label, CKPT_EVERY))]
    if init:
        cmd += ["--init", f"home/runs/{init}/ckpt.pt"]
    logfile = LOGDIR / f"{label}.log"
    log(f"{label}: {' '.join(cmd[1:])}")
    t0 = time.time()
    with open(logfile, "w", encoding="utf-8") as fh:
        rc = subprocess.call(cmd, cwd=str(KIT), stdout=fh, stderr=subprocess.STDOUT, env=env())
    log(f"{label}: train.py rc={rc} in {time.time() - t0:.0f}s")
    return rc


def gate(label, seeds):
    """Score the stage's exported policy locally; returns the best-half mean over the seeds.

    The kit exports the whole submission (program.json + policy.mlp.json + submission.json) into
    duck-rl/submissions/<label>/, NOT into home/runs/<label>/ (which only holds the checkpoints).
    The CLI resolves the sibling files relative to the submission's own directory, so the path
    matters: pointing at home/runs/<label>/submission.json fails with "the strategy's program ...
    is missing".
    """
    sub = KIT / "submissions" / label / "submission.json"
    if not sub.exists():
        log(f"{label}: no submission.json at {sub}")
        return None
    out = LOGDIR / f"gate_{label}_{seeds.replace('-', '_')}.json"
    cmd = [str(CLI), "simulate", "steps", str(sub), "--seeds", seeds, "--json"]
    with open(out, "w", encoding="utf-8") as fh:
        rc = subprocess.call(cmd, cwd=str(ROOT), stdout=fh, stderr=subprocess.STDOUT, env=env())
    if rc != 0:
        log(f"{label}: gate on {seeds} failed rc={rc}: {out.read_text(encoding='utf-8', errors='replace')[:200]}")
        return None
    d = json.loads(out.read_text(encoding="utf-8"))
    runs = d["seeds"]
    t = sorted(r["result"] if r["finished"] else 30.0 for r in runs)
    h = len(t) // 2
    res = dict(best_half=round(sum(t[:h]) / h, 3), mean=round(sum(t) / len(t), 3),
               finished=f"{sum(1 for x in runs if x['finished'])}/{len(runs)}")
    log(f"{label}: gate {seeds} -> {res}")
    return res


def load_progress():
    if PROGRESS.exists():
        try:
            return json.loads(PROGRESS.read_text(encoding="utf-8"))
        except Exception:
            pass
    return {}


def save_progress(p):
    PROGRESS.write_text(json.dumps(p, indent=1, ensure_ascii=False), encoding="utf-8")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", default=None, help="run only this stage")
    ap.add_argument("--cal-only", action="store_true", help="run the calibration and stop")
    args = ap.parse_args()

    WORK.mkdir(exist_ok=True)
    prog = load_progress()
    left = budget_left_s()
    log(f"budget left {left / 60:.1f} min")

    # --- calibrate: this box's seconds per iteration (a real run of the first stage's config) ---
    spi = prog.get("seconds_per_iter")
    if spi is None:
        label = "omp_cal"
        log(f"calibration: {label} for {CAL_MINUTES} min")
        run_train(label, STAGES[0]["config"], 999, None, CAL_MINUTES)
        spi = seconds_per_iter(label)
        if spi is None:
            log("calibration gave no rate; aborting before spending the chain's budget")
            return 1
        prog["seconds_per_iter"] = spi
        save_progress(prog)
        log(f"calibration: {spi:.2f} s/iteration")
        if args.cal_only:
            return 0
        left = budget_left_s()

    stages = [s for s in STAGES if not args.only or s["label"] == args.only]
    prev_local = prog.get("last_local")

    for st in stages:
        label = st["label"]
        done = prog.get("stages", {}).get(label)
        ckpt = KIT / "home/runs" / label / "ckpt.pt"
        sub = KIT / "submissions" / label / "submission.json"
        if done and done.get("ok") and ckpt.exists():
            log(f"{label}: already done (local {done.get('local')}), skipping")
            prev_local = done.get("local", prev_local)
            continue
        # Trained but not gated (e.g. the gate command failed): the weights are there, so score
        # them instead of retraining.
        if done and not done.get("ok") and done.get("local") is None and ckpt.exists() and sub.exists():
            log(f"{label}: trained but not gated; scoring the existing export")
            g71 = gate(label, "8-71")
            g39 = gate(label, "8-39")
            g07 = gate(label, "0-7")
            local = g71["best_half"] if g71 else None
            rec = st["recorded"]
            if local is None:
                log(f"{label}: gate still failing; stopping the chain")
                return 1
            reason = "ok" if (rec is None or local <= rec + 0.4) else f"local {local} far from the Mac's {rec}"
            prog.setdefault("stages", {})[label] = dict(
                ok=True, local=local, recorded=rec, gate_8_71=g71, gate_8_39=g39, gate_0_7=g07,
                iters_target=st["iters"], iters_done=done.get("iters_done"), minutes=done.get("minutes"),
                reason=reason, seconds_per_iter=prog.get("seconds_per_iter"))
            save_progress(prog)
            log(f"{label}: local {local} (Mac {rec}) -> {reason}")
            prev_local = local
            continue

        # A previous driver may have been killed while this stage's train.py was still running:
        # adopt it (wait for it to finish, then gate it) instead of starting a second one.
        if label in running_labels():
            log(f"{label}: a train.py for it is already running; waiting for it to finish")
            wait_for_stage(label)
            g71 = gate(label, "8-71")
            g39 = gate(label, "8-39")
            g07 = gate(label, "0-7")
            local = g71["best_half"] if g71 else None
            rec = st["recorded"]
            ok = local is not None and (prev_local is None or local < prev_local - 0.02)
            reason = "ok" if ok else (f"local {local} did not improve on {prev_local}" if local else "gate failed")
            prog.setdefault("stages", {})[label] = dict(
                ok=ok, local=local, recorded=rec, gate_8_71=g71, gate_8_39=g39, gate_0_7=g07,
                iters_target=st["iters"], iters_done=iters_done(label), minutes=None,
                reason=reason, seconds_per_iter=prog.get("seconds_per_iter"))
            save_progress(prog)
            log(f"{label}: local {local} (Mac {rec}), {iters_done(label)} iters -> {reason}")
            if not ok:
                log(f"{label}: gate failed ({reason}); stopping the chain")
                return 1
            prev_local = local
            continue

        minutes = STAGE_MINUTES.get(label) or (st["iters"] * spi * SAFETY / 60.0)
        minutes = min(minutes, max(0.0, left - 60) / 60.0)
        if minutes < 5:
            log(f"{label}: only {minutes:.1f} min of budget left; stopping the chain")
            break
        log(f"{label}: {st['note']}; target {st['iters']} iters -> {minutes:.1f} min "
            f"(budget left {left / 60:.1f} min)")

        rc = run_train(label, st["config"], st["seed"], st["init"], minutes)
        left = budget_left_s()
        if rc != 0:
            log(f"{label}: training failed rc={rc}; stopping the chain")
            prog.setdefault("stages", {})[label] = dict(ok=False, rc=rc)
            save_progress(prog)
            return rc

        g71 = gate(label, "8-71")
        g39 = gate(label, "8-39")
        g07 = gate(label, "0-7")
        spi_new = seconds_per_iter(label)
        if spi_new:
            spi = spi_new
            prog["seconds_per_iter"] = spi
        local = g71["best_half"] if g71 else None
        rec = st["recorded"]
        ok = True
        if local is None:
            ok = False
            reason = "gate failed"
        elif prev_local is not None and local >= prev_local - 0.02:
            ok = False
            reason = f"no improvement on the previous stage ({prev_local} -> {local})"
        elif rec is not None and local > rec + 0.4:
            reason = f"local {local} is far from the Mac's {rec} (different learner; continuing)"
        else:
            reason = "ok"
        prog.setdefault("stages", {})[label] = dict(
            ok=ok, local=local, recorded=rec, gate_8_71=g71, gate_8_39=g39, gate_0_7=g07,
            iters_target=st["iters"], iters_done=iters_done(label), minutes=minutes,
            reason=reason, seconds_per_iter=spi)
        save_progress(prog)
        log(f"{label}: local {local} (Mac {rec}), {iters_done(label)}/{st['iters']} iters -> {reason}")
        if not ok:
            log(f"{label}: gate failed ({reason}); stopping the chain")
            return 1
        prev_local = local

    log("chain finished")
    return 0


if __name__ == "__main__":
    sys.exit(main())
