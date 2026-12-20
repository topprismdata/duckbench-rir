#!/usr/bin/env python3
"""Bidirectional manifest closure check (R3e-01): run INSIDE the extracted package root.
Verifies every file in MANIFEST.json matches its sha256 and every package file
(except MANIFEST.json itself) is listed. Exit 0 = closure holds."""
import json, hashlib, os, sys
root = sys.argv[1] if len(sys.argv) > 1 else '.'
m = json.load(open(os.path.join(root, 'MANIFEST.json')))
members = m['members']
bad = []
for rel, want in sorted(members.items()):
    p = os.path.join(root, rel)
    if not os.path.exists(p):
        bad.append(f'missing: {rel}'); continue
    got = hashlib.sha256(open(p, 'rb').read()).hexdigest()
    if got != want:
        bad.append(f'hash mismatch: {rel}')
listed = set(members)
actual = {os.path.relpath(os.path.join(dp, f), root)
          for dp, _, fs in os.walk(root) for f in fs
          if os.path.relpath(os.path.join(dp, f), root) != 'MANIFEST.json'}
extra = sorted(actual - listed)
if extra:
    bad.append(f'files not in manifest: {extra}')
if bad:
    print('MANIFEST CLOSURE FAIL'); [print(' -', b) for b in bad]; sys.exit(1)
print(f'MANIFEST closure OK: {len(members)} members, bidirectional, 0 mismatch')
