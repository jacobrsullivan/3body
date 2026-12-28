"""Round 4 design, scout "rule", step 3d: does the level shift of the draws change what a neighbour is?

DESIGN PHASE of round 4; development orbits only (round-3 sets H, U, D, L are development data
now); no neighbour is integrated.

The sampler of the campaign draws a displacement rho x (unit direction in the reduced normal
space) and then moves the neighbour onto the energy and angular-momentum level of the orbit; the
size of that correction divided by rho is the level shift. The predictions use the displacement
BEFORE the correction. Here, for the 32 draws of the rung nearest the measured rho_50 of an orbit
(the same seeds as the neighbour runs of round 3), the lowest-order mode squares s_j are computed
for the displacement before and after the correction, and with them the level of the
recommended primary (lines that are not sign-definite, one fraction). If the correction lowered
the level of the draws by a factor q, the cloud would behave like a cloud at the distance
rho x sqrt(q), and the measured radius would exceed the predicted one by 1 / sqrt(q).

Orbit ids are used in memory (the sampler is seeded with them) and are not written.
Writes results/130_round4_design/rule/levelshift.json and levelshift_tables.md.

Run:  ../../../.env/bin/python -B r4_levelshift.py
"""
import json
import math

import numpy as np
import pandas as pd

import r4_data as D
import rule4 as R

BASE_SEED = 20261224
SETS = {"U": [3, 4, 5.5, 7, 9], "H": [1, 1.5, 2.5, 4, 5.5, 9], "D": None, "L": None}
PER_SET = 32          # orbits per set (spread over the in-scope orbits in table order)


def main():
    from rfi import dynamics as dyn
    from rfi import neighbourhood as nb
    rows = []
    for s, edges in SETS.items():
        t = pd.read_csv(D.RUN / s / "orbit_table.csv")
        t = t[t["in_scope"] == 1].reset_index(drop=True)
        c = pd.read_csv(D.RUN / s / "share_curves.csv")
        c = c[c["which"] == "final"]
        prep = {p["id"]: p for p in D.read_jsonl(D.RUN / s / "prep.jsonl") if p.get("status") == "ok"}
        pick = np.unique(np.linspace(0, len(t) - 1, PER_SET).round().astype(int))
        for i in pick:
            r = t.iloc[int(i)]
            if int(r["rho50_code_v2_final"]) != 0:
                continue
            p = prep[r["orbit_id"]]
            orb, tw = p["orb"], p["twist"]
            masses = np.asarray(orb["masses"], float)
            x0 = np.asarray(orb["state0"], float)
            T, theta = float(orb["period"]), float(orb["relative_rotation"])
            J = R.omega_matrix(masses)
            _, PhiT = dyn.flow_and_jacobian(x0, masses, T, 2)
            V, _, _ = R.record_modes(dyn.rotation_matrix(-theta, 2) @ PhiT, tw["omega"], J)
            g = c[c["orbit_id"] == r["orbit_id"]].sort_values("rho")
            j = int(np.argmin(np.abs(np.log(g["rho"].to_numpy(float) / float(r["rho50_v2_final"])))))
            rho, rho_index = float(g["rho"].iloc[j]), int(g["rho_index"].iloc[j])
            lines = [l for l in R.primitive_lines(tw["omega"], int(r["K"]), (int(r["m_1"]), int(r["m_2"])))
                     if R.line_class(l[0], l[1], tw["sigma"]) != "definite"]
            fr = {1: R.F_ONE, 2: R.F_ONE, 3: R.F_ONE, 4: R.F_ONE}
            s_lin, s_act, shifts = [], [], []
            for k in range(32):
                x, info = nb.sample_neighbour(orb, rho, rho_index, k, BASE_SEED, "uniform")
                rng = nb._rng(BASE_SEED, orb["id"], rho_index, k)
                phase = float(rng.random())
                xi = rng.standard_normal(16)[:4]
                xi /= np.linalg.norm(xi)
                assert abs(phase - info["phase"]) < 1e-15
                xb, Phi = dyn.flow_and_jacobian(x0, masses, phase * T, 2) if phase > 0 else (x0, np.eye(12))
                B = nb.normal_basis(xb, masses, 2, orb["ell"], orb["u"])
                d_lin = rho * (B @ xi)
                d_act = x - xb
                q = (J @ (Phi @ V.T)).T                                  # (2, 12): J Phi v_j
                zl, za = q @ d_lin / rho, q @ d_act / rho
                s_lin.append(np.abs(zl) ** 2)
                s_act.append(np.abs(za) ** 2)
                shifts.append(info["level_shift"])
            s_lin, s_act = np.array(s_lin), np.array(s_act)
            ll, _ = R.line_levels(s_lin, tw["omega"], tw["sigma"], tw["tau"], tw["action_unit"], lines, fr)
            la, _ = R.line_levels(s_act, tw["omega"], tw["sigma"], tw["tau"], tw["action_unit"], lines, fr)
            ok = (ll > 0) & (la > 0)
            rows.append({"set": s, "X": float(r["X"]) if "X" in r and np.isfinite(r.get("X", np.nan)) else math.nan,
                         "rung": rho, "rho50": float(r["rho50_v2_final"]), "level_shift_median": float(np.median(shifts)),
                         "median_log10_level_after_over_before": float(np.median(np.log10(la[ok] / ll[ok]))) if ok.any() else math.nan,
                         "log10_median_level_after_over_before": float(np.log10(np.median(la) / np.median(ll))) if np.median(ll) > 0 and np.median(la) > 0 else math.nan,
                         "median_log10_s1_ratio": float(np.median(np.log10(s_act[:, 0] / s_lin[:, 0]))),
                         "median_log10_s2_ratio": float(np.median(np.log10(s_act[:, 1] / s_lin[:, 1]))),
                         "draws_with_both_levels_positive": int(ok.sum())})
    df = pd.DataFrame(rows)
    out, md = {}, ["# Level shift of the draws and the level of a neighbour: tables\n",
                   "Built by `experiments/130_round4_design/rule/r4_levelshift.py`. Development data. For the 32 draws of the rung nearest the measured rho_50 of an orbit: "
                   "the level of the recommended primary computed from the displacement after the sampler's correction, over the level computed from the displacement before it. "
                   "A ratio q of the cloud medians would move the measured radius by the factor q^(-1/2): the last column gives -0.5 x log10 q, in decades.\n",
                   "| Set | band of X | orbits | median level shift at that rung | median over orbits of log10(median level after / median level before) | implied shift of the measured radius, decades | range over orbits |\n|---|---|---|---|---|---|---|"]
    for s, edges in SETS.items():
        g = df[df["set"] == s]
        groups = [("all", g)] if edges is None else [(f"{lo:g} to {hi:g}", g[(g["X"] >= lo) & (g["X"] <= hi if hi == edges[-1] else g["X"] < hi)]) for lo, hi in zip(edges[:-1], edges[1:])]
        for label, q in groups:
            if not len(q):
                continue
            v = q["log10_median_level_after_over_before"].dropna()
            rec = {"orbits": int(len(q)), "level_shift_median": float(q["level_shift_median"].median()), "log10_q_median": float(v.median()),
                   "implied_shift_decades": float(-0.5 * v.median()), "implied_shift_min": float((-0.5 * v).min()), "implied_shift_max": float((-0.5 * v).max())}
            out[f"{s} {label}"] = rec
            md.append(f"| {s} | {label} | {rec['orbits']} | {rec['level_shift_median']:.3f} | {rec['log10_q_median']:+.3f} | {rec['implied_shift_decades']:+.3f} | {rec['implied_shift_min']:+.3f} to {rec['implied_shift_max']:+.3f} |")
    (D.OUT / "levelshift.json").write_text(json.dumps(out, indent=1) + "\n")
    (D.OUT / "levelshift_tables.md").write_text("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
