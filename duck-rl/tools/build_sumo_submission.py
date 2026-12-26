#!/usr/bin/env python3
"""Build a complete duck-strategy/1 candidate artifact: variant program + M1 policy (SUMO_P1_PLAN_v1.1.md §6, R4-01).

Unified entry (R4-01): S0 and every candidate are evaluated through --submission on complete artifacts, never a
mixed --program+--policy entry. The policy (policy.mlp.json/.bin) is reused byte-identical from the source
submission (r35_sumo_m1); only program.json changes plus a provenance `notes` line.

Usage:
  tools/build_sumo_submission.py --variant t3
  tools/build_sumo_submission.py --variant t3 --policy-dir submissions/r35_sumo_m1 --out candidates/cand-t3

Output dir (default candidates/cand-<variant>): program.json, policy.mlp.json, policy.mlp.bin,
submission.json, SHA256SUMS. Official submissions stay in submissions/ (K54: <=3 official submits).
"""
import argparse, hashlib, json, shutil, sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_POLICY = ROOT / "submissions/r35_sumo_m1"

def sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--variant", help="variant key: t1|t2|t3|t4|no-push (reads programs/sumo-<variant>.json)")
    ap.add_argument("--program", help="explicit program.json path (overrides --variant)")
    ap.add_argument("--policy-dir", default=str(DEFAULT_POLICY))
    ap.add_argument("--out", help="output dir (default candidates/cand-<variant>)")
    a = ap.parse_args()

    if bool(a.variant) == bool(a.program):
        ap.error("give exactly one of --variant / --program")
    if a.variant:
        prog_path = ROOT / "programs" / f"sumo-{a.variant}.json"
        tag = a.variant
    else:
        prog_path = Path(a.program).resolve()
        tag = prog_path.stem
    if not prog_path.exists():
        sys.exit(f"program not found: {prog_path}")

    policy_dir = Path(a.policy_dir).resolve()
    src_sub = json.loads((policy_dir / "submission.json").read_text())
    assert src_sub["format"] == "duck-strategy/1", f"policy source is not duck-strategy/1: {src_sub['format']}"
    for f in ("policy.mlp.json", "policy.mlp.bin"):
        if not (policy_dir / f).exists():
            sys.exit(f"policy file missing: {policy_dir / f}")

    out = Path(a.out).resolve() if a.out else ROOT / "candidates" / f"cand-{tag}"
    if out.exists():
        sys.exit(f"refusing to overwrite existing dir: {out} (delete it first)")
    out.mkdir(parents=True)

    # 1. program + policy bytes
    shutil.copy2(prog_path, out / "program.json")
    shutil.copy2(policy_dir / "policy.mlp.json", out / "policy.mlp.json")
    shutil.copy2(policy_dir / "policy.mlp.bin", out / "policy.mlp.bin")

    # 2. submission.json: M1's, notes replaced with candidate provenance; everything else byte-equivalent
    prog_sha = sha(out / "program.json")
    pol_json_sha = sha(out / "policy.mlp.json")
    pol_bin_sha = sha(out / "policy.mlp.bin")
    sub = json.loads(json.dumps(src_sub))  # deep copy
    sub["notes"] = (f"P1.1 candidate {tag}: programs/sumo-{tag}.json on {policy_dir.name} policy (unchanged); "
                    f"program sha256:{prog_sha[:16]}; policy.mlp.json sha256:{pol_json_sha[:16]}; "
                    f"policy.mlp.bin sha256:{pol_bin_sha[:16]}; built {date.today().isoformat()} "
                    f"(GPT P1 ruling 2026-12-08, SUMO_P1_PLAN_v1.1)")
    (out / "submission.json").write_text(json.dumps(sub, indent=1) + "\n")

    # 3. structural check: policy-bound nodes exist in the program; pins carried over unchanged
    prog = json.loads((out / "program.json").read_text())
    for m in sub["moves"]:
        for n in m["nodes"]:
            if n not in prog["nodes"]:
                sys.exit(f"binding node '{n}' (move {m['move']}) not in program nodes")
    src_moves = {json.dumps(m, sort_keys=True) for m in src_sub["moves"]}
    new_moves = {json.dumps(m, sort_keys=True) for m in sub["moves"]}
    assert src_moves == new_moves, "moves bindings differ from policy source (pins must carry over)"

    # 4. SHA256SUMS (manifest excludes itself)
    lines = []
    for f in sorted(out.iterdir()):
        if f.name == "SHA256SUMS":
            continue
        lines.append(f"{sha(f)}  {f.name}")
    (out / "SHA256SUMS").write_text("\n".join(lines) + "\n")

    print(f"built {out}")
    for l in lines:
        print(f"  {l}")
    print(f"submission.json sha256={sha(out / 'submission.json')}")
    print(f"artifact dir sha256 (program+policy+submission+manifest)={sha(out / 'SHA256SUMS')}")

if __name__ == "__main__":
    main()