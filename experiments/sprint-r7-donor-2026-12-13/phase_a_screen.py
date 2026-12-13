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

import gzip
import hashlib
import json
import random
import statistics
import struct
import subprocess
import sys
import tempfile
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
BAND = (8, 39)
EXPECTED_SEEDS = BAND[1] - BAND[0] + 1
CLI = Path("/Users/guohongbin/1-Projects/duckbench-rir/sources/dbcli/node_modules/duckbench/dist/main.js")
NODE = Path("/Users/guohongbin/.local/bin/node")
KIT = "1.31.2"
SUBMISSION_DIRS = {
    "r48solo": "r48_sprint_hinge_long",
    "dg11r": "dg11r_sc60",
    "a3drv": "a3drv_r48_1101",
    "dg10": "dg10_latslip",
}


def sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def preflight_panel(panel: dict, arm: str) -> dict:
    """Refuse a panel that is not this band, not valid, or not an isolated local run."""
    seeds = [r["seed"] for r in panel.get("seeds", [])]
    assert panel.get("valid") is True, f"{arm}: panel is not valid"
    assert panel.get("on_site") == "no", f"{arm}: on_site={panel.get('on_site')!r}"
    assert len(seeds) == EXPECTED_SEEDS, f"{arm}: {len(seeds)} seeds, expected {EXPECTED_SEEDS}"
    assert seeds == list(range(BAND[0], BAND[1] + 1)), f"{arm}: seed band is not {BAND[0]}-{BAND[1]}"
    return panel


def load_panel(arm: str) -> dict:
    path = EV / f"panel_{arm}_8-39.json" if arm != "control_r48r48" else A2R / "panel_control_r48r48_8-39.json"
    return preflight_panel(json.loads(path.read_text()), arm)


_CTRL_RUN: Path | None = None


def run_dir_for(arm: str, panel: dict) -> Path:
    """Where this arm's trajectories live; the control falls back to the committed gz."""
    global _CTRL_RUN
    if arm == "control_r48r48":
        if A2R_RUN.exists() and any(A2R_RUN.glob("seed-*.traj")):
            return A2R_RUN
        if _CTRL_RUN is None:
            _CTRL_RUN = extract_trajs(
                EV / "traj_control_r48r48",
                control_expected(),
                Path(tempfile.mkdtemp(prefix="r7-control-")),
            )
        return _CTRL_RUN
    return RUNS / panel["run_id"]


def best_half(seeds: list[dict]) -> float:
    """Best-16 average on the unrounded milestone when the panel carries it."""

    def t(s: dict) -> float:
        if not s.get("finished"):
            return UNFINISHED
        ms = (s.get("milestones") or {}).get("finish_t")
        return ms if ms is not None else s["finish_t"]

    ts = sorted(t(s) for s in seeds)
    n = len(ts)
    return 2.0 / n * sum(ts[: n // 2])


def headline(panel: dict) -> float:
    """The CLI's own `result` — the board's number, never a recomputation.

    House rule (duck-rl/tools/a2r_assembly_verdict.py): the headline must be the CLI's
    `result`. Rebuilding it from the 2-dp per-seed `finish_t` measures something else,
    off by up to ~1.4 ms, which is 14 % of the 10 ms EXPLOIT gate.
    """
    return float(panel["result"])


def pair_common(segs_a: dict, segs_b: dict) -> list[int]:
    """Seeds usable in a paired statistic: both OK, both crossed the line.

    A seed whose decode or reconciliation failed carries status REJECT; design §5.5
    says such a seed must not be used, and the prereg's HOLD clause then applies.
    """
    out = []
    for s in sorted(set(segs_a) & set(segs_b)):
        a, b = segs_a[s], segs_b[s]
        if (
            a is not None
            and b is not None
            and a["t_finish"] is not None
            and b["t_finish"] is not None
            and a.get("status", "OK") == "OK"
            and b.get("status", "OK") == "OK"
        ):
            out.append(s)
    return out


def seg_t(arm_segs: dict, seed: int) -> float | None:
    """One seed's `t_finish`, or None when that seed was REJECTed or never crossed.

    A REJECTed seed stores None in `segs[arm]` (the per-seed capture in main), so
    every consumer must come through here instead of indexing `["t_finish"]`
    directly — otherwise one undecodable .traj on a seed that also fell raises
    TypeError and kills the screen after segments.tsv but before the verdict.
    """
    seg = arm_segs.get(seed)
    return None if seg is None else seg.get("t_finish")


def segment_medians(segs_a: dict, segs_b: dict, common: list[int]) -> tuple[dict, list[str]]:
    """Per-key paired median + CI for one arm, plus its report lines.

    An arm whose seeds are ALL rejected leaves `common` empty. `statistics.median([])`
    raises StatisticsError, so an empty comparison is reported as NaN and the HOLD that
    decide() already returns for n_paired < 32 is what stands. Without this the verdict
    loop dies before any verdict is written.
    """
    seg_med, lines = {}, []
    for key, label in (("seg_start", "0-1.0 m"), ("seg_mid", "1.0-3.2 m"),
                       ("seg_finish", "3.2 m-line"), ("t_finish", "total")):
        diffs = [(segs_a[s][key] - segs_b[s][key]) * 1000.0 for s in common]
        if not diffs:
            med = float("nan")
            lines.append(f"  {label:>12}: no paired seeds (n=0); this arm HOLDs on the lost-seed clause")
        else:
            med, lo, hi = median_ci(diffs)
            lines.append(f"  {label:>12}: median {med:+7.1f} ms  CI [{lo:+7.1f}, {hi:+7.1f}]  (n={len(diffs)}, faster<0)")
        seg_med[key] = med
    return seg_med, lines


def fall_before_line(panel: dict, arm_segs: dict) -> list[int]:
    """Seeds whose first fall precedes their finish; REJECTed seeds are skipped."""
    out = []
    for row in panel["seeds"]:
        first = row.get("first_fall_t")
        fin = seg_t(arm_segs, row["seed"])
        if first is not None and fin is not None and first < fin:
            out.append(row["seed"])
    return out


def first_fall_range(panel: dict) -> tuple[float, float] | None:
    firsts = [r["first_fall_t"] for r in panel["seeds"] if r.get("first_fall_t") is not None]
    return (min(firsts), max(firsts)) if firsts else None


def extract_trajs(gz_dir: Path, expected: dict[str, str], out_dir: Path) -> Path:
    """Gunzip the committed control trajectories into `out_dir`, verifying every digest."""
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    for name, want in sorted(expected.items()):
        data = gzip.decompress((Path(gz_dir) / f"{name}.gz").read_bytes())
        got = hashlib.sha256(data).hexdigest()
        if got != want:
            raise ValueError(f"{name}: digest {got} != pinned {want}")
        (out_dir / name).write_bytes(data)
    return out_dir


def control_expected() -> dict[str, str]:
    """Per-file digests of the committed control trajectories, from traj_sha256.txt."""
    exp = {}
    path = EV / "traj_sha256.txt"
    if not path.exists():
        return exp
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        digest, name = line.split(None, 1)
        arm, _, fname = name.strip().partition("/")
        if arm == "control_r48r48":
            exp[fname] = digest
    return exp


def median_ci(diffs: list[float]) -> tuple[float, float, float]:
    """Median of paired diffs with a percentile CI; its own RNG, so call order never matters."""
    rng = random.Random(SEED)
    n = len(diffs)
    med = statistics.median(diffs)
    boots = []
    for _ in range(BOOTSTRAP):
        sample = [diffs[rng.randrange(n)] for _ in range(n)]
        boots.append(statistics.median(sample))
    boots.sort()
    return med, boots[int(0.025 * BOOTSTRAP)], boots[min(BOOTSTRAP - 1, int(0.975 * BOOTSTRAP) - 1)]


def decide(gain_ms: float, seg_med: dict, dnf: int, n_paired: int) -> str:
    """The prereg's gates. Any DNF or lost seed drops the arm to HOLD (§4 HOLD clause)."""
    if dnf or n_paired < EXPECTED_SEEDS:
        return "HOLD"
    exploit = gain_ms >= EXPLOIT_MS and seg_med["t_finish"] < 0
    fastest_seg = min(seg_med[k] for k in ("seg_start", "seg_mid", "seg_finish"))
    explore = fastest_seg <= -EXPLORE_SEG_MS and seg_med["t_finish"] < 0
    if exploit and explore:
        return "EXPLOIT+EXPLORE"
    if exploit:
        return "EXPLOIT"
    if explore:
        return "EXPLORE"
    return "HOLD"


def _bound_nodes(moves: list[str]) -> list[str]:
    return sorted(m.split("←")[0].strip() for m in moves)


def write_panel_record(panels: dict) -> None:
    """Rewrite panels_record.json from pinned inputs; asserts the panel bound every move."""
    node_version = subprocess.run(
        [str(NODE), "--version"], capture_output=True, text=True, check=True
    ).stdout.strip()
    rec = {
        "band": f"{BAND[0]}-{BAND[1]}",
        "purpose": "Phase A screening; not confirmatory",
        "seat": {
            "cli": str(CLI),
            "cli_sha256": sha(CLI),
            "node": str(NODE),
            "node_version": node_version,
            "kit": KIT,
        },
        "invocation": (
            f"cd <arm dir> && HOME=<iso>/home DUCKBENCH_HOME=<iso>/ddbhome "
            f"{NODE} {CLI} simulate sprint submission.json --seeds {BAND[0]}-{BAND[1]} --json"
        ),
        "note": "each arm ran with its own submission.json and its own program.json (prereg §2)",
        "arms": {},
    }
    for arm in ARMS:
        subdir = SUBMISSION_DIRS[arm]
        sub_path = W / "duck-rl" / "submissions" / subdir
        submission = json.loads((sub_path / "submission.json").read_text())
        declared = sorted(n for m in submission["moves"] for n in m["nodes"])
        bound = _bound_nodes(panels[arm]["moves"])
        assert declared == bound, f"{arm}: panel bound {bound}, submission declares {declared}"
        panel = panels[arm]
        rec["arms"][arm] = {
            "submission_dir": f"duck-rl/submissions/{subdir}",
            "panel": f"panel_{arm}_8-39.json",
            "panel_sha256": sha(EV / f"panel_{arm}_8-39.json"),
            "run_id": panel["run_id"],
            "run_dir": str(RUNS / panel["run_id"]),
            "moves": panel["moves"],
            "bound_nodes": bound,
            "result": panel["result"],
            "finished": panel["finished"],
            "on_site": panel["on_site"],
            "valid": panel["valid"],
            "wall_s": panel["wall_s"],
            "submission_sha256": sha(sub_path / "submission.json"),
            "program_sha256": sha(sub_path / "program.json"),
            "policy_sha256": sha(sub_path / "policy.mlp.json"),
        }
    control = panels["control_r48r48"]
    rec["arms"]["control_r48r48"] = {
        "panel": "a2r-assembly-2026-12-13/panel_control_r48r48_8-39.json",
        "panel_sha256": sha(A2R / "panel_control_r48r48_8-39.json"),
        "run_id": control["run_id"],
        "run_dir": str(A2R_RUN),
        "moves": control["moves"],
        "result": control["result"],
        "finished": control["finished"],
        "on_site": control["on_site"],
        "valid": control["valid"],
        "trajectories": "committed as gz under traj_control_r48r48/ (this run is not reproducible from this package alone)",
    }
    (EV / "panels_record.json").write_text(
        json.dumps(rec, indent=1, ensure_ascii=False) + "\n", encoding="utf-8"
    )


def main() -> int:
    panels = {a: load_panel(a) for a in ARMS + ["control_r48r48"]}
    write_panel_record(panels)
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
            seg = None
            try:
                digest = sha(traj)
                _, _, frames_rows = st.load_checked(traj)
                seg = st.segments(frames_rows)
            except (AssertionError, ValueError, struct.error, OSError) as exc:
                rejects.append((arm, s, f"decode/read failed: {exc}", None))
                status = "REJECT"
            else:
                traj_sha.append(f"{digest}  {arm}/seed-{s}.traj")
                fin = (row.get("milestones") or {}).get("finish_t")
                ok = st.check_against_panel(seg, fin, TOL_FRAMES)
                status = "OK" if ok else "REJECT"
                seg["status"] = status
                if not ok:
                    rejects.append((arm, s, seg["t_finish"], fin))
            segs[arm][s] = seg
            rows_tsv.append(
                "\t".join(
                    [arm, str(s)]
                    + [
                        f"{seg[k]:.4f}" if seg is not None and seg[k] is not None else "NA"
                        for k in ("t_1m", "t_32m", "t_finish", "seg_start", "seg_mid", "seg_finish")
                    ]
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
    checked = sum(1 for a in ARMS + ["control_r48r48"] for v in segs[a].values() if v is not None)
    total_rows = sum(len(segs[a]) for a in ARMS + ["control_r48r48"])
    lines.append(f"Segment reconciliation: {checked}/{total_rows} trajectories decoded and checked, "
                 f"{len(rejects)} REJECT (tolerance {TOL_FRAMES} frame = {TOL_FRAMES * st.DT * 1000:.0f} ms vs unrounded milestones.finish_t).")
    if rejects:
        lines.append(
            "  REJECTS: "
            + ", ".join(f"{a}/s{s} ({t} vs panel {f})" if f is not None else f"{a}/s{s} ({t})"
                        for a, s, t, f in rejects)
        )
    lines.append("")
    lines.append("Fall timing (a fall only ends the run in training, not in scoring; the question is")
    lines.append("whether a speed gain is bought by falling *before* the line):")
    for arm in ARMS + ["control_r48r48"]:
        panel = panels[arm]
        seg = segs[arm]
        n_fall = sum(1 for r in panel["seeds"] if r.get("falls"))
        pre = fall_before_line(panel, seg)
        firsts = first_fall_range(panel)
        lines.append(
            f"  {arm:>14}: {n_fall}/32 seeds fall, {len(pre)} fall before the line"
            + (f", first fall {firsts[0]:.2f}-{firsts[1]:.2f} s" if firsts else "")
        )
    lines.append("")
    verdicts = {}
    for arm in ("dg11r", "a3drv", "dg10"):
        opp = HEADS[arm]
        common = pair_common(segs[arm], segs[opp])
        head = headline(panels[arm])
        head_opp = headline(panels[opp])
        gain_ms = (head_opp - head) * 1000.0
        diag = (best_half(panels[opp]["seeds"]) - best_half(panels[arm]["seeds"])) * 1000.0
        finished = sum(1 for r in panels[arm]["seeds"] if r.get("finished"))
        dnf = len(panels[arm]["seeds"]) - finished
        lines.append(f"--- {arm}  (opponent: {opp})")
        lines.append(f"  headline (CLI result): this {head:.3f} s vs {opp} {head_opp:.3f} s -> gain {gain_ms:+.1f} ms"
                     f"   [diagnostic, best-16 from finish_t: {diag:+.1f} ms; not gating]")
        lines.append(f"  finished {finished}/32, DNF {dnf}; paired on {len(common)}/32 seeds"
                     f" ({32 - len(common)} excluded as REJECT/unfinished)")
        seg_med, seg_lines = segment_medians(segs[arm], segs[opp], common)
        lines.extend(seg_lines)
        fastest_seg = min(seg_med[k] for k in ("seg_start", "seg_mid", "seg_finish"))
        verdict = decide(gain_ms, seg_med, dnf, len(common))
        pre_fall = len(fall_before_line(panels[arm], segs[arm]))
        if pre_fall:
            verdict += f" (CAVEAT: {pre_fall}/32 fall before the line)"
        verdicts[arm] = verdict
        lines.append(f"  VERDICT: {verdict}  (headline {gain_ms:+.1f} ms; fastest segment {fastest_seg:+.1f} ms; total median {seg_med['t_finish']:+.1f} ms)")
        lines.append("")
    lines.append("Mechanism disclosure:")
    lines.append("  D_pi: NOT RUN — no action-difference perturbation was measured this round.")
    lines.append("  N2-lite: segment times plus trace-level fall markers only; no torque, no stride")
    lines.append("  telemetry, no mechanism attribution. Screening signals, not confirmations.")
    lines.append("")
    lines.append("Trajectories are not committed (14 MB gz); traj_sha256.txt pins every file and")
    lines.append("each arm re-runs in ~4 s from the pinned submissions (panels_record.json).")
    lines.append("The A3 opponent's 32 trajectories ARE committed (gz) because that run is not")
    lines.append("reproducible from this package alone.")
    lines.append("")
    lines.append("SUMMARY: " + "  ".join(f"{a}={v}" for a, v in verdicts.items()))
    (EV / "dual_entry_verdict.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
