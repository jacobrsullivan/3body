"""Step 3: evidence for the tolerances and audits of the identity rules.

Run from the investigation root, after 02_build_index.py:
    .env/bin/python experiments/012_canonical/03_validate_rules.py
Reads   data/derived/orbit_index.parquet, results/012_canonical/fp/*.jsonl,
        data/liliao_large/duplicate_groups_ids.json (part F; record ids only)
Writes  results/012_canonical/validation_rules.json
No stability field is read (the index holds none; fingerprints are flow-only).

A. Sofia string rule against fingerprints.  For Sofia records with a good double-precision
   fingerprint: pairs the strings call the same orbit must have a small fingerprint distance;
   pairs the strings call different, with T* closer than 1e-6, show what the fingerprint can
   and cannot separate (with and without the extrema).
B. Shanghai equal-mass rows matched to a Sofia starting state: fingerprint distance of the pair
   (independent confirmation of the state match, and the noise level of 10-digit data).
C. Sub-period detection: distribution of the smallest mismatch at T/k, per subset.
D. Records of one mass family that are the same orbit (roadmap_case1), with their masses.
E. Fingerprint quality per subset (closure, virial residual).
"""
import collections
import json
import pathlib
import sys

import numpy as np
import pandas as pd

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))
from rfi import canonical as cn  # noqa: E402

RES = ROOT / "results" / "012_canonical"


def hist(x, lo=-17, hi=2):
    x = np.log10(np.maximum(np.asarray(x, dtype=float), 1e-300))
    return {f"[1e{a},1e{a + 1})": int(((x >= a) & (x < a + 1)).sum()) for a in range(lo, hi)
            if ((x >= a) & (x < a + 1)).sum()}


def main():
    df = pd.read_parquet(ROOT / "data" / "derived" / "orbit_index.parquet")
    df = df[~df["is_view"]].set_index("record_id")
    fps = {}
    for path in sorted((RES / "fp").glob("*.jsonl")):
        for line in path.open():
            try:
                d = json.loads(line)
            except Exception:  # noqa: BLE001
                continue
            fps[d["id"]] = d
    good = set(df.index[df["fp_quality"] == "good"])
    out = {}

    # ---- A. Sofia
    hr = df[(df["source"] == "hristov") & (df.index.isin(good))]
    for rid in hr.index:
        cn.attach_masses(fps[rid], [1, 1, 1])
    same, diff = [], []
    by_orb = collections.defaultdict(list)
    for rid, o in hr["orbit_id"].items():
        by_orb[o].append(rid)
    for o, ids in by_orb.items():
        for i in range(len(ids)):
            for j in range(i + 1, len(ids)):
                fa, fb = fps[ids[i]], fps[ids[j]]
                # identical published starting states carry no information
                ident = df.at[ids[i], "period"] == df.at[ids[j], "period"]
                same.append((ids[i], ids[j], cn.fp_distance(fa, fb), cn.fp_distance(fa, fb, False), bool(ident)))
    reps = sorted((fps[ids[0]]["tstar"], o, ids[0]) for o, ids in by_orb.items())
    # all pairs of distinct orbits with T* within 1e-6
    ts = np.array([t for t, _, _ in reps])
    for i in range(len(reps)):
        j = i + 1
        while j < len(reps) and (ts[j] - ts[i]) / ts[j] < 1e-6:
            fa, fb = fps[reps[i][2]], fps[reps[j][2]]
            diff.append((reps[i][2], reps[j][2], float((ts[j] - ts[i]) / ts[j]),
                         cn.fp_distance(fa, fb), cn.fp_distance(fa, fb, False)))
            j += 1
    s_d = np.array([x[2] for x in same if not x[4]])
    out["A_sofia"] = {
        "records_with_good_fingerprint": len(hr), "orbits": len(by_orb),
        "same_orbit_pairs_with_different_starting_states": int(len(s_d)),
        "same_orbit_pairs_with_identical_starting_states": int(sum(1 for x in same if x[4])),
        "same_orbit_fp_distance_histogram": hist(s_d),
        "same_orbit_fp_distance_max": float(s_d.max()) if len(s_d) else None,
        "same_orbit_pairs_above_tolerance": [x[:4] for x in same if not x[4] and x[2] >= cn.TOL_FP],
        "different_orbit_pairs_with_tstar_within_1e-6": len(diff),
        "different_orbit_fp_distance_histogram": hist([x[3] for x in diff]),
        "different_orbit_fp_distance_without_extrema_histogram": hist([x[4] for x in diff]),
        "different_orbit_pairs_below_tolerance_with_extrema": [x for x in diff if x[3] < cn.TOL_FP],
        "different_orbit_pairs_below_tolerance_without_extrema": int(sum(1 for x in diff if x[4] < cn.TOL_FP)),
        "different_orbit_fp_distance_min": float(min(x[3] for x in diff)) if diff else None,
    }
    pd.DataFrame(diff, columns=["a", "b", "dtstar_rel", "fp_dist", "fp_dist_no_extrema"]).to_csv(
        RES / "sofia_near_tstar_pairs.csv", index=False)

    # ---- B. state matches
    b = []
    sm = df[(df["identity_basis"] == "start_state_match_to_sofia") & df.index.isin(good)]
    hr_by_orb = collections.defaultdict(list)
    for rid, o in hr["orbit_id"].items():
        hr_by_orb[o].append(rid)
    for rid, o in sm["orbit_id"].items():
        cn.attach_masses(fps[rid], [1, 1, 1])
        ds = [cn.fp_distance(fps[rid], fps[x]) for x in hr_by_orb.get(o, [])]
        if ds:
            b.append((rid, min(ds)))
    bd = np.array([x[1] for x in b])
    out["B_state_matches"] = {
        "state_matched_records_with_good_fingerprint": len(sm),
        "of_which_the_sofia_orbit_has_a_good_fingerprint": len(b),
        "fp_distance_histogram": hist(bd), "fp_distance_max": float(bd.max()) if len(bd) else None,
        "above_tolerance": [x for x in b if x[1] >= cn.TOL_FP]}

    # ---- C. sub-periods
    c = {}
    for sub, g in df[df.index.isin(good)].groupby("subset"):
        mm = []
        for rid in g.index:
            sm_ = [x for x in fps[rid].get("sub_mismatch", []) if x is not None]
            if sm_:
                mm.append(min(sm_))
        acc = g["prim_mismatch"].dropna()
        rej = g["nearest_other_subperiod_mismatch"].dropna()
        c[sub] = {"records": len(mm), "smallest_mismatch_at_T_over_k_histogram": hist(mm, -16, 2),
                  "largest_accepted_mismatch": float(acc.max()) if len(acc) else None,
                  "accepted_above_1e-7": int((acc > 1e-7).sum()), "accepted_above_1e-6": int((acc > 1e-6).sum()),
                  "smallest_rejected_mismatch": float(rej.min()) if len(rej) else None,
                  "rejected_below_1e-3": int((rej < 1e-3).sum()),
                  "prim_mult_counts": {int(k): int(v) for k, v in g["prim_mult"].value_counts().sort_index().items()}}
    out["C_sub_periods"] = c

    # ---- D. one orbit listed at two mass points of one family
    d = []
    for sub in ("roadmap_case1", "roadmap_case2", "nonhier135445"):
        g = df[df["subset"] == sub]
        dup = g[g.duplicated("orbit_id", keep=False)].sort_values("orbit_id")
        pairs = []
        for o, gg in dup.groupby("orbit_id"):
            ids = list(gg.index)
            fa, fb = fps[ids[0]], fps[ids[1]]
            cn.attach_masses(fa, gg.loc[ids[0], ["m1", "m2", "m3"]].tolist())
            cn.attach_masses(fb, gg.loc[ids[1], ["m1", "m2", "m3"]].tolist())
            pairs.append({"a": ids[0], "b": ids[1], "fp_dist": cn.fp_distance(fa, fb),
                          "dtstar_rel": abs(fa["tstar_prim"] - fb["tstar_prim"]) / fa["tstar_prim"]})
        d.append({"subset": sub, "orbits_listed_at_two_mass_points": len(pairs),
                  "fp_dist_max": max((p["fp_dist"] for p in pairs), default=None),
                  "examples": pairs[:5]})
    out["D_same_orbit_at_two_mass_points"] = d

    # ---- E. quality
    e = {}
    for sub, g in df.groupby("subset"):
        clo = [fps[r].get("closure") for r in g.index if r in fps and fps[r].get("closure") is not None]
        vir = [abs(fps[r]["virial"]) for r in g.index if r in fps and fps[r].get("virial") is not None]
        if clo:
            e[sub] = {"integrated": int(sum(1 for r in g.index if r in fps)),
                      "good": int((g["fp_quality"] == "good").sum()),
                      "closure_median": float(np.median(clo)), "closure_p99": float(np.quantile(clo, 0.99)),
                      "closure_max": float(np.max(clo)),
                      "virial_median": float(np.median(vir)), "virial_p99": float(np.quantile(vir, 0.99)),
                      "virial_max": float(np.max(vir))}
    out["E_quality"] = e

    # ---- F. spatial catalogue: the duplicate groups documented in data/liliao_large (built there
    #         from time-averaged invariants) against the identities of the index.
    #         The groups are read from duplicate_groups_ids.json, a copy that holds only the key
    #         "ids" of each documented group. The full file, which also holds flags of a
    #         lock-box subset, lies in data/liliao_large/sealed/duplicate_check.json and is not
    #         opened here (notes/11_completeness_review.md, finding 4; data/SEALED_FILES.md).
    #         The copy is written by data/strip_sealed_copies.py.
    dj = json.loads((ROOT / "data" / "liliao_large" / "duplicate_groups_ids.json").read_text())
    groups = [list(g["ids"]) for g in dj["groups"]]
    one = split_twin = split_other = 0
    split_list = []
    for ids in groups:
        orbs = {df.at[i, "orbit_id"] for i in ids}
        if len(orbs) == 1:
            one += 1
        else:
            tg = {df.at[i, "twin_group"] for i in ids}
            if len(tg) == 1 and "" not in tg:
                split_twin += 1
            else:
                split_other += 1
            split_list.append(ids)
    sp = df[df["subset"] == "spatial10059"]
    multi = sp[sp.duplicated("orbit_id", keep=False)]
    in_doc = {i for ids in groups for i in ids}
    named = {}
    for a, b in (("O221_m3=0.4", "O191_m3=0.4"), ("O287_m3=0.4", "O314_m3=0.4"), ("O45_m3=1.8", "O61_m3=1.8"),
                 ("O401_m3=0.9", "O35_m3=0.9")):
        ia, ib = "liliao_large:spatial10059:" + a, "liliao_large:spatial10059:" + b
        fa, fb = fps[ia], fps[ib]
        for f, i in ((fa, ia), (fb, ib)):
            cn.attach_masses(f, df.loc[i, ["m1", "m2", "m3"]].tolist())
        named[a + " / " + b] = {
            "same_orbit_in_index": bool(df.at[ia, "orbit_id"] == df.at[ib, "orbit_id"]),
            "same_twin_group": bool(df.at[ia, "twin_group"] != "" and df.at[ia, "twin_group"] == df.at[ib, "twin_group"]),
            "prim_mult": [int(df.at[ia, "prim_mult"]), int(df.at[ib, "prim_mult"])],
            "fp_dist": cn.fp_distance(fa, fb), "fp_dist_no_extrema": cn.fp_distance(fa, fb, False),
            "dtstar_prim_rel": abs(fa["tstar_prim"] - fb["tstar_prim"]) / fa["tstar_prim"]}
    out["F_spatial_documented_duplicates"] = {
        "documented_groups": len(groups), "one_orbit_in_index": one,
        "split_into_twins_in_index": split_twin, "split_otherwise": split_other,
        "split_groups": split_list,
        "index_orbits_with_more_than_one_record": int(multi["orbit_id"].nunique()),
        "records_in_them": int(len(multi)),
        "of_which_records_not_in_a_documented_group": int((~multi.index.isin(in_doc)).sum()),
        "pairs_named_in_PROVENANCE_as_conflicting": named}
    (RES / "validation_rules.json").write_text(json.dumps(out, indent=1, default=str))
    print(json.dumps({k: out[k] for k in ("A_sofia", "B_state_matches", "D_same_orbit_at_two_mass_points",
                                          "F_spatial_documented_duplicates")},
                     indent=1, default=str)[:9000])


if __name__ == "__main__":
    main()
