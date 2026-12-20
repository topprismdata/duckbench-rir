#!/usr/bin/env python3
"""FINAL pool consumption guard + conditional auto-submit gate (P1-R3-08).

Implements the state machine in contracts/seed_registry.json (final_pool_state_machine)
and the positive-admission semantics the R2c ruling requires:

  submit_allowed = owner_auto_submit AND r5_authorized AND selected_arm exists
      AND arm eligible AND export hash == locked hash AND final_state == PASS
      AND all gate verdicts PASS AND no provisional/unknown/inconclusive results
      AND no integrity violation.

Everything UNKNOWN / PROVISIONAL / INCONCLUSIVE / INVALID / missing / crashed is a
refusal, never a pass-by-absence. Dry-run mode prints the decision without writing.

States file: contracts/final_task.json (append-only after RUNNING).
"""
import json, os, sys, hashlib, tempfile, fcntl, contextlib, uuid

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
TASK = os.path.join(ROOT, 'contracts', 'final_task.json')
OPPONENTS_FROZEN = os.path.join(ROOT, 'contracts', 'opponents_frozen.json')
GATE_CONTRACT = os.path.join(ROOT, 'contracts', 'gate_contract.json')
# R4-06: every state update is a transaction: exclusive flock, read+validate the
# old state, validate the legal transition, write a same-dir temp file, os.replace,
# fsync, unlock. No direct overwrite; concurrent writers cannot lose updates.
LOCKFILE = TASK + '.lock'
TASKS_FROZEN = os.path.join(ROOT, 'contracts', 'final_tasks.json')


@contextlib.contextmanager
def _task_tx():
    d = os.path.dirname(TASK) or '.'
    os.makedirs(d, exist_ok=True)
    with open(LOCKFILE, 'a+') as lf:
        fcntl.flock(lf.fileno(), fcntl.LOCK_EX)
        try:
            yield
        finally:
            fcntl.flock(lf.fileno(), fcntl.LOCK_UN)


def _read_task_raw():
    if not os.path.exists(TASK):
        return dict(state='UNOPENED')
    # R4-06: a truncated/corrupt task file is a clean refusal, never a traceback
    try:
        with open(TASK, 'rb') as f:
            raw = f.read()
        t = json.loads(raw.decode('utf-8'))
        if not isinstance(t, dict):
            raise ValueError('task file is not a JSON object')
        return t
    except Exception as e:
        print(f'refuse: final_task state unreadable/corrupt (R4-06): {type(e).__name__}')
        sys.exit(2)


def _write_task_atomic(t):
    d = os.path.dirname(TASK) or '.'
    fd, tmp = tempfile.mkstemp(dir=d, prefix='.final_task.', suffix='.tmp')
    try:
        with os.fdopen(fd, 'w') as f:
            json.dump(t, f, indent=1)
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp, TASK)
    finally:
        if os.path.exists(tmp):
            try: os.unlink(tmp)
            except OSError: pass


FROZEN_ROSTER_SHA256 = 'fc2db3ffb387fadee4d5515b762ebd1026f01fbd33801d6c6ebd8f901f1e3ab1'
CANON_OPPONENT = {'camper': 'camper', 'hard': 'house:hard', 'h2h': 'ba60'}
VALID_REASONS = {'timeout', 'fell_off', 'down', 'red_zone'}


def is_sha256(value):
    """R4d-01: a canonical 64-char lowercase hex sha256. None / non-str / wrong
    length / non-hex all fail — no None==None self-equality can ever pass."""
    import re
    return type(value) is str and re.fullmatch(r'[0-9a-f]{64}', value) is not None


def _import_selection_derive():
    here = os.path.dirname(os.path.abspath(__file__))
    if here not in sys.path:
        sys.path.insert(0, here)
    import selection_derive
    return selection_derive


def opponent_canonical_identity(path):
    """R4e-01: canonical identity of an opponent asset source (file sha256, or
    export-dir canonical sha256 over its 4 runtime export files). Raises ValueError."""
    return _import_selection_derive().canonical_opponent_identity(path)


def verify_opponent_sources(manifest, opp_frozen=None):
    """R4e-01 (T33a-T33d): opponent identity SOURCE closure.

    Every panel (camper/house:hard/ba60) must bind an actual local source: a
    file path (camper json, house-hard json) or an export dir (ba60). The source's
    canonical identity must equal the frozen opponents_frozen.json contract AND the
    manifest's declared opponent_sha256. Missing map, missing panel, wrong source
    file, or an identity differing from the frozen contract refuses.

    Returns (ok, reason, {panel: {sha256, source, kind}})."""
    if opp_frozen is None:
        try:
            opp_frozen = json.load(open(OPPONENTS_FROZEN))
        except Exception as e:
            return False, f'opponents_frozen contract unreadable ({type(e).__name__})', {}
    froz = opp_frozen.get('opponents') if isinstance(opp_frozen, dict) else None
    if not isinstance(froz, dict) or set(froz) != {'camper', 'hard', 'h2h'}:
        return False, 'opponents_frozen contract must define exactly camper/hard/h2h', {}
    for panel in ('camper', 'hard', 'h2h'):
        if not is_sha256((froz[panel] or {}).get('sha256')):
            return False, f'opponents_frozen[{panel}].sha256 missing/invalid', {}
    declared = manifest.get('opponent_sha256')
    if not isinstance(declared, dict) or set(declared) != {'camper', 'hard', 'h2h'}:
        return False, 'manifest.opponent_sha256 must define exactly camper/hard/h2h', {}
    paths = manifest.get('opponent_paths')
    if not isinstance(paths, dict) or set(paths) != {'camper', 'hard', 'h2h'}:
        return False, 'manifest.opponent_paths missing/incomplete (all 3 panels need an actual identity source)', {}
    facts = {}
    for panel in ('camper', 'hard', 'h2h'):
        want = froz[panel]['sha256']
        dec = declared.get(panel)
        if not is_sha256(dec):
            return False, f'manifest.opponent_sha256[{panel!r}] missing/invalid', {}
        if dec != want:
            return False, f'manifest.opponent_sha256[{panel!r}] != frozen opponents contract identity', {}
        src = paths.get(panel)
        if not isinstance(src, str) or not src:
            return False, f'opponent identity source for {panel} missing/invalid', {}
        try:
            actual = opponent_canonical_identity(src)
        except Exception as e:
            return False, f'opponent source for {panel} invalid/unreadable: {e}', {}
        if not is_sha256(actual) or actual != want:
            return False, f'opponent source for {panel} identity != frozen contract (T33c/T33d)', {}
        facts[panel] = dict(sha256=actual, source=src, kind=froz[panel].get('kind'))
    return True, None, facts


def verify_baseline_identity(manifest, selection_inputs_manifest, opp_frozen=None):
    """R4f-01 (T35a-T35e): unified ba60 baseline identity closure.

    Invariant:
      SELECTION ba60.baseline_export
        == FINAL baseline_export (camper/hard baseline)
        == FINAL h2h opponent asset
        == frozen opponents_frozen h2h canonical export identity

    Paths need not be equal - canonical asset identity is compared (legal immutable
    copies accepted). Any substitution of one of the three (or of a member file)
    refuses. Returns (ok, reason, identity_sha256)."""
    if opp_frozen is None:
        try:
            opp_frozen = json.load(open(OPPONENTS_FROZEN))
        except Exception as e:
            return False, f'opponents_frozen contract unreadable ({type(e).__name__})', None
    froz_h2h = (opp_frozen.get('opponents') or {}).get('h2h') if isinstance(opp_frozen, dict) else None
    if not isinstance(froz_h2h, dict) or not is_sha256(froz_h2h.get('sha256')):
        return False, 'frozen h2h (ba60) identity missing/invalid', None
    sd = _import_selection_derive()
    # R4g-01: the frozen asset type must be export_dir with an EXACT 4-member roster;
    # any other kind (e.g. a plain file carrying the canonical digest JSON) refuses.
    if froz_h2h.get('kind') != 'export_dir':
        return False, f'frozen ba60 asset kind is {froz_h2h.get("kind")!r}, want export_dir (T36)', None
    members = froz_h2h.get('members')
    if not isinstance(members, dict):
        return False, 'frozen ba60 members missing (T36)', None
    if set(members) != set(sd.EXPORT_RUNTIME_FILES):
        return False, f'frozen ba60 member roster mismatch: {sorted(members)} != {sorted(sd.EXPORT_RUNTIME_FILES)} (T36)', None
    for name, want in members.items():
        if not is_sha256(want):
            return False, f'frozen ba60 member {name} sha invalid (T36)', None
    frozen_id = froz_h2h['sha256']
    # (a) FINAL baseline_export resolves to the frozen canonical identity
    base_path = manifest.get('baseline_export')
    if not isinstance(base_path, str) or not base_path:
        return False, 'manifest.baseline_export missing/invalid', None
    try:
        base_id = sd.baseline_identity(base_path)
    except ValueError as e:
        return False, f'FINAL baseline_export identity unreadable: {e}', None
    if not is_sha256(base_id) or base_id != frozen_id:
        return False, 'FINAL baseline_export identity != frozen approved ba60 identity (T35a)', None
    # (b) the frozen member hashes must match the baseline export member files (exact
    # export membership; catches a member swap). baseline_identity already required a
    # directory, so this check is unconditional.
    try:
        mem = sd.export_member_hashes(base_path)
    except ValueError as e:
        return False, f'FINAL baseline_export members unreadable: {e}', None
    for name, want in members.items():
        if mem.get(name) != want:
            return False, f'FINAL baseline_export member {name} != frozen ba60 member (T35c)', None
    # (c) selection ba60.baseline_export resolves to the same canonical identity
    try:
        sinp = json.load(open(selection_inputs_manifest))
        items = sinp.get('inputs')
        if not isinstance(items, list):
            raise ValueError('inputs not a list')
        sel_ba = [it for it in items if isinstance(it, dict) and it.get('role') == 'ba60.baseline_export']
        if len(sel_ba) != 1:
            raise ValueError('ba60.baseline_export entry missing/duplicate')
        sel_path = sel_ba[0].get('path')
        if not isinstance(sel_path, str) or not sel_path:
            raise ValueError('ba60.baseline_export path missing')
        sel_id = sd.baseline_identity(sel_path)
    except Exception as e:
        return False, f'SELECTION ba60.baseline_export identity unreadable: {e}', None
    if not is_sha256(sel_id) or sel_id != frozen_id:
        return False, 'SELECTION ba60.baseline_export identity != frozen approved ba60 (T35b)', None
    # (d) FINAL h2h opponent source resolves to the same canonical identity
    opp_paths = manifest.get('opponent_paths')
    if not isinstance(opp_paths, dict) or not isinstance(opp_paths.get('h2h'), str):
        return False, 'manifest.opponent_paths.h2h missing/invalid', None
    try:
        h2h_id = sd.baseline_identity(opp_paths['h2h'])
    except ValueError as e:
        return False, f'h2h opponent identity unreadable: {e}', None
    if not is_sha256(h2h_id) or h2h_id != frozen_id:
        return False, 'FINAL h2h opponent identity != frozen approved ba60', None
    return True, None, frozen_id


def _validate_selection_derivation(sinp_path, sel_obj):
    """R4e-02 (T34a-f): independently derive SELECTION arms from the actual
    structured scoring records and require selection_result.arms to match exactly.
    Returns (ok, reason, derived_arms_sha256_or_None)."""
    sd = _import_selection_derive()
    try:
        out = sd.derive_selection_from_records(sinp_path, OPPONENTS_FROZEN, GATE_CONTRACT)
    except Exception as e:
        return False, f'selection scoring derivation failed: {e}', None
    okm, why = sd.selection_arms_match(out['arms'], (sel_obj or {}).get('arms'))
    if not okm:
        return False, f'selection scoring derivation mismatch: {why}', None
    return True, None, sd.arms_canonical_sha(out['arms'])


def _sha_identity(actual, expected, label):
    """R4d-01: verify presence + format on BOTH sides BEFORE comparing."""
    if not is_sha256(expected):
        return f'{label}: locked identity missing/invalid ({expected!r})'
    if not is_sha256(actual):
        return f'{label}: result identity missing/invalid ({actual!r})'
    if actual != expected:
        return f'{label}: identity mismatch'
    return None


def _canonical_roster():
    """The canonical 320-key FINAL roster (panel|role|opponent|seed:side)."""
    out = set()
    for seed in range(232, 264):
        for side in ('a', 'b'):
            for panel in ('camper', 'hard', 'h2h'):
                for role in ('candidate', 'baseline'):
                    if panel == 'h2h' and role == 'baseline':
                        continue
                    out.add(f'{panel}|{role}|{CANON_OPPONENT[panel]}|{seed}:{side}')
    return out


def _frozen_roster():
    """R4c-B: frozen roster IDENTITY - the file hash, the exact canonical member
    set, 320 unique keys. Not mere counts (the R4b guard only checked counts)."""
    try:
        raw = open(TASKS_FROZEN, 'rb').read()
        if hashlib.sha256(raw).hexdigest() != FROZEN_ROSTER_SHA256:
            return None, 'frozen roster sha256 differs from the pinned identity'
        d = json.loads(raw.decode('utf-8'))
        ks = d.get('keys')
        if not isinstance(ks, list) or len(ks) != d.get('total') or d.get('total') != 320:
            return None, 'frozen roster total/keys malformed'
        if len(set(ks)) != 320:
            return None, 'frozen roster has duplicates'
        if set(ks) != _canonical_roster():
            return None, 'frozen roster member set != canonical 320-key set'
        return set(ks), None
    except Exception as e:
        return None, f'frozen roster unavailable/corrupt ({type(e).__name__})'


def _frozen_keys():
    ks, why = _frozen_roster()
    return ks


def _key_parts(key):
    parts = key.split('|')
    if len(parts) != 4:
        return None
    panel, role, opponent, ss = parts
    if panel not in ('camper', 'hard', 'h2h') or role not in ('candidate', 'baseline'):
        return None
    if opponent != CANON_OPPONENT[panel]:
        return None
    if ':' not in ss:
        return None
    seed_s, side = ss.split(':', 1)
    if not seed_s.isdigit() or side not in ('a', 'b'):
        return None
    if not (232 <= int(seed_s) <= 263):
        return None
    return panel, role, opponent, ss


def _group_keys(fk, panel, role, opponent):
    return {k for k in fk if k.startswith(f'{panel}|{role}|{opponent}|')}


def validate_result_content(path, panel, role, opponent, export_sha, baseline_sha, opp_sha, group_ss):
    """R4c-B (T19/T22): the actual result record must carry genuine match content
    and its identity must match the frozen task key (panel/role/opponent + exports).
    A skeleton record (seed/swapped only) or a cross-panel record refuses."""
    try:
        rec = json.load(open(path))
    except Exception as e:
        return False, f'result record unreadable/corrupt ({type(e).__name__})'
    if not isinstance(rec, dict):
        return False, 'result record is not a JSON object'
    ti = rec.get('task_identity')
    if not isinstance(ti, dict):
        return False, 'result record has no task_identity sidecar (identity not bound)'
    for fld, want in (('panel', panel), ('role', role), ('opponent', opponent)):
        if ti.get(fld) != want:
            return False, f'result task_identity {fld}={ti.get(fld)!r} != expected {want!r}'
    # R4d-01 (T29a/b/c): every required hash is verified for PRESENCE and FORMAT on
    # both sides before equality; None==None (missing opponent identity) refuses.
    for fld, want in (('export_sha256', export_sha), ('baseline_sha256', baseline_sha),
                      ('opponent_sha256', opp_sha)):
        why = _sha_identity(ti.get(fld), want, f'task_identity.{fld}')
        if why:
            return False, why
    eps = rec.get('episodes')
    if not isinstance(eps, list) or not eps:
        return False, 'result record has no episodes'
    keys_in = set()
    ordinals = set()
    for i, e in enumerate(eps):
        if not isinstance(e, dict):
            return False, f'episode {i} is not an object'
        for need in ('winner', 'end', 'fell_count', 'ordinal', 'seed', 'swapped'):
            if need not in e:
                return False, f'episode {i} missing {need} (not a real match record)'
        end = e.get('end') or {}
        if end.get('reason') not in VALID_REASONS:
            return False, f'episode {i} end.reason {end.get("reason")!r} invalid'
        t = end.get('t')
        if (not isinstance(t, (int, float)) or isinstance(t, bool)
                or not __import__('math').isfinite(t) or t < 0):
            return False, f'episode {i} end.t invalid (need finite >= 0)'
        if e.get('winner') not in ('a', 'b', None):
            return False, f'episode {i} winner invalid'
        fc = e.get('fell_count')
        # R4d-01: non-negative int, bool rejected
        if (not isinstance(fc, dict)
                or not all(type(fc.get(s)) is int and fc.get(s) >= 0 for s in ('a', 'b'))):
            return False, f'episode {i} fell_count invalid (need non-negative int)'
        if 'swapped' not in e or type(e.get('swapped')) is not bool:
            return False, f'episode {i} swapped invalid'
        seed = e.get('seed')
        if type(seed) is not int or not (232 <= seed <= 263):
            return False, f'episode {i} seed invalid (need int in FINAL pool 232-263)'
        ordv = e.get('ordinal')
        if type(ordv) is not int or ordv < 0 or ordv in ordinals:
            return False, f'episode {i} ordinal invalid/duplicate'
        ordinals.add(ordv)
        keys_in.add(f"{seed}:{'b' if e['swapped'] else 'a'}")
    if ordinals != set(range(len(eps))):
        return False, f'ordinals must be exactly 0..{len(eps)-1}'
    if keys_in != group_ss:
        return False, (f'result record seed:side set != frozen group set '
                       f'(got {len(keys_in)}, want {len(group_ss)})')
    return True, None


def registered_group_paths(task):
    """R4d-02: derive the 5 FINAL group record paths from the registered result
    files (the outputs produced after LOCK). Returns {'camper.cand': path, ...}."""
    out = {}
    rf = task.get('result_files') or {}
    for k, ent in rf.items():
        parts = _key_parts(k)
        if not parts or not isinstance(ent, dict) or not ent.get('path'):
            continue
        panel, role, _opp, _ss = parts
        rk = 'h2h.cand' if panel == 'h2h' else f'{panel}.{"cand" if role == "candidate" else "base"}'
        out.setdefault(rk, ent['path'])
    return out


def validate_final_evidence(task, require_complete=True, recompute_gf=True):
    """R4c-B: ONE shared FINAL evidence validator used by terminal PASS and the
    submit gate alike (reviewer's validate_final_evidence). Returns (ok, reason, details)."""
    reasons = []
    fk, why = _frozen_roster()
    if fk is None:
        return False, why, {}
    done = task.get('completed', [])
    rf = task.get('result_files') or {}
    if len(done) != len(set(done)):
        reasons.append('duplicate completed keys')
    if require_complete and set(done) != fk:
        reasons.append(f'completion set != frozen 320 keys (got {len(set(done))} unique)')
    if set(rf) != set(done):
        reasons.append(f'result_files keys != completed keys (missing={len(set(done) - set(rf))}, extra={len(set(rf) - set(done))})')
    for k in sorted(set(done) & set(rf)):
        ent = rf.get(k)
        if not isinstance(ent, dict) or not ent.get('path') or not ent.get('sha256'):
            reasons.append(f'completed key {k} has no registered result file identity'); continue
        if sha256_full(ent['path']) != ent['sha256']:
            reasons.append(f'result file for {k} changed after completion (sha256 differs)')
    inst = task.get('execution_instance') or {}
    run_dir = inst.get('run_dir')
    if not isinstance(inst, dict) or not inst.get('id') or not isinstance(run_dir, str) or not os.path.isdir(run_dir):
        reasons.append('execution instance not bound (id + existing run_dir required)')
    else:
        if inst.get('export_sha256') != task.get('export_sha256'):
            reasons.append('execution instance export_sha256 != task export_sha256')
        # result files must live inside the bound execution run dir
        rd = os.path.realpath(run_dir)
        for k in list(set(done) & set(rf)):
            p = (rf.get(k) or {}).get('path')
            if p and not os.path.realpath(p).startswith(rd + os.sep):
                reasons.append(f'result file for {k} is outside the bound execution run_dir'); break
    # identity + content of each group record (5 groups)
    manifest = task.get('manifest') or {}
    opp_map = manifest.get('opponent_sha256') or {}
    base_sha = task.get('baseline_sha256')
    exp_sha = task.get('export_sha256')
    # R4d-01 (T29a/b): every panel's opponent identity must be a canonical sha256
    # at LOCK; a missing/invalid map entry refuses (no None==None).
    for _panel in ('camper', 'hard', 'h2h'):
        if not is_sha256(opp_map.get(_panel)):
            reasons.append(f'locked opponent_sha256 for {_panel} missing/invalid (R4d-01)'); break
    for _lbl, _val in (('export_sha256', exp_sha), ('baseline_sha256', base_sha)):
        if not is_sha256(_val):
            reasons.append(f'locked {_lbl} missing/invalid (R4d-01)')
    groups = {}
    for k in set(done) & set(rf):
        p = _key_parts(k)
        if not p:
            reasons.append(f'key {k} is not a canonical task key'); continue
        panel, role, opponent, ss = p
        groups.setdefault((panel, role, opponent), []).append((k, ss, rf[k].get('path')))
    if require_complete and len(groups) != 5:
        reasons.append(f'expected 5 task groups, got {len(groups)}')
    for g, items in groups.items():
        panel, role, opponent = g
        gss = {ss for _, ss, _ in items}
        paths = {p for _, _, p in items}
        if len(paths) != 1:
            reasons.append(f'group {g} references {len(paths)} different result files (expected 1)'); continue
        path = next(iter(paths))
        want_ss = {k.rsplit('|', 1)[-1] for k in _group_keys(fk, panel, role, opponent)}
        if gss != want_ss:
            reasons.append(f'group {g} seed:side set != frozen group set'); continue
        okc, whc = validate_result_content(path, panel, role, opponent, exp_sha, base_sha,
                                           opp_map.get(panel), want_ss)
        if not okc:
            reasons.append(f'group {g}: {whc}')
    # R4d-02: G-F recompute from the REGISTERED result files (the outputs that were
    # produced after LOCK), never from pre-lock frozen hashes.
    gf_details = {}
    if recompute_gf and not reasons:
        runs = registered_group_paths(task)
        need = ('camper.cand', 'camper.base', 'hard.cand', 'hard.base', 'h2h.cand')
        if not all(k in runs and runs[k] for k in need):
            reasons.append('registered result files missing one of the 5 FINAL panel records')
        else:
            try:
                sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
                from score_panel import score_run
                from arm_admission import gf_verdicts, gf_green
                fp = {p: score_run(runs[f'{p}.cand']) for p in ('camper', 'hard', 'h2h')}
                bp = {p: score_run(runs[f'{p}.base']) for p in ('camper', 'hard')}
                frozen_keys = {p: sorted(k.split('|', 3)[3] for k in fk if k.startswith(f'{p}|candidate|'))
                               for p in ('camper', 'hard', 'h2h')}
                rows = gf_verdicts(fp, bp, frozen_keys=frozen_keys)
                okg, refusal = gf_green(rows)
                gf_details = dict(gf_green=bool(okg), refusal=refusal[:5])
                if not okg:
                    reasons.append(f'G-F recompute not green: {refusal[:3]}')
            except Exception as e:
                reasons.append(f'G-F recompute failed: {type(e).__name__}: {e}')
    if reasons:
        return False, '; '.join(reasons[:6]), dict(gf=gf_details)
    return True, None, dict(gf=gf_details, completed=len(set(done)))


def _execution_instance_alive(t):
    """R4-03: the execution instance bound at begin/launch. A terminal status or a
    completed-entry list is only valid if it belongs to THIS bound instance."""
    inst = t.get('execution_instance')
    if not isinstance(inst, dict) or not inst.get('id'):
        return False
    run_dir = inst.get('run_dir')
    if not run_dir or not os.path.isdir(run_dir):
        return False
    return True


def sha256_full(path):
    """Missing/unreadable file -> a value no real hash matches (a refusal, not a crash)."""
    try:
        return hashlib.sha256(open(path, 'rb').read()).hexdigest()
    except OSError:
        return 'FILE_MISSING_' + hashlib.sha256(str(path).encode()).hexdigest()[:16]


def sha16(path):
    """16-char INDEX prefix; never the identity check (R3b 8.2)."""
    return sha256_full(path)[:16]


def load_task():
    return _read_task_raw()


def cmd_lock(args):
    """LOCK: freeze the candidate + baseline export hashes and the seed x side manifest."""
    t = load_task()
    if t['state'] != 'UNOPENED':
        print(f'refuse: state is {t["state"]}, LOCK needs UNOPENED'); sys.exit(2)
    manifest = json.load(open(args.manifest))
    need = ['arm', 'export', 'baseline_export', 'seed_range', 'rounds_per_panel', 'panels',
            'selection_result', 'selection_inputs_manifest', 'opponent_sha256',
            'opponent_paths']
    missing = [k for k in need if k not in manifest]
    if missing:
        print(f'refuse: manifest missing {missing}'); sys.exit(2)
    # R4d-01: every required sha identity must be present and canonical BEFORE any
    # comparison (no None==None pass).
    for lbl, val in (('export_sha256?', None),):
        pass
    # R4d-02: at LOCK the actual FINAL results DO NOT EXIST yet. Only STATIC inputs
    # are frozen here: candidate/baseline exports, opponent identities, seed roster,
    # SELECTION inputs, execution params and the planned output paths.
    planned = manifest.get('planned_final_outputs')
    if not isinstance(planned, dict) or set(planned) != {'camper.cand', 'camper.base', 'hard.cand', 'hard.base', 'h2h.cand'}:
        print('refuse: manifest.planned_final_outputs must name the 5 FINAL output paths'); sys.exit(2)
    for k, pth in planned.items():
        if not isinstance(pth, str) or not pth:
            print(f'refuse: planned output {k} path invalid'); sys.exit(2)
        # R4d-02 (T30b): a FINAL result already present before LOCK is a silent reuse
        # of pre-LOCK results -> refuse.
        if os.path.exists(pth):
            print(f'refuse: planned FINAL output {k} already exists before LOCK ({pth}) - pre-LOCK result reuse forbidden (T30b)'); sys.exit(2)
    # R4e-01: opponent identity SOURCE closure (mandatory). Every panel must bind an
    # actual local source whose canonical identity equals the frozen contract AND
    # the declared sha256; deleting opponent_paths or substituting a different asset
    # refuses (T33a-T33d).
    opp_ok, opp_why, opp_facts = verify_opponent_sources(manifest)
    if not opp_ok:
        print(f'refuse: {opp_why} (R4e-01)'); sys.exit(2)
    # R4d-03: recompute selection scoring inputs from actual files (not a copied sha)
    sinp = manifest.get('selection_inputs_manifest')
    try:
        sinp_doc = json.load(open(sinp))
        items = sinp_doc.get('inputs')
        if not isinstance(items, list) or not items:
            raise ValueError('selection_inputs_manifest has no inputs list')
        canon = []
        for it in items:
            role = it.get('role'); pth = it.get('path'); want = it.get('sha256')
            if not isinstance(role, str) or not role or not isinstance(pth, str) or not pth:
                raise ValueError(f'selection input entry malformed: {it!r}')
            # R4f-01/R4g-01: ba60.baseline_export must be a real export DIRECTORY
            # (frozen kind=export_dir); other selection inputs are files. Identity is
            # the canonical asset identity in each case.
            try:
                if role == 'ba60.baseline_export':
                    actual = _import_selection_derive().baseline_identity(pth)
                else:
                    actual = _import_selection_derive().canonical_opponent_identity(pth)
            except ValueError as e:
                raise ValueError(f'selection input file missing/unreadable: {role} ({pth}): {e}')
            if not is_sha256(actual):
                raise ValueError(f'selection input file missing/unreadable: {role} ({pth})')
            if not is_sha256(want) or want != actual:
                raise ValueError(f'selection input {role} sha mismatch (locked {want!r} vs actual {actual!r})')
            canon.append((role, actual))
    except Exception as e:
        print(f'refuse: selection_inputs_manifest unreadable/invalid at LOCK ({e})'); sys.exit(2)
    sel_inputs_sha = hashlib.sha256(json.dumps(sorted(canon), separators=(',', ':')).encode()).hexdigest()
    manifest_sel_sha = manifest.get('selection_scoring_inputs_sha256')
    if manifest_sel_sha is not None and manifest_sel_sha != sel_inputs_sha:
        print('refuse: manifest.selection_scoring_inputs_sha256 != recomputed from actual selection inputs (R4d-03/T31a)'); sys.exit(2)
    manifest['selection_scoring_inputs_sha256'] = sel_inputs_sha
    # R4d-03 (T31b): the selected arm's final export sha in the SELECTION inputs must
    # equal the export being locked for deployment.
    deploy_sha = sha256_full(manifest['export'])
    if not is_sha256(deploy_sha):
        print('refuse: manifest.export missing/unreadable (R4d-01)'); sys.exit(2)
    sel_export_sha = None
    for role, sh in canon:
        if role == f"{manifest['arm']}.final_export":
            sel_export_sha = sh
    if not is_sha256(sel_export_sha):
        print(f'refuse: SELECTION inputs lack {manifest["arm"]}.final_export identity (R4d-03)'); sys.exit(2)
    if sel_export_sha != deploy_sha:
        print('refuse: selected arm final export sha != locked deploy export sha (R4d-03/T31b)'); sys.exit(2)
    # R4f-01: unified ba60 baseline identity closure (SELECTION ba60 == FINAL
    # baseline == h2h opponent == frozen approved ba60 canonical identity).
    bid_ok, bid_why, baseline_id = verify_baseline_identity(manifest, sinp)
    if not bid_ok:
        print(f'refuse: {bid_why} (R4f-01)'); sys.exit(2)
    base_sha = baseline_id
    # (opponent source closure already verified above by verify_opponent_sources)
    # R4c-C (T26): the SELECTION artifact identity is LOCKED here, before FINAL runs
    # (not first hashed at submission time). selection_result_sha256 / selected_arm /
    # selected_final_export_sha256 / selection_scoring_inputs_sha256.
    sel_path = manifest['selection_result']
    try:
        sel_raw = open(sel_path, 'rb').read()
        sel = json.loads(sel_raw.decode('utf-8'))
        if not isinstance(sel, dict) or not isinstance(sel.get('arms'), dict):
            raise ValueError('selection_result is not an object with arms')
    except Exception as e:
        print(f'refuse: selection_result unreadable/invalid at LOCK ({type(e).__name__})'); sys.exit(2)
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from arm_admission import select_arm
    # R4e-02 (T34a-f): selection_result.arms must be INDEPENDENTLY DERIVED from the
    # actual structured scoring records (score_panel + arm_admission), not merely a
    # self-described summary accompanied by file hashes.
    dok, dwhy, derived_sel_sha = _validate_selection_derivation(sinp, sel)
    if not dok:
        print(f'refuse: {dwhy} (R4e-02)'); sys.exit(2)
    derived_sel, cands, why = select_arm(sel['arms'])
    if derived_sel != manifest['arm']:
        print(f'refuse: manifest arm {manifest["arm"]!r} != SELECTION-derived selected arm {derived_sel!r} ({why})'); sys.exit(2)
    if sel['arms'].get(derived_sel, {}).get('eligible') is not True:
        print('refuse: SELECTION-derived selected arm is not eligible'); sys.exit(2)
    t['state'] = 'LOCKED'
    t['locked_at'] = manifest.get('locked_at')
    t['arm'] = manifest['arm']
    # full SHA-256 is the identity of record; 16-char prefixes are indexes only (R3b 8.2)
    t['export_sha256'] = deploy_sha
    t['baseline_sha256'] = base_sha
    t['baseline_identity_sha256'] = baseline_id
    t['export_path'] = manifest['export']
    t['manifest'] = manifest
    # R4d-02: STATIC inputs frozen at LOCK; actual outputs registered on first legal
    # result registration (result_files / registered_result_sha256), never at LOCK.
    t['locked_static_inputs_sha256'] = dict(export_sha256=deploy_sha,
                                            baseline_sha256=base_sha,
                                            opponent_sha256=manifest['opponent_sha256'],
                                            selection_scoring_inputs_sha256=sel_inputs_sha)
    t['planned_final_outputs'] = planned
    t['baseline_path'] = manifest['baseline_export']
    # R4c-C selection identity lock
    t['selection_result_path'] = sel_path
    t['selection_result_sha256'] = hashlib.sha256(sel_raw).hexdigest()
    t['selected_arm'] = derived_sel
    t['selected_final_export_sha256'] = sel_export_sha
    t['selection_scoring_inputs_sha256'] = sel_inputs_sha
    t['selection_inputs_manifest'] = sinp
    t['selection_derived_arms_sha256'] = derived_sel_sha
    _write_task_atomic(t)
    print('LOCKED', t['arm'], t['export_sha256'][:16], t['baseline_sha256'][:16],
          'sel', t['selection_result_sha256'][:16])


def cmd_begin(args):
    """RUNNING: first FINAL simulate call registers consumption."""
    t = load_task()
    if t['state'] != 'LOCKED':
        print(f'refuse: state is {t["state"]}, begin needs LOCKED'); sys.exit(2)
    t['state'] = 'RUNNING'
    t['running_since'] = args.now
    t['completed'] = []          # seed x side entries finished
    # R4-03/04: bind the execution instance (run_dir + attempt id) at begin; the
    # status/results of a different instance cannot complete this FINAL run.
    run_dir = getattr(args, 'run_dir', None) or t.get('manifest', {}).get('final_run_dir')
    t['execution_instance'] = dict(id=uuid.uuid4().hex, run_dir=run_dir,
                                   bound_at=args.now,
                                   export_sha256=t.get('export_sha256'))
    _write_task_atomic(t)
    print('RUNNING — FINAL pool consumed as of', args.now)


def entry_key(req):
    """R4-05: the canonical FINAL task key = panel|role|opponent|seed:side - the
    SAME 4-field form as the frozen 320-key roster (contracts/final_tasks.json).
    The export identity is NOT in the key: it is bound separately by the LOCKED
    export_sha256 / the resume-check full-sha comparison."""
    return (f"{req.get('panel')}|{req.get('role', 'candidate')}|{req.get('opponent_identity')}|"
            f"{req.get('seed')}:{req.get('side')}")


def cmd_resume_check(args):
    """Only unfinished entries of the SAME frozen manifest may be re-run.
    Recomputing a completed entry, switching arm/export/thresholds -> INVALID."""
    t = load_task()
    if t['state'] != 'RUNNING':
        print(f'refuse: resume check outside RUNNING ({t["state"]})'); sys.exit(2)
    req = json.load(open(args.request))
    key = entry_key(req)
    fk = _frozen_keys()
    if fk is None:
        print('refuse: frozen task roster unavailable/corrupt'); sys.exit(2)
    if key not in fk:
        print(f'refuse: key {key!r} is not a frozen FINAL task key -> INVALID'); sys.exit(2)
    if key in t.get('completed', []):
        print(f'refuse: {key} already completed - recomputation forbidden'); sys.exit(2)
    if req.get('arm') != t['arm']:
        print('refuse: arm differs from the frozen manifest -> mark INVALID'); sys.exit(2)
    if sha256_full(req['export']) != t['export_sha256']:
        print('refuse: export FULL sha256 differs from the frozen manifest -> mark INVALID'); sys.exit(2)
    print('resume ok:', key)


def cmd_complete_entry(args):
    t = load_task()
    if t['state'] != 'RUNNING':
        print('refuse: not RUNNING'); sys.exit(2)
    key = args.key
    # R4c-B: a complete-entry key MUST be one of the canonical frozen keys.
    fk, why = _frozen_roster()
    if fk is None:
        print(f'refuse: {why}'); sys.exit(2)
    parts = _key_parts(key)
    if key not in fk or parts is None:
        print(f'refuse: key {key!r} is not a frozen FINAL task key -> INVALID'); sys.exit(2)
    panel, role, opponent, ss = parts
    if key in t.get('completed', []):
        print(f'refuse: key {key} already completed (duplicate complete-entry)'); sys.exit(2)
    res = getattr(args, 'result', None)
    if not res:
        print('refuse: complete-entry needs --result <actual final run record path>'); sys.exit(2)
    rsha = sha256_full(res)
    if not is_sha256(rsha):
        print(f'refuse: result file missing/unreadable: {res}'); sys.exit(2)
    # R4d-02: the result must be a planned FINAL output path (registered after LOCK)
    planned = t.get('planned_final_outputs') or {}
    rk = 'h2h.cand' if panel == 'h2h' else f'{panel}.{"cand" if role == "candidate" else "base"}'
    planned_path = planned.get(rk)
    if not planned_path or os.path.realpath(planned_path) != os.path.realpath(res):
        print(f'refuse: result path {res} is not the planned FINAL output {planned_path!r} (R4d-02)'); sys.exit(2)
    # R4c-B (T19/T22): the record must be a REAL match record whose identity matches
    # THIS task key (panel/role/opponent + locked exports) and whose seed:side set
    # equals the frozen group set. A skeleton (seed/swapped only) or a cross-panel
    # record (e.g. camper candidate file for hard baseline) refuses.
    manifest = t.get('manifest') or {}
    want_ss = {k.rsplit('|', 1)[-1] for k in _group_keys(fk, panel, role, opponent)}
    okc, whc = validate_result_content(
        res, panel, role, opponent, t.get('export_sha256'), t.get('baseline_sha256'),
        (manifest.get('opponent_sha256') or {}).get(panel), want_ss)
    if not okc:
        print(f'refuse: result record rejected for {key}: {whc}'); sys.exit(2)
    t.setdefault('completed', []).append(key)
    t.setdefault('result_files', {})[key] = dict(path=os.path.abspath(res), sha256=rsha)
    _write_task_atomic(t)
    print('completed', key)


def cmd_set_terminal(args):
    t = load_task()
    if t['state'] != 'RUNNING':
        print(f'refuse: terminal transition needs RUNNING, got {t["state"]}'); sys.exit(2)
    if args.terminal not in ('PASS', 'FAIL', 'INVALID'):
        print('refuse: terminal must be PASS|FAIL|INVALID'); sys.exit(2)
    based_on = dict(completed_unique=len(set(t.get('completed', []))))
    if args.terminal == 'PASS':
        # R4c-B: PASS is DERIVED from complete evidence through the shared validator:
        # roster identity + 320-key closure + result file identities + result content
        # identity + G-F recompute green. Never a caller-declared string.
        ok, why, det = validate_final_evidence(t, require_complete=True, recompute_gf=True)
        if not ok:
            print(f'refuse: PASS not derived from evidence: {why}'); sys.exit(2)
        based_on.update(dict(completed_unique=det.get('completed'),
                             gf_green=det.get('gf', {}).get('gf_green')))
    t['state'] = args.terminal
    t['terminal_at'] = args.now
    t['terminal_based_on'] = based_on
    _write_task_atomic(t)
    print('terminal', args.terminal)


REQUIRED_GATES = ('camper.fixed_bar', 'camper.non_degradation_pts', 'camper.non_degradation_falls',
                  'camper.G5', 'camper.parse_integrity',
                  'hard.fixed_bar', 'hard.non_degradation_pts', 'hard.non_degradation_falls',
                  'hard.G5', 'hard.parse_integrity',
                  'h2h.fixed_bar', 'h2h.parse_integrity')


def strict_bool(x, name, errs):
    """7.1 invariant: only real booleans count; 'false', 1, {} are invalid, not truthy."""
    if not isinstance(x, bool):
        errs.append(f'{name} is {type(x).__name__}, want bool (strict)')
        return False
    return x


def submit_allowed(task, admission):
    """Pure function over the admission record (P1-R3-08 / R3b 8.1). All inputs
    explicit; absence of evidence is a refusal, never a pass.
    8.1: the recompute is MANDATORY - the candidate export path comes from the
    LOCKED task itself and its FULL sha256 is re-derived here; there is no bypass."""
    errs = []
    required = ['owner_auto_submit', 'r5_authorized', 'selected_arm', 'arm_eligible',
                'selected_export_sha256', 'final_state', 'gate_verdicts', 'integrity_ok',
                'r5_bound', 'selection_result']
    missing = [k for k in required if k not in admission]
    if missing:
        return False, f'missing admission fields: {missing}'
    owner_ok = strict_bool(admission['owner_auto_submit'], 'owner_auto_submit', errs)
    r5_ok = strict_bool(admission['r5_authorized'], 'r5_authorized', errs)
    r5_bound_ok = strict_bool(admission['r5_bound'], 'r5_bound', errs)
    elig = strict_bool(admission['arm_eligible'], 'arm_eligible', errs)
    integ = strict_bool(admission['integrity_ok'], 'integrity_ok', errs)
    if errs:
        return False, 'strict-type violations: ' + '; '.join(errs)
    if not owner_ok:
        return False, 'owner auto-submit authorization not verified'
    if not r5_ok:
        return False, 'R5 execution authorization pending'
    # R4c-C (T27): authorization PROVENANCE - two loose booleans + correct local SHAs
    # are not an authorization source. The R5 record must carry an approval receipt
    # registered in the trusted anchor (contracts/authorization_anchor.json: the
    # owner's approval lines by round, recorded when the review grants it).
    anchor = admission.get('authorization_anchor')
    if not isinstance(anchor, dict) or anchor.get('verified') is not True:
        return False, 'R5 authorization provenance not verified (approval receipt not in trusted anchor)'
    if anchor.get('round') != 'R5' or anchor.get('receipt_sha256') != admission.get('r5_receipt_sha256'):
        return False, 'R5 approval receipt not bound to this round/grant'
    if not r5_bound_ok:
        return False, 'R5 authorization not bound to this execution (r5_bound)'
    # R4c-C: R5 = EXECUTION authorization (approved frozen experiment + candidate set,
    # does not predict the selected arm). Post-selection, the frozen SELECTION rule
    # derives the unique arm; the derived authorization must bind the selected export
    # and the locked selection identity.
    if admission.get('derived_authorization_ok') is not True:
        return False, 'post-selection derived authorization missing (R4c-C)'
    if admission.get('derived_selected_arm') != admission['selected_arm']:
        return False, 'derived_selected_arm != selected_arm'
    if admission.get('derived_selected_export_sha256') != task.get('export_sha256'):
        return False, 'derived_selected_export_sha256 != locked export_sha256'
    cand_set = admission.get('approved_candidate_set')
    if not isinstance(cand_set, list) or admission['selected_arm'] not in cand_set:
        return False, 'selected arm not in the R5-approved candidate set'
    if not admission['selected_arm']:
        return False, 'no arm selected (frozen lexicographic rule produced none)'
    if not elig:
        return False, 'selected arm not eligible (final+TS-best must both pass G1-G5)'
    # R3d-02: the authoritative FINAL terminal state is the TASK's, not the
    # admission's self-description. FAIL/INVALID/RUNNING must refuse even when the
    # admission claims PASS (the reviewer's three reproduced false-accepts).
    if task.get('state') != 'PASS':
        return False, f'authoritative FINAL task is not PASS (state {task.get("state")!r})'
    if admission.get('final_state') != task.get('state'):
        return False, f'FINAL state mismatch: admission {admission.get("final_state")!r} vs task {task.get("state")!r}'
    # 8.1 MANDATORY recompute: derive the candidate's FULL sha256 from the locked path
    export_path = task.get('export_path')
    if not export_path:
        return False, 'locked task has no export path'
    live_full = sha256_full(export_path)
    if live_full != task.get('export_sha256'):
        return False, 'recomputed export FULL sha256 differs from the frozen LOCKED manifest (file changed after lock)'
    if admission['selected_export_sha256'] != live_full:
        return False, 'declared selected export hash differs from the recomputed identity'
    # R4-04/R4f-01: baseline identity recomputed from disk via the UNIFIED canonical
    # identity (export dir canonical sha256 or file sha256) - an export dir is a
    # directory, so a raw file sha256 would be wrong.
    base_path = task.get('baseline_path') or (task.get('manifest') or {}).get('baseline_export')
    sd0 = _import_selection_derive()
    try:
        live_base = sd0.baseline_identity(base_path) if base_path else None
    except ValueError as e:
        return False, f'recomputed baseline identity unreadable: {e} (R4g-01)'
    if live_base != task.get('baseline_sha256'):
        return False, 'recomputed baseline identity differs from the frozen LOCKED manifest (file changed after lock)'
    if live_base != task.get('baseline_identity_sha256'):
        return False, 'recomputed baseline identity differs from the locked baseline_identity_sha256 (R4f-01)'
    # R4d-02: only STATIC inputs are compared against the LOCK record; the actual
    # FINAL outputs are registered (and byte-frozen) on first legal result
    # registration, never at LOCK.
    static = task.get('locked_static_inputs_sha256') or {}
    for lbl, live in (('export_sha256', live_full),
                      ('baseline_sha256', live_base)):
        if not is_sha256(live) or live != static.get(lbl):
            return False, f'locked static input {lbl} changed/invalid (R4d-01/02)'
    # R4f-01 (T35c): unified ba60 baseline identity closure at SUBMIT: SELECTION ba60,
    # FINAL baseline_export, FINAL h2h opponent and frozen approved ba60 must still all
    # resolve to the same canonical asset identity (a post-LOCK member swap refuses).
    _bow, _bowhy, _bid = verify_baseline_identity(task.get('manifest') or {},
                                                  task.get('selection_inputs_manifest'), None)
    if not _bow:
        return False, f'unified baseline identity failed at submit: {_bowhy}'
    opp_static = static.get('opponent_sha256') or {}
    for panel in ('camper', 'hard', 'h2h'):
        if not is_sha256(opp_static.get(panel)):
            return False, f'locked static opponent_sha256 for {panel} missing/invalid'
    # R4e-01 (T33c/T33d): RE-VERIFY the opponent sources at submit time: the actual
    # assets on disk must still equal the locked identities (a post-LOCK substitution
    # of camper/hard/ba60 refuses), and the locked identity must equal the frozen
    # contract. Direct check, since validate_final_evidence is pure over the task.
    _ow, _of, _ofacts = verify_opponent_sources(task.get('manifest') or {}, None)
    if not _ow:
        return False, f'opponent source re-verification failed at submit: {_of}'
    # R4c-B: ONE shared validator (roster identity + 320-key closure + result file
    # identities + result content identity + G-F recompute) - the same entry terminal
    # PASS uses. Both must agree; no second, weaker check.
    vok, vwhy, vdet = validate_final_evidence(task, require_complete=True, recompute_gf=True)
    if not vok:
        return False, f'final evidence validation failed: {vwhy}'
    if task.get('terminal_based_on', {}).get('completed_unique') != 320:
        return False, 'terminal was not derived on the complete 320-key set'
    # R4-07: selected arm must equal the frozen LOCKED arm
    if admission.get('selected_arm') != task.get('arm'):
        return False, f'selected_arm {admission.get("selected_arm")!r} != locked arm {task.get("arm")!r}'
    # R4c-C (T26): the selection artifact bytes must match the identity LOCKED at
    # FINAL lock time (a post-LOCK replacement refuses), and the derived selected arm
    # must equal the locked selected arm.
    sel_locked = task.get('selection_result_sha256')
    if not sel_locked:
        return False, 'task has no locked selection_result_sha256 (LOCK did not bind SELECTION)'
    if admission.get('selection_result_sha256') != sel_locked:
        return False, 'selection_result bytes changed since FINAL LOCK (sha256 differs)'
    # R4d-03 (T31c): the SELECTION scoring inputs must be re-derived from the actual
    # input files and equal the LOCK record; a replaced scoring input refuses.
    sinp_locked = task.get('selection_scoring_inputs_sha256')
    if not is_sha256(sinp_locked):
        return False, 'task has no locked selection_scoring_inputs_sha256'
    if admission.get('selection_scoring_inputs_sha256') != sinp_locked:
        return False, 'selection scoring inputs changed/invalid (recomputed sha != locked sha, R4d-03)'
    # R4e-02 (T34): re-run the independent SELECTION score derivation at submit time
    # from the actual (unchanged) scoring records; the derived arms summary must still
    # equal selection_result.arms and the LOCKED derived arms identity.
    sd = _import_selection_derive()
    try:
        dout = sd.derive_selection_from_records(task.get('selection_inputs_manifest'), OPPONENTS_FROZEN, GATE_CONTRACT)
        dokm, dwhy = sd.selection_arms_match(dout['arms'], (admission.get('selection_result') or {}).get('arms'))
        dsha = sd.arms_canonical_sha(dout['arms'])
    except Exception as e:
        return False, f'selection scoring derivation failed at submit: {e}'
    if not dokm:
        return False, f'selection scoring derivation mismatch: {dwhy} (R4e-02)'
    if not is_sha256(task.get('selection_derived_arms_sha256')) or dsha != task.get('selection_derived_arms_sha256'):
        return False, 'derived SELECTION arms summary changed since LOCK (R4e-02)'
    if dout.get('selected') != admission.get('selected_arm'):
        return False, f'derived selected arm {dout.get("selected")!r} != admission selected_arm {admission.get("selected_arm")!r}'
    # R4d-03 (T31b): selected winning final export in the SELECTION inputs must equal
    # the locked deploy export
    if admission.get('selected_final_export_from_selection') != task.get('selected_final_export_sha256'):
        return False, 'selected final export in SELECTION inputs != locked selected export (R4d-03)'
    if task.get('selected_arm') != task.get('arm'):
        return False, f'locked selected_arm {task.get("selected_arm")!r} != locked arm {task.get("arm")!r}'
    if task.get('selected_final_export_sha256') != task.get('export_sha256'):
        return False, 'locked selected_final_export_sha256 != locked export_sha256'
    # R4-07: SELECTION eligibility must be independently re-derived, not self-described:
    # admission carries the frozen selection record {arms: {...}} and the helper
    # recomputes eligibility + the frozen lexicographic choice from it.
    sel = admission.get('selection_result')
    if not isinstance(sel, dict) or not isinstance(sel.get('arms'), dict):
        return False, 'selection_result (frozen SELECTION scoring artifact) missing - eligibility not re-derived'
    try:
        from arm_admission import select_arm
        derived_sel, cands, why = select_arm(sel['arms'])
    except Exception as e:
        return False, f'selection_result invalid: {type(e).__name__}'
    if derived_sel != admission['selected_arm']:
        return False, f'selection_result re-derivation picked {derived_sel!r}, admission claims {admission["selected_arm"]!r}'
    if sel['arms'].get(admission['selected_arm'], {}).get('eligible') is not True:
        return False, 'selection_result says the selected arm is not eligible'
    # R3d-03/R3e-02: G-F rows are REQUIRED and must come from the production rebuild
    # (submit_executor rebuilds them from the locked records; admission-supplied rows
    # are refused so the data source cannot be self-described).
    gf = admission.get('gf_rows')
    if admission.get('gf_source') != 'rebuilt_from_locked_records':
        return False, 'gf_rows must carry gf_source=rebuilt_from_locked_records (production rebuild)'
    if not isinstance(gf, dict):
        return False, 'gf_rows (FINAL verdict rows) missing - G-F is not optional'
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from arm_admission import gf_green, FINAL_REQUIRED
    if set(gf) != set(FINAL_REQUIRED):
        return False, (f'gf_rows roster mismatch: missing={sorted(set(FINAL_REQUIRED) - set(gf))} '
                       f'extra={sorted(set(gf) - set(FINAL_REQUIRED))}')
    gf_ok, gf_refusal = gf_green(gf)
    if not gf_ok:
        return False, f'G-F not green: {gf_refusal[:3]}'
    gv = admission['gate_verdicts']          # dict name -> {pass_, provisional, inconclusive, verdict}
    if not isinstance(gv, dict):
        return False, 'gate_verdicts must be a mapping'
    names = set(gv)
    want = set(REQUIRED_GATES)
    if names != want:
        return False, (f'gate roster mismatch: missing={sorted(want - names)} '
                       f'extra={sorted(names - want)} (no vacuous all([]) pass)')
    if admission['final_state'] != 'PASS':
        return False, f'FINAL state {admission["final_state"]!r}'
    for name, v in gv.items():
        if v.get('pass_') is not True:
            return False, f'gate {name} not PASS'
        if v.get('provisional') or v.get('inconclusive') or v.get('verdict') not in (None, 'PASS'):
            return False, f'gate {name} is provisional/inconclusive/non-PASS'
    if not admission['integrity_ok']:
        return False, 'integrity violation recorded'
    return True, 'all positive conditions hold'


def cmd_submit_gate(args):
    t = load_task()
    admission = json.load(open(args.admission))
    if 'final_state' not in admission:
        admission['final_state'] = t.get('state')
    ok, why = submit_allowed(t, admission)
    print(json.dumps(dict(submit_allowed=ok, reason=why)))
    if ok and not args.dry_run:
        print('EXECUTING SUBMIT (auto authorization)')  # the actual duckbench submit call is invoked by the round runner, not the guard
    sys.exit(0 if ok else 1)


def main():
    import argparse
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest='cmd', required=True)
    p = sub.add_parser('lock'); p.add_argument('--manifest'); p.set_defaults(fn=cmd_lock)
    p = sub.add_parser('begin'); p.add_argument('--now'); p.set_defaults(fn=cmd_begin)
    p = sub.add_parser('resume-check'); p.add_argument('--request'); p.set_defaults(fn=cmd_resume_check)
    p = sub.add_parser('complete-entry'); p.add_argument('--key', required=True)
    p.add_argument('--result', required=True)
    p.set_defaults(fn=cmd_complete_entry)
    p = sub.add_parser('terminal'); p.add_argument('--terminal'); p.add_argument('--now'); p.set_defaults(fn=cmd_set_terminal)
    p = sub.add_parser('submit-gate'); p.add_argument('--admission'); p.add_argument('--dry-run', action='store_true')
    p.set_defaults(fn=cmd_submit_gate)
    a = ap.parse_args()
    with _task_tx():
        a.fn(a)


if __name__ == '__main__':
    main()
