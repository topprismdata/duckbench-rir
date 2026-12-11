"""G0 zero-training clone-equivalence replay config (spec §2, §4).

Not a training config: used only by tools/g0_record.py to build the SAME env the
kit builds, with the program under test. PROGRAM is overridden on the command line
(C-strict or C-stock); TRAINED_NODE names a node that exists in both programs so
env_config can resolve the policy node. Reward and knobs are irrelevant here —
no learner runs — but they are copied from sn_chain.py so the env construction is
identical to the one the in-loop TS eval uses.
"""
CHALLENGE = "sprint"
PROGRAM = "programs/sprint-phase3.json"
TRAINED_NODE = "drive"
WARM_START = "alpha_walking"
WARM_MLP = "submissions/r45_sprint_hinge/policy.mlp.json"
RUN_PROGRAM = True   # env runs the whole duckscript (env.py program mode; needs start=spawn)
ENV = dict(start="spawn", fall="tilt45", end_on_finish=True, act_rand=False)
RACE_S = 30.0
REWARD_PARAMS = dict(w_metric=2.0, w_prog=3.0, w_finish=5.0, w_time=0.5, fall_pen=2.0, w_head=0.5, w_smooth=0.1)
