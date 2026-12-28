#!/usr/bin/env python
"""Numerical validation of the "benchmarks" source.

Run:  <env>/bin/python data/benchmarks/validate.py [--write-refined] [--quick]

Everything here is COMPUTED (heyoka Taylor integration at tolerance 1e-18 in double precision,
first-order variational equations via hy.var_ode_sys(sys, hy.var_args.vars, order=1)); the
literature numbers it is compared with are listed, with citations and evidence tags, in
PROVENANCE.md. Results are written to validation.json and the record set to benchmarks.json.

Sections
  A  every record: closure after one period, energy and angular-momentum drift, Floquet
     multipliers (reduced monodromy matrix), class, agreement with the expected verdict
  B  circular Lagrange: multipliers against Routh's closed form
  C  Routh boundary: scan of beta across 1 for two mass shapes + bisection for the numerical
     critical beta
  D  elliptic Lagrange: full three-body variational equations against the 4-D essential
     system; the (beta, e) chart (curves beta_s, beta_m, beta_k); published landmarks;
     the closed-form collision locus of a 2026 preprint
  E  Euler: the quintic (symbolic check), multipliers against the closed form, elliptic case
  F  figure-eight: literature starting values, Newton refinement, rotation numbers and
     multipliers against the literature, stability window when one mass is varied
  G  hierarchical orbits: closure up to rotation, multipliers
"""
from __future__ import annotations

import json
import math
import os
import sys
import time

import numpy as np
from scipy.optimize import brentq, fsolve

_HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, _HERE)

import flow  # noqa: E402
import generators as gen  # noqa: E402

QUICK = "--quick" in sys.argv
WRITE_REFINED = "--write-refined" in sys.argv

# ---- literature constants used for comparison (see PROVENANCE.md) ---------------------------
SIMO_NU1 = 0.008422724708131          # Simo 2002 preprint, section 4  [FT]
SIMO_NU2 = 0.298092529004750          # Simo 2002 preprint, section 4  [FT]
KS_L1 = complex(0.99859998209203843, 0.05289684079206076)    # Kapela & Simo arXiv:1105.3235 [FT]
KS_L2 = complex(-0.2975966675187130, 0.9546916902758484)     # Kapela & Simo arXiv:1105.3235 [FT]
SIMO_M3_MIN = 0.33330654              # total mass 1, m1 = m2  [FT]
SIMO_M_MAX = 0.33334673               # total mass 1           [FT]
SIMO_DNU_PLUS = 0.77e-5               # [FT]
HLS_SLOPE = math.sqrt(33.0) / 4.0     # Hu, Long & Sun 2014, Prop. 7.4  [FT]
MSS_PREPRINT_D = 0.4903894921666      # Martinez, Sama & Simo preprint 2005, eq. (60)  [FT]
MSS_FOUR_POINT = (1.2091, 0.3145)     # quoted in Hu, Long & Sun 2014, section 10  [FT]

OUT = {"meta": {}, "A_records": [], "B_routh_formula": [], "C_routh_scan": {},
       "D_elliptic_lagrange": {}, "E_euler": {}, "F_figure_eight": {}, "G_hierarchical": []}
FAIL = []


def check(name: str, ok: bool, detail: str = ""):
    print("   [%s] %s %s" % ("ok" if ok else "FAIL", name, detail))
    if not ok:
        FAIL.append(name + " " + detail)
    return bool(ok)


def cplx(x):
    return [float(np.real(x)), float(np.imag(x))]


def sorted_mults(mu):
    mu = np.asarray(mu, complex)
    return mu[np.lexsort((np.round(mu.imag, 9), np.round(mu.real, 9)))]


def match_error(a, b) -> float:
    """Max distance between two multisets of complex numbers (greedy matching), relative to
    max(1, |value|)."""
    a = list(np.asarray(a, complex))
    b = list(np.asarray(b, complex))
    err = 0.0
    for x in a:
        k = int(np.argmin([abs(x - y) for y in b]))
        err = max(err, abs(x - b[k]) / max(1.0, abs(x)))
        b.pop(k)
    return float(err)


def analyse(rec):
    """Integrate one period with variational equations and reduce the monodromy matrix."""
    m = rec["masses"]
    z0 = flow.flatten(rec["q0"], rec["v0"])
    t, th = rec["period"], rec["relative_rotation"]
    zt, phi = flow.monodromy(m, z0, t)
    cp, cv = flow.closure(z0, zt, th)
    e0, e1 = flow.energy(m, z0), flow.energy(m, zt)
    l0, l1 = flow.angular_momentum(m, z0), flow.angular_momentum(m, zt)
    mred, info = flow.reduced_monodromy(m, z0, phi, th)
    mults = flow.nontrivial_multipliers(mred)
    if mred.shape[0] == 4:
        cls, det = flow.classify_sp4(mred)
    else:
        cls, det = flow.classify_multipliers(mults)
    return {
        "id": rec["id"], "period": t, "relative_rotation": th,
        "closure_position": cp, "closure_velocity": cv,
        "energy": e0, "energy_rel_drift": abs(e1 - e0) / abs(e0),
        "angular_momentum": l0, "angular_momentum_abs_drift": abs(l1 - l0),
        "reduction": info,
        "multipliers": [cplx(x) for x in sorted_mults(mults)],
        "max_abs_multiplier": float(np.max(np.abs(mults))),
        "class": cls, "class_margin": det["margin"],
        "stability_indices_rho": [cplx(x) for x in det["rho"]],
        "spectrally_stable": cls == "EE",
    }, mults, mred


# =============================================================================================
def section_a(recs):
    print("\nA. every record: one period, closure, integrals, multipliers")
    print("   %-40s %9s %9s %9s %9s %-4s %-6s %s" % ("id", "clos.q", "clos.v", "dE/E", "dL",
                                                      "cls", "expect", "max|mu|"))
    cache = {}
    for rec in recs:
        res, mults, mred = analyse(rec)
        g = rec["given"]
        res["expected_stable"] = g.get("linearly_stable_expected")
        res["expected_class"] = g.get("stability_class_expected")
        res["verdict_agrees"] = bool(res["spectrally_stable"] == res["expected_stable"])
        OUT["A_records"].append(res)
        cache[rec["id"]] = (res, mults, mred)
        print("   %-40s %9.1e %9.1e %9.1e %9.1e %-4s %-6s %.6g" % (
            rec["id"][:40], res["closure_position"], res["closure_velocity"],
            res["energy_rel_drift"], res["angular_momentum_abs_drift"], res["class"],
            str(res["expected_class"])[:6], res["max_abs_multiplier"]))
        literal = rec["id"] == "bench-figure8-simo"
        lim = 5e-7 if literal else 2e-10 * max(1.0, res["max_abs_multiplier"])
        check("closure " + rec["id"], max(res["closure_position"], res["closure_velocity"]) < lim,
              "(limit %.0e%s)" % (lim, "; 8-digit literature values" if literal else ""))
        check("energy " + rec["id"], res["energy_rel_drift"] < 1e-12)
        check("verdict " + rec["id"], res["verdict_agrees"],
              "computed %s, expected %s" % (res["class"], res["expected_class"]))
    return cache


# =============================================================================================
def section_b(recs, cache):
    print("\nB. circular Lagrange: multipliers against Routh's closed form "
          "exp(2 pi s), s^2 = (-1 +- sqrt(1 - beta)) / 2")
    for rec in recs:
        g = rec["given"]
        if g.get("family") != "lagrange" or g["eccentricity"] != 0.0:
            continue
        _, mults, _ = cache[rec["id"]]
        pred = np.exp(2 * np.pi * np.array(gen.routh_exponents(g["beta"])))
        err = match_error(mults, pred)
        OUT["B_routh_formula"].append({"id": rec["id"], "beta": g["beta"],
                                       "multipliers_predicted": [cplx(x) for x in sorted_mults(pred)],
                                       "max_relative_error": err})
        check("Routh formula " + rec["id"], err < 1e-7, "beta=%.6f rel.err=%.1e" % (g["beta"], err))


# =============================================================================================
def _growth(masses):
    rec = gen.lagrange(masses, 0.0)
    _, mults, _ = analyse(rec)
    return float(np.max(np.abs(mults)) - 1.0)


def section_c():
    print("\nC. Routh boundary: scan of beta across 1 for two mass shapes (e = 0)")
    betas = [0.90, 0.99, 0.999, 0.9999, 0.99999, 1.00001, 1.0001, 1.001, 1.01, 1.10]
    thr = 1e-5
    for shape in ("two_equal_small", "restricted_like"):
        rows = []
        print("   shape %s" % shape)
        print("   %-9s %-36s %-13s %-13s %s" % ("beta", "masses", "max|mu|-1", "predicted", "stable"))
        for b in betas:
            m = gen.masses_for_beta(b, shape)
            assert abs(gen.beta_lagrange(m) - b) < 1e-13
            gr = _growth(m)
            pred = float(np.exp(2 * np.pi * max(c.real for c in gen.routh_exponents(b))) - 1.0)
            rows.append({"beta": b, "masses": m, "growth_numeric": gr, "growth_predicted": pred,
                         "stable_numeric": bool(gr < thr)})
            print("   %-9.5f %-36s %-13.4e %-13.4e %s" % (b, "(1, %.8f, %.8f)" % (m[1], m[2]),
                                                          gr, pred, gr < thr))
            check("Routh scan %s beta=%g" % (shape, b), (gr < thr) == (b < 1.0))
            if b > 1.0:
                check("Routh growth %s beta=%g" % (shape, b), abs(gr - pred) < 2e-6 * max(1, pred),
                      "|diff|=%.1e" % abs(gr - pred))
        lo, hi = 0.99, 1.01
        for _ in range(44):
            mid = 0.5 * (lo + hi)
            if _growth(gen.masses_for_beta(mid, shape)) < thr:
                lo = mid
            else:
                hi = mid
        bc = 0.5 * (lo + hi)
        m_c = gen.masses_for_beta(1.0, shape)
        print("   numerical critical beta (bisection, threshold max|mu|-1 < %.0e): %.12f" % (thr, bc))
        print("   masses at beta = 1 exactly: (1, %.12f, %.12f)" % (m_c[1], m_c[2]))
        check("Routh critical beta %s" % shape, abs(bc - 1.0) < 1e-8, "beta_c - 1 = %.2e" % (bc - 1.0))
        OUT["C_routh_scan"][shape] = {"rows": rows, "threshold": thr, "beta_critical_numeric": bc,
                                      "masses_at_beta_1": m_c}


# =============================================================================================
def _ess(beta, e, rtol=1e-12):
    return gen.lagrange_essential_matrix(beta, e, rtol)


def _det_plus(beta, e):
    return float(np.linalg.det(_ess(beta, e) + np.eye(4)))


def lagrange_curves(e, n_grid=None):
    """beta_s(e), beta_m(e) (roots of det(gamma + I)) and beta_k(e) (first beta at which no
    multiplier is left on the unit circle), from the essential system."""
    n_grid = n_grid or (150 if QUICK else 400)
    hi = 2.2
    grid = np.linspace(hi / n_grid, hi, n_grid)
    dets = [float(np.linalg.det(_ess(b, e, 1e-10) + np.eye(4))) for b in grid]
    roots = []
    for i in range(len(grid) - 1):
        if dets[i] == 0.0 or dets[i] * dets[i + 1] < 0:
            roots.append(brentq(_det_plus, grid[i], grid[i + 1], args=(e,), xtol=1e-13))
    if len(roots) < 2:      # curves closer to beta = 0 than the first grid point
        fine = np.geomspace(1e-7, grid[0], 60)
        dd = [_det_plus(b, e) for b in fine]
        roots = [brentq(_det_plus, fine[i], fine[i + 1], args=(e,), xtol=1e-15)
                 for i in range(len(fine) - 1) if dd[i] * dd[i + 1] < 0] + roots
    if len(roots) < 2:
        return None
    bs, bm = roots[0], roots[1]

    def on_circle(b):
        return flow.classify_sp4(_ess(b, e))[0] in ("EE", "EH")

    # beta_k: first beta above beta_m with class HH or CS
    b0 = bm * (1 + 1e-9) + 1e-12
    if not on_circle(b0):
        bk = bm
    else:
        b1 = b0
        step = 0.002
        while on_circle(b1) and b1 < 9:
            b0, b1 = b1, b1 + step
        for _ in range(48):
            mid = 0.5 * (b0 + b1)
            if on_circle(mid):
                b0 = mid
            else:
                b1 = mid
        bk = 0.5 * (b0 + b1)
    return bs, bm, bk


def section_d(recs, cache):
    print("\nD. elliptic Lagrange")
    out = OUT["D_elliptic_lagrange"]

    print("   D1. full three-body variational equations against the 4-D essential system")
    rows = []
    pts = [(r["masses"], r["given"]["eccentricity"]) for r in recs
           if r["given"].get("family") == "lagrange" and r["given"]["eccentricity"] > 0]
    pts += [((1.0, 0.5, 0.25), 0.4), ((1.0, 0.02, 0.01), 0.6), ((2.0, 0.05, 0.03), 0.05),
            ((1.0, 0.04, 0.0004), 0.3), ((1.0, 0.035, 0.02), 0.31)]
    for m, e in pts:
        rec = gen.lagrange(m, e, classify=False)
        res, mults, mred = analyse(rec)
        ess = _ess(gen.beta_lagrange(m), e)
        ev = np.linalg.eigvals(ess)
        err = match_error(mults, ev)
        cls_e = flow.classify_sp4(ess)[0]
        rows.append({"masses": list(m), "e": e, "beta": gen.beta_lagrange(m),
                     "class_full": res["class"], "class_essential": cls_e,
                     "multipliers_full": res["multipliers"],
                     "multipliers_essential": [cplx(x) for x in sorted_mults(ev)],
                     "max_relative_error": err, "reduced_dim": res["reduction"]["reduced_dim"],
                     "closure": max(res["closure_position"], res["closure_velocity"])})
        check("essential vs full m=%s e=%g" % (m, e), err < 5e-6 and cls_e == res["class"],
              "beta=%.5f class %s/%s rel.err=%.1e" % (gen.beta_lagrange(m), res["class"], cls_e, err))
    out["D1_full_vs_essential"] = rows

    print("   D2. chart of the boundary curves (COMPUTED HERE from the essential system)")
    es = [0.1, 0.3, 0.5, 0.7, 0.9] if QUICK else [0.05, 0.1, 0.15, 0.2, 0.25, 0.3, 0.35, 0.4,
                                                  0.5, 0.6, 0.7, 0.8, 0.9]
    chart = []
    print("   %-6s %-16s %-16s %-16s %s" % ("e", "beta_s", "beta_m", "beta_k", "stable windows (EE)"))
    for e in es:
        cur = lagrange_curves(e)
        if cur is None:
            chart.append({"e": e, "error": "curves not bracketed"})
            check("chart e=%g" % e, False, "not bracketed")
            continue
        bs, bm, bk = cur
        second = "(%.6f, %.6f)" % (bm, bk) if bk > bm * (1 + 1e-7) else "none"
        chart.append({"e": e, "beta_s": bs, "beta_m": bm, "beta_k": bk,
                      "second_stable_window": bk > bm * (1 + 1e-7)})
        print("   %-6g %-16.10f %-16.10f %-16.10f (0, %.6f) and %s" % (e, bs, bm, bk, bs, second))
        # verify the class pattern of Hu-Long-Sun Thm 1.2 at sample points
        samples = [(0.5 * bs, "EE"), (0.5 * (bs + bm), "EH")]
        if bk > bm * (1 + 1e-7):
            samples.append((0.5 * (bm + bk), "EE"))
        ok = all(flow.classify_sp4(_ess(b, e))[0] == c for b, c in samples)
        beyond = flow.classify_sp4(_ess(bk + 0.01, e))[0]
        check("chart pattern e=%g" % e, ok and beyond in ("HH", "CS"),
              "EE | EH | %s | %s beyond beta_k" % ("EE" if len(samples) == 3 else "-", beyond))
        chart[-1]["class_beyond_beta_k"] = beyond
    out["D2_chart"] = chart

    print("   D3. slopes of the period-doubling curves at (3/4, 0)")
    sl = []
    for e in (0.004, 0.002, 0.001):
        f = lambda b: _det_plus(b, e)  # noqa: E731
        bs = brentq(f, 0.75 - 3 * e, 0.75 - 0.3 * e, xtol=1e-15)
        bm = brentq(f, 0.75 + 0.3 * e, 0.75 + 3 * e, xtol=1e-15)
        sl.append({"e": e, "beta_s": bs, "beta_m": bm, "slope_s": (bs - 0.75) / e,
                   "slope_m": (bm - 0.75) / e, "half_width_over_e": (bm - bs) / (2 * e)})
        print("   e=%-6g (beta_s-3/4)/e=%.6f (beta_m-3/4)/e=%.6f half-width/e=%.7f" % (
            e, sl[-1]["slope_s"], sl[-1]["slope_m"], sl[-1]["half_width_over_e"]))
    hw = [r["half_width_over_e"] for r in sl]
    extrap = hw[2] + (hw[2] - hw[1]) / 3.0     # Richardson, error O(e^2)
    print("   extrapolated half-width/e = %.7f; sqrt(33)/4 = %.7f (Hu-Long-Sun); "
          "0.4903895 (Martinez-Sama-Simo preprint eq. 60)" % (extrap, HLS_SLOPE))
    check("tongue slope equals sqrt(33)/4", abs(extrap - HLS_SLOPE) < 2e-5,
          "diff=%.1e" % (extrap - HLS_SLOPE))
    out["D3_tongue_slopes"] = {"rows": sl, "half_width_over_e_extrapolated": extrap,
                               "sqrt33_over_4": HLS_SLOPE, "mss_preprint_d": MSS_PREPRINT_D,
                               "agrees_with_hls": bool(abs(extrap - HLS_SLOPE) < 2e-5),
                               "agrees_with_mss_preprint_d": bool(abs(extrap - MSS_PREPRINT_D) < 1e-3)}

    print("   D4. Krein-collision curve near (1, 0): (beta_k(e) - 1) / e^2")
    kr = []
    for e in (0.02, 0.04, 0.08):
        disc = lambda b: flow.classify_sp4(_ess(b, e))[1]["disc"]  # noqa: E731
        bk = brentq(disc, 1.0 - 1e-4, 1.0 + 4 * e * e + 1e-4, xtol=1e-15)
        kr.append({"e": e, "beta_k": bk, "coef": (bk - 1.0) / e ** 2})
        print("   e=%-5g beta_k=%.10f (beta_k-1)/e^2=%.6f" % (e, bk, kr[-1]["coef"]))
    out["D4_krein_curve"] = kr
    check("Krein curve leaves (1,0) quadratically to the right",
          all(r["coef"] > 0 for r in kr) and abs(kr[0]["coef"] - kr[1]["coef"]) < 0.05 * abs(kr[0]["coef"]))

    print("   D5. point where four domains meet (double multiplier -1: A = -4, B = 6)")

    def four(x):
        det = flow.classify_sp4(_ess(x[0], x[1]))[1]
        return [det["A"] + 4.0, det["B"] - 6.0]

    sol, _, ier, msg = fsolve(four, [1.2, 0.31], full_output=True, xtol=1e-12)
    res4 = four(sol)
    print("   computed (beta, e) = (%.6f, %.6f); residual %.1e; published approx. (%.4f, %.4f)" % (
        sol[0], sol[1], max(abs(r) for r in res4), *MSS_FOUR_POINT))
    out["D5_four_domain_point"] = {"beta": float(sol[0]), "e": float(sol[1]),
                                   "residual": float(max(abs(r) for r in res4)),
                                   "published": list(MSS_FOUR_POINT)}
    check("four-domain point", ier == 1 and abs(sol[0] - MSS_FOUR_POINT[0]) < 1e-3
          and abs(sol[1] - MSS_FOUR_POINT[1]) < 1e-3)

    print("   D7. closed-form collision locus beta = 5 + e^2 -+ 2 sqrt(2 (1-e^2)(2+e^2)) "
          "(Wang & Zhou 2026 preprint)")
    rows = []
    worst = 0.0
    for e in (0.0, 0.05, 0.1, 0.2, 0.3, 0.4, 0.6, 0.8, 0.9):
        for br in (-1, +1):
            b = gen.lagrange_collision_curve(e, br)
            det = flow.classify_sp4(_ess(b, e))[1]
            rel = abs(det["disc"]) / max(1.0, det["A"] ** 2)
            below = flow.classify_sp4(_ess(b - 0.01, e))[0] if b > 0.02 else None
            above = flow.classify_sp4(_ess(b + 0.01, e))[0] if b < 8.98 else None
            rows.append({"e": e, "branch": br, "beta": b, "disc_relative": rel,
                         "class_below": below, "class_above": above})
            worst = max(worst, rel)
            print("   e=%-5g branch %+d beta=%.10f |disc|/A^2=%.1e  class below/above: %s / %s" % (
                e, br, b, rel, below, above))
    check("collision locus formula: discriminant vanishes on both branches", worst < 1e-8,
          "max relative discriminant %.1e" % worst)
    dk = [abs(c["beta_k"] - gen.lagrange_collision_curve(c["e"])) for c in chart
          if c.get("second_stable_window")]
    check("beta_k(e) equals the lower branch of the formula while the second stable window exists",
          len(dk) > 0 and max(dk) < 1e-9, "max difference %.1e over %d eccentricities" % (max(dk), len(dk)))
    b4 = gen.lagrange_collision_curve(float(sol[1]))
    check("four-domain point lies on the formula", abs(b4 - sol[0]) < 1e-9, "difference %.1e" % (b4 - sol[0]))
    out["D7_collision_formula"] = {"rows": rows, "max_relative_discriminant": worst,
                                   "beta_k_minus_formula_max": max(dk) if dk else None,
                                   "four_point_beta_minus_formula": float(b4 - sol[0])}

    print("   D6. boundaries re-checked with the full three-body equations (e = 0.2)")
    bs, bm, bk = lagrange_curves(0.2)
    rows = []
    for name, b0, below, above in (("beta_s", bs, "EE", "EH"), ("beta_m", bm, "EH", "EE"),
                                   ("beta_k", bk, "EE", "CS")):
        for shape in ("two_equal_small", "restricted_like"):
            for d, want in ((-0.002, below), (0.002, above)):
                m = gen.masses_for_beta(b0 + d, shape)
                res, _, _ = analyse(gen.lagrange(m, 0.2, classify=False))
                rows.append({"curve": name, "shape": shape, "beta": b0 + d, "class_full": res["class"],
                             "class_expected": want})
                check("full 3-body across %s (%s) beta=%.5f" % (name, shape, b0 + d),
                      res["class"] == want, "class %s" % res["class"])
    out["D6_full_across_boundaries"] = rows


# =============================================================================================
def section_e(recs, cache):
    print("\nE. Euler collinear solutions")
    out = OUT["E_euler"]
    import sympy as sp

    ml, mm, mr, rho = sp.symbols("mL mM mR rho", positive=True)
    x = [0, 1, 1 + rho]
    ms = [ml, mm, mr]
    acc = [sum(ms[j] * (x[j] - x[i]) / abs(x[j] - x[i]) ** 3 for j in range(3) if j != i)
           for i in range(3)]
    acc = [a.subs(sp.Abs(rho), rho) for a in acc]
    cond = sp.together((acc[1] - acc[0]) / (x[1] - x[0]) - (acc[2] - acc[1]) / (x[2] - x[1]))
    num = sp.expand(sp.numer(cond))
    quintic = sum(c * rho ** (5 - k) for k, c in enumerate(gen.euler_quintic_coefficients(ml, mm, mr)))
    # the numerator of the condition must be the quintic times a factor without positive roots
    identity = sp.expand(num + (rho + 1) * sp.expand(quintic))
    out["quintic_symbolic_check"] = {"identity": "numer(cc condition) + (rho + 1) * quintic == 0",
                                     "residual": str(identity)}
    check("quintic equals the central-configuration condition (sympy)", identity == 0,
          "numerator = -(rho + 1) * quintic, residual %s" % identity)

    rows = []
    for rec in recs:
        g = rec["given"]
        if g.get("family") != "euler":
            continue
        res, mults, mred = cache[rec["id"]]
        row = {"id": rec["id"], "rho": g["rho"], "beta_euler": g["beta_euler"],
               "lambda_consistency_defect": g["lambda_consistency_defect"], "class": res["class"]}
        check("Euler lambda consistency " + rec["id"], g["lambda_consistency_defect"] < 1e-12)
        if g["eccentricity"] == 0.0:
            pred = np.exp(2 * np.pi * np.array(gen.euler_exponents(g["beta_euler"])))
        else:
            pred = np.linalg.eigvals(gen.euler_essential_matrix(g["beta_euler"], g["eccentricity"]))
        err = match_error(mults, pred)
        row["multipliers_predicted"] = [cplx(v) for v in sorted_mults(pred)]
        row["max_relative_error"] = err
        rows.append(row)
        check("Euler multipliers " + rec["id"], err < 1e-5 and res["class"] in ("EH", "HH"),
              "beta=%.6f class=%s rel.err=%.1e (%s)" % (
                  g["beta_euler"], res["class"], err,
                  "closed form" if g["eccentricity"] == 0 else "Zhou-Long essential system"))
    out["records"] = rows

    # mass scan: always one real pair
    rng = np.random.default_rng(20261224)
    worst = np.inf
    for _ in range(2000):
        m = 10.0 ** rng.uniform(-4, 1, size=3)
        b = gen.euler_beta(*m)
        s = max(c.real for c in gen.euler_exponents(b))
        worst = min(worst, s)
        assert 0.0 < b < 7.0 + 1e-9
    out["closed_form_mass_scan"] = {"n": 2000, "min_real_exponent_over_omega": float(worst),
                                    "seed": 20261224}
    check("closed-form Euler exponent is real and positive for 2000 random mass triples",
          worst > 0, "min Re s / omega = %.3e" % worst)


# =============================================================================================
def _fig8_embed(m3):
    """state = E p with p = (x1, y1, v3x, v3y); m1 = m2 = 1; q2 = -q1, q3 = 0,
    v1 = v2 = -m3 v3 / 2."""
    e = np.zeros((12, 4))
    e[0, 0] = e[1, 1] = 1.0
    e[2, 0] = e[3, 1] = -1.0
    e[6, 2] = e[7, 3] = e[8, 2] = e[9, 3] = -0.5 * m3
    e[10, 2] = e[11, 3] = 1.0
    return e


def _fig8_solve(m3, p, period):
    masses = [1.0, 1.0, m3]
    e = _fig8_embed(m3)
    z, hist = flow.refine_periodic_min_norm(masses, e @ p, period, embed=e, p0=p, iters=14)
    pn = np.linalg.lstsq(e, z, rcond=None)[0]
    zt, phi = flow.monodromy(masses, z, period)
    mred, info = flow.reduced_monodromy(masses, z, phi)
    cls, det = flow.classify_sp4(mred)
    return pn, hist[-1], cls, det, mred


def section_f(cache):
    print("\nF. figure-eight")
    out = OUT["F_figure_eight"]
    ic = gen.FIGURE8_SIMO
    period = float(ic["T"])
    p0 = np.array([float(ic[k]) for k in ("x1", "y1", "v3x", "v3y")])
    res_lit = cache["bench-figure8-simo"][0]
    print("   literature values (8 digits): closure %.2e (position), %.2e (velocity)" % (
        res_lit["closure_position"], res_lit["closure_velocity"]))
    p, clos, cls, det, mred = _fig8_solve(1.0, p0, period)
    strings = {"convention": ic["convention"] + "; Newton-refined with the period held fixed at "
                                                "T (double precision, heyoka tol 1e-18)",
               "x1": repr(float(p[0])), "y1": repr(float(p[1])),
               "v3x": repr(float(p[2])), "v3y": repr(float(p[3])), "T": ic["T"]}
    print("   refined: x1=%s y1=%s v3x=%s v3y=%s (T=%s held), closure %.1e" % (
        strings["x1"], strings["y1"], strings["v3x"], strings["v3y"], ic["T"], clos))
    shift = float(np.max(np.abs(p - p0)))
    check("refined starting values agree with the 8-digit literature values", shift < 5e-8,
          "max shift %.2e" % shift)
    out["refined_ic_strings"] = strings
    out["max_shift_from_literature"] = shift
    out["refined_closure"] = clos
    stored = gen._figure8_refined_strings()
    if WRITE_REFINED or stored is None:
        with open(gen.FIGURE8_REFINED_FILE, "w") as fh:
            json.dump({"written_by": "validate.py", "ic_strings": strings}, fh, indent=1)
        print("   wrote %s" % os.path.basename(gen.FIGURE8_REFINED_FILE))
        out["refined_file_status"] = "written"
    else:
        d = max(abs(float(stored[k]) - float(strings[k])) for k in ("x1", "y1", "v3x", "v3y"))
        out["refined_file_status"] = "compared"
        out["refined_file_max_difference"] = d
        check("stored figure8_refined.json reproduces", d < 5e-13, "max difference %.1e" % d)

    mu = np.linalg.eigvals(mred)
    nus = flow.stability_angles(mu)
    out["class"] = cls
    out["multipliers"] = [cplx(v) for v in sorted_mults(mu)]
    out["rotation_numbers"] = nus
    out["literature"] = {"simo_nu1": SIMO_NU1, "simo_nu2": SIMO_NU2,
                         "kapela_simo_lambda1": cplx(KS_L1), "kapela_simo_lambda2": cplx(KS_L2)}
    print("   multipliers: %s" % ", ".join("%.14f%+.14fi" % (v.real, v.imag) for v in sorted_mults(mu)))
    print("   rotation numbers nu1=%.15f nu2=%.15f" % (nus[0], nus[1]))
    print("   Simo 2002:       nu1=%.15f nu2=%.15f" % (SIMO_NU1, SIMO_NU2))
    check("figure-eight class EE (all multipliers on the unit circle)", cls == "EE",
          "max||mu|-1|=%.1e" % np.max(np.abs(np.abs(mu) - 1)))
    check("nu1 equals Simo's value", abs(nus[0] - SIMO_NU1) < 1e-11, "diff=%.1e" % (nus[0] - SIMO_NU1))
    check("nu2 equals Simo's value", abs(nus[1] - SIMO_NU2) < 1e-11, "diff=%.1e" % (nus[1] - SIMO_NU2))
    err_ks = match_error(mu, [KS_L1, KS_L1.conjugate(), KS_L2, KS_L2.conjugate()])
    check("multipliers equal Kapela & Simo's rigorous enclosures", err_ks < 1e-11, "max diff=%.1e" % err_ks)
    out["max_difference_from_kapela_simo"] = err_ks
    # order-4 resonance check of the two rotation numbers (level-2 proxy, informational)
    res_list = []
    for k1 in range(0, 5):
        for k2 in range(-4, 5):
            if 0 < abs(k1) + abs(k2) <= 4 and (k1 > 0 or k2 > 0):
                v = k1 * nus[0] + k2 * nus[1]
                res_list.append((abs(v - round(v)), k1, k2))
    res_list.sort()
    out["nearest_resonance_up_to_order_4"] = {"distance": res_list[0][0], "k": list(res_list[0][1:])}
    print("   nearest resonance k1 nu1 + k2 nu2 = integer with |k| <= 4: k=%s, distance %.4f" % (
        list(res_list[0][1:]), res_list[0][0]))

    # ---- stability window when m3 is varied with m1 = m2 = 1 --------------------------------
    print("   stability window in m3 (m1 = m2 = 1, period held at T; symmetric form)")
    lit_lo = SIMO_M3_MIN / SIMO_M_MAX
    m3_up_tot1 = 1.0 / 3.0 + 2.0 * SIMO_DNU_PLUS / math.sqrt(3.0)
    lit_hi = m3_up_tot1 / (0.5 * (1.0 - m3_up_tot1))
    table = []

    def branch(m3_values):
        pp = p.copy()
        rows = []
        for m3 in m3_values:
            pp_new, c, cl, dt, _ = _fig8_solve(m3, pp, period)
            if c > 1e-11:
                rows.append({"m3": m3, "converged": False, "closure": c})
                break
            pp = pp_new
            rows.append({"m3": m3, "converged": True, "closure": c, "class": cl,
                         "rho_slow": float(np.real(dt["rho"][1])), "p": pp.copy()})
        return rows

    down = branch([1.0 - k * 2e-5 for k in range(0, 9)])
    for r in down:
        table.append({k: v for k, v in r.items() if k != "p"})
    # lower end: rho_slow = 2 (multiplier pair reaches +1), bracket from the table
    lo_root = None
    for a, b in zip(down[:-1], down[1:]):
        if a["converged"] and b["converged"] and (a["rho_slow"] - 2) * (b["rho_slow"] - 2) < 0:
            def f(m3, pa=a["p"]):
                return float(np.real(_fig8_solve(m3, pa, period)[3]["A"])) / 2 + math.sqrt(
                    max(_fig8_solve(m3, pa, period)[3]["disc"], 0.0)) / 2 - 2.0
            lo_root = brentq(f, b["m3"], a["m3"], xtol=1e-11)
    # upper end: fold; continuation with step halving
    pp, m3, step, last_rho = p.copy(), 1.0, 1e-5, None
    up_rows = []
    while step > (2e-8 if QUICK else 2e-9):
        trial = m3 + step
        pp_new, c, cl, dt, _ = _fig8_solve(trial, pp, period)
        if c < 1e-11 and cl == "EE" and np.max(np.abs(pp_new - pp)) < 5e-3:
            pp, m3, last_rho = pp_new, trial, float(np.real(dt["rho"][1]))
            up_rows.append({"m3": m3, "converged": True, "closure": c, "class": cl, "rho_slow": last_rho})
        else:
            step *= 0.5
    table += up_rows[:: max(1, len(up_rows) // 12)]
    # square-root extrapolation of the fold: (2 - rho_slow)^2 is linear in m3 near a fold
    fold_fit = None
    if len(up_rows) >= 4:
        xs = np.array([r["m3"] for r in up_rows[-4:]])
        ys = np.array([(2.0 - r["rho_slow"]) ** 2 for r in up_rows[-4:]])
        a1, a0 = np.polyfit(xs - 1.0, ys, 1)
        fold_fit = 1.0 - a0 / a1

    def dnu(ratio):     # Simo's coordinate: m3 (total mass 1) = 1/3 + 2 dnu / sqrt(3)
        return (ratio / (2.0 + ratio) - 1.0 / 3.0) * math.sqrt(3.0) / 2.0

    def m3_tot1(ratio):
        return ratio / (2.0 + ratio)

    print("   lower end (slow multiplier pair reaches +1; the family continues, unstable):")
    print("      m3/m1 = %s -> total mass 1: m3 = %.8f, dnu = %.4e ; Simo: m3 = %.8f, dnu = -2.32e-05" % (
        "%.9f" % lo_root if lo_root else "not found", m3_tot1(lo_root), dnu(lo_root), SIMO_M3_MIN))
    print("   upper end (fold of the family; Newton stops converging beyond it):")
    print("      last converged stable m3/m1 = %.9f (rho_slow = %.8f), fold from sqrt-fit = %s" % (
        m3, last_rho, "%.9f" % fold_fit if fold_fit else "n/a"))
    print("      -> total mass 1: dnu between %.4e and %s ; Simo: dnu = +0.77e-05" % (
        dnu(m3), "%.4e" % dnu(fold_fit) if fold_fit else "n/a"))
    out["mass_window"] = {
        "normalisation": "m1 = m2 = 1, m3 varied; stability is scale invariant, so only the "
                         "ratio m3/m1 matters. Simo: total mass 1, m3 = 1/3 + 2 dnu / sqrt(3)",
        "lower_end_ratio_numeric": lo_root, "lower_end_ratio_simo_converted": lit_lo,
        "lower_end_m3_total_mass_1": m3_tot1(lo_root), "lower_end_m3_simo": SIMO_M3_MIN,
        "lower_end_dnu_numeric": dnu(lo_root), "lower_end_dnu_simo": -2.32e-5,
        "upper_end_ratio_last_converged_stable": m3, "upper_end_rho_slow_at_last_point": last_rho,
        "upper_end_ratio_sqrt_fit": fold_fit, "upper_end_ratio_simo_converted": lit_hi,
        "upper_end_dnu_last_converged": dnu(m3),
        "upper_end_dnu_sqrt_fit": dnu(fold_fit) if fold_fit else None, "upper_end_dnu_simo": 0.77e-5,
        "window_width_ratio_numeric": (fold_fit or m3) - lo_root,
        "table": table,
    }
    # Simo quotes dnu to 3 and 2 significant digits; accept one unit of the last quoted digit
    check("lower end of the stable mass window agrees with Simo (dnu_- = -2.32e-5, 3 digits)",
          lo_root is not None and abs(dnu(lo_root) + 2.32e-5) < 1.0e-7,
          "computed dnu = %.4e, difference %.1e" % (dnu(lo_root), dnu(lo_root) + 2.32e-5))
    up = fold_fit or m3
    check("upper end of the stable mass window agrees with Simo (dnu_+ = 0.77e-5, 2 digits)",
          abs(dnu(up) - 0.77e-5) < 1.5e-7,
          "computed dnu = %.4e, difference %.1e" % (dnu(up), dnu(up) - 0.77e-5))


# =============================================================================================
def section_g(recs, cache):
    print("\nG. hierarchical orbits (circular binary + distant third body)")
    for rec in recs:
        g = rec["given"]
        if g.get("family") != "hierarchical_circular":
            continue
        res, mults, mred = cache[rec["id"]]
        raw = gen.hierarchical(rec["masses"], g["a_in"], g["a_out"], g["retrograde"], refine=False)
        z0 = flow.flatten(raw["q0"], raw["v0"])
        zt = flow.propagate(raw["masses"], z0, raw["period"])
        cp, cv = flow.closure(z0, zt, raw["relative_rotation"])
        nus = flow.stability_angles(mults) if res["class"] == "EE" else None
        row = {"id": rec["id"], "class": res["class"],
               "closure_refined": max(res["closure_position"], res["closure_velocity"]),
               "closure_two_body_estimate": max(cp, cv),
               "period_refined": rec["period"], "period_two_body": raw["period"],
               "rotation_refined": rec["relative_rotation"], "rotation_two_body": raw["relative_rotation"],
               "max_abs_multiplier_minus_1": float(np.max(np.abs(np.abs(mults) - 1.0))),
               "rotation_numbers": nus, "multipliers": res["multipliers"]}
        OUT["G_hierarchical"].append(row)
        print("   %-36s closure refined %.1e (two-body estimate %.1e)  class %s  nu=%s" % (
            rec["id"], row["closure_refined"], row["closure_two_body_estimate"], res["class"],
            None if nus is None else ["%.6f" % v for v in nus]))
        check("hierarchical stable " + rec["id"], res["class"] == "EE"
              and row["max_abs_multiplier_minus_1"] < 1e-8,
              "max||mu|-1|=%.1e" % row["max_abs_multiplier_minus_1"])


# =============================================================================================
def main():
    t0 = time.time()
    import heyoka
    import scipy

    OUT["meta"] = {"python": sys.version.split()[0], "heyoka": heyoka.__version__,
                   "numpy": np.__version__, "scipy": scipy.__version__,
                   "tolerance": flow.TOL, "precision": "double",
                   "quick": QUICK, "argv": sys.argv[1:]}
    print("benchmarks validation; heyoka %s, numpy %s, scipy %s, tol %.0e" % (
        heyoka.__version__, np.__version__, scipy.__version__, flow.TOL))
    recs = gen.load()
    # A0: variational equations against central finite differences of the flow
    r0 = recs[0]
    z0 = flow.flatten(r0["q0"], r0["v0"])
    _, phi = flow.monodromy(r0["masses"], z0, r0["period"])
    fd = np.empty((12, 12))
    h = 1e-6
    for k in range(12):
        dz = np.zeros(12)
        dz[k] = h
        fd[:, k] = (flow.propagate(r0["masses"], z0 + dz, r0["period"])
                    - flow.propagate(r0["masses"], z0 - dz, r0["period"])) / (2 * h)
    fd_err = float(np.max(np.abs(fd - phi)) / np.max(np.abs(phi)))
    print("\nA0. variational equations against finite differences (%s)" % r0["id"])
    check("monodromy matrix equals finite-difference Jacobian", fd_err < 1e-7,
          "max relative difference %.1e" % fd_err)
    OUT["meta"]["finite_difference_check"] = {"id": r0["id"], "step": h, "max_relative_difference": fd_err}
    cache = section_a(recs)
    section_b(recs, cache)
    section_c()
    section_d(recs, cache)
    section_e(recs, cache)
    section_f(cache)
    if not any(r["id"] == "bench-figure8-refined" for r in recs):
        # first run: the refined file was just written; validate that record as well
        recs = gen.load()
        rec = next(r for r in recs if r["id"] == "bench-figure8-refined")
        print("\nA (addendum). refined figure-eight record")
        cache.update(section_a([rec]))
    section_g(recs, cache)

    OUT["meta"]["seconds"] = time.time() - t0
    OUT["meta"]["n_records"] = len(recs)
    OUT["meta"]["failures"] = FAIL
    with open(os.path.join(_HERE, "validation.json"), "w") as fh:
        json.dump(OUT, fh, indent=1, default=lambda o: o.tolist() if hasattr(o, "tolist") else str(o))
    with open(os.path.join(_HERE, "benchmarks.json"), "w") as fh:
        json.dump(recs, fh, indent=1)
    print("\n%d records; %d failed checks; %.1f s; wrote validation.json and benchmarks.json" % (
        len(recs), len(FAIL), time.time() - t0))
    for f in FAIL:
        print("   FAILED: " + f)
    return 1 if FAIL else 0


if __name__ == "__main__":
    sys.exit(main())
