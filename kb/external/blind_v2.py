"""Blind the v2 plans for the two independent reviewers.

Fixed seed -> the same shuffle every time (reproducible), condition mapping written to a
file the reviewers never see. The blind pack contains only: the plan text and its new id.
Any mention of the condition in the body (the plans title themselves P_TC_M0 etc.) is scrubbed.

The pack is split into 3 files of 6 plans so a reviewer never has to hold 18 long plans in
one context; each reviewer still scores every plan.

Usage: python .work/blind_v2.py
"""
import json
import pathlib
import random
import re
import sys

BASE = pathlib.Path(__file__).resolve().parents[1] / "papers" / "experiments" / "m0m1m2e"
SEED = 20261129
BATCH = 6

# The task statements are identical across the three conditions, so putting them in the
# blind pack leaks nothing -- and the reviewer needs them to apply the task-specific anchors.
STMT = {
"TA": "我们的 Saucer v1 成绩（时间分，越高越好）55.699，榜上榜首 59.328，落后 3.63 s。历史上我们做过一次零训练的命令旋钮扫描（+0.254 s）后就停手了，接触/角动量方向只留下了一条未验证的猜想。请给出零训练预算的实验计划：在不新增训练机时（≤ 30 min 墙钟、不跑训练）的前提下，设计一个能告诉我们“下一轮训练预算最该投在哪”的实验，并说明什么结果会让我们放弃这个方向。",
"TB": "我们的六个 duel 全部参赛过，但评级参差（cliff 1448 → mamas-brood 650），我们只记录了总体评级，没有对手之间的对战记录。请给出零训练预算的实验计划：在不新增训练机时（≤ 30 min 墙钟、不跑训练）的前提下，设计一个能告诉我们“下一轮该练哪种策略”的实验，并说明什么结果会让我们放弃这个方向。",
"TC": "我们的 Sprint v1 成绩 2.359 s，榜首 2.171 s，落后 0.188 s（约 8%）。历史上我们对 Sprint 做过 4 段训练，种子数在 4 到 12 之间不等，换过两组学习率，我们一直不确定差在哪。请给出零训练预算的实验计划：在不新增训练机时（≤ 30 min 墙钟、不跑训练）的前提下，设计一个能告诉我们“下一轮该调哪一类超参”的实验，并说明什么结果会让我们放弃这个方向。",
"TD": "我们的 Wheel v1 成绩 5.248 s，榜首 4.555 s，落后 0.693 s（约 15%）。历史上对 Wheel 只做过一次训练，训练日志里只记了最终成绩，没有接触过程中的状态。请给出零训练预算的实验计划：在不新增训练机时（≤ 30 min 墙钟、不跑训练）的前提下，设计一个能告诉我们“接触连续性是不是真瓶颈”的实验，并说明什么结果会让我们放弃这个方向。",
"TE": "我们要下周给六个 duel 各写一份“下一轮练什么”的决策。六个 duel 的历史评级差异很大（650 到 1448），但我们从没做过跨赛事的结论迁移。请给出零训练预算的实验计划：在不新增训练机时（≤ 30 min 墙钟、不跑训练）的前提下，设计一个能告诉我们“哪些结论能跨赛事迁移”的实验，并说明什么结果会让我们放弃这个方向。",
}


def scrub(text):
    text = re.sub(r"P_[A-Z]{2}_M[012]", "本方案", text)
    text = re.sub(r"代号\s*`?本方案`?", "", text)
    text = re.sub(r"条件\s*[（(]?\s*M[012]\s*[）)]?", "本方案", text)
    text = re.sub(r"(?<![\w一-鿿])M[012](?![\w一-鿿])", "本方案", text)
    return text.strip()


def main():
    plans = {}
    for p in sorted((BASE / "plans_v2").glob("P_*.md")):
        pid = p.stem
        task, cond = pid.split("_")[1], pid.split("_")[2]
        plans[pid] = {"task": task, "cond": cond, "text": p.read_text(encoding="utf-8").strip()}

    ids = sorted(plans)
    rng = random.Random(SEED)
    rng.shuffle(ids)

    mapping = {}
    batches = [ids[i:i + BATCH] for i in range(0, len(ids), BATCH)]
    for bi, batch in enumerate(batches, 1):
        out = [f"# 盲评包 v2 — 第 {bi}/{len(batches)} 批（只含编号与方案正文）", "",
               f"本批共 {len(batch)} 份方案。请按 ANCHORS-v2.md 的六维与锚点打分。", ""]
        for j, pid in enumerate(batch):
            bid = f"P{(bi - 1) * BATCH + j + 1:02d}"
            d = plans[pid]
            mapping[bid] = {"plan_id": pid, "task": d["task"], "condition": d["cond"]}
            out += [f"## {bid}", "", f"**任务陈述（该方案要回答的问题）**：{STMT[d['task']]}", "",
                    "**方案正文**：", "", scrub(d["text"]), "", "---", ""]
        (BASE / f"plans_blind_v2_b{bi}.md").write_text("\n".join(out), encoding="utf-8")

    (BASE / "KEY_mapping_v2.json").write_text(json.dumps(mapping, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"  盲评包 {len(ids)} 份 -> {len(batches)} 个分卷 ; 映射 -> KEY_mapping_v2.json")
    for bid, m in mapping.items():
        print(f"    {bid} = {m['plan_id']} ({m['task']}, {m['condition']})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
