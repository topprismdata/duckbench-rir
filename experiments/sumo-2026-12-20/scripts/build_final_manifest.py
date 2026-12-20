#!/usr/bin/env python3
"""Enumerate the 320 formal FINAL tasks (R3b 8.3 closure evidence).

FINAL = 32 seeds x 2 sides:
  - candidate: camper (32x2=64), hard (64), h2h vs ba60 (64) = 192 tasks
  - ba60 baseline: camper (64), hard (64) = 128 tasks (h2h self-play dropped, review 10.1)
Each key binds panel|role|opponent_identity|seed:side. Written to contracts/final_tasks.json;
final_task_guard's resume/complete entries must reference these keys.
"""
import json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, '..', 'contracts', 'final_tasks.json')

tasks = []
for seed in range(232, 264):
    for side in ('a', 'b'):
        tasks.append(dict(panel='camper', role='candidate', opponent_identity='camper', seed=seed, side=side))
        tasks.append(dict(panel='hard', role='candidate', opponent_identity='house:hard', seed=seed, side=side))
        tasks.append(dict(panel='h2h', role='candidate', opponent_identity='ba60', seed=seed, side=side))
        tasks.append(dict(panel='camper', role='baseline', opponent_identity='camper', seed=seed, side=side))
        tasks.append(dict(panel='hard', role='baseline', opponent_identity='house:hard', seed=seed, side=side))
assert len(tasks) == 320, len(tasks)
keys = [f"{t['panel']}|{t['role']}|{t['opponent_identity']}|{t['seed']}:{t['side']}" for t in tasks]
assert len(set(keys)) == 320
json.dump(dict(total=len(tasks), keys=keys), open(OUT, 'w'), indent=1)
print('final_tasks.json:', len(keys), 'unique keys')
