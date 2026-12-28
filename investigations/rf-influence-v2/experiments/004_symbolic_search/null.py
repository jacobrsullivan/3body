"""Campaign 2, phase 0, experiment 004: what the same search finds in noise.

DEVELOPMENT work; nothing here is a test result.

The whole search of search.py (same formulas, same fits, same selection) is run again with the
measured log10 rho_50
  how = within : shuffled among the orbits of each family group (the level of every group is kept;
                 what an orbit's own inputs say about its radius inside its group is destroyed);
  how = global : shuffled among all orbits (the levels of the groups are destroyed too).

  env -u RFI_UNSEAL_LOCKBOX PYTHONDONTWRITEBYTECODE=1 <V1>/.env/bin/python -B null.py <grouping> <how> <runs> [orbit_inputs]

Writes results/004_symbolic_search/null_<tag>_<how>.csv (one row per shuffle; row "actual" first).
Two worker processes.
"""
import os
import sys
from multiprocessing import Pool

import numpy as np
import pandas as pd

import sslib as S

SEED = 20261228
_G = {}


def _init(grouping, opts):
    S.parse_args([grouping] + list(opts))
    d, X, y, unit, units = S.load(grouping)
    _G.update(d=d, X=X, y=y, unit=unit, units=units, F=S.formula_table())
    C = S.CLASSES
    _G["cheap"] = S.uses_only(_G["F"], C["linear"] + C["mass_time"] + C["geometry"])


def one(job):
    how, r = job
    d, X, y, unit, units, F = (_G[k] for k in ("d", "X", "y", "unit", "units", "F"))
    U = len(units)
    if how == "actual":
        ys = y
    else:
        ys = S.shuffled_y(d, y, np.random.default_rng([SEED, {"within": 1, "global": 2}[how], r]), how)
    ins, lgo, inner = S.score_all(F, X, ys, unit, U)
    L = lgo.mean(1)
    b = int(L.argmin())
    pick, nl = S.nested(lgo, inner)
    rec = {"run": how if how == "actual" else "%s_%03d" % (how, r), "best_loss_lgo": L[b], "best_formula_lgo": S.text(F.loc[b]),
           "in_sample_loss_of_that_formula": ins[b], "best_loss_in_sample": np.nanmin(ins),
           "loss_lgo_of_best_in_sample_formula": L[int(np.nanargmin(ins))],
           "nested_loss": nl.mean(), "loss_lgo_one_radius": L[int(np.where(F.fam == "C0")[0][0])],
           "best_loss_lgo_cheap_inputs": L[_G["cheap"]].min()}
    for col in ("P_R", "P_V"):
        p = np.log10(d[col].to_numpy())
        rec["loss_%s_no_refit" % col] = float(np.mean([np.mean((ys[unit == g] - p[unit == g]) ** 2) for g in range(U)]))
    # the best formula by the leave-out loss, read inside every left-out unit
    sp, wid = [], []
    dec = d.deciding_r4.to_numpy() == 1
    st = d.set.to_numpy()
    for g in range(U):
        _, pred = S.fit_predict(F.loc[b], X, ys, unit, [u for u in range(U) if u != g])
        m = unit == g
        sp.append(S.spearman(pred[m], ys[m]))
        wid.append(S.xstats(ys[m] - pred[m])["width_16_84"])
        for s in ("N2", "N3"):
            mm = m & (st == s) & dec
            if mm.any():
                q = S.xstats(ys[mm] - pred[mm], pred[mm], ys[mm])
                rec.update({"%s_median_x" % s: q["median_x"], "%s_width" % s: q["width_16_84"],
                            "%s_rms_x" % s: q["rms_x"], "%s_spearman" % s: q["spearman"]})
    rec["mean_spearman_inside_left_out_units"] = float(np.nanmean(sp))
    rec["mean_width_inside_left_out_units"] = float(np.mean(wid))
    # the nested picks, read on N2 and N3
    for g in range(U):
        _, pred = S.fit_predict(F.loc[pick[g]], X, ys, unit, [u for u in range(U) if u != g])
        for s in ("N2", "N3"):
            mm = (unit == g) & (st == s) & dec
            if mm.any():
                q = S.xstats(ys[mm] - pred[mm], pred[mm], ys[mm])
                rec.update({"nested_%s_median_x" % s: q["median_x"], "nested_%s_width" % s: q["width_16_84"],
                            "nested_%s_rms_x" % s: q["rms_x"], "nested_%s_spearman" % s: q["spearman"]})
    return rec


def main():
    grouping, how, runs = sys.argv[1], sys.argv[2], int(sys.argv[3])
    _, tag = S.parse_args([grouping] + sys.argv[4:])
    jobs = [("actual", 0)] + [(how, r) for r in range(runs)]
    with Pool(2, initializer=_init, initargs=(grouping, sys.argv[4:])) as p:
        rows = p.map(one, jobs, chunksize=1)
    out = pd.DataFrame(rows)
    out.to_csv(os.path.join(S.OUT, "null_%s_%s.csv" % (tag, how)), index=False, float_format="%.6g")
    a, n = out.iloc[0], out.iloc[1:]
    for c in ("best_loss_lgo", "nested_loss", "best_loss_in_sample", "mean_spearman_inside_left_out_units"):
        print("%-40s actual %.4f   shuffled: min %.4f  median %.4f  max %.4f" % (c, a[c], n[c].min(), n[c].median(), n[c].max()))


if __name__ == "__main__":
    main()
