"""Diagnostic: does opp_vel05's prediction carry DIRECTIONAL information the program can use?
Runs the exported sense (ref.py) over every held-out test row and reports, per output:
  Pearson corr(pred, true), sign-agreement rate, mae, and mae split by cam_duck_dist bucket.
"""
import json, math
import numpy as np
import duck_rl.sense.check as C
import duck_rl.sense.train as T
from duck_rl.sense.data import Data
from duck_rl.sense.ref import Sense as RefSense

D = Data(["sense-oppvel/train_a", "sense-oppvel/train_b"])
ns = T.load_label(open("sense-oppvel/label_opp_vel05.py").read(), "sense-oppvel/label_opp_vel05.py")
names, Y = T.run_label(ns, D, None, "own")
tr, va, te = T.split(D)
spec = json.load(open("sense-oppvel/opp_vel05.sense.json"))
blob = open("sense-oppvel/opp_vel05.sense.bin", "rb").read()
ref = RefSense(spec, np.frombuffer(blob, "<f4"))
body, cam = spec["inputs"]["body"], spec["inputs"]["cam"]
widths = [C.body_width(n) for n in body]
cur = D.current(body, cam)
# per-dir cam columns, concatenated in Data's row order (dirs stacked in order)
dist = np.concatenate([dd.cam[:, dd.cam_fields.index("cam_duck_dist")] for dd in D.dirs])

preds, trues, dists = [], [], []
for s in (s for s in D.seqs if te[s[0]]):
    ref.reset()
    for i in s:
        if math.isnan(Y[i, 0]):
            continue
        c = cur[i]
        bd, at = {}, 0
        for n, w in zip(body, widths):
            bd[n] = [float(x) for x in c[at:at + w]] if n in C.BODY_GROUPS else float(c[at])
            at += w
        p = ref.step(None, bd, {n: float(c[at + q]) for q, n in enumerate(cam)})
        preds.append(p)
        trues.append(Y[i])
        dists.append(dist[i])

P, Yv, Dv = np.asarray(preds), np.asarray(trues), np.asarray(dists)
print(f"rows {len(P)}")
for k, name in enumerate(names):
    p, y = P[:, k], Yv[:, k]
    corr = float(np.corrcoef(p, y)[0, 1])
    sign = float(np.mean(np.sign(p) == np.sign(y)))
    print(f"{name}: corr {corr:+.3f}  sign-agree {sign:.3f}  mae {np.abs(p-y).mean():.4f}")
print("\nmae by opponent distance bucket (opp_vx / opp_vy):")
bins = [(0, 0.5, "close <0.5"), (0.5, 1.0, "mid 0.5-1"), (1.0, 1.5, "far 1-1.5"), (1.5, 99, "very far >1.5")]
for lo, hi, lbl in bins:
    m = (Dv >= lo) & (Dv < hi)
    if m.sum() < 30:
        continue
    e = np.abs(P - Yv).mean(0)
    em = np.abs(P[m] - Yv[m]).mean(0)
    cs = np.corrcoef(P[m, 0], Yv[m, 0])[0, 1]
    print(f"  {lbl}: n {m.sum():5d}  vx mae {em[0]:.4f} (corr {cs:+.3f})  vy mae {em[1]:.4f}  [overall {e[0]:.4f}/{e[1]:.4f}]")
