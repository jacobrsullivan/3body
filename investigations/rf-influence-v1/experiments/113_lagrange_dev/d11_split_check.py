"""Experiment 113, step 11: how much does the tuned number of the excursion limit depend on the
half it was tuned on?

DEVELOPMENT PHASE, exploratory. For min(R, c_e / E_lin) with R = rho_geo, rho_S2, rho_cov x 0.637:
500 other splits of the 48 linearly stable draws of this experiment into a tuning half and a
scoring half (numpy.random.default_rng([20261231, 11])); on each, c_e is tuned on the tuning half
(median of x = 0) and the near-pair accuracy is read on the scoring half, for the repaired and
for the registered radius. Nothing is integrated; reads dev_orbit_table.csv and
dev_share_curves.csv.

Run from the campaign folder (about 10 seconds):
    .env/bin/python -B experiments/113_lagrange_dev/d11_split_check.py
Writes results/113_lagrange_dev/split_check.json.
"""
from __future__ import annotations

import math

import d_lib as D
from d_lib import np

import d_score as SC

N_SPLITS = 500


def main():
    import pandas as pd
    print(D.BANNER, flush=True)
    ot = pd.read_csv(D.OUT / "dev_orbit_table.csv")
    sc = pd.read_csv(D.OUT / "dev_share_curves.csv")
    st = ot[(ot.verdict == "stable") & (ot.set == "dev113")].reset_index(drop=True)
    S = SC.Set(st, sc[sc.horizon == 2000])
    rng = np.random.default_rng([D.SEED, 11])
    unit = (1.0 / st.E_lin).to_numpy()
    out = {"status": D.BANNER, "n_splits": N_SPLITS, "n_orbits": int(len(st))}
    for col in ("rho_geo", "rho_S2", "rho_cov_c"):
        base = st[col].to_numpy()
        cs, acc_new, acc_old, med_new = [], [], [], []
        for _ in range(N_SPLITS):
            perm = rng.permutation(len(st))
            tune = np.zeros(len(st), bool)
            tune[perm[:len(st) // 2]] = True
            lo, hi = 0.05, 50.0
            for _ in range(40):
                mid = math.sqrt(lo * hi)
                if S.stats(np.minimum(base, mid * unit), tune)["median"] > 0:
                    lo = mid
                else:
                    hi = mid
            c = math.sqrt(lo * hi)
            s_new, s_old = S.stats(np.minimum(base, c * unit), ~tune), S.stats(base, ~tune)
            cs.append(c)
            acc_new.append(s_new["near_acc"])
            acc_old.append(s_old["near_acc"])
            med_new.append(s_new["median"])
        d = np.array(acc_new) - np.array(acc_old)
        out[col] = {"c_e": {"median": float(np.median(cs)), "p2_5": float(np.percentile(cs, 2.5)), "p16": float(np.percentile(cs, 16)),
                            "p84": float(np.percentile(cs, 84)), "p97_5": float(np.percentile(cs, 97.5))},
                    "near_acc_scoring_half_repaired": {"median": float(np.median(acc_new)), "p2_5": float(np.percentile(acc_new, 2.5)),
                                                       "p97_5": float(np.percentile(acc_new, 97.5))},
                    "near_acc_scoring_half_registered": {"median": float(np.median(acc_old))},
                    "gain": {"median": float(np.median(d)), "p2_5": float(np.percentile(d, 2.5)), "p97_5": float(np.percentile(d, 97.5)),
                             "share_of_splits_with_a_gain": float((d > 0).mean())},
                    "median_x_scoring_half_repaired": {"median": float(np.median(med_new)), "p2_5": float(np.percentile(med_new, 2.5)),
                                                       "p97_5": float(np.percentile(med_new, 97.5))}}
        o = out[col]
        print("%-10s c_e median %.2f (95 %% of splits %.2f to %.2f); near pairs right on the scoring half %.3f (%.3f to %.3f) against %.3f; "
              "gain %+.3f (%+.3f to %+.3f), positive in %.0f %% of splits" % (
                  col, o["c_e"]["median"], o["c_e"]["p2_5"], o["c_e"]["p97_5"], o["near_acc_scoring_half_repaired"]["median"],
                  o["near_acc_scoring_half_repaired"]["p2_5"], o["near_acc_scoring_half_repaired"]["p97_5"],
                  o["near_acc_scoring_half_registered"]["median"], o["gain"]["median"], o["gain"]["p2_5"], o["gain"]["p97_5"],
                  100 * o["gain"]["share_of_splits_with_a_gain"]))
    D.write_json(D.OUT / "split_check.json", out)


if __name__ == "__main__":
    main()
