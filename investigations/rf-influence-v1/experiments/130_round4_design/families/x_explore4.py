# the six built horseshoe probes whose closure is above the bound 1e-12 of the frozen preparation:
# does the frozen preparation refine them itself? (blind rows, tag explore_chs_above_bound)
import json
import f_lib as F
rows = F.read_jsonl(F.OUT / "probe_chs.jsonl")
out = []
for r in rows:
    if r.get("built") and not r.get("closed"):
        rec = F.make_record(r["id"] + "-above-bound", "r4probe_chs", r["masses"], r["y"], {"construction": "chs", "draw": r["draw"]})
        b = F.logged_blind(rec, "explore_chs_above_bound")
        out.append({"id": r["id"], "closure_before": r["closure"], "refine_attempted": b.get("refine_attempted_by_prep"),
                    "refine_accepted": b.get("refine_accepted_by_prep"), "closure_used": b.get("closure_used"),
                    "meets_bound": b.get("meets_closure_bound"), "verdict": b.get("verdict"),
                    "in_scope": (b.get("scope") or {}).get("in_scope"), "status": b.get("status"), "error": b.get("error")})
        print(out[-1])
F.write_json(F.OUT / "chs_above_bound_check.json", out)
