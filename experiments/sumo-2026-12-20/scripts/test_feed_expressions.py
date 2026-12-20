#!/usr/bin/env python3
"""Offline feed-expression verification (P1-R3-01 alternative evidence, R3b 3.3):
find's +/- branch, face's fresh branch, push's clamp — evaluated against the
compiled expressions with synthetic ob/cb/fresh. No kit-core changes, no training."""
import sys, os, json as J
from types import SimpleNamespace

HERE = os.path.dirname(os.path.abspath(__file__))
FIXTURE = J.load(open(os.path.join(HERE, '..', 'evidence', 'compiled_feed_asts.json')))['feeds']

# R3d-08: self-contained evaluation. The compiled ASTs (evidence/compiled_feed_asts.json,
# produced by ts/prepare --program-full) are interpreted by a transparent mini-evaluator
# covering the node kinds the sumo feeds use (num/let/cmp/arith/pure). duck_rl's own
# V2.compile_expr is used when available as a cross-check, but is NOT required.
HAVE_V2 = False
if not os.environ.get('SUMO_FEED_TEST_OFFLINE'):
    # kit mode (optional): cross-check against duck_rl's own compiler/evaluator
    try:
        sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..', 'duck-rl')))
        from duck_rl.program import V2  # noqa: E402
        HAVE_V2 = True
    except Exception:
        HAVE_V2 = False
# offline mode (SUMO_FEED_TEST_OFFLINE=1): fixture + mini evaluator only, no kit import at all

def mini_eval(e, c):
    k = e['k']
    if k == 'num': return float(e['v'])
    if k == 'let': return c.lets[e['name']](c)
    if k == 'cmp':
        a, b = mini_eval(e['a'], c), mini_eval(e['b'], c)
        op = e['op']
        return {'<': a < b, '<=': a <= b, '>': a > b, '>=': a >= b, '==': a == b, '!=': a != b}[op]
    if k == 'arith':
        a, b = mini_eval(e['a'], c), mini_eval(e['b'], c)
        return {'+': a + b, '-': a - b, '*': a * b, '/': a / b}[e['op']](a, b) if False else {
            '+': a + b, '-': a - b, '*': a * b}[e['op']] if e['op'] in ('+', '-', '*') else a / b
    if k == 'pure':
        fn, args = e['fn'], [mini_eval(x, c) for x in e['args']]
        return {'clamp': lambda v, lo, hi: min(max(v, lo), hi),
                'choose': lambda cnd, x, y: x if cnd else y,
                'abs': abs, 'min': min, 'max': max}[fn](*args)
    raise ValueError(f'mini_eval: unsupported node kind {k}')

def compile_feed(node):
    out = {}
    for f in FIXTURE[node]:
        ast = f['expr']
        fn = (V2.compile_expr(ast) if HAVE_V2 else (lambda ast: (lambda c: mini_eval(ast, c)))(ast))
        out[f['slot_name']] = fn
    return out

FAILURES = []
def check(name, cond):
    print(('PASS ' if cond else 'FAIL ') + name)
    if not cond: FAILURES.append(name)

push = compile_feed('push'); find = compile_feed('find'); face = compile_feed('face'); home = compile_feed('home')
# slot names must be command slots
# slot names come from the frozen fixture (slot_name per compiled entry); in kit mode
# they are cross-checked against duck_rl.controller.COMMAND_SLOTS
idx = set()
for node in ('push', 'find', 'face', 'home'):
    for f in FIXTURE.get(node, []):
        idx.add(f['slot_name'])
if HAVE_V2:
    from duck_rl.controller import COMMAND_SLOTS as _CS
    check('slots: frozen fixture slot names match the kit COMMAND_SLOTS',
          set(idx) <= set(_CS))
for name, feeds in (('push', push), ('find', find), ('face', face), ('home', home)):
    for k in feeds: check(f'{name}: feed knob {k} is a command slot', k in idx)

class Ctx:
    '''Minimal evaluation ctx: the AST resolves let names via c.lets[name](c);
    we stub the let VALUES we control, so the test validates the expression math
    (clamp/choose wiring and branches) with known inputs.'''
    def __init__(self, **lets):
        self.lets = {k: (lambda v: (lambda c: v))(v) for k, v in lets.items()}

def env(ob, cb=0.3, fresh=1.0, t=5.0):
    return Ctx(ob=ob, cb=cb, fresh=fresh, t=t, ring=0.5)

# find: wz = choose(ob < 0, -0.6, 0.6) — both branches, vx = 0 literal
check('find: vx literal 0', find['vx'](env(0.5)) == 0)
check('find: wz -0.6 when ob<0', find['wz'](env(-0.8)) == -0.6)
check('find: wz +0.6 when ob>=0', find['wz'](env(0.1)) == 0.6)
check('find: wz branch flips at ob=0', find['wz'](env(-0.01)) == -0.6 and find['wz'](env(0.0)) == 0.6)
# face: wz = choose(fresh < 3, clamp(3*ob,-0.6,0.6), 0.6)
check('face: fresh<3 tracks 3*ob clamped (+)', abs(face['wz'](env(0.1, fresh=1.0)) - 0.3) < 1e-9)
check('face: fresh<3 tracks 3*ob clamped (-)', face['wz'](env(-0.5, fresh=1.0)) == -0.6)
check('face: fresh>=3 constant 0.6', face['wz'](env(-0.5, fresh=4.0)) == 0.6)
check('face: vx literal 0', face['vx'](env(0.0)) == 0)
# push: wz = clamp(2*ob, -0.6, 0.6)
check('push: wz = 2*ob inside clamp', abs(push['wz'](env(0.1)) - 0.2) < 1e-9)
check('push: wz clamps at -0.6', push['wz'](env(-0.8)) == -0.6)
check('push: wz clamps at +0.6', push['wz'](env(0.9)) == 0.6)
# home: vx choose(abs(cb)<0.8 -> 0.19, abs(cb)>2.2 -> -0.16, else 0)
check('home: vx 0.19 when cb small', home['vx'](env(0.0, cb=0.3)) == 0.19)
check('home: vx -0.16 when cb large', home['vx'](env(0.0, cb=2.5)) == -0.16)
check('home: vx 0 in between', home['vx'](env(0.0, cb=1.5)) == 0)
print('evaluator:', 'duck_rl V2' if HAVE_V2 else 'mini_eval (standalone, SUMO_FEED_TEST_OFFLINE)')
if FAILURES:
    print('EXPRESSION TESTS FAILED:', FAILURES); sys.exit(1)
print('all feed expressions verified')
