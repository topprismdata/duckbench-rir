#!/usr/bin/env python3
"""Independent owner-provenance verifier (R5 revision, P0-R5-OWNER-PROVENANCE).

Reads ONLY the frozen raw session records copied byte-exact from the session
transcript into evidence/r5_owner_provenance/ and independently re-derives the
owner authorization:

  - byte sha256 of every raw record line (vs PROVENANCE.json)
  - record linkage chain: ask record (toolCall id) -> custom event -> user
    answer record -> assistant confirmation (parentId chain + toolCallId)
  - ask form HTML parsed from the raw ask toolCall: radio defaults (the
    `checked` options) for route/submit_auth and the seed_s1 default
  - user answer record parsed from the raw toolResult text:
    route / submit_auth / seed_s1
  - default-vs-answer delta: route default == answer, seed default == answer,
    and submit_auth default 'gated' != answer 'auto' (the deliberate switch)
  - ask form HTML byte sha256 == PROVENANCE.ask_form_html_sha256

It does NOT read the derived contracts/owner_authorization_source.json.
Exit 0 = closure holds; exit 2 = drift. Result JSON -> --out
(default: evidence/r5_owner_provenance_verification.json).
"""
import hashlib
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
EXP = os.path.dirname(HERE)
DIR = os.path.join(EXP, 'evidence', 'r5_owner_provenance')
PROV = os.path.join(DIR, 'PROVENANCE.json')
DEFAULT_OUT = os.path.join(EXP, 'evidence', 'r5_owner_provenance_verification.json')

FILES = ['01_ask_message_record.jsonl', '02_ask_event.jsonl',
         '03_user_answer_record.jsonl', '04_assistant_confirmation.jsonl']
TOOLCALL = 'call_19a43353077b44dea6bc975d'
FAILS = []


def check(name, cond, detail=''):
    if not cond:
        FAILS.append(name)
    print(('PASS ' if cond else 'FAIL ') + name + (('  | ' + str(detail)[:200]) if detail else ''))


def sha_bytes(b):
    return hashlib.sha256(b).hexdigest()


def parse_inputs(html):
    """Return {name: [{value, checked}]} for every <input> with name+value."""
    res = {}
    for m in re.finditer(r'<input\b[^>]*>', html):
        tag = m.group(0)
        nm = re.search(r'\bname="([^"]*)"', tag)
        if not nm:
            continue
        name = nm.group(1)
        val = re.search(r'\bvalue="([^"]*)"', tag)
        checked = bool(re.search(r'\bchecked\b', tag))
        res.setdefault(name, []).append({'value': val.group(1) if val else None, 'checked': checked})
    return res


def checked_value(inputs, name):
    for it in inputs.get(name, []):
        if it['checked']:
            return it['value']
    return None


def main():
    out_path = None
    if '--out' in sys.argv:
        out_path = sys.argv[sys.argv.index('--out') + 1]

    prov = json.load(open(PROV))
    raw = {fn: open(os.path.join(DIR, fn), 'rb').read() for fn in FILES}

    # 1) frozen byte hashes
    by_file = {r['file']: r for r in prov['records']}
    sha_ok = {}
    for fn in FILES:
        r = by_file.get(fn)
        ok = r is not None and sha_bytes(raw[fn]) == r['sha256']
        sha_ok[fn] = ok
        check('raw record sha256 == PROVENANCE: ' + fn, ok, sha_bytes(raw[fn]))

    ask = json.loads(raw['01_ask_message_record.jsonl'])
    ev = json.loads(raw['02_ask_event.jsonl'])
    ans = json.loads(raw['03_user_answer_record.jsonl'])
    conf = json.loads(raw['04_assistant_confirmation.jsonl'])

    # 2) ask record: toolCall id + html
    ask_tc = ask_name = html = None
    for c in ask.get('message', {}).get('content', []):
        if c.get('type') == 'toolCall':
            args = c.get('arguments')
            if isinstance(args, str):
                try:
                    args = json.loads(args)
                except Exception:
                    args = {}
            if isinstance(args, dict) and 'html' in args:
                ask_tc = c.get('id')
                ask_name = c.get('name')
                html = args.get('html')
    check('ask record toolCall id == ' + TOOLCALL, ask_tc == TOOLCALL, ask_tc)
    check('ask toolCall name == ask', ask_name == 'ask', ask_name)
    check('ask record id == 1efd749d', ask.get('id') == '1efd749d', ask.get('id'))
    check('ask form html present', isinstance(html, str) and len(html) > 0)
    form_sha = sha_bytes((html or '').encode('utf-8'))
    check('ask form html sha256 == PROVENANCE', form_sha == prov.get('ask_form_html_sha256'), form_sha)
    check('ask form html chars == PROVENANCE', len(html or '') == prov.get('ask_form_html_chars'), len(html or ''))

    # 3) record linkage chain
    check('event record is ask event', ev.get('type') == 'custom' and ev.get('customType') == 'tool_execution_start')
    check('event toolCallId matches', ev.get('data', {}).get('toolCallId') == TOOLCALL, ev.get('data', {}).get('toolCallId'))
    check('event parentId == ask record id', ev.get('parentId') == ask.get('id'), ev.get('parentId'))
    check('answer record toolCallId matches', ans.get('message', {}).get('toolCallId') == TOOLCALL, ans.get('message', {}).get('toolCallId'))
    check('answer record parentId == event id', ans.get('parentId') == ev.get('id'), ans.get('parentId'))
    check('answer record id == 5c9e1473', ans.get('id') == '5c9e1473', ans.get('id'))
    check('confirmation parentId == answer id', conf.get('parentId') == ans.get('id'), conf.get('parentId'))

    # 4) parse ask form defaults from the raw HTML
    inputs = parse_inputs(html or '')
    default_route = checked_value(inputs, 'route')
    default_submit_auth = checked_value(inputs, 'submit_auth')
    seed_inputs = inputs.get('seed_s1', [])
    default_seed = seed_inputs[0]['value'] if seed_inputs else None
    check('form default route checked == A', default_route == 'A', default_route)
    check('form default submit_auth checked == gated', default_submit_auth == 'gated', default_submit_auth)
    check('form default seed_s1 == 1201', str(default_seed) == '1201', default_seed)

    # 5) parse the user answer record from the raw toolResult text
    raw_text = ''
    for c in ans.get('message', {}).get('content', []):
        if c.get('type') == 'text':
            raw_text += c.get('text', '')
    jm = re.search(r'\{.*\}', raw_text, re.S)
    answer = json.loads(jm.group(0)) if jm else {}
    check('answer route == A', answer.get('route') == 'A', answer.get('route'))
    check('answer submit_auth == auto', answer.get('submit_auth') == 'auto', answer.get('submit_auth'))
    check('answer seed_s1 == 1201', answer.get('seed_s1') == 1201, answer.get('seed_s1'))

    # 6) deliberate default-vs-answer delta
    delta_submit = (default_submit_auth != answer.get('submit_auth'))
    delta_route = (default_route != answer.get('route'))
    delta_seed = (str(default_seed) != str(answer.get('seed_s1')))
    check('submit_auth default gated -> answer auto (deliberate switch)', default_submit_auth == 'gated' and answer.get('submit_auth') == 'auto', delta_submit)
    check('route unchanged (default A == answer A)', not delta_route)
    check('seed unchanged (default 1201 == answer 1201)', not delta_seed)

    result = {
        'format': 'sumo-owner-provenance-verification/1',
        'verifier': 'scripts/r5_owner_provenance_verify.py',
        'source_dir': 'evidence/r5_owner_provenance',
        'raw_record_sha256_ok': sha_ok,
        'ask_record_id': ask.get('id'),
        'ask_tool_call_id': ask_tc,
        'ask_form_html_sha256': form_sha,
        'form_defaults': {
            'route': default_route,
            'submit_auth': default_submit_auth,
            'seed_s1': int(default_seed) if default_seed else None,
        },
        'user_answer': answer,
        'delta': {
            'submit_auth_changed': delta_submit,
            'submit_auth_from': default_submit_auth,
            'submit_auth_to': answer.get('submit_auth'),
            'route_changed': delta_route,
            'seed_changed': delta_seed,
        },
        'linkage': {
            'ask_record': ask.get('id'),
            'ask_tool_call_id': ask_tc,
            'event_record': ev.get('id'),
            'event_parent': ev.get('parentId'),
            'event_tool_call_id': ev.get('data', {}).get('toolCallId'),
            'answer_record': ans.get('id'),
            'answer_parent': ans.get('parentId'),
            'answer_tool_call_id': ans.get('message', {}).get('toolCallId'),
            'answer_timestamp': ans.get('timestamp'),
            'confirmation_parent': conf.get('parentId'),
        },
        'fails': FAILS,
    }
    if out_path:
        os.makedirs(os.path.dirname(out_path), exist_ok=True)
        json.dump(result, open(out_path, 'w'), indent=1, ensure_ascii=False)
        open(out_path, 'a').write('\n')
    print('RESULT_JSON: ' + json.dumps(result, ensure_ascii=False))
    print('FAILS:', FAILS)
    return 2 if FAILS else 0


if __name__ == '__main__':
    sys.exit(main())
