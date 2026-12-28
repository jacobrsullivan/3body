"""DEVELOPMENT, exploratory. Step 2: table of the neighbour runs that were followed for 8,000 periods.

Two sources, both re-runs of the pipeline's own neighbours at rho = 1e-4 (same seeds):
  results/083_opening1_remeasure/part2_neighbours.jsonl   13 orbits of the opened family, 64 each
  results/071_regular_pilot_verify/long_neighbours.jsonl,
  results/071_regular_pilot_verify/long_y1_neighbours.jsonl   18 orbits of the pilot (roadmap_case1 and
                                                              roadmap_case2), 32 each
Horizons 1,000, 2,000, 4,000 and 8,000 periods. Writes results/100_label_repair/neighbours_long.npz.
Run:  .env/bin/python experiments/100_label_repair/d02_long_build.py
"""
import collections
import json

import numpy as np

import lr_lib as L

SOURCES = (("open", L.ROOT / "results/083_opening1_remeasure/part2_neighbours.jsonl"),
           ("pilot", L.ROOT / "results/071_regular_pilot_verify/long_neighbours.jsonl"),
           ("pilot", L.ROOT / "results/071_regular_pilot_verify/long_y1_neighbours.jsonl"))
HZ = (1000, 2000, 4000, 8000)
TAG = {"iso": 0, "isox": 1, "long": 0, "longy1": 0}
STATUS = {"completed": 0, "escape": 1, "close": 2, "steplimit": 3, "fail": 4, "error": 4}


def main():
    orbits = L.load_orbits()
    index = {(o["set"], o["id"]): o["index"] for o in orbits}
    cols = collections.defaultdict(list)
    for name, path in SOURCES:
        for r in L.read_jsonl(path):
            if name == "pilot":
                name_o = "pilot1" if ":roadmap_case1:" in r["orbit"] else "pilot2"
            else:
                name_o = name
            o = orbits[index[(name_o, r["orbit"])]]
            assert abs(r["rho"] - L.Y_RHO) < 1e-12
            cols["orbit"].append(o["index"])
            cols["rho_index"].append(r["rho_index"])
            cols["k"].append(r["k"])
            cols["seed_tag"].append(TAG[r["id"].split("|")[1]])
            cols["rho"].append(r["rho"])
            cols["phase"].append(r.get("phase", np.nan))
            cols["status"].append(STATUS[r["status"]])
            cols["exc_first"].append(r.get("excursion_first_period", np.nan))
            for h in HZ:
                hh = r["horizons"].get(str(h)) or {}
                alive = bool(hh.get("alive"))
                cols[f"alive_{h}"].append(alive)
                for key in ("megno", "excursion", "energy_err", "drift"):
                    cols[f"{key}_{h}"].append(float(hh[key]) if alive else np.nan)
    arr = {k: np.asarray(v) for k, v in cols.items()}
    np.savez_compressed(L.OUT / "neighbours_long.npz", **arr)
    per = collections.Counter(orbits[i]["set"] for i in sorted(set(arr["orbit"].tolist())))
    print("long table:", len(arr["orbit"]), "runs;", dict(per), "orbits")
    # the 2,000-period values must equal the pipeline's stored ones
    n = L.load_neigh()
    key = {(int(a), int(b), int(c), int(d)): i for i, (a, b, c, d) in
           enumerate(zip(n["orbit"], n["rho_index"], n["k"], n["seed_tag"]))}
    same = diff = 0
    for j in range(len(arr["orbit"])):
        i = key[(int(arr["orbit"][j]), int(arr["rho_index"][j]), int(arr["k"][j]), int(arr["seed_tag"][j]))]
        a, b = arr["excursion_2000"][j], n["excursion_f"][i]
        if (np.isnan(a) and np.isnan(b)) or a == b:
            same += 1
        else:
            diff += 1
    print("excursion at 2,000 periods equal to the pipeline's stored value:", same, "of", same + diff)
    L.write_json(L.OUT / "d02_check.json", {"runs": len(arr["orbit"]), "orbits_by_set": dict(per),
                                             "excursion_2000_equal": same, "excursion_2000_different": diff})


if __name__ == "__main__":
    main()
