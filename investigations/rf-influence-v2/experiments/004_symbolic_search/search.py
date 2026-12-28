"""Campaign 2, phase 0, experiment 004: run the symbolic search on the development table.

DEVELOPMENT work; nothing here is a test result.

  env -u RFI_UNSEAL_LOCKBOX PYTHONDONTWRITEBYTECODE=1 <V1>/.env/bin/python -B search.py <family_group|family_supergroup> [orbit_inputs] [orbit_weights]

orbit_inputs: the search without the two inputs that are quantities of the record (N3c, S3_nf_radius).
orbit_weights: sensitivity; every training orbit weighs the same (default: every training group).
The tag G of the output files is the grouping followed by the options.

Writes, under results/004_symbolic_search/, for the grouping G:
  scores_<G>.csv.gz     every formula: in-sample loss, leave-one-unit-out loss per unit and its mean
  top_<G>.csv           the best 5 formulas by the leave-out loss: per fold the free numbers and the scores
  nested_<G>.csv        per outer unit: the formula picked by the inner leave-out score (which never
                        saw the outer unit) and its scores on the outer unit
  baselines_<G>.csv     the rule of campaign 1 (stored P_R, P_V), rho_S2, one best radius per fold
  summary_<G>.json      counts and headline numbers
"""
import json
import os
import sys
import time

import numpy as np
import pandas as pd

import sslib as S


def subsets(d, unit, g):
    """Orbit subsets on which a fold is read: the whole left-out unit, and inside it the deciding
    orbits of N2 and of N3 of round 4."""
    out = {"unit": unit == g}
    for s in ("N2", "N3"):
        m = (unit == g) & (d.set.to_numpy() == s) & (d.deciding_r4.to_numpy() == 1)
        if m.any():
            out[s + "_deciding"] = m
    for fg in sorted(d.family_group[unit == g].unique()):
        m = (unit == g) & (d.family_group.to_numpy() == fg)
        if m.sum() != (unit == g).sum():
            out[fg] = m
    return out


def detail(row, label, d, X, y, unit, units):
    """Per fold: free numbers and scores of one formula on the left-out unit."""
    U = len(units)
    recs = []
    par_all, pred_all = S.fit_predict(row, X, y, unit, range(U))
    recs.append({"formula": label, "fold_left_out": "none (in sample)", "read_on": "all orbits",
                 **S.xstats(y - pred_all, pred_all, y), **{"par_" + k: v for k, v in par_all.items()}})
    for g in range(U):
        par, pred = S.fit_predict(row, X, y, unit, [u for u in range(U) if u != g])
        for name, m in subsets(d, unit, g).items():
            recs.append({"formula": label, "fold_left_out": units[g], "read_on": name if name != "unit" else units[g],
                         **S.xstats(y[m] - pred[m], pred[m], y[m]), **{"par_" + k: v for k, v in par.items()}})
    return recs


def main():
    grouping, tag = S.parse_args(sys.argv[1:])
    t0 = time.time()
    d, X, y, unit, units = S.load(grouping)
    U = len(units)
    F = S.formula_table()
    ins, lgo, inner = S.score_all(F, X, y, unit, U)
    F["text"] = [S.text(r) for _, r in F.iterrows()]
    F["n_free"] = F.fam.map(S.NFREE)
    F["loss_in_sample"] = ins
    F["loss_lgo"] = lgo.mean(1)
    for g, u in enumerate(units):
        F["mse_left_out_" + u] = lgo[:, g]
    F["rank_lgo"] = F.loss_lgo.rank(method="first").astype(int)
    F["rank_in_sample"] = F.loss_in_sample.rank(method="first").astype(int)
    F.sort_values("rank_lgo").to_csv(os.path.join(S.OUT, "scores_%s.csv.gz" % tag), index=False,
                                     float_format="%.6g")

    # consistency of the batched scores with the direct fit, on 300 formulas drawn at random and the top 20
    rng = np.random.default_rng(4)
    chk = list(rng.choice(len(F), 300, replace=False)) + list(F.sort_values("rank_lgo").index[:20])
    worst = 0.0
    for f in chk:
        for g in range(U):
            _, pred = S.fit_predict(F.loc[f], X, y, unit, [u for u in range(U) if u != g])
            m = unit == g
            worst = max(worst, abs(np.mean((y[m] - pred[m]) ** 2) - lgo[f, g]))

    # the five best by the leave-out loss
    top = F.sort_values("rank_lgo").head(5)
    # the best formula with one free number, and the best with two, are written too (they are not among "the five")
    extra = [F[F.n_free == k].sort_values("rank_lgo").iloc[0] for k in (1, 2)]
    recs = []
    for f, row in top.iterrows():
        recs += detail(row, row.text, d, X, y, unit, units)
    seen = set(top.text)
    for row in extra:
        if row.text not in seen:
            recs += [dict(r, note="best formula with %d free number(s); rank %d by the leave-out loss" % (row.n_free, row.rank_lgo))
                     for r in detail(row, row.text, d, X, y, unit, units)]
            seen.add(row.text)
    pd.DataFrame(recs).to_csv(os.path.join(S.OUT, "top_%s.csv" % tag), index=False, float_format="%.6g")

    # nested: the formula is picked without the outer unit
    pick, nl = S.nested(lgo, inner)
    recs = []
    for g in range(U):
        row = F.loc[pick[g]]
        par, pred = S.fit_predict(row, X, y, unit, [u for u in range(U) if u != g])
        for name, m in subsets(d, unit, g).items():
            recs.append({"outer_unit_left_out": units[g], "read_on": name if name != "unit" else units[g],
                         "formula_picked_without_it": row.text, "rank_lgo_of_that_formula": int(row.rank_lgo),
                         **S.xstats(y[m] - pred[m], pred[m], y[m]), **{"par_" + k: v for k, v in par.items()}})
    pd.DataFrame(recs).to_csv(os.path.join(S.OUT, "nested_%s.csv" % tag), index=False, float_format="%.6g")

    # baselines
    recs = []
    c0 = F.index[F.fam == "C0"][0]
    n3c = 1.0 / np.sqrt(d.h3_max * d.kappa_exact)
    d["PN_c"] = np.minimum(d.rho_geo, 5.12 * n3c)
    d["PVN_c"] = np.minimum(d.rho_res, 5.12 * n3c)
    for label, col in (("form R of campaign 1 (stored P_R, no refit)", "P_R"),
                       ("form V of campaign 1 (stored P_V, no refit)", "P_V"),
                       ("rho_S2 (stored, no refit)", "rho_S2"), ("rho_geo (stored, no refit)", "rho_geo"),
                       ("rho_res (stored, no refit)", "rho_res"),
                       ("min(rho_geo, 5.12 N3c): the cap campaign 1 did not choose (PN of round 3), formed here, no refit", "PN_c"),
                       ("min(rho_res, 5.12 N3c): the same cap on the base radius of form V, formed here, no refit", "PVN_c")):
        pred = np.log10(d[col].to_numpy())
        recs.append({"formula": label, "fold_left_out": "none (no free number)", "read_on": "all orbits",
                     **S.xstats(y - pred, pred, y)})
        for g in range(U):
            for name, m in subsets(d, unit, g).items():
                recs.append({"formula": label, "fold_left_out": "none (no free number)",
                             "read_on": name if name != "unit" else units[g], **S.xstats(y[m] - pred[m], pred[m], y[m])})
    recs += detail(F.loc[c0], "one best radius per fold: P = A", d, X, y, unit, units)
    fi = {n: i for i, n in enumerate(S.FNAMES)}
    refit = {
        "form R with both prefactors refitted per fold: P = min(A rho_geo, B / E_perp)":
            F.index[(F.fam == "M2") & (F.op == 1) & (F.i == fi["E_perp"]) & (F.j == fi["rho_geo"]) & (F.s1 == -1) & (F.s2 == 1)],
        "form V with both prefactors refitted per fold: P = min(A rho_res, B / E_perp)":
            F.index[(F.fam == "M2") & (F.op == 1) & (F.i == fi["E_perp"]) & (F.j == fi["rho_res"]) & (F.s1 == -1) & (F.s2 == 1)],
    }
    for label, ix in refit.items():
        assert len(ix) == 1
        recs += detail(F.loc[ix[0]], label, d, X, y, unit, units)
    B = pd.DataFrame(recs)
    B.to_csv(os.path.join(S.OUT, "baselines_%s.csv" % tag), index=False, float_format="%.6g")

    def unit_mean_mse(col):
        pred = np.log10(d[col].to_numpy())
        return float(np.mean([np.mean((y[unit == g] - pred[unit == g]) ** 2) for g in range(U)]))

    C = S.CLASSES
    restricted = {}
    for label, names in (("all inputs of this run", S.FNAMES),
                         ("without the two inputs of the record (N3c, S3_nf_radius)",
                          [n for n in S.FNAMES if n not in S.RECORD_INPUTS]),
                         ("without N3c", [n for n in S.FNAMES if n != "N3c"]),
                         ("without rho_res and rho_geo", [n for n in S.FNAMES if n not in ("rho_res", "rho_geo")]),
                         ("without the six ingredients of the rule", [n for n in S.FNAMES if n not in C["rule"]]),
                         ("linear stability, masses, time and geometry only (no normal form, no cloud)",
                          C["linear"] + C["mass_time"] + C["geometry"]),
                         ("masses, time and geometry only", C["mass_time"] + C["geometry"])):
        sub = F[S.uses_only(F, names)]
        b = sub.sort_values("loss_lgo").iloc[0]
        restricted[label] = {"formulas": int(len(sub)), "best_formula_lgo": b.text, "loss_lgo": float(b.loss_lgo),
                             "loss_in_sample": float(b.loss_in_sample),
                             "mse_left_out": {u: float(b["mse_left_out_" + u]) for u in units}}
    summ = {
        "unit_weight_in_fits": S.UNIT_WEIGHT, "input_names": S.FNAMES, "best_by_inputs_allowed": restricted,
        "best_per_family": {fam: {"formula": g.sort_values("loss_lgo").text.iloc[0], "loss_lgo": float(g.loss_lgo.min()),
                                  "n": int(len(g))} for fam, g in F.groupby("fam")},
        "loss_lgo_refitted_rule": {k: float(F.loss_lgo[ix[0]]) for k, ix in refit.items()},
        "loss_PN_c_no_refit": unit_mean_mse("PN_c"), "loss_PVN_c_no_refit": unit_mean_mse("PVN_c"),
        "grouping": grouping, "units": units, "orbits": int(len(y)),
        "orbits_per_unit": {u: int((unit == g).sum()) for g, u in enumerate(units)},
        "inputs": len(S.FNAMES), "formulas_scored": int(len(F)),
        "formulas_per_family": {k: int(v) for k, v in F.fam.value_counts().items()},
        "fits_per_formula": {"training sets": 1 + U + U * (U - 1) // 2,
                             "grid points per min/max fit (M2, M2c)": S.NQ,
                             "grid points per min/max fit (M3, M3c)": S.NQ * len(S.AGRID)},
        "best_loss_lgo": float(F.loss_lgo.min()), "best_formula_lgo": top.text.iloc[0],
        "best_loss_in_sample": float(F.loss_in_sample.min()),
        "best_formula_in_sample": F.sort_values("rank_in_sample").text.iloc[0],
        "loss_lgo_of_best_in_sample_formula": float(F.sort_values("rank_in_sample").loss_lgo.iloc[0]),
        "loss_lgo_one_radius": float(F.loss_lgo[c0]), "loss_in_sample_one_radius": float(F.loss_in_sample[c0]),
        "loss_form_R_no_refit": unit_mean_mse("P_R"), "loss_form_V_no_refit": unit_mean_mse("P_V"),
        "loss_rho_S2_no_refit": unit_mean_mse("rho_S2"),
        "nested_loss": float(nl.mean()), "nested_loss_per_unit": {u: float(nl[g]) for g, u in enumerate(units)},
        "nested_picks": {u: F.text[pick[g]] for g, u in enumerate(units)},
        "formulas_with_loss_lgo_below_one_radius": int((F.loss_lgo < F.loss_lgo[c0]).sum()),
        "formulas_with_loss_lgo_below_form_R": int((F.loss_lgo < unit_mean_mse("P_R")).sum()),
        "batched_against_direct_fit_largest_difference_of_a_fold_mse": worst,
        "seconds": round(time.time() - t0, 1),
    }
    with open(os.path.join(S.OUT, "summary_%s.json" % tag), "w") as fh:
        json.dump(summ, fh, indent=1)
    print(json.dumps(summ, indent=1))


if __name__ == "__main__":
    main()
