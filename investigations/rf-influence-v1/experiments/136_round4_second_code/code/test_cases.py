#!/usr/bin/env python
"""Branches of section 4.2 run with made-up or altered inputs.

    python -B test_cases.py dev_prep.jsonl > case_tests.txt

The base row is devH#008 (orbit B of the text).  Each test alters a copy of it
and prints what the second code returns.  The script stops with an error if a
branch does not give what the text says.

Written 27 December 2026 by an AI research agent (label "second-code").

Version of 27 December 2026 for r4second 1.2 (label "second-code-amend"): the
branches that amendment 1 of the text settles are added at the end (function
amended).  Where a branch cannot be reached with a made-up row, one function
of the second code is replaced for the test by a made-up one; each such test
says so in its name ("replaced").
"""
import contextlib
import copy
import json
import math
import sys

import numpy as np

import r4second as r

ONE = (("s1", "text", 1),)          # the registered cloud only, to save time


def run(row, clouds=ONE):
    return r.predict(row, clouds=clouds, with_k_check=False)


def show(name, res, keys=("status", "case", "note")):
    print("%-58s %s" % (name, "; ".join("%s=%s" % (k, r.fmt(res[k])) for k in keys)))


def cells_differ(res, ref, leave=()):
    """Columns (CPU columns apart) whose cell differs as text."""
    return [c for c in r.columns() if not c.startswith("cpu_") and c not in leave
            and r.fmt(res[c]) != r.fmt(ref[c])]


@contextlib.contextmanager
def replaced(name, func):
    """One function of the second code replaced for the length of a test."""
    old = getattr(r, name)
    setattr(r, name, func)
    try:
        yield old
    finally:
        setattr(r, name, old)


def circular_lagrange_row():
    """A made-up row: a circular Lagrange solution (a relative equilibrium)
    with one heavy and two light bodies, one revolution, with the angles of
    two eigenvalues of its own return map as stored angles, so that case 4
    does not apply and the rank rule of step R4-5 is reached."""
    m = np.array([0.98, 0.012, 0.008])
    M = float(m.sum())
    q = np.array([[0.0, 0.0], [1.0, 0.0], [0.5, math.sqrt(3.0) / 2.0]])
    q = q - (m[:, None] * q).sum(axis=0) / M
    om = math.sqrt(M)                                   # side 1, G = 1
    v = np.stack([-om * q[:, 1], om * q[:, 0]], axis=1)
    x0 = np.concatenate([q.ravel(), v.ravel()])
    T = 2.0 * math.pi / om
    ell = math.sqrt(float(np.sum(m * np.sum(q * q, axis=1))) / M)
    u = math.sqrt(float(np.sum(m * np.sum(v * v, axis=1))) / M)
    _, Phi, _ = r.integrate_flow(m, x0, np.array([0.0, T]))
    lam = np.linalg.eigvals(Phi[1])
    ang = sorted(set(round(float(np.angle(z)) / (2 * math.pi), 12) for z in lam
                     if abs(abs(z) - 1.0) < 1e-6 and z.imag > 1e-3))
    assert len(ang) >= 2, ang
    return dict(id="made-up circular Lagrange", K=1, m=[0, 0],
                orb=dict(masses=m.tolist(), state0=x0.tolist(), period=T, relative_rotation=0.0,
                         ell=ell, u=u),
                twist=dict(omega=[ang[0], ang[1]], sigma=[-1, -1],
                           tau=[[1.0, 0.0], [0.0, 1.0]], action_unit=1.0))


def amended(base, ref):
    """Branches that amendment 1 of the text settles (marks [A1.n])."""
    print("")
    print("--- amendment 1 of the text ---")
    RETURNED = ("rho_S2", "kappa_exact")

    def alter(f):
        o = copy.deepcopy(base)
        f(o)
        return o

    def expect_abstain(name, o, case, rho_s2_returned, **kw):
        res = run(o, **kw)
        show(name, res, ("status", "case", "rho_S2", "kappa_exact"))
        assert res["status"] == "abstain" and res["case"] == case, (res["status"], res["case"])
        assert all(res[c] is None for c in r.columns() if c.endswith("_s1") and not c.startswith("cpu_")
                   and c != "cloud_case_s1")
        if rho_s2_returned:
            assert all(res[c] == ref[c] for c in RETURNED)
        else:
            assert all(res[c] is None for c in RETURNED)
        return res

    # ---- [A1.4] twist.tau row by row, in two shapes
    t = [[0.3, -0.2], [0.1, -0.7]]                      # not symmetric, to see rows and columns
    a = run(alter(lambda o: o["twist"].__setitem__("tau", t)))
    b = run(alter(lambda o: o["twist"].__setitem__("tau", [0.3, -0.2, 0.1, -0.7])))
    c = run(alter(lambda o: o["twist"].__setitem__("tau", [0.3, 0.1, -0.2, -0.7])))
    show("[A1.4] tau as two rows (made-up, not symmetric)", a, ("status", "P_R_s1", "rho_S2"))
    show("[A1.4] the same tau as one list of four", b, ("status", "P_R_s1", "rho_S2"))
    print("%-58s cells that differ between the two shapes: %d; from the transposed list: %d" % (
        "", len(cells_differ(b, a)), len(cells_differ(c, a))))
    assert a["status"] == "radius" and not cells_differ(b, a) and cells_differ(c, a)
    for name, val in (("[A1.4] tau a list of three numbers", [0.3, -0.2, 0.1]),
                      ("[A1.4] tau four rows of one number", [[0.3], [-0.2], [0.1], [-0.7]]),
                      ("[A1.4] tau one row of four numbers", [[0.3, -0.2, 0.1, -0.7]]),
                      ("[A1.4] tau a row and two numbers", [[0.3, -0.2], 0.1, -0.7]),
                      ("[A1.4] tau one number", 0.3)):
        expect_abstain(name, alter(lambda o: o["twist"].__setitem__("tau", val)), 1, False)

    # ---- [A1.22] what a number is in the cases 1 to 3
    for name, f in (("[A1.22] a mass as the text of its number", lambda o: o["orb"]["masses"].__setitem__(0, str(o["orb"]["masses"][0]))),
                    ("[A1.22] orb.u is true", lambda o: o["orb"].__setitem__("u", True)),
                    ("[A1.22] a state entry is null", lambda o: o["orb"]["state0"].__setitem__(4, None)),
                    ("[A1.22] a list in the place of T", lambda o: o["orb"].__setitem__("period", [o["orb"]["period"]])),
                    ("[A1.22] four masses", lambda o: o["orb"]["masses"].append(0.1)),
                    ("[A1.22] the masses are one number", lambda o: o["orb"].__setitem__("masses", 1.0)),
                    ("[A1.22] T a whole number too large for a double", lambda o: o["orb"].__setitem__("period", 10 ** 400)),
                    ("[A1.22] sigma a list of three", lambda o: o["twist"].__setitem__("sigma", [1, -1, 1])),
                    ("[A1.22] sigma missing", lambda o: o["twist"].pop("sigma"))):
        expect_abstain(name, alter(f), 1, False)
    for name, val in (("[A1.22] the Krein signs as texts", ["1", "-1"]),
                      ("[A1.22] a Krein sign is true", [True, -1]),
                      ("[A1.22] a Krein sign is null", [1, None]),
                      ("[A1.22] a Krein sign is NaN", [1, float("nan")]),
                      ("[A1.22] a Krein sign is infinite", [float("inf"), -1]),
                      ("[A1.22] a Krein sign is a list", [[1], -1]),
                      ("[A1.22] a Krein sign too large for a double", [10 ** 400, -1])):
        expect_abstain(name, alter(lambda o: o["twist"].__setitem__("sigma", val)), 2, False)
    for name, f in (("[A1.22] K is the text '1'", lambda o: o.__setitem__("K", "1")),
                    ("[A1.22] K is true", lambda o: o.__setitem__("K", True)),
                    ("[A1.22] K is null", lambda o: o.__setitem__("K", None)),
                    ("[A1.22] K is NaN", lambda o: o.__setitem__("K", float("nan"))),
                    ("[A1.22] K is infinite", lambda o: o.__setitem__("K", float("inf"))),
                    ("[A1.22] K is a list", lambda o: o.__setitem__("K", [1])),
                    ("[A1.22] m is a list of one", lambda o: o.__setitem__("m", [0])),
                    ("[A1.22] m is a list of three", lambda o: o.__setitem__("m", [0, 0, 0])),
                    ("[A1.22] m is one number", lambda o: o.__setitem__("m", 0)),
                    ("[A1.22] m_1 is a text", lambda o: o.__setitem__("m", ["0", 0])),
                    ("[A1.22] m_2 is true", lambda o: o.__setitem__("m", [0, True])),
                    ("[A1.22] m_2 is NaN", lambda o: o.__setitem__("m", [0, float("nan")])),
                    ("[A1.6] the line holds no entry m", lambda o: o.pop("m"))):
        res = expect_abstain(name, alter(f), 3, True)
        assert res["K"] is None and res["m_1"] is None and res["m_2"] is None
    res = run(alter(lambda o: (o.__setitem__("K", 1.0), o.__setitem__("m", [0.0, -0.0]),
                               o["twist"].__setitem__("sigma", [1.0, -1.0]))))
    show("[A1.22] K, m and the signs as 1.0, [0.0, -0.0], [1.0, -1.0]", res, ("status", "case", "K", "m_1", "m_2", "P_R_s1"))
    print("%-58s cells that differ from the base row (CPU columns apart): %d" % ("", len(cells_differ(res, ref))))
    assert res["status"] == "radius" and not cells_differ(res, ref)

    # ---- [A1.16] a pair with d = 0 exactly is admissible for rho_S2
    r2, best = r.rho_s2([0.25, 0.37], [1, 1], [[1.0, 0.0], [0.0, 1.0]], 1.0)
    print("%-58s rho_S2=%s; pair k=(%d,%d), n_0=%d, mode %d, d=%s" % (
        "[A1.16] omega_1 = 0.25, rho_S2 alone", r.fmt(r2), best[1], best[2], best[3], best[4], r.fmt(best[5])))
    assert r2 == 0.0 and best[5] == 0.0

    # ---- [A1.18] the second cloud: no flag and no carrier of step R4-12
    two = (("s1", "text", 1), ("s2", "text", 2))
    full = run(base, clouds=two)
    not_formed = ["lambda_R_045", "lambda_R_055", "lambda_V_045", "lambda_V_055", "P_R_045", "P_R_055",
                  "ratio_R", "flag_ill_R", "P_V_045", "P_V_055", "ratio_V", "flag_ill_V", "carrier_R",
                  "carrier_class_R", "carrier_share_R", "flag_signdef_carrier", "carrier_V",
                  "carrier_class_V", "carrier_share_V"]
    returned = ["rho_geo", "rho_res", "E_perp", "P_R", "P_V", "flag_cap_R", "flag_cap_V"]
    show("[A1.18] base row, registered and second cloud", full,
         ("status", "rho_geo_s2", "rho_res_s2", "E_perp_s2", "P_R_s2", "P_V_s2", "flag_cap_R_s2", "flag_cap_V_s2",
          "flag_ill_R_s2", "carrier_R_s2", "flag_signdef_carrier_s2", "flag_ill_R_s1", "carrier_R_s1"))
    assert full["status"] == "radius" and not cells_differ(full, ref, leave=[c for c in r.columns() if c.endswith("_s2")])
    assert all(full[c + "_s2"] is None or full[c + "_s2"] == "" for c in not_formed)
    assert all(full[c + "_s2"] is not None for c in returned)
    assert all(full[c + "_s1"] is not None for c in not_formed)

    # ---- [A1.19], [A1.20] more than one case: the order 1, 2, 4, 8, 3, 9, 10, 15, 16
    expect_abstain("[A1.19] cases 1 and 2 (ell missing, a sign 0)",
                   alter(lambda o: (o["orb"].pop("ell"), o["twist"]["sigma"].__setitem__(0, 0))), 1, False)
    expect_abstain("[A1.19] cases 2 and 4 (A_u = 0, omega_1 moved)",
                   alter(lambda o: (o["twist"].__setitem__("action_unit", 0.0),
                                    o["twist"]["omega"].__setitem__(0, o["twist"]["omega"][0] + 0.001))), 2, False)
    expect_abstain("[A1.19] cases 2 and 3 (a sign 0, K null)",
                   alter(lambda o: (o["twist"]["sigma"].__setitem__(0, 0), o.__setitem__("K", None))), 2, False)
    expect_abstain("[A1.19] cases 4 and 3 (omega_1 moved, K null)",
                   alter(lambda o: (o.__setitem__("K", None),
                                    o["twist"]["omega"].__setitem__(0, o["twist"]["omega"][0] + 0.001))), 4, False)

    # case 8 through the whole prediction, and before case 3
    circ = circular_lagrange_row()
    res = run(circ)
    show("case 8: made-up circular Lagrange row, whole prediction", res, ("status", "case", "eig_miss", "rho_S2", "note"))
    assert res["status"] == "abstain" and res["case"] == 8 and res["rho_S2"] is None and res["kappa_exact"] is None
    o = copy.deepcopy(circ)
    o["K"] = None
    res = run(o)
    show("[A1.19] cases 8 and 3 (the same row, K null)", res, ("status", "case"))
    assert res["status"] == "abstain" and res["case"] == 8
    o = copy.deepcopy(circ)
    o["twist"]["omega"][0] += 0.001
    res = run(o)
    show("[A1.19] cases 4 and 8 (the same row, omega_1 moved)", res, ("status", "case"))
    assert res["status"] == "abstain" and res["case"] == 4

    real_ms = r.mode_squares
    real_lines = r.resonance_lines
    real_shape = r.shape_points
    real_exc = r.excursions
    real_flow = r.integrate_flow

    def no_direction(seeds):
        def f(geo, kind, seed, n_dir=r.N_DIR, chunk=64):
            if kind == "text" and seed in seeds:
                # a projector of 0 at one phase: the projection of every ray of
                # that phase has the length 0, found by the code's own test
                g2 = dict(geo)
                g2["Pi"] = geo["Pi"].copy()
                g2["Pi"][7] = 0.0
                return real_ms(g2, kind, seed, n_dir, chunk)
            return real_ms(geo, kind, seed, n_dir, chunk)
        return f

    def on_a_line(*a, **k):
        lines, on = real_lines(*a, **k)
        return lines, on + 1

    def no_shape_point(X, Phi, v, masses, ell):
        pts, n_turn, detail = real_shape(X, Phi, v, masses, ell)
        return np.zeros((0, 2)), X.shape[0], detail

    def zero_excursion(calls):
        count = [0]

        def f(s1, s2, V, ang):
            count[0] += 1
            E = real_exc(s1, s2, V, ang)
            return np.zeros_like(E) if count[0] in calls else E
        return f

    with replaced("mode_squares", no_direction((1, 2))):
        expect_abstain("case 9 (rays replaced: projector 0 at one phase)", base, 9, True)
        expect_abstain("[A1.19] cases 3 and 9 (K null; rays replaced)", alter(lambda o: o.__setitem__("K", None)), 3, True)
        with replaced("resonance_lines", on_a_line):
            expect_abstain("[A1.19] cases 9 and 10 (rays and lines replaced)", base, 9, True)
        with replaced("shape_points", no_shape_point):
            expect_abstain("[A1.19] cases 9 and 15 (rays and shape points replaced)", base, 9, True)
    with replaced("resonance_lines", on_a_line):
        res = expect_abstain("case 10 (lines replaced: one pair reported skipped)", base, 10, True)
        expect_abstain("[A1.19] cases 3 and 10 (K null; lines replaced)", alter(lambda o: o.__setitem__("K", None)), 3, True)
        with replaced("shape_points", no_shape_point):
            expect_abstain("[A1.19] cases 10 and 15 (lines and shape points replaced)", base, 10, True)
        with replaced("excursions", zero_excursion((1,))):
            expect_abstain("[A1.19] cases 10 and 16 (lines and excursions replaced)", base, 10, True)
    with replaced("shape_points", no_shape_point):
        expect_abstain("case 15 (shape points replaced: none)", base, 15, True)
        expect_abstain("[A1.19] cases 3 and 15 (K null; shape points replaced)", alter(lambda o: o.__setitem__("K", None)), 3, True)
    with replaced("excursions", zero_excursion((1,))):
        expect_abstain("case 16 (excursions of the registered cloud replaced by 0)", base, 16, True)
    with replaced("excursions", zero_excursion((1,))):
        res = expect_abstain("case 16, the second cloud asked for as well", base, 16, True, clouds=two)
        assert all(res[c] is None for c in r.columns() if c.endswith("_s2") and c != "cpu_s2")

    # ---- case 22: the second cloud has a ray without a direction
    with replaced("mode_squares", no_direction((2,))):
        res = run(base, clouds=two)
    show("case 22 (rays of the second cloud replaced)", res, ("status", "case", "P_R_s1", "P_V_s1", "rho_geo_s2", "rho_res_s2", "P_R_s2", "cloud_case_s2"))
    assert res["status"] == "radius" and res["cloud_case_s2"] == 9
    assert not cells_differ(res, full, leave=[c for c in r.columns() if c.endswith("_s2")])
    assert all(res[c] is None for c in r.columns() if c.endswith("_s2") and c not in ("cloud_case_s2", "cpu_s2"))

    # ---- [A1.24] the second cloud without E_perp keeps its two base radii
    with replaced("excursions", zero_excursion((2,))):
        res = run(base, clouds=two)
    show("[A1.24] excursions of the second cloud replaced by 0", res,
         ("status", "case", "P_R_s1", "rho_geo_s2", "rho_res_s2", "E_perp_s2", "cap_s2", "P_R_s2", "P_V_s2",
          "flag_cap_R_s2", "flag_cap_V_s2", "cloud_case_s2"))
    assert res["status"] == "radius" and res["cloud_case_s2"] == 16
    assert not cells_differ(res, full, leave=[c for c in r.columns() if c.endswith("_s2")])
    assert res["rho_geo_s2"] == full["rho_geo_s2"] and res["rho_res_s2"] == full["rho_res_s2"]
    assert all(res[c + "_s2"] is None for c in ("E_perp", "E_perp_045", "E_perp_055", "cap", "P_R", "P_V",
                                                "flag_cap_R", "flag_cap_V"))

    # ---- [A1.23] a state that is not finite at a phase, in an integration that returned
    def nan_state(masses, x0, times):
        X, Phi, nst = real_flow(masses, x0, times)
        X = X.copy()
        X[11, 3] = float("nan")
        return X, Phi, nst

    def inf_flow(masses, x0, times):
        X, Phi, nst = real_flow(masses, x0, times)
        Phi = Phi.copy()
        Phi[11, 3, :] = float("inf")
        return X, Phi, nst

    for name, f in (("[A1.23] a state not finite at a phase (integration replaced)", nan_state),
                    ("[A1.23] a flow matrix not finite at a phase (replaced)", inf_flow)):
        with replaced("integrate_flow", f):
            expect_abstain(name, base, r.NONFINITE, False)
            expect_abstain(name[:7] + " and case 4 (omega_1 moved)",
                           alter(lambda o: o["twist"]["omega"].__setitem__(0, o["twist"]["omega"][0] + 0.001)),
                           r.NONFINITE, False)
            expect_abstain(name[:7] + " and case 2 (a sign 0)",
                           alter(lambda o: o["twist"]["sigma"].__setitem__(0, 0)), 2, False)

    # ---- [A1.20] "prediction failed" returns no result; an error raised before
    # the point at which an abstention would be decided
    def only(res):
        return [c for c in r.columns() if res[c] is not None and c not in ("id", "status", "case", "note", "cpu_total")]

    o = alter(lambda o: o["orb"]["state0"].__setitem__(slice(2, 4), o["orb"]["state0"][0:2]))
    res = run(o)
    show("case 24: two bodies at one place", res)
    assert res["status"] == "failed" and res["case"] == 24 and not only(res)
    o["K"] = None
    res = run(o)
    show("[A1.20] case 24 and case 3 (the same row, K null)", res)
    assert res["status"] == "failed" and res["case"] == 24 and not only(res)

    def late_error(rays, shp, inp, lines, role="registered", keep=False):
        if role == "second":
            raise FloatingPointError("made-up error in the second cloud")
        return real_cv(rays, shp, inp, lines, role, keep)

    real_cv = r.cloud_values
    with replaced("cloud_values", late_error):
        res = run(base, clouds=two)
    show("[A1.20] an error after the registered cloud (replaced)", res)
    assert res["status"] == "failed" and res["case"] == 24 and not only(res)

    # case 6: Omega(Re v, Im v) = 0.  The stored rotation replaced by 0; whether
    # the chosen eigenvector is then real depends on the orbit, so the outcome
    # is printed and the test asserts only that no radius is returned.
    res = run(alter(lambda o: o["orb"].__setitem__("relative_rotation", 0.0)))
    show("case 6 or 4: base row with a rotation of 0", res)
    assert res["status"] in ("failed", "abstain") and res["P_R_s1"] is None

    def real_vectors(n, v):
        # numpy.linalg.eig replaced: the eigenvectors made real
        lam, vec = real_eig(n)
        return lam, vec.real.astype(complex)

    real_eig = np.linalg.eig
    np.linalg.eig = lambda n: real_vectors(n, None)
    try:
        res = run(base)
    finally:
        np.linalg.eig = real_eig
    show("case 6 (eigenvectors replaced by their real parts)", res)
    assert res["status"] == "failed" and res["case"] == 6 and not only(res)

    # ---- [A1.7] the check on K changes no status
    def k_error(inp):
        raise RuntimeError("made-up error in the check on K")

    with replaced("k_from_text", k_error):
        res = r.predict(base, clouds=ONE, with_k_check=True)
    show("[A1.7] an error inside the check on K (replaced)", res, ("status", "case", "K_text_check", "P_R_s1"))
    assert res["status"] == "radius" and res["K_text_check"] is None and not cells_differ(res, ref)
    res = r.predict(alter(lambda o: o.__setitem__("K", 3)), clouds=ONE, with_k_check=True)
    show("[A1.7] K = 3 handed over for a record with K_text_check 1", res, ("status", "case", "K", "K_text_check", "n_lines"))
    assert res["status"] == "radius" and res["K"] == 3 and res["K_text_check"] == 1

    # ---- the cloud of own directions changes no status
    def own_error(geo, kind, seed, n_dir=r.N_DIR, chunk=64):
        if kind == "own":
            raise RuntimeError("made-up error in the cloud of own directions")
        return real_ms(geo, kind, seed, n_dir, chunk)

    with replaced("mode_squares", own_error):
        res = run(base, clouds=(("s1", "text", 1), ("own", "own", r.OWN_SEED)))
    show("an error in the cloud of own directions (replaced)", res, ("status", "case", "P_R_s1", "P_R_own", "cloud_case_own"))
    assert res["status"] == "radius" and res["cloud_case_own"] == 24 and res["P_R_own"] is None
    assert not cells_differ(res, ref, leave=[c for c in r.columns() if c.endswith("_own")])
    print("all branches of amendment 1 gave what the amended text says")


def main():
    base = None
    for ln in open(sys.argv[1]):
        o = json.loads(ln)
        if o["id"] == "devH#008":
            base = o
    ref = run(base)
    show("base row", ref, ("status", "case", "P_R_s1", "P_V_s1", "rho_S2"))
    assert ref["status"] == "radius"

    # ---- case 1
    for name, f in (("case 1: orb.ell missing", lambda o: o["orb"].pop("ell")),
                    ("case 1: twist.tau missing", lambda o: o["twist"].pop("tau")),
                    ("case 1: a mass is NaN", lambda o: o["orb"]["masses"].__setitem__(1, float("nan"))),
                    ("case 1: a state entry is infinite", lambda o: o["orb"]["state0"].__setitem__(3, float("inf"))),
                    ("case 1: T = 0", lambda o: o["orb"].__setitem__("period", 0.0)),
                    ("case 1: a mass is negative", lambda o: o["orb"]["masses"].__setitem__(0, -1.0)),
                    ("case 1: u is negative", lambda o: o["orb"].__setitem__("u", -0.5)),
                    ("case 1: an angle is a text", lambda o: o["twist"]["omega"].__setitem__(0, "x")),
                    ("case 1: A_u is NaN", lambda o: o["twist"].__setitem__("action_unit", float("nan")))):
        o = copy.deepcopy(base)
        f(o)
        res = run(o)
        show(name, res)
        assert res["status"] == "abstain" and res["case"] == 1 and res["P_R_s1"] is None

    # ---- case 2
    for name, f in (("case 2: a Krein sign is 0", lambda o: o["twist"]["sigma"].__setitem__(0, 0)),
                    ("case 2: a Krein sign is 2", lambda o: o["twist"]["sigma"].__setitem__(1, 2)),
                    ("case 2: A_u = 0", lambda o: o["twist"].__setitem__("action_unit", 0.0)),
                    ("case 2: A_u negative", lambda o: o["twist"].__setitem__("action_unit", -1.0))):
        o = copy.deepcopy(base)
        f(o)
        res = run(o)
        show(name, res)
        assert res["status"] == "abstain" and res["case"] == 2 and res["P_R_s1"] is None

    # ---- case 3: rho_S2 and kappa_exact are still computed
    for name, f in (("case 3: K missing", lambda o: o.pop("K")),
                    ("case 3: K = 0", lambda o: o.__setitem__("K", 0)),
                    ("case 3: K = 1.5", lambda o: o.__setitem__("K", 1.5)),
                    ("case 3: m = None", lambda o: o.__setitem__("m", None)),
                    ("case 3: m_2 = 0.5", lambda o: o.__setitem__("m", [0, 0.5]))):
        o = copy.deepcopy(base)
        f(o)
        res = run(o)
        show(name, res, ("status", "case", "rho_S2", "kappa_exact"))
        assert res["status"] == "abstain" and res["case"] == 3 and res["P_R_s1"] is None
        assert res["rho_S2"] == ref["rho_S2"] and res["kappa_exact"] == ref["kappa_exact"]

    # ---- case 4
    o = copy.deepcopy(base)
    o["twist"]["omega"][0] += 0.001
    res = run(o)
    show("case 4: omega_1 moved by 0.001 turns", res, ("status", "case", "eig_miss"))
    assert res["status"] == "abstain" and res["case"] == 4
    o = copy.deepcopy(base)
    o["twist"]["omega"][0] += 1e-6
    res = run(o)
    show("no case 4: omega_1 moved by 1e-6 turns", res, ("status", "case", "eig_miss"))
    assert res["status"] == "radius"

    # ---- case 7: flag, no abstention
    o = copy.deepcopy(base)
    o["twist"]["sigma"] = [-1, -1]
    res = run(o)
    show("case 7: stored sign of mode 1 reversed", res, ("status", "case", "flag_krein_differs", "krein_map_1", "krein_map_2", "P_R_s1"))
    assert res["status"] == "radius" and res["flag_krein_differs"] == 1

    # ---- case 8: a relative equilibrium (three equal masses on a circle), projector alone
    m = np.array([1.0, 1.0, 1.0])
    ang = np.array([0.0, 2 * math.pi / 3, 4 * math.pi / 3])
    om = math.sqrt(1.0 / math.sqrt(3.0))
    X = np.zeros((1, 12))
    for b in range(3):
        X[0, 2 * b] = math.cos(ang[b])
        X[0, 2 * b + 1] = math.sin(ang[b])
        X[0, 6 + 2 * b] = -om * math.sin(ang[b])
        X[0, 7 + 2 * b] = om * math.cos(ang[b])
    try:
        r.projectors(X, m, r.w_diagonal(m, 1.0, om))
        raise SystemExit("case 8 not raised")
    except r.Abstain as ab:
        print("%-58s case=%d; %s" % ("case 8: circular Lagrange solution, projector alone", ab.case, ab.why))
        assert ab.case == 8

    # ---- case 10: the list of lines alone
    lines, on = r.resonance_lines([0.25, 0.37], 1, (0, 0), [1, 1], [[1.0, 0.0], [0.0, 1.0]], 1.0)
    print("%-58s pairs skipped=%d; lines=%d" % ("case 10: omega_1 = 0.25, list of lines alone", on, len(lines)))
    assert on == 1 and all(not (ln["k1"] == 4 and ln["k2"] == 0 and ln["n"] == 1) for ln in lines)

    # ---- cases 12 and 19: no ray with a positive level (twist set to 0)
    o = copy.deepcopy(base)
    o["twist"]["tau"] = [[0.0, 0.0], [0.0, 0.0]]
    res = run(o)
    show("cases 12, 19: tau = 0", res, ("status", "case", "rho_geo_s1", "rho_res_s1", "cap_s1", "P_R_s1", "P_V_s1",
                                        "flag_cap_R_s1", "flag_cap_V_s1", "flag_noline_R_s1", "flag_noline_V_s1",
                                        "flag_signdef_carrier_s1", "rho_S2"))
    assert res["status"] == "radius" and math.isinf(res["rho_geo_s1"]) and res["P_R_s1"] == res["cap_s1"]
    assert res["flag_cap_R_s1"] == 1 and res["flag_cap_V_s1"] == 1 and res["flag_signdef_carrier_s1"] is None
    assert res["rho_S2"] is None                               # case 23: a = 0 for every pair

    # ---- case 13: an empty list for form V (not reachable through the list of lines)
    lev, arg = r.ray_levels(np.ones(5), np.ones(5), [], r.FRACTION_V, lambda ln: True)
    lam = r.level_rule(lev, np.ones(5) / 5)
    print("%-58s levels=%s; lambda=%s" % ("case 13: empty list of lines, levels alone", lev.tolist(), lam))
    assert all(x == -math.inf for x in lam)

    # ---- case 20 is met on the base row itself (form R of orbit B)
    show("case 20: base row", ref, ("flag_ill_R_s1", "ratio_R_s1", "flag_ill_V_s1", "ratio_V_s1"))
    assert ref["flag_ill_R_s1"] == 1 and ref["flag_ill_V_s1"] == 0

    # ---- cases 14, 18, 21: the level rule and the carrier on made-up rays
    v = np.array([3.0, 5.0, 5.0, 1.0])
    w = np.array([0.25, 0.25, 0.25, 0.25])
    print("%-58s %s" % ("level rule: values 3, 5, 5, 1, equal weights", r.level_rule(v, w, (0.25, 0.5, 0.75, 1.0))))
    assert r.level_rule(v, w, (0.25, 0.5, 0.75, 1.0)) == [5.0, 5.0, 3.0, 1.0]

    # ---- twist.status is not read (section 2.1): whatever it holds, and when
    # it is absent, every cell but the CPU columns equals the unaltered row
    for name, f in (("twist.status 'failed': not read", lambda o: o["twist"].__setitem__("status", "failed")),
                    ("twist.status absent: not read", lambda o: o["twist"].pop("status")),
                    ("twist.status null: not read", lambda o: o["twist"].__setitem__("status", None)),
                    ("twist.status 7: not read", lambda o: o["twist"].__setitem__("status", 7))):
        o = copy.deepcopy(base)
        assert o["twist"]["status"] == "ok"
        f(o)
        res = run(o)
        differ = [c for c in r.columns() if not c.startswith("cpu_") and r.fmt(res[c]) != r.fmt(ref[c])]
        show(name, res, ("status", "case", "P_R_s1", "P_V_s1"))
        print("%-58s cells that differ from the base row (CPU columns apart): %d" % ("", len(differ)))
        assert res["status"] == "radius" and not differ

    # ---- case 24: two bodies at one place
    o = copy.deepcopy(base)
    o["orb"]["state0"][2:4] = o["orb"]["state0"][0:2]
    res = run(o)
    show("case 24: two bodies at one place", res)
    assert res["status"] == "failed" and res["case"] == 24
    print("all branches gave what the text says")

    amended(base, ref)


if __name__ == "__main__":
    main()
