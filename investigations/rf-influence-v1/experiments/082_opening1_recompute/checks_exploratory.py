#!/usr/bin/env python3
"""Experiment 082: integrity checks of the stage files and EXPLORATORY, post-hoc diagnostics.

Nothing here is a confirmatory result. Part X1-X3 check that the stage files are what PROTOCOL
section 7 says was run; part X4 cross-checks the exact bound of bar (ii) for the observed case
with a general-purpose optimiser; part X5 describes the sampled linearly stable orbits with
margin above 1e-2 that have Y = 0 (post-hoc description, no test).

Usage: .env/bin/python experiments/082_opening1_recompute/checks_exploratory.py
Output: results/082_opening1_recompute/exploratory.json
"""
import json
import math
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import recompute as rc  # noqa: E402
import exact_bound as eb  # noqa: E402

X = {"tag": "EXPLORATORY / integrity checks; not confirmatory"}
R = json.load(open(rc.OUT / "recompute.json"))
sample = json.load(open(rc.RUN / "sample.json"))["sample"]
S = {o["id"]: o for o in sample}
prep = {d["id"]: d for d in rc.jl(rc.RUN / "prep.jsonl")}

# X1 neighbours: distance, tolerance, precision, length, thresholds ties
c = Counter(); maxdev = 0.0; ties = Counter(); tmax = 0.0; spp = Counter()
exc_ratio_regular = []
for d in rc.jl(rc.RUN / "neighbours.jsonl"):
    c[(d["tol"], d["prec"], d["normal_dim"])] += 1
    maxdev = max(maxdev, abs(d["norm"] / d["rho"] - 1.0))
    spp[d["samples_per_period"]] += 1
    h = d["horizons"]["2000"]
    if d["status"] == "completed":
        tmax = max(tmax, abs(d["t_end"] - 2000.0))
    if h.get("alive"):
        if h["megno"] == 3.0: ties["megno == 3.0"] += 1
        if h["energy_err"] == 1e-9: ties["energy == 1e-9"] += 1
        r = h["excursion"] / d["excursion_first_period"]
        for b in (10.0, 30.0, 100.0):
            if h["excursion"] == b * d["excursion_first_period"]: ties[f"excursion == {b} x first"] += 1
            if abs(r / b - 1) < 0.01: ties[f"excursion within 1 % of {b} x first"] += 1
        if abs(h["megno"] / 3.0 - 1) < 0.01: ties["megno within 1 % of 3.0"] += 1
X["X1_neighbours"] = {"tol_prec_normaldim": {str(k): v for k, v in c.items()}, "max_rel_dev_norm_from_rho": maxdev,
                      "completed_t_end_max_dev_from_2000_periods": tmax, "samples_per_period": {str(k): v for k, v in spp.items()},
                      "threshold_ties_and_near_ties_at_N_2000": dict(ties)}

# X2 prep: closure of the reference states by final stratum
cl = defaultdict(list)
for o in sample:
    cl[o["stratum"]].append(prep[o["id"]]["refine"]["closure_used"])
X["X2_closure_of_reference_state_by_final_stratum"] = {
    s: {"n": len(v), "median": float(np.median(v)), "max": float(np.max(v)), "above_1e-12": int(np.sum(np.array(v) > 1e-12))}
    for s, v in cl.items()}

# X3 hcompress: K = 64 margins of the 141 linearly stable sampled orbits
hc = {d["id"]: d for d in rc.jl(rc.RUN / "hcompress.jsonl")}
st = [o["id"] for o in sample if o["verdict"] == "stable"]
m64 = np.array([float(hc[i]["K"]["64"]["margin"]) for i in st])
X["X3_C1_K64_margin_of_linearly_stable_sampled"] = {"n": len(st), "max": float(m64.max()), "median": float(np.median(m64)), "min": float(m64.min()),
                                                    "table_err_max": float(max(hc[i]["table_err"] for i in st)),
                                                    "note": "every one of the 141 is predicted linearly unstable at K = 64 (largest truncated margin negative)"}

# X4 the exact bound of bar (ii) for the observed case, by SLSQP from 12 starts
b = R["c_h_regular"]["labels"]["primary"]["bar_ii"]
X["X4_bar_ii_bound_cross_check"] = {"kkt": b["exact_upper_95"], "slsqp": float(eb._slsqp_upper(b["k"], b["n"], b["weights"])),
                                    "one_stratum_un5_only_times_weight_share": eb.clopper_pearson_upper(0, 64) * b["weights"][4] / sum(b["weights"])}
for lab in ("departure_100", "departure_off"):
    bb = R["c_h_regular"]["labels"][lab]["bar_ii"]
    X[f"X4_bar_ii_bound_cross_check_{lab}"] = {"kkt": bb["exact_upper_95"], "slsqp": float(eb._slsqp_upper(bb["k"], bb["n"], bb["weights"]))}

# X5 EXPLORATORY: top stratum (margin > 1e-2), Y = 1 against Y = 0
top = [o["id"] for o in sample if o["stratum"] == "st4"]
def desc(ids):
    f = lambda key: [prep[i]["scores"][key] for i in ids]
    q = lambda v: [float(x) for x in np.quantile(v, [0, 0.25, 0.5, 0.75, 1])]
    return {"n": len(ids), "S0_margin_quartiles": q(f("S0_margin")), "S4_quartiles": q(f("S4_combined")), "S2_quartiles": q(f("S2_twist_reach")),
            "dmin_over_rmax_quartiles": q([prep[i]["features"]["dmin_over_rmax"] for i in ids]),
            "closure_used_max": float(max(prep[i]["refine"]["closure_used"] for i in ids)),
            "rho50_kind": dict(Counter(R["orbits"][i]["primary"]["rho50_kind"] for i in ids)),
            "Y_departure_off": int(sum(R["orbits"][i]["departure_off"]["Y"] for i in ids))}
y1 = [i for i in top if R["orbits"][i]["primary"]["Y"] == 1]; y0 = [i for i in top if R["orbits"][i]["primary"]["Y"] == 0]
X["X5_top_stratum_Y1"] = desc(y1); X["X5_top_stratum_Y0"] = desc(y0)
s4 = np.array([prep[i]["scores"]["S4_combined"] for i in top]); s2 = np.array([prep[i]["scores"]["S2_twist_reach"] for i in top])
yy = np.array([R["orbits"][i]["primary"]["Y"] for i in top])
ys = np.array([R["orbits"][i]["primary"]["n_regular"][2] / 64 for i in top])
X["X5_top_stratum_spearman_share_at_1e-4"] = {"with_S4": rc.spearman(s4, ys), "with_S2": rc.spearman(s2, ys),
                                               "with_S0": rc.spearman([prep[i]["scores"]["S0_margin"] for i in top], ys)}
json.dump(X, open(rc.OUT / "exploratory.json", "w"), indent=1)
print(json.dumps(X, indent=1))
