"""Experiment 118, step 2: rho_geo, rho_S2, rho_cov x 0.637, E_perp, K and m, h3_max and N3
recomputed with this experiment's own code (final_candidates.py) and compared with the stored
values of experiments 104 to 117. DEVELOPMENT PHASE; nothing here is frozen.

Orbits: the 53 in-scope orbits of the hier114 development set, the 55 linearly stable Lagrange
development orbits, and 12 catalogue development orbits (3 opened, 3 R4, 2 pilot2, 2 R3, 2 R2b
chosen by numpy.random.default_rng([20270118, 1]) from the ids of each set in sorted order).
The task asks for 12 of each family; the two generated families are done in full because the
constant c_N rests on 24 of the Lagrange orbits and the rule on all 53 hier114 orbits.

Taken from the stored preparation rows, not recomputed: the stability angles, Krein signs, twist
matrix and U = T |H| (rfi.normal_form.analyse, code of the freeze of 24 December), the orbit scales ell and u.

Writes results/118_cap_judge/recompute.csv (the comparison with the stored values is made by
       j05_attack.py: attack.json, key D_record_or_orbit / recomputation_against_stored_values)
Run    nice -n 5 .env/bin/python -B experiments/118_cap_judge/j02_recompute.py --workers 4
       (about 4 minutes wall on 4 workers)
"""
import argparse
import math
import multiprocessing as mp
import time

import pandas as pd

import j_lib as J
from j_lib import FC, np

N_CATALOGUE = {"opened": 3, "R4": 3, "pilot2": 2, "R3": 2, "R2b": 2}
EXTRA_CLOUD_SEEDS = ((20270118, 11), (20270118, 12), (20270118, 13), (20270118, 14))


def catalogue_pick():
    fr = pd.read_csv(J.R115 / "frames.csv")
    rng = np.random.default_rng([J.SEED, 1])
    out = []
    for name in J.CAT_SETS:
        ids = sorted(fr[fr["set"] == name].id)
        out += [(name, ids[i]) for i in sorted(rng.choice(len(ids), N_CATALOGUE[name], replace=False))]
    return out


def prep_rows(set_name, wanted):
    if set_name == "hier114":
        rows = J.read_jsonl(J.R116 / "dev_prep.jsonl")
    elif set_name == "lagrange":
        rows = J.read_jsonl(J.R113 / "dev_prep.jsonl") + J.read_jsonl(J.R111 / "pilot_prep.jsonl")
    else:
        rows = J.read_jsonl(J.CATALOGUE_PREP[set_name])
    out = {}
    for p in rows:
        if p.get("id") in wanted and p.get("status") == "ok":
            J.guard(p["id"])
            out[p["id"]] = {k: p[k] for k in ("id", "orb", "twist", "work") if k in p}
    return out


def stored_shift(tw):
    return float((tw.get("multi") or {}).get("chosen_shift") or 0.0)


def one_orbit(item):
    """Everything recomputed for one prepared orbit. item: set, id, orb, twist, work."""
    t0 = time.process_time()
    J.guard(item["id"])
    orb, tw, wk = item["orb"], item["twist"], item["work"]
    om = [float(a) for a in tw["omega"]]
    sg = [int(s) for s in tw["sigma"]]
    tau, U = np.asarray(tw["tau"], dtype=float), float(tw["action_unit"])
    fr = FC.linear_frame(orb, om)
    cov = FC.cover_of_record(orb, om)
    K, m = cov["K"], cov["m"]
    e, info = FC.E_perp_of_orbit(orb, om, frame=fr)
    row = {"set": item["set"], "id": item["id"], "K": K, "m_1": m[0], "m_2": m[1], "cover_alignment": cov["alignment"],
           "cover_angle_defect": cov["angle_defect"],
           "cover_mismatch_smallest_K2_to_6": min(cov["mismatch"].values()),
           "sigma_equals_stored": bool(list(fr["sigma"]) == sg), "eig_miss": fr["eig_miss"], "kappa_exact": fr["kappa_exact"],
           "rho_geo": FC.rho_geo(om, sg, tau, U, fr["c"], fr["w"], K, m),
           "rho_geo_K1": FC.rho_geo(om, sg, tau, U, fr["c"], fr["w"], 1, (0, 0)),
           "rho_S2": FC.rho_S2(om, sg, tau, U, fr["kappa_exact"]),
           "rho_cov_c": FC.rho_cov(om, sg, tau, fr["c"], fr["w"]),
           "E_perp": e, "n_turning": info["turning_points"], "on_a_line": FC.on_a_line(om, K, m)}
    # other clouds of the same size, and the dense design (512 directions, every phase)
    geo_alt, e_alt = [], []
    for seed in EXTRA_CLOUD_SEEDS:
        geo_alt.append(FC.rho_geo(om, sg, tau, U, fr["c"], fr["w"], K, m, seed=seed))
        e_alt.append(FC.E_perp(fr["c"], fr["w"], fr["shape_points"], seed=seed))
    row["rho_geo_other_clouds_min"], row["rho_geo_other_clouds_max"] = min(geo_alt), max(geo_alt)
    row["E_perp_other_clouds_min"], row["E_perp_other_clouds_max"] = min(e_alt), max(e_alt)
    row["rho_geo_dense"] = FC.rho_geo(om, sg, tau, U, fr["c"], fr["w"], K, m, seed=FC.COV_SEED, ndir=FC.COV_NDIR, phase_step=1)
    row["E_perp_dense"] = FC.E_perp(fr["c"], fr["w"], fr["shape_points"], seed=FC.COV_SEED, ndir=FC.COV_NDIR, phase_step=1)
    # the normalising change of variables at the state the frozen preparation used
    sh = stored_shift(tw)
    state = np.concatenate([np.ravel(wk["q0"]), np.ravel(wk["v0"])])
    nfm = FC.h3_max_of_record(state, wk["masses"], wk["period"], wk["relative_rotation"], start_shift=sh)
    top = max(nfm["terms3"], key=lambda t: t["h"])
    row.update(h3_max=nfm["h3_max"], h2_max=nfm["h2_max"], h3_stored=float(tw["h3_max"]), h2_stored=float(tw["h2_max"]),
               h3_vector="%d,%d" % top["k"], h3_divisor=top["divisor"], nf_quadratic_left=nfm["quadratic_left"],
               nf_start_shift=sh, omega_nf_miss=max(abs(nfm["omega"][0] - om[0]), abs(nfm["omega"][1] - om[1])),
               N3=FC.N3(nfm["h3_max"], fr["kappa_exact"]), N3_from_stored_h3=FC.N3(tw["h3_max"], fr["kappa_exact"]),
               omega_1=om[0], omega_2=om[1], cpu=time.process_time() - t0)
    return row


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--workers", type=int, default=J.MAX_WORKERS)
    ap.add_argument("--limit", type=int, default=0, help="trial run: this many orbits per group; nothing is written")
    args = ap.parse_args()
    print(J.BANNER)
    t0 = time.time()
    hp = {p["id"]: p for p in J.read_jsonl(J.R116 / "dev_prep.jsonl")}
    hier_ids = sorted(i for i, p in hp.items() if p["scope"]["in_scope"])
    fr115 = pd.read_csv(J.R115 / "frames.csv")
    lag_ids = sorted(fr115[fr115["set"] == "lagrange"].id)
    cat = catalogue_pick()
    items = []
    for name, ids in (("hier114", hier_ids), ("lagrange", lag_ids)):
        pr = prep_rows(name, set(ids))
        its = [dict(pr[i], set=name) for i in ids]
        items += its[:args.limit] if args.limit else its
    for name in J.CAT_SETS:
        ids = [i for s, i in cat if s == name]
        pr = prep_rows(name, set(ids))
        its = [dict(pr[i], set=name) for i in ids]
        items += its[:args.limit] if args.limit else its
    items.sort(key=lambda it: -it["orb"]["steps_per_period"])
    print(len(items), "orbits", flush=True)
    rows = []
    with mp.Pool(J.workers(args.workers)) as pool:
        for n, row in enumerate(pool.imap_unordered(one_orbit, items, chunksize=1)):
            rows.append(row)
            if (n + 1) % 20 == 0 or n + 1 == len(items):
                print(n + 1, "of", len(items), round(time.time() - t0), "s", flush=True)
    df = pd.DataFrame(rows).sort_values(["set", "id"]).reset_index(drop=True)
    if args.limit:
        pd.set_option("display.width", 250)
        print(df[["set", "id", "K", "rho_geo", "rho_S2", "rho_cov_c", "E_perp", "kappa_exact", "h3_max", "h3_stored", "N3", "cpu"]].to_string())
        return
    df.to_csv(J.OUT / "recompute.csv", index=False)
    print("written", len(df), "rows;", round(time.time() - t0), "s wall;", round(df.cpu.sum()), "s CPU")


if __name__ == "__main__":
    main()
