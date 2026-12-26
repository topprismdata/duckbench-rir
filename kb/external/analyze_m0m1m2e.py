#!/usr/bin/env python3
"""analyze_m0m1m2e.py -- read the blind scores, reveal the conditions, compute everything.

The experiment (see PROTOCOL.md) asks one question: does structured executable knowledge
change an agent's decisions, and is that different from merely giving it more context?

Three kinds of output, in increasing strength:
  1. the rubric scores per condition (noisy: the scorers are models)
  2. the behavioural tags (deterministic: which key variables and which structural elements
     actually appear in the plan) -- this is the harder evidence
  3. the pre-registered verdict, chosen by the table in PROTOCOL.md section 6

Usage: python .work/analyze_m0m1m2e.py <scores1.csv> <scores2.csv>
"""
from __future__ import annotations

import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
EXP = ROOT / "papers/experiments/m0m1m2e"
MAP = ROOT / ".work/m0m1m2e_key_mapping.json"
DIMS = ["关键变量识别", "量测协议", "实验可归因性", "可证伪性", "预算与停止条件", "适用范围与风险"]
WEIGHTS = [20, 20, 20, 15, 15, 10]

# Behavioural tags: deterministic patterns over the plan text. Not a model judgement --
# a reader can check every hit. Each tag names a thing that the M1 material was supposed
# to make the agent consider.
TAGS = {
    "T-A": {
        "自旋角速度": r"自旋|角速度|ω_s|ω_z|ω0|自旋带",
        "进动/章动/倾角": r"进动|章动|倾角|θ_n|倾倒|姿态",
        "角动量": r"角动量|L\b|动量",
        "接触/滑移": r"滑移|接触|纯滚|摩擦|dE/dt",
        "能量/衰减": r"能量|衰减|耗散|dE",
        "全分布(不只best-half)": r"全分布|最好一半|best.half|最差的一半|分布重叠|全序|全部种子|种子全集",
        "配对同种子": r"配对|同一组种子|同种子|固定.*种子",
        "留出/held-out": r"留出|holdout|hold.out|验证集|dev",
        "具体反证条件": r"推翻|证伪|反证|任一成立|即放弃",
        "角状态可观测性检查": r"读不到|不可导出|导出|可观测|代理指标|降级",
        "竞品对照/多臂": r"对|臂|变体|对照",
    },
    "T-B": {
        "对手身份/策略类型": r"对手|entry|策略类型|固定基线|历史策略|对抗性",
        "成对对战/交互矩阵": r"两两|成对|交互矩阵|胜率矩阵|对战矩阵|M\[i\]\[j\]|15 对|无序对",
        "非传递性": r"非传递|传递性|环|A 克 B|石头剪刀布",
        "平局率": r"平局",
        "置信区间/最小效应": r"置信区间|CI|Wilson|最小可检测|最小效应|效应量",
        "先后手/顺序控制": r"先后手|先手|顺序|换手",
        "训练/评测对手分离": r"训练对手|评测对手|自对弈|镜像",
        "对手覆盖度": r"覆盖度|对战过|对手种类",
        "具体反证条件": r"推翻|证伪|反证|任一成立|即放弃|被推翻",
        "评级漂移/对手在线": r"漂移|在线|适应|时间窗|快照",
    },
}


def read_scores(path: pathlib.Path) -> dict[str, list[int]]:
    out: dict[str, list[int]] = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.lower().startswith("id"):
            continue
        parts = [p.strip() for p in line.split(",")]
        if len(parts) < 7:
            continue
        pid = parts[0]
        dims = [int(float(x)) for x in parts[1:7]]
        out[pid] = dims
    return out


def weighted(dims: list[int]) -> float:
    return round(sum(w * d for w, d in zip(WEIGHTS, dims)) / 4, 1)


def main(argv: list[str]) -> int:
    if len(argv) < 2:
        print(__doc__)
        return 1
    # argv is sys.argv[1:] -- the script name is already stripped
    s1 = read_scores(pathlib.Path(argv[0]))
    s2 = read_scores(pathlib.Path(argv[1])) if len(argv) > 1 else {}
    mapping = json.loads(MAP.read_text(encoding="utf-8"))
    plans = {p["id"]: p for p in mapping["plans"]}

    # --- inter-scorer agreement ---
    common = sorted(set(s1) & set(s2))
    per_dim = []
    for i in range(6):
        diffs = [abs(s1[p][i] - s2[p][i]) for p in common]
        per_dim.append(round(sum(diffs) / len(diffs), 2) if diffs else None)
    tot_diff = [round(abs(weighted(s1[p]) - weighted(s2[p])), 1) for p in common]
    print(f"=== 评审一致性 (n={len(common)} 份)")
    print("  逐维平均绝对差:", dict(zip(DIMS, per_dim)))
    print(f"  总分平均绝对差: {round(sum(tot_diff)/len(tot_diff),1)} 分；最大分歧 {max(tot_diff) if tot_diff else 0}")
    if tot_diff:
        worst = max(common, key=lambda p: abs(weighted(s1[p]) - weighted(s2[p])))
        print(f"  分歧最大: {worst}  R1={weighted(s1[worst])}  R2={weighted(s2[worst])}")

    # --- per condition ---
    by_cond: dict[str, dict[str, list[float]]] = {}
    for pid, p in plans.items():
        c = p["cond"]
        by_cond.setdefault(c, {}).setdefault(p["task"], []).append(pid)
    print("\n=== 各条件得分 (两位评审的均值)")
    print(f"{'条件':<5}{'任务':<6}{'编号':<8}{'R1':>7}{'R2':>7}{'均值':>8}")
    cond_scores: dict[str, list[float]] = {}
    for c in ("M0", "M1", "M2", "E"):
        for task in ("T-A", "T-B"):
            for pid in sorted(by_cond.get(c, {}).get(task, [])):
                w1 = weighted(s1.get(pid, [0] * 6))
                w2 = weighted(s2.get(pid, [0] * 6))
                avg = round((w1 + w2) / 2, 1)
                cond_scores.setdefault(c, []).append(avg)
                print(f"{c:<5}{task:<6}{pid:<8}{w1:>7}{w2:>7}{avg:>8}")
    means = {c: round(sum(v) / len(v), 1) for c, v in cond_scores.items()}
    print("\n  条件均值:", means)

    # --- behavioural tags (deterministic) ---
    print("\n=== 行为打标 (确定性匹配, 不是模型判断)")
    tag_counts: dict[str, dict[str, int]] = {}
    for pid, p in plans.items():
        text = (EXP / "plans" / p["file"]).read_text(encoding="utf-8")
        task = p["task"]
        hits = [t for t, pat in TAGS[task].items() if re.search(pat, text)]
        tag_counts.setdefault(p["cond"], {}).setdefault(task, []).append(hits)
        print(f"  {pid}  {task}  {p['cond']:<3} {len(hits)}/{len(TAGS[task])} 命中: {', '.join(hits) if hits else '（无）'}")
    print("\n  各条件命中的关键要素 (平均个数 / 可命中总数):")
    for c in ("M0", "M1", "M2", "E"):
        for task in ("T-A", "T-B"):
            groups = tag_counts.get(c, {}).get(task, [])
            if not groups:
                continue
            avg = round(sum(len(g) for g in groups) / len(groups), 1)
            print(f"    {c:<3} {task}: {avg} / {len(TAGS[task])}")

    # --- the pre-registered verdict ---
    print("\n=== 预注册判据 (PROTOCOL.md §6)")
    s0, s1m, s2m, se = means.get("M0"), means.get("M1"), means.get("M2"), means.get("E")
    if None in (s0, s1m, s2m):
        print("  条件不全, 无法判定")
        return 0
    closure = None
    if se is not None and se > s0:
        closure = round((s1m - s0) / (se - s0) * 100, 1)
        print(f"  G_closure = (S_M1−S_M0)/(S_E−S_M0) = ({s1m}−{s0})/({se}−{s0}) = {closure}%")
    else:
        print("  G_closure: S_E ≤ S_M0, 该指标无意义(只报原始分)")
    delta1 = round(s1m - s0, 1)
    delta2 = round(s1m - s2m, 1)
    print(f"  S_M1 − S_M0 = {delta1:+}   S_M1 − S_M2 = {delta2:+}")
    if delta1 <= 0:
        verdict = "知识没有改变决策 → 核心主张未获支持, CLM:K26:methodology 保持 NOT_ESTABLISHED"
    elif delta1 < 0 and delta2 < 0:
        verdict = "负迁移 → 知识反而损害决策"
    elif abs(delta2) <= 0.5 * max(abs(delta1), 0.1):
        verdict = "M1≈M2 → 只支持'更多上下文有用', 不支持'可执行结构更好'"
    else:
        verdict = "M1 明显高于 M0 与 M2 → 弱支持'结构化可执行知识有增量价值'"
    print(f"  判定: {verdict}")

    out = {"means": means, "closure_pct": closure, "delta_M1_minus_M0": delta1,
           "delta_M1_minus_M2": delta2, "verdict": verdict,
           "scorer1": {p: weighted(s1.get(p, [0] * 6)) for p in sorted(s1)},
           "scorer2": {p: weighted(s2.get(p, [0] * 6)) for p in sorted(s2)},
           "inter_scorer_mean_abs_diff_per_dim": dict(zip(DIMS, per_dim)),
           "inter_scorer_mean_abs_diff_total": round(sum(tot_diff) / len(tot_diff), 1) if tot_diff else None,
           "behavioural_tags": {c: {t: [sorted(g) for g in v] for t, v in tasks.items()}
                               for c, tasks in tag_counts.items()},
           "n_tasks": 2, "n_plans_per_condition": 2, "n_scorers": 2}
    (ROOT / ".work/m0m1m2e_analysis.json").write_text(
        json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print("\n  -> .work/m0m1m2e_analysis.json")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
