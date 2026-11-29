import json, pathlib

TS = "2026-11-28T19:00:00Z"
SRC_K25 = {"kind": "REPOSITORY_FILE", "path": "kb/K25-windows-training-and-knob-sweep.md",
           "sha256": None, "verification": "UNVERIFIED"}
SRC_K26 = {"kind": "REPOSITORY_FILE", "path": "kb/K26-steps-chain-rebuilt-on-windows.md",
           "sha256": None, "verification": "UNVERIFIED"}
SRC_RUN = {"kind": "REPOSITORY_FILE", "path": ".work/CHAIN_RUN.md",
           "sha256": None, "verification": "UNVERIFIED"}

records = []
relations = []


def rec(i, t, label, data, refs=None):
    records.append({"id": i, "type": t, "schema_version": "0.1.0", "label": label,
                    "recorded_at": TS, "created_by": "agent", "origin": "NATIVE",
                    "source_refs": refs or [], "data": data})


def rel(f, r, t):
    relations.append({"from": f, "relation": r, "to": t})


# ---------------------------------------------------------------- 1. this session's attempts (never recorded)
# the zero-training knob sweep: saucer #4 -> #3 at submission
rec("ATT:saucer", "CompetitionAttempt", "Saucer attempt (zero-training knob sweep)",
    {"challenge": "saucer", "score": 55.699, "unit": "rpm", "rank": 3,
     "submitted_at": "2026-11-28T08:47:55Z",
     "note": "library move saucer-spinner@1 + our own script, command knobs vy -0.03/wz 0.05 -> vy -0.04/wz 0.03; won on all three local seed sets"},
    [SRC_K25])
rec("LB:saucer", "LeaderboardSnapshot", "Saucer LB (after the knob sweep)",
    {"challenge": "saucer", "observed_at": TS, "record_value": 59.33, "holder": "quacker-yyc",
     "our_value": 55.699, "our_position": 4, "of": 6,
     "note": "we were #3 at submission; @shpq (57.82) and @quacker-yyc (59.33, new record) moved ahead by the end of the session"},
    [SRC_K25])

# the six duel entries -- first time entered
DUELS = [
    ("cliff", "x6h24fbr1nwp", 1583, "cliff-climber@1, 64/64 finished, 2.873 s locally"),
    ("wobbly-raft", "wny491ansql4", 1408, "raft-holder@1, 0.766 pts/round (runner-up 0.711)"),
    ("sumo", "ts14q5a5vl9g", 1305, "base-crouch@2, 0.828 pts/round; placement match beat the Arena medium bot 4.5-1.5"),
    ("egg-run", "kmo043ekkpdo", 1123, "the official example program"),
    ("seesaw-race", "g2ijlly6japv", 967, "the official example program"),
    ("mamas-brood", "kxzr0o36ldca", 705, "the official example program"),
]
for name, entry_id, rating, note in DUELS:
    rec(f"ATT:{name}", "CompetitionAttempt", f"{name} duel entry (first entry)",
        {"challenge": name, "entry_id": entry_id, "score": rating, "unit": "rating",
         "submitted_at": "2026-11-28T08:31:00Z", "note": note},
        [SRC_K25])
    rec(f"LB:{name}", "LeaderboardSnapshot", f"{name} duel leaderboard",
        {"challenge": name, "observed_at": TS, "our_rating": rating, "holder": "topprism",
         "note": note},
        [SRC_K25])

rec("CLM:K26:02", "Claim", "Six duel challenges entered for the first time (zero training)",
    {"statement": "本会话首次进入全部 6 个 duel 赛事：cliff 1583 / wobbly-raft 1408 / sumo 1305 / egg-run 1123 / seesaw-race 967 / mamas-brood 705（rating）",
     "scope": "SCP:duels:v*",
     "evidence_level": "SUPPORTED",
     "limitations": "ratings move with the daily matches; the placement matches were against the Arena bot, not ranked players",
     "origin": "SELF_GENERATED", "form": "DECLARATIVE", "acquisition": "EXPERIENCE",
     "epistemic_status": "SUPPORTED"},
    [SRC_K25])
for name, _, _, _ in DUELS:
    rel(f"ATT:{name}", "SUPPORTS", "CLM:K26:02")
rel("ATT:saucer", "SUPPORTS", "CLM:K26:02")

# ---------------------------------------------------------------- 2. the conclusions this session overturned
# (discipline 3: a conclusion that gets overturned is not deleted -- add a CEX/REFUTES and a SUPERSEDES edge)
rec("CLM:K25:rate", "Claim", "The steps step-speed discount is 18.4x (superseded)",
    {"statement": "本机 steps 的步速折扣为 18.4×（据一次瞬时 1.4k sps 采样），据此 Steps 链需 567 Win-min，装不进预算",
     "scope": "SCP:steps:v4", "evidence_level": "FALSIFIED",
     "limitations": "superseded by CLM:K26:rate; kept because the error itself is the lesson",
     "origin": "SELF_GENERATED", "form": "DECLARATIVE", "acquisition": "EXPERIENCE",
     "epistemic_status": "REFUTED"},
    [SRC_K25])
rec("CEX:K26:rate", "Counterexample", "The 18.4x ratio was a polluted single sample",
    {"statement": "18.4× 来自被并发污染的单点瞬时采样；干净校准得 1.83 s/迭代（≈5.5×），且长跑 9.4 小时稳态 2.27–2.67 s/迭代无衰减",
     "refutes": "CLM:K25:rate",
     "evidence": ["scripts/rl/logs/steps_cal_cold.log", "scripts/rl/logs/steps_s2b_saturated.log",
                  ".work/chain_progress.json"]},
    [SRC_K26, SRC_RUN])
rel("CEX:K26:rate", "REFUTES", "CLM:K25:rate")

rec("CLM:K26:rate", "Claim", "Size a long run by the P90 floor rate, measured on the machine that will run it",
    {"statement": "长训的墙钟预算就是它的学习量预算；换算率必须用干净机器上实测的 P90 地板速率（本次 4.75 s/迭代）乘 1.05，而不是单点瞬时 sps、冷机校准值或日志尾部",
     "scope": "SCP:steps:v4", "evidence_level": "SUPPORTED",
     "limitations": "the floor rate is machine- and load-specific; re-measure per project",
     "origin": "SELF_GENERATED", "form": "DECLARATIVE", "acquisition": "EXPERIENCE",
     "epistemic_status": "SUPPORTED"},
    [SRC_K26])
rel("CLM:K26:rate", "SUPERSEDES", "CLM:K25:rate")

rec("CLM:K25:iowrite", "Claim", "Checkpoint write load is the main cause of the slowdown (superseded)",
    {"statement": "checkpoint 写盘是掉速主因（每 30 迭代写 5.3 MB，落到已用 95% 的盘上）",
     "scope": "SCP:steps:v4", "evidence_level": "FALSIFIED",
     "limitations": "superseded by CLM:K26:interference; kept because the error itself is the lesson",
     "origin": "SELF_GENERATED", "form": "DECLARATIVE", "acquisition": "EXPERIENCE",
     "epistemic_status": "REFUTED"},
    [SRC_K25])
rec("CEX:K26:iowrite", "Counterexample", "Write load amortises to nothing; agent interference dominates",
    {"statement": "5.3 MB/每 30 迭代 ≈ 0.06 MB/s，均摊不足 0.002 s/迭代；而同一台机器上只要 agent 一跑批量 eval，速率立刻 2.3–2.7 → 4.0…15.1 s/迭代，一停立刻回来",
     "refutes": "CLM:K25:iowrite",
     "evidence": [".work/omp_st_s2b.log", ".work/omp_st_s2c.log"]},
    [SRC_K26])
rel("CEX:K26:iowrite", "REFUTES", "CLM:K25:iowrite")

rec("CLM:K26:interference", "Claim", "On this box the agent's own evaluations are the dominant source of training slowdown",
    {"statement": "本机连续满载 9.4 小时稳态速率无衰减（s2b#2 2.67 s/iter、s2c 2.27 s/iter）；掉速由 agent 的并发 eval/sim 主导，已由运行时资源锁 hook 机制化拦截",
     "scope": "SCP:steps:v4", "evidence_level": "SUPPORTED",
     "limitations": "measured on this machine (i7-8750H 45W mobile); other hosts differ",
     "origin": "SELF_GENERATED", "form": "DECLARATIVE", "acquisition": "EXPERIENCE",
     "epistemic_status": "SUPPORTED"},
    [SRC_K26])
rel("CLM:K26:interference", "SUPERSEDES", "CLM:K25:iowrite")

rec("CLM:K26:select", "Claim", "Do not pick a checkpoint on the pool you report from",
    {"statement": "用 8-71 从候选里挑策略反而挑到比 kit 自己导出更差的策略（kit 导出 6.529，按 8-71 挑的三个最好是 6.563/6.606/6.632）；候选应取 kit 的导出（它在 seeds 100-115 上选），8-71 只用于排段次，8-39 才是纯盲测",
     "scope": "SCP:steps:v4", "evidence_level": "SUPPORTED",
     "limitations": "one stage measured (omp_st_s2, 41 candidates); the effect size may vary",
     "origin": "SELF_GENERATED", "form": "DECLARATIVE", "acquisition": "EXPERIENCE",
     "epistemic_status": "SUPPORTED"},
    [SRC_RUN])

rec("CLM:K26:budget", "Claim", "On a slow machine, spend the budget on the hypothesis, not on re-deriving known baselines",
    {"statement": "本轮 12 小时机时里只有 s2c 一段能产生新知识，t0/s2/s2b 三段只是重新推导已知的 5.71；复现基线是被迫的（Mac 的 .mlp.bin 不在仓里也下载不到），但此前没有把它写进契约，于是它看起来像普通训练计划。现已固化为契约第 8 条门禁：每段须声明 TEST_HYPOTHESIS / REPRODUCE_BASELINE，且假设段墙钟不得少于基线段",
     "scope": "SCP:steps:v4", "evidence_level": "SUPPORTED",
     "limitations": "a principle, not a measurement; it is enforced by scripts/rl/validate_budget.py R8",
     "origin": "SELF_GENERATED", "form": "DECLARATIVE", "acquisition": "EXPERIENCE",
     "epistemic_status": "SUPPORTED"},
    [SRC_K26, SRC_RUN])
rel("CLM:K26:budget", "SUPERSEDES", "CLM:K25:rate")

pathlib.Path(".work/kb_spec_session.json").write_text(
    json.dumps({"records": records, "relations": relations}, ensure_ascii=False, indent=1), encoding="utf-8")
print(f"  spec: {len(records)} records, {len(relations)} relations")
