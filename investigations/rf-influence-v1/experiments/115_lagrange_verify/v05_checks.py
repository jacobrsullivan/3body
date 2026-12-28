"""Experiment 115, step 5: three direct checks.

DEVELOPMENT PHASE, exploratory. Lagrange development and pilot orbits only (no catalogue orbit,
no neighbour run).

(a) The rounding-level tangent in experiment 113's E_lin, shown with experiment 113's own code
    (experiments/113_lagrange_dev/d_linear.py, imported read-only): at the starting phase of an
    elliptic Lagrange orbit (pericentre) the tangent of the reference shape curve vanishes, and
    the projection "orthogonal to the tangent" removes a direction made of rounding error.
(b) The resolution floor of the stored excursion (experiment 100, section 5.7) on this family:
    distance of the true shape curve from its 4,096-point polyline, at the mid-points between
    polyline points.
(c) Convergence of this experiment's E_perp with the evaluation grid.
(d) The same pilot orbit recorded from five starting phases: E_perp, the rule of experiment 113,
    rho_geo and kappa_exact.

Run from the campaign folder (about 2 minutes, one process):
    .env/bin/python -B experiments/115_lagrange_verify/v05_checks.py
Writes results/115_lagrange_verify/checks.json.
"""
from __future__ import annotations

import sys

import v_lib as V
from v_lib import np

sys.path.insert(0, str(V.ROOT / "experiments" / "113_lagrange_dev"))


def main():
    import pandas as pd
    from rfi import dynamics as dyn
    from rfi import neighbourhood as nb
    print(V.BANNER, flush=True)
    prep = {p["id"]: p for p in V.read_jsonl(V.R113 / "dev_prep.jsonl")}
    prep.update({p["id"]: p for p in V.read_jsonl(V.R111 / "pilot_prep.jsonl")})
    fr = pd.read_csv(V.OUT / "frames.csv")
    fr = fr[fr["set"] == "lagrange"].set_index("id")
    t113 = pd.read_csv(V.R113 / "dev_orbit_table.csv").set_index("id")
    for oid in fr.index:
        g = prep[oid]["given"]
        V.assert_lagrange_allowed(oid, (g["beta"], g["q_m3_over_m2"], g["eccentricity"]))
    out = {"status": V.BANNER}

    # ---------------- (a) ----------------
    import d_linear as DL                                   # experiment 113, read-only
    ratio = (fr.E_perp / t113.loc[fr.index, "E_lin"]).sort_values()
    pick = [ratio.index[0], ratio.index[len(ratio) // 4], ratio.index[-1], "lag111-P0"]
    one = np.ones(3) / np.sqrt(3.0)
    rows = []
    for oid in pick:
        p = prep[oid]
        f = DL.frame(p["orb"], p["twist"]["omega"])
        us = f["u_shape"]                                   # (256, 2, 3): Q S Phi v_j on every 8th phase
        along = np.abs(us @ one)                            # component along (1, 1, 1): 0 if the tangent was removed
        size = np.linalg.norm(us, axis=2)
        sph = DL.sphere_points()
        hs_all = np.abs(np.einsum("nk,gjk->gnj", sph, us))  # (256, 512, 2)
        a, wt = DL.cloud(f)
        e_all = DL.half_weight_level(DL.amplitude(DL.upper_hull(hs_all.reshape(-1, 2)), a), wt)
        e_wo0 = DL.half_weight_level(DL.amplitude(DL.upper_hull(hs_all[1:].reshape(-1, 2)), a), wt)
        # the tangent at phase 0 as experiment 113 computes it
        x0 = f["X"][0]
        S = DL.shape_jac(x0, p["orb"]["ell"])
        q_, v_ = x0[:6].reshape(3, 2), x0[6:].reshape(3, 2)
        cc = S @ np.concatenate([v_.ravel(), nb.accelerations(q_, np.asarray(p["orb"]["masses"])).ravel()])
        x1 = f["X"][8]
        S1 = DL.shape_jac(x1, p["orb"]["ell"])
        c1 = S1 @ np.concatenate([x1[6:], nb.accelerations(x1[:6].reshape(3, 2), np.asarray(p["orb"]["masses"])).ravel()])
        rows.append({"id": oid, "E_lin_stored_113": float(t113.loc[oid, "E_lin"]), "E_lin_from_d_linear_frame_here": e_all,
                     "E_lin_without_the_starting_phase": e_wo0, "ratio": e_wo0 / e_all,
                     "tangent_at_phase_0": cc.tolist(), "tangent_norm_at_phase_0": float(np.linalg.norm(cc)),
                     "tangent_norm_at_the_next_evaluated_phase": float(np.linalg.norm(c1)),
                     "share_of_u_along_111_at_phase_0_mode_1_2": (along[0] / size[0]).tolist(),
                     "largest_share_of_u_along_111_at_the_other_phases": float((along[1:] / size[1:]).max()),
                     "E_perp_here": float(fr.loc[oid, "E_perp"]), "E_perp_all_here": float(fr.loc[oid, "E_perp_all"])})
        print(rows[-1], flush=True)
    out["a_rounding_level_tangent_in_113"] = rows

    # ---------------- (b) ----------------
    sag = []
    for oid in fr.index:
        orb = prep[oid]["orb"]
        curve = nb.reference_shape_curve(orb)               # frozen function: 4,096 points
        n = len(curve)
        T = float(orb["period"])
        grid = T * (np.arange(2 * n) / (2 * n))
        st = dyn.propagate(np.asarray(orb["state0"], float), np.asarray(orb["masses"], float), T, 2, grid=grid)
        shape = nb.pair_distances(st[:, :6].reshape(-1, 3, 2)) / orb["ell"]
        d = nb.shape_excursion(shape[1::2], curve)          # mid-points between polyline points
        sag.append({"id": oid, "largest_sag": float(d.max()), "median_sag": float(np.median(d)),
                    "polyline_points_reproduced": float(np.abs(shape[0::2] - curve).max())})
    sg = pd.DataFrame(sag)
    rt = pd.read_parquet(V.OUT / "neighbour_ratios.parquet")
    reg = rt[rt.label != "lost"]
    out["b_resolution_floor"] = {
        "orbits": int(len(sg)), "largest_sag_over_all_orbits_units_of_ell": float(sg.largest_sag.max()),
        "median_over_orbits_of_the_largest_sag": float(sg.largest_sag.median()),
        "smallest_stored_excursion_of_a_regular_neighbour": float(reg.exc.min()),
        "smallest_stored_linear_excursion": float((rt.lin_over_rho * rt.rho).min()),
        "ratio_smallest_stored_excursion_to_largest_sag": float(reg.exc.min() / max(sg.largest_sag.max(), 1e-300)),
        "note": "the reference shape curve of an elliptic Lagrange orbit is a straight segment in (r12, r13, r23) / ell "
                "(the triangle stays equilateral), traversed out and back; a polyline of a straight segment has no sag"}
    print(out["b_resolution_floor"], flush=True)
    # far-away neighbours that the label calls regular and near
    ell = {oid: prep[oid]["orb"]["ell"] for oid in fr.index}
    reg = reg.assign(exc_side=reg.exc * reg.id.map(ell))
    far = reg[(reg.label == "regular_near") & (reg.exc_side > 0.5)]
    per_rung = rt.assign(far=(rt.label == "regular_near") & (rt.exc * rt.id.map(ell) > 0.5)).groupby(["id", "rho"]).far.mean()
    out["b_far_neighbours_called_regular_and_near"] = {
        "definition": "label 'regular and near' with a stored excursion above half the triangle side (semi-major axis 1)",
        "neighbours": int(len(far)), "of_regular_and_near": int((reg.label == "regular_near").sum()),
        "smallest_rho_over_rho50_among_them": float((10 ** far.log_rho_over_rho50).min()) if len(far) else None,
        "largest_share_on_one_rung_of_one_orbit": float(per_rung.max()),
        "within_half_a_decade_of_rho50": int((np.abs(far.log_rho_over_rho50) <= 0.5).sum())}
    print(out["b_far_neighbours_called_regular_and_near"], flush=True)

    # ---------------- (c) ----------------
    conv = []
    for oid in pick + [fr.index[10], fr.index[30]]:
        p = prep[oid]
        vals = {}
        for step, na in ((8, 90), (4, 180), (1, 180), (1, 720)):
            f = V.linear_frame(p["orb"], p["twist"]["omega"], eval_step=step, n_angle=na)
            vals["step_%d_angles_%d" % (step, na)] = {k: V.E_lin(f["c"], f["w"], f["pts_" + k]) for k in ("perp", "turn", "full")}
        conv.append({"id": oid, **vals,
                     "E_perp_default_over_finest": vals["step_1_angles_180"]["perp"] / vals["step_1_angles_720"]["perp"],
                     "E_perp_every_4th_phase_over_finest": vals["step_4_angles_180"]["perp"] / vals["step_1_angles_720"]["perp"],
                     "E_perp_coarse_over_finest": vals["step_8_angles_90"]["perp"] / vals["step_1_angles_720"]["perp"]})
        print(oid, conv[-1]["E_perp_default_over_finest"], conv[-1]["E_perp_coarse_over_finest"], flush=True)
    out["c_grid_convergence"] = conv

    # ---------------- (d) the same orbit recorded from another starting phase ----------------
    import candidates as C
    xi = np.random.default_rng([V.SEED, 9]).standard_normal((1024, 4))
    xi /= np.linalg.norm(xi, axis=1)[:, None]
    start = []
    for oid in ("lag111-P0", "lag111-P3", "lag111-P5"):
        p = prep[oid]
        orb, tw = p["orb"], p["twist"]
        for frac in (0.0, 0.137, 0.25, 0.5, 0.731):
            x = np.asarray(orb["state0"], float) if frac == 0.0 else dyn.propagate(np.asarray(orb["state0"], float), np.asarray(orb["masses"], float),
                                                                                    frac * orb["period"], 2)
            f = V.linear_frame(dict(orb, state0=[float(v) for v in x]), tw["omega"])
            a_ = np.abs(np.einsum("gjk,dk->gdj", f["c"][::4], xi)).reshape(-1, 2)
            wt = np.repeat(f["w"][::4], len(xi))
            A_ = np.full(len(a_), -np.inf)
            for i in range(0, len(f["pts_perp"]), 64):
                np.maximum(A_, 2.0 * (a_ @ f["pts_perp"][i:i + 64].T).max(axis=1), out=A_)
            start.append({"id": oid, "start_as_a_share_of_the_period": frac, "turning_phases_on_the_grid": f["n_degenerate_phases"],
                          "E_perp": V.E_lin(f["c"], f["w"], f["pts_perp"]), "E_rule_of_113": V.E_lin(f["c"], f["w"], f["pts_perp_all"]),
                          "E_perp_with_1024_directions_on_every_4th_phase": V.level_at_half_weight(A_, wt / wt.sum()),
                          "rho_geo": C.rho_geo(tw["omega"], [int(v) for v in tw["sigma"]], np.asarray(tw["tau"], float), float(tw["action_unit"]), f["c"], f["w"]),
                          "kappa_exact": f["kappa_exact"]})
            print(start[-1], flush=True)
    sd = pd.DataFrame(start)
    out["d_starting_phase"] = {"rows": start, "summary": {
        oid: {"E_perp: smallest, largest": [float(g.E_perp.min()), float(g.E_perp.max())],
              "rule of 113: smallest, largest": [float(g.E_rule_of_113.min()), float(g.E_rule_of_113.max())],
              "E_perp with 1,024 directions: smallest, largest": [float(g.E_perp_with_1024_directions_on_every_4th_phase.min()),
                                                                  float(g.E_perp_with_1024_directions_on_every_4th_phase.max())],
              "rho_geo: smallest, largest": [float(g.rho_geo.min()), float(g.rho_geo.max())],
              "kappa_exact: largest relative spread": float(g.kappa_exact.max() / g.kappa_exact.min() - 1)} for oid, g in sd.groupby("id")}}
    V.write_json(V.OUT / "checks.json", out)


if __name__ == "__main__":
    main()
