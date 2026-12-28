"""DEVELOPMENT, exploratory. Step 5: resolution of the stored excursion measurement.

The stored "excursion" of a neighbour is its distance from a polyline of 4,096 points of the
reference shape curve, equally spaced in time (rfi.neighbourhood.reference_shape_curve). Between
two points the true curve bulges away from the chord (the "sag"), so a neighbour that follows the
reference orbit exactly would still show an excursion up to the sag. This script measures the
sag: the reference orbit itself is sampled at 32,768 times that lie between the polyline's points
and scored with the frozen function (rfi.neighbourhood.shape_excursion). Per orbit: the largest
sag, its median, and the largest sag at the 16 sample phases of a neighbour run started at phase
0. It also tabulates, by set and distance, the stored excursion of regular neighbours of linearly
stable orbits divided by (i) the first-order linear excursion (d01_linear.py), which knows nothing
of the polyline, and (ii) the same measurement applied to the linearised motion
(d01b_linear_obs.py), which includes the sag.

Writes results/100_label_repair/resolution.json and resolution_tables.md.
Run:  nice -n 5 .env/bin/python experiments/100_label_repair/d05_resolution.py --workers 4
"""
import argparse
import multiprocessing as mp
import time

import numpy as np

import lr_lib as L

M_FINE = 4096 * 8


def work(item):
    from rfi import neighbourhood as nb
    orb = item["orb"]
    curve = nb.reference_shape_curve(orb)
    ta = nb.tangent_integrator(2, 1e-18, 0)
    nb._set(ta, orb["masses"], 0.0, np.asarray(orb["state0"]), np.zeros(12), 0)
    t = orb["period"] * (np.arange(M_FINE) + 0.5) / M_FINE
    _, _, arr, _ = nb._grid(ta, np.concatenate([[0.0], t]), 0)
    sh = nb.pair_distances(arr[1:, :6].reshape(-1, 3, 2)) / orb["ell"]
    sag = nb.shape_excursion(sh, curve)
    # the 16 strided sample phases of a run started at phase 0 fall on polyline points (sag 0);
    # a run started at a random phase samples 16 phases shifted by that phase
    shifts = sag.reshape(16, -1)                 # row j: phases j/16 + (0 .. 1/16)
    per_start = shifts.max(axis=0)               # largest sag over the 16 samples, per start phase
    return {"index": item["index"], "sag_max": float(sag.max()), "sag_median": float(np.median(sag)),
            "sag_16_samples_median_over_start_phase": float(np.median(per_start)),
            "sag_16_samples_p90_over_start_phase": float(np.percentile(per_start, 90))}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--workers", type=int, default=4)
    a = ap.parse_args()
    assert 1 <= a.workers <= 6
    import labels_lib as LL
    T = LL.Table()
    prep = {}
    for name in L.SETS:
        for r in L.read_jsonl(L.SETS[name] / "prep.jsonl"):
            if r.get("status") == "ok":
                prep[(name, r["id"])] = r["orb"]
    items = [{"index": o["index"], "orb": prep[(o["set"], o["id"])]} for o in T.orbits]
    t0 = time.time()
    with mp.get_context("spawn").Pool(a.workers) as pool:
        res = sorted(pool.imap_unordered(work, items, chunksize=4), key=lambda r: r["index"])
    print("sag of", len(res), "orbits", round(time.time() - t0), "s", flush=True)
    out = {"m_fine": M_FINE, "orbits": [{"set": T.orbits[r["index"]]["set"], "id": T.orbits[r["index"]]["id"],
                                          "period": T.orbits[r["index"]]["period"], **r} for r in res], "by_set": {}}
    md = ["# Experiment 100: resolution of the stored excursion (DEVELOPMENT, exploratory)\n",
          "Written by `experiments/100_label_repair/d05_resolution.py`.\n",
          "## R1. Sag of the 4,096-point reference polyline, in the units of the stored excursion\n"]
    rows = []
    for name in L.SETS:
        rr = [r for r in res if T.orbits[r["index"]]["set"] == name]
        per = np.array([T.orbits[r["index"]]["period"] for r in rr])
        q = lambda key: np.percentile([r[key] for r in rr], [50, 90, 100])  # noqa: E731
        a1, a2 = q("sag_max"), q("sag_16_samples_median_over_start_phase")
        out["by_set"][name] = {"orbits": len(rr), "period_min_median_max": [float(per.min()), float(np.median(per)), float(per.max())],
                               "sag_max_p50_p90_max": a1.tolist(), "sag_16_samples_p50_p90_max": a2.tolist()}
        rows.append([name, len(rr), f"{per.min():.1f} / {np.median(per):.1f} / {per.max():.1f}"]
                    + [f"{x:.1e}" for x in a1] + [f"{x:.1e}" for x in a2])
    md.append(L.md_table(["set", "orbits", "period: smallest / median / largest", "largest sag on the orbit: median over orbits",
                          "90 %", "largest", "largest sag at the 16 sample phases of a run (median over start phases): median over orbits",
                          "90 %", "largest"], rows))
    # ratios
    reg = T.regular("f")
    st = T.verdict == "stable"
    lin = LL._attach_linear(T)
    pg = lin["pgrid"]
    hz = np.array([o["n_final"] for o in T.orbits])
    jh = np.searchsorted(pg, hz)
    first_order = lin["gain"][np.arange(len(T.orb)), jh[T.orb]] * T.rho
    Lobs, _ = LL.linear_obs(T, "f", 3.0)
    md.append("## R2. Stored excursion of regular neighbours of linearly stable orbits, divided by the linear excursion over the same horizon\n")
    md.append("\"first order\": d01_linear.py (no polyline). \"same measurement\": d01b_linear_obs.py. Median and 95 % point over the neighbours.\n")
    rows = []
    out["ratio_by_set_and_rung"] = {}
    for name in L.SETS:
        lad = T.ladder[int(np.nonzero(T.set == name)[0][0])]
        for j, rho in enumerate(lad):
            m = ((T.set == name) & st)[T.orb] & reg & (T.ri == j)
            if m.sum() < 10:
                continue
            with np.errstate(invalid="ignore", divide="ignore"):
                a1 = np.percentile(T.n["excursion_f"][m] / first_order[m], [50, 95])
                a2 = np.percentile(T.n["excursion_f"][m] / Lobs[m], [50, 95])
            out["ratio_by_set_and_rung"][f"{name}|{rho:.0e}"] = {"n": int(m.sum()), "first_order_p50_p95": a1.tolist(),
                                                                "same_measurement_p50_p95": a2.tolist()}
            rows.append([name, f"{rho:.0e}", int(m.sum())] + [f"{x:.3g}" for x in a1] + [f"{x:.3g}" for x in a2])
    md.append(L.md_table(["set", "rho", "regular neighbours", "first order: median", "95 %", "same measurement: median", "95 %"], rows))
    (L.OUT / "resolution_tables.md").write_text("\n".join(md) + "\n")
    L.write_json(L.OUT / "resolution.json", out)
    print("wrote resolution.json, resolution_tables.md")


if __name__ == "__main__":
    main()
