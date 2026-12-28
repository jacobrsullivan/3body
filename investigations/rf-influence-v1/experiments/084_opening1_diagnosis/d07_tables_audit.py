"""EXPLORATORY (post hoc). Question 5: numbers behind the points of analysis_before_postfreeze/
tables.md that look inconsistent or surprising. Nothing here changes a verdict.

Reads stage files of the frozen run (read-only), hcompress_larger_K.jsonl (d07a) and the tables
of d00/d03. Writes results/084_opening1_diagnosis/q5_summary.json and q5_tables.md.
"""
import collections
import json

import numpy as np

import diag_lib as dl
import analyse_lockbox as al          # frozen, imported read-only (only exact_weighted_upper is used)


def bal_acc(y, p):
    y, p = np.asarray(y), np.asarray(p)
    return 0.5 * ((p[y == 1] == 1).mean() + (p[y == 0] == 0).mean())


def main():
    T = dl.load_table()
    N = dl.load_neigh()
    by = {o["id"]: o for o in T}
    cfg = dl.cfg()
    out = {}
    md = ["# Question 5 tables (EXPLORATORY, post hoc; written by d07_tables_audit.py)\n"]

    # ---- A. H-compress at larger K
    hc_frozen = {r["id"]: r for r in dl.read_jsonl(dl.RUN / "hcompress.jsonl")}
    hc = {r["id"]: r for r in dl.read_jsonl(dl.OUT / "hcompress_larger_K.jsonl")}
    y = np.array([int(o["verdict"] == "stable") for o in T])
    rows, A = [], {}
    for K in ("64", "96", "128", "192", "256"):
        p = np.array([int(bool(hc[o["id"]]["K"][K]["predicted_stable"])) for o in T])
        mg = np.array([hc[o["id"]]["K"][K]["margin"] if not isinstance(hc[o["id"]]["K"][K]["margin"], str) else np.nan for o in T])
        true_m = np.array([o["margin"] for o in T])
        st = y == 1
        relerr = np.abs(mg[st] - true_m[st]) / np.abs(true_m[st])
        A[K] = {"pred_stable_and_stable": int((p[st] == 1).sum()), "pred_stable_and_unstable": int((p[~st] == 1).sum()),
                "pred_unstable_and_stable": int((p[st] == 0).sum()), "pred_unstable_and_unstable": int((p[~st] == 0).sum()),
                "bal_acc": float(bal_acc(y, p)), "overflow": int(sum(bool(hc[o["id"]]["K"][K]["overflow"]) for o in T)),
                "median_rel_error_of_margin_linearly_stable": float(np.nanmedian(relerr))}
        rows.append([K, A[K]["pred_stable_and_stable"], A[K]["pred_stable_and_unstable"], A[K]["pred_unstable_and_stable"],
                     A[K]["pred_unstable_and_unstable"], f"{A[K]['bal_acc']:.3f}", A[K]["overflow"],
                     dl.fmt(A[K]["median_rel_error_of_margin_linearly_stable"], 2)])
    same64 = sum(bool(hc[i]["K"]["64"]["predicted_stable"]) == bool(hc_frozen[i]["K"]["64"]["predicted_stable"]) for i in hc)
    nrm = np.array([hc_frozen[o["id"]]["norms_0_64"] for o in T])
    osc = (nrm[:, 1:] ** 2)
    A["frozen_K64_same_prediction"] = f"{same64} of {len(hc)}"
    A["share_of_power_of_harmonics_1_to_64_in_33_to_64_median_min_max"] = [
        float(np.median(osc[:, 32:].sum(1) / osc.sum(1))), float((osc[:, 32:].sum(1) / osc.sum(1)).min()),
        float((osc[:, 32:].sum(1) / osc.sum(1)).max())]
    A["harmonic_of_largest_norm_median_min_max"] = [float(np.median(1 + osc.argmax(1))), int(1 + osc.argmax(1).min()),
                                                    int(1 + osc.argmax(1).max())]
    A["norm_of_harmonic_64_over_largest_median"] = float(np.median(nrm[:, 64] / nrm[:, 1:].max(1)))
    A["dmin_over_rmax_quantiles_0_25_50_75_100"] = np.percentile([o["d_min"] / o["r_max"] for o in T], [0, 25, 50, 75, 100]).tolist()
    A["frozen_margin_at_K64_linearly_stable_median_max"] = [
        float(np.median([hc_frozen[o["id"]]["K"]["64"]["margin"] for o in T if o["verdict"] == "stable"])),
        float(np.max([hc_frozen[o["id"]]["K"]["64"]["margin"] for o in T if o["verdict"] == "stable"]))]
    out["h_compress_larger_K"] = A
    md.append("## C1-K beyond the registered K (exploratory; the registered test ends at K = 64)\n")
    md.append(dl.md_table(["K", "pred. stable & stable", "pred. stable & unstable", "pred. unstable & stable",
                           "pred. unstable & unstable", "balanced accuracy", "overflows",
                           "median relative error of the margin, linearly stable orbits"], rows))

    # ---- B. the drift test
    alive, meg, dr = N["alive"], N["megno"], N["drift"]
    m = alive & (meg <= 3.0) & (dr > 1e-7) & (N["energy_err"] <= 1e-9)
    B = {"neighbours_alive_at_2000": int(alive.sum()), "megno_above_3": int((alive & (meg > 3)).sum()),
         "drift_only_flags": int(m.sum()), "drift_only_flags_by_rung": np.bincount(N["rho_index"][m], minlength=9).tolist(),
         "drift_only_flags_already_departed_under_primary": int((m & (N["label_primary"] == 1)).sum()),
         "labels_changed_from_regular_by_the_drift_test": int((m & (N["label_primary"] == 0)).sum()),
         "orbits_touched": int(len(set(N["orbit"][m & (N["label_primary"] == 0)].tolist()))),
         "Y_changed": int(sum(o["o3"]["primary"]["Y"] != o["o3"]["with_drift"]["Y"] for o in T)),
         "rho50_changed": int(sum(abs(o["o3"]["primary"]["rho50"] - o["o3"]["with_drift"]["rho50"]) > 0 for o in T))}
    out["drift_test"] = B

    # ---- C. closure of the reference states
    C = {}
    for s in dl.STRATA:
        ss = [o for o in T if o["stratum"] == s]
        cl = np.array([o["closure_used"] for o in ss])
        C[s] = {"n": len(ss), "above_1e-12": int((cl > 1e-12).sum()), "above_1e-10": int((cl > 1e-10).sum()),
                "max": float(cl.max()), "median": float(np.median(cl)), "refined_and_accepted": int(sum(o["refine_accepted"] for o in ss))}
    out["closure_of_reference_states"] = C
    md.append("\n## Closure error of the reference states (the states around which neighbours are drawn)\n")
    md.append(dl.md_table(["stratum", "orbits", "above the bound 1e-12", "above 1e-10", "largest", "median", "refined and accepted"],
                          [[s, d["n"], d["above_1e-12"], d["above_1e-10"], dl.fmt(d["max"], 2), dl.fmt(d["median"], 2),
                            d["refined_and_accepted"]] for s, d in C.items()]))

    # ---- D/E. flags and undecided orbits
    fl = json.loads((dl.RUN / "flags.json").read_text())
    fam = np.load(dl.OUT / "family_labels.npz")
    und, lam_u, clo_u, mg_u, ids_u = 0, [], [], [], []
    near, near_agree = 0, 0
    flag_true = sum(bool(v) for v in fl["flags"].values())
    with open(dl.RUN / "labels.jsonl") as fh:
        for line in fh:
            r = json.loads(line)
            if r["verdict"] == "undecided":
                und += 1
                lam_u.append(r["lam_max"])
                clo_u.append(r["closure"])
                mg_u.append(r["margin"])
                ids_u.append(r["id"])
            elif abs(r["margin"]) < 1e-4:
                near += 1
                near_agree += int(bool(fl["flags"][r["id"]]) == (r["verdict"] == "stable"))
    m1u = np.array([float(i.split(":")[-1].split("_")[0]) for i in ids_u])
    m2u = np.array([float(i.split(":")[-1].split("_")[1]) for i in ids_u])
    lad = dl.read_jsonl(dl.RUN / "ladder.jsonl")
    D = {"flags_true": flag_true, "labeller_A_stable": int((fam["verdict"] == 1).sum()), "stability_kind_of_the_flag": fl["stability_kind"],
         "decided_orbits_with_abs_margin_below_1e-4": near, "of_these_flag_equals_verdict": near_agree,
         "undecided": {"n": und, "flagged_stable": int(sum(bool(fl["flags"][i]) for i in ids_u)),
                       "margin_min_max": [float(min(mg_u)), float(max(mg_u))],
                       "lam_max_min_median_max": [float(min(lam_u)), float(np.median(lam_u)), float(max(lam_u))],
                       "closure_min_median_max": [float(min(clo_u)), float(np.median(clo_u)), float(max(clo_u))],
                       "m1_range": [float(m1u.min()), float(m1u.max())], "m2_range": [float(m2u.min()), float(m2u.max())],
                       "ladder_sampled": len(lad), "ladder_verdicts": dict(collections.Counter(r["verdict"] for r in lad)),
                       "ladder_rungs": dict(collections.Counter(str(r["prec"]) for r in lad)),
                       "ladder_margin_min_max": [float(min(r["margin"] for r in lad)), float(max(r["margin"] for r in lad))]}}
    out["flags_and_undecided"] = D

    # ---- F. bar (ii): what the exact bound can see
    pop = json.loads((dl.RUN / "sample.json").read_text())["population"]
    strata = ["un1", "un2", "un3", "un4", "un5", "undecided"]
    n_s = [7, 45, 64, 64, 64, 32]
    W = np.array([pop[s] for s in strata], float)
    cases = {"observed, primary label (no orbit with Y = 1)": [0, 0, 0, 0, 0, 0],
             "observed, departure bound off": [4, 18, 4, 1, 0, 0],
             "hypothetical: every sampled orbit of un1, un2, un3 has Y = 1": [7, 45, 64, 0, 0, 0],
             "hypothetical: every sampled orbit of un1 to un4 has Y = 1": [7, 45, 64, 64, 0, 0],
             "hypothetical: one orbit of un5 has Y = 1": [0, 0, 0, 0, 1, 0]}
    Fb = {"weights": dict(zip(strata, (W / W.sum()).tolist()))}
    rows = []
    for name, k in cases.items():
        b, ps = al.exact_weighted_upper(n_s, k, W, 0.05)
        share = float(np.sum(W / W.sum() * np.array(k) / np.array(n_s)))
        Fb[name] = {"events": k, "weighted_share": share, "exact_upper_bound": b}
        rows.append([name, " / ".join(str(x) for x in k), dl.fmt(share, 3), f"{b:.4f}", "met" if b <= 0.05 else "not met"])
    out["bar_ii_sensitivity"] = Fb
    md.append("\n## Bar (ii): the exact stratified bound under observed and hypothetical counts\n")
    md.append("Weights of the sampling strata: " + ", ".join(f"{s} {dl.fmt(w, 2)}" for s, w in Fb["weights"].items()) + "\n")
    md.append(dl.md_table(["case", "orbits with Y = 1 in un1 / un2 / un3 / un4 / un5 / undecided", "weighted share",
                           "exact 95 % upper bound", "bar (ii) (needs <= 0.05)"], rows))

    # ---- G. blocks
    blocks = collections.defaultdict(lambda: collections.Counter())
    for o in T:
        blocks[o["block"]]["n"] += 1
        blocks[o["block"]]["stable"] += o["verdict"] == "stable"
        for v in ("primary", "departure_off"):
            blocks[o["block"]]["Y1_" + v] += o["o3"][v]["Y"]
    e1, e2 = cfg["analysis"]["blocks"]["m1_edges"], cfg["analysis"]["blocks"]["m2_edges"]
    fb = collections.defaultdict(lambda: [0, 0])
    bi = np.searchsorted(e1, fam["m1"], side="right")
    bj = np.searchsorted(e2, fam["m2"], side="right")
    for i, j, v in zip(bi, bj, fam["verdict"]):
        fb[f"b{i}{j}"][0] += 1
        fb[f"b{i}{j}"][1] += int(v == 1)
    G = {b: {"sampled": c["n"], "sampled_linearly_stable": c["stable"], "Y1_primary": c["Y1_primary"],
             "Y1_departure_off": c["Y1_departure_off"], "family": fb[b][0], "family_linearly_stable": fb[b][1]}
         for b, c in sorted(blocks.items())}
    out["blocks"] = G
    md.append("\n## Mass-plane blocks of the leave-one-block-out baselines\n")
    md.append(dl.md_table(["block", "orbits in the family", "of these linearly stable", "sampled", "sampled linearly stable",
                           "Y = 1 (primary)", "Y = 1 (bound off)"],
                          [[b, d["family"], d["family_linearly_stable"], d["sampled"], d["sampled_linearly_stable"],
                            d["Y1_primary"], d["Y1_departure_off"]] for b, d in G.items()]))

    # ---- H. H-boundary
    hb = json.loads((dl.RUN / "hboundary.json").read_text())
    H = {}
    rows = []
    for n, s in hb["sizes"].items():
        sc = s["P1"]["scores"]["nonanchor"]
        bl = {k: v["scores"]["nonanchor"]["bal_acc"] if "scores" in v else None for k, v in s["baselines"].items()} \
            if isinstance(s["baselines"], dict) else {}
        H[n] = {"P1_bal_acc": sc["bal_acc"], "P1_FN_stable_called_unstable": sc["FN"], "P1_FP_unstable_called_stable": sc["FP"],
                "best_baseline": s["best_baseline"], "best_baseline_bal_acc": s["best_baseline_bal_acc"],
                "anchors_with_stable_label": s["anchors_stable_label"], "anchors_skipped": len(s["anchors_skipped_unusable"]),
                "test_stable": s["test_stable"], "test_unstable": s["test_unstable"],
                "baselines_at_0.5": sorted(k for k, v in bl.items() if v is not None and abs(v - 0.5) < 1e-9),
                "baseline_bal_acc": bl}
        rows.append([n, f"{sc['bal_acc']:.5f}", sc["FN"], sc["FP"], s["best_baseline"], f"{s['best_baseline_bal_acc']:.5f}",
                     s["anchors_stable_label"], len(s["anchors_skipped_unusable"])])
    # where the skipped anchors of the largest size are
    sk = hb["sizes"]["1000"]["anchors_skipped_unusable"]
    H["skipped_anchors_1000"] = {"n": len(sk), "verdicts": dict(collections.Counter(int(fam["verdict"][i]) for i in sk)),
                                 "m1_range": [float(fam["m1"][sk].min()), float(fam["m1"][sk].max())],
                                 "m2_range": [float(fam["m2"][sk].min()), float(fam["m2"][sk].max())],
                                 "margin_max": float(np.nanmax(fam["margin"][sk]))}
    out["h_boundary"] = H
    md.append("\n## H-boundary: errors of P1 by side and the best baseline, by number of anchors\n")
    md.append(dl.md_table(["anchors", "P1 balanced accuracy", "P1: linearly stable called unstable", "P1: linearly unstable called stable",
                           "best baseline (chosen with the test labels)", "its balanced accuracy", "anchors with a stable label",
                           "anchors skipped as unusable"], rows))

    # ---- I. labeller B
    lb = dl.read_jsonl(dl.RUN / "labeller_b.jsonl")
    dd = []
    for r in lb:
        o = by[r["id"]]
        if r.get("s1") is None:
            continue
        mr = min(r["s1"], r["s2"])
        dd.append((abs(mr - o["margin_rho"]), abs(mr - o["margin_rho"]) / abs(o["margin_rho"]), o["short"], o["stratum"], o["margin_rho"]))
    dd.sort(reverse=True)
    out["labeller_b"] = {"largest_abs_differences": [{"orbit": d[2], "stratum": d[3], "margin_rho_A": d[4], "abs_diff": d[0],
                                                      "rel_diff": d[1]} for d in dd[:5]],
                         "largest_abs_difference_among_linearly_stable": max(d[0] for d in dd if d[3].startswith("st")),
                         "largest_rel_difference_all": max(d[1] for d in dd)}

    # ---- J. what the not-regular neighbours of linearly stable orbits are
    names = [str(x) for x in N["label_names"]]
    J = {}
    rows = []
    for s in ("st1", "st2", "st3", "st4"):
        idx = [o["index"] for o in T if o["stratum"] == s]
        mm = np.isin(N["orbit"], idx)
        J[s] = {}
        for j, rho in enumerate(cfg["o3"]["rho_ladder"]):
            c = np.bincount(N["label_primary"][mm & (N["rho_index"] == j)], minlength=len(names))
            J[s][str(rho)] = {names[i]: int(c[i]) for i in range(len(names)) if c[i]}
            rows.append([s, f"{rho:g}", int(c.sum())] + [int(c[names.index(k)]) for k in ("regular", "departed", "chaotic", "escape", "close", "unreliable")])
    out["labels_by_rung_linearly_stable"] = J
    md.append("\n## Neighbour labels (primary) of the linearly stable strata by rho\n")
    md.append(dl.md_table(["stratum", "rho", "neighbours", "regular", "departed", "chaotic", "escape", "close", "unreliable"], rows))
    # time at which close approaches happen (linearly stable orbits, rho = 1e-4)
    idx = [o["index"] for o in T if o["verdict"] == "stable"]
    mc = np.isin(N["orbit"], idx) & (N["rho_index"] == 2) & (N["label_primary"] == names.index("close"))
    out["close_approach_times_linearly_stable_at_1e-4"] = {
        "n": int(mc.sum()), "t_end_quantiles_5_50_95_periods": np.percentile(N["t_end"][mc], [5, 50, 95]).tolist()}
    # ---- K. energy errors
    ee = N["energy_err"]
    out["energy_error"] = {"max": float(np.nanmax(ee)), "above_1e-9": int((ee > 1e-9).sum()),
                           "above_1e-9_and_alive_at_2000": int(((ee > 1e-9) & alive).sum()),
                           "label_unreliable_primary": int((N["label_primary"] == names.index("unreliable")).sum())}
    dl.write_json(dl.OUT / "q5_summary.json", out)
    (dl.OUT / "q5_tables.md").write_text("\n".join(md))
    print("\n".join(md))
    print(json.dumps({k: out[k] for k in ("drift_test", "flags_and_undecided", "labeller_b", "energy_error",
                                          "close_approach_times_linearly_stable_at_1e-4")}, indent=1))
    print(json.dumps({k: v for k, v in A.items() if not k.isdigit()}, indent=1))
    print(json.dumps(H["skipped_anchors_1000"]), {n: H[n]["baselines_at_0.5"] for n in ("30", "100", "300", "1000")})


if __name__ == "__main__":
    main()
