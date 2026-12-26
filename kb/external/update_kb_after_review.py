import json, pathlib

NL = chr(10)
kp = pathlib.Path("kb/data/knowledge.jsonl")
rows = [json.loads(l) for l in kp.read_text(encoding="utf-8").splitlines() if l.strip()]
ep = pathlib.Path("kb/data/evaluations.jsonl")
erows = [json.loads(l) for l in ep.read_text(encoding="utf-8").splitlines() if l.strip()]

RES_NOTE = (
 "rubric means: M0 95.5 / M1 97.1 / M2 99.2 / E 90.4 -- 17/18 plans >= 90, so the rubric does NOT separate the "
 "conditions (the M2-M1 gap of 2.1 is smaller than the 2.43 mean reviewer gap) and is reported as a secondary, "
 "non-discriminating measure. PRIMARY metric (deterministic element tags): discipline-type tasks general elements "
 "M0 0.73 / M1 0.80 / M2 0.80 (delta M1-M0 = +1.0 elements, threshold 3); task-specific elements M0 1.00 / M1 0.89 "
 "/ M2 0.78 (delta -1.0, threshold 2). Knowledge-type tasks general elements M0 0.80 / M1 0.70 / M2 0.90 (delta "
 "-1.0, threshold 3); task-specific elements 1.00 / 1.00 / 1.00 (delta 0.0, threshold 1). NO pre-registered "
 "threshold met: no detectable increment of executable knowledge on plan behaviour. TWO CEILINGS: (a) "
 "discipline-type elements are free for this model (M0 hits them without any material); (b) the knowledge-type "
 "task statements name the mechanism (T-A says 'contact/angular momentum', T-D says 'contact continuity'), which "
 "violates PROTOCOL-v2.md section 1 and lets M0 hit both knowledge-specific elements -- so the knowledge-shape "
 "comparison has no headroom either. INSTRUMENT SENSITIVITY CHECK (added after the run): the same tagger applied to "
 "the six v1 plans reproduces the one difference v1's own tagging had established (Duel: M1 6 > M2 5 > M0 4 "
 "elements), so the tagger is not blind; its resolution is about 2 elements per task, and the v1 baseline sat at "
 "2-3/5 general elements where the v2 baseline sits at 3-5/5 -- the difference disappears on the side where the "
 "baseline got stronger. Positive control: the M1 materials themselves score 4-5/5 on the general elements and the "
 "M2 materials 0-2/5, so the tagger is not biased against M1. REVIEWER CORRECTION: reviewer 2 misattributed P03 "
 "and P05 to the wrong tasks in batch 1 (P03 is T-B, P05 is T-A) and re-scored both with the correct anchors; both "
 "totals stayed 95.00 (the dimension mix changed), so the condition means are unchanged but the per-dimension "
 "agreement is only meaningful after that correction. E was Gemini (CDP), not GPT as the protocol said -- a "
 "disclosed deviation that affects no pre-registered criterion, but makes the two rounds' E not comparable.")

EV_EXTRA = {
 "reviewer_attribution_correction": "reviewer 2 misattributed P03 (T-B) and P05 (T-A) to the wrong tasks in batch 1 "
                                    "and re-scored both with the correct anchors (totals unchanged at 95.00); the "
                                    "pre-correction rows are kept in .work/scores_r2_b1.csv, the corrected ones in "
                                    ".work/scores_r2_fix.csv",
 "instrument_sensitivity_check": "the same tagger separates the known v1 Duel difference (M1 6 > M2 5 > M0 4 "
                                 "elements) -- it is not blind; resolution about 2 elements per task",
 "e_condition_channel": "Gemini via CDP (gemini.google.com), not GPT as the frozen protocol stated -- disclosed "
                         "deviation; E never entered a pre-registered comparison, but v1's E (GPT) and v2's E are "
                         "not comparable",
}

for r in rows:
    if r.get("id") == "CLM:K26:knowledge-gap-v2":
        d = r.setdefault("data", {})
        d["statement"] = ("在 v2 实验（5 个任务 × M0/M1/M2 + 3 份前沿模型方案，18 份方案、2 位盲评、确定性行为打标）里，"
                           "**没有测到**结构化可执行知识对方案行为的增量：纪律型任务 Δ一般(M1−M0)=+1.0 个元素（阈值 3）、"
                           "Δ特异=−1.0（阈值 2）；知识型任务 Δ一般=−1.0（阈值 3）、Δ特异=0.0（阈值 1）。"
                           "但这**不能**读成\"可执行知识无用\"：纪律型元素对这个模型是免费的（M0 无材料即命中特异元素 3/3），"
                           "知识型任务陈述又写明了机制（T-A 写\"接触/角动量方向\"、T-D 写\"接触连续性\"，违反 v2 协议 §1），"
                           "两个缺口类型都没有可测余量；评分表同样饱和（18 份里 17 份 ≥90，条件间差小于评审者间差）。"
                           "**仪器灵敏度检验**显示打标器不是瞎的（它在 v1 已知的 Duel 差异上给出 M1 6 > M2 5 > M0 4，"
                           "分辨率约 2 个元素/任务），所以这里的读法是\"在这个基线高度上没有余量可测\"。")
        d["limitations"] = ("n=5 任务×1 次/条件且只测了一个模型；元素命中率是确定性计数不是统计推断；仪器分辨率约 "
                            "2 个元素/任务，低于此的差值不可读；任务与材料同源无法排除；E 方案来自 Gemini 渲染过的网页端"
                            "（且与协议写的 GPT 不符，已披露），打标不可比，只作参考；本轮不构成对\"可执行知识是否有用\"的否证，"
                            "只构成\"在有天花板的设置下测不到增量\"的证据")
    if r.get("id") == "ART:exp:m0m1m2e:v2":
        d = r.setdefault("data", {})
        contents = d.get("contents", [])
        d["contents"] = [c.replace("E_gpt_raw_v2.txt", "E_gemini_raw_v2.txt") for c in contents]
        d["contents"] += ["plans/E_gemini_raw_v2.txt (the raw frontier-model answer; Gemini, not GPT)",
                           "E_question_v2.txt (the question that was sent)",
                           ".work/scores_r2_fix.csv (two plans re-scored after a reviewer task-attribution error)",
                           ".work/citation_verification_2026-11-29.json (the standing citation gate's run on the "
                           "four absorbed citations)"]
for r in erows:
    if r.get("id") == "RES:exp:m0m1m2e:v2":
        r.setdefault("data", {})["note"] = RES_NOTE
    if r.get("id") == "EV:exp:m0m1m2e:v2":
        r.setdefault("data", {}).update(EV_EXTRA)

kp.write_text(NL.join(json.dumps(r, ensure_ascii=False) for r in rows) + NL, encoding="utf-8")
ep.write_text(NL.join(json.dumps(r, ensure_ascii=False) for r in erows) + NL, encoding="utf-8")
print("  KB 记录已更新（CLM:K26:knowledge-gap-v2 / ART / EV / RES）")
