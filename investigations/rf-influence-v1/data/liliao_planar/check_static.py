"""Cheap checks on ALL 2360 records of source "liliao_planar" (no integration, no network).

  1. centre of mass at the origin, total momentum zero, angular momentum zero at t = 0
  2. energy is negative
  3. equal695 / unequal1349: T* recomputed as T |E|^(3/2) from the reconstructed state agrees with
     the published T* column to its 3 decimals. E depends on m3 and on the velocity of body 3, so
     this tests the velocity convention v3 = -2 (v1, v2) / m3 on every record.
  4. published word length L_f equals the length of the published free-group word
  5. ids unique; counts per subset, class, mass set; decimals given

Writes static_checks.json next to this file.   Run:  python data/liliao_planar/check_static.py
"""
import collections
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import loader  # noqa: E402


def invariants(r):
    m, q, v = r["masses"], r["q0"], r["v0"]
    M = sum(m)
    com = [sum(m[k] * q[k][j] for k in range(3)) / M for j in range(2)]
    mom = [sum(m[k] * v[k][j] for k in range(3)) for j in range(2)]
    L = sum(m[k] * (q[k][0] * v[k][1] - q[k][1] * v[k][0]) for k in range(3))
    kin = sum(0.5 * m[k] * (v[k][0] ** 2 + v[k][1] ** 2) for k in range(3))
    pot = -sum(m[i] * m[j] / math.dist(q[i], q[j]) for i in range(3) for j in range(i + 1, 3))
    return com, mom, L, kin + pot


def main():
    out = {"source": loader.SOURCE, "subsets": {}}
    allrecs = loader.load_all()
    out["n_records"] = len(allrecs)
    out["ids_unique"] = len({r["id"] for r in allrecs}) == len(allrecs)
    for s in loader.SUBSETS:
        recs = loader.load(s)
        com_max = mom_max = L_max = 0.0
        e_nonneg, tstar_diff, lf_bad = [], [], []
        dec = collections.Counter()
        for r in recs:
            com, mom, L, E = invariants(r)
            com_max = max(com_max, abs(com[0]), abs(com[1]))
            mom_max = max(mom_max, abs(mom[0]), abs(mom[1]))
            L_max = max(L_max, abs(L))
            if E >= 0:
                e_nonneg.append(r["id"])
            g = r["given"]
            if g["scale_invariant_period_Tstar"] is not None:
                tstar_diff.append(abs(r["period"] * abs(E) ** 1.5 - g["scale_invariant_period_Tstar"]))
            if g["word_length_Lf"] is not None and g["word_length_Lf"] != g["word_length_computed"]:
                lf_bad.append({"id": r["id"], "Lf": g["word_length_Lf"], "len_word": g["word_length_computed"]})
            for k, val in r["ic_strings"].items():
                if k in ("v1", "v2", "x", "y", "T"):
                    dec[f"{k}:{len(val.split('.')[1])} decimals"] += 1
        out["subsets"][s] = {
            "n_records": len(recs),
            "classes": dict(collections.Counter(str(r["given"]["class"]) for r in recs)),
            "mass_sets": {",".join(r["ic_strings"][k] for k in ("m1", "m2", "m3")): n for r, n in
                          ((next(x for x in recs if tuple(x["masses"]) == key), n) for key, n in
                           collections.Counter(tuple(r["masses"]) for r in recs).items())},
            "decimals_given": dict(dec),
            "period_min": min(r["period"] for r in recs), "period_max": max(r["period"] for r in recs),
            "word_length_min": min(r["given"]["word_length_computed"] for r in recs),
            "word_length_max": max(r["given"]["word_length_computed"] for r in recs),
            "com_abs_max": com_max, "total_momentum_abs_max": mom_max, "angular_momentum_abs_max": L_max,
            "n_energy_not_negative": len(e_nonneg),
            "Tstar_checked": len(tstar_diff),
            "Tstar_abs_diff_max": max(tstar_diff) if tstar_diff else None,
            "Tstar_n_diff_above_0.00051": sum(1 for d in tstar_diff if d > 0.00051),
            "word_length_mismatches": lf_bad,
            "n_with_stability_from_supplement": sum(1 for r in recs if r["given"]["stability"] is not None),
            "n_with_stability_pasj_table1": sum(1 for r in recs if "stability_pasj2018_table1" in r["given"]),
        }
    with open(os.path.join(HERE, "static_checks.json"), "w", encoding="utf-8") as fh:
        json.dump(out, fh, indent=1)
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
