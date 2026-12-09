#!/usr/bin/env python
"""R5 G1E: single extended-window recheck - Wheel C1 R5.

Frozen per GPT recheck verdict (kb/external/r5-g1-recheck-gpt-reply-2026-12-07.md):
  R5-G1 = MEASURABLE_BUT_NOT_LOCALLY_CONSISTENT; R5-G1E = APPROVED_FOR_ONE_EXTENSION.

Frozen protocol (NO retuning, NO new amplitudes, NO re-extension):
  - K_inject=162, seed=225, mask M* unchanged; delta in {0.02,0.05,0.10,0.15}.
  - Original window preserved UNMODIFIED: x[164:193] (half-open, 29 steps) == G1 ledger.
  - Extended window: steps 164..223 inclusive (60 steps) == x[164:224) half-open.
  - Tail (new obs) steps 194..223 inclusive (30 steps) == x[194:224) half-open.
  - Scope: original 8 +/- perturbations + sham + reference (10 runs).
  - Stability obs: fall, termination, CONTACT (feet_contact), wheel speed, policy action.
  - All runs must reach step 223 (n_steps>=224); early term -> UNSTABLE_RESPONSE, never deleted.

Additive vs r5_perturb.py (read-only, cannot change dynamics):
  - records feet_contact (from unpacked state) + ncon per step.
  - reproduce-check vs /tmp/r5_g1_ledger.json (abort if not deterministic).
  - extended-window analysis: normalized curves g_delta(t), C_delta, rho=||d_even||/||d_odd||,
    E_tail, window-end value + trend.

WINDOW CONVENTION NOTE (documented for the reviewer):
  GPT uses inclusive [a,b] notation. Code is half-open [a,b).
  Ledger original window = x[164:193] = indices 164..192 (29 steps).
  GPT "[164,193]" (30 steps) would be x[164:194]; we keep the ledger's 29-step window for
  G1 slope comparability. GPT "[164,223] 60 steps" = x[164:224] (indices 164..223).
  GPT "new obs steps 194-223" = x[194:224] (indices 194..223).
  Index 193 lies in EXT but in neither ORIG(ledger) nor TAIL(GPT); a 1-step notation artifact,
  immaterial to settle / curve-consistency conclusions. All index ranges emitted in analysis.meta.
"""
import sys, json, time
from pathlib import Path
import numpy as np

ROOT = Path("/Users/guohongbin/1-Projects/duckbench-rir/duck-rl")
sys.path.insert(0, str(ROOT))
import duck_rl
from duck_rl.env import make_env, make_unpack, PUSH_OFF
from duck_rl.simd_mlp import SimdMlp
from lab.duck import draw_episode
from train import compile_program, config_challenge, env_config, load_config, resolve

# ---- frozen constants (identical to G1) ----
K = 162
SEED = 225
M_DIMS = [1, 4, 5, 6, 7, 11, 13]
M_VEC = np.zeros(14); M_VEC[M_DIMS] = 1.0
DELTAS = [0.02, 0.05, 0.10, 0.15]
ACT_CLIP = 5.0
K_INJECT = K
K_ACT = K + 1
# original (ledger) window, half-open:
W0, W1 = K_ACT + 1, K_ACT + 30            # [164, 193) -> indices 164..192 (29 steps)
# G1E extended window (half-open end): indices 164..223 (60 steps):
WE1 = W1 + 31                              # 224  -> x[164:224]
# tail / new-obs window (half-open): indices 194..223 (30 steps):
WT0, WT1 = W1 + 1, WE1                     # [194, 224)
REQUIRE_STEPS = WE1                        # need n_steps >= 224 to reach index 223
LEDGER = "/tmp/r5_g1_ledger.json"
OUT = sys.argv[1] if len(sys.argv) > 1 and sys.argv[1] != "smoke" else "/tmp/r5_g1e_ledger.json"
SMOKE = (len(sys.argv) > 2 and sys.argv[2] == "smoke") or sys.argv[1:2] == ["smoke"]
TRAJ = "/tmp/r5_g0_traj.json"

SCALAR_COLS = ["prop_omega", "wheel_omega", "rim_angle_deg", "rim_speed", "vx", "vy", "vz",
               "prop_rpm", "prop_turns", "turns_live", "oor", "atlim", "finished", "fell",
               "finish_t", "ended", "terminated", "yaw", "hdg", "tilt", "height", "power", "t"]
MAT_COLS = ["joint_pos", "joint_vel", "action", "ang_vel", "lin_vel"]
PRIMARY = ["prop_omega", "rim_angle_deg", "vx", "yaw"]

# ---- setup (wheel baseline, identical to G1) ----
cfg_path = ROOT / "configs/wheel/baseline.py"
C = load_config(cfg_path)
challenge = config_challenge(C, cfg_path)
compiled = compile_program(challenge, resolve(C.PROGRAM), duck_rl.HOME / "tmp" / "r5-g1-compiled.json")
cfg = env_config(C, challenge, compiled)
info = cfg["info"]
unpack = make_unpack(info)
pol = SimdMlp(ROOT / "submissions/r17_w741/policy.mlp.json")
env = make_env(cfg, 7)
duck = env.duck
default_pos = np.array(duck.default_pos, np.float64)


def run_episode(delta, sign, tag, inject):
    """One FULL episode from step 0, policy online; optional single impulse at K.
    Identical to r5_perturb.run_episode PLUS read-only contact capture (feet_contact, ncon)."""
    draw_rng = np.random.default_rng(SEED)
    ep = draw_episode(draw_rng, env.end_s, PUSH_OFF)
    obs, _ = env.reset(ep=ep)
    S, A_pol, A_pass, TQ, LAT, NCON = [], [], [], [], [], []
    term = to = False
    t0 = time.time()
    for k in range(4000):
        act = np.asarray(pol(obs.astype(np.float32)), np.float32).reshape(14)
        a_pol = act.copy()
        if inject and k == K:
            act = act + np.float32(delta * sign) * M_VEC.astype(np.float32)
        obs, _, st, term, to = env.step(act)
        S.append(st); A_pol.append(a_pol); A_pass.append(act.copy())
        TQ.append(np.array(duck.bam.prev_torque, np.float64).copy())
        LAT.append(np.array(duck.bam.targets, np.float64).copy())
        try:
            NCON.append(int(duck.data.ncon))
        except Exception:
            NCON.append(-1)
        if term or to:
            break
    dt = time.time() - t0
    S = np.stack(S)
    D = unpack(S)
    n = len(S)
    rec = {"tag": tag, "delta": delta, "sign": sign, "inject": bool(inject),
           "n_steps": n, "term": bool(term), "to": bool(to), "secs": round(dt, 2),
           "ep_draw": {"dx": ep["dx"], "dy": ep["dy"], "dyaw": ep["dyaw"],
                       "friction": ep["friction"], "mass": ep["mass"]}}
    for c in SCALAR_COLS:
        if c in D:
            rec[c] = np.asarray(D[c]).tolist()
    for c in MAT_COLS:
        if c in D:
            rec[c] = np.asarray(D[c]).tolist()
    rec["a_pol"] = np.stack(A_pol).tolist()
    rec["a_pass"] = np.stack(A_pass).tolist()
    rec["torque"] = np.stack(TQ).tolist()
    rec["latched"] = np.stack(LAT).tolist()
    rec["ncon"] = NCON                                   # G1E addition (read-only)
    if "feet_contact" in D:
        rec["feet_contact"] = np.asarray(D["feet_contact"]).tolist()   # [n,2] G1E addition
    td = np.zeros((n, 14))
    if inject and K < n:
        td[K] = delta * sign * M_VEC
    rec["target_delta"] = td.tolist()
    fin = np.asarray(rec.get("finished", np.zeros(n)))
    fell = np.asarray(rec.get("fell", np.zeros(n)))
    rec["finished_ok"] = bool(fin[-1] == 1.0) and not bool(np.any(fell > 0.5))
    rec["fell_any"] = bool(np.any(fell > 0.5))
    if rec["fell_any"]:
        rec["fall_step"] = int(np.argmax(fell > 0.5))
    return rec


def col(rec, name):
    v = rec.get(name)
    return np.asarray(v, np.float64) if v is not None else None


# ---- run 1: reference + G0 replay check ----
print("== running ref (delta=0, no inject) ==", file=sys.stderr)
ref = run_episode(0.0, 0, "ref", inject=False)
print(f"ref: n_steps={ref['n_steps']} finished_ok={ref['finished_ok']} fell={ref['fell_any']}", file=sys.stderr)

refcheck = {"pass": False, "max_abs_action": None, "max_abs_prop_omega": None, "note": ""}
try:
    g0 = json.loads(Path(TRAJ).read_text())
    ep13 = next(r for r in g0 if r.get("seed") == SEED)
    a_rec = np.asarray(ep13["actions"], np.float64)
    a_ref = np.asarray(ref["a_pol"], np.float64)
    m = min(len(a_rec), len(a_ref))
    refcheck["max_abs_action"] = float(np.max(np.abs(a_rec[:m] - a_ref[:m]))) if m else None
    if "prop_omega" in ep13:
        p_rec = np.asarray(ep13["prop_omega"], np.float64); p_ref = col(ref, "prop_omega")
        mp = min(len(p_rec), len(p_ref))
        refcheck["max_abs_prop_omega"] = float(np.max(np.abs(p_rec[:mp] - p_ref[:mp])))
    refcheck["n_steps_rec"] = ep13["n_steps"]; refcheck["n_steps_ref"] = ref["n_steps"]
    refcheck["pass"] = (refcheck["max_abs_action"] is not None and refcheck["max_abs_action"] < 1e-4
                        and ref["n_steps"] == ep13["n_steps"])
except Exception as e:
    refcheck["note"] = f"replay check error: {e!r}"
print(f"REPLAY CHECK: {json.dumps(refcheck)}", file=sys.stderr)
if not refcheck["pass"]:
    print("!! G0 replay check FAILED - operating point not reproduced. Aborting.", file=sys.stderr)
    Path(OUT).write_text(json.dumps({"smoke": SMOKE, "refcheck": refcheck, "aborted": "replay"}, indent=1))
    sys.exit(2)

runs = [ref]

if SMOKE:
    print("smoke mode: stopping after ref.", file=sys.stderr)
    Path(OUT).write_text(json.dumps({"smoke": True, "refcheck": refcheck, "runs": runs}, indent=1))
    sys.exit(0)

# ---- run 2: sham + runs 3-10: perturbed ----
print("== running sham (delta=0, inject path) ==", file=sys.stderr)
sham = run_episode(0.0, 0, "sham", inject=True)
runs.append(sham)
for delta in DELTAS:
    for sign in (+1, -1):
        tag = f"d{sign:+d}{delta:g}".replace("+", "+")
        tag = f"d{'+' if sign>0 else '-'}{delta:g}"
        print(f"== running {tag} ==", file=sys.stderr)
        runs.append(run_episode(delta, sign, tag, inject=True))

# ---- ID0: sham == ref ----
shamcheck = {"pass": False, "max_abs_action": None, "max_abs_latched": None}
a_sham = np.asarray(sham["a_pol"], np.float64); a_ref = np.asarray(ref["a_pol"], np.float64)
m = min(len(a_sham), len(a_ref))
shamcheck["max_abs_action"] = float(np.max(np.abs(a_sham[:m] - a_ref[:m])))
lat_s = np.asarray(sham["latched"], np.float64); lat_r = np.asarray(ref["latched"], np.float64)
ml = min(len(lat_s), len(lat_r))
shamcheck["max_abs_latched"] = float(np.max(np.abs(lat_s[:ml] - lat_r[:ml])))
shamcheck["pass"] = shamcheck["max_abs_action"] < 1e-6 and shamcheck["max_abs_latched"] < 1e-6
print(f"SHAM==REF CHECK: {json.dumps(shamcheck)}", file=sys.stderr)

# ---- G1E reproduce-check vs G1 ledger (determinism / additivity gate) ----
print("== reproduce-check vs G1 ledger ==", file=sys.stderr)
old = json.loads(Path(LEDGER).read_text())
old_by_tag = {r["tag"]: r for r in old["runs"]}
repro = {"pass": False, "checked": [], "max_abs": {}, "notes": []}
REPRO_KEYS = ["n_steps", "term", "to"]
REPRO_ARR = ["a_pol", "latched", "prop_omega", "rim_angle_deg", "vx", "yaw"]
all_ok = True
for r in runs:
    tag = r["tag"]
    o = old_by_tag.get(tag)
    if o is None:
        repro["notes"].append(f"{tag}: not in ledger"); all_ok = False; continue
    entry = {"tag": tag}
    ok = True
    for k in REPRO_KEYS:
        if r.get(k) != o.get(k):
            entry[k] = {"new": r.get(k), "old": o.get(k)}; ok = False
    for name in REPRO_ARR:
        an, ao = col(r, name), col(o, name)
        if an is None or ao is None:
            entry[name] = "missing"; ok = False; continue
        mm = min(len(an), len(ao))
        ma = float(np.max(np.abs(an[:mm] - ao[:mm]))) if mm else 0.0
        entry[name] = ma
        repro["max_abs"][f"{tag}:{name}"] = ma
        if ma > 1e-6:
            ok = False
    repro["checked"].append(entry)
    if not ok:
        all_ok = False
repro["pass"] = all_ok
worst = max([v for v in repro["max_abs"].values()], default=0.0)
repro["worst_max_abs"] = worst
print(f"REPRODUCE CHECK: pass={repro['pass']} worst_max_abs={worst:.3e}", file=sys.stderr)
if not repro["pass"]:
    print("!! reproduce-check FAILED - rerun not deterministic vs ledger. Aborting analysis.", file=sys.stderr)
    Path(OUT).write_text(json.dumps({"meta": {"aborted": "reproduce"}, "repro": repro, "runs": runs}, indent=1))
    sys.exit(3)

# ================= G1E EXTENDED-WINDOW ANALYSIS =================
by_tag = {r["tag"]: r for r in runs}


def series(r, name):
    return col(r, name)


def win_slice(v, a, b):
    """half-open [a,b) clipped to available length; returns (values, n_available)."""
    if v is None:
        return None, 0
    n = len(v)
    aa, bb = min(a, n), min(b, n)
    if bb <= aa:
        return None, n
    return v[aa:bb], n


analysis = {
    "meta": {
        "K_inject": K, "K_actuate": K_ACT, "seed": SEED, "M_dims": M_DIMS, "deltas": DELTAS,
        "orig_window_halfopen": [W0, W1], "orig_window_indices": [W0, W1 - 1], "orig_n": W1 - W0,
        "ext_window_halfopen": [W0, WE1], "ext_window_indices": [W0, WE1 - 1], "ext_n": WE1 - W0,
        "tail_window_halfopen": [WT0, WT1], "tail_window_indices": [WT0, WT1 - 1], "tail_n": WT1 - WT0,
        "require_steps": REQUIRE_STEPS,
        "convention_note": ("GPT inclusive [a,b]; code half-open [a,b). Ledger orig x[164:193]=29 steps kept for "
                            "G1 comparability. Ext x[164:224]=60 steps (GPT [164,223]). Tail x[194:224]=30 steps "
                            "(GPT 194-223). Index 193 in ext but not in orig(ledger)/tail(GPT): 1-step notation "
                            "artifact, immaterial to settle/consistency."),
    },
    "per_delta": {}, "stability": [], "unstable": [], "decision": {},
}

# --- per-delta, per-primary-variable quantities ---
for delta in DELTAS:
    tp = by_tag[f"d+{delta:g}"]; tm = by_tag[f"d-{delta:g}"]
    per = {}
    for var in PRIMARY:
        yp, ym, y0 = series(tp, var), series(tm, var), series(ref, var)
        if yp is None or ym is None or y0 is None:
            per[var] = {"error": "missing series"}; continue
        n = min(len(yp), len(ym), len(y0))
        d_odd = (yp[:n] - ym[:n]) / 2.0
        d_even = (yp[:n] + ym[:n]) / 2.0 - y0[:n]
        # normalized response curve g_delta(t) = d_odd(t)/delta on EXT axis
        def q(a, b):
            s = d_odd[a:b]; e = d_even[a:b]
            return {"n": len(s),
                    "l2_odd": float(np.linalg.norm(s)) if len(s) else 0.0,
                    "l2_even": float(np.linalg.norm(e)) if len(e) else 0.0,
                    "mean_odd": float(np.mean(s)) if len(s) else 0.0,
                    "max_abs_odd": float(np.max(np.abs(s))) if len(s) else 0.0}
        orig = q(W0, min(W1, n))
        ext = q(W0, min(WE1, n))
        tail = q(WT0, min(WT1, n))
        # normalized slope s(delta)=||d_odd||/delta on both windows
        s_orig = orig["l2_odd"] / delta if orig["n"] else None
        s_ext = ext["l2_odd"] / delta if ext["n"] else None
        # rho = ||d_even||/||d_odd|| (verdict even/odd); INDETERMINATE if ||d_odd||~0
        def rho(o, e):
            if e < 1e-12:
                return {"rho_even_over_odd": None, "status": "INDETERMINATE (||d_odd||~0)"}
            return {"rho_even_over_odd": e / o, "status": "ok"}
        rho_o = rho(orig["l2_odd"], orig["l2_even"])
        rho_e = rho(ext["l2_odd"], ext["l2_even"])
        # odd/even (original code ratio_odd_over_even), labeled
        oe_o = (orig["l2_odd"] / orig["l2_even"]) if orig["l2_even"] > 1e-12 else None
        oe_e = (ext["l2_odd"] / ext["l2_even"]) if ext["l2_even"] > 1e-12 else None
        # E_tail = sum_tail ||d_odd||^2 / sum_ext ||d_odd||^2  (per var, never across dims)
        t_odd_tail = d_odd[WT0:min(WT1, n)]; t_odd_ext = d_odd[W0:min(WE1, n)]
        num = float(np.sum(t_odd_tail ** 2)) if len(t_odd_tail) else 0.0
        den = float(np.sum(t_odd_ext ** 2)) if len(t_odd_ext) else 0.0
        e_tail = (num / den) if den > 1e-18 else None
        # window-end response value + trend (last value of d_odd on ext, and linear-fit slope over last 10 ext steps)
        ext_odd = d_odd[W0:min(WE1, n)]
        end_val = float(ext_odd[-1]) if len(ext_odd) else None
        trend = None
        if len(ext_odd) >= 10:
            xg = np.arange(len(ext_odd))[-10:]; yg = ext_odd[-10:]
            trend = float(np.polyfit(xg, yg, 1)[0])
        per[var] = {"orig_window": orig, "ext_window": ext, "tail_window": tail,
                    "slope_norm_orig": s_orig, "slope_norm_ext": s_ext,
                    "rho_orig": rho_o, "rho_ext": rho_e,
                    "odd_over_even_orig": oe_o, "odd_over_even_ext": oe_e,
                    "E_tail": e_tail, "end_value_dodd": end_val, "end_trend_slope": trend}
    analysis["per_delta"][f"{delta:g}"] = per

# --- curve cosine similarity C_delta between g_0.02 and g_delta on EXT axis (per var) ---
# g_delta = d_odd/delta ; cosine is scale-invariant so C_delta = cos(d_odd(0.02), d_odd(delta)) on EXT.
base = 0.02
bp, bm = by_tag[f"d+{base:g}"], by_tag[f"d-{base:g}"]
for var in PRIMARY:
    y0 = series(ref, var)
    n0 = min(len(series(bp, var)), len(series(bm, var)), len(y0))
    d_odd_base = (series(bp, var)[:n0] - series(bm, var)[:n0]) / 2.0
    b_ext = d_odd_base[W0:min(WE1, n0)]
    for delta in DELTAS:
        tp, tm = by_tag[f"d+{delta:g}"], by_tag[f"d-{delta:g}"]
        nd = min(len(series(tp, var)), len(series(tm, var)), len(y0))
        d_odd_d = (series(tp, var)[:nd] - series(tm, var)[:nd]) / 2.0
        m = min(len(b_ext), len(d_odd_d[W0:min(WE1, nd)]))
        d_ext = d_odd_d[W0:min(WE1, nd)]
        if m and np.linalg.norm(b_ext[:m]) > 1e-12 and np.linalg.norm(d_ext[:m]) > 1e-12:
            C = float(np.dot(b_ext[:m], d_ext[:m]) / (np.linalg.norm(b_ext[:m]) * np.linalg.norm(d_ext[:m])))
        else:
            C = None
        analysis["per_delta"][f"{delta:g}"].setdefault(var, {})["C_vs_0.02_ext"] = C

# --- stability table (all runs; falls/early-term kept, never deleted) ---
for r in runs:
    n = r["n_steps"]
    reached = n >= REQUIRE_STEPS
    fc = r.get("feet_contact")
    fc_arr = np.asarray(fc, np.float64) if fc is not None else None
    contact_summary = None
    if fc_arr is not None and fc_arr.size:
        # per-sole contact fraction + whether contact pattern changes over the run
        frac = fc_arr.mean(axis=0).tolist()
        # contact-mode change: any step where the boolean contact pair flips
        flips = int(np.sum(np.any(np.diff((fc_arr > 0.5).astype(np.int8)), axis=0) > 0)) if len(fc_arr) > 1 else 0
        contact_summary = {"sole_contact_frac": frac, "contact_pair_flips": flips,
                           "ncon_min": int(np.min(r["ncon"])) if r.get("ncon") else None,
                           "ncon_max": int(np.max(r["ncon"])) if r.get("ncon") else None}
    wo = col(r, "wheel_omega")
    entry = {"tag": r["tag"], "delta": r["delta"], "sign": r["sign"], "n_steps": n,
             "reached_step_223": reached, "term": r["term"], "to": r["to"],
             "finished_ok": r["finished_ok"], "fell_any": r["fell_any"],
             "fall_step": r.get("fall_step"), "contact": contact_summary,
             "wheel_omega_end": float(wo[-1]) if wo is not None and len(wo) else None,
             "status": "OK" if (reached and r["finished_ok"] and not r["fell_any"]) else "UNSTABLE_RESPONSE"}
    analysis["stability"].append(entry)
    if entry["status"] != "OK":
        analysis["unstable"].append(entry["tag"])

# --- decision-rule evaluation (quantities; final mapping per verdict rules) ---
# severe non-proportionality: slope_norm_ext spread across deltas (max/min) per var
nonprop = {}
for var in PRIMARY:
    slopes = []
    for delta in DELTAS:
        s = analysis["per_delta"][f"{delta:g}"].get(var, {}).get("slope_norm_ext")
        if s is not None:
            slopes.append((delta, s))
    if slopes:
        vals = [s for _, s in slopes]
        nonprop[var] = {"slopes_ext": dict((f"{d:g}", s) for d, s in slopes),
                        "max_over_min": (max(vals) / min(vals)) if min(vals) > 1e-12 else None}
analysis["decision"]["nonproportionality_ext"] = nonprop
analysis["decision"]["note"] = ("Quantities only. Mapping per verdict: severe non-proportional -> G2=NOT_TRIGGERED; "
                                "small-amp local consistency -> LOCAL_LINEAR_REGION_CANDIDATE (rule out numerical "
                                "precision/contact switching/actuator limiting first); fall/persistent divergence/"
                                "contact-mode change -> ID2/ID4=FAIL_OR_INCONCLUSIVE (keep failed data).")

# ---- write ledger ----
ledger = {"meta": analysis["meta"], "refcheck": refcheck, "shamcheck": shamcheck,
          "repro": {"pass": repro["pass"], "worst_max_abs": worst},
          "analysis": analysis, "runs": runs}
Path(OUT).write_text(json.dumps(ledger))
print(f"wrote G1E ledger to {OUT} ({len(runs)} runs)", file=sys.stderr)

# ---- summary ----
print("\n== G1E SUMMARY ==", file=sys.stderr)
print(f"replay:{'PASS' if refcheck['pass'] else 'FAIL'} sham:{'PASS' if shamcheck['pass'] else 'FAIL'} "
      f"repro:{'PASS' if repro['pass'] else 'FAIL'}(worst {worst:.2e})", file=sys.stderr)
print(f"unstable: {analysis['unstable']}", file=sys.stderr)
for var in PRIMARY:
    line = [var]
    for delta in DELTAS:
        pd = analysis["per_delta"][f"{delta:g}"].get(var, {})
        line.append(f"d{delta:g}:s_ext={pd.get('slope_norm_ext')}")
    print("  " + " ".join(line), file=sys.stderr)
print("nonprop max/min(ext):", json.dumps({k: v.get("max_over_min") for k, v in nonprop.items()}), file=sys.stderr)