"""Experiment 116: everything that is predicted for one development orbit, from the orbit alone.
DEVELOPMENT PHASE; nothing here is frozen. No neighbour is used by any function of this module.

Per linearly stable orbit with twist status "ok":
  rho_geo, rho_S2, rho_cov x 0.637, rho_self   the functions of experiments/106_refine_judge/
        candidates.py through l_lib.predict of experiment 111, unchanged (K and m of the primitive
        orbit by experiments/105_refine_geometry/g06_primitive.py, as in experiment 105)
  E_perp, PE = min(rho_geo, 1.41 / E_perp)      experiments/115_lagrange_verify/capped_radius.py,
        unchanged (E_lin_of_orbit, rho_capped, cap_binds)
  h2_max, h3_max                                 as stored by the frozen preparation
        (rfi.normal_form.birkhoff): the largest size, over the non-resonant terms of degree 2
        (degree 3) of the return map, of coefficient / divisor, i.e. of the quadratic (cubic) part
        of the change of variables that brings the map to its normal form. The term that gives
        each maximum is read from the full table of terms (one more call of
        rfi.normal_form.analyse with keep_jet=True; the two maxima must equal the stored ones):
        its resonance vector k, its order |k1| + |k2|, its divisor |exp(2 pi i k . omega) - 1|
        and its coefficient.
  kappa_exact                                    phase average of (|c_1|^2 + |c_2|^2) / 4
  N3 = 1 / sqrt(h3_max x kappa_exact)            the distance at which the cubic part of the change
        of variables equals the linear part for a typical displacement (|z|^2 = kappa_exact rho^2)
  PN(c_N) = min(rho_geo, c_N x N3)               for c_N in h_lib.C_N_LIST; no number is tuned here
Informational, same inputs: turns of the slower angle and beats of the two angles within the
horizon, eps2 = h2_max sqrt(kappa_exact) rho and eps3 = h3_max kappa_exact rho^2 at rho = rho_geo,
the round-1 normal-form radius sqrt(S3 U / (2 pi kappa_exact)), rho_geo x E_perp / 1.41 and
rho_geo / N3.
"""
from __future__ import annotations

import math

import h_lib as H
from h_lib import L, nf, np


def nf_terms(prep, cfg):
    """The terms behind h2_max and h3_max: the three largest of each degree from the full table
    of rfi.normal_form.birkhoff (the stored twist keeps only the ten smallest divisors)."""
    sc, w = cfg["scores"], prep["work"]
    state = dyn_flatten(w["q0"], w["v0"])
    res = nf.analyse(state, w["masses"], float(w["period"]), float(w["relative_rotation"]), tols=tuple(sc["tols"]),
                     max_order=int(sc["q"]), res_tol=sc["res_tol"], err_tol=sc["err_tol"], keep_jet=True)
    table = res["_nf"]["divisor_table"]
    out = {}
    for deg, key in ((2, "quadratic"), (3, "cubic")):
        ts = sorted((t for t in table if t["degree"] == deg), key=lambda t: -t["max_h"])
        out[key] = [{"k": list(t["k"]), "order": int(t["order"]), "divisor": float(t["min_divisor"]),
                     "coefficient": float(t["max_coeff"]), "h": float(t["max_h"])} for t in ts[:3]]
    out["h2_max_recomputed"], out["h3_max_recomputed"] = float(res["_nf"]["h2_max"]), float(res["_nf"]["h3_max"])
    return out


def dyn_flatten(q0, v0):
    return H.dyn.flatten(q0, v0)


def n3_of(h3_max, kappa_exact):
    """N3 = 1 / sqrt(h3_max x kappa_exact); NaN when an input is not a positive finite number."""
    try:
        h3, k = float(h3_max), float(kappa_exact)
    except (TypeError, ValueError):
        return math.nan
    if not (math.isfinite(h3) and math.isfinite(k) and h3 > 0.0 and k > 0.0):
        return math.nan
    return 1.0 / math.sqrt(h3 * k)


def rho_pn(rho_geo, n3, c_n):
    """PN = min(rho_geo, c_N x N3). NaN when rho_geo is NaN or negative or N3 is not a positive
    finite number; c_N x N3 when rho_geo is +infinity (as capped_radius.rho_capped does)."""
    c_n = float(c_n)
    if not (math.isfinite(c_n) and c_n > 0.0):
        raise ValueError("c_N must be a positive finite number")
    if rho_geo is None or n3 is None:
        return math.nan
    rho_geo, n3 = float(rho_geo), float(n3)
    if math.isnan(rho_geo) or rho_geo < 0.0 or not math.isfinite(n3) or n3 <= 0.0:
        return math.nan
    return min(rho_geo, c_n * n3)


def pn_binds(rho_geo, n3, c_n):
    """True when the cap gives the radius (strictly smaller than rho_geo)."""
    r = rho_pn(rho_geo, n3, c_n)
    return bool(not math.isnan(r) and r < float(rho_geo))


def predict_row(item):
    """Worker: the prediction row of one prepared development orbit. item: {"prep", "cfg"}."""
    import capped_radius as CR
    import candidates as C
    import label_v2 as V2
    p, cfg = item["prep"], item["cfg"]
    H.guard(p["id"], (p["dev"]["q_in"], p["dev"]["q_out"], p["dev"]["X"]))
    lab, tw, orb = p["label_record"], p.get("twist") or {}, p["orb"]
    ctx = V2.orbit_context(orb)
    row = {"id": p["id"], **p["dev"], "masses": orb["masses"], "verdict": lab["verdict"], "margin": lab["margin"],
           "margin_err": lab.get("margin_err"), "decided_by": lab.get("decided_by"), "mu": ctx["mu"], "normal_dim": ctx["normal_dim"],
           "twist_status": tw.get("status"), "period": orb["period"], "relative_rotation": orb["relative_rotation"],
           "ell": orb["ell"], "u": orb["u"], "d_min": orb["d_min"], "r_max": orb["r_max"],
           "steps_per_period": orb["steps_per_period"], "samples_per_period": orb["samples_per_period"],
           "scope": p["scope"], "K": p["K"], "m": p["m"],
           "radii_measured_before_this_file": bool(p["dev"]["origin"] == "pilot")}
    if lab["verdict"] != "stable" or tw.get("status") != "ok":
        row["prediction"] = {"status": "not regular at any rung (linearly unstable)" if lab["verdict"] == "unstable" else "abstain"}
        return nf.jsonable(row)
    pr = L.predict(p)
    if [pr["K"], list(pr["m"])] != [p["K"], list(p["m"])]:
        raise RuntimeError("K, m of the prediction differ from those of the scope step")
    om, sg = [float(w) for w in tw["omega"]], [int(s) for s in tw["sigma"]]
    tau, U = np.asarray(tw["tau"], dtype=float), float(tw["action_unit"])
    s2self, pair_self = C.twist_reach(om, sg, tau, U, True)
    pr["S2_self"], pr["S2_self_pair_k1_k2_k0_mode"] = s2self, list(pair_self) if pair_self else None
    lines = pr["lines_reached_by_the_first_half_of_the_rays"]
    main = next(iter(lines.items())) if lines else (None, {})
    pr["rho_geo_main_line_k1_k2_n"] = main[0]
    pr["rho_geo_main_line_order"] = main[1].get("order")
    pr["rho_geo_main_line_weight"] = main[1].get("weight")
    row["prediction"] = pr
    for k in ("omega", "sigma", "tau", "tau_hat", "det_tau_hat", "tau_eig", "tau_err_rel", "tau_err_abs", "tau_tol_diff", "tau_asym",
              "re_d_max", "tau_cond_inv", "action_unit", "delta4", "delta4_k", "delta_by_order", "h2_max", "h3_max", "cond_V",
              "omega_tol_diff", "sympl_defect_rel"):
        row[k] = tw.get(k)
    row["scores_round1"] = p.get("scores")
    # the excursion cap of experiment 115, unchanged
    e, info = CR.E_lin_of_orbit(orb, om)
    row["E_perp"], row["E_perp_info"] = e, info
    row["PE"] = CR.rho_capped(pr["rho_geo"], e)
    row["PE_cap_value"] = CR.C_E / e if math.isfinite(e) and e > 0 else math.nan
    row["PE_binds"] = CR.cap_binds(pr["rho_geo"], e)
    row["C_E"] = CR.C_E
    # the ingredients of the second cap
    terms = nf_terms(p, cfg)
    for a, b in (("h2_max", "h2_max_recomputed"), ("h3_max", "h3_max_recomputed")):
        if abs(terms[b] / float(tw[a]) - 1.0) > 1e-9:
            raise RuntimeError(f"{p['id']}: {a} of the full table differs from the stored value")
    row["nf_terms"] = terms
    kap = float(pr["kappa_exact"])
    n3 = n3_of(tw["h3_max"], kap)
    row["kappa_exact"], row["N3"] = kap, n3
    row["N2_quadratic_analogue"] = 1.0 / (float(tw["h2_max"]) * math.sqrt(kap))
    row["PN"] = {"%g" % c: rho_pn(pr["rho_geo"], n3, c) for c in H.C_N_LIST}
    row["PN_binds"] = {"%g" % c: pn_binds(pr["rho_geo"], n3, c) for c in H.C_N_LIST}
    # informational readings
    rg = float(pr["rho_geo"])
    row["turns_of_slower_angle"] = H.HORIZON * min(om)
    row["beats_of_the_two_angles"] = H.HORIZON * abs(om[1] - om[0])
    row["eps2_at_rho_geo"] = float(tw["h2_max"]) * math.sqrt(kap) * rg
    row["eps3_at_rho_geo"] = float(tw["h3_max"]) * kap * rg * rg
    row["rho_geo_times_E_perp_over_C_E"] = rg * e / CR.C_E
    row["rho_geo_over_N3"] = rg / n3
    s3 = (p.get("scores") or {}).get("S3_nf_radius")
    row["rho_S3_round1"] = math.sqrt(s3 * U / (2.0 * math.pi * kap)) if s3 else None
    return nf.jsonable(row)
