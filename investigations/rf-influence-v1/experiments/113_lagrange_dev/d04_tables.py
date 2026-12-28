"""Experiment 113, step 4: the tables of the Lagrange development set.

DEVELOPMENT PHASE. Reads the neighbour runs of this experiment and the stored pilot runs of
experiment 111, and computes from each development orbit alone the quantities of the linearised
motion (d_linear.py). Nothing is run for long; one process.

Per neighbour (dev_neighbour_table.parquet): how the run ended (status, pair of the close
approach, time of the end), label v2 at 1,000 and 2,000 periods, stored excursion, linear
excursion of the same displacement, level shift, and from the orbit alone for the seeded draw of
that neighbour: first-order mode amplitudes |z_j| and signed scale-free actions
I_j = 2 pi sigma_j |z_j|^2 / U, the largest first-order values of the shape excursion, of the
angle between the two smaller bodies and of relative pair distances (d_linear.amplitude), and
resonance levels (action reached divided by the action of the first line; at least 1 = the first
line has been reached) for several line lists.

Per orbit (dev_orbit_table.csv): parameters, linear data, twist with its error estimates,
candidate radii and what gives them their value, L and kappa_exact as in experiment 101, the
orbit-level linear quantities, variants of rho_geo with other line lists, share curves and rho_50
at 1,000 and 2,000 periods, x = log10(measured rho_50 / predicted radius), how neighbours ended.

Run from the campaign folder (about 2 minutes):
    .env/bin/python -B experiments/113_lagrange_dev/d04_tables.py
Writes results/113_lagrange_dev/dev_neighbour_table.parquet, dev_orbit_table.csv,
dev_share_curves.csv, linear_frames/<id>.npz.
"""
from __future__ import annotations

import collections
import json
import math
import sys
import time

import d_lib as D
from d_lib import L, np

sys.path.insert(0, str(D.ROOT / "experiments" / "104_dev_master"))
import d_linear as DL  # noqa: E402

BASE_SEED = 20261224
PAIR_NAME = {0: "1-2 (largest and middle body)", 1: "1-3 (largest and smallest body)", 2: "2-3 (the two smaller bodies)"}
FRAC = {1: 0.25, 2: 0.25, 3: 0.5, 4: 1.0}


def lines_cap(om, K, m, cap):
    """Lines of candidates.primitive_lines with another order cap: list of (k1, k2, n, d, order)."""
    import candidates as C
    return C.primitive_lines(om, K, m, cap)


def lines_slow(om, k2_cap=4, k1_cap=12):
    """'Lines in the slow angle': k1 from -k1_cap to k1_cap, |k2| <= k2_cap, nearest whole number on
    both sides; the order of a line is counted in the faster angle only: max(|k2|, 1)."""
    found = {}
    for k2 in range(0, k2_cap + 1):
        for k1 in range(-k1_cap, k1_cap + 1):
            if (k1, k2) == (0, 0) or (k2 == 0 and k1 < 0):
                continue
            x = k1 * om[0] + k2 * om[1]
            lo = math.floor(x)
            for n in (lo, lo + 1):
                d = n - x
                if d == 0.0:
                    continue
                g = math.gcd(math.gcd(abs(k1), abs(k2)), abs(n))
                key = (k1 // g, k2 // g, n // g)
                order = max(abs(k2) // g, 1)
                if key not in found or order < found[key][4]:
                    found[key] = (k1, k2, n, d, order)
    return list(found.values())


def levels(lines, tau_hat, act, frac=None):
    """Resonance level of rays with signed scale-free actions act (n, 2): the largest over the lines
    of (tau_hat^T k . act) / d / f_order. Level 1 = the (fraction of the) first line is reached.
    Returns (level, index of the line that gives it)."""
    lev = np.full(len(act), -np.inf)
    arg = np.full(len(act), -1)
    for i, (k1, k2, _n, d, order) in enumerate(lines):
        g = (tau_hat[0, :] * k1 + tau_hat[1, :] * k2) / d
        v = (act @ g) / (frac.get(order, 1.0) if frac else 1.0)
        better = v > lev
        lev[better], arg[better] = v[better], i
    return lev, arg


def radius(level, wt):
    lam = DL.half_weight_level(level, wt)
    return 1.0 / math.sqrt(lam) if lam > 0 else math.inf


def share_rows(rows, horizon, mu):
    import label_v2 as V2
    by = collections.defaultdict(list)
    for r in rows:
        by[int(r["rho_index"])].append(r)
    out = []
    for j in sorted(by, key=lambda j_: D.RHO_OF_INDEX[j_]):
        labs = [V2.label(r, horizon, {"mu": mu}) for r in by[j]]
        cnt = {k: labs.count(k) for k in V2.LABELS}
        out.append({"rho_index": j, "rho": D.RHO_OF_INDEX[j], "n": len(labs), **cnt, "share": cnt["regular_near"] / len(labs),
                    "share_regular_any": (cnt["regular_near"] + cnt["regular_not_near"]) / len(labs)})
    return out


def main():
    import pandas as pd
    import candidates as C
    import label_v2 as V2
    from d03_neighbours import all_rows
    import argparse
    import pathlib
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--prefix", default="", help="only orbits whose id starts with this (for a trial run)")
    ap.add_argument("--out", default=str(D.OUT), help="output folder (for a trial run)")
    a = ap.parse_args()
    OUT = pathlib.Path(a.out)
    print(D.BANNER, flush=True)
    t0 = time.time()
    prep = {k: v for k, v in D.all_prep().items() if k.startswith(a.prefix)}
    preds = {o["id"]: o for o in json.loads((D.OUT / "dev_predictions.json").read_text())["orbits"]}
    by = collections.defaultdict(list)
    for r in all_rows():
        by[r["orbit"]].append(r)
    (OUT / "linear_frames").mkdir(parents=True, exist_ok=True)
    nrows, orows, crows = [], [], []
    for n_orb, (oid, p) in enumerate(prep.items()):
        P, rows = preds[oid], sorted(by[oid], key=lambda r: (D.RHO_OF_INDEX[int(r["rho_index"])], int(r["k"])))
        mu, orb = P["mu"], p["orb"]
        stable = D.is_stable(p)
        o = {"id": oid, "set": "pilot111" if oid.startswith("lag111") else "dev113", "draw": p["dev"]["draw"],
             "beta": p["dev"]["beta"], "q": p["dev"]["q"], "e": p["dev"]["e"], "m1": orb["masses"][0], "m2": orb["masses"][1],
             "m3": orb["masses"][2], "verdict": P["verdict"], "margin": P["margin"], "mu": mu, "ell": orb["ell"], "u": orb["u"],
             "in_scope": P["scope"]["in_scope"], "n_neighbour_rows": len(rows)}
        # ---- share curves and radii ----
        cur = {}
        for hz in (D.MID, D.HORIZON):
            cur[hz] = share_rows(rows, hz, mu)
            r50, code = L.rho50_of(cur[hz])
            o["rho50_%d" % hz], o["code_%d" % hz] = r50, code
            for c in cur[hz]:
                crows.append({"id": oid, "horizon": hz, **c})
        nn = [{"rho": c["rho"], "share": c["share_regular_any"]} for c in cur[D.HORIZON]]
        o["rho50_without_near"], o["code_without_near"] = L.rho50_of(nn)
        o["rho50"], o["code"] = o["rho50_%d" % D.HORIZON], o["code_%d" % D.HORIZON]
        o["ladder_min"], o["ladder_max"] = cur[D.HORIZON][0]["rho"], cur[D.HORIZON][-1]["rho"]
        o["n_rungs"] = len(cur[D.HORIZON])
        fall = [c for c in cur[D.HORIZON] if 0.1 < c["share"] < 0.9]
        o["n_rungs_in_fall"] = len(fall)
        # ---- linear data from the orbit alone ----
        if stable:
            tw, pr = p["twist"], P["prediction"]
            om, sg = tw["omega"], np.array([int(s) for s in tw["sigma"]], dtype=float)
            tau, U = np.asarray(tw["tau"], dtype=float), float(tw["action_unit"])
            tau_hat = tau * U
            K, m = int(pr["K"]), tuple(pr["m"])
            fr = DL.frame(orb, om)
            assert fr["sigma"] == [int(s) for s in tw["sigma"]], oid
            kap = fr["kappa_1"] + fr["kappa_2"]
            assert abs(kap / pr["kappa_exact"] - 1.0) < 1e-9
            np.savez_compressed(OUT / "linear_frames" / (oid + ".npz"), c=fr["c"], w=fr["w"], hull_shape=fr["hull_shape"],
                                hull_theta=fr["hull_theta"], hull_rel_r=fr["hull_rel_r"], hull_rel_any=fr["hull_rel_any"],
                                sigma=np.array(fr["sigma"]), omega=np.array(om), tau=tau, U=U, K=K, m=np.array(m))
            a_cl, wt = DL.cloud(fr)
            act_cl = 2.0 * math.pi * a_cl ** 2 * sg[None, :] / U
            o.update({"omega_1": om[0], "omega_2": om[1], "sigma_1": int(sg[0]), "sigma_2": int(sg[1]),
                      "turns_slow_angle": D.HORIZON * om[0], "tau_hat_11": tau_hat[0, 0], "tau_hat_12": tau_hat[0, 1],
                      "tau_hat_22": tau_hat[1, 1], "det_tau_hat": tw["det_tau_hat"], "U": U, "K": K,
                      "tau_err_rel": tw["tau_err_rel"], "tau_tol_diff": tw["tau_tol_diff"], "tau_asym": tw["tau_asym"],
                      "re_d_max": tw["re_d_max"], "cond_V": tw["cond_V"], "h2_max": tw["h2_max"], "h3_max": tw["h3_max"],
                      "delta4": tw["delta4"], "delta4_k": str(tw["delta4_k"]),
                      "min_div_quadratic": tw["min_divisor_quadratic"]["min_divisor"],
                      "min_div_quadratic_k": str(tw["min_divisor_quadratic"]["k"]),
                      "min_div_cubic": tw["min_divisor_cubic"]["min_divisor"],
                      "min_div_cubic_k": str(tw["min_divisor_cubic"]["k"]),
                      "S2": p["scores"]["S2_twist_reach"], "S3": p["scores"]["S3_nf_radius"],
                      "kappa_1": fr["kappa_1"], "kappa_2": fr["kappa_2"], "kappa_exact": kap,
                      "rho_geo": pr["rho_geo"], "rho_S2": pr["rho_S2"], "rho_cov_c": pr["rho_cov_c"], "rho_self": pr["rho_self"],
                      "rho_geo_no_fraction": pr["rho_geo_no_fraction"], "rho_tw": pr["rho_tw"],
                      "S2_pair": str(pr["S2_pair_k1_k2_k0_mode"]), "S2_order": abs(pr["S2_pair_k1_k2_k0_mode"][0]) + abs(pr["S2_pair_k1_k2_k0_mode"][1]),
                      "rho_self_pair": str(pr["S2_self_pair_k1_k2_k0_mode"])})
            lr = pr["lines_reached_by_the_first_half_of_the_rays"]
            top = next(iter(lr.items()))
            o["rho_geo_main_line"], o["rho_geo_main_line_order"], o["rho_geo_main_line_weight"] = top[0], top[1]["order"], top[1]["weight"]
            o["rho_geo_lines"] = "; ".join("%s (order %d, weight %.2f)" % (k, v["order"], v["weight"]) for k, v in lr.items())
            # which line gives rho_cov its value (same reading as for rho_geo)
            amp_cov, wt_cov = C.ray_amplitudes(fr["c"], fr["w"], C.fixed_directions(C.COV_SEED, C.COV_NDIR), 1)
            e_cov = 2.0 * math.pi * amp_cov * sg[None, :]
            nl = [(k1, k2, 0, d, abs(k1) + abs(k2)) for k1, k2, d in C.near_lines(om)]
            lev_cov, arg_cov = levels(nl, tau, e_cov)
            lam = DL.half_weight_level(lev_cov, wt_cov)
            assert abs(C.COV_C_TUNED / math.sqrt(lam) / pr["rho_cov_c"] - 1.0) < 1e-9, oid
            hit = lev_cov >= lam * (1 - 1e-9)
            wl = collections.Counter()
            for i_, w_ in zip(arg_cov[hit], wt_cov[hit]):
                wl[int(i_)] += float(w_)
            i_top = max(wl, key=wl.get)
            o["rho_cov_main_line"] = "%d,%d (order %d, weight %.2f)" % (nl[i_top][0], nl[i_top][1], nl[i_top][4], wl[i_top])
            # variants of rho_geo with other line lists (rival b)
            lines4 = lines_cap(om, K, m, 4)
            lev4, _ = levels(lines4, tau_hat, act_cl, FRAC)
            assert abs(radius(lev4, wt) / pr["rho_geo"] - 1.0) < 1e-9, oid
            for cap in range(5, 13):
                lc = lines_cap(om, K, m, cap)
                o["rho_geo_cap%d" % cap] = radius(levels(lc, tau_hat, act_cl, FRAC)[0], wt)
            lev12, arg12 = levels(lines_cap(om, K, m, 12), tau_hat, act_cl, FRAC)
            lam12 = DL.half_weight_level(lev12, wt)
            l12 = lines_cap(om, K, m, 12)
            hit = lev12 >= lam12 * (1 - 1e-9)
            wl = collections.Counter()
            for i_, w_ in zip(arg12[hit], wt[hit]):
                wl[int(i_)] += float(w_)
            i_top = max(wl, key=wl.get)
            o["rho_geo_cap12_main_line"] = "%d,%d,%d (order %d)" % (l12[i_top][0], l12[i_top][1], l12[i_top][2], l12[i_top][4])
            ls = lines_slow(om)
            o["rho_geo_slow_lines"] = radius(levels(ls, tau_hat, act_cl, FRAC)[0], wt)
            o["rho_geo_slow_lines_f1"] = radius(levels(ls, tau_hat, act_cl, None)[0], wt)
            o["n_lines_cap4"], o["n_lines_cap12"], o["n_lines_slow"] = len(lines4), len(l12), len(ls)
            # orbit-level linear quantities
            o.update(DL.orbit_linear_quantities(fr))
            o.update(DL.lin_amplification_L(orb, fr["M"], n_orb, D.HORIZON, D.MID))
            # size of the terms the first-order normal form neglects, at a distance rho:
            # eps2 = h2_max sqrt(kappa) rho, eps3 = h3_max kappa rho^2 (mean squared amplitude kappa rho^2)
            o["eps2_per_rho"] = tw["h2_max"] * math.sqrt(kap)
            o["eps3_per_rho2"] = tw["h3_max"] * kap
            # per neighbour
            draws = [(r["rho"], r["rho_index"], r["k"]) for r in rows]
            ph, a = DL.neighbour_amplitudes(orb, fr, draws, BASE_SEED)
            act = 2.0 * math.pi * a ** 2 * sg[None, :] / U
            A = {k: DL.amplitude(fr[h], a) for k, h in (("A_shape", "hull_shape"), ("A_theta", "hull_theta"),
                                                        ("A_rel_r23", "hull_rel_r"), ("A_rel_any", "hull_rel_any"))}
            lv = {"lam_geo": levels(lines4, tau_hat, act, FRAC)[0], "lam_first4": levels(lines4, tau_hat, act, None)[0],
                  "lam_geo_cap12": levels(l12, tau_hat, act, FRAC)[0], "lam_geo_slow": levels(ls, tau_hat, act, FRAC)[0]}
        for i, r in enumerate(rows):
            h1, h2 = r["horizons"].get(str(D.MID), {}), r["horizons"].get(str(D.HORIZON), {})
            lin = r.get("linear") or {}
            row = {"orbit": oid, "set": o["set"], "neighbour_id": r["id"], "rho_index": int(r["rho_index"]), "rho": float(r["rho"]),
                   "k": int(r["k"]), "phase": r["phase"], "status": r["status"], "t_end": r["t_end"],
                   "close_pair": PAIR_NAME.get(r.get("event_pair")) if r["status"] == "close" else None,
                   "close_pair_index": r.get("event_pair") if r["status"] == "close" else None,
                   "label_1000": V2.label(r, D.MID, {"mu": mu}), "label_2000": V2.label(r, D.HORIZON, {"mu": mu}),
                   "megno_2000": h2.get("megno"), "megno_1000": h1.get("megno"), "excursion_2000": h2.get("excursion"),
                   "excursion_1000": h1.get("excursion"), "excursion_end": r["excursion_end"],
                   "excursion_first_period": r["excursion_first_period"],
                   "lin_excursion_2000": (lin.get(str(D.HORIZON)) or {}).get("excursion"),
                   "lin_span_2000": (lin.get(str(D.HORIZON)) or {}).get("span"),
                   "level_shift": r["level_shift"], "r_min_over_dmin": r["r_min_over_dmin"], "r_max_over_rmax": r["r_max_over_rmax"],
                   "energy_err": r["energy_err"]}
            if stable:
                assert ph[i] == r["phase"], r["id"]
                row.update({"z1_abs": a[i, 0], "z2_abs": a[i, 1], "I1_hat": act[i, 0], "I2_hat": act[i, 1]})
                row.update({k: v[i] for k, v in A.items()})
                row.update({k: v[i] for k, v in lv.items()})
            nrows.append(row)
        st = collections.Counter(r["status"] for r in rows if int(r["rho_index"]) <= 12)
        cp = collections.Counter(r.get("event_pair") for r in rows if r["status"] == "close" and int(r["rho_index"]) <= 12)
        o.update({"n_completed": st["completed"], "n_close": st["close"], "n_escape": st["escape"], "n_steplimit": st["steplimit"],
                  "n_close_pair_23": cp[2], "n_close_pair_13": cp[1], "n_close_pair_12": cp[0]})
        for cand in ("rho_geo", "rho_S2", "rho_cov_c", "rho_self", "rho_geo_no_fraction", "rho_geo_cap12", "rho_geo_slow_lines"):
            if stable and o["code"] == 0:
                o["x_" + cand] = math.log10(o["rho50"] / o[cand])
        orows.append(o)
        if (n_orb + 1) % 16 == 0:
            print(n_orb + 1, "orbits,", round(time.time() - t0), "s", flush=True)
    pd.DataFrame(nrows).to_parquet(OUT / "dev_neighbour_table.parquet", index=False)
    pd.DataFrame(orows).to_csv(OUT / "dev_orbit_table.csv", index=False)
    pd.DataFrame(crows).to_csv(OUT / "dev_share_curves.csv", index=False)
    od = pd.DataFrame(orows)
    st = od[od.verdict == "stable"]
    print("orbits %d (linearly stable %d); neighbour rows %d; seconds %.0f" % (len(od), len(st), len(nrows), time.time() - t0))
    print("rho_50 code counts of the linearly stable orbits:", dict(collections.Counter(st.code)))
    for c in ("x_rho_geo", "x_rho_S2", "x_rho_cov_c", "x_rho_self"):
        v = st[c].dropna()
        print("%-12s n %d median %+.2f 16%% %+.2f 84%% %+.2f" % (c, len(v), v.median(), v.quantile(0.16), v.quantile(0.84)))


if __name__ == "__main__":
    main()
