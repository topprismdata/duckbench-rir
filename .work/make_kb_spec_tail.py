import json, pathlib
TS = "2026-11-29T04:10:00Z"
K26 = {"kind": "REPOSITORY_FILE", "path": "kb/K26-steps-chain-rebuilt-on-windows.md",
       "sha256": None, "verification": "UNVERIFIED"}
RUN = {"kind": "REPOSITORY_FILE", "path": ".work/CHAIN_RUN.md",
       "sha256": None, "verification": "UNVERIFIED"}
records, relations = [], []
def rec(i, t, label, data, refs=None, origin="SELF_GENERATED"):
    records.append({"id": i, "type": t, "schema_version": "0.1.0", "label": label,
                    "recorded_at": TS, "created_by": "agent", "origin": origin,
                    "source_refs": refs if refs is not None else [K26], "data": data})
def rel(f, r, t): relations.append({"from": f, "relation": r, "to": t})

rec("ART:tail:s2c", "EvidenceArtifact", "the full seed distribution of the s2c policy (64 seeds)",
    {"path": ".work/gate_omp_st_s2c_8_71.json", "sha256": None, "verification": "UNVERIFIED"}, [K26])
rec("EV:tail:s2c", "EvaluationRun", "tail-risk evaluation of the submitted s2c policy",
    {"run_key": "omp_st_s2c", "evaluation_role": "TAIL_RISK_AUDIT", "sample_count": 64,
     "valid_count": 60, "execution_status": "COMPLETED",
     "tool": ".work/tail_risk_report.py (no best-half selection; the whole distribution is reported)"},
    [K26])
rec("RES:tail:s2c", "MetricResult", "the full distribution of the submitted policy, not its best half",
    {"value": 5.442, "unit": "s", "n_total": 64, "n_valid": 60,
     "verification_status": "VERIFIED",
     "metric_name": "median over ALL 64 seeds",
     "note": "the board shows the best-half mean (5.257); the full distribution is median 5.442, "
             "mean 7.023, p90 5.713, p95 30.0, max 30.0, and 4 of 64 seeds (6.2%) did not finish "
             "within the 30 s cap. The ranking metric discards the worst half."}, [K26])
rec("RES:tail:s2b", "MetricResult", "the same full distribution for the previous stage (s2b)",
    {"value": 6.019, "unit": "s", "n_total": 64, "n_valid": 55,
     "verification_status": "VERIFIED", "metric_name": "median over ALL 64 seeds",
     "note": "s2b: 9 of 64 seeds (14.1%) did not finish; median 6.019, p90 30.0. So the "
             "continuation improved the tail as well as the best half (6.2% vs 14.1% failures)."},
    [K26])
rel("EV:tail:s2c", "PRODUCES", "RES:tail:s2c")
rel("EV:tail:s2c", "DEPENDS_ON", "ART:tail:s2c")
rel("EV:tail:s2c", "PRODUCES", "RES:tail:s2b")
rel("RES:tail:s2b", "EVALUATED_ON", "EPR:local-8-71")
rel("RES:tail:s2c", "EVALUATED_ON", "EPR:local-8-71")
rel("RES:tail:s2c", "SUPPORTS", "CLM:K26:03")
rel("RES:tail:s2b", "SUPPORTS", "CLM:K26:03")
rec("CLM:K26:tail", "Claim",
    "the leaderboard's best-half metric hides that the submitted policy fails about 6% of seeds",
    {"statement": "我们提交的 s2c 策略在 64 个本地种子上有 4 个(6.2%)在 30 s 上限内没有完赛；"
                  "榜上显示的 5.234/5.257 是 best-half 口径，主动丢弃了最差的一半。"
                  "上一段 s2b 的失败率是 14.1%，所以续训不仅改善了 best-half，也改善了尾部——"
                  "但两个策略都不是'不会崩'的。",
     "scope": "SCP:steps:v4", "evidence_level": "SUPPORTED",
     "limitations": "64 个种子只能给出量级，真实失败概率未知；未完赛的种子在 CLI 口径下按 30 s 计，"
                    "不代表它们在真实评分下等价；本测量只覆盖本地种子池，不覆盖隐藏 24 个种子",
     "origin": "SELF_GENERATED", "form": "DECLARATIVE", "acquisition": "EXPERIENCE",
     "epistemic_status": "SUPPORTED",
     "why_it_matters": "a ranking metric is not a risk metric: 把 5.257 当作'这个策略总是 5.3 秒'是错的"},
    [K26, RUN])
rel("ART:tail:s2c", "SUPPORTS", "CLM:K26:tail")
rel("RES:tail:s2c", "SUPPORTS", "CLM:K26:tail")
pathlib.Path(".work/kb_spec_tail.json").write_text(
    json.dumps({"records": records, "relations": relations}, ensure_ascii=False, indent=1), encoding="utf-8")
print(f"  spec: {len(records)} records, {len(relations)} relations")
