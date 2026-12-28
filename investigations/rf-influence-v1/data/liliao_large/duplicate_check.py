"""Are the "scale-invariant duplicate groups" of the spatial catalogue really the same orbit?

validate.py --all lists groups of records of ``spatial10059`` with equal masses whose
T|E|^(3/2) and |L||E|^(1/2) both agree to 1e-8 (validation_full.json). Two numbers agreeing is
strong but indirect evidence. This script adds two further numbers that are invariant under
scaling, rotation, reflection, time shift, time reversal and exchange of the equal bodies 1, 2:

    a = <I> E^2          I = sum_i m_i |r_i - r_cm|^2   (time average over one period)
    b = <r_12> |E|       r_12 = distance of the two equal bodies

Time averages use the trapezoid rule on N uniform points over exactly one period (spectrally
accurate for a periodic analytic function; computed with N and 2N points to show convergence).
Double precision: for the long, round-off-sensitive orbits agreement is limited to about 1e-6.

It also reports whether the members of a group carry the same S/U flag. Writes
sealed/duplicate_check.json. Usage: python duplicate_check.py [--nproc N]

SEALED DATA (notes/11_completeness_review.md, finding 2b; data/SEALED_FILES.md). This script
reads the source's S/U flags of ``spatial10059``, a lock-box subset, with the source's own
loader. It refuses to start unless RFI_UNSEAL_LOCKBOX is set, which PROTOCOL.md section 4
allows only in an authorised opening of that subset. Its input (the duplicate groups written by
``validate.py --only-all`` on 24 December 2026) and its output lie in sealed/; nothing with a
flag in it is printed. The open copy of the groups, ids only, is duplicate_groups_ids.json
(written by data/strip_sealed_copies.py).
"""
from __future__ import annotations

import argparse
import datetime
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import loader  # noqa: E402
import validate as V  # noqa: E402

N_GRID = 8192


def averages(rec):
    dim = rec["dim"]
    m = np.asarray(rec["masses"])
    z0 = V.flatten(rec)
    E, L = V.energy_L(z0, rec["masses"], dim)
    ta = V.integrator(dim)
    ta.time = 0.0
    ta.pars[:] = rec["masses"]
    ta.state[:] = z0
    grid = np.linspace(0.0, rec["period"], 2 * N_GRID + 1)
    out = ta.propagate_grid(grid)[-1]
    q = out[:-1, : 3 * dim].reshape(-1, 3, dim)          # drop the end point (periodic)
    inertia = np.sum(m[None, :, None] * q * q, axis=(1, 2))
    r12 = np.linalg.norm(q[:, 0] - q[:, 1], axis=1)
    res = {"id": rec["id"], "E": E}
    for name, f, scale in (("I_E2", inertia, E * E), ("r12_absE", r12, abs(E))):
        res[name] = float(f.mean() * scale)                # 2N points
        res[name + "_halfgrid"] = float(f[::2].mean() * scale)   # N points
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--nproc", type=int, default=max(1, (os.cpu_count() or 2) - 2))
    args = ap.parse_args()
    if not os.environ.get("RFI_UNSEAL_LOCKBOX"):
        sys.exit("REFUSED: duplicate_check.py reads the source's flags of the lock-box subset "
                 "spatial10059. Run it only in an authorised opening of that subset "
                 "(PROTOCOL.md section 4; data/SEALED_FILES.md).")
    # the stripped copy beside this script no longer holds the groups of the lock-box subset
    full = json.load(open(os.path.join(HERE, "sealed", "validation_full.json")))
    groups = full["subsets"]["spatial10059"]["scale_invariant_duplicate_groups"]
    recs = {r["id"]: r for r in loader.load("spatial10059")}
    ids = sorted({i for g in groups for i in g["ids"]})
    import multiprocessing as mp

    with mp.get_context("spawn").Pool(args.nproc) as pool:
        rows = pool.map(averages, [recs[i] for i in ids], chunksize=8)
    av = {r["id"]: r for r in rows}
    out_groups = []
    for g in groups:
        members = g["ids"]
        flags = [recs[i]["given"]["stability"] for i in members]
        rel = {}
        for name in ("I_E2", "r12_absE"):
            vals = [av[i][name] for i in members]
            rel[name] = (max(vals) - min(vals)) / abs(np.mean(vals))
        conv = max(abs(av[i][n] - av[i][n + "_halfgrid"]) / abs(av[i][n])
                   for i in members for n in ("I_E2", "r12_absE"))
        out_groups.append({
            "ids": members,
            "names": [recs[i]["given"]["name"] for i in members],
            "periods": [recs[i]["period"] for i in members],
            "flags": flags,
            "flags_agree": len(set(flags)) == 1,
            "rel_spread_I_E2": rel["I_E2"],
            "rel_spread_r12_absE": rel["r12_absE"],
            "quadrature_convergence": conv,
            "confirmed_same_orbit_1e-5": bool(max(rel.values()) < 1e-5),
        })
    n_conf = sum(g["confirmed_same_orbit_1e-5"] for g in out_groups)
    summary = {
        "created_utc": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "n_groups": len(out_groups),
        "n_records_in_groups": len(ids),
        "n_redundant_records": len(ids) - len(out_groups),
        "n_groups_confirmed_by_two_more_invariants_at_1e-5": int(n_conf),
        "n_groups_not_confirmed": len(out_groups) - int(n_conf),
        "n_groups_with_conflicting_stability_flags": int(
            sum(not g["flags_agree"] for g in out_groups)),
        "groups_with_conflicting_stability_flags": [g for g in out_groups
                                                    if not g["flags_agree"]],
        "groups_not_confirmed": [g for g in out_groups if not g["confirmed_same_orbit_1e-5"]],
        "groups": out_groups,
    }
    out_path = os.path.join(HERE, "sealed", "duplicate_check.json")
    with open(out_path, "w") as fh:
        json.dump(summary, fh, indent=1)
    # print nothing that holds a flag or a count built from flags
    print(json.dumps({k: v for k, v in summary.items()
                      if k in ("created_utc", "n_groups", "n_records_in_groups", "n_redundant_records",
                               "n_groups_confirmed_by_two_more_invariants_at_1e-5",
                               "n_groups_not_confirmed")}, indent=1))
    print("wrote", out_path, "(sealed; then run data/strip_sealed_copies.py)")


if __name__ == "__main__":
    main()
