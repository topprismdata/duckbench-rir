#!/usr/bin/env python3
"""Runtime identity manifest (R3b P1-R3-06): binds the ACTUAL execution environment.
Writes contracts/runtime_identity.json (full sha256 everywhere)."""
import json, os, subprocess, hashlib

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
KIT = os.path.abspath(os.path.join(ROOT, '..', '..', 'duck-rl'))

def sha(p):
    try:
        return hashlib.sha256(open(p, 'rb').read()).hexdigest()
    except OSError:
        return 'MISSING:' + p

git_head = subprocess.run(['git', '-C', KIT, 'rev-parse', 'HEAD'], capture_output=True, text=True).stdout.strip()
dirty = subprocess.run(['git', '-C', KIT, 'status', '--porcelain'], capture_output=True, text=True).stdout.strip() != ''
# tracked patch = diff of the runtime-critical sources vs HEAD
runtime_sources = ['duck_rl/program.py', 'duck_rl/duel.py', 'duck_rl/duel_env.py', 'duck_rl/env.py',
                   'duck_rl/metrics.py', 'duck_rl/challenges/sumo.py', 'train.py', 'duck_rl/controller.py']
diff = subprocess.run(['git', '-C', KIT, 'diff', 'HEAD', '--'] + runtime_sources, capture_output=True, text=True).stdout
manifest = {
  "kit_version": "1.31.2",
  "git_head": git_head,
  "dirty_worktree": dirty,
  "tracked_patch_sha256": hashlib.sha256(diff.encode()).hexdigest(),
  "runtime_source_manifest_sha256": hashlib.sha256(
      ''.join(sha(os.path.join(KIT, p)) for p in runtime_sources).encode()).hexdigest(),
  "runtime_sources": {p: sha(os.path.join(KIT, p)) for p in runtime_sources},
  "training_seed": json.load(open(os.path.join(ROOT, 'run_record.json')))['S1'] if os.path.exists(os.path.join(ROOT, 'run_record.json')) else None,
  "required_backend": "MLX",
}
json.dump(manifest, open(os.path.join(ROOT, 'contracts', 'runtime_identity.json'), 'w'), indent=1)
print(json.dumps({k: (v[:24] + '…' if isinstance(v, str) and len(v) > 28 else v) for k, v in manifest.items() if k != 'runtime_sources'}, indent=1))
