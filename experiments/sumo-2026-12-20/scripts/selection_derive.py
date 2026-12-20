#!/usr/bin/env python3
"""R4e-02: independent SELECTION score derivation from structured raw match records.

The SELECTION inputs are:
  - five export files: CTRL.final_export, CTRL.ts_best_export, R1.final_export,
    R1.ts_best_export, ba60.baseline_export
  - three physical panel record files: camper.scoring_record, hard.scoring_record,
    h2h.scoring_record
Each panel record file holds structured match records for the checkpoints scored on
that panel (camper/hard: CTRL.final, CTRL.ts_best, R1.final, R1.ts_best, ba60;
h2h: the four checkpoints; ba60 is the h2h opponent). From those records alone we
recompute each checkpoint's per-panel score and G1-G5 gate verdicts (score_panel.py)
and the per-arm eligibility/choice summary (arm_admission.py). The caller compares
the derived summary against selection_result.json; a summary not derivable from the
actual records refuses.
"""
import hashlib, json, math, os, tempfile

SELECTION_SEED_MIN, SELECTION_SEED_MAX = 132, 167
SELECTION_ROUNDS = 72
CKPT_OBJECTS = ('CTRL.final', 'CTRL.ts_best', 'R1.final', 'R1.ts_best')
PANEL_OBJECTS = {
    'camper': CKPT_OBJECTS + ('ba60',),
    'hard': CKPT_OBJECTS + ('ba60',),
    'h2h': CKPT_OBJECTS,
}
CANON_OPPONENT = {'camper': 'camper', 'hard': 'house:hard', 'h2h': 'ba60'}
EXPORT_ROLE = {
    'CTRL.final': 'CTRL.final_export',
    'CTRL.ts_best': 'CTRL.ts_best_export',
    'R1.final': 'R1.final_export',
    'R1.ts_best': 'R1.ts_best_export',
    'ba60': 'ba60.baseline_export',
}
REQUIRED_ROLES = frozenset(list(EXPORT_ROLE.values()) + [f'{p}.scoring_record' for p in ('camper', 'hard', 'h2h')])
ARM_FIELDS = ('eligible', 'camper_hp', 'hard_hp', 'falls_per_round')
EXPORT_RUNTIME_FILES = ('submission.json', 'policy.mlp.json', 'policy.mlp.bin', 'program.json')


def _is_sha(v):
    import re
    return type(v) is str and re.fullmatch(r'[0-9a-f]{64}', v) is not None


def _sha_file(path):
    try:
        return hashlib.sha256(open(path, 'rb').read()).hexdigest()
    except OSError:
        return None


def export_member_hashes(path):
    """The four runtime export member files and their byte sha256 hashes."""
    if not os.path.isdir(path):
        raise ValueError('export dir path missing/not a directory')
    out = {}
    for name in EXPORT_RUNTIME_FILES:
        h = _sha_file(os.path.join(path, name))
        if h is None:
            raise ValueError(f'export dir missing runtime file {name}')
        out[name] = h
    return out


def canonical_export_identity_from_members(members):
    parts = sorted([name, members[name]] for name in EXPORT_RUNTIME_FILES)
    return hashlib.sha256(json.dumps(parts, separators=(',', ':')).encode()).hexdigest()


def canonical_opponent_identity(path):
    """Identity of an asset: a single file's sha256, or (for a submission export
    directory such as submissions/sumo-ba60) the canonical sha256 over the sorted
    [runtime-file-name, file-sha256] pairs of its four export runtime files."""
    if os.path.isdir(path):
        return canonical_export_identity_from_members(export_member_hashes(path))
    if os.path.isfile(path):
        return _sha_file(path)
    raise ValueError('asset path missing')


def baseline_identity(path):
    """R4g-01 (T36): the approved ba60 baseline is an EXPORT DIRECTORY asset type
    (frozen kind=export_dir). It must be a directory holding the four runtime
    export member files; a plain file is never accepted even when its raw bytes
    equal the canonical member-digest JSON (identity-representation confusion)."""
    if not isinstance(path, str) or not path:
        raise ValueError('ba60 export directory path missing')
    if not os.path.isdir(path):
        raise ValueError('ba60 must be an export directory (frozen kind=export_dir, got a non-directory file/path)')
    return canonical_export_identity_from_members(export_member_hashes(path))


def _load_json(path, what):
    try:
        with open(path, 'rb') as f:
            return json.loads(f.read().decode('utf-8'))
    except Exception as e:
        raise ValueError(f'{what} unreadable/invalid ({type(e).__name__})')


def _validate_episodes(eps, panel):
    if not isinstance(eps, list) or len(eps) != SELECTION_ROUNDS:
        raise ValueError(f'{panel} scoring record episodes length != {SELECTION_ROUNDS} (got {len(eps) if isinstance(eps, list) else "non-list"})')
    ordinals = set()
    keys = set()
    for i, e in enumerate(eps):
        if not isinstance(e, dict):
            raise ValueError(f'{panel} episode {i} is not an object')
        for need in ('winner', 'end', 'fell_count', 'ordinal', 'seed', 'swapped'):
            if need not in e:
                raise ValueError(f'{panel} episode {i} missing {need}')
        end = e.get('end') or {}
        if end.get('reason') not in ('timeout', 'fell_off', 'down', 'red_zone'):
            raise ValueError(f'{panel} episode {i} end.reason invalid')
        t = end.get('t')
        if (not isinstance(t, (int, float)) or isinstance(t, bool)
                or not math.isfinite(t) or t < 0):
            raise ValueError(f'{panel} episode {i} end.t invalid')
        if e.get('winner') not in ('a', 'b', None):
            raise ValueError(f'{panel} episode {i} winner invalid')
        fc = e.get('fell_count')
        if (not isinstance(fc, dict)
                or not all(type(fc.get(s)) is int and fc.get(s) >= 0 for s in ('a', 'b'))):
            raise ValueError(f'{panel} episode {i} fell_count invalid')
        if type(e.get('swapped')) is not bool:
            raise ValueError(f'{panel} episode {i} swapped invalid')
        seed = e.get('seed')
        if type(seed) is not int or not (SELECTION_SEED_MIN <= seed <= SELECTION_SEED_MAX):
            raise ValueError(f'{panel} episode {i} seed invalid')
        ordv = e.get('ordinal')
        if type(ordv) is not int or ordv < 0 or ordv in ordinals:
            raise ValueError(f'{panel} episode {i} ordinal invalid/duplicate')
        ordinals.add(ordv)
        keys.add(f"{seed}:{'b' if e['swapped'] else 'a'}")
    if ordinals != set(range(len(eps))):
        raise ValueError(f'{panel} ordinals must be exactly 0..{len(eps)-1}')
    want = {f'{s}:{side}' for s in range(SELECTION_SEED_MIN, SELECTION_SEED_MAX + 1) for side in ('a', 'b')}
    if keys != want:
        raise ValueError(f'{panel} seed:side set != SELECTION pool 132-167 x 2 sides')


def _score_record(rec):
    """Score one structured match record with the production score_panel.score_run."""
    import sys
    here = os.path.dirname(os.path.abspath(__file__))
    if here not in sys.path:
        sys.path.insert(0, here)
    from score_panel import score_run
    fd, path = tempfile.mkstemp(prefix='sel_rec_', suffix='.json')
    try:
        with os.fdopen(fd, 'w') as f:
            json.dump(rec, f)
        return score_run(path)
    finally:
        try:
            os.unlink(path)
        except OSError:
            pass


def derive_selection_from_records(manifest_path, opponents_frozen_path, gate_contract_path):
    """Recompute SELECTION arms summary from actual structured scoring records.

    Returns dict(arms={CTRL:{eligible,camper_hp,hard_hp,falls_per_round}, R1:{...}},
                 scores=..., selected=..., candidate_set=..., reason=...).
    Raises ValueError on any structural/identity/consistency break."""
    here = os.path.dirname(os.path.abspath(__file__))
    import sys
    if here not in sys.path:
        sys.path.insert(0, here)
    from score_panel import gate_verdicts
    from arm_admission import arm_eligible, select_arm

    sinp = _load_json(manifest_path, 'selection_inputs_manifest')
    items = sinp.get('inputs')
    if not isinstance(items, list) or not items:
        raise ValueError('selection_inputs_manifest has no inputs list')
    roles = {}
    for it in items:
        if not isinstance(it, dict):
            raise ValueError('selection input entry malformed')
        role = it.get('role'); pth = it.get('path'); want = it.get('sha256')
        if not isinstance(role, str) or not role or role in roles:
            raise ValueError(f'selection input role invalid/duplicate: {role!r}')
        if not isinstance(pth, str) or not pth or not _is_sha(want):
            raise ValueError(f'selection input entry malformed: {role}')
        try:
            if role == 'ba60.baseline_export':
                actual = baseline_identity(pth)
            else:
                actual = canonical_opponent_identity(pth)
        except ValueError:
            actual = None
        if actual is None or actual != want:
            raise ValueError(f'selection input {role} file missing/changed (declared sha mismatch)')
        roles[role] = dict(path=pth, sha256=actual)
    missing = sorted(REQUIRED_ROLES - set(roles))
    extra = sorted(set(roles) - REQUIRED_ROLES)
    if missing:
        raise ValueError(f'selection inputs missing required roles: {missing}')
    if extra:
        raise ValueError(f'selection inputs have unexpected roles: {extra}')

    froz_doc = _load_json(opponents_frozen_path, 'opponents_frozen')
    froz = froz_doc.get('opponents') if isinstance(froz_doc, dict) else None
    if not isinstance(froz, dict):
        raise ValueError('opponents_frozen malformed')
    for panel in ('camper', 'hard', 'h2h'):
        fsha = (froz.get(panel) or {}).get('sha256')
        if not _is_sha(fsha):
            raise ValueError(f'frozen opponent identity for {panel} missing/invalid')

    contract = _load_json(gate_contract_path, 'gate_contract')
    if not isinstance(contract, dict) or 'gate_definitions' not in contract:
        raise ValueError('gate_contract malformed')

    # role sha lookup for export cross-binding
    export_sha = {obj: roles[EXPORT_ROLE[obj]]['sha256'] for obj in EXPORT_ROLE}

    scores = {}   # obj -> panel -> score_run dict
    for panel in ('camper', 'hard', 'h2h'):
        doc = _load_json(roles[f'{panel}.scoring_record']['path'], f'{panel}.scoring_record')
        if not isinstance(doc, dict) or doc.get('format') != 'sumo-selection-panel/1':
            raise ValueError(f'{panel}.scoring_record has no valid format header')
        if doc.get('panel') != panel:
            raise ValueError(f'{panel}.scoring_record panel field != {panel}')
        if doc.get('opponent') != CANON_OPPONENT[panel]:
            raise ValueError(f'{panel}.scoring_record opponent != {CANON_OPPONENT[panel]}')
        if doc.get('opponent_sha256') != froz[panel]['sha256']:
            raise ValueError(f'{panel}.scoring_record opponent identity != frozen opponent contract')
        recs = doc.get('records')
        if not isinstance(recs, dict):
            raise ValueError(f'{panel}.scoring_record has no records map (scoring content missing)')
        want_objs = set(PANEL_OBJECTS[panel])
        if set(recs) != want_objs:
            raise ValueError(f'{panel}.scoring_record objects {sorted(recs)} != required {sorted(want_objs)}')
        for obj in PANEL_OBJECTS[panel]:
            rec = recs[obj]
            if not isinstance(rec, dict):
                raise ValueError(f'{panel}.{obj} record is not an object')
            esha = rec.get('export_sha256')
            if not _is_sha(esha) or esha != export_sha[obj]:
                raise ValueError(f'{panel}.{obj} export_sha256 != actual export input file identity')
            _validate_episodes(rec.get('episodes'), f'{panel}.{obj}')
            own = rec.get('own')
            if not isinstance(own, dict) or own.get('side') not in ('a', 'b'):
                raise ValueError(f'{panel}.{obj} own.side invalid')
            scores.setdefault(obj, {})[panel] = _score_record(rec)

    # per checkpoint gate verdicts + eligibility (both final and TS-best green)
    obj_gates = {}
    for arm in ('CTRL', 'R1'):
        for ck in ('final', 'ts_best'):
            obj = f'{arm}.{ck}'
            gv = {}
            for panel in ('camper', 'hard', 'h2h'):
                cand = scores[obj][panel]
                base = scores['ba60'][panel] if panel in ('camper', 'hard') else None
                raw = gate_verdicts(cand, base, contract, panel)
                if panel == 'h2h':
                    keep = ('parse_integrity', 'fixed_bar')
                    strip = {k.split('.', 1)[1]: v for k, v in raw.items()
                             if k.startswith('h2h.') and k.split('.', 1)[1] in keep}
                else:
                    strip = {k.split('.', 1)[1]: v for k, v in raw.items()}
                gv[panel] = strip
            obj_gates[obj] = gv

    arms = {}
    elig_reason = {}
    for arm in ('CTRL', 'R1'):
        final_v = obj_gates[f'{arm}.final']
        ts_v = obj_gates[f'{arm}.ts_best']
        ok, why = arm_eligible(final_v, ts_v)
        elig_reason[arm] = why
        f_camper = scores[f'{arm}.final']['camper']
        f_hard = scores[f'{arm}.final']['hard']
        rounds = f_camper['rounds'] + f_hard['rounds']
        falls = f_camper['falls'] + f_hard['falls']
        arms[arm] = dict(
            eligible=bool(ok),
            camper_hp=int(f_camper['hp']),
            hard_hp=int(f_hard['hp']),
            falls_per_round=(falls / rounds) if rounds else float('nan'),
        )
    selected, cands, why = select_arm(arms)
    return dict(arms=arms, scores=scores, selected=selected, candidate_set=cands,
                reason=why, eligibility_reason=elig_reason)


def selection_arms_match(derived_arms, summary_arms):
    """Exact comparison of the derived arms summary vs selection_result.arms.
    Fields are the frozen four; booleans/hp are exact ints, falls_per_round tolerance 1e-9."""
    if not isinstance(derived_arms, dict) or not isinstance(summary_arms, dict):
        return False, 'arms summary missing/not an object'
    if set(derived_arms) != set(summary_arms):
        return False, f'arm set differs (derived={sorted(derived_arms)}, summary={sorted(summary_arms)})'
    for arm in sorted(derived_arms):
        d, s = derived_arms[arm], summary_arms[arm]
        if not isinstance(s, dict):
            return False, f'summary arm {arm} not an object'
        if set(s) != set(ARM_FIELDS):
            return False, f'summary arm {arm} fields {sorted(s)} != {sorted(ARM_FIELDS)}'
        if type(s.get('eligible')) is not bool or s['eligible'] != d['eligible']:
            return False, f'{arm}.eligible differs (derived={d["eligible"]}, summary={s.get("eligible")!r})'
        for fld in ('camper_hp', 'hard_hp'):
            if type(s.get(fld)) is not int or s[fld] != d[fld]:
                return False, f'{arm}.{fld} differs (derived={d[fld]}, summary={s.get(fld)!r})'
        sf = s.get('falls_per_round')
        if (not isinstance(sf, (int, float)) or isinstance(sf, bool)
                or not math.isfinite(sf) or abs(sf - d['falls_per_round']) > 1e-9):
            return False, f'{arm}.falls_per_round differs (derived={d["falls_per_round"]}, summary={sf!r})'
    return True, None


def arms_canonical_sha(arms):
    """Canonical sha256 of the derived arms summary (the four frozen fields)."""
    canon = {}
    for arm in sorted(arms):
        a = arms[arm]
        canon[arm] = dict(eligible=bool(a['eligible']),
                          camper_hp=int(a['camper_hp']),
                          hard_hp=int(a['hard_hp']),
                          falls_per_round=float(a['falls_per_round']))
    return hashlib.sha256(json.dumps(canon, sort_keys=True, separators=(',', ':')).encode()).hexdigest()
