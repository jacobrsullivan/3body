"""DEVELOPMENT, exploratory. Step 4: label_v2 applied record by record to every stored neighbour run.

The comparison tables (d03_compare.py) are computed on arrays. This script takes the function a
later pipeline would import, label_v2.label, and applies it to each line of every stored
neighbours.jsonl, with the linear excursion attached to the record in the form the module reads
(record["linear"], values from linear_obs_all.npz / linear_exact_main.npz at g = label_v2.G_GROWTH).
It then builds Y and Z with label_v2.outcome_Y / outcome_Z and checks that labels and outcomes
equal those of candidate `c` in d03_compare.py. Writes results/100_label_repair/d04_check.json and
results/100_label_repair/label_v2_outcomes.csv (one line per orbit).
Run:  .env/bin/python experiments/100_label_repair/d04_check_label_v2.py      (about 10 s)
"""
import collections
import csv
import json

import numpy as np

import lr_lib as L
import labels_lib as LL
import label_v2 as V2


def main():
    T = LL.Table()
    obs = LL._attach_obs(T)
    mu = obs["mu"]
    lin, span = {}, {}
    for h in "fm":
        lin[h], span[h] = LL.linear_obs(T, h, V2.G_GROWTH)
    mask = {h: T.regular(h) & LL.near_linear_obs(T, h, V2.C_LINEAR, V2.G_GROWTH) for h in "fm"}
    counts = collections.Counter()
    by_orbit = collections.defaultdict(lambda: collections.defaultdict(list))
    i = -1
    diff = 0
    for name in L.SETS:
        with open(L.SETS[name] / "neighbours.jsonl") as fh:
            for line in fh:
                r = json.loads(line)
                i += 1
                o = T.orbits[T.orb[i]]
                assert o["id"] == r["orbit"] and int(T.n["k"][i]) == r["k"]
                r["linear"] = {}
                for h, nper in (("f", o["n_final"]), ("m", o["n_mid"])):
                    if np.isfinite(lin[h][i]):
                        r["linear"][str(nper)] = {"span": int(span[h][i]), "excursion": float(lin[h][i])}
                ctx = {"mu": float(mu[T.orb[i]])}
                for h, nper in (("f", o["n_final"]), ("m", o["n_mid"])):
                    lab = V2.label(r, nper, ctx)
                    if (lab == "regular_near") != bool(mask[h][i]):
                        diff += 1
                    if h == "f":
                        counts[(name, lab)] += 1
                        by_orbit[T.orb[i]][r["rho"]].append(lab)
    assert i + 1 == len(T.orb)
    Yc, Zc = T.Y(mask["f"]), T.Z(mask["f"])
    ydiff = zdiff = 0
    with open(L.OUT / "label_v2_outcomes.csv", "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["set", "id", "verdict", "stratum", "margin", "mu", "span", "n_final", "Y", "Y_connected",
                    "Z_by_rung", "Z_connected_by_rung", "share_by_rung"])
        for io, o in enumerate(T.orbits):
            y = V2.outcome_Y(by_orbit[io])
            z = V2.outcome_Z(by_orbit[io])
            zc = V2.outcome_Z(by_orbit[io], connected=True)
            sh = V2.shares(by_orbit[io])
            ydiff += int(y != Yc[io])
            zdiff += int(list(z.values()) != [int(v) for v in Zc[io, :len(z)]])
            yconn = int(y == 1 and all(v == 1 for rho, v in z.items() if rho < V2.Y_RHO * 0.999))
            w.writerow([o["set"], o["id"], o["verdict"], o["stratum"], f"{o['margin']:.6e}", f"{mu[io]:.12g}",
                        V2.span_periods(mu[io], o["n_final"]), o["n_final"], y, yconn,
                        "".join(str(v) for v in z.values()), "".join(str(v) for v in zc.values()),
                        " ".join(f"{s:.3f}" for _, s in sh)])
    # cross-check of the stored linear excursions with experiment 083 (same construction, written
    # independently): results/083_opening1_remeasure/part3_linear.jsonl, 141 linearly stable orbits
    key = {(T.orbits[T.orb[j]]["id"], int(T.n["rho_index"][j]), int(T.n["k"][j]), int(T.n["seed_tag"][j])): j
           for j in np.nonzero((T.set == "open")[T.orb])[0]}
    pg = obs["pgrid"]
    j2000, j1000, j1 = (int(np.searchsorted(pg, v)) for v in (2000, 1000, 1))
    n083 = 0
    worst = 0.0
    with open(L.ROOT / "results" / "083_opening1_remeasure" / "part3_linear.jsonl") as fh:
        for line in fh:
            r = json.loads(line)
            for x in r["neighbours"]:
                j = key[(r["id"], x["rho_index"], x["k"], 1 if "|isox|" in x["id"] else 0)]
                for a, b in ((x["lin_exc_2000"], obs["L"][j, j2000]), (x["lin_exc_1000"], obs["L"][j, j1000]),
                             (x["lin_first"], obs["L"][j, j1])):
                    worst = max(worst, abs(b / a - 1.0))
                n083 += 1
    # label_v2.linear_excursion (d01c_exact_spans.py) against d01b_linear_obs.py where the exact
    # span happens to lie on the grid of d01b
    xs, xl, xn = obs["x_span"], obs["x_L"], obs["x_nidx"]
    on_grid = np.isin(xs, pg)
    a = xl[on_grid]
    b = obs["L"][np.broadcast_to(xn[:, None, None], xs.shape)[on_grid], np.searchsorted(pg, xs[on_grid])]
    fin = np.isfinite(a) & np.isfinite(b)
    v2_vs_d01b = {"values_compared": int(fin.sum()),
                  "largest_relative_difference": float(np.max(np.abs(a[fin] / b[fin] - 1.0))) if fin.any() else None}
    out = {"records": i + 1, "labels_checked": 2 * (i + 1), "labels_that_differ_from_d03": diff,
           "label_v2_linear_excursion_vs_d01b": v2_vs_d01b,
           "experiment_083_neighbours_compared": n083, "experiment_083_largest_relative_difference": worst,
           "orbits_whose_Y_differs_from_d03": ydiff, "orbits_whose_Z_differs_from_d03": zdiff,
           "C_LINEAR": V2.C_LINEAR, "G_GROWTH": V2.G_GROWTH,
           "label_counts_final_horizon": {f"{k[0]}|{k[1]}": v for k, v in sorted(counts.items())}}
    L.write_json(L.OUT / "d04_check.json", out)
    print(json.dumps({k: v for k, v in out.items() if k != "label_counts_final_horizon"}))
    assert diff == 0 and ydiff == 0 and zdiff == 0


if __name__ == "__main__":
    main()
