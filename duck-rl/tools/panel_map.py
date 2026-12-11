#!/usr/bin/env python3
"""Turn a panel out-dir (chunk jsons) into {seed: {t,fin,falls}} plus a summary line."""
import json, glob, sys, os
def load(d):
    rows={}
    for f in sorted(glob.glob(os.path.join(d,"**","panel_*.json"), recursive=True)):
        try: j=json.load(open(f, encoding='utf-8-sig'))
        except Exception as e: print("  BAD", f, e); continue
        if not j.get("valid"): print("  INVALID", f, str(j.get("errors"))[:80]); continue
        for r in (j.get("seeds") or []):
            rows[int(r["seed"])]={"t":float(r["result"]),"fin":bool(r.get("finished",True)),"falls":int(r.get("falls",0) or 0)}
    return rows
if __name__=="__main__":
    d=sys.argv[1]; out=sys.argv[2] if len(sys.argv)>2 else None
    rows=load(d)
    print(f"{d}: n={len(rows)} valid_seeds")
    if out:
        json.dump({str(k):v for k,v in rows.items()}, open(out,"w")); print("  wrote", out)
