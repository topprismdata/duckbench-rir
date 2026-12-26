"""RLR3 C1: C0 control + carry-state initialization ONLY (DUCKBENCH_CARRY_INIT=2, set by the
launcher wrapper; duck_rl/duel.py flag-gated pre-join of 2 real duckling entities into the
learner's line — physically realizable via standard line-following, not a counter override).
Single factor vs C0 per P1-10 lineage. RLR3-PLAN-v3.2 section 6.2 C1."""
import importlib.util as _ilu
from pathlib import Path as _Path

_c0 = _Path(__file__).resolve().parent / "c0_control.py"
_spec = _ilu.spec_from_file_location("_c1_base", _c0)
_mod = _ilu.module_from_spec(_spec)
_spec.loader.exec_module(_mod)
for _k, _v in vars(_mod).items():
    if not _k.startswith("__"):
        globals()[_k] = _v
