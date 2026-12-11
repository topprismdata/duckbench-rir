#!/usr/bin/env python3
"""DG-14 - black-box search over the exported policy's LAST LAYER (DuckBench Sprint v6).

The protocol was registered BEFORE any search, in
`docs/decisions/2026-12-11-sprint-post-A3-gates.md` (appendix 5, 2026-12-12), and amended by the
GPT protocol review round 1 (`kb/external/gpt-dg14-review-r1.raw.md`, gates G04-G10):

  * search only the last layer + its bias of `duck-mlp/1`
    (128x14 weights + 14 biases = 1806 of the 197896 parameters in the blob);
  * DEV band = seeds 32-63 (32 seeds) - the only seeds the search may ever see; a fixed set,
    reused for every candidate (common random numbers), because `simulate` is deterministic per
    seed, so the failure mode is selection bias on the dev band, not evaluation noise;
  * CONFIRM band = seeds 472-855 (384 seeds) - the already-staged denominator. Untouched by the
    search; evaluated exactly once for exactly ONE precommitted finalist, same machine, paired
    per seed and per panel. THIS TOOL REFUSES TO TOUCH THAT BAND (see `_guard_band`);
  * third band 856-879 stays reserved for the in-loop evals so the three never overlap;
  * G04 the dev fitness is pinned to best-16-of-32 (same 50 % selection fraction as the official
    best-12-of-24), with 10 ms as a SCREENING threshold, not an evidential one;
  * G05 one global sigma (bounded by the calibration ladder), fixed separate scaling for weights
    and biases, and a functional calibration of sigma on the dev band before the search;
  * G06 stability is a HARD feasibility constraint (not a weighted penalty): total fall events,
    seeds with a fall, clean finishes and DNF are tracked separately and a candidate that is
    faster while less stable is ineligible;
  * G09 serial and parallel evaluation must be shown to give identical per-seed rows before the
    search is allowed to use more than one worker;
  * implementation invariant: the mutable byte interval is exactly [784360, 791584) - the
    preceding 784360 bytes must stay byte-identical to the baseline, and a zero-mutation
    round-trip must reproduce the complete baseline blob.

Usage (run it where the duckbench CLI lives - the campaign's Windows box):

  dg14_es.py --mode selftest  --base-dir DIR --cli PATH/TO/main.js --seeds 32-63
  dg14_es.py --mode calibrate --base-dir DIR --cli PATH/TO/main.js --seeds 32-63 --out cal.jsonl
  dg14_es.py --mode search    --base-dir DIR --cli PATH/TO/main.js --seeds 32-63 \
             --population 32 --generations 150 --out log.jsonl --workers 2

`--base-dir` must hold the four files the TS sim reads: strategy.json, program.json,
policy.mlp.json and policy.mlp.bin (little-endian float32, 197896 values).
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np

# Official scoring rule, as the CLI states it: a run that never finishes counts as 30 s.
DNF_SECONDS = 30.0
CONFIRM_BAND = (472, 855)
RESERVED_BAND = (856, 879)
DEV_BAND = (32, 63)
BASE_FILES = ("strategy.json", "program.json", "policy.mlp.json")


# ----------------------------------------------------------------------------- policy plumbing


def load_spec(base_dir: Path) -> dict:
    return json.loads((base_dir / "policy.mlp.json").read_text(encoding="utf-8"))


def last_layer_offsets(spec: dict) -> tuple[slice, slice]:
    """(weights, bias) index slices of the last layer inside the flat float32 blob."""
    last = spec["layers"][-1]
    w0 = int(last["weight_offset"])
    b0 = int(last["bias_offset"])
    n_w = int(last["in"]) * int(last["out"])
    n_b = int(last["out"])
    return slice(w0, w0 + n_w), slice(b0, b0 + n_b)


def mutable_byte_range(spec: dict) -> tuple[int, int]:
    """The byte interval the search may touch: [start, end) of the float32 blob."""
    w, b = last_layer_offsets(spec)
    return w.start * 4, b.stop * 4


def read_blob(path: Path) -> np.ndarray:
    return np.fromfile(path, dtype="<f4")


def theta_of(blob: np.ndarray, w: slice, b: slice) -> np.ndarray:
    return np.concatenate([blob[w], blob[b]]).astype(np.float64)


def blob_with_theta(blob: np.ndarray, w: slice, b: slice, theta: np.ndarray) -> np.ndarray:
    out = blob.copy()
    n_w = w.stop - w.start
    out[w] = theta[:n_w].astype(np.float32)
    out[b] = theta[n_w:].astype(np.float32)
    return out


def materialize(base_dir: Path, cand_dir: Path, blob: np.ndarray) -> None:
    """Write a candidate directory the TS sim can read (same four file names).

    One directory per candidate: concurrent evaluations must never share a writable path.
    """
    cand_dir.mkdir(parents=True, exist_ok=True)
    for name in BASE_FILES:
        shutil.copyfile(base_dir / name, cand_dir / name)
    blob.tofile(cand_dir / "policy.mlp.bin")


def bytes_outside_mutation(base: bytes, candidate: bytes, spec: dict) -> bool:
    """True when the candidate differs from the base only inside the mutable interval."""
    lo, hi = mutable_byte_range(spec)
    return base[:lo] == candidate[:lo] and base[hi:] == candidate[hi:]


# --------------------------------------------------------------------------------- evaluation


def _parse_cli_json(raw: bytes) -> dict:
    text = raw.decode("utf-8-sig", "replace").strip()
    start = text.find("{")
    if start < 0:
        raise ValueError("no JSON object in CLI output")
    return json.loads(text[start:])


def expected_seeds(seeds: str) -> set:
    """The seed set a `--seeds a-b` call must return."""
    lo, _, hi = seeds.partition("-")
    a = int(lo)
    b = int(hi or lo)
    return set(range(a, b + 1))


def run_cli(cli: str, cand_dir: Path, seeds: str, challenge: str = "sprint", timeout: int = 120, runner=None) -> dict:
    """One `simulate` call -> {seed: {t, finished, falls}} (raise on an invalid run).

    The CLI has been observed to return a SUBSET of the requested seeds while still reporting
    `valid: true` - under concurrency it silently dropped seeds. A partial seed set would change
    the denominator of the fitness (the best 16 of 26 instead of of 32), so the seed set is
    checked exactly here and a mismatch is an error, never a quiet average.

    The wall-clock bound is tight on purpose: a mutated policy can make the simulator SPIN
    (measured: one candidate burned 362 s of CPU and never returned), and an unbounded call would
    stall a whole generation. A normal evaluation of the 32-seed dev band takes ~2 s, so 120 s is
    a 60x margin.
    """
    cmd = [
        "node",
        str(cli),
        "simulate",
        challenge,
        "strategy.json",
        "--seeds",
        seeds,
        "--brief",
        "--json",
    ]
    if runner is None:
        proc = subprocess.run(cmd, cwd=str(cand_dir), capture_output=True, timeout=timeout)
        rc, out, err = proc.returncode, proc.stdout, proc.stderr
    else:
        rc, out, err = runner(cmd, str(cand_dir))
    if rc != 0:
        raise RuntimeError("CLI rc=%d: %s" % (rc, err.decode("utf-8", "replace")[:400]))
    payload = _parse_cli_json(out)
    if not payload.get("valid"):
        raise RuntimeError("CLI reported an invalid run: %s" % str(payload.get("errors"))[:300])
    rows = {}
    for r in payload.get("seeds") or []:
        rows[int(r["seed"])] = {
            "t": float(r["result"]),
            "finished": bool(r.get("finished", True)),
            "falls": int(r.get("falls", 0) or 0),
        }
    want = expected_seeds(seeds)
    if set(rows) != want:
        missing = sorted(want - set(rows))
        extra = sorted(set(rows) - want)
        raise RuntimeError(
            "seed set mismatch: got %d of %d seeds (missing %s, extra %s)"
            % (len(rows), len(want), missing[:8], extra[:8])
        )
    return {
        "rows": rows,
        "cli_result": payload.get("result"),
        "cli_finished": payload.get("finished"),
        "worst_result": payload.get("worst_result"),
    }


FITNESS_COUNTS = {"best12": 12, "best16": 16}  # best16 = the 50 % fraction of a 32-seed dev band


def fitness(rows: dict, mode: str = "best16") -> tuple[float, dict]:
    """Lower is better. A run that never finishes counts as 30 s (the official rule).

    best12 = mean of the fastest 12 (the official shape, for a 24-seed panel)
    best16 = mean of the fastest 16 of the 32 dev seeds (the same 50 % selection fraction, G04)
    mean   = mean over all dev seeds (diagnostic only)
    """
    times = np.array([r["t"] if r["finished"] else DNF_SECONDS for r in rows.values()], dtype=float)
    ordered = np.sort(times)
    n = ordered.size
    if mode in FITNESS_COUNTS:
        value = float(ordered[: min(FITNESS_COUNTS[mode], n)].mean())
    elif mode == "mean":
        value = float(ordered.mean())
    else:
        raise ValueError("unknown fitness mode %r" % mode)
    stats = stability_stats(rows)
    stats.update({"n_seeds": int(n), "mean": float(ordered.mean()), "worst": float(ordered[-1]), "best": float(ordered[0])})
    return value, stats


def stability_stats(rows: dict) -> dict:
    """G06: keep the four different stability quantities apart."""
    falls_total = int(sum(r["falls"] for r in rows.values()))
    seeds_with_fall = int(sum(1 for r in rows.values() if r["falls"] > 0))
    unfinished = int(sum(1 for r in rows.values() if not r["finished"]))
    clean = int(sum(1 for r in rows.values() if r["finished"] and r["falls"] == 0))
    return {
        "falls_total": falls_total,
        "seeds_with_fall": seeds_with_fall,
        "unfinished": unfinished,
        "clean_finishes": clean,
        "n_seeds": len(rows),
    }


def is_feasible(stats: dict, base: dict) -> tuple[bool, list[str]]:
    """G06 hard feasibility gate against the frozen baseline (never against the incumbent)."""
    reasons = []
    if stats["falls_total"] > base["falls_total"]:
        reasons.append("falls_total %d > base %d" % (stats["falls_total"], base["falls_total"]))
    if stats["seeds_with_fall"] > base["seeds_with_fall"]:
        reasons.append("seeds_with_fall %d > base %d" % (stats["seeds_with_fall"], base["seeds_with_fall"]))
    if stats["unfinished"] > base["unfinished"]:
        reasons.append("unfinished %d > base %d" % (stats["unfinished"], base["unfinished"]))
    if stats["clean_finishes"] < base["clean_finishes"]:
        reasons.append("clean_finishes %d < base %d" % (stats["clean_finishes"], base["clean_finishes"]))
    return (not reasons), reasons


# --------------------------------------------------------------------------------------- ES


def make_candidates(center: np.ndarray, n_pairs: int, sigma: float, scale: np.ndarray,
                   rng: np.random.Generator) -> np.ndarray:
    """Antithetic candidates around the centre: `center +/- sigma * scale * z`.

    The centre is the trained last layer, so a candidate is the trained policy plus a
    perturbation. The antithetic pair averages back to the centre - which is exactly why the
    update must truncate by rank.
    """
    z = rng.standard_normal((n_pairs, center.size)) * (sigma * scale)
    return np.concatenate([center + z, center - z], axis=0)


def build_generation(es, n_pairs: int) -> np.ndarray:
    """The candidate theta vectors of one generation: the centre plus the antithetic perturbation.

    `ES.sample` already returns centre +/- delta; adding the centre again would evaluate a
    doubled readout and report a flat result for the whole budget.
    """
    return es.sample(n_pairs)


class ES:
    """Antithetic, rank-weighted (mu+lambda) ES with one global sigma and elitism.

    The centre is the FULL last-layer vector of the policy being searched (the trained readout),
    never zero: `blob_with_theta` REPLACES the last layer with the given vector, so a centre of
    zeros would wipe the trained readout and every candidate would be pure noise.
    """

    def __init__(self, dim: int, sigma: float, scale: np.ndarray, rng: np.random.Generator, center=None):
        self.dim = dim
        self.sigma = float(sigma)
        self.scale = scale  # fixed per-coordinate scaling (weights vs biases)
        self.rng = rng
        self.center = np.zeros(dim) if center is None else np.asarray(center, dtype=float).copy()

    def sample(self, n_pairs: int) -> np.ndarray:
        return make_candidates(self.center, n_pairs, self.sigma, self.scale, self.rng)

    def update(self, thetas: np.ndarray, values: np.ndarray, keep: int) -> None:
        """Rank-weighted shift of the centre towards the best `keep` candidates."""
        order = np.argsort(values)
        best = thetas[order[:keep]]
        weights = np.arange(best.shape[0], 0, -1, dtype=float)
        weights /= weights.sum()
        self.center = self.center + (weights[:, None] * (best - self.center)).sum(axis=0)

    def adapt(self, success_rate: float, up: float = 1.2, down: float = 0.85) -> None:
        self.sigma = self.sigma * up if success_rate > 0.2 else self.sigma * down


def _guard_band(seeds: str) -> tuple[int, int]:
    """Refuse any seed range that touches the confirm or the reserved band."""
    lo, _, hi = seeds.partition("-")
    a, b = int(lo), int(hi or lo)
    for name, (c, d) in (("confirm", CONFIRM_BAND), ("reserved", RESERVED_BAND)):
        if a <= d and c <= b:
            raise SystemExit(
                "refusing to evaluate seeds %d-%d: it intersects the %s band %d-%d"
                % (a, b, name, c, d)
            )
    return a, b


# ------------------------------------------------------------------------------------- driver


def _new_candidate_dir(work: Path, tag: str) -> Path:
    """A fresh directory per candidate: concurrent evaluations never share a writable path."""
    return Path(tempfile.mkdtemp(prefix="cand_%s_" % tag, dir=str(work)))


def evaluate_candidate(
    base_dir: Path,
    work: Path,
    blob: np.ndarray,
    cli: str,
    seeds: str,
    tag: str,
    make_dir=_new_candidate_dir,
    runner=None,
    attempts: int = 2,
    timeout: int = 120,
) -> dict:
    """Evaluate one candidate in its own directory (never a shared writable path).

    A run that does not return exactly the requested seed set is retried once and then counted
    as a failure - a partial seed set must never reach the fitness.
    """
    last = None
    for attempt in range(max(1, attempts)):
        cand_dir = make_dir(work, "%s_a%d" % (tag, attempt))
        try:
            materialize(base_dir, cand_dir, blob)
            out = run_cli(cli, cand_dir, seeds, runner=runner, timeout=timeout)
            return {"ok": True, **out}
        except Exception as exc:  # a broken candidate must not kill the generation
            last = exc
        finally:
            shutil.rmtree(cand_dir, ignore_errors=True)
    return {"ok": False, "error": str(last)[:300], "rows": {}}


def rank_keep(n_feasible: int, population: int) -> int:
    """Rank truncation for the ES update: keep half of the feasible candidates.

    Never the whole antithetic set - the mean of an antithetic population IS the centre, so
    an untruncated update would apply a zero shift in every generation.
    """
    return max(1, min(max(1, population // 2), int(n_feasible)))


def es_update(es, thetas: np.ndarray, vals: np.ndarray, feas: np.ndarray, population: int) -> int:
    """Apply the rank-truncated update and return the index of the best feasible candidate.

    The single place where the update rule lives, so the rule is testable without a CLI.
    """
    if not feas.any():
        return -1
    es.update(thetas, np.where(feas, vals, np.inf), rank_keep(int(feas.sum()), population))
    return int(np.argmin(np.where(feas, vals, np.inf)))


def _evaluate_many(base_dir, work, blobs, cli, seeds, workers, tag_prefix, timeout=120):
    """Evaluate a list of candidate blobs; with workers=1 they run strictly serially."""
    if workers <= 1:
        return [
            evaluate_candidate(base_dir, work, blob, cli, seeds, "%s_%d" % (tag_prefix, i), timeout=timeout)
            for i, blob in enumerate(blobs)
        ]
    with ThreadPoolExecutor(max_workers=workers) as pool:
        return list(
            pool.map(
                lambda item: evaluate_candidate(
                    base_dir, work, item[1], cli, seeds, "%s_%d" % (tag_prefix, item[0]),
                    timeout=timeout
                ),
                list(enumerate(blobs)),
            )
        )


def _rows_equal(a: dict, b: dict) -> bool:
    if set(a) != set(b):
        return False
    return all(a[s] == b[s] for s in a)


def _rows_diff(a: dict, b: dict, limit: int = 6) -> list[str]:
    """Which seeds differ between two evaluations (the forensic detail of a failed control)."""
    out = []
    for s in sorted(set(a) | set(b)):
        if a.get(s) != b.get(s):
            out.append("seed %s: %s vs %s" % (s, a.get(s), b.get(s)))
        if len(out) >= limit:
            break
    return out


def selftest(args) -> int:
    """Controls: determinism, mutation effect, byte-interval invariant, serial==parallel."""
    base_dir = Path(args.base_dir)
    work = Path(args.work or (base_dir / "_dg14_work"))
    work.mkdir(parents=True, exist_ok=True)
    spec = load_spec(base_dir)
    w, b = last_layer_offsets(spec)
    blob = read_blob(base_dir / "policy.mlp.bin")
    lo, hi = mutable_byte_range(spec)
    print("blob values=%d mutable bytes=[%d,%d) last-layer dim=%d"
          % (blob.size, lo, hi, (w.stop - w.start) + (b.stop - b.start)), flush=True)

    base_rows = evaluate_candidate(base_dir, work, blob, args.cli, args.seeds, "base", timeout=args.cli_timeout)
    if not base_rows["ok"]:
        print("FAIL base policy could not be evaluated: %s" % base_rows.get("error"))
        return 2
    f_base, s_base = fitness(base_rows["rows"], args.fitness)
    print("base      fitness=%.4f %s" % (f_base, s_base), flush=True)

    # G09: serial vs parallel equivalence, on the same policy and on different candidates.
    again = evaluate_candidate(base_dir, work, blob, args.cli, args.seeds, "base2", timeout=args.cli_timeout)
    parallel = _evaluate_many(base_dir, work, [blob], args.cli, args.seeds, 2, "par", timeout=args.cli_timeout)[0]
    rng = np.random.default_rng(args.seed)
    theta_base = theta_of(blob, w, b)
    scale = float(np.std(theta_base))
    # theta is the FULL last layer: the trained readout plus the perturbation
    th_a = theta_base + rng.standard_normal(theta_base.size) * scale * 0.5
    th_b = theta_base + rng.standard_normal(theta_base.size) * scale * 0.5
    cand_a = blob_with_theta(blob, w, b, th_a)
    cand_b = blob_with_theta(blob, w, b, th_b)
    serial_pair = _evaluate_many(base_dir, work, [cand_a, cand_b], args.cli, args.seeds, 1, "ser", timeout=args.cli_timeout)
    par_pair = _evaluate_many(base_dir, work, [cand_a, cand_b], args.cli, args.seeds, 2, "par2", timeout=args.cli_timeout)
    # A control that fails once in six runs is not a pass: repeat it.
    sp_failures = 0
    for rep in range(max(0, args.repeats - 1)):
        s_rep = _evaluate_many(base_dir, work, [cand_a, cand_b], args.cli, args.seeds, 1, "ser%d" % rep, timeout=args.cli_timeout)
        p_rep = _evaluate_many(base_dir, work, [cand_a, cand_b], args.cli, args.seeds, 2, "par%d" % rep, timeout=args.cli_timeout)
        for i, tag in ((0, "A"), (1, "B")):
            if not (s_rep[i]["ok"] and p_rep[i]["ok"] and _rows_equal(s_rep[i]["rows"], p_rep[i]["rows"])):
                sp_failures += 1
                print("FAIL serial-parallel control (repeat %d, candidate %s):" % (rep, tag), flush=True)
                for line in _rows_diff(s_rep[i]["rows"], p_rep[i]["rows"]):
                    print("   %s" % line, flush=True)
    if args.repeats > 1:
        print("serial-parallel control repeats=%d failures=%d" % (args.repeats, sp_failures), flush=True)

    # byte-interval invariant
    base_bytes = (base_dir / "policy.mlp.bin").read_bytes()
    cand_bytes = (work / "cand_tmp").mkdir(parents=True, exist_ok=True) or None
    tmp = work / "cand_tmp"
    materialize(base_dir, tmp, cand_a)
    mutated_bytes = (tmp / "policy.mlp.bin").read_bytes()
    shutil.rmtree(tmp, ignore_errors=True)
    roundtrip = blob_with_theta(blob, w, b, theta_of(blob, w, b))
    rt_bytes = (work / "cand_rt").mkdir(parents=True, exist_ok=True) or None
    tmp_rt = work / "cand_rt"
    materialize(base_dir, tmp_rt, roundtrip)
    rt_file = (tmp_rt / "policy.mlp.bin").read_bytes()
    shutil.rmtree(tmp_rt, ignore_errors=True)

    print("base again fitness=%.4f" % fitness(again["rows"], args.fitness)[0], flush=True)

    ok = True
    if sp_failures:
        print("FAIL serial-parallel control: %d of %d repeats differed - parallel evaluation is NOT "
              "measurement-safe on this host; run the search with --workers 1" % (sp_failures, args.repeats))
        ok = False
    if not _rows_equal(base_rows["rows"], again["rows"]):
        print("FAIL determinism control: the same policy evaluated twice differs")
        ok = False
    else:
        print("PASS determinism control (serial repeat identical)", flush=True)
    if not (parallel["ok"] and _rows_equal(base_rows["rows"], parallel["rows"])):
        print("FAIL serial-parallel control: the same policy under 2 workers differs")
        ok = False
    else:
        print("PASS serial-parallel control (same policy)", flush=True)
    for i, tag in ((0, "A"), (1, "B")):
        if not (serial_pair[i]["ok"] and par_pair[i]["ok"] and _rows_equal(serial_pair[i]["rows"], par_pair[i]["rows"])):
            print("FAIL serial-parallel control: candidate %s differs between serial and parallel" % tag)
            if serial_pair[i]["ok"] and par_pair[i]["ok"]:
                for line in _rows_diff(serial_pair[i]["rows"], par_pair[i]["rows"]):
                    print("   %s" % line)
                print("   serial fitness=%.4f parallel fitness=%.4f"
                      % (fitness(serial_pair[i]["rows"], args.fitness)[0],
                         fitness(par_pair[i]["rows"], args.fitness)[0]))
            ok = False
        else:
            print("PASS serial-parallel control (candidate %s)" % tag, flush=True)
    if not bytes_outside_mutation(base_bytes, mutated_bytes, spec):
        print("FAIL byte-interval invariant: a mutation changed bytes outside [%d,%d)" % (lo, hi))
        ok = False
    else:
        print("PASS byte-interval invariant (only [%d,%d) touched)" % (lo, hi), flush=True)
    if rt_file != base_bytes:
        print("FAIL zero-mutation round-trip: the baseline blob is not reproduced byte-for-byte")
        ok = False
    else:
        print("PASS zero-mutation round-trip (baseline blob reproduced)", flush=True)

    print("SELFTEST %s" % ("OK" if ok else "FAILED"), flush=True)
    return 0 if ok else 3


def calibrate(args) -> int:
    """G05: functional sigma ladder on the dev band (these evaluations count as budget)."""
    base_dir = Path(args.base_dir)
    work = Path(args.work or (base_dir / "_dg14_work"))
    work.mkdir(parents=True, exist_ok=True)
    spec = load_spec(base_dir)
    w, b = last_layer_offsets(spec)
    blob = read_blob(base_dir / "policy.mlp.bin")
    theta_base = theta_of(blob, w, b)
    n_w = w.stop - w.start
    scale_w = float(np.std(theta_base[:n_w]))
    scale_b = float(np.std(theta_base[n_w:])) if n_w < theta_base.size else scale_w
    dim = theta_base.size
    print("scale weights=%.6g biases=%.6g" % (scale_w, scale_b), flush=True)

    base_res = evaluate_candidate(base_dir, work, blob, args.cli, args.seeds, "cal_base", timeout=args.cli_timeout)
    if not base_res["ok"]:
        print("FAIL base policy could not be evaluated: %s" % base_res.get("error"))
        return 2
    f_base, s_base = fitness(base_res["rows"], args.fitness)
    print("base fitness=%.4f %s" % (f_base, s_base), flush=True)

    rng = np.random.default_rng(args.seed)
    out = Path(args.out)
    log = out.open("a", encoding="utf-8")
    log.write(json.dumps({"kind": "calibration_base", "fitness": f_base, "stats": s_base,
                           "scale_w": scale_w, "scale_b": scale_b}) + "\n")
    ladder = []
    for factor in args.ladder:
        # theta is the FULL last layer: the trained readout plus the perturbation
        delta = rng.standard_normal(dim)
        delta[:n_w] *= scale_w
        delta[n_w:] *= scale_b * args.bias_ratio
        theta = theta_base + delta * factor
        cand = blob_with_theta(blob, w, b, theta)
        res = evaluate_candidate(base_dir, work, cand, args.cli, args.seeds, "cal_%g" % factor, timeout=args.cli_timeout)
        if not res["ok"]:
            print("FAIL ladder candidate %g could not be evaluated: %s" % (factor, res.get("error")))
            return 2
        f, s = fitness(res["rows"], args.fitness)
        feasible, reasons = is_feasible(s, s_base)
        rec = {"kind": "calibration", "factor": factor, "fitness": f, "stats": s,
               "feasible": feasible, "reasons": reasons, "delta_ms": (f - f_base) * 1000}
        ladder.append(rec)
        log.write(json.dumps(rec) + "\n")
        log.flush()
        print("ladder factor=%-8g fitness=%.4f delta=%+7.1fms feasible=%s %s"
              % (factor, f, (f - f_base) * 1000, feasible, s), flush=True)
    log.close()
    print(json.dumps({"base": f_base, "ladder": ladder}, indent=1))
    return 0


def search(args) -> int:
    base_dir = Path(args.base_dir)
    work = Path(args.work or (base_dir / "_dg14_work"))
    work.mkdir(parents=True, exist_ok=True)
    spec = load_spec(base_dir)
    w, b = last_layer_offsets(spec)
    blob = read_blob(base_dir / "policy.mlp.bin")
    theta_base = theta_of(blob, w, b)
    n_w = w.stop - w.start
    dim = theta_base.size
    scale_w = float(np.std(theta_base[:n_w]))
    scale_b = float(np.std(theta_base[n_w:])) if n_w < dim else scale_w
    scale = np.concatenate([np.full(n_w, scale_w), np.full(dim - n_w, scale_b * args.bias_ratio)])

    rng = np.random.default_rng(args.seed)
    es = ES(dim, args.sigma, scale, rng, center=theta_base)
    # The centre IS the trained last layer: a candidate replaces the readout, so a zero centre
    # would turn every candidate into noise and waste the whole evaluation budget.
    assert np.allclose(es.center, theta_base), "the search centre must be the trained last layer"
    out_path = Path(args.out)
    log = out_path.open("a", encoding="utf-8")

    base_res = evaluate_candidate(base_dir, work, blob, args.cli, args.seeds, "base", timeout=args.cli_timeout)
    if not base_res["ok"]:
        print("FAIL base policy could not be evaluated: %s" % base_res.get("error"))
        return 2
    f_base, s_base = fitness(base_res["rows"], args.fitness)
    print("base fitness=%.4f %s" % (f_base, s_base), flush=True)
    log.write(json.dumps({"kind": "base", "fitness": f_base, "stats": s_base, "seeds": args.seeds,
                           "fitness_mode": args.fitness, "sigma": args.sigma,
                           "bias_ratio": args.bias_ratio, "at": time.time()}) + "\n")
    log.flush()

    best = {"fitness": f_base, "theta": np.zeros(dim), "stats": s_base, "gen": -1, "i": -1}
    parent_ref = f_base  # the 1/5 rule's reference: the fitness of the moving centre
    evals = 1
    t0 = time.time()
    for gen in range(args.generations):
        n_pairs = max(1, args.population // 2)
        thetas = build_generation(es, n_pairs)
        blobs = [blob_with_theta(blob, w, b, th) for th in thetas]
        results = _evaluate_many(base_dir, work, blobs, args.cli, args.seeds, args.workers, "g%d" % gen, timeout=args.cli_timeout)
        values, stats_rows, feasible_flags = [], [], []
        for i, res in enumerate(results):
            if not res["ok"]:
                values.append(float("inf"))
                stats_rows.append({"error": res.get("error")})
                feasible_flags.append(False)
                continue
            f, s = fitness(res["rows"], args.fitness)
            ok, reasons = is_feasible(s, s_base)
            values.append(f)
            stats_rows.append(dict(s, infeasible_reasons=reasons))
            feasible_flags.append(ok)
            log.write(json.dumps({
                "kind": "candidate", "gen": gen, "i": i, "fitness": f, "stats": s,
                "feasible": ok, "reasons": reasons,
                "theta_sha": hashlib.sha256(thetas[i].astype(np.float32).tobytes()).hexdigest()[:16],
                "at": time.time(),
            }) + "\n")
        vals = np.array(values, dtype=float)
        ok_mask = np.isfinite(vals)
        feas = ok_mask & np.array(feasible_flags)
        if feas.any():
            local = es_update(es, thetas, vals, feas, args.population)
            if vals[local] < best["fitness"]:
                best = {"fitness": float(vals[local]), "theta": thetas[local].copy(),
                        "stats": stats_rows[local], "gen": gen, "i": local}
                best_dir = base_dir.parent / "dg14_best"
                materialize(base_dir, best_dir, blob_with_theta(blob, w, b, best["theta"]))
                (best_dir / "theta.bin").write_bytes(best["theta"].astype(np.float32).tobytes())
                (best_dir / "meta.json").write_text(json.dumps(best["stats"], indent=1), encoding="utf-8")
        success = float((vals[ok_mask] < parent_ref).mean()) if ok_mask.any() else 0.0
        # The 1/5 rule must compare against the MOVING centre, not against the frozen base:
        # the antithetic mean of this generation estimates the fitness of the centre it was
        # sampled around, and that is the reference for the next generation.
        if feas.any():
            parent_ref = float(vals[feas].mean())
        elif ok_mask.any():
            parent_ref = float(vals[ok_mask].mean())
        es.adapt(success)
        es.sigma = float(np.clip(es.sigma, args.sigma_min, args.sigma_max))
        evals += len(thetas)
        rec = {
            "kind": "generation", "gen": gen,
            "best_fitness": float(vals[feas].min()) if feas.any() else None,
            "median_fitness": float(np.median(vals[ok_mask])) if ok_mask.any() else None,
            "n_ok": int(ok_mask.sum()), "n_feasible": int(feas.sum()),
            "success_rate": success, "sigma": es.sigma, "best_so_far": best["fitness"],
            "best_gen": best["gen"], "evals_total": evals, "elapsed_s": time.time() - t0,
        }
        log.write(json.dumps(rec) + "\n")
        log.flush()
        print("gen %3d best=%s med=%s ok=%d/%d feas=%d sigma=%.4g evals=%d %.0fs"
              % (gen,
                 "%.4f" % rec["best_fitness"] if rec["best_fitness"] is not None else "n/a",
                 "%.4f" % rec["median_fitness"] if rec["median_fitness"] is not None else "n/a",
                 rec["n_ok"], len(thetas), rec["n_feasible"], es.sigma, evals, rec["elapsed_s"]),
              flush=True)
        if args.limit_evals and evals >= args.limit_evals:
            print("stopping: limit-evals=%d reached" % args.limit_evals, flush=True)
            break
        if args.stop_after_gain_ms and best["fitness"] < f_base - args.stop_after_gain_ms / 1000.0:
            print("stopping: screening threshold %.1f ms reached on DEV" % args.stop_after_gain_ms, flush=True)
            break
    log.close()
    print("DONE best_fitness=%.4f (base %.4f, gain %.1f ms) best_gen=%d evals=%d"
          % (best["fitness"], f_base, (f_base - best["fitness"]) * 1000, best["gen"], evals), flush=True)
    return 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="DG-14 black-box ES over the policy's last layer")
    ap.add_argument("--mode", default="search", choices=("selftest", "calibrate", "search"))
    ap.add_argument("--base-dir", required=True, help="dir with strategy.json/program.json/policy.mlp.json/policy.mlp.bin")
    ap.add_argument("--cli", required=True, help="path to the duckbench CLI main.js")
    ap.add_argument("--seeds", default="32-63", help="dev band (must not touch 472-855 or 856-879)")
    ap.add_argument("--population", type=int, default=32)
    ap.add_argument("--generations", type=int, default=150)
    ap.add_argument("--fitness", default="best16", choices=("best12", "best16", "mean"),
                    help="G04: best16 = the 50%% selection fraction of the official best-12-of-24")
    ap.add_argument("--sigma", type=float, default=0.5, help="global sigma, in units of the base per-group std")
    ap.add_argument("--sigma-min", type=float, default=0.05)
    ap.add_argument("--sigma-max", type=float, default=4.0)
    ap.add_argument("--bias-ratio", type=float, default=1.0, help="fixed extra scaling for the bias group")
    ap.add_argument("--ladder", type=float, nargs="*", default=[0.05, 0.1, 0.25, 0.5, 1.0, 2.0, 5.0])
    ap.add_argument("--workers", type=int, default=2)
    ap.add_argument("--seed", type=int, default=20261212)
    ap.add_argument("--out", default="dg14_es.jsonl")
    ap.add_argument("--work", default=None, help="scratch dir for candidate directories")
    ap.add_argument("--limit-evals", type=int, default=0, help="stop after N evaluations (pilot)")
    ap.add_argument("--stop-after-gain-ms", type=float, default=0.0,
                    help="stop the search when the dev screening threshold is reached")
    ap.add_argument("--cli-timeout", type=int, default=120,
                    help="wall-clock bound per CLI evaluation (a mutated policy can spin the simulator)")
    ap.add_argument("--repeats", type=int, default=1,
                    help="selftest: repeat the serial-parallel control N times (a flaky control is a failure)")
    args = ap.parse_args(argv)

    lo, hi = _guard_band(args.seeds)
    if args.mode != "search" and args.workers <= 0:
        raise SystemExit("workers must be >= 1")
    if args.mode == "search":
        return search(args)
    if args.mode == "calibrate":
        return calibrate(args)
    return selftest(args)


if __name__ == "__main__":
    sys.exit(main())
