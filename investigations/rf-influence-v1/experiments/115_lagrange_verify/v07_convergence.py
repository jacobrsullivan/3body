"""Experiment 115, step 7: does "the cap binds on no catalogue development orbit" survive a finer
evaluation grid of E_lin?

DEVELOPMENT PHASE, exploratory. For the 48 orbits of R3, the 38 of R2b (at least 20 turns of the
slower angle) and the 8 orbits with the largest rho_geo x E_lin of each of opened, R4 and pilot2:
E_lin again with the shape functional on every 4th phase and on every 8th phase with 90 angles
(the registered grid of capped_radius.py: every one of the 2,048 phases, 180 angles; experiment
113 used every 8th phase). One period of the linear-order variational equations
per orbit; no neighbour is run; reserved test orbits are refused (v02_frames.items).

Run from the campaign folder (about 3 minutes on 3 workers):
    nice -n 5 .env/bin/python -B experiments/115_lagrange_verify/v07_convergence.py --workers 3
Writes results/115_lagrange_verify/convergence_catalogue.csv and convergence_catalogue.json.
"""
from __future__ import annotations

import argparse
import multiprocessing as mp
import time

import v_lib as V
from v_lib import np


def work(item):
    out = {"set": item["set"], "id": item["orb"]["id"]}
    for tag, step, na in (("step4", 4, 180), ("step8", 8, 90)):
        fr = V.linear_frame(item["orb"], item["omega"], eval_step=step, n_angle=na)
        out["E_perp_" + tag] = V.E_lin(fr["c"], fr["w"], fr["pts_perp"])
    return out


def main():
    import pandas as pd
    import v02_frames as F
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--workers", type=int, default=3)
    a = ap.parse_args()
    nw = V.workers(a.workers)
    print(V.BANNER, flush=True)
    fr = pd.read_csv(V.OUT / "frames.csv")
    fr["prod"] = fr.rho_geo * fr.E_perp
    want = set()
    for s in ("R3", "R2b"):
        want |= {(s, i) for i in fr[fr["set"] == s].id}
    for s in ("opened", "R4", "pilot2"):
        want |= {(s, i) for i in fr[fr["set"] == s].sort_values("prod").id[-8:]}
    its = [it for it in F.items() if (it["set"], it["orb"]["id"]) in want]
    print(len(its), "orbits", flush=True)
    t0, rows = time.time(), []
    with mp.get_context("spawn").Pool(nw) as pool:
        for i, r in enumerate(pool.imap_unordered(work, its, chunksize=1)):
            rows.append(r)
            if (i + 1) % 30 == 0 or i + 1 == len(its):
                print(i + 1, "of", len(its), round(time.time() - t0), "s", flush=True)
    df = pd.DataFrame(rows).merge(fr[["set", "id", "E_perp", "E_turn", "E_full", "rho_geo", "rho_S2", "rho_cov_c"]], on=["set", "id"])
    df["ratio4"] = df.E_perp_step4 / df.E_perp
    df["ratio8"] = df.E_perp_step8 / df.E_perp
    df["prod"] = df.rho_geo * df.E_perp
    df.sort_values(["set", "id"]).to_csv(V.OUT / "convergence_catalogue.csv", index=False)
    out = {"status": V.BANNER, "orbits": int(len(df)), "by_set": {}}
    for s, g in df.groupby("set"):
        out["by_set"][s] = {"orbits": int(len(g)),
                            "E_perp on every 4th phase / registered grid: min, median, max": [float(g.ratio4.min()), float(g.ratio4.median()), float(g.ratio4.max())],
                            "E_perp on every 8th phase, 90 angles / registered grid: min, median, max": [float(g.ratio8.min()), float(g.ratio8.median()), float(g.ratio8.max())],
                            "largest rho_geo x E_perp, registered grid": float(g["prod"].max()),
                            "largest rho_geo x E_perp, every 4th phase": float((g.rho_geo * g.E_perp_step4).max()),
                            "orbits with rho_geo x E_perp above 1 on the registered grid": int((g["prod"] > 1.0).sum())}
    V.write_json(V.OUT / "convergence_catalogue.json", out)
    import json
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
