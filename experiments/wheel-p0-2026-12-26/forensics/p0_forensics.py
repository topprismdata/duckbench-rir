#!/usr/bin/env python3
"""P0-A forensics: per-phase decomposition of the wheel record (#1 8ut9f0b6pifw,
24 downloaded DUCKTRJ1 trajectories, byte-identical to the archived rival file for
seed 11) vs our champion replay (capture-champ.npz, seeds 8-39, S pool).

Program phases (record program, frozen): run 0-1.2 s -> drive 1.2-1.7 s -> push
1.7 s -> finish. rim_speed = R * d(wheel_hinge)/dt, R=0.475, DT=0.02. Zero training,
zero official quota, zero submission.
"""
import struct, json, numpy as np
from pathlib import Path

R = 0.475
DT = 0.02
HERE = Path(__file__).resolve().parent


def load(p):
    b = Path(p).read_bytes()
    assert b[:8] == b'DUCKTRJ1', b[:8]
    nq, fr = struct.unpack('<II', b[8:16])
    v = struct.unpack(f'<{fr*(nq+3)}f', b[16:16+4*fr*(nq+3)])
    return np.array(v).reshape(fr, nq+3)


def phase_metrics(t, rim, rs, fin_idx):
    fin_t = fin_idx * DT

    def win(a, b):
        m = (t >= a) & (t < min(b, fin_t))
        return rs[m]

    launch = win(0.0, 1.2)
    drive = win(1.2, 1.7)
    push = win(1.7, fin_t + DT)
    dr = np.diff(rs) / DT
    decel = [float(dr[i]) for i in range(1, fin_idx) if dr[i] < -0.15]
    mp = (t >= 1.7) & (t < fin_t)
    return {
        "finish_t": round(fin_t, 3),
        "launch_mean": round(float(launch.mean()), 3) if len(launch) else None,
        "drive_mean": round(float(drive.mean()), 3) if len(drive) else None,
        "push_mean": round(float(push.mean()), 3) if len(push) else None,
        "rim_at_1p2": round(float(rs[int(np.argmin(np.abs(t - 1.2)))]), 3),
        "rim_at_1p7": round(float(rs[int(np.argmin(np.abs(t - 1.7)))]), 3),
        "rim_at_finish": round(float(rs[fin_idx - 1]), 3),
        "push_slope": round(float(np.polyfit(t[mp], rim[mp], 1)[0]), 3) if fin_t > 2.2 and mp.sum() > 10 else None,
        "n_decel": len(decel),
        "worst_decel": round(min(decel), 3) if decel else 0.0,
    }


def agg(rows, k):
    vals = [r[k] for r in rows if r[k] is not None]
    return round(float(np.mean(vals)), 3) if vals else None


def main():
    # --- record (#1 quacker-yyc 8ut9f0b6pifw) ---
    per_seed = []
    for s in range(24):
        F = load(HERE / "trajs" / f"seed{s:02d}.traj")
        t = np.arange(len(F)) * DT
        hinge = F[:, 21]
        turns = np.maximum.accumulate(F[:, 22])
        rim = np.gradient(hinge, DT) * R
        rs = np.convolve(rim, np.ones(5) / 5, mode='same')
        fin_idx = int(np.argmax(turns >= 1.0)) if (turns >= 1.0).any() else len(t) - 1
        per_seed.append(dict(seed=s, **phase_metrics(t, rim, rs, fin_idx)))

    fins = np.array([p["finish_t"] for p in per_seed])
    record = dict(
        source="8ut9f0b6pifw (quacker-yyc), 24 downloaded DUCKTRJ1, seed11 byte-identical to duck-rl/home/rivals/wheel.record.traj (sha 1988f745...)",
        n=24,
        finish_mean=round(float(fins.mean()), 3),
        finish_best=round(float(fins.min()), 3),
        finish_worst=round(float(fins.max()), 3),
        launch_mean=agg(per_seed, "launch_mean"),
        drive_mean=agg(per_seed, "drive_mean"),
        push_mean=agg(per_seed, "push_mean"),
        rim_at_1p2=agg(per_seed, "rim_at_1p2"),
        rim_at_1p7=agg(per_seed, "rim_at_1p7"),
        rim_at_finish=agg(per_seed, "rim_at_finish"),
        push_slope=agg(per_seed, "push_slope"),
        n_decel_mean=agg(per_seed, "n_decel"),
        worst_decel=agg(per_seed, "worst_decel"),
    )
    print("RECORD:", json.dumps(record))

    # --- our champion replay (mv_d1c7ce1fb098, seeds 8-39, Python env) ---
    z = np.load(Path(__file__).resolve().parents[3] / "duck-rl" / "home" / "wheel_gait" / "capture-champ.npz", allow_pickle=True)
    keys = list(z.keys())
    print("capture keys sample:", keys[:8])
    ours_rows = []
    for k in keys:
        arr = z[k]
        if not hasattr(arr, 'dtype') or arr.ndim < 2:
            continue
        # capture_gait.py saves per-seed arrays; find rim_speed column via summary json instead
        ours_rows.append(k)
    summary_json = json.load(Path(__file__).resolve().parents[3].joinpath("duck-rl/home/wheel_gait/summary-champ.json").open())
    print("summary-champ keys:", list(summary_json.keys())[:10])

    out = {"record": record, "ours_note": "champion comparison computed in ours_phase_metrics (see ours-phase-metrics.json)", "record_per_seed": per_seed}
    (HERE / "record-phase-metrics.json").write_text(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
