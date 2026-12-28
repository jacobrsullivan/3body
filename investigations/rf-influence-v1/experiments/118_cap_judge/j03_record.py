"""Experiment 118, step 3: is anything in the candidate radii a property of the record instead of
the orbit? DEVELOPMENT PHASE; nothing here is frozen.

Two kinds of task, all with this experiment's own code (final_candidates.py):

scan   every in-scope hier114 development orbit (53) and every linearly stable Lagrange
       development orbit (55): h3_max recomputed from 16 starting points equally spaced in time
       along the orbit (point 0 is the record's starting state) and, at the record's starting
       state, with the three bodies numbered in each of the 6 orders. N3 follows with the
       kappa_exact of step 2 (a phase average, checked below to be the same from every start).
full   12 hier114, 12 Lagrange and the 12 catalogue orbits of step 2: besides the scan, the whole
       linear frame from three other starting points (0.19, 0.43, 0.71 of the period) and with the
       bodies renumbered once (order 2, 3, 1): rho_geo, rho_S2, rho_cov x 0.637, E_perp,
       kappa_exact. For a record of K > 1 circuits also h3_max of one circuit.

The 12 hier114 orbits: three per band of X (1 to 1.5, 1.5 to 2.5, 2.5 to 4, 4 to 8); the 12
Lagrange orbits: four of the tuning half, four of the scoring half, four pilot orbits; all chosen
by numpy.random.default_rng([20270118, 2]) from ids in sorted order.

Writes results/118_cap_judge/record_scan.csv (one row per orbit and variant), record_full.csv
Run    nice -n 5 .env/bin/python -B experiments/118_cap_judge/j03_record.py --workers 4
       (about 15 minutes wall on 4 workers)
"""
import argparse
import itertools
import math
import multiprocessing as mp
import time

import pandas as pd

import j02_recompute as R2
import j_lib as J
from j_lib import FC, np

N_START = 16
FULL_SHIFTS = (0.19, 0.43, 0.71)
PERMS = list(itertools.permutations(range(3)))


def permute(state, masses, perm):
    s = np.asarray(state, dtype=float)
    q, v = s[:6].reshape(3, 2), s[6:].reshape(3, 2)
    idx = list(perm)
    return np.concatenate([q[idx].ravel(), v[idx].ravel()]), [float(masses[i]) for i in idx]


def h3_at(state, masses, T, theta):
    try:
        r = FC.h3_max_of_record(state, masses, T, theta)
        top = max(r["terms3"], key=lambda t: t["h"])
        return r["h3_max"], r["h2_max"], "%d,%d" % top["k"], top["divisor"], max(r["omega"]), min(r["omega"])
    except Exception as exc:  # noqa: BLE001
        return math.nan, math.nan, "error: " + repr(exc)[:60], math.nan, math.nan, math.nan


def one_orbit(item):
    from rfi import dynamics as dyn
    t0 = time.process_time()
    J.guard(item["id"])
    orb, tw, wk = item["orb"], item["twist"], item["work"]
    masses = [float(v) for v in wk["masses"]]
    T, theta = float(wk["period"]), float(wk["relative_rotation"])
    state = np.concatenate([np.ravel(wk["q0"]), np.ravel(wk["v0"])])
    om = [float(a) for a in tw["omega"]]
    sg = [int(s) for s in tw["sigma"]]
    tau, U = np.asarray(tw["tau"], dtype=float), float(tw["action_unit"])
    scan, full = [], []
    base = {"set": item["set"], "id": item["id"]}
    # ---- starting points along the orbit
    grid = dyn.propagate(state, masses, T, 2, grid=T * np.arange(N_START) / N_START)
    for j in range(N_START):
        h3, h2, kv, dv, o2, o1 = h3_at(grid[j], masses, T, theta)
        scan.append({**base, "variant": "start", "index": j, "fraction_of_period": j / N_START, "h3_max": h3, "h2_max": h2,
                     "h3_vector": kv, "h3_divisor": dv, "omega_miss": max(abs(o1 - om[0]), abs(o2 - om[1]))})
    # ---- numbering of the bodies, at the record's starting state
    for perm in PERMS:
        s2, m2 = permute(state, masses, perm)
        h3, h2, kv, dv, o2, o1 = h3_at(s2, m2, T, theta)
        scan.append({**base, "variant": "numbering", "index": PERMS.index(perm), "order_of_bodies": "".join(str(i + 1) for i in perm),
                     "h3_max": h3, "h2_max": h2, "h3_vector": kv, "h3_divisor": dv, "omega_miss": max(abs(o1 - om[0]), abs(o2 - om[1]))})
    if item.get("full"):
        cov = FC.cover_of_record(orb, om)
        K, m = cov["K"], cov["m"]

        def frame_row(label, orb_v, extra):
            fr = FC.linear_frame(orb_v, om)
            e, info = FC.E_perp_of_orbit(orb_v, om, frame=fr)
            return {**base, "variant": label, **extra, "kappa_exact": fr["kappa_exact"], "E_perp": e, "n_turning": info["turning_points"],
                    "rho_geo": FC.rho_geo(om, sg, tau, U, fr["c"], fr["w"], K, m), "rho_S2": FC.rho_S2(om, sg, tau, U, fr["kappa_exact"]),
                    "rho_cov_c": FC.rho_cov(om, sg, tau, fr["c"], fr["w"]), "sigma_equals_stored": bool(list(fr["sigma"]) == sg)}

        x0 = np.asarray(orb["state0"], dtype=float)
        full.append(frame_row("start", orb, {"fraction_of_period": 0.0}))
        for f in FULL_SHIFTS:
            xs = dyn.propagate(x0, masses, f * T, 2)
            full.append(frame_row("start", dict(orb, state0=xs.tolist()), {"fraction_of_period": f}))
        sp, mp_ = permute(x0, masses, (1, 2, 0))
        full.append(frame_row("numbering", dict(orb, state0=sp.tolist(), masses=mp_), {"order_of_bodies": "231"}))
        if K > 1:
            h3, h2, kv, dv, o2, o1 = h3_at(state, masses, T / K, cov["rotation"])
            scan.append({**base, "variant": "one_circuit", "index": K, "h3_max": h3, "h2_max": h2, "h3_vector": kv, "h3_divisor": dv,
                         "omega_miss": math.nan})
    cpu = time.process_time() - t0
    for r in scan + full:
        r["cpu_orbit"] = cpu
    return scan, full


def picks():
    rng = np.random.default_rng([J.SEED, 2])
    hp = {p["id"]: p for p in J.read_jsonl(J.R116 / "dev_prep.jsonl")}
    hier_ids = sorted(i for i, p in hp.items() if p["scope"]["in_scope"])
    hier_full = []
    for band in ("1 to 1.5", "1.5 to 2.5", "2.5 to 4", "4 to 8"):
        ids = [i for i in hier_ids if J.x_band(hp[i]["dev"]["X"]) == band]
        hier_full += [ids[k] for k in sorted(rng.choice(len(ids), 3, replace=False))]
    fr115 = pd.read_csv(J.R115 / "frames.csv")
    lag_ids = sorted(fr115[fr115["set"] == "lagrange"].id)
    tune, score = J.split_halves([i for i in lag_ids if i.startswith("lag113")])
    lag_full = []
    for group in (sorted(tune), sorted(score), sorted(i for i in lag_ids if i.startswith("lag111"))):
        lag_full += [group[k] for k in sorted(rng.choice(len(group), 4, replace=False))]
    return hier_ids, set(hier_full), lag_ids, set(lag_full)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--workers", type=int, default=J.MAX_WORKERS)
    ap.add_argument("--limit", type=int, default=0, help="trial run: this many orbits per group; nothing is written")
    args = ap.parse_args()
    print(J.BANNER)
    t0 = time.time()
    hier_ids, hier_full, lag_ids, lag_full = picks()
    items = []
    for name, ids, fullset in (("hier114", hier_ids, hier_full), ("lagrange", lag_ids, lag_full)):
        pr = R2.prep_rows(name, set(ids))
        its = [dict(pr[i], set=name, full=i in fullset) for i in ids]
        if args.limit:
            its = [it for it in its if it["full"]][:args.limit] + [it for it in its if not it["full"]][:args.limit]
        items += its
    cat = R2.catalogue_pick()
    for name in J.CAT_SETS:
        ids = [i for s, i in cat if s == name]
        pr = R2.prep_rows(name, set(ids))
        its = [dict(pr[i], set=name, full=True) for i in ids]
        items += its[:args.limit] if args.limit else its
    items.sort(key=lambda it: -(it["orb"]["steps_per_period"] * (5 if it["full"] else 1)))
    print(len(items), "orbits,", sum(1 for it in items if it["full"]), "with the full frame", flush=True)
    scan, full = [], []
    with mp.Pool(J.workers(args.workers)) as pool:
        for n, (a, b) in enumerate(pool.imap_unordered(one_orbit, items, chunksize=1)):
            scan += a
            full += b
            if (n + 1) % 20 == 0 or n + 1 == len(items):
                print(n + 1, "of", len(items), round(time.time() - t0), "s", flush=True)
    S = pd.DataFrame(scan).sort_values(["set", "id", "variant", "index"]).reset_index(drop=True)
    F = pd.DataFrame(full).sort_values(["set", "id", "variant"]).reset_index(drop=True)
    if args.limit:
        pd.set_option("display.width", 250)
        print(S.groupby(["set", "id", "variant"]).h3_max.agg(["min", "max", "count"]).to_string())
        print(F.to_string())
        return
    S.to_csv(J.OUT / "record_scan.csv", index=False)
    F.to_csv(J.OUT / "record_full.csv", index=False)
    print("written", len(S), "scan rows and", len(F), "frame rows;", round(time.time() - t0), "s wall")


if __name__ == "__main__":
    main()
