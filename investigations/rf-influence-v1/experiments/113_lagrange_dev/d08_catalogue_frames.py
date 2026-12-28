"""Experiment 113, step 8: the linear frames of the catalogue DEVELOPMENT orbits, so that a radius
defined on the Lagrange development set can be applied to them unchanged.

DEVELOPMENT PHASE. Sets: the five transfer sets of experiment 106 (opened family: the 141
linearly stable of the 417 sampled orbits; R4; pilot2; R3; R2b restricted to orbits whose slower
stability angle makes at least 20 turns within the horizon). For each orbit one period of the
first-order variational equations (d_linear.frame) from the stored reference state of the set's
prep.jsonl: mode projections c_j(phi), phase weights and the corner points of the first-order
excursion functionals. No neighbour is run and nothing is integrated for long. The candidate
lists of the coming test (experiment 102) are searched for id strings only, to assert that no
orbit computed on here is one of them (m_lib.test_orbit_ids of experiment 104).

Run from the campaign folder (resumable; 34 seconds on 3 workers):
    nice -n 5 .env/bin/python -B experiments/113_lagrange_dev/d08_catalogue_frames.py --workers 3
Writes results/113_lagrange_dev/catalogue_frames/<set>__<id>.npz and catalogue_linear.csv.
"""
from __future__ import annotations

import argparse
import multiprocessing as mp
import sys
import time

import d_lib as D
from d_lib import np

sys.path.insert(0, str(D.ROOT / "experiments" / "104_dev_master"))
SETS = ("opened", "R4", "pilot2", "R3", "R2b")
FR = D.OUT / "catalogue_frames"


def work(item):
    import d_linear as DL
    import m_lib as M
    t0 = time.process_time()
    orb, tw = item["orb"], item["twist"]
    fr = DL.frame(orb, tw["omega"])
    q = DL.orbit_linear_quantities(fr)
    stem = FR / f"{item['set']}__{M.safe_name(orb['id'])}"
    np.savez_compressed(str(stem) + ".npz", c=fr["c"], w=fr["w"], hull_shape=fr["hull_shape"], hull_rel_any=fr["hull_rel_any"],
                        sigma=np.array(fr["sigma"]), sigma_stored=np.array([int(s) for s in tw["sigma"]]),
                        omega=np.array(tw["omega"]), tau=np.array(tw["tau"], dtype=float), U=float(tw["action_unit"]),
                        kappa_1=fr["kappa_1"], kappa_2=fr["kappa_2"])
    return {"set": item["set"], "orbit_id": orb["id"], "kappa_exact_here": fr["kappa_1"] + fr["kappa_2"],
            "sigma_equals_stored": fr["sigma"] == [int(s) for s in tw["sigma"]],
            **{k: q[k] for k in ("E_lin", "E_lin_q10", "E_lin_q90", "D_lin", "D_lin_q10", "D_lin_q90", "E_lin_mode1_only", "E_lin_mode2_only")},
            "cpu": time.process_time() - t0}


def main():
    import pandas as pd
    import m_lib as M
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--workers", type=int, default=3)
    a = ap.parse_args()
    w = D.workers(a.workers)
    print(D.BANNER, flush=True)
    FR.mkdir(parents=True, exist_ok=True)
    master = pd.read_parquet(M.OUT / "dev_orbits.parquet")
    banned = M.test_orbit_ids()
    items = []
    for name in SETS:
        prep = M.prep_by_id(name)
        rows = master[master.set == name]
        if name == "R2b":
            rows = rows[rows.turns_slow_angle >= 20.0]
        for oid in rows.orbit_id:
            assert oid not in banned, "a reserved test orbit"
            p = prep[oid]
            assert p["twist"]["status"] == "ok"
            items.append({"set": name, "orb": p["orb"], "twist": {k: p["twist"][k] for k in ("omega", "sigma", "tau", "action_unit")}})
    out_csv = D.OUT / "catalogue_linear.csv"
    done = pd.read_csv(out_csv) if out_csv.exists() else pd.DataFrame(columns=["set", "orbit_id"])
    have = set(zip(done.set, done.orbit_id))
    todo = [it for it in items if (it["set"], it["orb"]["id"]) not in have]
    todo.sort(key=lambda it: -it["orb"]["steps_per_period"])
    print(len(items), "orbits,", len(todo), "to do", flush=True)
    t0, rows = time.time(), done.to_dict("records")
    with mp.get_context("spawn").Pool(w) as pool:
        for i, r in enumerate(pool.imap_unordered(work, todo, chunksize=1)):
            rows.append(r)
            if (i + 1) % 40 == 0 or i + 1 == len(todo):
                pd.DataFrame(rows).to_csv(out_csv, index=False)
                print(i + 1, "of", len(todo), round(time.time() - t0), "s", flush=True)
    df = pd.DataFrame(rows).merge(master[["set", "orbit_id", "kappa_exact"]], on=["set", "orbit_id"], how="left")
    print("orbits", len(df), "; largest relative difference of kappa_exact from the master table %.2e; Krein signs equal to stored: %d of %d" % (
        (df.kappa_exact_here / df.kappa_exact - 1).abs().max(), int(df.sigma_equals_stored.sum()), len(df)))


if __name__ == "__main__":
    main()
