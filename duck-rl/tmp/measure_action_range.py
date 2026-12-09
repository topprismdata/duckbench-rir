"""Roll out a checkpoint ONNX through the real steps env and report the natural action range (to pick a clip bound)."""
import sys, importlib.util, numpy as np, onnxruntime as ort
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO))
import train as T
from duck_rl.env import make_env

CKPT = "home/runs/steps_train_v8/ckpt-103751680.onnx"
SEEDS = [8, 15, 20, 27, 32, 39, 72, 99]
N_STEPS = 400  # ~8 episodes of 20s @50Hz

spec = importlib.util.spec_from_file_location("cfg", REPO / "configs/steps/aggressive1.0_hp090.py")
cfg_mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(cfg_mod)
challenge = T.config_challenge(cfg_mod, REPO / "configs/steps")
compiled = T.compile_program(challenge, T.resolve(cfg_mod.PROGRAM), REPO / "tmp" / f"prog-{challenge}.json")
env_cfg = T.env_config(cfg_mod, challenge, compiled)
env = make_env(env_cfg, 12345)

sess = ort.InferenceSession(str(CKPT))
obs, priv = env.reset()
amax = -1e9; amin = 1e9; abs_all = []
for i in range(N_STEPS):
    a = sess.run(None, {"obs": obs[None, :].astype(np.float32)})[0][0]
    amax = max(amax, a.max()); amin = min(amin, a.min())
    abs_all.append(abs(a))
    obs, priv, st, term, tout = env.step(a)
    if term or tout:
        obs, priv = env.reset()
a = np.asarray(abs_all)
print(f"CKPT {CKPT.split('/')[-1]}")
print(f"  action min/max: {amin:.3f} / {amax:.3f}")
print(f"  |action| p50/p90/p99/max: {np.percentile(a,50):.3f} / {np.percentile(a,90):.3f} / "
      f"{np.percentile(a,99):.3f} / {a.max():.3f}")
print(f"  frac |action|>1 / >2 / >5 / >10: "
      f"{(a>1).mean():.2f} / {(a>2).mean():.2f} / {(a>5).mean():.2f} / {(a>10).mean():.2f}")
