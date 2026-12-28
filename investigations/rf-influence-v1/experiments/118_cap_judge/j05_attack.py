"""Experiment 118, step 5: the attack on the outcome of the selection rule, and the numbers for
the protocol writer. DEVELOPMENT PHASE; nothing here is frozen and nothing here is a test result.

Reads  rule.json, recompute.csv, record_scan.csv, record_full.csv, the share curves of step 1 and
       the tables assembled by j_data.py. Runs no orbit.
Writes results/118_cap_judge/attack.json, protocol_numbers.json, record_summary.csv
Run    .env/bin/python -B experiments/118_cap_judge/j05_attack.py        (about 1 minute)

Sections of attack.json
  A  can the hier114 set tell the caps apart
  B  where a cap binds wrongly
  C  rho_geo along the period ratio X
  D  record or orbit: starting state, numbering of the bodies, records of several circuits, cloud
  E  the tuned numbers
"""
import json
import math
import time

import pandas as pd

import j04_rule as R4
import j_data as D
import j_lib as J
from j_lib import FC, np

N_BOOT = 4000
LOG2 = math.log10(2.0)


def q3(v):
    v = np.asarray(v, dtype=float)
    v = v[np.isfinite(v)]
    return [float(np.percentile(v, 2.5)), float(np.percentile(v, 50)), float(np.percentile(v, 97.5))]


def p3(v):
    v = np.asarray(v, dtype=float)
    v = v[np.isfinite(v)]
    return [float(np.percentile(v, 16)), float(np.percentile(v, 50)), float(np.percentile(v, 84))]


def boot_stats(S, radius, rng, n_boot=N_BOOT, n_fresh=None):
    """Resampling of orbits: 95 % interval of median x and of the share of near pairs right.
    With n_fresh, a second stage draws a fresh sample of that many orbits from each resample
    (interval for a new sample of that size)."""
    x = S.x(radius)
    near, right = S.per_orbit_counts(radius)
    med, sh = [], []
    for _ in range(n_boot):
        idx = rng.integers(0, S.n, S.n)
        if n_fresh:
            idx = idx[rng.integers(0, S.n, n_fresh)]
        xi = x[idx]
        xi = xi[np.isfinite(xi)]
        med.append(np.median(xi) if len(xi) else np.nan)
        sh.append(right[idx].sum() / max(near[idx].sum(), 1))
    return {"median_x_interval_95": q3(med)[::2], "share_right_interval_95": q3(sh)[::2]}


def sampling_sd(curves, rng, n_rep=300):
    """Per orbit: sd of log10 rho_50 when the neighbours of every rung are drawn again (binomial
    with the measured share and count)."""
    out = {}
    for oid, g in curves.groupby("id"):
        g = g.sort_values("rho")
        vals = []
        for _ in range(n_rep):
            sh = rng.binomial(g.n.to_numpy(), g.share.to_numpy()) / g.n.to_numpy()
            r, code = FC.measured_radius(g.rho.to_numpy(), sh)
            if code == 0:
                vals.append(math.log10(r))
        out[oid] = float(np.std(vals, ddof=1)) if len(vals) > 10 else math.nan
    return out


def interp_log(xs, ys, x):
    """ys at x, linear in log x, clipped to the ends."""
    return float(np.interp(math.log(x), np.log(np.asarray(xs, dtype=float)), np.asarray(ys, dtype=float)))


def main():
    t0 = time.time()
    print(J.BANNER)
    rule = json.loads((J.OUT / "rule.json").read_text())
    c_n = rule["constants"]["c_N_three_digits"]
    choice = rule["rule"]["choice"]
    sets, tabs = D.seven_sets(c_n=c_n)
    H, hier = sets["hier114"], tabs["hier114"]
    rng = np.random.default_rng([J.SEED, 7])
    A, B, C, Dd, E = {}, {}, {}, {}, {}

    # ============================ A: can hier114 tell the caps apart ============================
    hcur = pd.read_csv(J.OUT / "hier_share_curves.csv")
    hcur = hcur[hcur.id.isin(H.ids)]
    sd_h = sampling_sd(hcur, rng)
    lr = np.log10(H.rho50)
    A["orbits"] = H.n
    A["sd_of_log10_rho50"] = float(np.std(lr, ddof=1))
    A["sampling_sd_of_log10_rho50_median_over_orbits"] = float(np.nanmedian(list(sd_h.values())))
    A["sampling_sd_largest"] = float(np.nanmax(list(sd_h.values())))
    A["sampling_sd_of_log10_rho50_root_mean_square"] = float(np.sqrt(np.nanmean(np.array(list(sd_h.values())) ** 2)))
    A["share_of_variance_of_log10_rho50_that_is_not_sampling_error"] = float(1.0 - np.nanmean(np.array(list(sd_h.values())) ** 2) / np.var(lr, ddof=1))
    A["rank_correlation_rho50_with_X"] = J.spearman(H.rho50, H.extra["X"])
    rE = H.radii["rho_geo"] / H.radii["cap_E"]
    rN = H.radii["rho_geo"] / H.radii["cap_N"]
    A["rho_geo_over_cap_E_16_50_84_max"] = p3(rE) + [float(rE.max())]
    A["rho_geo_over_cap_N_16_50_84_max"] = p3(rN) + [float(rN.max())]
    A["PE_binds_on"] = [H.ids[i] for i in np.nonzero(rE > 1)[0]]
    A["PN_binds_on"] = [H.ids[i] for i in np.nonzero(rN > 1)[0]]
    xg, xe = H.x("rho_geo"), H.x("PE")
    A["PE_bound_orbits_x_before_after"] = [[float(xg[i]), float(xe[i])] for i in np.nonzero(rE > 1)[0]]
    A["near_pairs_changed_by_PE"], A["near_pairs_changed_by_PN"] = rule["table"]["hier114"]["PE"]["near_pairs_changed"], rule["table"]["hier114"]["PN"]["near_pairs_changed"]
    # the constants at which a cap would start to cost near pairs on this set (a lower bound on each constant)
    base = H.score("rho_geo")["share_right"]
    scan = {}
    for cap, unit, grid in (("PN", H.extra["N3"], np.geomspace(0.1, 6.0, 120)), ("PE", 1.0 / H.extra["E_perp"], np.geomspace(0.1, 2.0, 120))):
        rows = []
        for c in grid:
            sc = FC.score_set(H.rho50, H.code, np.minimum(H.radii["rho_geo"], c * unit), H.po, H.pr, H.ps)
            rows.append((float(c), sc["share_right"] - base, int((c * unit < H.radii["rho_geo"]).sum()), sc["median_x"]))
        lost = [r for r in rows if r[1] < -0.02]
        best = max(rows, key=lambda r: r[1])
        scan[cap] = {"largest_constant_at_which_it_is_set_aside_by_3a": max(r[0] for r in lost) if lost else None,
                     "best_constant_on_this_set": best[0], "gain_at_the_best_constant": best[1], "orbits_bound_at_the_best_constant": best[2],
                     "median_x_at_the_best_constant": best[3]}
    A["constants_scanned_on_hier114_not_a_tuning"] = scan
    # upper band alone: what a cap would have to do to repair the overshoot
    up = H.extra["X"] >= 4.0
    A["X_4_to_8"] = {"orbits": int(up.sum()), "median_x_rho_geo": float(np.median(xg[up])),
                     "rho50_over_cap_E_16_50_84": p3(H.rho50[up] / H.radii["cap_E"][up]), "rho50_over_cap_N_16_50_84": p3(H.rho50[up] / H.radii["cap_N"][up]),
                     "rho50_times_E_perp_16_50_84": p3(H.rho50[up] * H.extra["E_perp"][up]), "rho50_over_N3_16_50_84": p3(H.rho50[up] / H.extra["N3"][up])}
    A["all"] = {"rho50_times_E_perp_16_50_84": p3(H.rho50 * H.extra["E_perp"]), "rho50_over_N3_16_50_84": p3(H.rho50 / H.extra["N3"]),
                "sd_log10_rho50_times_E_perp": float(np.std(np.log10(H.rho50 * H.extra["E_perp"]), ddof=1)),
                "sd_log10_rho50_over_N3": float(np.std(np.log10(H.rho50 / H.extra["N3"]), ddof=1)),
                "rank_corr_rho50_with_1_over_E_perp": J.spearman(H.rho50, 1 / H.extra["E_perp"]),
                "rank_corr_rho50_with_N3": J.spearman(H.rho50, H.extra["N3"]), "rank_corr_rho50_with_rho_geo": J.spearman(H.rho50, H.radii["rho_geo"])}
    L = sets["lagrange_all"]
    A["for_comparison_lagrange_all_55"] = {"rho50_times_E_perp_16_50_84": p3(L.rho50 * L.extra["E_perp"]), "rho50_over_N3_16_50_84": p3(L.rho50 / L.extra["N3"])}

    # ============================ B: where a cap binds wrongly ============================
    for s in J.CAT_SETS + ("lagrange_tuning", "lagrange_scoring", "lagrange_pilot", "lagrange_all", "hier114"):
        t = rule["table"][s]
        B[s] = {cap: {k: t[cap][k] for k in ("cap_binds", "moved_outside_factor_2", "moved_inside_factor_2", "bound_and_too_strict_after",
                                              "bound_median_x_before_after", "near_pairs_changed")} for cap in ("PE", "PN", "PEN")}
        B[s]["orbits"] = t["rho_geo"]["orbits"]
    op = sets["opened"]
    bN = R4.binds(op, "cap_N")
    B["opened_orbits_where_PN_binds_x_before_after"] = [[float(a), float(b)] for a, b in zip(op.x("rho_geo")[bN], op.x("PN")[bN])]
    B["opened_orbits_where_PN_binds_rho_geo_over_cap"] = [float(v) for v in (op.radii["rho_geo"] / op.radii["cap_N"])[bN]]
    # the constants at which each cap would be set aside by 3(a) on a catalogue set (a lower bound on each constant)
    cat_scan = {}
    for cap, key, grid in (("PN", "N3", np.geomspace(0.05, 6.0, 240)), ("PE", "E_perp", np.geomspace(0.01, 2.0, 240))):
        worst = {}
        for s in J.CAT_SETS:
            S = sets[s]
            unit = S.extra["N3"] if cap == "PN" else 1.0 / S.extra["E_perp"]
            base_s = S.score("rho_geo")["share_right"]
            lost = [float(c) for c in grid
                    if FC.score_set(S.rho50, S.code, np.minimum(S.radii["rho_geo"], c * unit), S.po, S.pr, S.ps)["share_right"] - base_s < -0.02]
            worst[s] = max(lost) if lost else None
        cat_scan[cap] = {"largest_constant_set_aside_by_set": worst,
                         "largest_over_the_five_sets": max(v for v in worst.values() if v is not None) if any(worst.values()) else None}
    B["constants_at_which_a_cap_is_set_aside_on_a_catalogue_set"] = cat_scan
    # Lagrange by band of beta (all 55; the tuning orbits are among them)
    beta = L.extra["beta"].astype(float)
    bands = []
    for lo, hi in ((0.08, 0.12), (0.12, 0.3), (0.3, 0.7), (0.7, 1.25)):
        m = (beta >= lo) & (beta < hi)
        if m.sum():
            row = {"beta": [lo, hi], "orbits": int(m.sum())}
            for r in ("rho_geo", "PE", "PN", "PEN"):
                x = L.x(r)[m]
                row[r] = {"median_x": float(np.median(x)), "too_strict_by_factor_2": int((x > LOG2).sum()), "too_generous_by_factor_2": int((x < -LOG2).sum())}
            bands.append(row)
    B["lagrange_by_band_of_beta_all_55"] = bands
    xs = {r: L.x(r) for r in ("rho_geo", "PE", "PN", "PEN")}
    B["lagrange_all_55_within_factor_2"] = {r: int((np.abs(v) <= LOG2).sum()) for r, v in xs.items()}
    B["lagrange_all_55_sd_x"] = {r: float(np.std(v, ddof=1)) for r, v in xs.items()}
    far = np.abs(np.log10(L.radii["PE"] / L.radii["PN"])) > LOG2
    B["lagrange_PE_and_PN_differ_by_more_than_factor_2"] = {"orbits": int(far.sum()), "PN_nearer": int((np.abs(xs["PN"][far]) < np.abs(xs["PE"][far])).sum()),
                                                           "PE_nearer": int((np.abs(xs["PE"][far]) < np.abs(xs["PN"][far])).sum())}

    # ============================ C: rho_geo along X ============================
    X = H.extra["X"].astype(float)
    bands = []
    for lo, hi in J.X_BANDS:
        m = (X >= lo) & ((X < hi) | (hi == 8.0))
        Sb = H.subset(m)
        row = {"X": [lo, hi], "orbits": int(m.sum())}
        for r in ("rho_geo", "PE", "PN", "rho_S2", "rho_cov_c"):
            sc = Sb.score(r)
            row[r] = {k: sc[k] for k in ("median_x", "half_width", "near_right", "near_pairs", "share_right", "within_factor_2")}
        cut = Sb.refit()
        row["C0"] = dict(Sb.score(cut), radius=cut)
        bands.append(row)
    C["by_band"] = bands
    lx = np.log10(X)
    slope = np.polyfit(lx, xg, 1)
    bs = []
    for _ in range(N_BOOT):
        i = rng.integers(0, H.n, H.n)
        bs.append(np.polyfit(lx[i], xg[i], 1)[0])
    C["slope_of_x_per_decade_of_X"] = [float(slope[0])] + q3(bs)[::2]
    C["rank_correlation_x_with_X"] = J.spearman(xg, X)
    C["x_too_generous_by_factor_2"] = int((xg < -LOG2).sum())
    C["x_too_strict_by_factor_2"] = int((xg > LOG2).sum())
    C["upper_band_all_too_generous"] = int((xg[X >= 4] < 0).sum())
    cut = H.refit()
    near_g, right_g = H.per_orbit_counts("rho_geo")
    near_c, right_c = H.per_orbit_counts(cut)
    dd = []
    for _ in range(1000):                      # the radius of C0 is refitted on every resample
        i = rng.integers(0, H.n, H.n)
        Hb = H.resample(i)
        nb_, rb_ = Hb.per_orbit_counts(Hb.refit())
        dd.append(rb_.sum() / nb_.sum() - right_g[i].sum() / near_g[i].sum())
    C["C0_minus_rho_geo_share"] = [float(right_c.sum() / near_c.sum() - right_g.sum() / near_g.sum())] + q3(dd)[::2]
    C["C0_radius"] = cut

    # ============================ D: record or orbit ============================
    own = pd.read_csv(J.OUT / "recompute.csv")
    scan_f, full_f = J.OUT / "record_scan.csv", J.OUT / "record_full.csv"
    if scan_f.exists():
        sc = pd.read_csv(scan_f)
        kap = own.set_index("id").kappa_exact
        sc["N3"] = [FC.N3(h, kap[i]) for h, i in zip(sc.h3_max, sc.id)]
        rows = []
        for (s, oid), g in sc.groupby(["set", "id"]):
            st, nu = g[g.variant == "start"].sort_values("index"), g[g.variant == "numbering"]
            rec = float(st.N3.iloc[0])
            row = {"set": s, "id": oid, "N3_record": rec, "N3_min_over_starts": float(st.N3.min()), "N3_max_over_starts": float(st.N3.max()),
                   "factor_over_starts": float(st.N3.max() / st.N3.min()), "N3_record_over_min": float(rec / st.N3.min()),
                   "N3_record_over_median_of_starts": float(rec / st.N3.median()),
                   "factor_over_numberings": float(nu.N3.max() / nu.N3.min()), "N3_min_over_numberings": float(nu.N3.min()),
                   "starts_failed": int(st.h3_max.isna().sum()), "omega_miss_max": float(g.omega_miss.max())}
            oc = g[g.variant == "one_circuit"]
            if len(oc):
                row["h3_one_circuit_over_record"] = float(oc.h3_max.iloc[0] / st.h3_max.iloc[0])
            rows.append(row)
        RS = pd.DataFrame(rows)
        RS.to_csv(J.OUT / "record_summary.csv", index=False)
        by = {}
        for s, g in RS.groupby("set"):
            by[s] = {"orbits": int(len(g)), "factor_over_16_starts_median_max": [float(g.factor_over_starts.median()), float(g.factor_over_starts.max())],
                     "orbits_with_factor_over_starts_above_1.1": int((g.factor_over_starts > 1.1).sum()),
                     "factor_over_6_numberings_median_max": [float(g.factor_over_numberings.median()), float(g.factor_over_numberings.max())],
                     "orbits_with_factor_over_numberings_above_1.1": int((g.factor_over_numberings > 1.1).sum()),
                     "N3_record_over_smallest_of_starts_median_max": [float(g.N3_record_over_min.median()), float(g.N3_record_over_min.max())],
                     "N3_record_over_median_of_starts_16_50_84": p3(g.N3_record_over_median_of_starts)}
            if "h3_one_circuit_over_record" in g and g.h3_one_circuit_over_record.notna().any():
                by[s]["h3_max_one_circuit_over_record_minus_1_largest"] = float((g.h3_one_circuit_over_record - 1).abs().max())
        Dd["N3_by_set"] = by
        # hier114: PN with N3 taken at the least favourable start or numbering instead of the record's
        rs = RS[RS.set == "hier114"].set_index("id").loc[H.ids]
        worst = np.minimum(rs.N3_min_over_starts.to_numpy(), rs.N3_min_over_numberings.to_numpy())
        pn_w = np.minimum(H.radii["rho_geo"], c_n * worst)
        scw = FC.score_set(H.rho50, H.code, pn_w, H.po, H.pr, H.ps)
        Dd["hier114_PN_with_the_smallest_N3_over_starts_and_numberings"] = {
            "orbits_bound": int((c_n * worst < H.radii["rho_geo"]).sum()), "share_right": scw["share_right"], "median_x": scw["median_x"],
            "largest_rho_geo_over_cap": float((H.radii["rho_geo"] / (c_n * worst)).max())}
        # Lagrange: the constant and the scores if the records started elsewhere on the orbit
        lag = tabs["lagrange"].set_index("id")
        st = sc[(sc.set == "lagrange") & (sc.variant == "start")]
        tune_ids = list(lag[lag.half == "tuning"].index)
        Ls = sets["lagrange_scoring"]
        per_start = []
        for j in range(16):
            n3j = st[st["index"] == j].set_index("id").N3
            cj = D.tune_constant(lag.loc[tune_ids, "rho50"], lag.loc[tune_ids, "rho_geo"], n3j.loc[tune_ids])
            pj = np.minimum(Ls.radii["rho_geo"], cj * n3j.loc[Ls.ids].to_numpy())
            p0 = np.minimum(Ls.radii["rho_geo"], c_n * n3j.loc[Ls.ids].to_numpy())
            sj = FC.score_set(Ls.rho50, Ls.code, pj, Ls.po, Ls.pr, Ls.ps)
            s0 = FC.score_set(Ls.rho50, Ls.code, p0, Ls.po, Ls.pr, Ls.ps)
            per_start.append({"start_index": j, "fraction_of_period": j / 16, "c_N_tuned_at_this_start": cj,
                              "scoring_half_share_with_that_constant": sj["share_right"], "scoring_half_median_x_with_that_constant": sj["median_x"],
                              "scoring_half_half_width_with_that_constant": sj["half_width"],
                              "scoring_half_share_with_c_N_of_the_record_start": s0["share_right"],
                              "scoring_half_median_x_with_c_N_of_the_record_start": s0["median_x"],
                              "rank_corr_N3_with_rho50_all_55": J.spearman(n3j.loc[L.ids], L.rho50)})
        Dd["lagrange_if_the_records_started_elsewhere"] = per_start
        cs = [p["c_N_tuned_at_this_start"] for p in per_start]
        shs = [p["scoring_half_share_with_that_constant"] for p in per_start]
        Dd["lagrange_c_N_over_16_starts_min_max"] = [float(min(cs)), float(max(cs))]
        Dd["lagrange_scoring_share_over_16_starts_min_median_max"] = [float(min(shs)), float(np.median(shs)), float(max(shs))]
        Dd["lagrange_scoring_share_with_fixed_c_N_over_16_starts_min_max"] = [
            float(min(p["scoring_half_share_with_c_N_of_the_record_start"] for p in per_start)),
            float(max(p["scoring_half_share_with_c_N_of_the_record_start"] for p in per_start))]
        # orbit-level variants from the 16 starts: smallest and median N3 along the orbit
        for label, col in (("smallest_N3_over_starts", "N3_min_over_starts"),):
            n3o = RS.set_index("id")[col]
            cj = D.tune_constant(lag.loc[tune_ids, "rho50"], lag.loc[tune_ids, "rho_geo"], n3o.loc[tune_ids])
            pj = np.minimum(Ls.radii["rho_geo"], cj * n3o.loc[Ls.ids].to_numpy())
            sj = FC.score_set(Ls.rho50, Ls.code, pj, Ls.po, Ls.pr, Ls.ps)
            ph = np.minimum(H.radii["rho_geo"], cj * n3o.loc[H.ids].to_numpy())
            sh = FC.score_set(H.rho50, H.code, ph, H.po, H.pr, H.ps)
            Dd["lagrange_and_hier114_with_" + label] = {"c_N_tuned": cj, "lagrange_scoring_share": sj["share_right"], "lagrange_scoring_median_x": sj["median_x"],
                                                        "hier114_orbits_bound": int((cj * n3o.loc[H.ids].to_numpy() < H.radii["rho_geo"]).sum()),
                                                        "hier114_share": sh["share_right"], "hier114_share_of_rho_geo": base}
    if full_f.exists():
        fu = pd.read_csv(full_f)
        rows = {}
        for (s, oid), g in fu.groupby(["set", "id"]):
            b = g[(g.variant == "start") & (g.fraction_of_period == 0.0)].iloc[0]
            st = g[g.variant == "start"]
            nu = g[g.variant == "numbering"].iloc[0]
            rows.setdefault(s, []).append({c + "_start": float((st[c] / b[c] - 1).abs().max()) for c in ("rho_geo", "rho_S2", "rho_cov_c", "E_perp", "kappa_exact")}
                                          | {c + "_numbering": float(abs(nu[c] / b[c] - 1)) for c in ("rho_geo", "rho_S2", "rho_cov_c", "E_perp", "kappa_exact")})
        Dd["largest_relative_change_with_the_starting_point_and_the_numbering"] = {
            s: {"orbits": len(v), **{k: float(max(r[k] for r in v)) for k in v[0]}} for s, v in rows.items()}
    # the cloud
    cl = {}
    for s, g in own.groupby("set"):
        cl[s] = {"orbits": int(len(g)),
                 "rho_geo_four_other_clouds_largest_factor": float(np.maximum(g.rho_geo_other_clouds_max / g.rho_geo, g.rho_geo / g.rho_geo_other_clouds_min).max()),
                 "rho_geo_orbits_changed_by_more_than_10_percent": int(((g.rho_geo_other_clouds_max / g.rho_geo > 1.1) | (g.rho_geo_other_clouds_min / g.rho_geo < 0.9)).sum()),
                 "rho_geo_dense_over_registered_min_median_max": [float((g.rho_geo_dense / g.rho_geo).min()), float((g.rho_geo_dense / g.rho_geo).median()), float((g.rho_geo_dense / g.rho_geo).max())],
                 "E_perp_four_other_clouds_largest_factor": float(np.maximum(g.E_perp_other_clouds_max / g.E_perp, g.E_perp / g.E_perp_other_clouds_min).max()),
                 "E_perp_dense_over_registered_min_median_max": [float((g.E_perp_dense / g.E_perp).min()), float((g.E_perp_dense / g.E_perp).median()), float((g.E_perp_dense / g.E_perp).max())]}
    Dd["cloud_of_directions"] = cl
    o = own.set_index("id")
    for name, S in (("hier114", H), ("lagrange_scoring", sets["lagrange_scoring"])):
        dense = o.loc[S.ids, "rho_geo_dense"].to_numpy()
        e_dense = o.loc[S.ids, "E_perp_dense"].to_numpy()
        a = FC.score_set(S.rho50, S.code, dense, S.po, S.pr, S.ps)
        b = FC.score_set(S.rho50, S.code, np.minimum(dense, FC.C_E / e_dense), S.po, S.pr, S.ps)
        n_ = FC.score_set(S.rho50, S.code, np.minimum(dense, S.radii["cap_N"]), S.po, S.pr, S.ps)
        Dd.setdefault("scores_with_the_dense_cloud", {})[name] = {
            "rho_geo": [a["median_x"], a["share_right"]], "PE": [b["median_x"], b["share_right"]], "PN": [n_["median_x"], n_["share_right"]],
            "registered_cloud_rho_geo_PE_PN_share": [S.score(r)["share_right"] for r in ("rho_geo", "PE", "PN")]}
    big = own[(own.rho_geo_other_clouds_max / own.rho_geo > 1.1) | (own.rho_geo_other_clouds_min / own.rho_geo < 0.9)]
    Dd["orbits_whose_rho_geo_moves_by_more_than_10_percent_with_the_cloud"] = [
        {"set": r.set, "id": r.id, "rho_geo": r.rho_geo, "other_clouds_min": r.rho_geo_other_clouds_min, "other_clouds_max": r.rho_geo_other_clouds_max,
         "dense": r.rho_geo_dense} for r in big.itertuples()]
    n_multi, n_rows = 0, 0
    wanted = J.allowed_ids()
    for f in list(J.CATALOGUE_PREP.values()) + [J.R113 / "dev_prep.jsonl", J.R111 / "pilot_prep.jsonl", J.R116 / "dev_prep.jsonl"]:
        for prow in J.read_jsonl(f):
            tw = prow.get("twist") or {}
            if prow.get("id") in wanted and tw.get("status") == "ok":
                n_rows += 1
                n_multi += int(bool((tw.get("multi") or {}).get("chosen_shift")))
    Dd["stored_twists_read"] = n_rows
    Dd["stored_twists_taken_from_a_shifted_starting_point"] = n_multi
    # the recomputed values of step 2 against the stored ones
    cat_t, lag_t = tabs["catalogue"].set_index("orbit_id"), tabs["lagrange"].set_index("id")
    hier_t = hier.set_index("id")
    against = {}
    for name, tab, sel in (("catalogue (12 orbits)", cat_t, ~own.set.isin(["lagrange", "hier114"])), ("lagrange (55)", lag_t, own.set == "lagrange"),
                           ("hier114 (53)", hier_t, own.set == "hier114")):
        o = own[sel].set_index("id")
        against[name] = {c: float((o[c] / tab.loc[o.index, c] - 1).abs().max()) for c in D.COLS}
        against[name]["orbits"] = int(len(o))
    t117 = pd.read_csv(J.R117 / "orbit_table.csv").set_index("id")
    both = [i for i in own.id if i in t117.index]
    against["N3_against_experiment_117"] = {"orbits": len(both), "largest_relative_difference": float((own.set_index("id").loc[both, "N3"] / t117.loc[both, "N3"] - 1).abs().max())}
    prim = pd.read_csv(J.ROOT / "results/105_refine_geometry/primitive.csv").set_index("orbit_id")
    both = [i for i in own.id if i in prim.index]
    ob = own.set_index("id").loc[both]
    against["K_and_m_against_experiment_105"] = {
        "orbits": len(both), "K_equal": int((ob.K == prim.loc[both, "prim_mult"]).sum()),
        "m_equal_modulo_K": int((((ob.m_1 - prim.loc[both, "m_1"]) % ob.K == 0) & ((ob.m_2 - prim.loc[both, "m_2"]) % ob.K == 0)).sum())}
    hp = {prow["id"]: prow for prow in J.read_jsonl(J.R116 / "dev_prep.jsonl")}
    oh = own[own.set == "hier114"]
    against["K_and_m_against_experiment_116"] = {"orbits": int(len(oh)), "K_equal": int(sum(int(k) == int(hp[i]["K"]) for i, k in zip(oh.id, oh.K)))}
    against["Krein_signs_equal_to_stored"] = int(own.sigma_equals_stored.sum())
    against["largest_miss_of_an_eigenvalue_angle"] = float(own.eig_miss.max())
    against["smallest_mismatch_at_T_over_K_for_single_circuit_records"] = float(own[own.K == 1].cover_mismatch_smallest_K2_to_6.min())
    against["cpu_seconds_of_step_2"] = float(own.cpu.sum())
    Dd["recomputation_against_stored_values"] = against
    Dd["recomputation"] = {"K_values_by_set": {s: sorted(int(v) for v in set(g.K)) for s, g in own.groupby("set")},
                           "largest_relative_difference_h3_max_to_stored": float((own.h3_max / own.h3_stored - 1).abs().max()),
                           "quadratic_part_left_by_the_change_of_variables_largest": float(own.nf_quadratic_left.max())}

    # ============================ E: tuned numbers ============================
    E["numbers_in_the_primary"] = [
        {"number": "f_1 = f_2 = 0.25, f_3 = 0.5", "tuned_on": "137 orbits of the opened family (experiment 105)"},
        {"number": "f_4 = 1", "tuned_on": "fixed by construction; a choice"},
        {"number": "c_N = %g" % c_n, "tuned_on": "24 orbits of the Lagrange tuning half (median x = 0); 95 %% of 500 other splits %.2f to %.2f" % tuple(rule["constants"]["c_N_500_other_splits_2.5_50_97.5"][::2])},
    ]
    E["sensitivity_of_the_choice_to_c_N"] = rule["sensitivity_to_c_N"]

    J.write_json(J.OUT / "attack.json", {"status": J.BANNER, "choice_of_the_rule": choice, "c_N": c_n, "A_can_hier114_tell_the_caps_apart": A,
                                         "B_where_a_cap_binds_wrongly": B, "C_rho_geo_along_X": C, "D_record_or_orbit": Dd, "E_tuned_numbers": E})

    # ============================ numbers for the protocol writer ============================
    P = {"status": J.BANNER, "primary": choice, "c_N": c_n, "resamples": N_BOOT}
    fam = {"opened (test set A)": ("opened", 138), "roadmap_case1 (test set D; development set R3)": ("R3", 96),
           "roadmap_case2 (test set C2; development set R4)": ("R4", 96), "roadmap_case2 (development set pilot2)": ("pilot2", 96),
           "Lagrange (test set L; scoring half, 24 orbits)": ("lagrange_scoring", 48), "Lagrange (all 55; the constant was tuned on 24 of them)": ("lagrange_all", 48),
           "hier114 (test set H)": ("hier114", 48)}
    exp = {}
    for label, (s, n_fresh) in fam.items():
        S = sets[s]
        row = {"development_orbits": S.n, "fresh_sample_size_assumed": n_fresh}
        for r in sorted({choice, "PE", "PN", "rho_geo", "rho_S2"}):
            scr = S.score(r)
            row[r] = {"median_x": scr["median_x"], "half_width": scr["half_width"], "share_right": scr["share_right"],
                      "development": boot_stats(S, r, rng), "fresh_sample": boot_stats(S, r, rng, n_fresh=n_fresh)}
        exp[label] = row
    P["expected_on_fresh_orbits"] = exp
    # hier114 by band (level along X)
    P["hier114_by_band_of_X"] = [{"X": b["X"], "orbits": b["orbits"], "median_x": b[choice]["median_x"], "half_width": b[choice]["half_width"],
                                  "share_right": b[choice]["share_right"], "C0_share": b["C0"]["share_right"]} for b in C["by_band"]]
    S3 = H.subset(X >= 3.0)
    cut3 = S3.refit()
    P["hier114_X_at_least_3"] = {"orbits": S3.n, choice: {k: S3.score(choice)[k] for k in ("median_x", "half_width", "share_right", "within_factor_2")},
                                 "rho_S2": {k: S3.score("rho_S2")[k] for k in ("median_x", "half_width", "share_right")},
                                 "C0": dict({k: S3.score(cut3)[k] for k in ("median_x", "half_width", "share_right")}, radius=cut3),
                                 "largest_rho_geo_over_cap_N": float((S3.radii["rho_geo"] / S3.radii["cap_N"]).max()),
                                 "largest_rho_geo_over_cap_E": float((S3.radii["rho_geo"] / S3.radii["cap_E"]).max()),
                                 "sd_of_log10_rho50": float(np.std(np.log10(S3.rho50), ddof=1))}
    # orbit-level yes/no reading at one reference distance
    ref = {}
    lcur = pd.read_csv(J.OUT / "lagrange_share_curves.csv")
    for name, S, cur in (("hier114", H, hcur), ("lagrange_all", L, lcur[lcur.id.isin(L.ids)])):
        pos = {o: i for i, o in enumerate(S.ids)}
        rows = []
        for rho, g in cur.groupby("rho"):
            if len(g) < 0.9 * S.n:
                continue
            idx = np.array([pos[o] for o in g.id])
            yes = g.share.to_numpy() >= 0.5
            row = {"rho": float(rho), "orbits_with_this_rung": int(len(g)), "orbits_regular_at_this_distance": int(yes.sum())}
            for r in sorted({choice, "PE", "PN", "rho_geo", "rho_S2"}):
                row["right_" + r] = int(((S.radii[r][idx] >= rho) == yes).sum())
            row["right_majority_answer"] = int(max(yes.sum(), len(g) - yes.sum()))
            rows.append(row)
        bal = min(rows, key=lambda r: abs(r["orbits_regular_at_this_distance"] / r["orbits_with_this_rung"] - 0.5))
        ref[name] = {"rungs": rows, "most_balanced_rung": bal, "median_rho50": float(np.median(S.rho50))}
    P["orbit_level_reading"] = ref
    # level shift of the draws
    ls = {}
    for name, S, cur in (("hier114", H, hcur), ("lagrange_all", L, lcur[lcur.id.isin(L.ids)])):
        at50, atP, rho_ls = [], [], []
        for i, oid in enumerate(S.ids):
            g = cur[cur.id == oid].sort_values("rho")
            g = g[np.isfinite(g.level_shift_median) & (g.level_shift_median > 0)]
            at50.append(interp_log(g.rho, g.level_shift_median, S.rho50[i]))
            atP.append(interp_log(g.rho, g.level_shift_median, min(max(S.radii[choice][i], g.rho.min()), g.rho.max())))
            # distance at which the median level shift of the draws reaches 0.05 (log-log interpolation)
            lsv, rv = np.log(g.level_shift_median.to_numpy()), np.log(g.rho.to_numpy())
            rho_ls.append(float(np.exp(np.interp(math.log(0.05), lsv, rv))) if lsv.max() >= math.log(0.05) else math.inf)
        at50, atP, rho_ls = np.array(at50), np.array(atP), np.array(rho_ls)
        x = S.x(choice)
        big50, bigP = at50 > 0.05, atP > 0.05
        ls[name] = {"level_shift_at_rho50_16_50_84_max": p3(at50) + [float(at50.max())], "level_shift_at_P_16_50_84_max": p3(atP) + [float(atP.max())],
                    "orbits_with_level_shift_at_rho50_above_0.05": int(big50.sum()), "orbits_with_level_shift_at_P_above_0.05": int(bigP.sum()),
                    "median_x_where_level_shift_at_P_above_0.05": float(np.median(x[bigP])) if bigP.any() else None,
                    "median_x_elsewhere": float(np.median(x[~bigP])) if (~bigP).any() else None,
                    "rank_correlation_x_with_level_shift_at_rho50": J.spearman(x, at50),
                    "rank_correlation_x_with_level_shift_at_P": J.spearman(x, atP)}
        if name == "hier114":
            ls[name]["level_shift_at_P_by_band_median"] = {"%g to %g" % (lo, hi): float(np.median(atP[(X >= lo) & ((X < hi) | (hi == 8.0))])) for lo, hi in J.X_BANDS}
            ls[name]["orbits_above_0.05_at_P_by_band"] = {"%g to %g" % (lo, hi): int(bigP[(X >= lo) & ((X < hi) | (hi == 8.0))].sum()) for lo, hi in J.X_BANDS}
            ls[name]["rank_correlation_level_shift_at_rho50_with_X"] = J.spearman(at50, X)
            keep = ~bigP
            Sk = S.subset(keep)
            ls[name]["scores_of_P_without_those_orbits"] = {k: Sk.score(choice)[k] for k in ("orbits", "median_x", "half_width", "share_right")}
            ls[name]["X_of_orbits_above_0.05_at_P_min_max"] = [float(X[bigP].min()), float(X[bigP].max())] if bigP.any() else None
            ls[name]["orbits_with_X_above_4_and_level_shift_at_P_above_0.05"] = int((bigP & (X >= 4)).sum())
            ls[name]["orbits_with_X_below_4_and_level_shift_at_P_above_0.05"] = int((bigP & (X < 4)).sum())
    P["level_shift_of_the_draws"] = ls
    # linearly unstable orbits of hier114
    chk = json.loads((J.OUT / "radii_check.json").read_text())["hier114"]
    P["hier114_linearly_unstable"] = {"pairs": chk["linearly_unstable_pairs"], "pairs_with_share_at_least_half": chk["linearly_unstable_pairs_with_share_at_least_half"]}
    J.write_json(J.OUT / "protocol_numbers.json", P)
    print("written attack.json, protocol_numbers.json;", round(time.time() - t0), "s")


if __name__ == "__main__":
    main()
