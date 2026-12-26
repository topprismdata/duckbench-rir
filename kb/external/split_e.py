"""Split the Gemini answer into the three E plans (T-C / T-D / T-E).

The answer is one reply with three labelled sections. This writes each section to
plans_v2/P_T{x}_E.md so the E condition enters the blind pack like every other plan.

Usage: python .work/split_e.py [answer_file]
"""
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
ANS = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / ".work" / "gem_answer.txt"
OUT = ROOT / "papers" / "experiments" / "m0m1m2e" / "plans_v2"

text = ANS.read_text(encoding="utf-8")
# normalise the label variants Gemini may produce
text = re.sub(r"[【\[]\s*T[-‐–—]?([CDE])\s*[】\]]", r"【T-\1】", text)

marks = []
for m in re.finditer(r"【T-([CDE])】", text):
    # a section header starts a line; the in-text cross references ("需结合【T-E】…") do not
    head = text[:m.start()].rstrip(" \t")
    if head == "" or head.endswith("\n"):
        marks.append((m.start(), m.group(1)))
if len(marks) != 3:
    print(f"  [split_e] 期望 3 个行首标记，实际找到 {len(marks)}: {[m[1] for m in marks]}")
    sys.exit(1)

out = {}
for i, (pos, key) in enumerate(marks):
    end = marks[i + 1][0] if i + 1 < len(marks) else len(text)
    body = text[pos + len("【T-" + key + "】"):end].strip()
    # drop the section label itself if it repeats at the start
    body = re.sub(r"^T[-‐–—]?%s\s*[:：]?\s*" % key, "", body).strip()
    out[key] = body

for key in ("C", "D", "E"):
    p = OUT / f"P_T{key}_E.md"
    p.write_text(out[key], encoding="utf-8")
    print(f"  {p.name}: {len(out[key])} chars")
print("  [split_e] ok")
