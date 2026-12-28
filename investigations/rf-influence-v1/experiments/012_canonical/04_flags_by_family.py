"""Step 4 (run LAST, after the index and FAMILY_RULES.md are final): how the SOURCE stability
flags distribute over families.  Development and validation subsets only.

Run from the investigation root:
    .env/bin/python experiments/012_canonical/04_flags_by_family.py
Reads   data/derived/orbit_index.parquet; the flag fields of development and validation subsets
        through rfi.catalog.load.  Lock-box subsets are never loaded here (the script refuses).
Writes  results/012_canonical/flags_by_family.csv, results/012_canonical/flags_by_family.json

The flags are the catalogues' own statements (PROVENANCE.md of each source).  They are not the
campaign's labels (PROTOCOL.md section 3) and nothing in the index was built from them.
"""
import collections
import json
import pathlib
import sys

import pandas as pd

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))
from rfi import catalog  # noqa: E402

RES = ROOT / "results" / "012_canonical"
SUBSETS = [  # (source, subset) with tier dev or validation; views are skipped
    ("benchmarks", None),
    ("liliao_large", "roadmap_case1"), ("liliao_large", "roadmap_case2"),
    ("liliao_planar", "equal695"), ("liliao_planar", "freefall316"),
    ("hristov", "sym4860_euler"), ("hristov", "sym4860_free"), ("hristov", "fig8sat821"),
    ("hristov", "chor164_nontriv"), ("hristov", "chor164_triv259"), ("hristov", "chor462"),
    ("hristov", "new123"),
    ("hristov", "stab971"), ("hristov", "euler12431"), ("hristov", "euler_add332"),
]
# hristov/euler421562 (validation) carries no stability field of its own and is not loaded.


def source_flag(rec):
    """True / False / None: the source's own linear-stability statement for this record."""
    g = rec.get("given") or {}
    if rec["source"] == "benchmarks":
        return g.get("linearly_stable_expected")
    f = g.get("linearly_stable")
    if f is None:
        f = (rec.get("derived") or {}).get("linearly_stable")   # from published multipliers
    return f


def main():
    df = pd.read_parquet(ROOT / "data" / "derived" / "orbit_index.parquet")
    df = df[~df["is_view"]]
    flags = {}
    for source, subset in SUBSETS:
        t = catalog.tier(source, subset or "*")
        if t not in ("dev", "validation"):
            raise SystemExit(f"refusing to read flags of {source}/{subset}: tier {t}")
        for r in catalog.load(source, subset):
            flags[r["id"]] = source_flag(r)
    df = df[df["record_id"].isin(flags)].copy()
    df["flag"] = df["record_id"].map(flags)
    df["flag_s"] = df["flag"].map(lambda x: "none" if x is None or x != x else ("stable" if x else "not_stable"))

    # one statement per orbit: stable if any record says so; conflict if records disagree
    def orbit_state(s):
        v = set(s) - {"none"}
        if not v:
            return "none"
        return "conflict" if len(v) > 1 else v.pop()
    orb = df.groupby("orbit_id").agg(family_id=("family_id", "first"), family_rule=("family_rule", "first"),
                                     subfamily_id=("subfamily_id", "first"), state=("flag_s", orbit_state),
                                     tiers=("tier", lambda s: "+".join(sorted(set(s)))),
                                     n_records=("record_id", "size"))
    fam = orb.groupby(["family_id", "family_rule"])["state"].value_counts().unstack(fill_value=0)
    for c in ("stable", "not_stable", "conflict", "none"):
        if c not in fam:
            fam[c] = 0
    fam["orbits"] = fam[["stable", "not_stable", "conflict", "none"]].sum(axis=1)
    fam["share_stable_of_flagged"] = fam["stable"] / (fam["stable"] + fam["not_stable"]).where(
        (fam["stable"] + fam["not_stable"]) > 0)
    fam = fam.reset_index().sort_values(["family_rule", "family_id"])
    fam.to_csv(RES / "flags_by_family.csv", index=False)

    per_subset = df.groupby(["source", "subset", "tier"])["flag_s"].value_counts().unstack(fill_value=0).reset_index()
    flagged = fam[(fam["stable"] + fam["not_stable"]) > 0]
    out = {
        "records_read": int(len(df)), "orbits": int(len(orb)),
        "orbit_states": orb["state"].value_counts().to_dict(),
        "conflicting_orbits": orb[orb["state"] == "conflict"].reset_index()[["orbit_id", "family_id"]].to_dict("records"),
        "per_subset_records": per_subset.to_dict("records"),
        "families_with_any_flag": int(len(flagged)),
        "families_all_stable": int(((flagged["not_stable"] == 0) & (flagged["stable"] > 0)).sum()),
        "families_all_not_stable": int(((flagged["stable"] == 0) & (flagged["not_stable"] > 0)).sum()),
        "families_mixed": int(((flagged["stable"] > 0) & (flagged["not_stable"] > 0)).sum()),
        "by_rule": {rule: {"families": int(len(g)), "stable": int(g["stable"].sum()),
                           "not_stable": int(g["not_stable"].sum()), "none": int(g["none"].sum()),
                           "conflict": int(g["conflict"].sum())}
                    for rule, g in fam.groupby("family_rule")},
        "table": fam.to_dict("records") if len(fam) <= 80 else fam[fam["orbits"] >= 1].head(80).to_dict("records"),
    }
    # subfamilies of the equal-mass cells: where the flagged-stable orbits sit
    eq = orb[orb["family_rule"].isin(["euler_cell", "freefall_cell", "fig8_source", "fig8_topology"])]
    sub = eq.groupby("subfamily_id")["state"].value_counts().unstack(fill_value=0)
    for c in ("stable", "not_stable"):
        if c not in sub:
            sub[c] = 0
    out["equal_mass_subfamilies"] = {
        "subfamilies": int(len(sub)), "with_a_stable_orbit": int((sub["stable"] > 0).sum()),
        "with_stable_and_not_stable": int(((sub["stable"] > 0) & (sub["not_stable"] > 0)).sum())}
    (RES / "flags_by_family.json").write_text(json.dumps(out, indent=1, default=str))
    print(json.dumps({k: v for k, v in out.items() if k != "table"}, indent=1, default=str)[:5000])
    print(fam.to_string(index=False))


if __name__ == "__main__":
    main()
