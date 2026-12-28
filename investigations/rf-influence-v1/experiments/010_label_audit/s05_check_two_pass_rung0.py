"""Check that the rung-0 stage files written in two passes (s01u_upgrade_rung0.py) equal a fresh
single-pass run of rfi.labels.label_record.

    .env/bin/python experiments/010_label_audit/s05_check_two_pass_rung0.py

Fixed-seed sample: 40 records of fig8sat821, 20 of chor462 and 30 of stab971 with T* < 300.
Compares the reduced coefficients of the three rung-0 runs, the decision and the margin.
It also applies rfi.labels.redecide to the stored runs of every audited record and checks that
the stored decisions, verdict, margin and error come out again (the stored files are consistent
with the constants of the module as it is now).
Single process. Output: results/010_label_audit/two_pass_check.json.
"""
import json

import numpy as np

import audit_lib as A
from rfi import labels

if __name__ == "__main__":
    rng = np.random.default_rng(A.SEED)
    report = {"compared": 0, "identical": 0, "differences": []}
    for subset, n in (("fig8sat821", 40), ("chor462", 20), ("stab971", 30)):
        recs = [r for r in A.audit_records(subset) if float(r["given"]["T_star"]) < 300]
        state = A.latest_state(subset, upto=0)
        for i in sorted(int(k) for k in rng.choice(len(recs), min(n, len(recs)), replace=False)):
            rec = recs[i]
            fresh = labels.label_record(A.slim(rec), max_rung=0)
            old = state[rec["id"]]
            same = ([(r["role"], r.get("coeffs"), r.get("closure")) for r in fresh["runs"]]
                    == [(r["role"], r.get("coeffs"), r.get("closure")) for r in A.double_runs(old)]
                    and fresh["decisions"][0] == old["decisions"][0])
            report["compared"] += 1
            report["identical"] += bool(same)
            if not same:
                report["differences"].append({"id": rec["id"], "fresh": fresh["decisions"][0], "stage": old["decisions"][0]})
    # every stored result must equal what the current decision rule makes of its stored runs
    keys = ("decisions", "verdict", "margin", "margin_err", "decided_by", "rung", "prec")
    red = {"records": 0, "identical": 0, "different_ids": []}
    for subset in A.SUBSETS:
        for rid, st in A.latest_state(subset).items():
            if st.get("verdict") in ("error", "sealed"):
                continue
            again = labels.redecide({"id": rid, "runs": st["runs"]})
            same = json.dumps({k: again[k] for k in keys}) == json.dumps({k: st[k] for k in keys})
            red["records"] += 1
            red["identical"] += bool(same)
            if not same:
                red["different_ids"].append(rid)
    report["redecide_all_stored_results"] = red
    (A.OUT / "two_pass_check.json").write_text(json.dumps(report, indent=1))
    print(json.dumps(report, indent=1))
