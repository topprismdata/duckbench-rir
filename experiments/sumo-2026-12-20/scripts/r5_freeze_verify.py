#!/usr/bin/env python3
"""R5 final-freeze verification (read-only by default; evidence output is opt-in).

Default mode writes NOTHING: it only prints PASS/FAIL lines and a summary.
Passing --write (or --out-dir DIR) generates the evidence artifacts. The
previous READ-ONLY docstring was inaccurate because the script overwrote
evidence/r5_*.json|txt unconditionally; this revision separates the read-only
verification from evidence generation (R5 verdict non-blocking finding
R5-VERIFIER-WRITE-SEMANTICS).

Covers the R4g verdict §七 R5-01..R5-08 minimum submission contents:
  R5-01 R4g approved payload identity + production-script correspondence
  R5-02 experiment contracts (experiment/gate/seed/FINAL roster) identity
  R5-03 production runtime environment (kit, CLI, world, patch, sources, MLX)
  R5-04 formal run record (S1=1201, CTRL/R1 configs, baseline export identity)
  R5-05 production initial state (no consumed attempt / pool result / claim)
  R5-06 real asset identity (camper, house:hard, ba60 4 members + canonical)
  R5-07 owner authorization source record (see contracts/owner_authorization_source.json)
  R5-08 final execution contract (see contracts/r5_execution_contract.json)

No training, no simulation, no submission, no pool consumption. Exit 0 = all
frozen identities hold; exit 2 = any drift (the packet must not be sent then).
"""
import hashlib, json, os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
EXP = os.path.dirname(HERE)
ROOT = os.path.abspath(os.path.join(EXP, '..', '..'))
KIT = os.path.join(ROOT, 'duck-rl')
EV = os.path.join(EXP, 'evidence')
OUT_DIR = None  # set by --write / --out-dir; no file is written by default
R4G_ZIP = '/tmp/SUMO-HE-R4g.zip'
R4G_VERDICT_SHA = '26e131cf1ee563908979a83cc77cccf18cba8d688ad6ead45186f40f685197c7'
R4G_VERDICT_COMMIT = 'ef1adff'
CLI = '/Users/guohongbin/1-Projects/duckbench-rir/sources/dbcli/node_modules/duckbench'
VENV_PY = '/Users/guohongbin/1-Projects/duckbench-rir/duck-rl/.venv/bin/python'
SESSION = ('/Users/guohongbin/.omp/agent/sessions/--private-tmp--/'
           '2026-12-01T13-42-39-194Z_01a231d7-d95a-762b-92ee-fd2e93eb4fac.jsonl')

FAILS = []


def check(name, cond, detail=''):
    if not cond:
        FAILS.append(name)
    print(('PASS ' if cond else 'FAIL ') + name + (('  | ' + str(detail)[:200]) if detail else ''))


def sha(path):
    try:
        return hashlib.sha256(open(path, 'rb').read()).hexdigest()
    except OSError:
        return None


def jload(path):
    return json.load(open(path))


def emit(name, obj):
    """Write an evidence artifact only when an output dir was requested."""
    if OUT_DIR is None:
        return
    os.makedirs(OUT_DIR, exist_ok=True)
    with open(os.path.join(OUT_DIR, name), 'w') as f:
        json.dump(obj, f, indent=1)


def git(*args):
    return subprocess.run(['git', '-C', KIT] + list(args), capture_output=True, text=True).stdout.strip()


def main():
    global OUT_DIR
    if '--write' in sys.argv:
        OUT_DIR = EV
    if '--out-dir' in sys.argv:
        OUT_DIR = sys.argv[sys.argv.index('--out-dir') + 1]

    # ---------- R5-01: R4g approved payload + production correspondence ----------
    import zipfile
    z = zipfile.ZipFile(R4G_ZIP)
    zip_sha = sha(R4G_ZIP)
    names = z.namelist()
    prefix = 'SUMO-HE-R4g/'
    payload = [n for n in names if not n.endswith('/') and n != prefix + 'MANIFEST.json']
    mism, missing = [], []
    for n in payload:
        rel = n[len(prefix):]
        live = os.path.join(EXP, rel)
        if not os.path.exists(live):
            missing.append(rel); continue
        if sha(live) != hashlib.sha256(z.read(n)).hexdigest():
            mism.append(rel)
    man_zip = z.read(prefix + 'MANIFEST.json')
    man_live = open(os.path.join(EXP, 'MANIFEST.json'), 'rb').read()
    check('R5-01 zip sha == approved 5011bc2c…',
          zip_sha == '5011bc2c7767bb753ccbb613c489abd0d7195c3ec962ef89bde0a9a38dd8e076', zip_sha)
    check('R5-01 zip members == 96 (95 payload + MANIFEST)', len(names) == 96, len(names))
    check('R5-01 payload members all present in live tree', not missing, missing)
    check('R5-01 payload members byte-identical to live tree', not mism, mism)
    check('R5-01 zip MANIFEST.json == live MANIFEST.json', man_zip == man_live)
    # bidirectional closure of the R4g manifest itself
    m = json.loads(man_live)
    listed = set(m['members'])
    actual = {os.path.relpath(os.path.join(dp, f), EXP)
              for dp, _, fs in os.walk(EXP) for f in fs
              if os.path.relpath(os.path.join(dp, f), EXP) != 'MANIFEST.json'}
    # the R4g packet excludes runtime-only extras (matches/, preview, logs); closure
    # is judged on the manifest's own member set, not the whole tree
    missing_m = sorted(listed - actual)
    check('R5-01 R4g manifest members all exist', not missing_m, missing_m)
    bad_h = [k for k, v in m['members'].items()
             if not os.path.exists(os.path.join(EXP, k)) or sha(os.path.join(EXP, k)) != v]
    check('R5-01 R4g manifest hashes all match live', not bad_h, bad_h)
    check('R5-01 R4g verdict raw archived (sha)', sha(os.path.join(ROOT, 'kb/external/sumo-he-gpt-r4g-raw-2026-12-20.md')) == R4G_VERDICT_SHA)
    check('R5-01 R4g verdict commit present', git('rev-parse', '--verify', R4G_VERDICT_COMMIT + '^{commit}') == git('rev-parse', R4G_VERDICT_COMMIT))

    r501 = dict(
        r4g_zip=R4G_ZIP, r4g_zip_sha256=zip_sha, zip_members=len(names),
        payload_members=len(payload), manifest_members=len(listed),
        manifest_format=m['format'],
        payload_mismatches=mism, payload_missing=missing,
        manifest_vs_live_identical=man_zip == man_live,
        manifest_missing_members=missing_m, manifest_hash_mismatches=bad_h,
        r4g_verdict_commit=R4G_VERDICT_COMMIT,
        r4g_verdict_raw_sha256=R4G_VERDICT_SHA,
        note='R5 packet adds new files only; every R4g member is byte-identical to the approved payload.',
        external_dependencies=dict(
            r4g_zip=R4G_ZIP,
            r4g_zip_sha256='5011bc2c7767bb753ccbb613c489abd0d7195c3ec962ef89bde0a9a38dd8e076',
            cli=CLI, venv_python=VENV_PY, session_transcript=SESSION,
            note='exit 0 is a production-host verification result; these are absolute local paths and are '
                 'not bundled inside the R5 ZIP. A reviewer on another machine must supply the R4g ZIP '
                 '(sha 5011bc2c…) and the same paths or adjust the module constants.'),
    )
    emit('r5_r4g_payload_correspondence.json', r501)

    # ---------- R5-02: experiment contracts ----------
    contracts = {}
    for rel in ['contracts/experiment_contract.json', 'contracts/gate_contract.json',
                'contracts/seed_registry.json', 'contracts/seed_exposure_roster.json',
                'contracts/final_tasks.json', 'contracts/opponents_frozen.json',
                'contracts/camper_frozen.json', 'contracts/required_gates_mapping.md',
                'contracts/runtime_identity.json']:
        contracts[rel] = sha(os.path.join(EXP, rel))
    rr = jload(os.path.join(EXP, 'run_record.json'))
    check('R5-02 run_record S1 == 1201', rr.get('S1') == 1201, rr.get('S1'))
    check('R5-02 run_record frozen_at formal', isinstance(rr.get('frozen_at'), str) and rr['frozen_at'] != 'dry-run', rr.get('frozen_at'))
    check('R5-02 run_record config hashes match live',
          rr['ctrl_config_sha256'] == sha(os.path.join(KIT, 'configs/sumo/board_aligned.py'))
          and rr['r1_config_sha256'] == sha(os.path.join(KIT, 'configs/sumo/raw_host.py'))
          and rr['program_sha256'] == sha(os.path.join(KIT, 'programs/sumo-roles.json')))
    check('R5-02 run_record contract hashes match live',
          rr['gate_contract_sha256'] == contracts['contracts/gate_contract.json']
          and rr['experiment_contract_sha256'] == contracts['contracts/experiment_contract.json']
          and rr['seed_registry_sha256'] == contracts['contracts/seed_registry.json']
          and rr['runtime_identity_sha256'] == contracts['contracts/runtime_identity.json'])
    ft = jload(os.path.join(EXP, 'contracts/final_tasks.json'))
    check('R5-02 FINAL roster 320 unique keys', ft.get('total') == 320 and len(set(ft['keys'])) == 320, ft.get('total'))
    sr = jload(os.path.join(EXP, 'contracts/seed_registry.json'))
    check('R5-02 pools DEV/SELECTION/FINAL/EXCLUDED sizes',
          sr['pools']['DEV']['size'] == 32 and sr['pools']['SELECTION']['size'] == 36
          and sr['pools']['FINAL']['size'] == 32 and sr['pools']['EXCLUDED']['seeds'] == '8-71')
    ident = subprocess.run([sys.executable, os.path.join(EXP, 'scripts/check_identity.py')], capture_output=True, text=True)
    check('R5-02 check_identity identity_ok', '"identity_ok": true' in ident.stdout, ident.stdout.strip())
    seedchk = subprocess.run([sys.executable, os.path.join(EXP, 'scripts/check_seed_registry.py')], capture_output=True, text=True)
    check('R5-02 check_seed_registry exit 0', seedchk.returncode == 0, seedchk.stdout.strip()[:120])

    r502 = dict(contracts=contracts, run_record=rr,
                final_roster_total=ft['total'], final_roster_unique=len(set(ft['keys'])),
                pools={k: v.get('seeds') or v.get('size') for k, v in sr['pools'].items()},
                check_identity=ident.stdout.strip(), check_seed_registry=seedchk.stdout.strip())
    emit('r5_contract_identity.json', r502)

    # ---------- R5-03: production runtime environment ----------
    kitcfg = jload(os.path.join(KIT, 'duckbench-kit.json'))
    cli_pkg = jload(os.path.join(CLI, 'package.json'))
    main_js = sha(os.path.join(CLI, 'dist/main.js'))
    plant_man = jload(os.path.join(CLI, 'plant/microduck-legs-bam-v1/manifest.json'))
    plant_xml = sha(os.path.join(CLI, 'plant/microduck-legs-bam-v1/plant.xml'))
    ba60_sub = jload(os.path.join(KIT, 'submissions/sumo-ba60/submission.json'))
    world_sha = (ba60_sub.get('challenge') or {}).get('world')
    head = git('rev-parse', 'HEAD')
    ri = jload(os.path.join(EXP, 'contracts/runtime_identity.json'))
    srcs = list(ri['runtime_sources'])
    live_src = {p: sha(os.path.join(KIT, p)) for p in srcs}
    src_mismatch = [p for p in srcs if live_src[p] != ri['runtime_sources'][p]]
    diff_freeze_to_head = subprocess.run(['git', '-C', KIT, 'diff', ri['git_head'], 'HEAD', '--'] + srcs,
                                         capture_output=True, text=True).stdout
    patch_sha = hashlib.sha256(diff_freeze_to_head.encode()).hexdigest()
    diff_head_worktree = subprocess.run(['git', '-C', KIT, 'diff', 'HEAD', '--'] + srcs,
                                        capture_output=True, text=True).stdout
    wt_clean = diff_head_worktree == ''
    touched = git('log', '--oneline', ri['git_head'] + '..HEAD', '--', *srcs)
    touched_files = [l for l in touched.splitlines() if l.strip()]
    untracked = [l[3:] for l in git('status', '--porcelain').splitlines() if l.startswith('??')]
    # coverage boundary: 4d89bf0 is the only commit touching runtime sources since the
    # freeze head, but it also edits files OUTSIDE the pinned 8. Disclose them; the frozen
    # manifest binds exactly the 8 sources in runtime_identity.json.
    files_4d89 = [f for f in git('show', '--name-only', '--format=', '4d89bf0').splitlines() if f.strip()]
    pinned_repo_paths = set('duck-rl/' + p for p in srcs)
    kit_files_4d89 = [f for f in files_4d89 if f.startswith('duck-rl/')]
    kit_outside_pinned = [f for f in kit_files_4d89 if f not in pinned_repo_paths]
    init_rel = 'duck-rl/duck_rl/challenges/__init__.py'
    init_sha = sha(os.path.join(ROOT, init_rel))
    init_delta = subprocess.run(['git', '-C', ROOT, 'show', '4d89bf0', '--', init_rel],
                                capture_output=True, text=True).stdout
    seesaw_added = ('+    from .seesaw import SeesawAdapter' in init_delta
                    and '+            "seesaw-race": SeesawAdapter' in init_delta)
    sumo_removed = ('-    from .sumo import SumoAdapter' in init_delta
                    or '-            "sumo": SumoAdapter' in init_delta)
    sumo_registration_intact = seesaw_added and not sumo_removed
    ver = subprocess.run([VENV_PY, '-c',
                          'import sys, json, platform, importlib.metadata as md;'
                          'print(json.dumps(dict(python=sys.version.split()[0], platform=platform.platform(),'
                          'mlx=md.version("mlx"), torch=md.version("torch"), mujoco=md.version("mujoco"),'
                          'numpy=md.version("numpy"))))'],
                         capture_output=True, text=True)
    try:
        mlx_id = json.loads(ver.stdout)
    except Exception:
        mlx_id = dict(error=ver.stderr.strip()[:200])
    check('R5-03 kit_version 1.31.2', kitcfg.get('kit_version') == '1.31.2', kitcfg.get('kit_version'))
    check('R5-03 cli_version 0.3.87', kitcfg.get('cli_version') == '0.3.87' and cli_pkg.get('version') == '0.3.87')
    check('R5-03 runtime source hashes match frozen', not src_mismatch, src_mismatch)
    check('R5-03 frozen tracked patch reproduces as diff(freeze_head..HEAD)',
          patch_sha == ri['tracked_patch_sha256'], patch_sha)
    check('R5-03 runtime sources clean vs current HEAD', wt_clean)
    check('R5-03 only 4d89bf0 touched runtime sources since freeze head',
          len(touched_files) == 1 and '4d89bf0' in touched_files[0], touched_files)
    check('R5-03 world sha recorded in frozen ba60 submission', world_sha == 'sha256:53340ff10b27ab7781ccb7cbab16af691140af387c4c97f7929606243aa908a4', world_sha)
    check('R5-03 kit files touched by 4d89bf0 outside pinned 8 = __init__.py + budget-ledger',
          sorted(kit_outside_pinned) == sorted([init_rel, 'duck-rl/budget-ledger.jsonl']), kit_outside_pinned)
    check('R5-03 __init__.py delta registers seesaw only (sumo adapter registration intact)',
          sumo_registration_intact, dict(seesaw_added=seesaw_added, sumo_removed=sumo_removed))

    r503 = dict(
        kit=kitcfg, cli_package_version=cli_pkg.get('version'), cli_main_js_sha256=main_js,
        node=subprocess.run(['/Users/guohongbin/.local/bin/node', '--version'], capture_output=True, text=True).stdout.strip(),
        plant=dict(manifest_sha256=sha(os.path.join(CLI, 'plant/microduck-legs-bam-v1/manifest.json')),
                   plant_xml_sha256=plant_xml, mujoco_version=plant_man.get('mujoco_version'),
                   upstream=plant_man.get('upstream')),
        world=dict(challenge=ba60_sub.get('challenge'), world_sha256=world_sha,
                   provenance='world_sha256 is recorded in the frozen ba60 submission.json (challenge.world); '
                              'the CLI computes it at runtime via createHash("sha256") over the world file '
                              '(dist/chunk-3NXRP4ZV.js). It is not a standalone recomputable artifact inside '
                              'the kit; the frozen submission.json is the registered provenance.'),
        coverage_boundary=dict(
            pinned_runtime_sources=sorted(srcs),
            commit_range=ri['git_head'] + '..HEAD',
            kit_files_touched_by_4d89bf0=kit_files_4d89,
            kit_files_outside_pinned=kit_outside_pinned,
            init_py_sha256=init_sha,
            init_py_delta='registers SeesawAdapter only (+1 import, +1 registry entry); the sumo adapter '
                          'registration (from .sumo import SumoAdapter; "sumo": SumoAdapter) is unchanged',
            sumo_adapter_source='duck_rl/challenges/sumo.py is pinned and NOT touched by any commit in '
                                '08542a7..HEAD',
            budget_ledger='duck-rl/budget-ledger.jsonl touched by 4d89bf0 (seesaw/sprint appends); an '
                          'accounting ledger, not a runtime source',
        ),
        runtime_identity=dict(frozen=ri, live_sources=live_src, source_mismatches=src_mismatch,
                              freeze_head=ri['git_head'], current_head=head,
                              tracked_patch_sha256_recomputed=patch_sha,
                              tracked_patch_matches_frozen=patch_sha == ri['tracked_patch_sha256'],
                              worktree_clean_vs_head=wt_clean,
                              commits_touching_runtime_sources=touched_files,
                              untracked_kit_files=untracked),
        mlx_identity=mlx_id,
        reconciliation=('runtime_identity.json was frozen at HEAD=08542a7 with the seesaw worktree '
                        'patch uncommitted; that patch was committed verbatim in 4d89bf0, so the '
                        'recorded tracked_patch_sha256 reproduces exactly as '
                        'git diff 08542a7..HEAD over the 8 runtime sources. All 8 source hashes '
                        'are unchanged; later experiment commits (de6ec9f..ef1adff) do not touch '
                        'them. Untracked kit files are outside the runtime-source set.'),
    )
    emit('r5_runtime_environment.json', r503)

    # ---------- R5-04: formal run record ----------
    base = jload(os.path.join(EXP, 'contracts/opponents_frozen.json'))['opponents']['h2h']
    sys.path.insert(0, HERE)
    import selection_derive as sd
    ba60_dir = os.path.join(KIT, 'submissions/sumo-ba60')
    canon = sd.baseline_identity(ba60_dir)
    members = sd.export_member_hashes(ba60_dir)
    check('R5-04 ba60 canonical identity == frozen', canon == base['sha256'], canon)
    check('R5-04 ba60 members == frozen', all(members[k] == v for k, v in base['members'].items()))
    check('R5-04 no formal CTRL/R1 export exists yet',
          not os.path.exists(os.path.join(KIT, 'submissions/sumo-ctrl'))
          and not os.path.exists(os.path.join(KIT, 'submissions/sumo-r1')))
    rr_path = os.path.join(EXP, 'run_record.json')
    rr_live_sha = sha(rr_path)
    rr_committed = subprocess.run(
        ['git', '-C', ROOT, 'show', 'de6ec9f:experiments/sumo-2026-12-20/run_record.json'],
        capture_output=True).stdout
    rr_committed_sha = hashlib.sha256(rr_committed).hexdigest() if rr_committed else None
    rr_mtime = os.path.getmtime(rr_path)
    rr_byte_identical = rr_live_sha == rr_committed_sha
    check('R5-04 run_record byte-identical to committed original (de6ec9f)', rr_byte_identical,
          dict(live=rr_live_sha, committed=rr_committed_sha))
    r504 = dict(run_record=rr, config_sha256=dict(
        ctrl=rr['ctrl_config_sha256'], r1=rr['r1_config_sha256'], program=rr['program_sha256']),
        baseline_export=dict(kind='export_dir', canonical_sha256=canon, members=members,
                             frozen_canonical=base['sha256'], frozen_members=base['members']),
        formal_exports_present=False,
        run_record_integrity=dict(
            sha256=rr_live_sha, committed_sha256=rr_committed_sha, byte_identical=rr_byte_identical,
            frozen_at=rr.get('frozen_at'), mtime_unix=rr_mtime,
            mtime_note='The live file mtime is later than frozen_at. The content is byte-identical to the '
                       'committed original (de6ec9f), so no byte changed; the mtime reflects a later '
                       'identical-content filesystem operation during the R3h control-testing window '
                       '(evidence/r3h_control_runs.txt shares the same mtime and its F11 case reads the '
                       'existing formal record). frozen_at remains the authoritative freeze timestamp.'),
        note='CTRL/R1 formal exports do not exist (zero training authorized); the frozen gate '
             'baseline identity is the ba60 export dir above.')
    emit('r5_formal_run_record.json', r504)

    # ---------- R5-05: production initial state ----------
    absent = ['attempts', 'contracts/final_task.json', 'contracts/selection_result.json',
              'contracts/r5_authorization.json', 'contracts/authorization_anchor.json',
              'contracts/submission_claim.json', 'contracts/r5_approval_receipt.json']
    present_bad = [p for p in absent if os.path.exists(os.path.join(EXP, p))]
    runs = os.listdir(os.path.join(KIT, 'home/runs'))
    formal_runs = [r for r in runs if r in ('sumo-ctrl', 'sumo-r1')]
    ledger = [json.loads(l) for l in open(os.path.join(KIT, 'budget-ledger.jsonl')) if l.strip()]
    # This round started 2026-12-20 (local time). ALL train entries since then are disclosed.
    # The two sumo smokes of this round:
    #   r1-smoke      -> config configs/sumo/raw_host.py       (TS_EVAL enabled on DEV 100-131)
    #   sumo-r1-smoke -> config configs/sumo/raw_host_smoke.py (TS_EVAL disabled; SMOKE-01 authorized)
    # The r1-smoke label lacks the 'sumo-' prefix, so it must be matched explicitly.
    # p15-finish-cont (same round) is the sprint ladder, NOT sumo.
    SUMO_ROUND_LABELS = {'r1-smoke', 'sumo-r1-smoke'}
    FORMAL_ARM_LABELS = {'sumo-ctrl', 'sumo-r1'}
    round_train = [e for e in ledger if e.get('kind') == 'train'
                   and str(e.get('start', '')) >= '2026-12-20']
    sumo_round_train = [e for e in round_train if e.get('label') in SUMO_ROUND_LABELS]
    nons_sumo_round_train = [e for e in round_train if e.get('label') not in SUMO_ROUND_LABELS]
    formal_train = [e for e in sumo_round_train if e.get('label') in FORMAL_ARM_LABELS]
    over_smoke = [e for e in sumo_round_train if e.get('seconds', 0) > 300]
    prior_round_train = [e for e in ledger if e.get('kind') == 'train'
                         and str(e.get('label', '')).startswith('sumo-')
                         and str(e.get('start', '')) < '2026-12-20']
    by_label = {e.get('label'): e for e in sumo_round_train}
    r1 = by_label.get('r1-smoke', {})
    s1 = by_label.get('sumo-r1-smoke', {})
    check('R5-05 no consumed attempt / claim / selection artifacts', not present_bad, present_bad)
    check('R5-05 no formal sumo-ctrl/sumo-r1 run dirs', not formal_runs, formal_runs)
    check('R5-05 no formal sumo arm (sumo-ctrl/sumo-r1) in budget ledger', not formal_train, formal_train)
    check('R5-05 this-round sumo training is only the two disclosed smokes (<=300s)', not over_smoke, over_smoke)
    check('R5-05 exactly the two disclosed sumo smokes present', len(sumo_round_train) == 2, sumo_round_train)
    check('R5-05 launch lock not held', not os.path.exists(os.path.join(EXP, '.launch.lock')))
    # P1-R5-UNAUTHORIZED-SMOKE: formal deviation disposition for r1-smoke
    dev_path = os.path.join(EXP, 'contracts/r5_deviation_disposition_r1_smoke.json')
    dev = jload(dev_path) if os.path.exists(dev_path) else None
    check('R5-05 r1-smoke deviation disposition present', dev is not None)
    if dev:
        check('R5-05 deviation: acknowledges not covered by SMOKE-01',
              dev.get('acknowledgement', {}).get('acknowledged') is True
              and dev.get('acknowledgement', {}).get('not_covered_by_smoke_01') is True)
        check('R5-05 deviation: ledger record retained (not deleted)',
              dev.get('ledger_record_retained', {}).get('retained_not_deleted') is True)
        check('R5-05 deviation: DEV-only exposure, no SELECTION/FINAL consumption',
              dev.get('classification_as_dev_exposure_history', {}).get('pool') == 'DEV 100-131 (declared-exposed by design)'
              and dev.get('classification_as_dev_exposure_history', {}).get('selection_and_final_disjoint_from_conservative_exposure') is True
              and dev.get('confirmations', {}).get('no_selection_data_consumed') is True
              and dev.get('confirmations', {}).get('no_final_data_consumed') is True)
        check('R5-05 deviation: no checkpoint reused as formal CTRL/R1 start',
              dev.get('confirmations', {}).get('checkpoint_not_used_as_formal_start') is True
              and dev.get('confirmations', {}).get('no_formal_checkpoint_reuse') is True)
    r505 = dict(absent_paths_checked=absent, present_bad=present_bad,
                formal_run_dirs=formal_runs,
                this_round_train_entries_all=round_train,
                this_round_sumo_smokes_disclosed=sumo_round_train,
                this_round_nons_sumo_train_disclosed=nons_sumo_round_train,
                formal_sumo_training_entries=formal_train,
                prior_round_sumo_training_entries_disclosed=prior_round_train,
                launch_lock_held=os.path.exists(os.path.join(EXP, '.launch.lock')),
                launch_done_marker=os.path.exists(os.path.join(EXP, '.launch.lock.done')),
                preview_record=os.path.exists(os.path.join(EXP, 'run_record.preview.json')),
                deviation_disposition=dev,
                smoke_disclosure=dict(
                    r1_smoke=dict(
                        ledger=r1, config='configs/sumo/raw_host.py',
                        ts_eval='enabled=True seeds=100-131 every_s=60.0 (DEV pool, declared-exposed by design)',
                        run_dir='DELETED (home/runs has no r1-smoke); no export preserved',
                        export_preserved=False,
                        authorization='NOT covered by SMOKE-01 (which authorized only sumo-r1-smoke). '
                                      'Occurred 2026-12-20T06:53:36 local, before the 2026-12-19T23:26Z '
                                      'owner sign-off. Formal deviation disposition: '
                                      'contracts/r5_deviation_disposition_r1_smoke.json (R5-DEV-01).'),
                    sumo_r1_smoke=dict(
                        ledger=s1, config='configs/sumo/raw_host_smoke.py',
                        ts_eval='disabled (no DEV pool access); seeds 0-7 only',
                        run_dir='preserved (home/runs/sumo-r1-smoke)', export_preserved=True,
                        authorization='SMOKE-01 (DUCKBENCH-SUMO-HE-SMOKE-01): <=1 min, ONE launch, '
                                      'seeds 0-7, checkpoint never reused as a training start.'),
                ),
                note='This round (start >= 2026-12-20 local) has TWO sumo smokes, both disclosed: '
                     'r1-smoke (175.1 s, raw_host.py, TS enabled on DEV 100-131, run dir deleted, no '
                     'export, NOT covered by SMOKE-01) and sumo-r1-smoke (164.1 s, raw_host_smoke.py, '
                     'TS disabled, SMOKE-01 authorized, export preserved). p15-finish-cont (2722.9 s) is '
                     'the sprint ladder, not sumo. No formal sumo arm (sumo-ctrl/sumo-r1) exists. Earlier '
                     'sumo-* entries (2026-12-16: ba1/ba60/sp1/sp2/pu1/fc1/ba120) belong to the previous '
                     'round and are disclosed, not consumed here. .launch.lock.done is a mock-evidence '
                     'marker (R4 mock harness); run_record.preview.json is the isolated dry-run preview; '
                     'neither is a formal consumption.')
    emit('r5_initial_state.json', r505)

    # ---------- R5-06: real asset identity ----------
    froz = jload(os.path.join(EXP, 'contracts/opponents_frozen.json'))['opponents']
    cam = sd.canonical_opponent_identity(os.path.join(EXP, '..', 'sumo-2026-12-16/camper.json'))
    hard = sd.canonical_opponent_identity(os.path.join(CLI, 'baselines/sumo/house-hard.json'))
    check('R5-06 camper identity == frozen', cam == froz['camper']['sha256'], cam)
    check('R5-06 house:hard identity == frozen', hard == froz['hard']['sha256'], hard)
    check('R5-06 ba60 identity == frozen', canon == froz['h2h']['sha256'], canon)
    r506 = dict(camper=dict(source=froz['camper']['source'], sha256=cam, frozen=froz['camper']['sha256'], ok=cam == froz['camper']['sha256']),
                hard=dict(source=froz['hard']['source'], sha256=hard, frozen=froz['hard']['sha256'], ok=hard == froz['hard']['sha256']),
                ba60=dict(source=froz['h2h']['source'], kind=froz['h2h']['kind'], canonical_sha256=canon,
                          frozen=froz['h2h']['sha256'], members=members, frozen_members=froz['h2h']['members'],
                          ok=canon == froz['h2h']['sha256'] and all(members[k] == v for k, v in froz['h2h']['members'].items())))
    emit('r5_asset_identity.json', r506)

    # ---------- R5-07: owner authorization source ----------
    oas_path = os.path.join(EXP, 'contracts/owner_authorization_source.json')
    oas = jload(oas_path) if os.path.exists(oas_path) else None
    check('R5-07 owner authorization source record present', oas is not None)
    if oas:
        check('R5-07 owner record: auto-submit + candidate set + scope',
              oas.get('owner_auto_submit') is True
              and oas.get('approved_candidate_set') == ['CTRL', 'R1']
              and oas.get('authorization_scope') == 'CTRL_and_R1_60min_each_then_auto_submit_if_all_gates_green')
        check('R5-07 owner record: NOT a pre-fabricated R5 grant',
              oas.get('r5_execution_authorized') is False and oas.get('receipt') is None)
        check('R5-07 owner record: submit_auth default-vs-answer delta recorded',
              bool(oas.get('original_source', {}).get('default_vs_answer_delta')))
        check('R5-07 DESIGN.md sha matches record', oas.get('design_md_sha256') == sha(os.path.join(EXP, 'DESIGN.md')))
    # P0-R5-OWNER-PROVENANCE: independent verification from the frozen RAW
    # session records (not from the derived JSON above).
    prov_ver = subprocess.run([sys.executable, os.path.join(HERE, 'r5_owner_provenance_verify.py')],
                              capture_output=True, text=True)
    pv = None
    for line in prov_ver.stdout.splitlines():
        if line.startswith('RESULT_JSON: '):
            try:
                pv = json.loads(line[len('RESULT_JSON: '):])
            except Exception:
                pv = None
    check('R5-07 independent provenance verifier exit 0', prov_ver.returncode == 0, prov_ver.returncode)
    check('R5-07 raw records byte-freeze + linkage closure',
          pv is not None and bool(pv.get('raw_record_sha256_ok'))
          and all(pv.get('raw_record_sha256_ok', {}).values()))
    check('R5-07 independent: default submit_auth=gated -> answer auto',
          pv is not None
          and pv.get('form_defaults', {}).get('submit_auth') == 'gated'
          and pv.get('user_answer', {}).get('submit_auth') == 'auto'
          and pv.get('delta', {}).get('submit_auth_changed') is True)
    check('R5-07 independent: route=A and seed=1201 unchanged from defaults',
          pv is not None
          and pv.get('form_defaults', {}).get('route') == 'A'
          and pv.get('user_answer', {}).get('route') == 'A'
          and pv.get('form_defaults', {}).get('seed_s1') == 1201
          and pv.get('user_answer', {}).get('seed_s1') == 1201)
    check('R5-07 independent: ask->event->answer->confirmation chain + toolCallId',
          pv is not None
          and pv.get('linkage', {}).get('ask_tool_call_id') == 'call_19a43353077b44dea6bc975d'
          and pv.get('linkage', {}).get('answer_tool_call_id') == 'call_19a43353077b44dea6bc975d'
          and pv.get('linkage', {}).get('answer_parent') == pv.get('linkage', {}).get('event_record')
          and pv.get('linkage', {}).get('event_parent') == pv.get('linkage', {}).get('ask_record'))
    r507 = dict(owner_authorization_source=oas,
                design_md_sha256=sha(os.path.join(EXP, 'DESIGN.md')),
                session_transcript=SESSION,
                provenance_verification=pv)
    emit('r5_owner_authorization.json', r507)

    # ---------- R5-08: final execution contract ----------
    exec_path = os.path.join(EXP, 'contracts/r5_execution_contract.json')
    exc = jload(exec_path) if os.path.exists(exec_path) else None
    check('R5-08 execution contract present', exc is not None)
    if exc:
        check('R5-08 budgets 2x60min serial + 1328 rounds',
              exc.get('formal_training', {}).get('minutes_per_arm') == 60
              and exc.get('formal_training', {}).get('serial') is True
              and exc.get('evaluation', {}).get('total_rounds') == 1328)
        check('R5-08 failure termination + holdout + submission conditions frozen',
              exc.get('failure_termination') and exc.get('holdout_discipline') and exc.get('submission_conditions'))
    r508 = dict(execution_contract=exc)
    emit('r5_execution_contract.json', r508)

    # ---------- summary ----------
    summary = dict(
        generated_by='scripts/r5_freeze_verify.py (read-only by default; --write generates evidence)',
        write_mode=(OUT_DIR is not None),
        fails=FAILS,
        items={k: 'PASS' for k in ['R5-01', 'R5-02', 'R5-03', 'R5-04', 'R5-05', 'R5-06', 'R5-07', 'R5-08'] if k not in FAILS},
    )
    if OUT_DIR is not None:
        os.makedirs(OUT_DIR, exist_ok=True)
        with open(os.path.join(OUT_DIR, 'r5_freeze_checks.txt'), 'w') as f:
            f.write('R5 freeze verification summary\n')
            f.write('fails: %d %s\n' % (len(FAILS), FAILS))
            for k, v in summary['items'].items():
                f.write('%s %s\n' % (k, v))
    print('FAILS:', FAILS)
    return 2 if FAILS else 0


if __name__ == '__main__':
    sys.exit(main())
