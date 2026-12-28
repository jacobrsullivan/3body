"""DEVELOPMENT, exploratory. Step 3: every raw candidate radius for every development orbit.

Reads results/104_dev_master/dev_orbits.parquet, results/105_refine_geometry/cmodes/,
tuned.json and primitive.csv. Writes results/105_refine_geometry/candidates.csv and .parquet: one row per
(set, orbit) of the sets opened, R2b, R3, R4, pilot1, pilot2 with the columns of g_cands.RAW,
the measured rho_50 (label v2) and its code, and descriptive columns of the cloud:
  share_never_first   share of the rays that never meet a line of order <= 4 (both sides)
  first_line_*        the line (of the primitive orbit) that is the first one for the largest
                      share of the rays (k1, k2, n, order, type, share of rays)
  frac_line_*         the same for the level of `frac_prim` (lam / f_order)
  edge_distance       smallest distance of a stability angle of the primitive orbit from 0 or
                      1/2, in turns per primitive period (|d| / order over the single-mode lines
                      of order 1 and 2, divided by the number of circuits)
  conv_first_full     `first` on the full grid (2,048 phases x 128 directions), a convergence check
Run: nice -n 5 .env/bin/python experiments/105_refine_geometry/g03_candidates.py --workers 5
"""
import argparse
import json
import multiprocessing as mp
import time

import numpy as np
import pandas as pd

import g_cands as GC
import g_geom as GG
import g_lib as GL
from g_lib import M

_T = {}


def work(rec):
    r = rec
    cm = np.load(GL.CMODES / f"{r['set']}__{M.safe_name(r['orbit_id'])}.npz")
    inp = GC.orbit_inputs(r, cm)
    xi = GG.directions()
    out = {"set": r["set"], "orbit_id": r["orbit_id"]}
    out.update(GC.compute_all(inp, _T["tuned"], xi))
    # descriptive: which line of the primitive orbit is met first, and the distance to the edge
    a, wt = GG.cloud(inp["c"], inp["w"], inp["sigma"], inp["U"], xi, GC.PHASE_STEP)
    lines = GG.resonance_lines(inp["omega"], inp["sigma"], inp["tau"] * inp["U"], 4, "both", inp["mult"], inp["m"])
    lam = GG.lam_table(a, lines)
    top = lam.argmax(axis=1)
    met = lam.max(axis=1) > 0
    out["share_never_first"] = float(wt[~met].sum())
    sh = np.bincount(top[met], weights=wt[met], minlength=len(lines))
    b = int(sh.argmax())
    ln = lines[b]
    out.update(first_line_k1=ln["k"][0], first_line_k2=ln["k"][1], first_line_n=ln["n"], first_line_order=ln["order"],
               first_line_type=ln["type"], first_line_side=ln["side"], first_line_share=float(sh[b]),
               n_lines=len(lines))
    F = GC.frac_table(_T["tuned"])
    lev = lam / np.array([F[l_["order"]] for l_ in lines])[None, :]
    topf = lev.argmax(axis=1)
    metf = lev.max(axis=1) > 0
    shf = np.bincount(topf[metf], weights=wt[metf], minlength=len(lines))
    bf = int(shf.argmax())
    lf = lines[bf]
    out.update(frac_line_k1=lf["k"][0], frac_line_k2=lf["k"][1], frac_line_n=lf["n"], frac_line_order=lf["order"],
               frac_line_type=lf["type"], frac_line_share=float(shf[bf]))
    out["edge_distance"] = min(abs(l_["d"]) / (l_["order"] * inp["mult"]) for l_ in lines
                               if l_["type"] == "single" and l_["order"] <= 2)
    out["conv_first_full"] = GC.compute_all(inp, None, xi, phase_step=1, names=("first",))["first"]
    return out


def init(tuned):
    _T["tuned"] = tuned


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--workers", type=int, default=GL.MAX_WORKERS)
    args = ap.parse_args()
    t0 = time.time()
    tuned = json.loads((GL.OUT / "tuned.json").read_text())
    D = pd.read_parquet(GL.MASTER / "dev_orbits.parquet")
    D = D[D["set"].isin(GL.SETS_USED)].reset_index(drop=True)
    P = pd.read_csv(GL.OUT / "primitive.csv")[["set", "orbit_id", "prim_mult", "m_1", "m_2"]]
    D = D.merge(P, on=["set", "orbit_id"], validate="one_to_one")
    banned = M.test_orbit_ids()
    assert not (set(D["orbit_id"]) & banned)
    need = ["set", "orbit_id", "omega_1", "omega_2", "sigma_1", "sigma_2", "tau_11", "tau_12", "tau_21", "tau_22", "U",
            "kappa_1", "kappa_2", "kappa_exact", "L", "n_final", "prim_mult", "m_1", "m_2"]
    recs = D[need].to_dict("records")
    with mp.Pool(max(1, min(args.workers, GL.MAX_WORKERS)), initializer=init, initargs=(tuned,)) as pool:
        rows = pool.map(work, recs, chunksize=4)
    C = pd.DataFrame(rows)
    keep = ["set", "orbit_id", "rho50_v2_final", "rho50_code_v2_final", "turns_slow_angle", "n_final", "rho_S2", "prim_mult", "m_1", "m_2"]
    C = D[keep].merge(C, on=["set", "orbit_id"], validate="one_to_one")
    assert np.allclose(C["ref_S2"], C["rho_S2"], rtol=1e-9), "rho_S2 recomputed here differs from the master table"
    C = C.drop(columns=["rho_S2"])
    one = C["prim_mult"] == 1
    assert np.allclose(C.loc[one, "S2_prim"], C.loc[one, "ref_S2"], rtol=1e-9), "S2 from the axis rays differs from rho_S2"
    C.to_parquet(GL.OUT / "candidates.parquet", index=False)
    C.to_csv(GL.OUT / "candidates.csv", index=False)
    conv = np.abs(np.log(C["conv_first_full"] / C["first"]))
    print(len(C), "orbits;", round(time.time() - t0), "s; ref_S2 equals the master table's rho_S2;",
          "largest |ln(first on the full grid / first)| =", float(conv[np.isfinite(conv)].max()))
    for n in GC.RAW:
        print(f"{n:16s} orbits without a finite radius:", int((~np.isfinite(C[n])).sum()))


if __name__ == "__main__":
    main()
