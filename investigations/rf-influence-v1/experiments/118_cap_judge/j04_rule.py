"""Experiment 118, step 4: the constant c_N from the Lagrange tuning half, the table of the seven
development sets, and the selection rule of LOGBOOK.md entry 16, decision 3, applied to the letter.
DEVELOPMENT PHASE; nothing here is frozen and nothing here is a test result.

Rule (entry 16, decision 3; written before experiment 116 had data):
  PE = min(rho_geo, 1.41 / E_perp).  PN = min(rho_geo, c_N x N3), c_N tuned on the same 24
  Lagrange orbits by the same rule (median x = 0).
  (a) A cap is set aside if, against rho_geo unchanged, it lowers the share of near pairs right by
      more than 0.02 on the hier114 development set or on any catalogue set.
  (b) Of the caps that remain, the one with the higher mean share of near pairs right over the
      seven development sets (Lagrange: scoring half only) becomes the primary. If the paired
      resampling interval of the difference contains 0, PN is preferred.
  (c) If none remains, rho_geo stays the primary.
  (d) If rho_geo itself misses on hier114 (|median x| above 0.3 and no cap repairs it), that is
      diagnosed before any freeze.

Reads  the tables assembled by j_data.py (stored values; recompute.csv of step 2 for the check)
Writes results/118_cap_judge/rule.json, table.md, orbit_radii.csv
Run    .env/bin/python -B experiments/118_cap_judge/j04_rule.py        (about 20 s)
"""
import math
import time

import pandas as pd

import j_data as D
import j_lib as J
from j_lib import FC, np

N_BOOT = 10000
RADII = ("rho_geo", "PE", "PN", "PEN", "rho_S2", "rho_cov_c")
LABEL = {"rho_geo": "rho_geo (C2)", "PE": "PE = min(rho_geo, 1.41 / E_perp)", "PN": "PN = min(rho_geo, c_N x N3)",
         "PEN": "min of both caps", "rho_S2": "rho_S2 (C1)", "rho_cov_c": "rho_cov x 0.637",
         "C0": "one refitted radius (C0)", "rho_cov_c_PE": "min(rho_cov x 0.637, 1.41 / E_perp)",
         "rho_cov_c_PN": "min(rho_cov x 0.637, c_N x N3)"}
SET_LABEL = {"opened": "opened", "R4": "R4", "pilot2": "pilot2", "R3": "R3 (merged ladder)", "R2b": "R2b (at least 20 turns)",
             "lagrange_scoring": "Lagrange, scoring half", "hier114": "hier114", "lagrange_tuning": "Lagrange, tuning half",
             "lagrange_pilot": "Lagrange, pilot", "lagrange_all": "Lagrange, all 55"}


def binds(S, cap):
    rg, c = S.radii["rho_geo"], S.radii[cap]
    return np.array([FC.cap_binds(a, b) for a, b in zip(rg, c)])


def set_scores(S):
    out = {}
    for r in RADII + ("rho_cov_c_PE", "rho_cov_c_PN"):
        out[r] = S.score(r)
    cut = S.refit()
    out["C0"] = dict(S.score(cut), radius=cut)
    bE, bN = binds(S, "cap_E"), binds(S, "cap_N")
    out["PE"]["cap_binds"], out["PN"]["cap_binds"], out["PEN"]["cap_binds"] = int(bE.sum()), int(bN.sum()), int((bE | bN).sum())
    # orbits where rho_geo was within a factor 2 of the measured radius and the cap moves it outside, and the reverse
    xg = S.x("rho_geo")
    for cap, b in (("PE", bE), ("PN", bN), ("PEN", bE | bN)):
        xc = S.x(cap)
        inside_g, inside_c = np.abs(xg) <= math.log10(2), np.abs(xc) <= math.log10(2)
        out[cap]["moved_outside_factor_2"] = int((b & inside_g & ~inside_c).sum())
        out[cap]["moved_inside_factor_2"] = int((b & ~inside_g & inside_c).sum())
        out[cap]["bound_and_too_strict_after"] = int((b & (xc > 0)).sum())
        out[cap]["bound_median_x_before_after"] = [float(np.median(xg[b])), float(np.median(xc[b]))] if b.any() else None
        out[cap]["near_pairs_changed"] = int(sum(abs(a - c) for a, c in zip(S.per_orbit_counts("rho_geo")[1], S.per_orbit_counts(cap)[1])))
    return out


def boot_mean_share(sets, names, radii, n_boot, rng):
    """Resampling of orbits inside each set: (n_boot, len(radii)) array of the mean over the sets of
    the share of near pairs right, the same resample for every radius."""
    acc = np.zeros((n_boot, len(radii)))
    per_set = {}
    for name in names:
        S = sets[name]
        idx = rng.integers(0, S.n, size=(n_boot, S.n))
        vals = np.empty((n_boot, len(radii)))
        for j, r in enumerate(radii):
            near, right = S.per_orbit_counts(r)
            vals[:, j] = right[idx].sum(axis=1) / near[idx].sum(axis=1)
        per_set[name] = vals
        acc += vals
    return acc / len(names), per_set


def q3(v):
    return [float(np.percentile(v, 2.5)), float(np.percentile(v, 50)), float(np.percentile(v, 97.5))]


def apply_rule(sets, table, rng, n_boot=N_BOOT):
    """Decision 3 of entry 16, to the letter. Returns the dict that goes to rule.json."""
    rule = {}
    # (a)
    aside = {}
    for cap in ("PE", "PN"):
        diffs = {s: table[s][cap]["share_right"] - table[s]["rho_geo"]["share_right"] for s in J.CAT_SETS + ("hier114",)}
        worst = min(diffs.values())
        aside[cap] = {"difference_to_rho_geo_by_set": diffs, "largest_loss": float(-min(0.0, worst)),
                      "set_aside": bool(worst < -0.02)}
    rule["a"] = aside
    remain = [c for c in ("PE", "PN") if not aside[c]["set_aside"]]
    rule["caps_that_remain"] = remain
    # (b)
    means = {r: float(np.mean([table[s][r]["share_right"] for s in J.SEVEN])) for r in RADII}
    rule["mean_share_over_seven_sets"] = means
    bm, per_set = boot_mean_share(sets, J.SEVEN, ("rho_geo", "PE", "PN", "PEN"), n_boot, rng)
    d = bm[:, 1] - bm[:, 2]
    rule["b"] = {"PE_minus_PN": means["PE"] - means["PN"], "interval_95": q3(d)[::2], "resamples": n_boot,
                 "interval_90": [float(np.percentile(d, 5)), float(np.percentile(d, 95))],
                 "interval_80": [float(np.percentile(d, 10)), float(np.percentile(d, 90))],
                 "share_of_resamples_with_PE_above_PN": float((d > 0).mean()), "share_with_equal": float((d == 0).mean()),
                 "share_of_resamples_with_PE_below_PN": float((d < 0).mean()),
                 "interval_contains_0": bool(np.percentile(d, 2.5) <= 0.0 <= np.percentile(d, 97.5)),
                 "PE_minus_rho_geo": [means["PE"] - means["rho_geo"]] + q3(bm[:, 1] - bm[:, 0])[::2],
                 "PN_minus_rho_geo": [means["PN"] - means["rho_geo"]] + q3(bm[:, 2] - bm[:, 0])[::2],
                 "PEN_minus_PN": [means["PEN"] - means["PN"]] + q3(bm[:, 3] - bm[:, 2])[::2],
                 "by_set_PE_minus_PN": {s: [table[s]["PE"]["share_right"] - table[s]["PN"]["share_right"]]
                                        + q3(per_set[s][:, 1] - per_set[s][:, 2])[::2] for s in J.SEVEN}}
    if len(remain) == 2:
        if rule["b"]["interval_contains_0"]:
            choice, why = "PN", "both caps remain; the interval of PE minus PN contains 0, so PN is preferred (the tie rule of 3(b))"
        else:
            choice = "PE" if means["PE"] > means["PN"] else "PN"
            why = "both caps remain; the interval of the difference excludes 0; the cap with the higher mean share is taken"
    elif len(remain) == 1:
        choice, why = remain[0], "one cap remains after 3(a)"
    else:
        choice, why = "rho_geo", "no cap remains (3(c)): rho_geo stays the primary, the caps are secondary readings"
    rule["choice"], rule["why"] = choice, why
    # (d)
    hg = table["hier114"]["rho_geo"]["median_x"]
    rule["d"] = {"median_x_of_rho_geo_on_hier114": hg, "bar": 0.3, "misses_by_the_bar": bool(abs(hg) > 0.3),
                 "median_x_with_PE": table["hier114"]["PE"]["median_x"], "median_x_with_PN": table["hier114"]["PN"]["median_x"]}
    return rule


def fmt_cell(sc, with_binds=False):
    s = "%+.2f / %.2f / %d of %d (%.3f)" % (sc["median_x"], sc["half_width"], sc["near_right"], sc["near_pairs"], sc["share_right"])
    if with_binds:
        s += " [%d]" % sc["cap_binds"]
    return s


def main():
    t0 = time.time()
    print(J.BANNER)
    # ---- c_N and C_E from the tuning half, by the stated rule
    sets0, tabs = D.seven_sets()
    lag = tabs["lagrange"]
    tune = lag[lag.half == "tuning"]
    c_n_exact = D.tune_constant(tune.rho50, tune.rho_geo, tune.N3)
    c_e_exact = D.tune_constant(tune.rho50, tune.rho_geo, 1.0 / tune.E_perp)
    c_n = float("%.3g" % c_n_exact)
    consts = {"c_N_tuning_half_exact": c_n_exact, "c_N_three_digits": c_n, "C_E_tuning_half_exact": c_e_exact, "C_E_used": FC.C_E,
              "c_N_of_experiment_117": 5.12, "tuning_orbits": int(len(tune)),
              "c_N_scoring_half": D.tune_constant(lag[lag.half == "scoring"].rho50, lag[lag.half == "scoring"].rho_geo, lag[lag.half == "scoring"].N3),
              "c_N_all_48_draws": D.tune_constant(lag[lag.half != "pilot"].rho50, lag[lag.half != "pilot"].rho_geo, lag[lag.half != "pilot"].N3),
              "c_N_all_55": D.tune_constant(lag.rho50, lag.rho_geo, lag.N3)}
    # other splits of the 48 draws into 24 and 24 (how firmly the 24 orbits fix the constant)
    rng = np.random.default_rng([J.SEED, 4])
    d48 = lag[lag.half != "pilot"].reset_index(drop=True)
    cs, ce = [], []
    for _ in range(500):
        pick = rng.permutation(48)[:24]
        cs.append(D.tune_constant(d48.rho50[pick], d48.rho_geo[pick], d48.N3[pick]))
        ce.append(D.tune_constant(d48.rho50[pick], d48.rho_geo[pick], 1.0 / d48.E_perp[pick]))
    consts["c_N_500_other_splits_2.5_50_97.5"] = q3(cs)
    consts["C_E_500_other_splits_2.5_50_97.5"] = q3(ce)
    if abs(c_n - FC.C_N) > 1e-12:
        print("NOTE: final_candidates.C_N = %g differs from the value recomputed here, %g" % (FC.C_N, c_n))
    print("c_N = %.5f -> %g; C_E = %.5f (used %g)" % (c_n_exact, c_n, c_e_exact, FC.C_E))

    # ---- the table
    sets, tabs = D.seven_sets(c_n=c_n)
    names = J.SEVEN + ("lagrange_tuning", "lagrange_pilot", "lagrange_all")
    table = {s: set_scores(sets[s]) for s in names}
    rule = apply_rule(sets, table, np.random.default_rng([J.SEED, 5]))
    print("rule 3(a):", {c: (round(v["largest_loss"], 4), v["set_aside"]) for c, v in rule["a"].items()})
    print("means:", {k: round(v, 4) for k, v in rule["mean_share_over_seven_sets"].items()})
    print("PE - PN: %+.4f [%+.4f, %+.4f]; choice: %s" % (rule["b"]["PE_minus_PN"], *rule["b"]["interval_95"], rule["choice"]))

    # ---- the same with this experiment's own recomputed radii (Lagrange and hier114 in full, 12 catalogue orbits)
    own = {}
    if (J.OUT / "recompute.csv").exists():
        sets_o, tabs_o = D.seven_sets(c_n=c_n, use_own=True)
        lag_o = tabs_o["lagrange"]
        t_o = lag_o[lag_o.half == "tuning"]
        own["c_N_from_own_values"] = D.tune_constant(t_o.rho50, t_o.rho_geo, t_o.N3)
        own["C_E_from_own_values"] = D.tune_constant(t_o.rho50, t_o.rho_geo, 1.0 / t_o.E_perp)
        own["orbits_with_own_values_catalogue_lagrange_hier"] = tabs_o["own_values_used"]
        table_o = {s: set_scores(sets_o[s]) for s in J.SEVEN}
        own["near_right_differences_to_stored"] = {
            s: {r: table_o[s][r]["near_right"] - table[s][r]["near_right"] for r in RADII} for s in J.SEVEN}
        own["largest_change_of_median_x"] = float(max(abs(table_o[s][r]["median_x"] - table[s][r]["median_x"]) for s in J.SEVEN for r in RADII))
        own["rule_choice_with_own_values"] = apply_rule(sets_o, table_o, np.random.default_rng([J.SEED, 5]), 2000)["choice"]
        print("own values:", own)

    # ---- how the choice depends on c_N (the constant is known to a factor of about 1.4 either way)
    sens = {}
    for c in sorted({3.0, consts["c_N_500_other_splits_2.5_50_97.5"][0], 4.0, c_n, 6.5, consts["c_N_500_other_splits_2.5_50_97.5"][2], 8.0, 12.0}):
        s_c, _ = D.seven_sets(c_n=c)
        t_c = {s: set_scores(s_c[s]) for s in J.SEVEN}
        r_c = apply_rule(s_c, t_c, np.random.default_rng([J.SEED, 5]), 2000)
        sens["%.4g" % c] = {"PN_set_aside": r_c["a"]["PN"]["set_aside"], "largest_loss_PN": r_c["a"]["PN"]["largest_loss"],
                            "mean_PN": r_c["mean_share_over_seven_sets"]["PN"], "PE_minus_PN": r_c["b"]["PE_minus_PN"],
                            "interval_95": r_c["b"]["interval_95"], "choice": r_c["choice"],
                            "PN_binds_by_set": {s: t_c[s]["PN"]["cap_binds"] for s in J.SEVEN},
                            "lagrange_scoring_PN": t_c["lagrange_scoring"]["PN"]["share_right"]}
    # the constant at which PN starts to bind, and to cost near pairs, on each set
    bind_at = {}
    for s in J.CAT_SETS + ("hier114",):
        S = sets[s]
        ratio = S.radii["rho_geo"] / S.extra["N3"]
        bind_at[s] = {"largest_rho_geo_over_N3": float(np.nanmax(ratio)), "largest_rho_geo_times_E_perp_over_1.41": float(np.nanmax(S.radii["rho_geo"] * S.extra["E_perp"] / FC.C_E))}
    out = {"status": J.BANNER, "constants": consts, "rule": rule, "table": table, "own_values": own, "sensitivity_to_c_N": sens,
           "where_the_caps_start_to_bind": bind_at, "seconds": time.time() - t0}
    J.write_json(J.OUT / "rule.json", out)

    # ---- per-orbit radii of the seven sets (ids as already named under results/)
    rows = []
    for s in J.CAT_SETS + ("lagrange_all", "hier114"):
        S = sets[s]
        for i, oid in enumerate(S.ids):
            rows.append({"set": s, "id": oid, "rho50": S.rho50[i], "code": S.code[i], **{k: S.radii[k][i] for k in S.radii},
                         "E_perp": S.extra["E_perp"][i], "N3": S.extra["N3"][i], "kappa_exact": S.extra["kappa_exact"][i],
                         "h3_max": S.extra["h3_max"][i]})
    pd.DataFrame(rows).to_csv(J.OUT / "orbit_radii.csv", index=False)

    # ---- table.md
    L = ["# Experiment 118: the seven development sets and the radii that go to the test\n",
         "**" + J.BANNER + "** Written by `experiments/118_cap_judge/j04_rule.py`; numbers in `rule.json`. "
         "x = log10(measured rho_50 / predicted radius), x < 0: too generous. Each cell: median x / half width (half of the 16 %% to 84 %% "
         "range of x) / near pairs right (share); in square brackets the number of orbits on which a cap binds (is strictly below rho_geo). "
         "A near pair is an (orbit, rung) pair with the rung within half a decade of the measured rho_50; the rule is right for it when "
         "[rung <= predicted radius] equals [share of regular neighbours >= 1/2]. C_E = 1.41; c_N = %g (median x = 0 on the 24 orbits of the "
         "Lagrange tuning half; exact value %.4f). The Lagrange tuning half, the pilot and all 55 orbits are shown beside the seven sets and are not out of sample.\n" % (c_n, c_n_exact),
         "| radius | " + " | ".join(SET_LABEL[s] for s in names) + " | mean of the seven shares |",
         "|---|" + "---|" * (len(names) + 1)]
    for r in RADII + ("C0", "rho_cov_c_PE", "rho_cov_c_PN"):
        cells = [fmt_cell(table[s][r], r in ("PE", "PN", "PEN")) for s in names]
        mean7 = np.mean([table[s][r]["share_right"] for s in J.SEVEN])
        L.append("| " + LABEL[r] + " | " + " | ".join(cells) + " | %.3f |" % mean7)
    L.append("\nOrbits per set: " + ", ".join("%s %d" % (SET_LABEL[s], sets[s].n) for s in names) + ".")
    L.append("Radius of C0 per set: " + ", ".join("%s %.3g" % (SET_LABEL[s], table[s]["C0"]["radius"]) for s in names) + ".")
    (J.OUT / "table.md").write_text("\n".join(L) + "\n")
    print("written rule.json, table.md, orbit_radii.csv;", round(time.time() - t0), "s")


if __name__ == "__main__":
    main()
