#!/usr/bin/env python3
"""r37_wheel_chain select-best 扫描（稳健资格门版）。

纪律（P0-FREEZE v0.2.5 §6.5 + E0 教训 + 2026-12-08 咨询补则）:
  - 资格门: finished == n == 16（全 seeds 完成，无 DNF）。
  - 禁止盲选 last.pt / policy.onnx——只有过了资格门的候选才可提交。
  - 排序: 沿用 kit 的 rank_key（wheel 方向 lower，rank_key[0] = -result，越大越好）。
  - **ev# 是 ts_eval.jsonl 的评测行序号（0 起），不是链阶段**；链阶段以 log.jsonl 为准。
  - **诚实规则**: 冠军若为早期/pre-chain ckpt（steps ≤ 500k），或不优于基线
    r17_w741 = 5.32（16/16），按"链未产出稳健改进"如实上报，
    勿把基线等价物当成果静默提交。
  - 本脚本只读，不触发任何 eval。用法:
      python select_best_scan.py <run_dir> [--top N]
"""
import json
import sys
from pathlib import Path

BASELINE_RESULT = 5.32   # r17_w741 官方 best（16/16），wheel 方向 lower
EARLY_STEPS = 500_000    # ≤ 此步数视为 pre-chain/早期 ckpt


def main() -> int:
    run_dir = Path(sys.argv[1])
    top = 10
    if "--top" in sys.argv:
        top = int(sys.argv[sys.argv.index("--top") + 1])
    log = run_dir / "ts_eval.jsonl"
    if not log.exists():
        print(f"MISSING {log}")
        return 1

    rows = [json.loads(l) for l in log.open() if l.strip()]
    if not rows:
        print("EMPTY ts_eval.jsonl")
        return 1

    eligible, ineligible = [], []
    for i, r in enumerate(rows):
        rec = {
            "ev": i,  # ts_eval 评测行序号，非链阶段
            "onnx": Path(r["onnx"]).name,
            "steps": r.get("steps"),
            "result": r.get("result"),
            "mean": r.get("mean"),
            "worst": r.get("worst"),
            "finished": r.get("finished"),
            "n": r.get("n"),
            "rank_key": r.get("rank_key"),
        }
        ok = r.get("finished") == 16 and r.get("n") == 16
        (eligible if ok else ineligible).append(rec)

    print(f"total eval rows: {len(rows)}  eligible(16/16): {len(eligible)}  ineligible: {len(ineligible)}")
    if ineligible:
        bad = {}
        for r in ineligible:
            bad.setdefault((r["steps"], r["finished"], r["n"]), 0)
            bad[(r["steps"], r["finished"], r["n"])] += 1
        print("ineligible (steps, finished, n) counts:", dict(list(bad.items())[:10]))

    # 按 steps 去重（每 ckpt 取最后一条），再按 rank_key[0] 降序
    by_steps: dict[int, dict] = {}
    for r in eligible:
        by_steps[r["steps"]] = r
    ranked = sorted(by_steps.values(), key=lambda r: (r["rank_key"] or [-1e9])[0], reverse=True)

    print(f"\nTOP {min(top, len(ranked))} eligible candidates (wheel: lower is better; ev# = eval row, NOT chain stage):")
    hdr = f"{'rank':>4} {'ev#':>4} {'steps':>10} {'result':>8} {'mean':>8} {'worst':>8} {'fin':>6} ckpt"
    print(hdr)
    for i, r in enumerate(ranked[:top], 1):
        print(f"{i:>4} {r['ev']:>4} {r['steps']:>10} {r['result']:>8.4f} {r['mean']:>8.4f} "
              f"{r['worst']:>8.4f} {r['finished']:>3}/{r['n']} {r['onnx']}")

    if ranked:
        champ = ranked[0]
        delta = champ["result"] - BASELINE_RESULT
        early = champ["steps"] <= EARLY_STEPS
        better = delta < 0
        print(f"\nSCAN CHAMPION: {champ['onnx']} steps={champ['steps']} result={champ['result']} "
              f"({champ['finished']}/{champ['n']} finished)")
        print(f"vs baseline r17_w741 {BASELINE_RESULT}: delta={delta:+.4f} -> "
              f"{'IMPROVED' if better else 'NOT BETTER THAN BASELINE'}")
        if early:
            print(f"FLAG: EARLY/pre-chain ckpt (steps={champ['steps']} <= {EARLY_STEPS}) — baseline-equivalent risk")
        if not better or early:
            print("HONEST RULE: 链未产出稳健改进——如实上报，勿静默提交基线等价物")
        pt = champ["onnx"].replace(".onnx", ".pt")
        pt_path = run_dir / pt
        print(f"ckpt.pt path: {pt_path} exists={pt_path.exists()}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
