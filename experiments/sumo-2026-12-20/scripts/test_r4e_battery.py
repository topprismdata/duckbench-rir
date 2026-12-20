#!/usr/bin/env python3
"""R4e acceptance battery (reviewer matrix T33a-T34h), all mock / zero real calls.

R4e-01 opponent identity source closure:
  T33a  delete opponent_paths entirely, keep valid-format SHA          -> LOCK refused
  T33b  a panel's identity source missing                              -> LOCK refused
  T33c  replace actual camper asset after LOCK                         -> submit refused
  T33d  h2h source is a valid file but not the frozen ba60 identity    -> LOCK refused
R4e-02 independent SELECTION score derivation:
  T34a  scoring_record files are placeholder byte strings              -> LOCK refused
  T34b  records derive CTRL win, summary claims R1 win                 -> LOCK refused
  T34c  tamper one checkpoint's eligibility (summary + reshaved files) -> LOCK refused
  T34d  required panel missing from scoring records                    -> LOCK refused
  T34e  valid synthetic SELECTION chain selecting R1                   -> full chain PASS
  T34f  valid synthetic SELECTION chain selecting CTRL                 -> full chain PASS
  T34g  both arms ineligible / exact tie                               -> cannot enter FINAL
  T34h  valid selection + true-order FINAL + full mock authorization   -> mock submit exactly once
"""
import copy, hashlib, json, os, shutil, subprocess, sys, tempfile, time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import selection_fixture as sf
import selection_derive as sd
from r4c_fixture import (write_group_record, write_selection_result,
                         write_selection_inputs_manifest, write_opponents_frozen_contract,
                         CANON_OPPONENT, GROUPS, RUN_KEYS, PLANNED_NAMES,
                         key_to_group, hh, SPECS, SELECTION_SCOPE)

FAILURES = []
RESULTS = []


def check(name, cond, detail=''):
    print(('PASS ' if cond else 'FAIL ') + name + (('  | ' + detail) if detail else ''))
    RESULTS.append(dict(case=name, ok=bool(cond), detail=str(detail)[:200]))
    if not cond:
        FAILURES.append(name)


FROZEN = json.load(open(os.path.join(HERE, '..', 'contracts', 'final_tasks.json')))
FROZEN_KEYS = FROZEN['keys']


def write_group_outputs(sb, exp_sha, base_sha, opp_sha, planned):
    paths = {}
    for (panel, role) in GROUPS:
        p = planned[RUN_KEYS[(panel, role)]]
        write_group_record(p, panel, role, CANON_OPPONENT[panel], exp_sha, base_sha,
                           opp_sha[panel])
        paths[(panel, role)] = p
    return paths


def new_sandbox(root, name, arm='R1', specs=None, summary_override=None,
                opp_file_overrides=None):
    """Create a complete sandbox with contracts/scripts copied (paths patched) and
    static inputs + structured SELECTION records. Returns state dict."""
    sb = os.path.join(root, name)
    os.makedirs(os.path.join(sb, 'scripts'), exist_ok=True)
    os.makedirs(os.path.join(sb, 'contracts'), exist_ok=True)
    for f in ('final_task_guard.py', 'arm_admission.py', 'score_panel.py', 'r4c_fixture.py',
              'selection_derive.py', 'selection_fixture.py', 'submit_executor.py'):
        src = open(os.path.join(HERE, f)).read()
        if f == 'final_task_guard.py':
            src = src.replace("HERE = os.path.dirname(os.path.abspath(__file__))",
                              f"HERE = {os.path.join(sb, 'scripts')!r}")
            src = src.replace("ROOT = os.path.dirname(HERE)", f"ROOT = {sb!r}")
        if f == 'submit_executor.py':
            src = src.replace("HERE = os.path.dirname(os.path.abspath(__file__))",
                              f"HERE = {os.path.join(sb, 'scripts')!r}")
            src = src.replace("ROOT = os.path.dirname(HERE)", f"ROOT = {sb!r}")
        open(os.path.join(sb, 'scripts', f), 'w').write(src)
    for c in ('final_tasks.json', 'experiment_contract.json', 'gate_contract.json'):
        shutil.copy(os.path.join(HERE, '..', 'contracts', c), os.path.join(sb, 'contracts'))
    exp = os.path.join(sb, 'export_A')
    open(exp, 'wb').write(b'cand-bytes')
    base = sf.write_ba60_export(os.path.join(sb, 'ba60'))
    opp = {p: os.path.join(sb, f'opp_{p}.bin') for p in ('camper', 'hard')}
    for p, path in opp.items():
        open(path, 'wb').write(b'opp-' + p.encode())
    opp['h2h'] = base
    # frozen opponent contract is always over the ORIGINAL sandbox asset bytes (a
    # real frozen contract is fixed before LOCK); overrides then simulate substitution.
    froz = write_opponents_frozen_contract(os.path.join(sb, 'contracts', 'opponents_frozen.json'), opp)
    if opp_file_overrides:
        for p, content in opp_file_overrides.items():
            if p == 'h2h' and isinstance(content, dict):
                alt = sf.write_ba60_export(os.path.join(sb, 'alt_ba60'), variant=content.get('variant', b'ALT'))
                opp['h2h'] = alt
            else:
                open(opp[p], 'wb').write(content)
    exp_sha = hh(exp)
    base_sha = sd.baseline_identity(base)
    opp_sha = {p: (sd.canonical_opponent_identity(path) if os.path.isdir(path) else hh(path))
               for p, path in opp.items()}
    eff_specs = specs if specs is not None else sf.DEFAULT_SPECS
    # selection inputs manifest: use synthetic opp canonical sha; if overrides, the
    # frozen contract hashes correspond to the overridden content
    sinp, sel_inputs_sha = write_selection_inputs_manifest(
        os.path.join(sb, 'selection_inputs_manifest.json'), sb, exp_sha, base_sha,
        arm=arm, panel_specs=eff_specs, opp_paths=opp)
    sel = os.path.join(sb, 'selection_result.json')
    if summary_override is not None:
        json.dump(dict(arms=summary_override), open(sel, 'w'))
    else:
        arms = sf.arms_summary_from_specs(eff_specs)
        json.dump(dict(arms=arms), open(sel, 'w'))
    outdir = os.path.join(sb, 'final_outputs'); os.makedirs(outdir)
    planned = {rk: os.path.join(outdir, rk.replace('.', '_') + '.json') for rk in PLANNED_NAMES}
    manifest = dict(arm=arm, export=exp, baseline_export=base, seed_range='232-263',
                    rounds_per_panel=64, panels=['camper', 'hard', 'h2h'], final_run_dir=outdir,
                    opponent_sha256=opp_sha, opponent_paths=opp,
                    selection_result=sel, selection_inputs_manifest=sinp,
                    selection_scoring_inputs_sha256=sel_inputs_sha,
                    planned_final_outputs=planned)
    mp = os.path.join(sb, 'manifest.json'); json.dump(manifest, open(mp, 'w'))
    json.dump(dict(S1=1201), open(os.path.join(sb, 'run_record.json'), 'w'))
    return dict(sb=sb, mp=mp, manifest=manifest, exp=exp, base=base, exp_sha=exp_sha,
                base_sha=base_sha, opp_sha=opp_sha, opp_paths=opp, sel=sel, sinp=sinp,
                sel_inputs_sha=sel_inputs_sha, planned=planned, outdir=outdir, arm=arm)


def refresh_selection_hashes(sb):
    """Recompute selection_inputs_manifest shas + selection_scoring_inputs_sha256 in
    the manifest after a fixture edit (so only the semantic derivation can catch it)."""
    sinp = os.path.join(sb, 'selection_inputs_manifest.json')
    doc = json.load(open(sinp))
    for it in doc['inputs']:
        it['sha256'] = (sd.canonical_opponent_identity(it['path'])
                        if os.path.isdir(it['path']) else hh(it['path']))
    json.dump(doc, open(sinp, 'w'))
    canon = sorted((it['role'], it['sha256']) for it in doc['inputs'])
    sha = hashlib.sha256(json.dumps(canon, separators=(',', ':')).encode()).hexdigest()
    mp = os.path.join(sb, 'manifest.json')
    m = json.load(open(mp)); m['selection_scoring_inputs_sha256'] = sha
    json.dump(m, open(mp, 'w'))
    return sha


def guard_cmd(sb):
    return os.path.join(sb, 'scripts', 'final_task_guard.py')


def g(sb, *args):
    return subprocess.run([sys.executable, guard_cmd(sb)] + list(args),
                          capture_output=True, text=True, cwd=sb)


def full_chain(st, submit_mode=False, fake_bin=None):
    """LOCK -> BEGIN -> produce 5 outputs -> 320 complete-entry -> TERMINAL PASS.
    Returns dict with each step's returncode/stdout paths."""
    out = {}
    r = g(st['sb'], 'lock', '--manifest', st['mp']); out['lock'] = r
    if r.returncode != 0:
        return out
    r = g(st['sb'], 'begin', '--now', '2026-12-20T10:00:00Z'); out['begin'] = r
    gpaths = write_group_outputs(st['sb'], st['exp_sha'], st['base_sha'], st['opp_sha'], st['planned'])
    out['gpaths'] = gpaths
    for k in FROZEN_KEYS:
        rr = g(st['sb'], 'complete-entry', '--key', k, '--result', gpaths[key_to_group(k)])
        if rr.returncode != 0:
            out['complete_fail'] = (k, rr)
            return out
    r = g(st['sb'], 'terminal', '--terminal', 'PASS', '--now', '2026-12-20T10:30:00Z')
    out['terminal'] = r
    return out


def prep_query_authorization(st):
    """R5 + anchor + admission artifacts for the submit gate (same shape as R4d)."""
    sb = st['sb']
    shutil.copy(st['sel'], os.path.join(sb, 'contracts', 'selection_result.json'))
    r5 = dict(authorized=True, owner_auto_submit=True, round='sumo-he-2026-12-20',
              run_record_sha256=hh(os.path.join(sb, 'run_record.json')),
              experiment_contract_sha256=hh(os.path.join(sb, 'contracts', 'experiment_contract.json')),
              gate_contract_sha256=hh(os.path.join(sb, 'contracts', 'gate_contract.json')),
              approved_candidate_set=['R1', 'CTRL'], receipt_sha256=None)
    receipt = dict(review_round='R5', experiment_id='sumo-he-2026-12-20',
                   approved_candidate_set=['R1', 'CTRL'],
                   approved_contract_sha256=r5['experiment_contract_sha256'],
                   run_record_sha256=r5['run_record_sha256'],
                   owner_auto_submit=True, authorization_scope=SELECTION_SCOPE)
    rp = os.path.join(sb, 'contracts', 'r5_approval_receipt.json')
    json.dump(receipt, open(rp, 'w'))
    r5['receipt_sha256'] = hh(rp)
    json.dump(r5, open(os.path.join(sb, 'contracts', 'r5_authorization.json'), 'w'))
    json.dump(dict(approvals=[dict(round='R5', receipt_sha256=r5['receipt_sha256'],
                                   authorized=True, approval_id='own-r5-001')]),
              open(os.path.join(sb, 'contracts', 'authorization_anchor.json'), 'w'))
    gates = ['camper.fixed_bar', 'camper.non_degradation_pts', 'camper.non_degradation_falls',
             'camper.G5', 'camper.parse_integrity',
             'hard.fixed_bar', 'hard.non_degradation_pts', 'hard.non_degradation_falls',
             'hard.G5', 'hard.parse_integrity',
             'h2h.fixed_bar', 'h2h.parse_integrity']
    gv = {n: (dict(pass_=True, verdict='PASS') if n.endswith('.G5') else dict(pass_=True)) for n in gates}
    adm = dict(selected_arm=st['arm'], arm_eligible=True, selected_export_sha256=st['exp_sha'],
               final_state='PASS', integrity_ok=True, gate_verdicts=gv)
    json.dump(adm, open(os.path.join(sb, 'contracts', 'submission_admission.json'), 'w'))


def ctrl_winning_specs():
    """All arms eligible, CTRL wins on camper_hp (118 > 116)."""
    sp = copy.deepcopy(sf.DEFAULT_SPECS)
    sp['camper']['CTRL.final'].update(hp=118)
    sp['camper']['CTRL.ts_best'].update(hp=120)
    sp['camper']['R1.final'].update(hp=116)
    sp['camper']['R1.ts_best'].update(hp=116)
    sp['hard']['CTRL.final'].update(hp=126)
    sp['hard']['CTRL.ts_best'].update(hp=128)
    return sp


def main():
    tmp = tempfile.mkdtemp(prefix='r4e_')

    # ---------- T33a: opponent_paths deleted entirely, valid-format SHA ----------
    st = new_sandbox(tmp, 't33a')
    m = json.load(open(st['mp'])); del m['opponent_paths']
    m['opponent_sha256']['camper'] = 'a' * 64
    json.dump(m, open(st['mp'], 'w'))
    r = g(st['sb'], 'lock', '--manifest', st['mp'])
    check('T33a: opponent_paths deleted (valid-format sha kept) -> LOCK refused',
          r.returncode == 2 and 'opponent_paths' in r.stdout, r.stdout.strip()[:120])

    # ---------- T33b: a panel's identity source missing ----------
    st = new_sandbox(tmp, 't33b')
    m = json.load(open(st['mp'])); del m['opponent_paths']['hard']
    json.dump(m, open(st['mp'], 'w'))
    r = g(st['sb'], 'lock', '--manifest', st['mp'])
    check('T33b: hard opponent source missing -> LOCK refused',
          r.returncode == 2 and 'opponent_paths' in r.stdout, r.stdout.strip()[:120])
    st2 = new_sandbox(tmp, 't33b2')
    m = json.load(open(st2['mp'])); del m['opponent_sha256']['h2h']
    json.dump(m, open(st2['mp'], 'w'))
    r = g(st2['sb'], 'lock', '--manifest', st2['mp'])
    check('T33b2: h2h declared identity missing -> LOCK refused',
          r.returncode == 2 and 'opponent_sha256' in r.stdout, r.stdout.strip()[:120])
    st3 = new_sandbox(tmp, 't33b3')
    os.remove(st3['opp_paths']['camper'])
    r = g(st3['sb'], 'lock', '--manifest', st3['mp'])
    check('T33b3: camper source file absent on disk -> LOCK refused',
          r.returncode == 2 and 'opponent source' in r.stdout, r.stdout.strip()[:120])

    # ---------- T33d: h2h source valid file but not frozen ba60 ----------
    st = new_sandbox(tmp, 't33d', opp_file_overrides={'h2h': dict(variant=b'NOT-BA60-valid-other-export')})
    # declared sha matches actual file, but frozen contract expects the original
    m = json.load(open(st['mp']))
    m['opponent_sha256']['h2h'] = sd.canonical_opponent_identity(st['opp_paths']['h2h'])
    json.dump(m, open(st['mp'], 'w'))
    r = g(st['sb'], 'lock', '--manifest', st['mp'])
    check('T33d: h2h source valid file but != frozen ba60 -> LOCK refused',
          r.returncode == 2 and ('opponent' in r.stdout and 'frozen' in r.stdout),
          r.stdout.strip()[:130])

    # ---------- T34a: placeholder bytes as scoring_record ----------
    st = new_sandbox(tmp, 't34a')
    man = json.load(open(st['sinp']))
    for it in man['inputs']:
        if it['role'].endswith('.scoring_record'):
            open(it['path'], 'wb').write(it['role'].replace('.', '-').encode())
    refresh_selection_hashes(st['sb'])
    r = g(st['sb'], 'lock', '--manifest', st['mp'])
    check('T34a: placeholder scoring_record bytes -> LOCK refused',
          r.returncode == 2 and 'derivation' in r.stdout, r.stdout.strip()[:130])

    # ---------- T34b: records derive CTRL win, summary claims R1 ----------
    st = new_sandbox(tmp, 't34b', specs=ctrl_winning_specs(),
                     summary_override=sf.arms_summary_from_specs(sf.DEFAULT_SPECS))
    r = g(st['sb'], 'lock', '--manifest', st['mp'])
    check('T34b: records derive CTRL win, summary claims R1 -> LOCK refused',
          r.returncode == 2 and 'derivation mismatch' in r.stdout, r.stdout.strip()[:130])

    # ---------- T34c: tamper one checkpoint summary/record + valid resha ----------
    st = new_sandbox(tmp, 't34c')
    man = json.load(open(st['sinp']))
    h2h_path = next(it['path'] for it in man['inputs'] if it['role'] == 'h2h.scoring_record')
    doc = json.load(open(h2h_path))
    # make R1.ts_best h2h hp 60 (<80 bar) while summary still says R1 eligible
    doc['records']['R1.ts_best'] = sf.make_panel_record(
        'h2h', 'R1.ts_best', doc['records']['R1.ts_best']['export_sha256'], hp=60)
    json.dump(doc, open(h2h_path, 'w'))
    refresh_selection_hashes(st['sb'])
    r = g(st['sb'], 'lock', '--manifest', st['mp'])
    check('T34c: one checkpoint ineligible in records, summary claims eligible -> LOCK refused',
          r.returncode == 2 and 'derivation mismatch' in r.stdout, r.stdout.strip()[:130])

    # ---------- T34d: required panel missing ----------
    st = new_sandbox(tmp, 't34d')
    man = json.load(open(st['sinp']))
    man['inputs'] = [it for it in man['inputs'] if it['role'] != 'h2h.scoring_record']
    json.dump(man, open(st['sinp'], 'w'))
    refresh_selection_hashes(st['sb'])
    r = g(st['sb'], 'lock', '--manifest', st['mp'])
    check('T34d: h2h scoring record panel missing -> LOCK refused',
          r.returncode == 2 and 'h2h.scoring_record' in r.stdout, r.stdout.strip()[:130])

    # ---------- T34g: both ineligible / exact tie -> cannot enter FINAL ----------
    sp_inel = copy.deepcopy(sf.DEFAULT_SPECS)
    sp_inel['camper']['CTRL.final'].update(hp=100)
    sp_inel['camper']['CTRL.ts_best'].update(hp=100)
    sp_inel['camper']['R1.final'].update(hp=100)
    sp_inel['camper']['R1.ts_best'].update(hp=100)
    arms_inel = sf.arms_summary_from_specs(sp_inel)
    for a in arms_inel:
        arms_inel[a]['eligible'] = False
    st = new_sandbox(tmp, 't34g_inel', specs=sp_inel, summary_override=arms_inel)
    r = g(st['sb'], 'lock', '--manifest', st['mp'])
    check('T34g-ineligible: both arms ineligible -> no selected arm, LOCK refused',
          r.returncode == 2 and 'selected arm' in r.stdout, r.stdout.strip()[:130])
    sp_tie = copy.deepcopy(sf.DEFAULT_SPECS)
    for panel in ('camper', 'hard'):
        sp_tie[panel]['R1.final'].update(hp=sp_tie[panel]['CTRL.final']['hp'],
                                         falls=sp_tie[panel]['CTRL.final']['falls'])
        sp_tie[panel]['R1.ts_best'].update(hp=sp_tie[panel]['CTRL.ts_best']['hp'],
                                           falls=sp_tie[panel]['CTRL.ts_best']['falls'])
    arms_tie = sf.arms_summary_from_specs(sp_tie)
    st = new_sandbox(tmp, 't34g_tie', specs=sp_tie, summary_override=arms_tie)
    r = g(st['sb'], 'lock', '--manifest', st['mp'])
    check('T34g-tie: exact tie across frozen lexicographic rule -> no arm, LOCK refused',
          r.returncode == 2 and 'selected arm' in r.stdout, r.stdout.strip()[:130])

    # ---------- T34e / T34h: full chain selecting R1 + mock submit once ----------
    st = new_sandbox(tmp, 't34e')
    out = full_chain(st)
    ok = (out.get('lock') and out['lock'].returncode == 0
          and out.get('begin') and out['begin'].returncode == 0
          and 'complete_fail' not in out
          and out.get('terminal') and out['terminal'].returncode == 0)
    check('T34e: valid SELECTION chain selects R1 -> LOCK/BEGIN/320/PASS all pass', ok,
          (out.get('terminal').stdout.strip()[:60] if out.get('terminal') else 'failed earlier'))
    prep_query_authorization(st)
    r = subprocess.run([sys.executable, os.path.join(st['sb'], 'scripts', 'submit_executor.py'), '--dry-run'],
                       capture_output=True, text=True, cwd=st['sb'])
    check('T34e-2: R1 selection chain -> submit dry-run allowed',
          r.returncode == 0 and '"submit_allowed": true' in r.stdout, r.stdout.strip()[:120])
    # mock submit once (T34h)
    fbin = os.path.join(tmp, 'bin'); os.makedirs(fbin, exist_ok=True)
    counter = os.path.join(tmp, 'duckbench_calls.log')
    fake = os.path.join(fbin, 'duckbench')
    open(fake, 'w').write('#!/bin/bash\necho "$@" >> ' + counter + '\nexit 0\n')
    os.chmod(fake, 0o755)
    env = dict(os.environ, PATH=fbin + ':' + os.environ['PATH'])
    ex = os.path.join(st['sb'], 'scripts', 'submit_executor.py')
    r1 = subprocess.run([sys.executable, ex], env=env, capture_output=True, text=True, cwd=st['sb'])
    n1 = len(open(counter).read().splitlines()) if os.path.exists(counter) else 0
    ledger = os.path.join(st['sb'], 'contracts', 'submitters.txt')
    if os.path.exists(ledger): os.remove(ledger)
    r2 = subprocess.run([sys.executable, ex], env=env, capture_output=True, text=True, cwd=st['sb'])
    n2 = len(open(counter).read().splitlines()) if os.path.exists(counter) else 0
    check('T34h: valid selection + true-order FINAL + full mock auth -> mock submit exactly once',
          r1.returncode == 0 and n1 == 1 and r2.returncode != 0 and n2 == 1,
          f'r1={r1.returncode} n1={n1} r2={r2.returncode} n2={n2}')

    # ---------- T33c: replace actual camper asset after LOCK -> submit refused ----------
    sb33c = os.path.join(tmp, 't33c')
    shutil.copytree(st['sb'], sb33c)
    for root, _d, fns in os.walk(sb33c):
        for fn in fns:
            if fn.endswith(('.json', '.txt')):
                p = os.path.join(root, fn)
                try: txt = open(p).read()
                except Exception: continue
                if st['sb'] in txt:
                    open(p, 'w').write(txt.replace(st['sb'], sb33c))
    for f in ('final_task_guard.py', 'submit_executor.py'):
        p = os.path.join(sb33c, 'scripts', f)
        txt = open(p).read().replace(st['sb'], sb33c)
        open(p, 'w').write(txt)
    for f in ('submission_claim.json', 'submitters.txt'):
        p = os.path.join(sb33c, 'contracts', f)
        if os.path.exists(p): os.remove(p)
    open(os.path.join(sb33c, 'opp_camper.bin'), 'wb').write(b'REPLACED-CAMPER-ASSET')
    r = subprocess.run([sys.executable, os.path.join(sb33c, 'scripts', 'submit_executor.py'), '--dry-run'],
                       capture_output=True, text=True, cwd=sb33c)
    check('T33c: camper asset replaced after LOCK -> submit refused',
          r.returncode != 0 and 'opponent' in r.stdout.lower(), r.stdout.strip()[:130])

    # ---------- T34f: valid chain selecting CTRL (positive) ----------
    st = new_sandbox(tmp, 't34f', arm='CTRL', specs=ctrl_winning_specs())
    out = full_chain(st)
    okf = (out.get('lock') and out['lock'].returncode == 0
           and out.get('begin') and out['begin'].returncode == 0
           and 'complete_fail' not in out
           and out.get('terminal') and out['terminal'].returncode == 0)
    check('T34f: valid SELECTION chain selects CTRL -> full chain PASS', okf,
          (out.get('lock').stdout.strip()[:60] if out.get('lock') else 'no lock')
          + ' / ' + (out.get('terminal').stdout.strip()[:40] if out.get('terminal') else ''))
    if okf:
        prep_query_authorization(st)
        # CTRL arm: admission selected arm CTRL + export sha
        admp = os.path.join(st['sb'], 'contracts', 'submission_admission.json')
        adm = json.load(open(admp)); adm['selected_arm'] = 'CTRL'
        json.dump(adm, open(admp, 'w'))
        r = subprocess.run([sys.executable, os.path.join(st['sb'], 'scripts', 'submit_executor.py'), '--dry-run'],
                           capture_output=True, text=True, cwd=st['sb'])
        check('T34f-2: CTRL selection chain -> submit dry-run allowed',
              r.returncode == 0 and '"submit_allowed": true' in r.stdout, r.stdout.strip()[:120])

    print()
    out = os.path.join(HERE, 'results_r4e_battery.json')
    json.dump(dict(suite=__file__, total=len(RESULTS), passed=sum(r['ok'] for r in RESULTS),
                   failed=FAILURES, cases=RESULTS), open(out, 'w'), indent=1)
    print(f'total={len(RESULTS)} passed={sum(r["ok"] for r in RESULTS)} failed={len(FAILURES)} -> {out}')
    sys.exit(1 if FAILURES else 0)


if __name__ == '__main__':
    main()
