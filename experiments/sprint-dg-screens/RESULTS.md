# Sprint DG-1 / DG-2 / DG-4 — zero-training screens (2026-12-11, official CLI + m0_replay)

All runs after the A3 training lock released (no concurrency, per K62 §6.2 / R-lock).

## DG-1 pre-spend falsifier — node assignment is not the lever (8-39, official sim)

`drive = r48` fixed; only the `finish` node's move swapped. Program `sprint-a2-deploy.json`
(drive → finish at t≥1.8, recover=BACK).

| finish move | result | finished |
|---|---|---|
| r48_sprint_hinge_long (control) | **2.27** | 32/32 |
| r45_sprint_hinge | 2.27 | 32/32 |
| r50_q24 | 2.27 | 32/32 |
| r44_sprint_seed1203 | 2.27 | 32/32 |
| r40_sprint_lb | 2.27 | 32/32 |
| r47_sprint_control_long | 2.28 | 32/32 |
| r42_sprint_t1a1 | 2.28 | 32/32 |
| r52_launch_full | 2.27 | 32/32 |
| a2_fin (the SIGTERM-killed finish arm) | 2.27 | 32/32 |
| single-node r48 (no handoff at all) | 2.27 | 32/32 |

**Verdict: the pre-registered falsifier fired.** No available move holds more speed through
1.8 s → line than the incumbent; the whole spread is ≤10 ms, i.e. within panel noise. Therefore
**the deficit is not a node-assignment problem**, and A2R's prize cannot come from swapping or
specialising a node — only from a gait that is not in this set. (All nine are same-basin
descendants, which is exactly the limitation K68 described.)

## DG-2 r52 checkpoint mining — a selection finding, not a promotion (8-39)

r52's 40-minute launch arm was published as `choice: last` with `ts_evals: []` (never scored).

| launch move (same 3-phase graph) | result | finished |
|---|---|---|
| ckpt-8257536 | 2.33 | 23/32 |
| ckpt-12500992 | 2.33 | 27/32 |
| ckpt-27000832 | **2.33** | **29/32** |
| ckpt-54050816 (the published export) | **2.37** | 27/32 |
| control: launch = r48 | 2.34 | 20/32 |

**Verdicts:** (a) the export really was the worst point of that run — intermediates recover ~40 ms
and 2 more finished seeds, confirming the checkpoint-selection lesson from Steps/r48 (K64, K49);
(b) but every variant loses to the single-node incumbent 2.27/32-32 by ~60-100 ms, and the
control row reproduces K66's 2.335/20-32 ⇒ **the 3-phase graph itself costs ~70 ms** (node-entry
penalty, C3). This is a diagnosis of unscored runs, **not** evidence for phase training, and it
does not unlock LAUNCH_ONLY (K65 G0 stays NOT_EVALUABLE).

## DG-4 first-ever per-zone actuator telemetry for r48 (8-39, m0_replay, Python env)

`home/dg4-r48-zones.json`; 32 seeds, 31 finished, bar 4.5 m, `scale_cur=1.0` (nominal physics).

| zone | bound | zone_s | vx m/s | atlim | copper W | mech W | mech/copper | h_std | vz_rms | vy_rms |
|---|---|---|---|---|---|---|---|---|---|---|
| start | 1.00 | 0.825 | 1.275 | 0.624 | 38.11 | 15.33 | 0.402 | 0.0187 | 0.254 | 0.407 |
| accel | 2.00 | 0.442 | 2.368 | 0.534 | 39.72 | 18.22 | 0.459 | 0.0054 | 0.255 | 0.355 |
| cruise | 3.50 | 0.623 | 2.488 | 0.471 | 37.17 | 18.12 | 0.487 | 0.0071 | 0.284 | 0.381 |
| finish | 4.50 | 0.414 | 2.531 | **0.472** | 36.42 | **18.53** | 0.509 | 0.0077 | **0.303** | **0.404** |

**Readings:**
1. The stored-knowledge claim "cruise/finish atlim is low ⇒ top speed is not torque-limited" is
   **refuted**: finish `atlim = 0.472` — 47 % of substeps sit at the commanded-current limit, and
   `mech = 18.5 W` against the per-joint envelope (K71 §2: 0.641 N·m plateau, ~2.4–3.2 W/joint ×
   10 leg joints ⇒ 24–32 W only if every joint peaks at once) means roughly **60–75 % of a bound
   that is not simultaneously reachable**. Little room to add force; the honest reading is
   *not current-limited but close to the envelope*, consistent with E09-P2's null.
2. **Efficiency improves with speed** (mech/copper 0.402 → 0.509), so the late-window problem is
   not a degrading engine.
3. **New mechanism lead: the late window leaks speed sideways and vertically.** finish is the worst
   zone for both `vz_rms` (0.303) and `vy_rms` (0.404). Our reward penalises heading *angle*
   (`1 − cos hdg`) and has never penalised **lateral velocity**. An upper bound on the recoverable
   gain from zeroing the lateral leak is Δv_x ≈ v_y²/2v_x ≈ 0.404²/5.06 ≈ **0.032 m/s ≈ 12 ms over
   the race** — not the missing 75 ms, but it is measured, cheap to test, and direction-correct.

## What this changes in the plan
- A2R (finish-node arm): expected prize collapses to ~0 on this evidence; it is only worth running
  if the recipe also changes (r48's own hinge reward + a gait-level term), never as a node swap.
- The live hypotheses are now: (i) a different gait family (DG-6 archive screen running now;
  if nothing in 786 exports holds speed late, K68's latch claim upgrades to the whole explored
  family); (ii) gait-shape terms absent from our recipe — air_time with the run-tightened swing
  window gated on measured body speed, foot_slip at −0.1, and a **vy (lateral-velocity) penalty**
  from reading 3.

## DG-6 archive screen — decisive negative (595 scored exports, 212 distinct behaviours)

`tools/archive_late_speed_screen.py` over every `policy.mlp.json` on this box, 16 seeds, Python env
(`home/archive-screen/summary.json`).

First pass reported **13 policies with finish-zone vx ≥ 2.7 m/s** — **that was an artifact**: every
one of them had `total_t = NaN`, and the same numbers repeated across 9 run dirs (the same ckpt file
copied per run), i.e. the E12 §116 failure mode (`speed_fin` computed over NaN/`zone_s=nan`
episodes). After filtering non-finite rows and deduplicating by (total_t, finish, cruise):

| stage | count |
|---|---|
| scored rows | 595 |
| finite rows | 530 |
| distinct behaviours | **212** |
| finish-zone vx ≥ 2.7 m/s | **0** |
| archive maximum | **2.608 m/s** (`r52 ckpt-47251456`), r48 itself 2.535–2.582 |
| best total_t in the archive | 2.291 (`r52 ckpt-23756800`) / 2.295 (r48 ckpt-19505152) |
| unscored | 191 (missing `.bin`, e.g. `r1/supplement/**`) |

**Verdict — DG-6's pre-declared decisive branch fires**: nothing in our own history (all reward eras,
every dose, 12 checkpoint taps per run) sustains a materially better late speed than r48. Within a
single consistent measurement scale the headroom is **+0.06 m/s**, while the leaders hold ~0.3 m/s
more than us in the same window (TS traces). ⇒ **K68's attractor claim upgrades from "this policy's
action neighbourhood" to "the explored gait family is latched."**

Consequences, in order:
1. More continuation training in this basin is not a candidate for the missing 90–107 ms (A3's
   downhill curve is the same story from the other side).
2. Within-basin reward surgery (DG-10 anti-brake/slip, DG-7 smoothing ramp) is still worth one arm,
   but must be sized honestly: the archive says the basin's late ceiling is ≈2.6 m/s, so its upside
   is tens of ms, not 100.
3. The only routes with actual support for ~0.1 s are **out-of-basin**: a different donor/initialiser
   or a phase/imitation-guided entry into a different attractor (DG-11, gated on the leader's own
   kinematics as the reference), and — legal but labelled — the sim-limit path (#1/#2 win clean, so
   that is not required and is currently not queued).

## DG-1 re-scored at judgment precision (`--json`, 4 decimals; the first pass used --brief = 2 dp)

The first table on this screen was printed with `--brief`, which rounds to 0.01 s — coarser than the
20 ms MDE the conclusion is supposed to clear, so it proved nothing. Re-run with `--json` on 8-39,
per-seed paired against the r48/r48 control:

| finish move | best-16/32 | Δ vs r48 | paired mean Δ | paired median |
|---|---|---|---|---|
| r45_sprint_hinge | 2.2725 | −1.9 ms | −2.2 ms | 0.0 |
| r50_q24 | 2.2731 | −1.3 | −1.3 | 0.0 |
| r44_sprint_seed1203 | 2.2737 | −0.6 | +1.9 | 0.0 |
| r48 (control) | 2.2744 | 0 | 0 | 0 |
| r40_sprint_lb | 2.2744 | 0.0 | +2.8 | 0.0 |
| r52_launch_full | 2.2744 | 0.0 | −1.9 | 0.0 |
| a2_fin | 2.2750 | +0.6 | +0.3 | 0.0 |
| r42_sprint_t1a1 | 2.2756 | +1.2 | +1.6 | 0.0 |
| r47_sprint_control_long | 2.2775 | +3.1 | +3.4 | 0.0 |

**All nine arms sit within ±4 ms of the control, medians exactly 0.** At judgment precision the
node-assignment verdict holds: swapping the finish move among everything we own changes the race by
a few milliseconds, an order of magnitude below the 20 ms MDE and ~25× below the 90–107 ms deficit.

## Reconciling the two late-speed definitions (advisory-driven correction)

Zone means from the archived traces (`torso_reach` crossings, 3.5→4.5 m) versus 0.2 s instantaneous
`root_x` windows, same files, same units:

| | zone mean vx | 1.6–1.8 | 1.8–2.0 | 2.0–2.2 |
|---|---|---|---|---|
| @quacker s8 | **2.826** | 2.498 | 2.696 | **2.780** |
| @bonuck s13 | **2.754** | 2.674 | 2.726 | 2.735 |
| ours s8 | **2.483** | 2.434 | 2.501 | **2.457** |

So the load-bearing statement is **not** "we actively brake" — ours goes 2.434 → 2.501 → 2.457, i.e.
**flat with a −0.04 m/s ripple** — it is **"both leaders are still accelerating into the line
(+0.28 / +0.34 m/s) while our gait has already capped out at ≈2.5 m/s."** The earlier "decelerating"
phrasing is corrected to *capped / not accelerating*; the K71 §11 amplitude-inversion conclusion
(same cadence 3.33 Hz, our hip swing largest, ankle swing smallest, step length shortest) is
unaffected because it rests on the zone means, which agree in sign and size.
Also: all three files are `DUCKTRJ1`, nq=21, 1501 frames, byte-exact, so the 3-float tail layout is
identical — yet the middle column reads 9–18 (@quacker), 1–2 (@bonuck), 0 (ours). A biped cannot have
9–18 feet down, so **that column is not a foot-count in all three recordings**; only @bonuck's is
interpretable, which is exactly the limitation recorded in K71 §11.

## Donor screening — the reachable alternative basins are all far worse (`duckbench probe`)

`probe sprint programs/sprint-fast.json --node run --candidates …` (practice seeds 0-7, best-4-of-8):

| library move | result | note |
|---|---|---|
| base-run-forward@2 | **4.500 s** | the kit's own lineage ancestor; raw vx=0.7 |
| hurdles-fast-walker@1 | 5.648 s | high-stepping walk |
| base-hop-forward@3 / @2 | 5.971 / 6.864 s | the only aerial gaits available |
| base-run-forward@3 | 6.313 s | |
| base-low-charge@2 | 8.484 s | |
| steer-walk@1 | 12.048 s | |
| stock (alpha_walking) | 22.601 s | where every chain of ours starts |

⇒ **No reachable published donor comes within 2× of our 2.27 s**, so a donor swap cannot buy the
90–107 ms; the basin we are stuck in is, among things we can obtain, already the best one. The only
untested donor class is upstream's own HF-published velocity-tracking walk policies (same plant,
~0.75 m/s class gait) — expected to land near the 4.5–5.6 s band above; bounded check, not assumed.
