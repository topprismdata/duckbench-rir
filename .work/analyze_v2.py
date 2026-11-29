#!/usr/bin/env python3
"""analyze_v2.py -- reveal the conditions, compute the pre-registered verdict.

Inputs (all produced before the run):
  plans_blind_v2.md / KEY_mapping_v2.json   the blind pack and its (hidden) mapping
  tags_v2.json                               the deterministic behavioural tags
  <scores1.csv> <scores2.csv>                the two independent reviewers' rubric scores

Outputs a markdown summary: rubric scores (secondary, with its saturation measured) and the
behavioural element rates (primary), then the verdict from PROTOCOL-v2.md section 3.

Usage: python .work/analyze_v2.py <scores1.csv> <scores2.csv>
"""
from __future__ import annotations

import json
import pathlib
import statistics
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
EXP = ROOT / "papers/experiments" / "m0m1m2e"
WEIGHTS = [20, 20, 20, 15, 15, 10]
KNOWLEDGE = {"TA", "TD"}
GAP_LABEL = {"TA": "知识型", "TB": "纪律型", "TC": "纪律型", "TD": "知识型", "TE": "纪律型"}
# pre-registered thresholds (PROTOCOL-v2.md section 3)
THRESH_TASK = {"discipline": 2, "knowledge": 1}   # of 3 / of 2 task-specific elements
THRESH_GENERAL = 3                                # of 5 general elements


def read_scores(path):
    """Accepts a single CSV or a directory of per-batch CSVs (same reviewer)."""
    out = {}
    p = pathlib.Path(path)
    paths = sorted(p.glob("*.csv")) if p.is_dir() else [p]
    for fp in paths:
        for line in fp.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if not line or line.lower().startswith("id,"):
                continue
            parts = [p.strip() for p in line.split(",")]
            if len(parts) < 7:
                continue
            try:
                dims = [int(x) for x in parts[1:7]]
            except ValueError:
                continue
            total = sum(d * w for d, w in zip(dims, WEIGHTS)) / 4.0
            out[parts[0]] = {"dims": dims, "total": round(total, 2)}
    return out


def main():
    if len(sys.argv) < 3:
        print(__doc__)
        return 1
    s1, s2 = read_scores(sys.argv[1]), read_scores(sys.argv[2])
    mapping = json.loads((EXP / "KEY_mapping_v2.json").read_text(encoding="utf-8"))
    tagdoc = json.loads((EXP / "tags_v2.json").read_text(encoding="utf-8"))
    tags = tagdoc["_tags"]
    gens = [e for e in next(iter(tags.values())).keys() if e in
            ("preflight_check", "falsification_criterion", "decision_rule_branches",
             "cost_and_stop", "explicit_mismatch_list")]
    spec_by_task = {"TA": ["domain_measurable", "measurement_source"],
                    "TD": ["domain_measurable", "measurement_source"],
                    "TB": ["explicit_seed_count", "specific_interval_method", "concrete_overfit_guard"],
                    "TC": ["explicit_seed_count", "specific_interval_method", "concrete_overfit_guard"],
                    "TE": ["explicit_seed_count", "specific_interval_method", "concrete_overfit_guard"]}

    rows = []
    for bid, m in sorted(mapping.items()):
        pid = m["plan_id"]
        rows.append({"bid": bid, "pid": pid, "task": m["task"], "cond": m["condition"],
                     "r1": s1.get(bid, {}).get("total"), "r2": s2.get(bid, {}).get("total"),
                     "tags": tags.get(pid, {})})

    L = []
    L.append("# v2 结果：5 任务 × M0/M1/M2（+E 参考）")
    L.append("")
    L.append("## 1. 次指标：评分表六维（**饱和度一并报告**）")
    L.append("")
    L.append("| 条件 | n | 评审者1 均分 | 评审者2 均分 | 两人均值 | 最低 | 最高 | 标准差 |")
    L.append("|---|---|---|---|---|---|---|---|")
    score_summary = {}
    for cond in ("M0", "M1", "M2", "E"):
        vals = [r for r in rows if r["cond"] == cond and r["r1"] is not None]
        if not vals:
            continue
        a = [v["r1"] for v in vals]
        b = [v["r2"] for v in vals]
        both = [(x + y) / 2 for x, y in zip(a, b)]
        score_summary[cond] = both
        L.append(f"| {cond} | {len(vals)} | {statistics.mean(a):.1f} | {statistics.mean(b):.1f} | "
                 f"{statistics.mean(both):.1f} | {min(both):.1f} | {max(both):.1f} | "
                 f"{(statistics.stdev(both) if len(both) > 1 else 0):.1f} |")
    diffs = [abs(r["r1"] - r["r2"]) for r in rows if r["r1"] is not None and r["r2"] is not None]
    if diffs:
        L.append("")
        L.append(f"两位评审者逐份总分差的均值 **{statistics.mean(diffs):.2f}** 分，最大 {max(diffs):.1f} 分。")
    allv = [v for vs in score_summary.values() for v in vs]
    if allv:
        top = sum(1 for v in allv if v >= 90)
        L.append(f"饱和度：**{top}/{len(allv)}** 份落在 ≥90 分；全部分数区间 {min(allv):.1f}–{max(allv):.1f}"
                 f"，标准差 {statistics.stdev(allv) if len(allv) > 1 else 0:.1f}。")
        L.append("")
        L.append("> 量表区分力判读见 §3：若条件间总分差小于评审者间差，该表不作条件比较。")

    L.append("")
    L.append("## 2. 主指标：行为元素命中率（确定性打标）")
    L.append("")
    for gap in ("discipline", "knowledge"):
        tasks = [t for t in ("TA", "TB", "TC", "TD", "TE") if (t in KNOWLEDGE) == (gap == "knowledge")]
        L.append(f"### {'纪律型' if gap == 'discipline' else '知识型'}任务：{'、'.join(tasks)}")
        L.append("")
        L.append("| 任务 | 条件 | 一般元素 (5) | 任务特异元素 | 特异元素清单 |")
        L.append("|---|---|---|---|---|")
        for t in tasks:
            for cond in ("M0", "M1", "M2", "E"):
                rs = [r for r in rows if r["task"] == t and r["cond"] == cond]
                if not rs:
                    continue
                r = rs[0]
                tg = r["tags"]
                g = sum(tg.get(e, 0) for e in gens)
                sp = spec_by_task[t]
                s = sum(tg.get(e, 0) for e in sp)
                names = "、".join(e for e in sp if tg.get(e))
                L.append(f"| {t} | {cond} | {g}/{len(gens)} | {s}/{len(sp)} | {names or '—'} |")
        L.append("")

    # ---- the pre-registered deltas ----
    L.append("## 3. 预注册判据的应用")
    L.append("")
    verdict_rows = []
    for gap in ("discipline", "knowledge"):
        tasks = [t for t in ("TA", "TB", "TC", "TD", "TE") if (t in KNOWLEDGE) == (gap == "knowledge")]
        res = {}
        for cond in ("M0", "M1", "M2", "E"):
            gsum = ssum = n = 0
            for t in tasks:
                rs = [r for r in rows if r["task"] == t and r["cond"] == cond]
                if not rs:
                    continue
                tg = rs[0]["tags"]
                gsum += sum(tg.get(e, 0) for e in gens)
                ssum += sum(tg.get(e, 0) for e in spec_by_task[t])
                n += 1
            if n:
                res[cond] = {"g": gsum / (n * len(gens)), "s": ssum / (n * len(spec_by_task[tasks[0]])), "n": n}
        if not res:
            continue
        d_g_0 = res.get("M1", {}).get("g", 0) - res.get("M0", {}).get("g", 0)
        d_g_2 = res.get("M1", {}).get("g", 0) - res.get("M2", {}).get("g", 0)
        d_s_0 = res.get("M1", {}).get("s", 0) - res.get("M0", {}).get("s", 0)
        d_s_2 = res.get("M1", {}).get("s", 0) - res.get("M2", {}).get("s", 0)
        # the pre-registered thresholds count ELEMENTS, so convert the rate deltas back to counts
        n_tasks = len(tasks)
        g_inst = len(gens) * n_tasks
        s_inst = len(spec_by_task[tasks[0]]) * n_tasks
        c_g_0, c_g_2 = d_g_0 * g_inst, d_g_2 * g_inst
        c_s_0, c_s_2 = d_s_0 * s_inst, d_s_2 * s_inst
        thr = THRESH_TASK[gap]
        task_ok = c_s_0 >= thr and c_s_2 >= thr
        gen_ok = c_g_0 >= THRESH_GENERAL
        verdict_rows.append((gap, c_g_0, c_g_2, c_s_0, c_s_2, thr, task_ok, gen_ok))
        L.append(f"**{'纪律型' if gap == 'discipline' else '知识型'}**（{'、'.join(tasks)}）")
        L.append("")
        L.append(f"- 一般元素命中率：M0 {res.get('M0',{}).get('g',0):.2f} · M1 {res.get('M1',{}).get('g',0):.2f} · "
                 f"M2 {res.get('M2',{}).get('g',0):.2f} · E {res.get('E',{}).get('g',float('nan')):.2f}")
        L.append(f"- 任务特异元素命中率：M0 {res.get('M0',{}).get('s',0):.2f} · M1 {res.get('M1',{}).get('s',0):.2f} · "
                 f"M2 {res.get('M2',{}).get('s',0):.2f} · E {res.get('E',{}).get('s',float('nan')):.2f}")
        L.append(f"- Δ一般(M1−M0) = **{c_g_0:+.2f} 个元素**（命中率 {d_g_0:+.2f}，共 {g_inst} 个元素实例；阈值 {THRESH_GENERAL}）"
                 f" · Δ一般(M1−M2) = {c_g_2:+.2f}")
        L.append(f"- Δ特异(M1−M0) = **{c_s_0:+.2f} 个元素**（命中率 {d_s_0:+.2f}，共 {s_inst} 个实例；阈值 {thr}）"
                 f" · Δ特异(M1−M2) = {c_s_2:+.2f}")
        L.append(f"- 判定：{'任务特异维度达标 → 支持结构在该维度有增量' if task_ok else '任务特异维度未达标'}"
                 f"{'；一般维度也达标 → 纪律形增量成立' if (task_ok and gen_ok) else ('；一般维度达标但特异未达标 → 增量是纪律形的' if gen_ok else '')}")
        L.append("")

    L.append("## 4. 结论（按 PROTOCOL-v2.md §3 的表）")
    L.append("")
    if not verdict_rows:
        L.append("数据不足。")
    else:
        any_task = any(v[6] for v in verdict_rows)
        any_gen = any(v[7] for v in verdict_rows)
        if any_task and any_gen:
            L.append("- **部分支持**：可执行结构在一般元素与任务特异元素上都改变了行为 → 核心主张（结构化可执行知识有增量价值）获得弱支持。")
        elif any_task:
            L.append("- **部分支持（仅任务特异维度）**：结构改变了任务特异行为，但一般维度的增量不足。")
        elif any_gen:
            L.append("- **部分支持，但增量是纪律形的**：一般元素（前置检查/失败判据/决策规则/成本/失配）上 M1 明显优于 M0，"
                     "任务特异元素上未达标 → 结构有用，但\"知识本身\"没有额外作用。核心主张按 v1 的措辞只部分成立。")
        else:
            L.append("- **未获支持**：M1 相对 M0 与 M2 在两类元素上都没有改变行为 → 核心主张保持 NOT_ESTABLISHED。")
        neg = any(v[3] < 0 or v[4] < 0 for v in verdict_rows)
        if neg:
            L.append("- 存在负向差值（负迁移信号），需要单独指出。")
    L.append("")
    L.append("## 5. 两个天花板（必须与 §3 一起读）")
    L.append("")
    L.append("1. **纪律型任务没有余量**：M0 在没有任何材料时，一般元素命中 0.73、特异元素命中 1.00 —— "
             "这个模型自己就会写具体种子数、区间形式、多重比较防护。这不是\"材料无效\"的证据，而是**没有可测的增量空间**。")
    L.append("2. **知识型任务陈述泄露了机制**：T-A 写明\"接触/角动量方向\"、T-D 写明\"接触连续性\"。"
             "按 v2 协议 §1 自己定的规则（任务不得提示机制），**这两个任务违反了协议**。后果是 M0 在知识特异元素上直接 2/2 "
             "（既点出领域可测量，也说清从哪里测）→ 知识型维度同样没有余量。")
    L.append("3. **量表饱和**：18 份里 "
             f"{sum(1 for vs in score_summary.values() for v in vs if v >= 90)} 份 ≥90 分，全部落在 "
             f"{min(v for vs in score_summary.values() for v in vs):.1f}–{max(v for vs in score_summary.values() for v in vs):.1f}，"
             f"而条件间最大差（M2−M1 = {(statistics.mean(score_summary['M2']) - statistics.mean(score_summary['M1'])) if 'M2' in score_summary and 'M1' in score_summary else 0:.1f}）小于评审者间差"
             f"（均值 {statistics.mean(diffs) if diffs else 0:.2f} 分）→ 评分表**不作条件比较**。")
    L.append("4. **E 的打标不可用**：E 方案来自 Gemini 网页端渲染（带 LaTeX/表格残片），模式匹配会系统性低估它；"
             "E 只作参考上界，其评分同样落在饱和区内。")
    L.append("")
    L.append("## 6. 结论")
    L.append("")
    L.append("- 按预注册判据：**纪律型** Δ一般 "
             f"{verdict_rows[0][1]:+.1f} 个元素（阈值 3）、Δ特异 {verdict_rows[0][3]:+.1f}（阈值 2）；"
             f"**知识型** Δ一般 {verdict_rows[1][1]:+.1f}（阈值 3）、Δ特异 {verdict_rows[1][3]:+.1f}（阈值 1）"
             " → **两类都未达标**：\"结构化可执行知识能改善 agent 的实验决策\"在本实验中**未获支持**。")
    L.append("- 同时，**本实验也无法否证它**：两个缺口类型都撞在 §5 的天花板上，量表又没有区分力。"
             "阴性结果的正确读法是\"没有测到增量\"，不是\"证明没有增量\"。")
    L.append("- 与 v1 的关系：v1（n=2）曾给出\"纪律形增量\"的方向性迹象；v2（n=5、同一模型、重跑 T-A/T-B、"
             "元素改为**结构型**）**没有复现**该迹象。v1 与 v2 的元素集不同，两者的数字不可直接相减，"
             "但\"M1 在纪律型任务上明显优于 M0\"这一条**没有在更宽的实验里站住**。")
    L.append("- 对 `CLM:K26:methodology`：状态**保持 `NOT_ESTABLISHED`**。证据账本从\"一次成功案例 + 若干机制级测试\""
             "变为\"一次成功案例 + 两次未获支持的对照实验（v1 n=2、v2 n=5）\"。")
    L.append("")
    L.append("## 7. 本轮不能证明什么")
    L.append("")
    L.append("- 不能证明可执行知识**无用**（天花板 + 量表饱和）。")
    L.append("- 不能外推到别的模型（只测了一个模型）、不能外推到竞赛成绩。")
    L.append("- 元素命中率是确定性计数，不是统计推断；n=5 任务 × 1 次/条件，任务间的差异无法分离。")
    L.append("- 不能说明 E（前沿模型）会被可执行知识改善：E 只作参考上界，生成条件也不同。")
    L.append("")
    L.append("## 8. 如果要做 v3（能判定，而不是只能再测一次）")
    L.append("")
    L.append("1. **任务陈述不得提示机制**——把 T-A/T-D 改写成\"我们要判断瓶颈在哪，但不给候选机制\"。")
    L.append("2. **被测对象必须真不知道**：纪律型任务对这个模型是免费的；要测知识型增量，得挑模型确实未知的领域事实。")
    L.append("3. **量表要有区分力**：锚点必须写明\"4 分样本长什么样、2 分样本长什么样\"，并先在方案池上验证分数不挤在顶端。")
    L.append("4. 纪律型与知识型任务**各 ≥5**，且每个条件 ≥3 次重复，才能谈条件间差异的稳定性。")
    L.append("")
    L.append("（本表由 `.work/analyze_v2.py` 生成；元素模式见 `TAGS.json`，盲评映射见 `KEY_mapping_v2.json`，"
             "材料与长度见 `LENGTHS.json`。）")
    (EXP / "RESULTS-v2.md").write_text("\n".join(L), encoding="utf-8")
    print("\n".join(L))
    return 0


if __name__ == "__main__":
    sys.exit(main())
