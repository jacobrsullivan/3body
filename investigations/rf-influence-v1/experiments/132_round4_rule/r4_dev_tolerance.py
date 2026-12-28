"""Round 4, rule library: how far the registered numbers move under two changes that a second
code written from the text cannot avoid, on all 855 in-scope development orbits.

DEVELOPMENT DATA ONLY (r4_dev.py). No neighbour is integrated; nothing here is a test result.

For every orbit, at the registered cloud (1,024 directions per phase, seed 1):
    tol15   the integrator tolerance 1e-15 in place of 1e-18
    pert    every coordinate of the starting state multiplied by 1 + 1e-13 x (a uniform number
            in [-1, 1]); numbers from numpy.random.default_rng([20261227, 134, i]), i the
            position of the orbit in the list of r4_dev.all_records()
each compared with the stored registered numbers of results/132_round4_rule/dev_per_orbit.csv.
The scout measured the same two changes on the first 256 directions of each phase.

Run:  ../../.env/bin/python -B r4_dev_tolerance.py --workers 4
Writes results/132_round4_rule/dev_tolerance_per_orbit.csv and dev_tolerance_tables.md.
"""
from __future__ import annotations

import argparse
import multiprocessing as mp
import time

import numpy as np
import pandas as pd

import r4_dev as D
import r4_rule as R

RADII = ("P_R", "P_V", "rho_geo", "rho_res", "E_perp")


def work(job):
    i, rec, ref = job
    row = {"key": rec["key"], "set": rec["set"]}
    try:
        ot = R.predict(rec["orb"], rec["twist"], rec["K"], rec["m"], second_seed=None, tol=1e-15)
        rng = np.random.default_rng([20261227, 134, i])
        x0 = np.asarray(rec["orb"]["state0"], dtype=float)
        orb_p = dict(rec["orb"], state0=(x0 * (1.0 + 1e-13 * rng.uniform(-1.0, 1.0, 12))).tolist())
        op = R.predict(orb_p, rec["twist"], rec["K"], rec["m"], second_seed=None)
        for q in RADII:
            row["rel_%s_tol15" % q] = abs(ot[q] / ref[q] - 1.0)
            row["rel_%s_pert" % q] = abs(op[q] / ref[q] - 1.0)
        row["flags_equal"] = int(all(o[f] == ref[f] for o in (ot, op) for f in ("cap_binds_R", "cap_binds_V", "definite_carrier_R")))
        row["run_status"] = "ok"
    except Exception as exc:  # noqa: BLE001
        row["run_status"] = "error"
        row["error"] = repr(exc)[:300]
    return row


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--workers", type=int, default=4)
    a = ap.parse_args()
    assert 1 <= a.workers <= 4
    ref = pd.read_csv(D.OUT / "dev_per_orbit.csv").set_index("key")
    recs = D.all_records()
    jobs = [(i, r, {q: ref.loc[r["key"], q] for q in RADII + ("cap_binds_R", "cap_binds_V", "definite_carrier_R")}) for i, r in enumerate(recs)]
    t0 = time.time()
    with mp.Pool(a.workers) as pool:
        rows = list(pool.imap(work, jobs, chunksize=4))
    t = pd.DataFrame(rows)
    t.to_csv(D.OUT / "dev_tolerance_per_orbit.csv", index=False)
    md = ["# Two unavoidable changes on the 855 development orbits, registered cloud: tables\n",
          "Built by `experiments/132_round4_rule/r4_dev_tolerance.py` with library `%s`. Development data. Differences are relative, |a / b - 1|, against the stored registered "
          "numbers (1,024 directions per phase, seed 1).\n" % R.VERSION,
          "| What is changed | quantity | orbits | median | 99 % point | largest | orbits above 1e-6 | above 1e-5 | above 1e-4 |\n|---|---|---|---|---|---|---|---|---|"]
    for tag, name in (("tol15", "integrator tolerance 1e-15 in place of 1e-18"), ("pert", "starting state changed by a relative 1e-13")):
        for q in RADII:
            d = t["rel_%s_%s" % (q, tag)].to_numpy(float)
            md.append(f"| {name} | {q} | {int(np.isfinite(d).sum())} | {np.nanmedian(d):.1e} | {np.nanpercentile(d, 99):.1e} | {np.nanmax(d):.1e} | {int((d > 1e-6).sum())} | {int((d > 1e-5).sum())} | {int((d > 1e-4).sum())} |")
    md.append("\nLargest difference per set (P_R, then P_V), starting state changed: " + "; ".join(
        f"{s} {t[t['set'] == s]['rel_P_R_pert'].max():.1e}, {t[t['set'] == s]['rel_P_V_pert'].max():.1e}" for s in D.R3_SETS + D.DEV_SETS) + ".")
    md.append("\nLargest difference per set (P_R, then P_V), integrator tolerance changed: " + "; ".join(
        f"{s} {t[t['set'] == s]['rel_P_R_tol15'].max():.1e}, {t[t['set'] == s]['rel_P_V_tol15'].max():.1e}" for s in D.R3_SETS + D.DEV_SETS) + ".")
    md.append(f"\nFlags (cap smaller for each form, sign-definite carrier) unchanged on {int((t['flags_equal'] == 1).sum())} of {len(t)} orbits. "
              f"Errors: {int((t['run_status'] != 'ok').sum())}. Wall time {time.time() - t0:.0f} s on {a.workers} processes.\n")
    (D.OUT / "dev_tolerance_tables.md").write_text("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
