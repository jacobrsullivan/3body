"""Step 6: print the tables of README.md from the result files (so every number there can be
regenerated).

Run from the investigation root:
    .env/bin/python experiments/012_canonical/06_readme_tables.py > results/012_canonical/readme_tables.md
Reads data/derived/orbit_index.parquet and results/012_canonical/*.json.  No stability field.
"""
import json
import pathlib

import pandas as pd

ROOT = pathlib.Path(__file__).resolve().parents[2]
RES = ROOT / "results" / "012_canonical"


def main():
    s = json.loads((RES / "index_summary.json").read_text())
    df = pd.read_parquet(ROOT / "data" / "derived" / "orbit_index.parquet")
    prim = df[~df["is_view"]]

    print("## Counts per subset\n")
    print("| source | subset | tier | records | distinct orbits | families | `family_alt` | good fingerprints | records with prim_mult > 1 |")
    print("|---|---|---|---:|---:|---:|---:|---:|---:|")
    for r in s["per_subset"]:
        v = " (view)" if r["view"] else ""
        print(f"| {r['source']} | `{r['subset']}`{v} | {r['tier']} | {r['records']:,} | {r['orbits']:,} | "
              f"{r['families']:,} | {r['families_alt']:,} | {r['fp_good']:,} | {r['prim_mult_gt1']:,} |")
    o = s["overall"]
    print(f"| **all (views not counted)** | | | **{o['primary_records']:,}** | **{o['orbits']:,}** | "
          f"**{o['families']:,}** | {prim['family_alt'].nunique():,} | {(prim['fp_quality'] == 'good').sum():,} | "
          f"{(prim['prim_mult'] > 1).sum():,} |")
    print(f"\nRows in the index including views: {o['rows_including_views']:,}.\n")

    print("## Counts per source and per tier (views not counted)\n")
    print("| | records | distinct orbits | families |\n|---|---:|---:|---:|")
    for k, v in o["by_source"].items():
        print(f"| source {k} | {v['records']:,} | {v['orbits']:,} | {v['families']:,} |")
    for k, v in o["by_tier"].items():
        print(f"| tier {k} | {v['records']:,} | {v['orbits']:,} | {v['families']:,} |")
    print("\nOrbits by the tiers that list them:\n")
    print("| tiers | orbits |\n|---|---:|")
    for k, v in s["orbits_by_tier_combination"].items():
        print(f"| {k} | {v:,} |")

    print("\n## Families by rule (views not counted)\n")
    print("| rule | families | orbits | records | largest family (orbits) | median family (orbits) |\n|---|---:|---:|---:|---:|---:|")
    orb = prim.drop_duplicates("orbit_id")
    for rule, g in orb.groupby("family_rule"):
        sizes = g.groupby("family_id").size()
        print(f"| `{rule}` | {len(sizes):,} | {len(g):,} | {(prim['family_rule'] == rule).sum():,} | "
              f"{sizes.max():,} | {int(sizes.median()):,} |")

    print("\n## Equal-mass families (Sofia and Shanghai planar, zero angular momentum)\n")
    eq = orb[orb["family_rule"].isin(["fig8_source", "fig8_topology", "euler_cell", "freefall_cell"])]
    print("| family | orbits | of which with a topological class | subfamilies |\n|---|---:|---:|---:|")
    for f, g in eq.groupby("family_id"):
        print(f"| `{f}` | {len(g):,} | {(g['topo_class'] != '').sum():,} | {g['subfamily_id'].nunique():,} |")

    print("\n## Overlap between subsets: orbits listed in both (diagonal = distinct orbits)\n")
    ov = s["overlap_orbits"]
    subs = [k for k in ov if k not in ("pianotrio", "euler_stable8", "euler_free35", "free_selfdual236")]
    short = {k: k.replace("liliao_", "").replace("benchmarks21", "bench") for k in subs}
    print("| | " + " | ".join(short[b] for b in subs) + " |")
    print("|---|" + "---:|" * len(subs))
    for a in subs:
        print(f"| `{a}` | " + " | ".join(f"{ov[a][b]:,}" if ov[a][b] else "." for b in subs) + " |")

    print("\n## Sofia against Shanghai, equal masses\n")
    print("| Shanghai (or benchmark) subset | equal-mass records | distinct orbits | orbits also listed by Sofia |\n|---|---:|---:|---:|")
    for k, v in s["sofia_vs_shanghai_equal_mass"].items():
        print(f"| `{k}` | {v['equal_mass_records']:,} | {v['equal_mass_orbits']:,} | {v['orbits_also_in_sofia']:,} |")
    sof = set(prim.loc[prim["source"] == "hristov", "orbit_id"])
    print("\nWhich Sofia subsets list the shared orbits (an orbit can be in several):\n")
    print("| Shanghai subset | " + " | ".join(x for x in sorted(prim.loc[prim['source'] == 'hristov', 'subset'].unique())) + " |")
    hs = sorted(prim.loc[prim["source"] == "hristov", "subset"].unique())
    print("|---|" + "---:|" * len(hs))
    for sub in ("equal695", "freefall316", "nonhier135445"):
        mine = set(prim.loc[prim["subset"] == sub, "orbit_id"]) & sof
        print(f"| `{sub}` | " + " | ".join(
            str(len(mine & set(prim.loc[prim["subset"] == h, "orbit_id"]))) for h in hs) + " |")

    lk = s["lockbox_records_whose_orbit_is_in_an_open_tier"]
    print(f"\n## Lock-box records whose orbit is also listed in an open tier\n\n"
          f"{lk['records']} records, {lk['orbits']} orbits: {lk['by_subset']}. "
          f"List: `results/012_canonical/lockbox_orbits_in_open_tiers.csv`.")
    lb = prim[prim["tier"] == "lockbox"]
    op = prim[prim["tier"] != "lockbox"]
    shared = sorted(set(lb["family_id"]) & set(op["family_id"]))
    print(f"\nFamilies that hold both lock-box and open-tier orbits: {len(shared)}.\n")
    print("| family | lock-box orbits | open-tier orbits |\n|---|---:|---:|")
    for f in shared:
        print(f"| `{f}` | {lb.loc[lb['family_id'] == f, 'orbit_id'].nunique():,} | "
              f"{op.loc[op['family_id'] == f, 'orbit_id'].nunique():,} |")

    print("\n## Multiplicity (records with a good fingerprint)\n")
    print("| subset | " + " | ".join(f"k={k}" for k in range(0, 13)) + " | k>12 |")
    print("|---|" + "---:|" * 14)
    g = prim[prim["fp_quality"] == "good"]
    for sub, gg in g.groupby("subset", sort=False):
        c = gg["prim_mult"].value_counts()
        print(f"| `{sub}` | " + " | ".join(str(int(c.get(k, 0))) if c.get(k, 0) else "." for k in range(0, 13))
              + f" | {int((gg['prim_mult'] > 12).sum()) or '.'} |")

    print("\n## Unresolved cases by kind\n")
    print("| kind | cases |\n|---|---:|")
    for k, v in s["n_unresolved"].items():
        print(f"| {k} | {v} |")
    tw = prim[prim["twin_group"] != ""].drop_duplicates("orbit_id")
    print(f"\nTwin groups: {tw['twin_group'].nunique()} groups, {len(tw)} orbits; by source: "
          f"{tw.groupby('source')['twin_group'].nunique().to_dict()}.")


if __name__ == "__main__":
    main()
