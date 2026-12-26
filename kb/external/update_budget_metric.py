import json, pathlib, hashlib

p = pathlib.Path("kb/data/evaluations.jsonl")
rows = [json.loads(l) for l in p.read_text(encoding="utf-8").splitlines() if l.strip()]
led = pathlib.Path("duck-rl/budget-ledger.jsonl")
ledger = [json.loads(l) for l in led.read_text(encoding="utf-8").splitlines() if l.strip()]
exits = [r for r in ledger if r.get("end") == "exit"]
total = round(sum(r.get("seconds", 0) for r in exits) / 60, 2)
sha = hashlib.sha256(led.read_bytes()).hexdigest()

for r in rows:
    if r.get("id") == "RES:budget:overrun":
        d = r.setdefault("data", {})
        d["value"] = total
        d["n_total"] = len(exits)
        d["n_valid"] = len(exits)
        d["note"] = (f"累计训练机时 {total} min（{len(exits)} 条 exit 记录），上限 2050 min（用户 2026-11-29 裁决，"
                     f"DEC:K26-budget-raise）→ 余量 {round(2050 - total, 2)} min。原记录 2004.78 min / 155 条；"
                     f"合并 r31 分支后新增 r31_cal（1.81 min）。原 1717 上限时的超支 287.78 min 已按用户决定追认。")
        for sr in r.get("source_refs", []):
            if sr.get("path") == "duck-rl/budget-ledger.jsonl":
                sr["sha256"] = sha
        print(f"  RES:budget:overrun -> {total} min / {len(exits)} 条")

p.write_text("\n".join(json.dumps(r, ensure_ascii=False) for r in rows) + "\n", encoding="utf-8")

# the knowledge-side claim carries the same numbers
kp = pathlib.Path("kb/data/knowledge.jsonl")
krows = [json.loads(l) for l in kp.read_text(encoding="utf-8").splitlines() if l.strip()]
for r in krows:
    if r.get("id") == "CLM:K26:budget-overrun":
        d = r.setdefault("data", {})
        d["statement"] = (f"项目累计训练机时已超出原批准上限（台账 {total} min vs 上限 2050 min；此前在 1717 上限时超 "
                          f"287.78 min，现按用户决定把上限提到 2050 并追认已发生的部分，余量 "
                          f"{round(2050 - total, 2)} min）。超支来源不是 Steps 链本身（它用了已批余量的 96%），"
                          f"而是并发运行；契约层的缺口是**只校验单段计划、没有规则检查台账累计**，这一点仍未修。")
        for sr in r.get("source_refs", []):
            if sr.get("path") == "duck-rl/budget-ledger.jsonl":
                sr["sha256"] = sha
        print("  CLM:K26:budget-overrun 已更新")
kp.write_text("\n".join(json.dumps(r, ensure_ascii=False) for r in krows) + "\n", encoding="utf-8")
