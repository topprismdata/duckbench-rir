"""External holdout QC: opp_vel05 on seeds NEVER in training data (200-201).

Training data was sense-oppvel/train_a (924-987) + train_b (988-1019), all vs house:medium.
diag_corr.py's test split holds out whole (challenge, seed) units inside that range; this
script additionally evaluates on seeds fully outside the collection range, so no range
coupling (same sim session / opponent schedule) can inflate the numbers.
Same metric set as diag_corr: corr, sign-agreement, mae, plus zero-prediction baseline lift.
"""
import json
import math

import numpy as np

import duck_rl.sense.check as C
import duck_rl.sense.train as T
from duck_rl.sense.data import Data
from duck_rl.sense.ref import Sense as RefSense

D = Data(["sense-oppvel/qc_ext"])
ns = T.load_label(open("sense-oppvel/label_opp_vel05.py").read(), "sense-oppvel/label_opp_vel05.py")
names, Y = T.run_label(ns, D, None, "own")
spec = json.load(open("sense-oppvel/opp_vel05.sense.json"))
blob = open("sense-oppvel/opp_vel05.sense.bin", "rb").read()
ref = RefSense(spec, np.frombuffer(blob, "<f4"))
body, cam = spec["inputs"]["body"], spec["inputs"]["cam"]
widths = [C.body_width(n) for n in body]
cur = D.current(body, cam)
dist = np.concatenate([dd.cam[:, dd.cam_fields.index("cam_duck_dist")] for dd in D.dirs])

preds, trues, dists = [], [], []
for s in D.seqs:
    ref.reset()
    for i in s:
        c = cur[i]
        bd, at = {}, 0
        for n, w in zip(body, widths):
            bd[n] = [float(x) for x in c[at:at + w]] if n in C.BODY_GROUPS else float(c[at])
            at += w
        if math.isnan(Y[i, 0]):
            p = ref.step(None, bd, {n: float(c[at + q]) for q, n in enumerate(cam)})
            continue
        p = ref.step(None, bd, {n: float(c[at + q]) for q, n in enumerate(cam)})
        preds.append(p)
        trues.append(Y[i])
        dists.append(dist[i])

P, Yv = np.asarray(preds), np.asarray(trues)
print(f"rows {len(P)} (seeds 200-201, outside training range 924-1019)")
for k, name in enumerate(names):
    p, y = P[:, k], Yv[:, k]
    corr = float(np.corrcoef(p, y)[0, 1])
    sign = float(np.mean(np.sign(p) == np.sign(y)))
    mae = float(np.abs(p - y).mean())
    zero = float(np.abs(y).mean())
    print(f"{name}: corr {corr:+.3f}  sign-agree {sign:.3f}  mae {mae:.4f}  zero-mae {zero:.4f}  lift {(1 - mae / zero) * 100:+.1f}%")
