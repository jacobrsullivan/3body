"""Experiment 116, step 2: predictions for every development orbit, written to ONE file and hashed
BEFORE any neighbour run of this experiment (the order of operations of round 3).

DEVELOPMENT PHASE. For each kept orbit of h01_draw.py (h_predict.predict_row): scope, stability
angles, Krein signs, twist status and error estimates, the candidate radii rho_geo, rho_S2,
rho_cov x 0.637 (and rho_self), the line that gives rho_geo its value, E_perp and the excursion
cap PE = min(rho_geo, 1.41 / E_perp), the ingredients of the second cap (h2_max, h3_max with the
resonance vector and divisor behind each, kappa_exact, N3 = 1 / sqrt(h3_max x kappa_exact)),
PN = min(rho_geo, c_N x N3) for the six values of c_N of the task, turns of the slower angle, and
mu (largest multiplier modulus, needed by label v2).

The 6 pilot orbits of experiment 114 are in the same file. THEIR MEASURED RADII ALREADY EXISTED
(16 neighbours per rung, results/114_unseen_family/pilot_orbits.csv) when this file was written;
only the 48 + 6 draws of this experiment have predictions that precede every one of their
neighbour runs.

Run from the campaign folder (about 1 minute with 8 worker processes):
    nice -n 5 .env/bin/python -B experiments/116_hier_dev/h02_predict.py --workers 8
Writes results/116_hier_dev/dev_predictions.json, dev_predictions.sha256, dev_mu.json.
Refuses to overwrite the predictions once a neighbour result of this experiment exists.
"""
from __future__ import annotations

import argparse
import concurrent.futures as cf
import multiprocessing as mp
import time

import h_lib as H
import h_predict as HP
from h_lib import L


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--workers", type=int, default=8)
    a = ap.parse_args()
    w = H.workers(a.workers)
    print(H.BANNER, flush=True)
    if H.read_jsonl(H.OUT / "dev_neighbours.jsonl") or H.read_jsonl(H.OUT / "dev_horizon_neighbours.jsonl"):
        raise SystemExit("REFUSED: neighbour results exist; the predictions are not written again after a neighbour run")
    cfg, sha = L.frozen_config()
    t0 = time.time()
    prep = H.all_prep()
    items = [{"prep": p, "cfg": cfg} for p in prep.values()]
    with cf.ProcessPoolExecutor(w, mp_context=mp.get_context("spawn")) as pool:
        rows = list(pool.map(HP.predict_row, items))
    f = H.OUT / "dev_predictions.json"
    H.write_json(f, {
        "status": H.BANNER,
        "note": "written before any neighbour run of experiment 116. The 6 pilot orbits of experiment 114 (ids hier114-P...) "
                "had been measured before (16 neighbours per rung) and their radii were known; the draws of this experiment "
                "(ids hier116-D..., hier116-U...) had no neighbour run when this file was written.",
        "horizon_periods": H.HORIZON, "C_N_list": list(H.C_N_LIST), "frozen_config_sha256": sha,
        "definitions": " ".join(HP.__doc__.split()),
        "imported_files_sha256": H.imported_files_sha(), "orbits": rows})
    h = H.sha256_file(f)
    stamp = time.strftime("%Y-%m-%d %H:%M:%S GMT", time.gmtime())
    (H.OUT / "dev_predictions.sha256").write_text(f"{h}  dev_predictions.json  written {stamp}\n")
    H.write_json(H.OUT / "dev_mu.json", {r["id"]: r["mu"] for r in rows})
    print("dev_predictions.json SHA-256", h, "written", stamp)
    print("%-13s %6s %6s %6s %-8s %-5s %-15s %-8s %8s %8s %8s %7s %8s %8s %8s %-9s %2s" % (
        "id", "q_in", "q_out", "X", "verdict", "scope", "omega", "sigma", "rho_geo", "rho_S2", "cov_c", "E_perp", "PE", "N3",
        "PN(5.25)", "line", "o"))
    for r in rows:
        pr = r["prediction"]
        ok = pr.get("status") == "ok"
        if not ok:
            print("%-13s %6.4f %6.4f %6.4f %-8s %-5s %s" % (r["id"], r["q_in"], r["q_out"], r["X"], r["verdict"],
                                                             "in" if r["scope"]["in_scope"] else "out", pr["status"]))
            continue
        print("%-13s %6.4f %6.4f %6.4f %-8s %-5s %-15s %-8s %8.3g %8.3g %8.3g %7.3g %8.3g %8.3g %8.3g %-9s %2s" % (
            r["id"], r["q_in"], r["q_out"], r["X"], r["verdict"], "in" if r["scope"]["in_scope"] else "out",
            "%.4f, %.4f" % tuple(r["omega"]), str(r["sigma"]), pr["rho_geo"], pr["rho_S2"], pr["rho_cov_c"], r["E_perp"], r["PE"],
            r["N3"], r["PN"]["5.25"], pr["rho_geo_main_line_k1_k2_n"], pr["rho_geo_main_line_order"]))
    n_in = sum(r["scope"]["in_scope"] for r in rows)
    print("in scope: %d of %d; seconds %.0f" % (n_in, len(rows), time.time() - t0))


if __name__ == "__main__":
    main()
