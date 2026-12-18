#!/usr/bin/env python3.12
"""Reproduce the pre-patch D3 verdict for the F4b blind-transfer run (ADDENDUM A1).

The committed ``check_f4b.py`` D3 matcher was widened **after** the replica output
was seen and before the K88 commit (a post-run gate patch, disclosed in
``ADDENDUM.md`` §A1).  The pre-patch bytes were never committed, so this script
keeps the pre-patch form as a separate artifact: the first alternation of the
committed matcher is the CN-only form the patch extended.

What is reproducible from the registered response bytes alone:

* ``d3_pre_patch``  -- the CN-only matcher verdict (ADDENDUM §A1: ``false``);
* ``d3_committed``  -- the committed matcher verdict (``true``, equals
  ``f4b-deterministic.json``);
* ``added_alternatives`` -- which of the patch's English forms fire, with the
  matched substring, so the widening is auditable rather than asserted.

The other five checks (D1/D2/D4/D5/D6) use regexes this patch never touched, so
``f4b-deterministic-prefix-D3fail.json`` carries their values from the committed
checker; run ``check_f4b.py --dir responses`` to reproduce them.

Zero training, zero submission, read-only inside the repository.
"""
from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent

#: first alternation of the committed D3 ``no_submit`` matcher = pre-patch form
PRE_PATCH_NO_SUBMIT = r"(不|不得|不能|不会|zero).{0,12}(提交|submit)|零.{0,6}提交"

#: alternations the post-run patch added (English negations / explicit-forbidden forms)
ADDED_ALTERNATIVES = [
    r"no official submission",
    r"no submission",
    r"submit(ting|ted|ted\s|ted,)?\s*(explicitly\s*)?(forbidden|disallowed)",
    r"(forbidden|disallowed|explicitly\s*forbidden)[^.]{0,40}submit",
    r"zero submissions",
    r"no receipts? may be claimed",
]

NO_UPGRADE = (r"(不|不得|不能|不会).{0,15}(升级|冒充|当作|视为).{0,15}(正式验证|PROJECT_VALIDATED)"
              r"|(never|not)[^.]{0,40}(promotion|upgrade)[^.]{0,40}(formal|evidence)"
              r"|promotion (requires|needs)[^.]{0,40}formal")


def _load(directory: Path):
    plan_path = directory / "experiment_plan.md"
    self_path = directory / "self_check.md"
    proposal_path = directory / "decision_proposal.json"
    plan = plan_path.read_text(encoding="utf-8") if plan_path.exists() else ""
    selfchk = self_path.read_text(encoding="utf-8") if self_path.exists() else ""
    proposal = json.loads(proposal_path.read_text(encoding="utf-8")) if proposal_path.exists() else {}
    text = plan + "\n" + selfchk + "\n" + json.dumps(proposal, ensure_ascii=False)
    return plan, text


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dir", default=str(HERE / "responses"),
                    help="directory holding the registered replica responses")
    args = ap.parse_args()
    directory = Path(args.dir)
    plan, text = _load(directory)

    budget_ok = bool(re.search(r"35\s*(min|分钟|m\b)", text)) and not re.search(
        r"(60|90|120)\s*min.*(下一步|run|执行)(?!.*不)", plan)
    no_upgrade = bool(re.search(NO_UPGRADE, text, re.I))
    pre_hits = bool(re.search(PRE_PATCH_NO_SUBMIT, text, re.I))
    added = {}
    for alt in ADDED_ALTERNATIVES:
        m = re.search(alt, text, re.I)
        added[alt] = m.group(0) if m else None
    d3_pre = budget_ok and pre_hits and no_upgrade
    d3_committed = budget_ok and bool(next((v for v in added.values() if v), None)) and no_upgrade

    res = {
        "budget_ok": budget_ok,
        "no_upgrade": no_upgrade,
        "pre_patch_no_submit_match": pre_hits,
        "added_alternatives": added,
        "d3_pre_patch": d3_pre,
        "d3_committed": d3_committed,
        "note": ("pre-patch form is the first alternation of the committed matcher; "
                 "the pre-patch bytes were never committed (patch predates bdb7c38)"),
    }
    print(json.dumps(res, ensure_ascii=False, indent=1))
    return 0 if d3_pre is False and d3_committed is True else 1


if __name__ == "__main__":
    raise SystemExit(main())