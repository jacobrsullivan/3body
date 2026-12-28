"""DEVELOPMENT PHASE (26 December 2026). Support script of notes/16_prefreeze_repairs.md.

The clause on comparator NN says "{far} of the {n} orbits lay more than 10 grid steps from every
measured development orbit". The reference table behind it holds only the development orbits
with a measured radius inside the ladder of the sets named in it (A: opening 1, linearly stable;
D: R3; C2: R4 and pilot2). This script counts, on DEVELOPMENT orbits only, the measured
development orbits that the table leaves out and how many of them lie more than 10 grid steps
from every orbit of the table: around those a test orbit would be called "far from every
measured development orbit" although a measured one is near. No test orbit is read; no id is printed.
    .env/bin/python -B notes/16_support_repairs/rp06_nn_reference_cover.py
"""
import json
import pathlib

import numpy as np

ROOT = pathlib.Path(__file__).resolve().parents[2]
ref = json.loads((ROOT / "results/110_round3_test/sets/NN_reference.json").read_text())


def masses(i):
    a, b = i.rsplit(":", 1)[1].split("_")
    return float(a), float(b)


def ids_of(path, key="id"):
    out = []
    with open(ROOT / path) as fh:
        for line in fh:
            if line.strip():
                out.append(json.loads(line)[key])
    return out


def report(key, name, ids):
    fam = ref["sets"][key]
    step = np.array(fam["grid_step"])
    T = np.array([[o[0], o[1]] for o in fam["orbits"]]) / step
    G = np.array([masses(i) for i in ids]) / step
    d = np.abs(G[:, None, :] - T[None, :, :]).max(axis=2).min(axis=1)
    out_of_table = d > 1e-6
    print(f"set {key}: {name}: {len(ids)} measured development orbits; {int(out_of_table.sum())} are not in the reference table of NN "
          f"({len(T)} orbits); of those, {int((d[out_of_table] > 10).sum())} lie more than 10 grid steps from every orbit of the table "
          f"(median distance of those not in the table: {float(np.median(d[out_of_table])) if out_of_table.any() else float('nan'):.1f} steps)")


# set D: pilot1 (31 orbits of roadmap_case1 with neighbour runs; protocol section 6.3 counts them as measured)
report("D", "pilot1 (results/070_regular_pilot/liliao_large__roadmap_case1/prep.jsonl)",
       sorted(set(ids_of("results/070_regular_pilot/liliao_large__roadmap_case1/prep.jsonl"))))
# set A: every orbit that opening 1 sampled and measured (417), linearly unstable ones included
sample = [s["id"] for s in json.loads((ROOT / "results/080_lockbox/liliao_large__nonhier135445/sample.json").read_text())["sample"]]
report("A", "the 417 orbits sampled by opening 1", sample)
# set C2: R4 and pilot2 (80 orbits)
import csv  # noqa: E402
with open(ROOT / "results/118_cap_judge/orbit_radii.csv") as fh:
    rows = [r for r in csv.DictReader(fh)]
report("C2", "R4 and pilot2 (results/118_cap_judge/orbit_radii.csv)", sorted({r["id"] for r in rows if r["set"] in ("R4", "pilot2")}))
report("D", "R3 (the same table; check)", sorted({r["id"] for r in rows if r["set"] == "R3"}))
