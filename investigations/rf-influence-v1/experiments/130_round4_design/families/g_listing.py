"""Round 4 design, scout "families": the list of EVERY orbit on which this scout computed a
stability quantity (seeded probes, superseded probe runs, exploration), from probe_log.jsonl.
Writes all_orbits_with_stability_computed.csv. Computes nothing on an orbit.

    PYTHONDONTWRITEBYTECODE=1 .env/bin/python -B experiments/130_round4_design/families/g_listing.py
"""
import collections
import csv
import json

import f_lib as F

FINAL = {}
for name in ("pmr", "coq", "chs", "ehp", "dsr"):
    for r in F.read_jsonl(F.OUT / ("probe_%s.jsonl" % name)):
        if r.get("blind"):
            FINAL[(r["id"], round(r["blind"]["period"], 10))] = name

seen, out = set(), []
for r in F.read_jsonl(F.PROBE_LOG):
    key = (tuple(round(m, 12) for m in r["masses"]), round(r["period"], 9), round(r["relative_rotation"], 9))
    if key in seen:
        continue
    seen.add(key)
    tag = r["tag"]
    if tag.startswith("explore"):
        run = "exploration"
    elif (r["id"], round(r["period"], 10)) in FINAL:
        run = "seeded probe (final)"
    else:
        run = "seeded probe of an earlier draw rule (superseded)"
    sc = r.get("scope") or {}
    out.append({"run": run, "tag": tag, "id": r["id"], "m1": r["masses"][0], "m2": r["masses"][1], "m3": r["masses"][2],
                "period": r["period"], "relative_rotation": r["relative_rotation"],
                "q0": json.dumps(r["q0"]), "v0": json.dumps(r["v0"]),
                "draw_or_given": json.dumps((r.get("given") or {}).get("draw") or r.get("given")),
                "verdict": r.get("verdict"), "in_scope": sc.get("in_scope")})
with open(F.OUT / "all_orbits_with_stability_computed.csv", "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=list(out[0]))
    w.writeheader()
    w.writerows(out)
c = collections.Counter((o["run"], o["tag"]) for o in out)
print(len(out), "distinct orbits")
for k, v in sorted(c.items()):
    print(v, k)
print(collections.Counter((o["run"], o["verdict"], o["in_scope"]) for o in out))
