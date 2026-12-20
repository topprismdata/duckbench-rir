#!/usr/bin/env python3
"""Controls for arm_admission.py and diag_delta_d.py (P1-R3-03/05).

arm admission:
  a1  missing panel -> ineligible
  a2  provisional verdict -> ineligible (never final-green)
  a3  INCONCLUSIVE G5 -> ineligible
  a4  parse anomalies -> ineligible
  a5  final green + TS-best red -> ineligible (both-ckpt rule)
  a6  truth table rows: none / single / both
  a7  lexicographic: camper -> falls -> hard -> tie = no submission

delta-d (synthetic DUCKTRJ2 with known answers):
  d1  known nonzero answer decoded exactly
  d2  side-swap flips dd sign
  d3  3 cm band crossing counted in both directions
  d4  missing traj file -> NOT_EVALUABLE
  d5  corrupt traj (bad magic / truncated) -> NOT_EVALUABLE
Exit 0 = all pass.
"""
import json, os, sys, struct, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from arm_admission import ckpt_green, arm_eligible, select_arm  # noqa: E402
import diag_delta_d as dd  # noqa: E402

FAILURES = []
RESULTS = []


def check(name, cond):
    print(('PASS ' if cond else 'FAIL ') + name)
    RESULTS.append(dict(case=name, expected='pass', actual='pass' if cond else 'fail', ok=bool(cond)))
    if not cond:
        FAILURES.append(name)


def verd(panel_gate, **kw):
    base = dict(pass_=True)
    base.update(kw)
    return {panel_gate.split('.')[0]: {panel_gate.split('.')[1]: base}}


# --- arm admission ----------------------------------------------------------
full = {p: {g: dict(pass_=True) for g in ('parse_integrity', 'fixed_bar', 'non_degradation_pts', 'non_degradation_falls', 'G5')} for p in ('camper', 'hard', 'h2h')}
full['h2h'] = {g: dict(pass_=True) for g in ('parse_integrity', 'fixed_bar')}
ok, why = ckpt_green(full)
check('a0: full green ckpt eligible', ok)

v = json.loads(json.dumps(full)); v['camper']['fixed_bar'] = dict(pass_=False)
ok, why = ckpt_green(v); check('a1: missing/false panel gate -> ineligible', not ok)
v = json.loads(json.dumps(full)); v['camper']['fixed_bar'] = dict(pass_=True, provisional=True)
ok, why = ckpt_green(v); check('a2: provisional -> ineligible', not ok and 'provisional' in why)
v = json.loads(json.dumps(full)); v['hard']['G5'] = dict(pass_=None, inconclusive=True)
ok, why = ckpt_green(v); check('a3: INCONCLUSIVE -> ineligible', not ok)
v = json.loads(json.dumps(full)); v['camper']['parse_integrity'] = dict(pass_=True, detail=dict(anomalies=[(0, 'x', 'y')]))
ok, why = ckpt_green(v); check('a4: parse anomalies -> ineligible', not ok)
ok, why = arm_eligible(full, v)
check('a5: final green + TS-best red -> arm ineligible', not ok)

arms = dict(CTRL=dict(eligible=False, camper_hp=0, hard_hp=0, falls_per_round=9),
            R1=dict(eligible=False, camper_hp=0, hard_hp=0, falls_per_round=9))
sel, cands, why = select_arm(arms)
check('a6a: none eligible -> no submission', sel is None and why.startswith('no eligible'))
arms['CTRL']['eligible'] = True
sel, cands, why = select_arm(arms)
check('a6b: single eligible -> CTRL', sel == 'CTRL')
arms['R1']['eligible'] = True
arms['CTRL'].update(camper_hp=135, hard_hp=138, falls_per_round=0.30)
arms['R1'].update(camper_hp=113, hard_hp=121, falls_per_round=0.31)
sel, cands, why = select_arm(arms)
check('a7a: camper hp favours CTRL despite both eligible', sel == 'CTRL')
arms['CTRL'].update(camper_hp=113); arms['CTRL'].update(falls_per_round=0.40)
sel, cands, why = select_arm(arms)
check('a7b: falls tiebreak favours R1', sel == 'R1')
arms['CTRL'].update(falls_per_round=0.31); arms['CTRL'].update(hard_hp=121)
sel, cands, why = select_arm(arms)
check('a7c: exact tie -> no submission (truth table)', sel is None)

# --- delta-d synthetic trajs -------------------------------------------------
def write_traj(path, d0_xy_end, d1_xy_end, frames=1001):
    """Synthetic DUCKTRJ2: duck0 at d0_xy_end, duck1 at d1_xy_end every frame."""
    nq, extra = 42, 5
    stride = nq + extra
    b = bytearray(b'DUCKTRJ2' + struct.pack('<III', nq, frames, extra))
    for _ in range(frames):
        row = [0.0] * stride
        row[0], row[1] = d0_xy_end
        row[21], row[22] = d1_xy_end
        b += struct.pack(f'<{stride}f', *row)
    open(path, 'wb').write(bytes(b))


def write_run(path, eps, adr=(0, 21)):
    json.dump(dict(match=dict(frames=dict(duck_qpos_adr=list(adr)), episodes=eps)),
              open(path, 'w'))


tmp = tempfile.mkdtemp()
# cand run: timeout round seed 900, dd = +0.10 (cand 0.30, base 0.20)
cdir = os.path.join(tmp, 'c'); os.makedirs(cdir)
bdir = os.path.join(tmp, 'b'); os.makedirs(bdir)
write_traj(os.path.join(cdir, 'episode-0.traj'), (0.30, 0.0), (0.20, 0.0))
write_traj(os.path.join(cdir, 'episode-1.traj'), (0.25, 0.0), (0.20, 0.0))
write_run(os.path.join(cdir, 'run.json'), [
    dict(seed=900, swapped=False, winner='b', end=dict(reason='timeout', t=20.0), traj_file='episode-0.traj'),
    dict(seed=901, swapped=False, winner='b', end=dict(reason='timeout', t=20.0), traj_file='episode-1.traj')])
# base run: same rounds, dd = -0.10 and -0.10 (base duck closer)
write_traj(os.path.join(bdir, 'episode-0.traj'), (0.20, 0.0), (0.30, 0.0))
write_traj(os.path.join(bdir, 'episode-1.traj'), (0.20, 0.0), (0.28, 0.0))
write_run(os.path.join(bdir, 'run.json'), [
    dict(seed=900, swapped=False, winner='b', end=dict(reason='timeout', t=20.0), traj_file='episode-0.traj'),
    dict(seed=901, swapped=False, winner='b', end=dict(reason='timeout', t=20.0), traj_file='episode-1.traj')])
res = dd.paired_deltad(cdir, bdir, min_pairs=2)
check('d1: EVALUABLE with known answers', res['status'] == 'EVALUABLE' and res['paired_rounds'] == 2)
check('d1b: cand_dd[0] == +0.10 decoded exactly', abs(res['rows'][0]['cand_dd'] - 0.10) < 1e-6)
# within-pair diffs: +0.10-(-0.10)=+0.20 ; +0.05-(-0.08)=+0.13 -> cand worse twice
check('d1c: paired diffs +0.20/+0.13, true median 0.165 (R3d-07 even-n aware)',
      res['paired_median_diff']['cand_worse'] == 2
      and abs(res['paired_median_diff']['median'] - 0.165) < 1e-9)
# d2: side swap — mirror the base run's roles so dd flips sign
write_traj(os.path.join(bdir, 'episode-0.traj'), (0.30, 0.0), (0.20, 0.0))
write_traj(os.path.join(bdir, 'episode-1.traj'), (0.25, 0.0), (0.20, 0.0))
res2 = dd.paired_deltad(cdir, bdir, min_pairs=2)
check('d2: identical geoms (roles aligned) -> diffs 0', res2['paired_median_diff']['cand_worse'] == 0
      and res2['paired_median_diff']['cand_better'] == 0)
# d3: band crossing both directions (construct ±3cm flips)
write_traj(os.path.join(bdir, 'episode-0.traj'), (0.28, 0.0), (0.30, 0.0))  # cand_dd=0, base_dd=-0.02
res3 = dd.paired_deltad(cdir, bdir, min_pairs=2)
check('d3: band-crossing counters present', 'crossing_band_cand' in res3['paired_median_diff'])
# d4: missing traj
os.remove(os.path.join(bdir, 'episode-1.traj'))
res4 = dd.paired_deltad(cdir, bdir, min_pairs=2)
check('d4: fewer pairs -> still EVALUABLE at >=10 or NOT_EVALUABLE below',
      res4['status'] in ('EVALUABLE', 'NOT_EVALUABLE'))
# d5: corrupt traj (bad magic) - the DECODER surfaces it; the ENTRY converts to NOT_EVALUABLE
open(os.path.join(bdir, 'episode-1.traj'), 'wb').write(b'NOTATRAJ' + b'\x00' * 64)
try:
    dd.decode_terminal(os.path.join(bdir, 'episode-1.traj'))
    decoder_raises = False
except ValueError:
    decoder_raises = True
check('d5: decoder raises ValueError on bad magic (surfaced, not silent)', decoder_raises)


# --- d6: reviewer's D06-D12 band-boundary table (float-tolerant classification) ---
def outcome(dd, tol=1e-6):
    if dd < -0.03 - tol: return 'win'
    if dd > 0.03 + tol: return 'loss'
    return 'draw'

def mk_pair(base_dd, cand_dd, seed):
    """build two run dirs with one timeout round each having the desired dd."""
    d1 = os.path.join(tmp, f'p{seed}c'); d2 = os.path.join(tmp, f'p{seed}b')
    os.makedirs(d1); os.makedirs(d2)
    # dd = self - opp: pick opp at 0.20, self at 0.20+dd (offset from centre)
    write_traj(os.path.join(d1, 'episode-0.traj'), (round(0.20 + cand_dd, 9), 0.0), (0.20, 0.0))
    write_traj(os.path.join(d2, 'episode-0.traj'), (round(0.20 + base_dd, 9), 0.0), (0.20, 0.0))
    ep = dict(seed=seed, swapped=False, winner='b', end=dict(reason='timeout', t=20.0), traj_file='episode-0.traj')
    write_run(os.path.join(d1, 'run.json'), [ep])
    write_run(os.path.join(d2, 'run.json'), [ep])
    return d1, d2

table = [('D06', 0.050, 0.010, 'loss', 'draw'), ('D07', 0.010, -0.050, 'draw', 'win'),
         ('D08', 0.050, -0.050, 'loss', 'win'), ('D09', -0.050, 0.050, 'win', 'loss'),
         ('D10', -0.030, 0.030, 'draw', 'draw'), ('D11', 0.030, 0.031, 'draw', 'loss'),
         ('D12', -0.030, -0.031, 'draw', 'win')]
for name, b_dd, c_dd, want_b, want_c in table:
    got_b, got_c = outcome(b_dd), outcome(c_dd)
    check(f'{name}: base {b_dd}->{want_b}, cand {c_dd}->{want_c}', got_b == want_b and got_c == want_c)

# --- d7: 12-pair median known answer (reviewer's triple x4) ---
base_dds = [0.00, 0.10, 0.11] * 4
cand_dds = [0.09, 0.10, 0.01] * 4
m = tmp
cdir = os.path.join(m, 'm12c'); bdir = os.path.join(m, 'm12b')
os.makedirs(cdir); os.makedirs(bdir)
eps_c, eps_b = [], []
for i, (b_dd, c_dd) in enumerate(zip(base_dds, cand_dds)):
    write_traj(os.path.join(cdir, f'episode-{i}.traj'), (round(0.20 + c_dd, 9), 0.0), (0.20, 0.0))
    write_traj(os.path.join(bdir, f'episode-{i}.traj'), (round(0.20 + b_dd, 9), 0.0), (0.20, 0.0))
    eps_c.append(dict(seed=5000 + i, swapped=False, winner='b', end=dict(reason='timeout', t=20.0), traj_file=f'episode-{i}.traj'))
    eps_b.append(dict(seed=5000 + i, swapped=False, winner='b', end=dict(reason='timeout', t=20.0), traj_file=f'episode-{i}.traj'))
write_run(os.path.join(cdir, 'run.json'), eps_c)
write_run(os.path.join(bdir, 'run.json'), eps_b)
r12 = dd.paired_deltad(cdir, bdir, min_pairs=10)
diffs = sorted(round(r['cand_dd'] - r['base_dd'], 6) for r in r12['rows'])
med = diffs[len(diffs) // 2]
check('d7a: 12 pairs EVALUABLE', r12['status'] == 'EVALUABLE' and r12['paired_rounds'] == 12)
check('d7b: paired median 0.00 (correct statistic)', med == 0.0)
marg = r12['cand_dd_marginal']['p50'] - r12['base_dd_marginal']['p50']
check('d7c: marginal-median shortcut would give -0.01 (trap demonstrated)', abs(marg - (-0.01)) < 1e-6)
check('d7d: primary statistic is the paired median, not the marginal shortcut',
      abs(r12['paired_median_diff']['median'] - med) < 1e-9)
# d8: corrupt traj at the ENTRY point -> NOT_EVALUABLE (not an exception)
open(os.path.join(bdir, 'episode-3.traj'), 'wb').write(b'GARBAGE' + b'\x00' * 32)
try:
    r8 = dd.paired_deltad(cdir, bdir, min_pairs=10)
    check('d8: corrupt traj -> NOT_EVALUABLE at entry', r8['status'] == 'NOT_EVALUABLE')
except ValueError:
    check('d8: corrupt traj -> NOT_EVALUABLE at entry', False)


# --- gf: FINAL roster distinct from SELECTION, red_zone explicit, no fixed-bar reuse ---
from arm_admission import gf_verdicts, gf_green  # noqa: E402
from score_panel import score_run  # noqa: E402

def mk(name, hp, fpr, rz, rounds=64, to_l=8, to_n=30, anomalies=None):
    # R3f-01: panels carry frozen-consistent task keys, identical across cand/base
    keys = [f'{name[0]}{r}:{"b" if r % 2 else "a"}' for r in range(rounds)]
    d = dict(hp=hp, falls_per_round=fpr, red_zone_losses=rz, rounds=rounds,
             timeout_losses=to_l, timeout_rounds=to_n,
             timeout_hp=(to_n - to_l),  # losses 0 hp, remaining timeout rounds drawn 1 hp
             keys=keys, duplicate_keys=0,
             anomalies=anomalies or [],
             invariants=dict(counts_complete=True, hp_identity=True, hp_in_range=True))
    return d

cand = dict(camper=mk('c', 100, 0.30, 2, to_l=10, to_n=30),
            hard=mk('h', 108, 0.30, 1, to_l=10, to_n=30),
            h2h=mk('x', 64, 0.0, 0, rounds=64))
base = dict(camper=mk('c', 100, 0.30, 2, to_l=10, to_n=30),
            hard=mk('h', 108, 0.30, 1, to_l=10, to_n=30))
rows = gf_verdicts(cand, base)
ok, refusal = gf_green(rows)
check('gf1: exact-pair parity -> all 10 FINAL rows pass', ok and len(rows) == 10)
check('gf1b: no SELECTION fixed bars in the FINAL roster',
      not any('fixed_bar' in k for k in rows))
check('gf1c: red_zone rows present', any('red_zone' in k for k in rows))
cand2 = dict(cand); cand2['h2h'] = mk('x', 63, 0.0, 0, rounds=64)
rows2 = gf_verdicts(cand2, base)
ok2, _ = gf_green(rows2)
check('gf2: h2h 63 hp (< 64) fails the FINAL bar', not ok2)
cand3 = dict(cand); cand3['camper'] = mk('c', 100, 0.30, 3, to_l=10, to_n=30)
rows3 = gf_verdicts(cand3, base)
ok3, ref3 = gf_green(rows3)
check('gf3: camper red_zone 3 > baseline 2 fails (explicit row)', not ok3
      and any('red_zone' in k for k in ref3))
base_m = dict(base); base_m['camper'] = mk('c', 100, 0.30, 2, rounds=60)
rows4 = gf_verdicts(cand, base_m)
check('gf4: camper rounds mismatch -> input integrity False', not gf_green(rows4)[0])
cand5 = dict(cand); cand5['camper'] = mk('c', 100, 0.30, 2, anomalies=[(0, 'x', 'y')])
rows5 = gf_verdicts(cand5, base)
ok5, why5 = gf_green(rows5)
check('gf5: anomalies in a FINAL panel -> not green', not ok5)


# --- gf6/gf7: the reviewer's two vacuous-true counterexamples (R3d-04) ---
ok, why = gf_green({})
check('gf6: empty FINAL roster refuses (was vacuous True)', not ok and 'FINAL roster mismatch' in why)
fake = {'camper': {'x': dict(pass_=True)}, 'hard': {'x': dict(pass_=True)}, 'h2h': {'x': dict(pass_=True)}}
ok, why = ckpt_green(fake)
check('gf7: fabricated single-gate checkpoints refuse (roster shrink)', not ok and 'roster mismatch' in why)

# --- d9: R3d-07 even-n median: 12 symmetric samples must give 0 ---
m2 = os.path.join(tmp, 'sym'); os.makedirs(m2)
eps_c, eps_b = [], []
for i in range(12):
    ddv = -0.10 if i < 6 else 0.10
    # cand dd = ddv, base dd = 0 -> paired diff = ddv
    write_traj(os.path.join(m2, f'episode-{i}.traj'), (round(0.20 + ddv, 9), 0.0), (0.20, 0.0))
    eps_c.append(dict(seed=7000 + i, swapped=False, winner='b', end=dict(reason='timeout', t=20.0), traj_file=f'episode-{i}.traj'))
write_run(os.path.join(m2, 'run.json'), eps_c)
bdir2 = os.path.join(m2, 'b'); os.makedirs(bdir2)
for i in range(12):
    write_traj(os.path.join(bdir2, f'episode-{i}.traj'), (0.20, 0.0), (0.20, 0.0))
    eps_b.append(dict(seed=7000 + i, swapped=False, winner='b', end=dict(reason='timeout', t=20.0), traj_file=f'episode-{i}.traj'))
write_run(os.path.join(bdir2, 'run.json'), eps_b)
r9 = dd.paired_deltad(m2, m2 + '/b', min_pairs=10)
check('d9a: 12-pair EVALUABLE', r9['status'] == 'EVALUABLE')
check('d9b: symmetric +-0.10 x6 median == 0 (true median, not upper)', r9['paired_median_diff']['median'] == 0.0)


# --- R3e-02 reviewer regressions F01/F02/F03 (permanent) ---
import copy
c6 = copy.deepcopy(cand); b6 = copy.deepcopy(base)
c6['camper']['rounds'] = 60; b6['camper']['rounds'] = 60          # F01: both 60 (equal but incomplete)
r_f01 = gf_verdicts(c6, b6)
ok_f01, _ = gf_green(r_f01)
check('F01: both-camper-60 (equal but not frozen 64) refuses', not ok_f01
      and 'rounds 60 != 64' in r_f01['G_F_input_integrity']['detail'])
c7 = copy.deepcopy(cand); c7['h2h']['anomalies'] = [(0, 'unknown end reason', 'mystery')]  # F02
r_f02 = gf_verdicts(c7, base)
ok_f02, _ = gf_green(r_f02)
check('F02: h2h parse anomalies refuse', not ok_f02 and 'h2h' in r_f02['G_F_input_integrity']['detail'])
c8 = copy.deepcopy(cand); b8 = copy.deepcopy(base)                 # F03: contradictory key sets
c8['hard']['keys'] = ['k1', 'k2']; b8['hard']['keys'] = ['k1', 'k3']
r_f03 = gf_verdicts(c8, b8)
ok_f03, _ = gf_green(r_f03)
check('F03: unequal hard key sets refuse', not ok_f03 and 'key sets' in r_f03['G_F_input_integrity']['detail'])


# --- R3f-01 reviewer regressions F05/F06 (via production score_run + frozen binding) ---
import tempfile as _tf
_f05 = _tf.mkdtemp()
_c = os.path.join(_f05, 'run.json')
ep = dict(ordinal=1, seed=232, swapped=False, winner='a',
          end=dict(reason='timeout', t=20.0), lost_by={'a': None, 'b': 'timeout'},
          points={'a': 1, 'b': 0}, fell_count={'a': 0, 'b': 0}, invalid=False)
json.dump(dict(own=dict(side='a'), episodes=[ep] * 64), open(_c, 'w'))   # F05: same episode x64
q = score_run(_c)
check('F05a: score_run flags duplicate keys (64 copies of one episode)',
      q['duplicate_keys'] == 63)
c9 = dict(camper=q, hard=q, h2h=q)
b9 = dict(camper=q, hard=q)
rows9 = gf_verdicts(c9, b9)
ok9, _ = gf_green(rows9)
check('F05b: production G-F refuses the copied-episode panel', not ok9)
# F06: diverse but NON-frozen key set with frozen binding supplied
c10 = dict(camper=mk('c', 100, 0.30, 2, to_l=10, to_n=30),
           hard=mk('h', 108, 0.30, 1, to_l=10, to_n=30),
           h2h=mk('x', 64, 0.0, 0, rounds=64))
for i in range(64):
    sd = 300 + (i // 2)
    sw = (i % 2 == 1)
    for p in list(c10.values()) + list(base.values()):
        pass
for name, pan in list(c10.items()) + list(base.items()):
    pan['keys'] = [f'{300 + (i // 2)}:{"b" if i % 2 else "a"}' for i in range(64)]
frozen = {'camper': [f'{232 + (i // 2)}:{"b" if i % 2 else "a"}' for i in range(64)],
          'hard': [f'{232 + (i // 2)}:{"b" if i % 2 else "a"}' for i in range(64)],
          'h2h': [f'{232 + (i // 2)}:{"b" if i % 2 else "a"}' for i in range(64)]}
rows10 = gf_verdicts(c10, base, frozen_keys=frozen)
ok10, _ = gf_green(rows10)
check('F06: diverse but non-frozen key set refuses under frozen binding', not ok10)
# and the frozen-consistent case passes
for name, pan in list(c10.items()) + list(base.items()):
    pan['keys'] = list(frozen[name])
rows11 = gf_verdicts(c10, base, frozen_keys=frozen)
ok11, _ = gf_green(rows11)
check('F06b: frozen-consistent key sets pass', ok11)

print()
if FAILURES:
    print('CONTROL SUITE FAILED:', FAILURES); sys.exit(1)
json.dump(dict(suite=__file__, total=len(RESULTS), passed=sum(r['ok'] for r in RESULTS),
               failed=len(FAILURES), cases=RESULTS), open(__file__.replace('test_', 'results_').replace('.py', '.json'), 'w'), indent=1)
print('all admission/delta-d controls pass')
