"""Targeted additions to the multiprecision sample (individual investigations).

    .env/bin/python experiments/010_label_audit/s01b_targeted.py

1. hristov-stab971-0197 and -0354: the two starting states flagged linearly stable in the 971
   database (smaller angle 2.9e-19 and 2.4e-18 turns) and NOT flagged stable in the 2022
   figure-eight satellite table (rows 648 and 766 there; same starting states).
2. Every "special pair" record of fig8sat821 (a linearly stable satellite and its
   hyperbolic-elliptic twin with almost the same T*) that rung 0 left undecided and that the
   random sample did not already contain.
Output: results/010_label_audit/selection/targeted.ids
"""
import audit_lib as A

if __name__ == "__main__":
    sample = set((A.OUT / "selection" / "all.ids").read_text().split())
    ids = ["hristov-stab971-0197", "hristov-stab971-0354"]
    state = A.latest_state("fig8sat821", upto=0)
    for r in A.audit_records("fig8sat821"):
        if r["given"].get("special_pair") and state[r["id"]]["verdict"] == "undecided" and r["id"] not in sample:
            ids.append(r["id"])
    (A.OUT / "selection" / "targeted.ids").write_text("\n".join(ids) + "\n")
    print(len(ids), ids)
