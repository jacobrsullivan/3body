"""DEVELOPMENT, EXPLORATORY. Step 2: the conversion of S2 to a distance, written down, reproduced
for the 141 sampled linearly stable orbits of the opened family, and compared with versions
that need no random draw.

The conversion of experiment 084 (its README section 3):

    rho_S2 = sqrt( S2 * U / (2 pi kappa_tot) ),      U = T |H|,
    kappa_tot = mean over the 288 isotropic neighbours of the frozen draw (9 rungs x 32, first
                seed stream) of ( |z_1|^2 + |z_2|^2 ) / rho^2,

z_j being the first-order normal-form amplitudes stored by the frozen stage 'conversion'
(results/080_lockbox/liliao_large__nonhier135445/conversion.jsonl).

Checks made here:
  (a) from the stored files alone: S2 from the stored tau, omega, sigma (pred_lib.s2_from_twist),
      U from the stored action unit, kappa_tot from the stored rows; compared with the columns
      S2, T|H|, kappa_tot and rho_S2 of results/084_opening1_diagnosis/q1_linearly_stable_orbits.csv;
  (b) the frozen function run_regular_test.conversion_work run again on the stored twist data of
      the 141 orbits (imported read-only; it draws the neighbours again and integrates nothing
      for long); compared with the stored kappa_tot;
  (c) kappa of the same draw with mode vectors taken from the monodromy matrix
      (p01_orbit_quantities.py, independent of the normal-form code), rung by rung;
  (d) the versions from the orbit alone (p01): kappa_exact, kappa_q50, kappa_q90, and the
      resulting distances against the measured radius rho_50 under both labels.

Writes results/101_predictor_dev/conversion_check.json, conversion_check.md and
conversion_141.csv. Workers: 6 at most.   Usage: p02_conversion_check.py [--skip-rerun]
"""
import argparse
import csv
import json
import math
import multiprocessing as mp
import os
import time

import numpy as np
from scipy import stats

import pred_lib as pl

LAD = np.array(pl.LADDER9)


def rerun(item):
    import run_regular_test as rrt            # frozen, imported read-only (no stage is run)
    r = rrt.conversion_work(item)
    return {"id": r["id"], "status": r["status"], "kappa_tot": r.get("kappa_tot"), "kappa_1": r.get("kappa_1"),
            "kappa_2": r.get("kappa_2"), "cpu_seconds": r.get("cpu_seconds")}


def qstats(x):
    x = np.asarray(x, dtype=float)
    return {"min": float(x.min()), "p05": float(np.percentile(x, 5)), "p25": float(np.percentile(x, 25)),
            "median": float(np.median(x)), "p75": float(np.percentile(x, 75)), "p95": float(np.percentile(x, 95)),
            "max": float(x.max())}


def radius_stats(pred, meas, code):
    """Agreement of a predicted distance with the measured radius: Spearman over all orbits
    (censored values as coded), and the ratio measured / predicted on orbits inside the ladder."""
    pred, meas, code = np.asarray(pred), np.asarray(meas), np.asarray(code)
    ins = code == 0
    lr = np.log10(meas[ins] / pred[ins])
    med = float(np.median(lr))
    return {"n": int(len(pred)), "n_inside": int(ins.sum()),
            "spearman_all": float(stats.spearmanr(pred, meas)[0]),
            "median_ratio_measured_over_predicted": float(10 ** med),
            "sd_log10_ratio": float(lr.std(ddof=1)), "factor_1sd": float(10 ** lr.std(ddof=1)),
            "share_within_factor_2_of_prediction": float((np.abs(lr) <= math.log10(2)).mean()),
            "share_within_factor_2_of_median": float((np.abs(lr - med) <= math.log10(2)).mean()),
            "share_within_factor_3_of_prediction": float((np.abs(lr) <= math.log10(3)).mean()),
            "ratio_p05_p95": [float(10 ** np.percentile(lr, 5)), float(10 ** np.percentile(lr, 95))]}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--skip-rerun", action="store_true")
    args = ap.parse_args()
    try:
        os.nice(5)
    except OSError:
        pass
    orbits = pl.load_orbits()
    op = [o for o in orbits if o["set"] == "opened" and o["verdict"] == "stable"]
    run = pl.SETS["opened"]["folder"]
    conv = {r["id"]: r for r in pl.read_jsonl(run / "conversion.jsonl")}
    with open(pl.ROOT / "results/084_opening1_diagnosis/q1_linearly_stable_orbits.csv") as fh:
        q1 = {r["orbit"]: r for r in csv.DictReader(fh)}
    out = {"n_orbits": len(op)}

    # ---- (a) from the stored files alone ----
    rows, d = [], collections_max()
    for o in op:
        c, q = conv[o["id"]], q1[o["id"].split(":")[-1]]
        a = np.array(c["rows"])
        rho_of = LAD[a[:, 0].astype(int)]
        kd = (a[:, 3] + a[:, 4]) / rho_of ** 2
        k_rows = float(kd.mean())
        U = float(o["action_unit"])
        rho = pl.rho_from_action(o["S2"], U, k_rows)
        d.add("S2", o["S2"], float(q["S2"]))
        d.add("T|H|", U, float(q["T|H|"]))
        d.add("T|H| against period x |energy| of the stored orbit", U, o["period"] * abs(o["energy"]))
        d.add("kappa_tot (rows) against stored kappa_tot", k_rows, c["kappa_tot"])
        d.add("kappa_tot", k_rows, float(q["kappa_tot"]))
        d.add("rho_S2", rho, float(q["rho_S2"]))
        qq = o["q"]
        rows.append({"id": o["id"], "stratum": o["stratum"], "S2": o["S2"], "U": U,
                     "kappa_084": k_rows, "kappa_084_median": float(np.median(kd)),
                     "kappa_084_rungs_le_1e-3": float(kd[a[:, 0] <= 4].mean()),
                     "kappa_084_by_rung": [float(kd[a[:, 0] == j].mean()) for j in range(9)],
                     "kappa_draw_M": qq["draw"]["kappa_tot"], "kappa_draw_M_by_rung": qq["draw"]["kappa_tot_by_rung"],
                     "kappa_draw_M_rungs_le_1e-3": qq["draw"]["kappa_tot_rho_le_1e-3"],
                     "kappa_exact": qq["exact"]["kappa_tot"], "kappa_q50": qq["exact"]["kappa_q50"],
                     "kappa_q90": qq["exact"]["kappa_q90"],
                     "rho50_primary": o["o3"]["primary"]["rho50"], "code_primary": o["o3"]["primary"]["rho50_code"],
                     "rho50_off": o["o3"]["departure_off"]["rho50"], "code_off": o["o3"]["departure_off"]["rho50_code"]})
    out["a_stored_files_against_084_csv_max_relative_difference"] = d.result()

    # ---- (b) the frozen conversion run again ----
    if not args.skip_rerun:
        prep = {r["id"]: r for r in pl.read_jsonl(run / "prep.jsonl")}
        cfg = json.loads((run / "config_used.json").read_text())["config"]
        items = [{"orb": prep[o["id"]]["orb"], "twist": prep[o["id"]]["twist"], "cfg": cfg} for o in op]
        t0 = time.time()
        with mp.Pool(pl.MAX_WORKERS) as pool:
            rr = pool.map(rerun, items, chunksize=1)
        rel = [abs(r["kappa_tot"] / conv[r["id"]]["kappa_tot"] - 1) for r in rr if r["status"] == "ok"]
        out["b_frozen_conversion_rerun"] = {"orbits": len(rr), "ok": len(rel), "max_relative_difference_kappa_tot": float(max(rel)),
                                            "wall_seconds": round(time.time() - t0, 1),
                                            "cpu_seconds": float(sum(r["cpu_seconds"] for r in rr))}
        pl.write_json(pl.OUT / "conversion_rerun.json", rr)
    elif (pl.OUT / "conversion_rerun.json").exists():
        rr = json.loads((pl.OUT / "conversion_rerun.json").read_text())
        rel = [abs(r["kappa_tot"] / conv[r["id"]]["kappa_tot"] - 1) for r in rr if r["status"] == "ok"]
        out["b_frozen_conversion_rerun"] = {"orbits": len(rr), "ok": len(rel), "max_relative_difference_kappa_tot": float(max(rel)),
                                            "note": "read from conversion_rerun.json of an earlier run"}

    # ---- (c) the draw with mode vectors from the monodromy matrix ----
    R = lambda k: np.array([r[k] for r in rows])  # noqa: E731
    by084 = np.array([r["kappa_084_by_rung"] for r in rows])
    byM = np.array([r["kappa_draw_M_by_rung"] for r in rows])
    q = [o["q"] for o in op]
    out["c_same_draw_two_sets_of_mode_vectors"] = {
        "sigma_equal_to_stored": int(sum(x["sigma_equals_stored"] for x in q)),
        "max_eigenvalue_minus_stored_angle": float(max(max(x["eigenvalue_minus_stored_angle"]) for x in q)),
        "max_eigen_residual": float(max(max(x["eigen_residual"]) for x in q)),
        "max_mode_cross_symplectic": float(max(x["mode_cross_symplectic"] for x in q)),
        "ratio_kappa_M_over_kappa_084_by_rung_median": np.median(byM / by084, axis=0).tolist(),
        "ratio_kappa_M_over_kappa_084_by_rung_max_abs_log10": np.abs(np.log10(byM / by084)).max(axis=0).tolist(),
        "text": "per rung: mean over the 32 neighbours of that rung; the two agree at small rho and part at the "
                "top rungs, where the displacement is not small and the first-order amplitude depends on the "
                "components of the mode vectors along the flow and the rotation"}
    # ---- how much of kappa_084 is carried by the top rungs, and how noisy is the draw ----
    out["kappa_084_structure"] = {
        "kappa_084": qstats(R("kappa_084")),
        "ratio_all_rungs_over_rungs_le_1e-3": qstats(R("kappa_084") / R("kappa_084_rungs_le_1e-3")),
        "orbits_with_ratio_above_2": int((R("kappa_084") / R("kappa_084_rungs_le_1e-3") > 2).sum()),
        "orbits_with_ratio_below_half": int((R("kappa_084") / R("kappa_084_rungs_le_1e-3") < 0.5).sum()),
        "ratio_rung_0.1_over_rungs_le_1e-3": qstats(by084[:, 8] / R("kappa_084_rungs_le_1e-3")),
        "ratio_mean_over_median_of_the_draw": qstats(R("kappa_084") / R("kappa_084_median"))}
    # ---- (d) versions from the orbit alone ----
    ex = R("kappa_exact")
    out["d_orbit_alone"] = {
        "quadrature": {"max_rel_diff_half_grid": float(max(abs(x["exact"]["kappa_tot_half_grid"] / x["exact"]["kappa_tot"] - 1) for x in q)),
                       "max_rel_diff_quarter_grid": float(max(abs(x["exact"]["kappa_tot_quarter_grid"] / x["exact"]["kappa_tot"] - 1) for x in q)),
                       "max_rel_diff_q50_half_grid": float(max(abs(x["exact"]["kappa_q50_half_grid"] / x["exact"]["kappa_q50"] - 1) for x in q)),
                       "max_rel_diff_q90_half_grid": float(max(abs(x["exact"]["kappa_q90_half_grid"] / x["exact"]["kappa_q90"] - 1) for x in q)),
                       "max_abs_weight_sum_minus_1": float(max(abs(x["grid_weight_sum"] - 1) for x in q)),
                       "max_rel_diff_mean_of_direction_design": float(max(abs(x["exact"]["kappa_mean_of_design"] / x["exact"]["kappa_tot"] - 1) for x in q))},
        "kappa_exact": qstats(ex),
        "ratio_kappa_084_over_kappa_exact": qstats(R("kappa_084") / ex),
        "ratio_kappa_084_rungs_le_1e-3_over_kappa_exact": qstats(R("kappa_084_rungs_le_1e-3") / ex),
        "ratio_kappa_draw_M_rungs_le_1e-3_over_kappa_exact": qstats(R("kappa_draw_M_rungs_le_1e-3") / ex),
        "sd_log10_kappa_084_over_exact": float(np.log10(R("kappa_084") / ex).std(ddof=1)),
        "sd_log10_kappa_084_rungs_le_1e-3_over_exact": float(np.log10(R("kappa_084_rungs_le_1e-3") / ex).std(ddof=1)),
        "ratio_kappa_exact_over_q50": qstats(ex / R("kappa_q50")),
        "ratio_kappa_q90_over_q50": qstats(R("kappa_q90") / R("kappa_q50")),
        "spearman_kappa_084_with_kappa_exact": float(stats.spearmanr(R("kappa_084"), ex)[0])}
    # distances and their agreement with the measured radius
    S2, U = R("S2"), R("U")
    variants = {"rho_S2 with kappa_084 (the draw; experiment 084)": R("kappa_084"),
                "rho_S2 with kappa of the draw, rungs <= 1e-3 only": R("kappa_084_rungs_le_1e-3"),
                "rho_S2 with kappa_exact (orbit alone, mean)": ex,
                "rho_S2 with kappa_q50 (orbit alone, median)": R("kappa_q50"),
                "rho_S2 with kappa_q90 (orbit alone, 90th percentile)": R("kappa_q90"),
                "sqrt(S2), no conversion": U / (2 * np.pi)}
    rs = {}
    for name, kap in variants.items():
        rho = np.sqrt(S2 * U / (2 * np.pi * kap))
        rs[name] = {"primary": radius_stats(rho, R("rho50_primary"), R("code_primary")),
                    "departure_off": radius_stats(rho, R("rho50_off"), R("code_off")),
                    "predicted_min_median_max": [float(rho.min()), float(np.median(rho)), float(rho.max())]}
    out["radius_agreement_141"] = rs
    # ---- the other sets: draw against orbit alone ----
    oth = {}
    for name in pl.SET_ORDER:
        use = [o for o in orbits if o["set"] == name and o.get("q")]
        if not use:
            continue
        kd = np.array([o["q"]["draw"]["kappa_tot"] for o in use])
        kl = np.array([o["q"]["draw"]["kappa_tot_rho_le_1e-3"] for o in use])
        ke = np.array([o["q"]["exact"]["kappa_tot"] for o in use])
        oth[name] = {"orbits": len(use), "draws_per_orbit": use[0]["q"]["draw"]["n"],
                     "kappa_exact": qstats(ke), "ratio_draw_over_exact": qstats(kd / ke),
                     "ratio_draw_rungs_le_1e-3_over_exact": qstats(kl / ke),
                     "sigma_equal_to_stored": int(sum(o["q"]["sigma_equals_stored"] for o in use)),
                     "max_rel_diff_half_grid": float(max(abs(o["q"]["exact"]["kappa_tot_half_grid"] / o["q"]["exact"]["kappa_tot"] - 1) for o in use)),
                     "max_eigen_residual": float(max(max(o["q"]["eigen_residual"]) for o in use)),
                     "max_eigenvalue_minus_stored_angle": float(max(max(o["q"]["eigenvalue_minus_stored_angle"]) for o in use))}
    out["all_sets_draw_against_orbit_alone"] = oth
    # linear amplification of experiment 084 reproduced
    lin = {r["id"]: r for r in json.loads((pl.ROOT / "results/084_opening1_diagnosis/linear_departure.json").read_text())["orbits"]}
    dl_ = [abs(o["q"]["lin"]["amp_median"] / lin[o["id"]]["fresh"]["amp_lin_2000_quantiles_5_25_50_75_95"][2] - 1) for o in op]
    ds_ = [abs(o["q"]["lin"]["share_above_10"] - lin[o["id"]]["fresh"]["share_above_10"]) for o in op]
    out["linear_amplification_against_084"] = {"max_rel_diff_median": float(max(dl_)), "max_abs_diff_share_above_10": float(max(ds_))}
    pl.write_json(pl.OUT / "conversion_check.json", out)

    # ---- csv and markdown ----
    with open(pl.OUT / "conversion_141.csv", "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["orbit", "stratum", "S2", "T|H|", "kappa_084", "kappa_084_rungs_le_1e-3", "kappa_084_rung_0.1",
                    "kappa_draw_median", "kappa_exact", "kappa_q50", "kappa_q90", "rho_S2_084", "rho_S2_exact",
                    "rho_S2_q50", "rho_S2_q90", "rho50_primary", "code_primary", "rho50_departure_off", "code_departure_off"])
        for r in rows:
            f = lambda k: math.sqrt(r["S2"] * r["U"] / (2 * math.pi * r[k]))  # noqa: E731
            w.writerow([r["id"].split(":")[-1], r["stratum"], r["S2"], r["U"], r["kappa_084"], r["kappa_084_rungs_le_1e-3"],
                        r["kappa_084_by_rung"][8], r["kappa_084_median"], r["kappa_exact"], r["kappa_q50"], r["kappa_q90"],
                        f("kappa_084"), f("kappa_exact"), f("kappa_q50"), f("kappa_q90"), r["rho50_primary"],
                        r["code_primary"], r["rho50_off"], r["code_off"]])
    L = ["# Experiment 101, step 2: the conversion of S2 to a distance (DEVELOPMENT, EXPLORATORY)\n",
         "Written by `experiments/101_predictor_dev/p02_conversion_check.py`; numbers in `conversion_check.json`.\n",
         "## Reproduction for the 141 sampled linearly stable orbits of the opened family\n",
         "Largest relative difference between the value rebuilt here from the stored files and the column of "
         "`results/084_opening1_diagnosis/q1_linearly_stable_orbits.csv`:\n",
         pl.md_table(["quantity", "largest relative difference"],
                     [[k, pl.fmt(v)] for k, v in out["a_stored_files_against_084_csv_max_relative_difference"].items()])]
    if "b_frozen_conversion_rerun" in out:
        b = out["b_frozen_conversion_rerun"]
        L.append(f"Frozen function `conversion_work` run again on the stored twist data: {b['ok']} of {b['orbits']} orbits, "
                 f"largest relative difference of kappa_tot from the stored value {pl.fmt(b['max_relative_difference_kappa_tot'])}.\n")
    c = out["c_same_draw_two_sets_of_mode_vectors"]
    L.append("\n## The same draw with mode vectors taken from the monodromy matrix\n")
    L.append(f"Krein signs equal to the stored ones for {c['sigma_equal_to_stored']} of {len(op)} orbits; largest eigenvector "
             f"residual {pl.fmt(c['max_eigen_residual'])}; largest difference between an eigenvalue and exp(2 pi i omega) of the "
             f"stored angle {pl.fmt(c['max_eigenvalue_minus_stored_angle'])}.\n")
    L.append(pl.md_table(["rung rho"] + [f"{r:g}" for r in pl.LADDER9],
                         [["median over orbits of kappa(M modes) / kappa(stored modes)"] + [pl.fmt(v) for v in c["ratio_kappa_M_over_kappa_084_by_rung_median"]],
                          ["largest factor between the two"] + [pl.fmt(10 ** v) for v in c["ratio_kappa_M_over_kappa_084_by_rung_max_abs_log10"]]]))
    s = out["kappa_084_structure"]
    L.append("\n## What kappa_tot of experiment 084 is made of\n")
    L.append(pl.md_table(["ratio, over the 141 orbits", "min", "5 %", "25 %", "median", "75 %", "95 %", "max"],
                         [[k] + [pl.fmt(v[x]) for x in ("min", "p05", "p25", "median", "p75", "p95", "max")]
                          for k, v in (("kappa_084 (all nine rungs) / the same over rungs <= 1e-3", s["ratio_all_rungs_over_rungs_le_1e-3"]),
                                       ("kappa of the rung 0.1 alone / rungs <= 1e-3", s["ratio_rung_0.1_over_rungs_le_1e-3"]),
                                       ("mean / median of the draw", s["ratio_mean_over_median_of_the_draw"]),
                                       ("kappa_084 / kappa_exact", out["d_orbit_alone"]["ratio_kappa_084_over_kappa_exact"]),
                                       ("kappa of the draw, rungs <= 1e-3 / kappa_exact", out["d_orbit_alone"]["ratio_kappa_084_rungs_le_1e-3_over_kappa_exact"]),
                                       ("kappa_exact / kappa_q50", out["d_orbit_alone"]["ratio_kappa_exact_over_q50"]),
                                       ("kappa_q90 / kappa_q50", out["d_orbit_alone"]["ratio_kappa_q90_over_q50"]))]))
    L.append(f"Orbits whose kappa_084 is more than twice its value over the rungs <= 1e-3: {s['orbits_with_ratio_above_2']}; "
             f"less than half: {s['orbits_with_ratio_below_half']}.\n")
    qd = out["d_orbit_alone"]["quadrature"]
    L.append(f"\nQuadrature of the orbit-alone versions (2,048 phases in stretched time): largest relative change of kappa_exact "
             f"on every second phase {pl.fmt(qd['max_rel_diff_half_grid'])}, on every fourth {pl.fmt(qd['max_rel_diff_quarter_grid'])}; "
             f"of kappa_q50 on every second phase {pl.fmt(qd['max_rel_diff_q50_half_grid'])}, of kappa_q90 {pl.fmt(qd['max_rel_diff_q90_half_grid'])}; "
             f"mean over the 512 fixed directions against the exact mean {pl.fmt(qd['max_rel_diff_mean_of_direction_design'])}.\n")
    L.append("\n## Predicted distance against the measured radius rho_50, 141 orbits\n")
    hdr = ["conversion", "label", "Spearman (141)", "inside the ladder", "median of measured / predicted", "factor (1 sd)",
           "within a factor 2 of the prediction", "within a factor 2 of the median ratio", "5 % to 95 % of the ratio"]
    tb = []
    for name, v in rs.items():
        for lab in ("primary", "departure_off"):
            x = v[lab]
            tb.append([name, lab, pl.fmt(x["spearman_all"]), x["n_inside"], pl.fmt(x["median_ratio_measured_over_predicted"]),
                       pl.fmt(x["factor_1sd"]), pl.fmt(x["share_within_factor_2_of_prediction"]),
                       pl.fmt(x["share_within_factor_2_of_median"]),
                       f"{pl.fmt(x['ratio_p05_p95'][0])} to {pl.fmt(x['ratio_p05_p95'][1])}"])
    L.append(pl.md_table(hdr, tb))
    L.append("\n## The other sets: kappa of their draw against kappa_exact\n")
    L.append(pl.md_table(["set", "orbits", "draws per orbit", "kappa_exact, median (min to max)", "draw / exact: 5 %, median, 95 %",
                          "draw (rungs <= 1e-3) / exact: 5 %, median, 95 %", "Krein signs equal to stored", "largest change on half grid"],
                         [[k, v["orbits"], v["draws_per_orbit"],
                           f"{pl.fmt(v['kappa_exact']['median'])} ({pl.fmt(v['kappa_exact']['min'])} to {pl.fmt(v['kappa_exact']['max'])})",
                           ", ".join(pl.fmt(v["ratio_draw_over_exact"][x]) for x in ("p05", "median", "p95")),
                           ", ".join(pl.fmt(v["ratio_draw_rungs_le_1e-3_over_exact"][x]) for x in ("p05", "median", "p95")),
                           f"{v['sigma_equal_to_stored']} of {v['orbits']}", pl.fmt(v["max_rel_diff_half_grid"])] for k, v in oth.items()]))
    la = out["linear_amplification_against_084"]
    L.append(f"\nLinear transient amplification of experiment 084 recomputed for the 141 orbits: largest relative difference of the "
             f"median {pl.fmt(la['max_rel_diff_median'])}, largest difference of the share above 10 {pl.fmt(la['max_abs_diff_share_above_10'])}.\n")
    (pl.OUT / "conversion_check.md").write_text(pl.wording("\n".join(L)))
    print(pl.wording("\n".join(L)))


class collections_max:
    """Largest relative difference per named quantity."""
    def __init__(self):
        self.d = {}

    def add(self, name, a, b):
        self.d[name] = max(self.d.get(name, 0.0), abs(a / b - 1.0))

    def result(self):
        return dict(self.d)


if __name__ == "__main__":
    main()
