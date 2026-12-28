"""Round 4, rule library: worked numbers for two development orbits (section 7 of the rule text).

DEVELOPMENT ORBITS ONLY: two generated orbits of earlier development sets (an elliptic Lagrange
orbit of set devL and a retrograde hierarchical orbit of set devH). No neighbour is integrated.

For each orbit the script prints the inputs of the prediction and every intermediate value that
RULE_TEXT_ROUND4.md names, so that a second code can check itself step by step. Where the text
gives a formula, the value is formed here from that formula in plain linear algebra (for instance
the projector as 1 - A^T (A A^T)^-1 A with the rows as the text writes them) and compared with the
value of the library; the script stops if they differ by more than a relative 1e-9.

Run:  ../../.env/bin/python -B r4_worked.py
Writes results/132_round4_rule/worked_examples.json (every number with 17 significant digits) and
worked_examples.md (the tables that section 7 of the rule text reproduces).
"""
from __future__ import annotations

import json
import math

import numpy as np

import r4_dev as D
import r4_rule as R

EXAMPLES = (("devL", 47), ("devH", 8))            # (set, row among its in-scope orbits)
RAYS = ((0, 0), (1000, 5))                         # (phase g, direction k) of the two example rays
PHASES = (1, 2, 1000, 2047)


def close(a, b, what, tol=1e-9):
    a, b = np.asarray(a), np.asarray(b)
    err = float(np.max(np.abs(a - b)) / max(float(np.max(np.abs(b))), 1e-300))
    if not err < tol:
        raise SystemExit("MISMATCH between the formula of the text and the library: %s (%.2e)" % (what, err))
    return err


def f17(x):
    return "%.17g" % float(x)


def f10(x):
    return "%.10g" % float(x)


def cvec(v):
    return ["%.12g%+.12gi" % (z.real, z.imag) for z in v]


def python_uniform(seed, g, k, a):
    mask = (1 << 64) - 1
    c = ((seed << 40) + (g << 24) + (k << 4) + a + 1) & mask
    z = (c * 0x9E3779B97F4A7C15) & mask
    z = ((z ^ (z >> 30)) * 0xBF58476D1CE4E5B9) & mask
    z = ((z ^ (z >> 27)) * 0x94D049BB133111EB) & mask
    z ^= z >> 31
    return c, z, ((z >> 11) + 0.5) / 9007199254740992.0


def text_rows(x, masses):
    """The eight rows c_1 .. c_8 of step R4-5, as the text writes them (not scaled)."""
    m = np.asarray(masses, dtype=float)
    q, v = x[:6].reshape(3, 2), x[6:].reshape(3, 2)
    a = np.zeros((3, 2))
    for i, j in R.PAIRS:
        d = q[j] - q[i]
        r3 = float(d @ d) ** 1.5
        a[i] += m[j] * d / r3
        a[j] -= m[i] * d / r3
    c = np.zeros((8, 12))
    for b in range(3):
        c[0, 2 * b] = m[b]
        c[1, 2 * b + 1] = m[b]
        c[2, 6 + 2 * b] = m[b]
        c[3, 6 + 2 * b + 1] = m[b]
        c[4, 2 * b:2 * b + 2] = -m[b] * a[b]
        c[4, 6 + 2 * b:6 + 2 * b + 2] = m[b] * v[b]
        c[5, 2 * b:2 * b + 2] = (m[b] * v[b, 1], -m[b] * v[b, 0])
        c[5, 6 + 2 * b:6 + 2 * b + 2] = (-m[b] * q[b, 1], m[b] * q[b, 0])
        c[6, 2 * b:2 * b + 2] = v[b]
        c[6, 6 + 2 * b:6 + 2 * b + 2] = a[b]
        c[7, 2 * b:2 * b + 2] = (-q[b, 1], q[b, 0])
        c[7, 6 + 2 * b:6 + 2 * b + 2] = (-v[b, 1], v[b, 0])
    return c, a


def text_projector(x, masses, Wd):
    c, _a = text_rows(x, masses)
    A = np.vstack([c[:6] / Wd[None, :], c[6:] * Wd[None, :]])
    return np.eye(12) - A.T @ np.linalg.solve(A @ A.T, A), A


def one(rec):
    from rfi import dynamics as dyn
    orb, tw, K, m = rec["orb"], rec["twist"], rec["K"], rec["m"]
    masses = np.asarray(orb["masses"], dtype=float)
    x0 = np.asarray(orb["state0"], dtype=float)
    T, theta, ell, u = float(orb["period"]), float(orb["relative_rotation"]), float(orb["ell"]), float(orb["u"])
    omega, sigma = [float(x) for x in tw["omega"]], [int(x) for x in tw["sigma"]]
    tau, U = np.asarray(tw["tau"], dtype=float), float(tw["action_unit"])
    ex = {"name": rec["key"], "family": rec["family"],
          "inputs": {"masses": masses.tolist(), "state0": x0.tolist(), "period": T, "relative_rotation": theta, "ell": ell, "u": u,
                     "omega": omega, "sigma": sigma, "tau": tau.tolist(), "action_unit": U, "K": int(K), "m": [int(m[0]), int(m[1])]}}
    out = R.predict(orb, tw, K, m)
    pd_ = R.phase_data(orb, omega)
    Mtot = masses.sum()
    Wd = np.concatenate([np.repeat(np.sqrt(masses / Mtot), 2) / ell, np.repeat(np.sqrt(masses / Mtot), 2) / u])
    close(Wd, R.metric_sqrt(masses, ell, u), "W")
    J = R.omega_matrix(masses)

    # ---- R4-2: phases
    N = R.N_FINE
    fine = dyn.propagate(x0, masses, T, 2, grid=T * np.arange(N + 1) / N)
    gi = R.stretch_weight(fine[:, :6].reshape(-1, 3, 2))
    sig_run = np.zeros(N + 1)
    for i in range(1, N + 1):
        sig_run[i] = sig_run[i - 1] + (1.0 / gi[i] + 1.0 / gi[i - 1]) / 2.0
    s_i = sig_run / N
    close(s_i[-1], pd_["s_total"], "s_N")
    ph = {"g_0": gi[0], "g_1": gi[1], "g_N": gi[N], "sigma_1": sig_run[1], "s_1": s_i[1], "s_N": s_i[N], "phases": {}}
    for g in PHASES:
        target = g * s_i[N] / R.G
        j = int(np.searchsorted(s_i, target, side="right")) - 1
        f = j / N + (target - s_i[j]) * ((j + 1) / N - j / N) / (s_i[j + 1] - s_i[j])
        close(f, pd_["f"][g], "f_g of phase %d" % g, 1e-12)
        ph["phases"][str(g)] = {"stretched_time": target, "step_i_with_s_i_at_most_it": j, "f_g": pd_["f"][g], "t_g": pd_["f"][g] * T, "w_g": pd_["w"][g]}
    gX = R.stretch_weight(pd_["X"][:, :6].reshape(-1, 3, 2))
    ph["sum_of_g_over_the_phases"] = float(gX.sum())
    ex["R4-2"] = ph

    # ---- R4-3, R4-4: states, flow, mode vectors
    g_ex = RAYS[1][0]
    Xg, Phig = dyn.flow_and_jacobian(x0, masses, pd_["f"][g_ex] * T, 2)
    close(Xg, pd_["X"][g_ex], "X at the example phase")
    XT, PhiT = dyn.flow_and_jacobian(x0, masses, T, 2)
    Mret = dyn.rotation_matrix(-theta, 2) @ PhiT
    ev = np.linalg.eigvals(Mret)
    V = pd_["V"].copy()
    chosen = []
    for j in range(2):
        target = np.exp(2j * np.pi * omega[j])
        chosen.append(ev[int(np.argmin(np.abs(ev - target)))])
        i_big = int(np.argmax(np.abs(V[j])))
        V[j] = V[j] * np.exp(-1j * np.angle(V[j][i_big]))          # for printing only: largest component real and positive
        close(Mret @ V[j], chosen[j] * V[j], "eigenvector %d" % (j + 1), 1e-7)
        close(abs(V[j].real @ J @ V[j].imag), 0.5, "normalisation of v_%d" % (j + 1))
    close(np.einsum("ab,jb->ja", Phig, pd_["V"]), pd_["PV"][g_ex], "Phi_g v_j")
    ex["R4-3"] = {"phase": g_ex, "t_g": pd_["f"][g_ex] * T, "X_g": Xg.tolist(), "first_row_of_Phi_g": Phig[0].tolist(),
                  "trace_of_Phi_g": float(np.trace(Phig)), "closure_max_abs(R(-theta) x(T) - x(0))": float(np.abs(dyn.rotation_matrix(-theta, 2) @ XT - x0).max()),
                  "trace_of_M_T": float(np.trace(Mret))}
    ex["R4-4"] = {"targets_exp(2 pi i omega_j)": cvec([np.exp(2j * np.pi * w) for w in omega]), "eigenvalues_chosen": cvec(chosen),
                  "largest_distance_eig_miss": pd_["eig_miss"], "sign_of_Omega(Re v_j, Im v_j)": [int(x) for x in pd_["sigma"]],
                  "v_1_with_its_largest_component_made_real_and_positive": cvec(V[0]),
                  "v_2_with_its_largest_component_made_real_and_positive": cvec(V[1]),
                  "moduli_of_the_12_eigenvalues_of_M_T_sorted": sorted(float(abs(z)) for z in ev)}

    # ---- R4-5, R4-6: projector and rays
    Q, ratio = R.complement(pd_)
    s_all, wt = R.rays(pd_, Q, R.N_DIR, R.SEED)
    rays_ex = []
    for (g, k) in RAYS:
        Pi, A = text_projector(pd_["X"][g], masses, Wd)
        close(Pi, np.eye(12) - Q[g] @ Q[g].T, "projector at phase %d" % g, 1e-9)
        cs, zs, us = zip(*[python_uniform(R.SEED, g, k, a) for a in range(12)])
        us = np.array(us)
        n = np.empty(12)
        n[0::2] = np.sqrt(-2.0 * np.log(us[0::2])) * np.cos(2.0 * math.pi * us[1::2])
        n[1::2] = np.sqrt(-2.0 * np.log(us[0::2])) * np.sin(2.0 * math.pi * us[1::2])
        close(n, R.normals(np.array([g]), k + 1, R.SEED)[0, k], "normal numbers", 1e-13)
        y = Pi @ n
        d = (y / np.linalg.norm(y)) / Wd
        Phi_g = dyn.flow_and_jacobian(x0, masses, pd_["f"][g] * T, 2)[1] if g else np.eye(12)
        amp = [d @ J @ Phi_g @ pd_["V"][j] for j in range(2)]
        s = [abs(z) ** 2 for z in amp]
        close(s, s_all[g * R.N_DIR + k], "mode squares of ray (%d, %d)" % (g, k), 1e-8)
        close(np.linalg.norm(Wd * d), 1.0, "scale-free size of d")
        if not float(np.abs(A @ (Wd * d)).max()) < 1e-9 * float(np.abs(A).max()):
            raise SystemExit("the direction of a ray does not lie in the reduced normal space")
        rays_ex.append({"g": g, "k": k, "counters_c": [int(c) for c in cs], "z_after_the_three_steps": [int(z) for z in zs], "u": us.tolist(), "n": n.tolist(),
                        "diagonal_of_Pi": np.diag(Pi).tolist(), "first_row_of_Pi": Pi[0].tolist(), "trace_of_Pi": float(np.trace(Pi)),
                        "y": y.tolist(), "length_of_y": float(np.linalg.norm(y)), "d": d.tolist(),
                        "largest_abs(A W d)": float(np.abs(A @ (Wd * d)).max()), "s_1": s[0], "s_2": s[1], "ray_weight_w_g_over_D": pd_["w"][g] / R.N_DIR})
    ex["R4-1"] = {"M": float(Mtot), "diagonal_of_W": Wd.tolist()}
    ex["R4-5"] = {"smallest_ratio_of_singular_values_of_A_over_the_phases": ratio}
    ex["R4-6"] = {"rays": rays_ex, "weighted_mean_of_s_1_over_the_cloud": float((wt * s_all[:, 0]).sum()),
                  "weighted_mean_of_s_2_over_the_cloud": float((wt * s_all[:, 1]).sum()), "number_of_rays": int(len(wt))}

    # ---- R4-7, R4-8: lines, levels, radii
    lines = R.primitive_lines(omega, K, m)
    tab = []
    for (k1, k2, n_, d_, order) in lines:
        gv = (tau.T @ np.array([k1, k2], dtype=float)) * U / d_
        tab.append({"k1": k1, "k2": k2, "n": n_, "d": d_, "order": order, "class": R.line_class(k1, k2, sigma), "g_1": float(gv[0]), "g_2": float(gv[1])})
    kept = [l for l in lines if R.line_class(l[0], l[1], sigma) != "definite"]
    levR, whichR = R.line_levels(s_all, sigma, tau, U, lines, R.F_R)
    levV, whichV = R.line_levels(s_all, sigma, tau, U, kept, R.F_V)
    for r in rays_ex:
        i = r["g"] * R.N_DIR + r["k"]
        a = [2.0 * math.pi * sigma[j] * r["s_%d" % (j + 1)] / U for j in range(2)]
        lr = max((t["g_1"] * a[0] + t["g_2"] * a[1]) / R.F_R[t["order"]] for t in tab)
        lv = max((t["g_1"] * a[0] + t["g_2"] * a[1]) / 0.25 for t in tab if t["class"] != "definite")
        close(lr, levR[i], "level of form R", 1e-8)
        close(lv, levV[i], "level of form V", 1e-8)
        r.update({"a_1": a[0], "a_2": a[1], "level_form_R": float(levR[i]), "line_of_the_level_form_R": "%d,%d,%d" % lines[whichR[i]][:3],
                  "level_form_V": float(levV[i]), "line_of_the_level_form_V": "%d,%d,%d" % kept[whichV[i]][:3]})
    lamR = R.weighted_levels(levR, wt, (0.5, 0.45, 0.55))
    lamV = R.weighted_levels(levV, wt, (0.5, 0.45, 0.55))
    ex["R4-7"] = {"lines": tab, "number_of_lines": len(lines), "sign_definite_lines_left_out_by_form_V": len(lines) - len(kept)}
    ex["R4-8"] = {"lambda_R_at_shares_0.5_0.45_0.55": lamR, "lambda_V_at_shares_0.5_0.45_0.55": lamV,
                  "rho_geo": out["rho_geo"], "rho_res": out["rho_res"],
                  "weight_of_rays_with_a_positive_level_form_R": out["weight_reaching_a_line_R"],
                  "weight_of_rays_with_a_positive_level_form_V": out["weight_reaching_a_line_V"]}
    close(1.0 / math.sqrt(lamR[0]), out["rho_geo"], "rho_geo")
    close(1.0 / math.sqrt(lamV[0]), out["rho_res"], "rho_res")

    # ---- R4-9: shape points and E_perp
    hull, n_turn, n_points = R.shape_hull(pd_)
    x = pd_["X"][g_ex]
    c, acc = text_rows(x, masses)
    q = x[:6].reshape(3, 2)
    S = np.zeros((3, 12))
    for row, (i, j) in enumerate(R.PAIRS):
        dd = q[j] - q[i]
        dd = dd / np.linalg.norm(dd)
        S[row, 2 * j:2 * j + 2] = dd
        S[row, 2 * i:2 * i + 2] = -dd
    S /= ell
    t = S @ np.concatenate([x[6:], acc.ravel()])
    tn = t / np.linalg.norm(t)
    b = np.array([1.0, 0.0, 0.0]) if abs(tn[0]) < 0.9 else np.array([0.0, 1.0, 0.0])
    e1 = np.cross(tn, b)
    e1 /= np.linalg.norm(e1)
    e2 = np.cross(tn, e1)
    SPV = S @ pd_["PV"][g_ex].T                       # (3, 2) complex
    pts = {}
    all_pts = []
    for kk in range(R.N_ANGLE):
        al = math.pi * (kk + 0.5) / R.N_ANGLE
        nv = math.cos(al) * e1 + math.sin(al) * e2
        all_pts.append(np.abs(nv @ SPV))
        if kk in (0, 90):
            pts[str(kk)] = [float(v) for v in np.abs(nv @ SPV)]
    all_pts = np.array(all_pts)
    exc = R.excursions(s_all, hull)
    for r in rays_ex:
        i = r["g"] * R.N_DIR + r["k"]
        a_plain = 2.0 * float((math.sqrt(r["s_1"]) * hull[:, 0] + math.sqrt(r["s_2"]) * hull[:, 1]).max())
        close(a_plain, exc[i], "excursion of a ray", 1e-8)
        r["excursion_A"] = float(exc[i])
    # no point of the example phase lies above the hull in either coordinate
    if not (all_pts[:, 0].max() <= hull[:, 0].max() + 1e-12 and all_pts[:, 1].max() <= hull[:, 1].max() + 1e-12):
        raise SystemExit("a shape point of the example phase exceeds the hull")
    e_lev = R.weighted_levels(exc, wt, (0.5, 0.45, 0.55))
    i_h2 = int(np.argmax(hull[:, 1]))
    ex["R4-9"] = {"turning_points": n_turn, "shape_points": n_points, "vertices_of_the_upper_convex_hull": int(len(hull)),
                  "largest_h_1_over_all_points": float(hull[:, 0].max()), "largest_h_2_over_all_points": float(hull[:, 1].max()),
                  "hull_vertex_of_largest_h_2": hull[i_h2].tolist(), "hull_vertex_of_largest_h_1": hull[-1].tolist(),
                  "example_phase": g_ex, "tangent_t": t.tolist(), "e_1": e1.tolist(), "e_2": e2.tolist(),
                  "point_(h_1,h_2)_for_k=0": pts["0"], "point_(h_1,h_2)_for_k=90": pts["90"],
                  "E_perp_at_shares_0.5_0.45_0.55": e_lev, "cap_1.41_over_E_perp": R.C_E / e_lev[0]}
    close(e_lev[0], out["E_perp"], "E_perp")

    # ---- R4-10 to R4-12
    k1_, k2_ = R.kappas(pd_, Q)
    best = None
    for kv in R.resonance_vectors():
        xk = kv[0] * omega[0] + kv[1] * omega[1]
        k0 = float(np.round(xk))
        for j in (0, 1):
            a = tau[0, j] * kv[0] + tau[1, j] * kv[1]
            if a == 0.0 or ((k0 - xk) / a) * sigma[j] < 0:
                continue
            cand = (abs((k0 - xk) / a), kv, int(k0), j + 1, k0 - xk, a)
            if best is None or cand[0] < best[0]:
                best = cand
    ex["R4-10"] = {"P_R": out["P_R"], "P_V": out["P_V"], "cap_is_the_smaller_radius_form_R": out["cap_binds_R"],
                   "cap_is_the_smaller_radius_form_V": out["cap_binds_V"]}
    ex["R4-11"] = {"kappa_1": k1_, "kappa_2": k2_, "kappa_exact": k1_ + k2_, "smallest_abs(d / a)": best[0],
                   "attained_by_k": list(best[1]), "nearest_whole_number": best[2], "mode_j": best[3], "d": best[4], "a": best[5], "rho_S2": out["rho_S2"]}
    close(math.sqrt(best[0] / (2.0 * math.pi * (k1_ + k2_))), out["rho_S2"], "rho_S2")
    ex["R4-12"] = {"P_R_at_share_0.45": out["P_R_share_045"], "P_R_at_share_0.55": out["P_R_share_055"], "factor_R": out["conditioning_factor_R"],
                   "ill_conditioned_R": out["ill_conditioned_R"],
                   "P_V_at_share_0.45": out["P_V_share_045"], "P_V_at_share_0.55": out["P_V_share_055"], "factor_V": out["conditioning_factor_V"],
                   "ill_conditioned_V": out["ill_conditioned_V"],
                   "carrier_of_rho_geo": out["carrier_R"], "carrier_of_rho_geo_class": out["carrier_R_class"], "carrier_of_rho_geo_weight_share": out["carrier_R_weight"],
                   "flag_a_sign_definite_line_carries_the_level_of_rho_geo": out["definite_carrier_R"],
                   "carrier_of_rho_res": out["carrier_V"], "carrier_of_rho_res_class": out["carrier_V_class"], "carrier_of_rho_res_weight_share": out["carrier_V_weight"]}
    ex["second_cloud"] = {"u_0_of_ray_(0,0)_seed_2": python_uniform(2, 0, 0, 0)[2], "rho_geo": out["rho_geo_cloud2"], "rho_res": out["rho_res_cloud2"],
                          "E_perp": out["E_perp_cloud2"], "P_R": out["P_R_cloud2"], "P_V": out["P_V_cloud2"]}
    ex["first_256_directions_per_phase"] = {k: v for k, v in R.predict(orb, tw, K, m, n_dir=256, second_seed=None).items()
                                            if k in ("P_R", "P_V", "rho_geo", "rho_res", "E_perp")}
    return ex


def table(rows, head):
    return ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)] + ["| " + " | ".join(str(c) for c in r) + " |" for r in rows]


def markdown(ex, number):
    I = ex["inputs"]
    md = ["### 7.%d Orbit %s: %s\n" % (number, "ABCDEFG"[number - 1], {"lagrange": "an elliptic Lagrange solution", "hier_retro": "a retrograde hierarchical orbit"}[ex["family"]]
                                        + " (development set %s, row %s of its in-scope orbits)" % tuple(ex["name"].split("#"))), ""]
    md.append("**Inputs** (field `orb` of the preparation row, then field `twist`, then K and m).\n")
    md += table([["masses m_1, m_2, m_3", ", ".join(f17(x) for x in I["masses"])],
                 ["state0: q_1 (x, y), q_2, q_3", ", ".join(f17(x) for x in I["state0"][:6])],
                 ["state0: v_1 (x, y), v_2, v_3", ", ".join(f17(x) for x in I["state0"][6:])],
                 ["period T", f17(I["period"])], ["relative_rotation theta", f17(I["relative_rotation"])],
                 ["ell", f17(I["ell"])], ["u", f17(I["u"])],
                 ["omega_1, omega_2", ", ".join(f17(x) for x in I["omega"])], ["sigma_1, sigma_2", ", ".join("%+d" % x for x in I["sigma"])],
                 ["tau_11, tau_12, tau_21, tau_22", ", ".join(f17(x) for x in np.ravel(I["tau"]))], ["action_unit A_u", f17(I["action_unit"])],
                 ["K; m_1, m_2", "%d; %d, %d" % (I["K"], I["m"][0], I["m"][1])]], ["Input", "Value"])
    p = ex["R4-2"]
    md.append("\n**R4-1, R4-2.** M = %s. Diagonal of W: position places of body 1, 2, 3: %s; velocity places: %s. g_0 = %s, g_1 = %s, sigma_1 = %s, s_1 = %s, s_N = %s. "
              "Sum of g(X_g) over the 2,048 phases: %s.\n" % (
                  f10(ex["R4-1"]["M"]), ", ".join(f10(x) for x in ex["R4-1"]["diagonal_of_W"][0:6:2]), ", ".join(f10(x) for x in ex["R4-1"]["diagonal_of_W"][6::2]),
                  f17(p["g_0"]), f17(p["g_1"]), f17(p["sigma_1"]), f17(p["s_1"]), f17(p["s_N"]), f17(p["sum_of_g_over_the_phases"])))
    md += table([[g, f17(v["stretched_time"]), v["step_i_with_s_i_at_most_it"], f17(v["f_g"]), f17(v["t_g"]), f17(v["w_g"])] for g, v in p["phases"].items()],
                ["Phase g", "stretched time S_g = g s_N / 2,048", "step j with s_j <= S_g < s_(j+1)", "f_g", "t_g", "w_g"])
    a = ex["R4-3"]
    md.append("\n**R4-3.** State at phase %d (t = %s): q = (%s), v = (%s). First row of Phi at that phase: %s. Trace of that Phi: %s. Trace of M_T = R(-theta) Phi_T: %s.\n" % (
        a["phase"], f17(a["t_g"]), ", ".join(f17(x) for x in a["X_g"][:6]), ", ".join(f17(x) for x in a["X_g"][6:]), ", ".join(f10(x) for x in a["first_row_of_Phi_g"]),
        f10(a["trace_of_Phi_g"]), f10(a["trace_of_M_T"])))
    b = ex["R4-4"]
    md.append("**R4-4.** Targets exp(2 pi i omega_j): %s. Eigenvalues chosen: %s; largest distance %.3g. Signs of Omega(Re v_j, Im v_j): %s. "
              "The mode vectors, each multiplied by the complex number of modulus 1 that makes its largest component real and positive (a mode vector is fixed up to such a factor, "
              "which changes no later number):\n" % ("; ".join(b["targets_exp(2 pi i omega_j)"]), "; ".join(b["eigenvalues_chosen"]), b["largest_distance_eig_miss"],
                                                        ", ".join("%+d" % x for x in b["sign_of_Omega(Re v_j, Im v_j)"])))
    md += table([[["q_1,x", "q_1,y", "q_2,x", "q_2,y", "q_3,x", "q_3,y", "v_1,x", "v_1,y", "v_2,x", "v_2,y", "v_3,x", "v_3,y"][i],
                  b["v_1_with_its_largest_component_made_real_and_positive"][i], b["v_2_with_its_largest_component_made_real_and_positive"][i]] for i in range(12)],
                ["Place", "v_1", "v_2"])
    md.append("\n**R4-5, R4-6.** Smallest ratio, over the phases, of the smallest to the largest singular value of A (rows divided by their lengths): %.4g. Two rays:\n"
              % ex["R4-5"]["smallest_ratio_of_singular_values_of_A_over_the_phases"])
    for r in ex["R4-6"]["rays"]:
        md.append("*Ray (g = %d, k = %d).*\n" % (r["g"], r["k"]))
        md += table([[i, r["counters_c"][i], r["z_after_the_three_steps"][i], f17(r["u"][i]), f17(r["n"][i]), f17(r["diagonal_of_Pi"][i]), f17(r["y"][i]), f17(r["d"][i])] for i in range(12)],
                    ["a", "counter c", "z after the three steps", "u_a", "n_a", "Pi_aa", "y_a", "d_a"])
        md.append("\n|y| = %s; trace of Pi = %s; s_1 = %s, s_2 = %s; weight of the ray w_g / 1,024 = %s. a_1 = %s, a_2 = %s. Level in form R: %s (line %s); in form V: %s (line %s). Excursion A = %s.\n" % (
            f17(r["length_of_y"]), f10(r["trace_of_Pi"]), f17(r["s_1"]), f17(r["s_2"]), f17(r["ray_weight_w_g_over_D"]), f17(r["a_1"]), f17(r["a_2"]),
            f17(r["level_form_R"]), r["line_of_the_level_form_R"], f17(r["level_form_V"]), r["line_of_the_level_form_V"], f17(r["excursion_A"])))
    md.append("Weighted mean of s_1 and of s_2 over the %s rays: %s, %s (compare kappa_1 and kappa_2 below: the mean of s_j over the cloud estimates kappa_j).\n" % (
        "{:,}".format(ex["R4-6"]["number_of_rays"]), f10(ex["R4-6"]["weighted_mean_of_s_1_over_the_cloud"]), f10(ex["R4-6"]["weighted_mean_of_s_2_over_the_cloud"])))
    md.append("**R4-7.** %d lines, %d of them sign-definite (left out by form V). In the order of the text:\n" % (ex["R4-7"]["number_of_lines"], ex["R4-7"]["sign_definite_lines_left_out_by_form_V"]))
    md += table([[i + 1, t["k1"], t["k2"], t["n"], f17(t["d"]), t["order"], {"single": "single-mode", "definite": "sign-definite", "indefinite": "indefinite"}[t["class"]],
                  f10(t["g_1"]), f10(t["g_2"])] for i, t in enumerate(ex["R4-7"]["lines"])], ["No.", "k_1", "k_2", "n", "d", "order", "class", "g_1", "g_2"])
    c = ex["R4-8"]
    e = ex["R4-9"]
    md.append("\n**R4-8.** Form R: lambda at the shares 0.5, 0.45, 0.55 = %s; rho_geo = %s. Form V: lambda = %s; rho_res = %s. Weight of the rays with a positive level: %s (form R), %s (form V).\n" % (
        ", ".join(f17(x) for x in c["lambda_R_at_shares_0.5_0.45_0.55"]), f17(c["rho_geo"]), ", ".join(f17(x) for x in c["lambda_V_at_shares_0.5_0.45_0.55"]), f17(c["rho_res"]),
        f10(c["weight_of_rays_with_a_positive_level_form_R"]), f10(c["weight_of_rays_with_a_positive_level_form_V"])))
    md.append("**R4-9.** Turning points: %d; shape points: %s; vertices of their upper convex hull: %d; largest h_1 over all points %s, largest h_2 %s; the hull vertex of largest h_2 is (%s), that of largest h_1 is (%s). "
              "At phase %d: t = (%s), e_1 = (%s), e_2 = (%s); point for k = 0: (%s); for k = 90: (%s). E_perp at the shares 0.5, 0.45, 0.55 = %s; 1.41 / E_perp = %s.\n" % (
                  e["turning_points"], "{:,}".format(e["shape_points"]), e["vertices_of_the_upper_convex_hull"], f17(e["largest_h_1_over_all_points"]), f17(e["largest_h_2_over_all_points"]),
                  ", ".join(f10(x) for x in e["hull_vertex_of_largest_h_2"]), ", ".join(f10(x) for x in e["hull_vertex_of_largest_h_1"]), e["example_phase"],
                  ", ".join(f10(x) for x in e["tangent_t"]), ", ".join(f10(x) for x in e["e_1"]), ", ".join(f10(x) for x in e["e_2"]),
                  ", ".join(f17(x) for x in e["point_(h_1,h_2)_for_k=0"]), ", ".join(f17(x) for x in e["point_(h_1,h_2)_for_k=90"]),
                  ", ".join(f17(x) for x in e["E_perp_at_shares_0.5_0.45_0.55"]), f17(e["cap_1.41_over_E_perp"])))
    d = ex["R4-10"]
    k = ex["R4-11"]
    f = ex["R4-12"]
    s2 = ex["second_cloud"]
    md.append("**R4-10. P_R = %s; P_V = %s.** The cap is the smaller radius: form R %s, form V %s.\n" % (
        f17(d["P_R"]), f17(d["P_V"]), "yes" if d["cap_is_the_smaller_radius_form_R"] else "no", "yes" if d["cap_is_the_smaller_radius_form_V"] else "no"))
    md.append("**R4-11.** kappa_1 = %s, kappa_2 = %s, kappa_exact = %s. Smallest |d / a| = %s, for k = (%d, %d), nearest whole number %d, mode j = %d (d = %s, a = %s). rho_S2 = %s.\n" % (
        f17(k["kappa_1"]), f17(k["kappa_2"]), f17(k["kappa_exact"]), f17(k["smallest_abs(d / a)"]), k["attained_by_k"][0], k["attained_by_k"][1], k["nearest_whole_number"],
        k["mode_j"], f17(k["d"]), f17(k["a"]), f17(k["rho_S2"])))
    md.append("**R4-12.** Form R at the shares 0.45 and 0.55: %s and %s, factor %s, ill-conditioned: %s. Form V: %s and %s, factor %s, ill-conditioned: %s. "
              "Carrier of the level of rho_geo: line (k_1, k_2, n) = (%s), %s, with %.4f of the weight of the rays between the two levels; flag \"a sign-definite line carries the level of rho_geo\": %s. "
              "Carrier of the level of rho_res: (%s), %s, %.4f.\n" % (
                  f17(f["P_R_at_share_0.45"]), f17(f["P_R_at_share_0.55"]), f10(f["factor_R"]), "yes" if f["ill_conditioned_R"] else "no",
                  f17(f["P_V_at_share_0.45"]), f17(f["P_V_at_share_0.55"]), f10(f["factor_V"]), "yes" if f["ill_conditioned_V"] else "no",
                  f["carrier_of_rho_geo"], {"single": "single-mode", "definite": "sign-definite", "indefinite": "indefinite"}[f["carrier_of_rho_geo_class"]], f["carrier_of_rho_geo_weight_share"],
                  "yes" if f["flag_a_sign_definite_line_carries_the_level_of_rho_geo"] else "no",
                  f["carrier_of_rho_res"], {"single": "single-mode", "definite": "sign-definite", "indefinite": "indefinite"}[f["carrier_of_rho_res_class"]], f["carrier_of_rho_res_weight_share"]))
    n256 = ex["first_256_directions_per_phase"]
    md.append("**Second cloud (seed 2).** u_0 of ray (0, 0): %s. rho_geo = %s, rho_res = %s, E_perp = %s, P_R = %s, P_V = %s.\n" % (
        f17(s2["u_0_of_ray_(0,0)_seed_2"]), f17(s2["rho_geo"]), f17(s2["rho_res"]), f17(s2["E_perp"]), f17(s2["P_R"]), f17(s2["P_V"])))
    md.append("**A smaller cloud for a quick check** (the first 256 directions of each phase, seed 1; not a registered number): rho_geo = %s, rho_res = %s, E_perp = %s, P_R = %s, P_V = %s.\n" % (
        f17(n256["rho_geo"]), f17(n256["rho_res"]), f17(n256["E_perp"]), f17(n256["P_R"]), f17(n256["P_V"])))
    return md


def main():
    exs, md = [], []
    for i, (s, row) in enumerate(EXAMPLES):
        rec = [r for r in D.all_records([s]) if r["row"] == row][0]
        ex = one(rec)
        exs.append(ex)
        md += markdown(ex, i + 1)
    (D.OUT / "worked_examples.json").write_text(json.dumps({"library": R.VERSION, "examples": exs}, indent=1) + "\n")
    (D.OUT / "worked_examples.md").write_text("\n".join(md) + "\n")
    print("\n".join(md)[:6000])


if __name__ == "__main__":
    main()
