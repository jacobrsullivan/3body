"""Extra checks on the source "liliao_large" that go beyond closure (double precision, fast).

1. Sub-period census. For every record of the spatial catalogue and of roadmap case 1, and for
   N_PLANAR random records of the two other planar subsets, compare the rotation-invariant
   description of the state at t = T/k (k = 2..6) with that at t = 0, with the bodies as
   labelled and, where two masses are equal, with those two bodies exchanged. A match means that
   the stated T is k times a shorter RELATIVE period (the configuration recurs earlier up to a
   rotation or reflection, possibly with two equal bodies exchanged). The stated T is still the
   period in the inertial frame for labelled bodies (that is what validate.py confirms).
   The invariants do not distinguish a rotation from a reflection.
   A match is counted at tolerance 1e-4 ("near") and 1e-9 ("exact to integration accuracy").
   Separately, the plain return distance |z(T/k) - z(0)| (same frame, same labels) is recorded:
   if it stays of order 1 the stated T is the minimal period in the inertial frame.

2. Mass-exchange duplicates in the planar catalogues are NOT searched (body 3 is pinned at the
   origin and m3 = 1 throughout, so the labelling is fixed by the convention).

Writes extra_checks.json next to this file. Usage: python extra_checks.py [--nproc N]
"""
from __future__ import annotations

import argparse
import collections
import datetime
import json
import os
import random
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import loader  # noqa: E402
import validate as V  # noqa: E402

SEED = 20261224
N_PLANAR = 3000
KMAX = 6
TOL_NEAR = 1e-4
TOL_EXACT = 1e-9
TOL_PLAIN = 1e-5       # plain return |z(T/k) - z(0)| below this: T is k times a shorter period


def _inv(z, dim, perm):
    q = z[: 3 * dim].reshape(3, dim)[list(perm)]
    v = z[3 * dim:].reshape(3, dim)[list(perm)]
    out = []
    for i, j in ((0, 1), (0, 2), (1, 2)):
        dq, dv = q[i] - q[j], v[i] - v[j]
        out += [float(np.linalg.norm(dq)), float(dq @ dv), float(dv @ dv)]
    return np.array(out)


def census_one(rec):
    dim = rec["dim"]
    m = rec["masses"]
    z0 = V.flatten(rec)
    perms = {"identity": (0, 1, 2)}
    if m[0] == m[1]:
        perms["swap12"] = (1, 0, 2)
    if m[0] == m[2]:
        perms["swap13"] = (2, 1, 0)
    if m[1] == m[2]:
        perms["swap23"] = (0, 2, 1)
    if m[0] == m[1] == m[2]:
        perms["cycle123"] = (1, 2, 0)
        perms["cycle132"] = (2, 0, 1)
    i0 = _inv(z0, dim, (0, 1, 2))
    ta = V.integrator(dim)
    ta.time = 0.0
    ta.pars[:] = m
    ta.state[:] = z0
    res = {}
    direct = {}
    for k in range(KMAX, 1, -1):
        ta.propagate_until(rec["period"] / k)
        zt = np.array(ta.state)
        for name, p in perms.items():
            res[f"{k}:{name}"] = float(np.max(np.abs(_inv(zt, dim, p) - i0)))
        # plain return to the starting state (same frame, same labels, no rotation)
        direct[k] = float(np.max(np.abs(zt - z0)))
    best = min(res, key=res.get)
    E, L = V.energy_L(z0, m, dim)
    return {"id": rec["id"], "best": best, "best_mismatch": res[best],
            "direct_min": min(direct.values()),
            # every k for which the orbit has already returned at T/k (inertial frame)
            "direct_ks": [k for k, v in direct.items() if v < TOL_PLAIN],
            "m3": m[2], "T_absE_1p5": rec["period"] * abs(E) ** 1.5,
            "absL_absE_0p5": float(np.linalg.norm(L)) * abs(E) ** 0.5,
            # The source's flag is no longer read here (notes/11_completeness_review.md, finding
            # 2b): this census covers lock-box subsets. Until 25 December 2026 the value was
            # rec["given"].get("linearly_stable"); the output of that run lies in
            # sealed/extra_checks.json (data/SEALED_FILES.md). With None the table
            # "by_symmetry_and_flag" below only counts symmetry classes.
            "flag": None}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--nproc", type=int, default=max(1, (os.cpu_count() or 2) - 2))
    args = ap.parse_args()
    rng = random.Random(SEED)
    out = {
        "created_utc": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "method": "rotation/reflection-invariant state description at T/k, k = 2..%d, versus "
                  "t = 0; double precision, tol %g" % (KMAX, V.TOL),
        "tolerances": {"near": TOL_NEAR, "exact": TOL_EXACT},
        "seed": SEED,
        "subsets": {},
    }
    import multiprocessing as mp

    with mp.get_context("spawn").Pool(args.nproc) as pool:
        for s in ("nonhier135445", "roadmap_case1", "roadmap_case2", "spatial10059"):
            recs = loader.load(s)
            if s in ("nonhier135445", "roadmap_case2"):
                recs = [recs[i] for i in sorted(rng.sample(range(len(recs)), N_PLANAR))]
            rows = pool.map(census_one, recs, chunksize=50)
            near = collections.Counter(r["best"] for r in rows if r["best_mismatch"] < TOL_NEAR)
            exact = collections.Counter(r["best"] for r in rows if r["best_mismatch"] < TOL_EXACT)
            near_vals = [r["best_mismatch"] for r in rows if r["best_mismatch"] < TOL_NEAR]
            sub = {
                "n_checked": len(rows),
                "n_with_subperiod_near": int(sum(near.values())),
                "n_with_subperiod_exact": int(sum(exact.values())),
                "near_by_k_and_permutation": dict(sorted(near.items())),
                "exact_by_k_and_permutation": dict(sorted(exact.items())),
                "near_mismatch_quantiles_min_med_max": (
                    [float(x) for x in np.quantile(near_vals, [0, 0.5, 1])] if near_vals else []),
                "smallest_mismatch_among_the_rest": float(
                    min([r["best_mismatch"] for r in rows if r["best_mismatch"] >= TOL_NEAR],
                        default=float("nan"))),
                # is the stated T a multiple of a shorter period IN THE INERTIAL FRAME?
                # smallest |z(T/k) - z(0)|_max over all checked records and k = 2..KMAX
                "smallest_plain_return_distance_at_T_over_k": float(
                    min(r["direct_min"] for r in rows)),
            }
            if s == "spatial10059":
                # records whose stated T is a multiple of the true inertial period
                mult = {r["id"]: max(r["direct_ks"]) for r in rows if r["direct_ks"]}
                sub["n_with_T_a_multiple_of_a_shorter_inertial_period"] = len(mult)
                sub["multiplicity_counts"] = dict(sorted(collections.Counter(
                    str(k) for k in mult.values()).items()))
                sub["ids_with_T_a_multiple_of_a_shorter_inertial_period"] = mult
                # is the once-traversed orbit also a row of the catalogue? (same m3, same
                # scale-invariant angular momentum, scale-invariant period smaller by k)
                listed = {}
                for r in rows:
                    if not r["direct_ks"]:
                        continue
                    k = max(r["direct_ks"])
                    for o in rows:
                        if (o["m3"] == r["m3"] and o["id"] != r["id"]
                                and abs(o["T_absE_1p5"] * k - r["T_absE_1p5"])
                                < 1e-6 * r["T_absE_1p5"]
                                and abs(o["absL_absE_0p5"] - r["absL_absE_0p5"])
                                < 1e-6 * max(r["absL_absE_0p5"], 1e-9)):
                            listed.setdefault(r["id"], []).append(o["id"])
                sub["multiple_covers_whose_single_orbit_is_also_listed"] = listed
                sub["n_multiple_covers_whose_single_orbit_is_also_listed"] = len(listed)
                sub["ids_with_subperiod_near"] = {r["id"]: r["best"] for r in rows
                                                  if r["best_mismatch"] < TOL_NEAR}
                st = collections.Counter(
                    (r["best"] if r["best_mismatch"] < TOL_NEAR else "none", r["flag"])
                    for r in rows)
                sub["by_symmetry_and_flag"] = {f"{k[0]}|stable={k[1]}": v
                                               for k, v in sorted(st.items(), key=str)}
            out["subsets"][s] = sub
            print(s, json.dumps({k: v for k, v in sub.items()
                                 if not k.startswith(("ids_", "multiple_covers_"))}), flush=True)
    with open(os.path.join(HERE, "extra_checks.json"), "w") as fh:
        json.dump(out, fh, indent=1)


if __name__ == "__main__":
    main()
