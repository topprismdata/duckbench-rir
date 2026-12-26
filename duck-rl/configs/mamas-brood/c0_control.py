"""RLR3 C0 control (P2-V2-03 + P1-01 confound fix): formal1 ORIGINAL reward recipe, equal-budget
continuation, with R2's OPPONENT pool so C0-vs-R2 isolates the REWARD as the single delta.

Everything else verbatim from configs/mamas-brood/baseline.py (init/seed/minutes matched to RL-R2
at launch: --init formal1 ckpt-10002432 --seed 1301 --minutes 120). TS_EVAL identical (seeds
200-215). Owner authorized C-layer 2026-12-27; RLR3-PLAN-v3.2 section 6.2 C0."""
import importlib.util as _ilu
from pathlib import Path as _Path

_base = _Path(__file__).resolve().parent / "baseline.py"
_spec = _ilu.spec_from_file_location("_c0_base", _base)
_mod = _ilu.module_from_spec(_spec)
_spec.loader.exec_module(_mod)
for _k, _v in vars(_mod).items():
    if not _k.startswith("__"):
        globals()[_k] = _v

# single-delta control: opponent pool matches RL-R2 (reward stays baseline original)
OPPONENT = ["house:easy", "house:medium", "house:hard"]
