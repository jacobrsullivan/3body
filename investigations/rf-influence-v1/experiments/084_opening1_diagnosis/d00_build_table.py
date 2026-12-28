"""EXPLORATORY (post hoc). Step 0: one compact table per sampled orbit and one per neighbour run.

Reads (read-only) sample.json, prep.jsonl, neighbours.jsonl, conversion.jsonl of the opening-1
run. Labels and share curves are computed with the frozen functions (rfi.neighbourhood.classify,
lockbox_lib.summarise_orbit, lockbox_lib.rho50_coded) so that they equal the frozen analysis.
Writes results/084_opening1_diagnosis/orbits.json and neighbours_compact.npz, and checks the
headline counts of the frozen analysis (78/63/0/276 etc.).
"""
import collections
import json
import math

import numpy as np

import diag_lib as dl
import lockbox_lib as pl                      # frozen, imported read-only
from rfi import neighbourhood as nb           # frozen, imported read-only

LAB_CODE = {k: i for i, k in enumerate(pl.LABELS)}


def main():
    dl.OUT.mkdir(parents=True, exist_ok=True)
    cfg = dl.cfg()
    samp = json.loads((dl.RUN / "sample.json").read_text())
    prep = {r["id"]: r for r in dl.read_jsonl(dl.RUN / "prep.jsonl")}
    conv = {r["id"]: r for r in dl.read_jsonl(dl.RUN / "conversion.jsonl")}
    neigh = collections.defaultdict(list)
    with open(dl.RUN / "neighbours.jsonl") as fh:
        for line in fh:
            r = json.loads(line)
            neigh[r["orbit"]].append(r)
    thr = {v: pl.label_thresholds(cfg, v) for v in dl.VARIANTS}
    pop = samp["population"]
    n_in = collections.Counter(s["stratum_sampling"] for s in samp["sample"])
    orbits, cols = [], collections.defaultdict(list)
    for io, s in enumerate(samp["sample"]):
        p = prep[s["id"]]
        res = neigh[s["id"]]
        assert p["status"] == "ok" and len(res) == 320, (s["id"], len(res))
        lab, tw, orb = p["label"], p["twist"], p["orb"]
        o = {"id": s["id"], "short": dl.short(s["id"]), "index": io, "masses": p["masses"],
             "stratum": s["stratum"], "stratum_sampling": s["stratum_sampling"], "block": s["block"],
             "weight": pop[s["stratum_sampling"]] / n_in[s["stratum_sampling"]],
             "margin": s["margin"], "margin_rho": s["margin_rho"], "verdict": s["verdict"], "S_bin": int(s["S_bin"]),
             "label_prec": s.get("label_prec"),
             "stab_index": lab["rho"], "lam_max": lab["lam_max"], "angles_turns": lab["angles_turns"],
             "coeffs": lab["coeffs"], "margin_refined": lab["margin"],
             "period": orb["period"], "ell": orb["ell"], "u": orb["u"], "d_min": orb["d_min"], "r_max": orb["r_max"],
             "energy": orb["energy"], "Tstar": orb["scale_free_period"], "closure_used": p["refine"]["closure_used"],
             "refine_accepted": p["refine"]["accepted"], "scores": p["scores"], "twist_status": tw["status"]}
        if tw["status"] == "ok":
            for k in ("omega", "sigma", "tau", "det_tau", "tau_eig", "tau_hat", "det_tau_hat", "action_unit",
                      "delta_by_order", "delta4", "delta4_k", "h2_max", "h3_max", "cond_V", "tau_err_rel",
                      "tau_cond_inv", "min_divisor_quadratic", "min_divisor_cubic", "resonance_actions",
                      "s2_detail", "first_pass_status", "margin_reduced_map"):
                o[k] = tw.get(k)
            o["resonances"] = [{k: r.get(k) for k in ("k", "k0", "order", "dist", "kind", "action", "action_mode")}
                               for r in tw["resonances"]]
            # N_j of run_regular_test.modewise_scales: the O3 norm squared of the mode vectors
            g = nb.metric_diagonal(orb["masses"], 2, orb["ell"], orb["u"])
            modes = [np.array([complex(c[0], c[1]) for c in v]) for v in tw["mode_vectors_inertial"]]
            o["mode_norm_N"] = [float(np.sum(g * (m.real ** 2 + m.imag ** 2))) for m in modes]
        c = conv.get(s["id"])
        if c and c.get("status") == "ok":
            o["kappa"] = {k: c[k] for k in ("kappa_1", "kappa_2", "kappa_tot", "kappa_tot_p05_p50_p95")}
            a = np.array(c["rows"])
            rho_of = np.array(cfg["o3"]["rho_ladder"])[a[:, 0].astype(int)]
            o["kappa"]["kappa_1_median"] = float(np.median(a[:, 3] / rho_of ** 2))
            o["kappa"]["kappa_2_median"] = float(np.median(a[:, 4] / rho_of ** 2))
            o["kappa"]["residual_median_by_rho"] = c["residual_median_by_rho"]
        o["o3"] = {}
        for v in dl.VARIANTS:
            for hz, tag in ((2000, ""), (1000, "_N1000")):
                if tag and v not in ("primary", "departure_off"):
                    continue
                sm = pl.summarise_orbit(res, hz, thr[v], cfg)
                r50, code = pl.rho50_coded(sm, cfg)
                o["o3"][v + tag] = {"share": sm["share"], "n": sm["n"], "counts": sm["counts"], "Y": sm["Y"],
                                    "y_share": sm["y_share"], "rho50": r50, "rho50_code": code,
                                    "regular_radius": sm["regular_radius"], "mean_share": sm["mean_share"]}
        orbits.append(o)
        for r in res:
            h = r["horizons"].get("2000") or {}
            h1 = r["horizons"].get("1000") or {}
            cols["orbit"].append(io)
            cols["rho_index"].append(r["rho_index"])
            cols["k"].append(r["k"])
            cols["t_end"].append(r["t_end"])
            cols["alive"].append(bool(h.get("alive")))
            cols["megno"].append(h.get("megno", np.nan) if h.get("alive") else np.nan)
            cols["megno_1000"].append(h1.get("megno", np.nan) if h1.get("alive") else np.nan)
            cols["drift"].append(h.get("drift", np.nan) if h.get("alive") else np.nan)
            cols["excursion"].append(h.get("excursion", np.nan) if h.get("alive") else np.nan)
            cols["excursion_1000"].append(h1.get("excursion", np.nan) if h1.get("alive") else np.nan)
            cols["excursion_end"].append(r.get("excursion_end", np.nan))
            cols["excursion_first"].append(r.get("excursion_first_period", np.nan))
            cols["energy_err"].append(r.get("energy_err", np.nan))
            cols["phase"].append(r.get("phase", np.nan))
            cols["r_min_over_dmin"].append(r.get("r_min_over_dmin", np.nan))
            cols["r_max_over_rmax"].append(r.get("r_max_over_rmax", np.nan))
            cols["status"].append(LAB_CODE.get(r["status"], -1) if r["status"] != "completed" else 100)
            for v in ("primary", "departure_30", "departure_100", "departure_off"):
                cols["label_" + v].append(LAB_CODE[nb.classify(r, 2000, thr[v])])
    dl.write_json(dl.OUT / "orbits.json", orbits)
    arrs = {k: np.asarray(v, dtype=(np.float64 if isinstance(v[0], float) else None)) for k, v in cols.items()}
    np.savez_compressed(dl.OUT / "neighbours_compact.npz", label_names=np.array(pl.LABELS), **arrs)
    # check against the frozen analysis
    chk = {}
    for v in dl.VARIANTS:
        t = collections.Counter((o["S_bin"], o["o3"][v]["Y"]) for o in orbits)
        chk[v] = [t[(1, 1)], t[(1, 0)], t[(0, 1)], t[(0, 0)]]
    st = [o for o in orbits if o["verdict"] == "stable"]
    chk["n_linearly_stable"] = len(st)
    chk["rho50_codes_primary"] = dict(collections.Counter(o["o3"]["primary"]["rho50_code"] for o in st))
    chk["frozen_tables_md"] = {"primary": [78, 63, 0, 276], "with_drift": [78, 63, 0, 276], "departure_30": [113, 28, 1, 275],
                               "departure_100": [115, 26, 9, 267], "departure_off": [115, 26, 27, 249]}
    chk["all_equal"] = all(chk[v] == chk["frozen_tables_md"][v] for v in dl.VARIANTS)
    dl.write_json(dl.OUT / "d00_check.json", chk)
    print(json.dumps(chk, indent=1))
    print("orbits", len(orbits), "neighbour runs", len(cols["orbit"]))


if __name__ == "__main__":
    main()
