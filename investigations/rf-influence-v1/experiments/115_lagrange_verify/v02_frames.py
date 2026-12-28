"""Experiment 115, step 2: the linear frame, E_lin and the candidate radii of every development
orbit, computed again with this experiment's own code (v_lib.linear_frame).

DEVELOPMENT PHASE, exploratory. Orbits: the 55 linearly stable Lagrange development orbits (48
draws of experiment 113 and 7 pilot orbits of experiment 111) and the 307 orbits of the five
catalogue development sets (opened family: the 141 sampled linearly stable orbits; R4; pilot2;
R3; R2b with at least 20 turns of the slower stability angle). For each orbit: one period of the
linear-order variational equations. No neighbour is run. Reserved test orbits are refused
(v_lib.assert_not_reserved, v_lib.assert_lagrange_allowed).

Run from the campaign folder (about 2 minutes on 3 workers):
    nice -n 5 .env/bin/python -B experiments/115_lagrange_verify/v02_frames.py --workers 3
Writes results/115_lagrange_verify/frames.csv.
"""
from __future__ import annotations

import argparse
import math
import multiprocessing as mp
import time

import v_lib as V
from v_lib import np

C_GRID = (1.0, 1.585, 2.0)


def work(item):
    import candidates as C
    t0 = time.process_time()
    orb, om, sg, tau, U, K, m = item["orb"], item["omega"], item["sigma"], np.asarray(item["tau"], float), item["U"], item["K"], item["m"]
    fr = V.linear_frame(orb, om)
    c, w = fr["c"], fr["w"]
    row = {"set": item["set"], "id": orb["id"], "kappa_exact_here": fr["kappa_exact"], "eig_miss": fr["eig_miss"],
           "sigma_equals_stored": bool((fr["sigma"] == np.asarray(sg, int)).all()),
           "n_degenerate_phases": fr["n_degenerate_phases"], "n_eval_phases": fr["n_eval_phases"]}
    a, wt = V.geo_cloud(c, w)
    row["tangent_norm_ratio_min"] = fr["tangent_norm_ratio_min"]
    row["degenerate_index"] = " ".join(str(int(i)) for i in fr["degenerate_index"])
    en = [V.level_at_half_weight(V.ray_excursions(c, w, pn)[0], wt) for pn in fr["pts_noise"]]
    row["E_noise_min"], row["E_noise_max"] = float(min(en)), float(max(en))
    for name in ("perp", "perp_all", "full", "turn"):
        A, _ = V.ray_excursions(c, w, fr["pts_" + name])
        row["E_" + name] = V.level_at_half_weight(A, wt)
        if name == "perp":
            A_perp = A
            o = np.argsort(A)
            cw = np.cumsum(wt[o])
            row["E_perp_q10"], row["E_perp_q90"] = (float(np.interp(q, cw, A[o])) for q in (0.1, 0.9))
            for j in (0, 1):
                aj = np.zeros_like(a)
                aj[:, j] = a[:, j]
                row["E_perp_mode%d_only" % (j + 1)] = V.level_at_half_weight(2.0 * (aj @ fr["pts_perp"].T).max(axis=1), wt)
    # candidate radii: the judge's functions (experiment 106) with this experiment's c and w
    row["rho_geo"] = C.rho_geo(om, sg, tau, U, c, w, K, m)
    row["rho_S2"] = C.rho_S2(om, sg, tau, U, fr["kappa_exact"])
    row["rho_cov_c"] = C.rho_cov(om, sg, tau, c, w, const=C.COV_C_TUNED)
    row["on_a_line"] = bool(C.sits_on_a_line(om, K, m))
    # ray by ray: the level of each ray written again from step 3 of rho_geo
    tau_hat = tau * float(U)
    act = 2.0 * math.pi * (a ** 2) * np.asarray(sg, float)[None, :] / float(U)
    frac = {1: C.GEO_F12, 2: C.GEO_F12, 3: C.GEO_F3, 4: C.GEO_F4}
    lam = np.full(len(a), -np.inf)
    for k1, k2, _n, d, order in C.primitive_lines(om, K, m):
        g = (tau_hat[0, :] * k1 + tau_hat[1, :] * k2) / d
        np.maximum(lam, (act @ g) / frac[order], out=lam)
    lv = V.level_at_half_weight(lam, wt)
    row["rho_geo_rewritten"] = 1.0 / math.sqrt(lv) if lv > 0 else math.inf
    for ce in C_GRID:
        lv = V.level_at_half_weight(np.maximum(lam, (A_perp / ce) ** 2), wt)
        row["rho_ray_%g" % ce] = 1.0 / math.sqrt(lv) if lv > 0 else math.inf
    row["share_rays_stopped_by_excursion_1.585"] = float(wt[(A_perp / 1.585) ** 2 > lam].sum())
    row["cpu"] = time.process_time() - t0
    return row


def items():
    import pandas as pd
    out = []
    # Lagrange development orbits
    prep = {p["id"]: p for p in V.read_jsonl(V.R113 / "dev_prep.jsonl")}
    for p in V.read_jsonl(V.R111 / "pilot_prep.jsonl"):
        prep[p["id"]] = p
    for rid, p in sorted(prep.items()):
        if (p.get("label_record") or p.get("label") or {}).get("verdict") != "stable":
            continue
        g = p["given"]
        V.assert_lagrange_allowed(rid, (g["beta"], g["q_m3_over_m2"], g["eccentricity"]))
        tw = p["twist"]
        assert tw["status"] == "ok"
        out.append({"set": "lagrange", "orb": p["orb"], "omega": tw["omega"], "sigma": [int(s) for s in tw["sigma"]], "tau": tw["tau"],
                    "U": float(tw["action_unit"]), "K": 1, "m": (0, 0)})
    # catalogue development orbits
    master = pd.read_parquet(V.R104 / "dev_orbits.parquet")
    pred = pd.read_csv(V.R106 / "predictions.csv").set_index(["set", "orbit_id"])
    cat_ids = set()
    for name in V.SET_ORDER:
        rows = master[master["set"] == name]
        if name == "R2b":
            rows = rows[rows["turns_slow_angle"] >= 20.0]
        pr = {r["id"]: r for r in V.read_jsonl(V.CATALOGUE_SETS[name] / "prep.jsonl") if r.get("status") == "ok"}
        for oid in rows["orbit_id"]:
            p = pr[oid]
            tw = p["twist"]
            assert tw["status"] == "ok"
            cat_ids.add(oid)
            out.append({"set": name, "orb": p["orb"], "omega": tw["omega"], "sigma": [int(s) for s in tw["sigma"]], "tau": tw["tau"],
                        "U": float(tw["action_unit"]), "K": int(pred.loc[(name, oid), "K"]),
                        "m": (int(pred.loc[(name, oid), "m_1"]), int(pred.loc[(name, oid), "m_2"]))})
    V.assert_not_reserved(cat_ids)
    return out


def main():
    import pandas as pd
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--workers", type=int, default=3)
    ap.add_argument("--limit", type=int, default=0)
    a = ap.parse_args()
    nw = V.workers(a.workers)
    print(V.BANNER, flush=True)
    V.OUT.mkdir(parents=True, exist_ok=True)
    its = items()
    if a.limit:
        its = its[:a.limit] + its[60:60 + a.limit]
    print(len(its), "orbits", flush=True)
    its.sort(key=lambda it: -it["orb"]["steps_per_period"])
    t0, rows = time.time(), []
    with mp.get_context("spawn").Pool(nw) as pool:
        for i, r in enumerate(pool.imap_unordered(work, its, chunksize=1)):
            rows.append(r)
            if (i + 1) % 60 == 0 or i + 1 == len(its):
                print(i + 1, "of", len(its), round(time.time() - t0), "s", flush=True)
    df = pd.DataFrame(rows).sort_values(["set", "id"])
    if not a.limit:
        df.to_csv(V.OUT / "frames.csv", index=False)
    print(df.groupby("set")[["E_perp", "E_perp_all", "E_turn", "E_full", "E_noise_min", "E_noise_max", "n_degenerate_phases"]].median())
    print("wall", round(time.time() - t0), "s; cpu", round(df.cpu.sum()), "s")


if __name__ == "__main__":
    main()
