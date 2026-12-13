#!/usr/bin/env python3
"""R7 Phase A screen: four arms on band 8-39 -> segments.tsv + dual_entry_verdict.txt.

Inputs (all pinned by the prereg / panels_record.json):
  duck-rl/kb/evidence/sprint-r7-donor-2026-12-13/panel_<arm>_8-39.json
  /tmp/r7_iso/ddbhome/runs/<run_id>/seed-<n>.traj          (this run's four arms)
  duck-rl/kb/evidence/a2r-assembly-2026-12-13/panel_control_r48r48_8-39.json
  /tmp/a2r_iso/ddbhome/runs/20261213-081201-d64add/seed-<n>.traj   (A3's opponent)

The trajectories are not committed (14 MB compressed); `traj_sha256.txt` pins them and
re-running each arm takes ~4 s from the pinned submissions.

Usage:  <.venv>/bin/python experiments/sprint-r7-donor-2026-12-13/phase_a_screen.py
"""
from __future__ import annotations

import hashlib
import json
import random
import statistics
import sys
from pathlib import Path

W = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(W / "duck-rl" / "tools"))
import segment_times as st  # noqa: E402

EV = W / "duck-rl" / "kb" / "evidence" / "sprint-r7-donor-2026-12-13"
A2R = W / "duck-rl" / "kb" / "evidence" / "a2r-assembly-2026-12-13"
RUNS = Path("/tmp/r7_iso/ddbhome/runs")
A2R_RUN = Path("/tmp/a2r_iso/ddbhome/runs/20261213-081201-d64add")

ARMS = ["r48solo", "dg11r", "a3drv", "dg10"]
HEADS = {"dg11r": "r48solo", "dg10": "r48solo", "a3drv": "control_r48r48"}
UNFINISHED = 30.0
BOOTSTRAP = 20000
SEED = 1204
EXPLOIT_MS = 10.0
EXPLORE_SEG_MS = 15.0
TOL_FRAMES = 1.0


def sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def load_panel(arm: str) -> dict:
    path = EV / f"panel_{arm}_8-39.json" if arm != "control_r48r48" else A2R / "panel_control_r48r48_8-39.json"
    return json.loads(path.read_text())


def run_dir_for(arm: str, panel: dict) -> Path:
    if arm == "control_r48r48":
        return A2R_RUN
    return RUNS / panel["run_id"]


def best_half(seeds: list[dict]) -> float:
    ts = sorted(s["finish_t"] if s.get("finished") else UNFINISHED for s in seeds)
    n = len(ts)
    return 2.0 / n * sum(ts[: n // 2])


def median_ci(diffs: list[float], rng: random.Random) -> tuple[float, float, float]:
    n = len(diffs)
    med = statistics.median(diffs)
    boots = []
    for _ in range(BOOTSTRAP):
        sample = [diffs[rng.randrange(n)] for _ in range(n)]
        boots.append(statistics.median(sample))
    boots.sort()
    return med, boots[int(0.025 * BOOTSTRAP)], boots[min(BOOTSTRAP - 1, int(0.975 * BOOTSTRAP))]


def main() -> int:
    rng = random.Random(SEED)
    panels = {a: load_panel(a) for a in ARMS + ["control_r48r48"]}
    rows_tsv = ["arm\tseed\tt_1m\tt_32m\tt_finish\tseg_start\tseg_mid\tseg_finish\tstatus"]
    traj_sha = []
    segs: dict[str, dict[int, dict]] = {}
    rejects = []
    for arm in ARMS + ["control_r48r48"]:
        panel = panels[arm]
        rd = run_dir_for(arm, panel)
        segs[arm] = {}
        for row in panel["seeds"]:
            s = row["seed"]
            traj = rd / f"seed-{s}.traj"
            nq, frames, frames_rows = st.load_checked(traj)
            seg = st.segments(frames_rows)
            fin = (row.get("milestones") or {}).get("finish_t")
            ok = st.check_against_panel(seg, fin, TOL_FRAMES)
            status = "OK" if ok else "REJECT"
            if not ok:
                rejects.append((arm, s, seg["t_finish"], fin))
            segs[arm][s] = seg
            traj_sha.append(f"{sha(traj)}  {arm}/seed-{s}.traj")
            rows_tsv.append(
                "\t".join(
                    [arm, str(s)]
                    + [f"{seg[k]:.4f}" if seg[k] is not None else "NA"
                       for k in ("t_1m", "t_32m", "t_finish", "seg_start", "seg_mid", "seg_finish")]
                    + [status]
                )
            )
    (EV / "segments.tsv").write_text("\n".join(rows_tsv) + "\n", encoding="utf-8")
    (EV / "traj_sha256.txt").write_text("\n".join(sorted(traj_sha)) + "\n", encoding="utf-8")

    lines = []
    lines.append("R7 Phase A — dual-entry screening verdict (band 8-39)")
    lines.append("=" * 72)
    lines.append("Non-confirmatory. Per prereg §4: EXPLOIT needs headline gain >= 10 ms AND")
    lines.append("per-seed median < 0; EXPLORE needs some segment's paired median <= -15 ms AND")
    lines.append("total-time median <= 0 (faster) AND 32/32 finished. Opponents are structurally")
    lines.append("aligned (prereg §5): single-node arms vs r48solo; a3drv vs the registered")
    lines.append("two-instance control (2.273).")
    lines.append("")
    lines.append(f"Segment reconciliation: {len(segments_checked := [1 for a in ARMS + ['control_r48r48'] for _ in segs[a]])} trajectories checked, "
                 f"{len(rejects)} REJECT (tolerance {TOL_FRAMES} frame = {TOL_FRAMES * st.DT * 1000:.0f} ms vs unrounded milestones.finish_t).")
    if rejects:
        lines.append("  REJECTS: " + ", ".join(f"{a}/s{s} t={t} vs panel={f}" for a, s, t, f in rejects))
    lines.append("")
    lines.append("Fall timing (a fall only ends the run in training, not in scoring; the question is")
    lines.append("whether a speed gain is bought by falling *before* the line):")
    for arm in ARMS + ["control_r48r48"]:
        panel = panels[arm]
        seg = segs[arm]
        n_fall = sum(1 for r in panel["seeds"] if r.get("falls"))
        pre = [
            r["seed"]
            for r in panel["seeds"]
            if r.get("first_fall_t") is not None
            and seg[r["seed"]]["t_finish"] is not None
            and r["first_fall_t"] < seg[r["seed"]]["t_finish"]
        ]
        firsts = [r["first_fall_t"] for r in panel["seeds"] if r.get("first_fall_t") is not None]
        lines.append(
            f"  {arm:>14}: {n_fall}/32 seeds fall, {len(pre)} fall before the line"
            + (f", first fall {min(firsts):.2f}-{max(firsts):.2f} s" if firsts else "")
        )
    lines.append("")
    verdicts = {}
    for arm in ("dg11r", "a3drv", "dg10"):
        opp = HEADS[arm]
        common = sorted(set(segs[arm]) & set(segs[opp]))
        head = best_half(panels[arm]["seeds"])
        head_opp = best_half(panels[opp]["seeds"])
        gain_ms = (head_opp - head) * 1000.0
        finished = sum(1 for r in panels[arm]["seeds"] if r.get("finished"))
        dnf = len(panels[arm]["seeds"]) - finished
        lines.append(f"--- {arm}  (opponent: {opp})")
        lines.append(f"  headline: this {head:.4f} s vs {opp} {head_opp:.4f} s  -> gain {gain_ms:+.1f} ms"
                     f"   [CLI reported: {panels[arm]['result']} vs {panels[opp]['result']}]")
        lines.append(f"  finished {finished}/32, DNF {dnf}")
        seg_med = {}
        for key, label in (("seg_start", "0-1.0 m"), ("seg_mid", "1.0-3.2 m"), ("seg_finish", "3.2 m-line"), ("t_finish", "total")):
            diffs = [(segs[arm][s][key] - segs[opp][s][key]) * 1000.0 for s in common]
            med, lo, hi = median_ci(diffs, rng)
            seg_med[key] = med
            lines.append(f"  {label:>12}: median {med:+7.1f} ms  CI [{lo:+7.1f}, {hi:+7.1f}]  (n={len(diffs)}, faster<0)")
        exploit = gain_ms >= EXPLOIT_MS and seg_med["t_finish"] < 0
        fastest_seg = min(seg_med[k] for k in ("seg_start", "seg_mid", "seg_finish"))
        explore = fastest_seg <= -EXPLORE_SEG_MS and seg_med["t_finish"] <= 0 and dnf == 0
        verdict = "EXPLOIT" if exploit else ("EXPLORE" if explore else "HOLD")
        if exploit and explore:
            verdict = "EXPLOIT+EXPLORE"
        pre_fall = sum(
            1
            for r in panels[arm]["seeds"]
            if r.get("first_fall_t") is not None
            and segs[arm][r["seed"]]["t_finish"] is not None
            and r["first_fall_t"] < segs[arm][r["seed"]]["t_finish"]
        )
        if pre_fall:
            verdict += f" (CAVEAT: {pre_fall}/32 fall before the line)"
        verdicts[arm] = verdict
        lines.append(f"  VERDICT: {verdict}  (headline {gain_ms:+.1f} ms; fastest segment {fastest_seg:+.1f} ms; total median {seg_med['t_finish']:+.1f} ms)")
        lines.append("")
    lines.append("Trajectories are not committed (14 MB gz); traj_sha256.txt pins every file and")
    lines.append("each arm re-runs in ~4 s from the pinned submissions (panels_record.json).")
    lines.append("")
    lines.append("SUMMARY: " + "  ".join(f"{a}={v}" for a, v in verdicts.items()))
    (EV / "dual_entry_verdict.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
