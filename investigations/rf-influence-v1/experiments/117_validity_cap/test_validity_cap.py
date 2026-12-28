"""Tests of experiment 117 (DEVELOPMENT PHASE). Run from the campaign folder:
    .env/bin/python -B -m pytest experiments/117_validity_cap/test_validity_cap.py -q -p no:cacheprovider
Tests 1 to 14 need numpy and rfi.normal_form's synthetic maps only. Tests 15 to 18 read stored
development files; test 16 integrates one pilot orbit of the Lagrange family (never
a reserved test orbit).
"""
import json
import math
import pathlib
import sys

import numpy as np
import pytest

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.dont_write_bytecode = True
for p in (HERE, ROOT / "src"):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

import validity_cap as VC  # noqa: E402
from rfi import normal_form as nf  # noqa: E402

OUT = ROOT / "results" / "117_validity_cap"
OMEGA, SIGMA = [0.131, 0.287], [1, -1]
TAU = np.array([[0.7, -0.2], [-0.2, 0.4]])


def _jet(seed=3):
    return nf.synthetic_map_jet(OMEGA, SIGMA, TAU, seed=seed, strength=0.3)


# ---------------- 1. the normalising change of variables ----------------
def test_equals_the_campaign_normal_form():
    P1, P2, P3 = _jet()
    a = VC.normalising_map(P1, P2, P3, nf.JS_STD)
    b = nf.birkhoff(P1, P2, P3, nf.JS_STD)
    assert a["h2_max"] == pytest.approx(b["h2_max"], rel=1e-12)
    assert a["h3_max"] == pytest.approx(b["h3_max"], rel=1e-12)
    assert np.allclose(a["tau"], b["tau"], rtol=0, atol=1e-12)
    assert np.allclose(a["tau"], TAU, rtol=0, atol=1e-9)            # the map was built with this twist
    assert a["omega"] == pytest.approx(OMEGA, abs=1e-12) and a["sigma"] == SIGMA


def test_which_terms_are_removed():
    c = VC.normalising_map(*_jet(), nf.JS_STD)
    quad = [t for t in c["terms"] if t["degree"] == 2]
    cub = [t for t in c["terms"] if t["degree"] == 3]
    assert len(quad) == 40 and len(cub) == 72                       # 80 cubic monomials minus the 8 with k = 0
    assert {abs(t["k"][0]) + abs(t["k"][1]) for t in quad} == {1, 3}
    assert sorted(sum(1 for t in cub if abs(t["k"][0]) + abs(t["k"][1]) == o) for o in (2, 4)) == [28, 44]
    for t in c["terms"]:                                            # divisor = 2 |sin(pi k . omega)|
        assert t["divisor"] == pytest.approx(2 * abs(math.sin(math.pi * (t["k"][0] * OMEGA[0] + t["k"][1] * OMEGA[1]))), rel=1e-9)
    # the resonant entries of H3 are zero and nothing else is
    assert c["H3"][0, 0, 0, 1] == 0 and c["H3"][0, 0, 2, 3] == 0 and abs(c["H3"][0, 0, 0, 0]) > 0


def test_the_change_of_variables_removes_the_terms():
    """u = w + H2 ww + H3 www conjugates the map to its normal form up to order 3."""
    P1, P2, P3 = _jet()
    c = VC.normalising_map(P1, P2, P3, nf.JS_STD)
    V, lam = c["V"], c["lam"]
    Vi = np.linalg.inv(V)
    B = np.einsum("ca,aij,ik,jl->ckl", Vi, P2, V, V)
    C = np.einsum("ca,aijm,ik,jl,mn->ckln", Vi, P3, V, V, V)
    F = (np.diag(lam), B, C)
    Phi = (np.eye(4, dtype=complex), c["H2"], c["H3"])
    lhs = nf.compose(F, Phi)                                        # F o Phi
    # normal form N: w_c -> lam_c w_c + resonant cubic terms
    N3t = np.zeros((4, 4, 4, 4), dtype=complex)
    left = lhs[2] - nf.compose(Phi, (np.diag(lam), np.zeros((4, 4, 4), complex), N3t))[2]
    # what is left at order 3 must be resonant only
    import itertools
    worst = 0.0
    for comp in range(4):
        for idx in itertools.product(range(4), repeat=3):
            if VC._kvec(comp, idx) != [0, 0]:
                worst = max(worst, abs(left[(comp,) + idx]))
    assert worst < 1e-10 * c["h3_max"]
    q = lhs[1] - nf.compose(Phi, (np.diag(lam), np.zeros((4, 4, 4), complex), N3t))[1]
    assert np.abs(q).max() < 1e-10 * c["h2_max"]


def test_mode_phase_and_scale():
    P1, P2, P3 = _jet()
    a = VC.normalising_map(P1, P2, P3, nf.JS_STD)
    b = VC.normalising_map(P1, P2, P3, nf.JS_STD, mode_phase=(0.7, -2.1))
    assert b["h2_max"] == pytest.approx(a["h2_max"], rel=1e-11) and b["h3_max"] == pytest.approx(a["h3_max"], rel=1e-11)
    s = 3.0
    c = VC.normalising_map(P1, P2, P3, nf.JS_STD, mode_scale=(s, s))
    assert c["h2_max"] == pytest.approx(s * a["h2_max"], rel=1e-11) and c["h3_max"] == pytest.approx(s * s * a["h3_max"], rel=1e-11)
    # with kappa -> kappa / s^2 the distances do not change
    assert VC.N3(c["h3_max"], 2.0 / s ** 2) == pytest.approx(VC.N3(a["h3_max"], 2.0), rel=1e-11)
    assert VC.N2(c["h2_max"], 2.0 / s ** 2) == pytest.approx(VC.N2(a["h2_max"], 2.0), rel=1e-11)


def test_linear_symplectic_change_of_the_section_coordinates():
    from scipy.linalg import expm
    rng = np.random.default_rng(11)
    A = rng.standard_normal((4, 4))
    S = expm(nf.JS_STD @ (0.2 * (A + A.T)))
    Si = np.linalg.inv(S)
    z2, z3 = np.zeros((4, 4, 4)), np.zeros((4, 4, 4, 4))
    P = _jet()
    Q = nf.compose((Si, z2, z3), nf.compose(P, (S, z2, z3)))
    a, b = VC.normalising_map(*P, nf.JS_STD), VC.normalising_map(*Q, nf.JS_STD)
    assert b["h2_max"] == pytest.approx(a["h2_max"], rel=1e-9) and b["h3_max"] == pytest.approx(a["h3_max"], rel=1e-9)


def test_three_circuits_give_the_same_coefficients():
    """The map applied three times (a record of three circuits) has other angles and other small
    divisors, the same normalising change of variables, and three times the twist."""
    P = _jet()
    P3x = nf.compose(P, nf.compose(P, P))
    a, b = VC.normalising_map(*P, nf.JS_STD), VC.normalising_map(*P3x, nf.JS_STD)
    assert b["h2_max"] == pytest.approx(a["h2_max"], rel=1e-8) and b["h3_max"] == pytest.approx(a["h3_max"], rel=1e-8)
    # the modes may come in another order (3 omega mod 1): compare through the twist eigenvalues
    assert np.allclose(np.sort(np.linalg.eigvalsh(b["tau"])), np.sort(np.linalg.eigvalsh(3 * a["tau"])), rtol=1e-7, atol=1e-9)
    da = min(t["divisor"] for t in a["terms"])
    db = min(t["divisor"] for t in b["terms"])
    assert da != pytest.approx(db, rel=1e-3)


def test_a_nonlinear_change_of_chart_changes_the_coefficients():
    """The coefficients are not invariants of the map: a near-identity symplectic change of the
    section coordinates changes h2_max and h3_max and leaves the twist alone."""
    P = _jet()
    u2 = nf._random_symmetric(np.random.default_rng(5), 3, 0.3)
    fwd, back = nf._shear_q(u2, np.zeros((2, 2, 2, 2)), 1.0), nf._shear_q(u2, np.zeros((2, 2, 2, 2)), -1.0)
    Q = nf.compose(back, nf.compose(P, fwd))
    a, b = VC.normalising_map(*P, nf.JS_STD), VC.normalising_map(*Q, nf.JS_STD)
    assert np.allclose(a["tau"], b["tau"], rtol=0, atol=1e-9)
    assert abs(b["h2_max"] / a["h2_max"] - 1) > 1e-3


# ---------------- 2. the distances ----------------
def test_distances_and_score_S3():
    h2, h3, kap, U = 37.0, 720.0, 90.0, 5.5
    assert VC.N3(h3, kap) == pytest.approx(1 / math.sqrt(h3 * kap))
    assert VC.N2(h2, kap) == pytest.approx(1 / (h2 * math.sqrt(kap)))
    assert VC.N23(h2, h3, kap) == min(VC.N2(h2, kap), VC.N3(h3, kap))
    s3 = nf.scores({"omega": OMEGA, "status": "ok", "tau": TAU.tolist(), "sigma": SIGMA, "action_unit": U, "h2_max": h2, "h3_max": h3,
                    "tau_cond_inv": 0.5, "margin": 0.1})["S3_nf_radius"]
    assert VC.N23_from_S3(s3, U, kap) == pytest.approx(VC.N23(h2, h3, kap), rel=1e-12)


def test_undefined_distances():
    for bad in (None, math.nan, 0.0, -1.0, math.inf, "x"):
        assert math.isnan(VC.N3(bad, 2.0)) and math.isnan(VC.N3(5.0, bad))
        assert math.isnan(VC.N2(bad, 2.0)) and math.isnan(VC.N23(3.0, bad, 2.0))


def test_cloud_form():
    terms = VC.normalising_map(*_jet(), nf.JS_STD)["terms"]
    g = VC.cubic_power_table(terms)
    assert g.max() == pytest.approx(max(t["h"] for t in terms if t["degree"] == 3))
    a = np.array([[2.0, 0.0], [0.0, 3.0], [1.0, 1.0], [0.0, 0.0]])
    lv = VC.cubic_levels(g, a)
    assert lv[0] == pytest.approx(g[0] * 8 / 2) and lv[1] == pytest.approx(g[3] * 27 / 3) and lv[3] == 0.0
    assert lv[2] == pytest.approx(g.max() / math.sqrt(2))
    # mode projections that are the same at every phase: every ray is one of 128 directions
    rng = np.random.default_rng(1)
    c = np.broadcast_to(rng.standard_normal((2, 4)) + 1j * rng.standard_normal((2, 4)), (2048, 2, 4))
    w = np.full(2048, 1 / 2048)
    n = VC.N3_cloud(terms, c, w)
    aa, wt = VC.geo_cloud(c, w)
    assert n == pytest.approx(VC.level_at_half_weight(VC.cubic_levels(g, aa), wt) ** -0.5)
    assert VC.N3_cloud(terms, 2 * c, w) == pytest.approx(n / 2, rel=1e-12)          # degree 2 in the amplitudes


def test_orbit_level_forms():
    h = np.array([4.0] * 15 + [400.0])
    w = np.full(16, 1 / 16)
    ref = np.array([[2.0, -0.5], [-0.5, 1.0]])
    tau = np.tile(ref, (16, 1, 1))
    worst, typ, info = VC.N3_orbit_from_sections(h, w, 1.0, tau, ref)
    assert worst == pytest.approx(1 / 20) and typ == pytest.approx(1 / 2) and info["reliable"] == 16 and not info["report_apart"]
    w2 = np.array([0.02] * 15 + [0.7])
    assert VC.N3_orbit_from_sections(h, w2, 1.0, tau, ref)[1] == pytest.approx(1 / 20)      # the heavy section decides
    # a section whose twist is off by more than 1e-3 is left out
    bad = tau.copy(); bad[15, 0, 0] *= 1.01
    worst, typ, info = VC.N3_orbit_from_sections(h, w, 1.0, bad, ref)
    assert worst == pytest.approx(1 / 2) and info["reliable"] == 15
    ok = tau.copy(); ok[15, 0, 0] *= 1.0005
    assert VC.N3_orbit_from_sections(h, w, 1.0, ok, ref)[0] == pytest.approx(1 / 20)
    # stability angles of another orbit at one section
    om = np.tile([0.1, 0.3], (16, 1)); om[15, 0] += 1e-4
    assert VC.N3_orbit_from_sections(h, w, 1.0, tau, ref, om, [0.1, 0.3])[2]["reliable"] == 15
    # 4 to 7 reliable sections: value returned, reported apart; fewer than 4: undefined
    few = tau.copy(); few[5:] *= 2.0
    worst, typ, info = VC.N3_orbit_from_sections(h, w, 1.0, few, ref)
    assert worst == pytest.approx(1 / 2) and info["report_apart"] and info["reliable"] == 5
    few[3:] *= 2.0
    worst, typ, info = VC.N3_orbit_from_sections(h, w, 1.0, few, ref)
    assert math.isnan(worst) and math.isnan(typ) and info["reason"]
    assert math.isnan(VC.N3_orbit_from_sections(h[:8], w[:8], 1.0, tau[:8], ref)[0])        # not 16 sections
    assert math.isnan(VC.N3_orbit_from_sections(h, w, 0.0, tau, ref)[0])
    hb = h.copy(); hb[3] = math.nan
    assert VC.N3_orbit_from_sections(hb, w, 1.0, tau, ref)[2]["reliable"] == 15


def test_nearest_line_left_out():
    om = [0.48, 0.31]                                   # 2 omega_1 = 0.96: the line (2, 0, 1) is the nearest
    h = np.arange(1.0, 13.0)
    h[VC.K_CUB.index((2, 0))] = 500.0
    h[VC.K_CUB.index((4, 0))] = 300.0                   # (4, 0, 2) is the same line
    hx, info = VC.h3_off_nearest_line(h, om)
    assert info["nearest_vector"] == (2, 0) and set(info["left_out"]) == {(2, 0), (4, 0)}
    assert info["divisor"] == pytest.approx(2 * abs(math.sin(math.pi * 0.96)))
    assert hx == 12.0                                   # the largest of the others
    # a record of three circuits: the divisors are those of one circuit, phi = (k . omega + k . m) / 3
    om3 = [3 * 0.331 - 0, 3 * 0.37 - 1]                 # one circuit: (0.331, 0.37), m = (0, 1); record: (0.993, 0.11)
    hx1, i1 = VC.h3_off_nearest_line(h, [0.331, 0.37])
    hx3, i3 = VC.h3_off_nearest_line(h, om3, K=3, m=(0, 1))
    assert i3["nearest_vector"] == i1["nearest_vector"] and i3["divisor"] == pytest.approx(i1["divisor"]) and hx3 == hx1
    assert VC.h3_off_nearest_line(h, om3)[1]["nearest_vector"] != i1["nearest_vector"]     # the record's own angles mislead
    with pytest.raises(ValueError):
        VC.h3_off_nearest_line(h[:5], om)


def test_record_level_from_stored_fields():
    tw = {"status": "ok", "h2_max": 37.0, "h3_max": 720.0}
    n = VC.N_from_record(tw, 90.0)
    assert n["N3"] == pytest.approx(VC.N3(720.0, 90.0)) and n["N23"] == min(n["N2"], n["N3"])
    assert all(math.isnan(v) for v in VC.N_from_record({"status": "near_resonance", "h2_max": None, "h3_max": None}, 90.0).values())
    assert all(math.isnan(v) for v in VC.N_from_record(tw, None).values())


# ---------------- 3. the cap ----------------
def test_cap_ties_undefined_and_rule():
    assert VC.rho_capped(0.03, 0.001, 5.0) == pytest.approx(0.005)
    assert VC.rho_capped(0.001, 0.001, 5.0) == 0.001
    assert VC.rho_capped(0.005, 0.001, 5.0) == pytest.approx(0.005)                 # tie: the common value
    assert not VC.cap_binds(5.0 * 0.001, 0.001, 5.0)                                 # a tie does not count as binding
    assert VC.cap_binds(0.03, 0.001, 5.0) and not VC.cap_binds(0.001, 0.001, 5.0)
    for r, n in ((math.nan, 0.001), (None, 0.001), (0.01, math.nan), (0.01, 0.0), (0.01, -3.0), (0.01, math.inf), (-0.01, 0.001), (0.01, None)):
        assert math.isnan(VC.rho_capped(r, n, 5.0))
    assert VC.rho_capped(math.inf, 0.001, 5.0) == pytest.approx(0.005)              # "no limit found": the cap gives the radius
    for bad in (0.0, -1.0, math.nan, math.inf):
        with pytest.raises(ValueError):
            VC.rho_capped(0.01, 0.001, bad)
    assert VC.predict_regular(0.004, 0.03, 0.001, 5.0) is True
    assert VC.predict_regular(0.005, 0.03, 0.001, 5.0) is True                       # tie counts as regular
    assert VC.predict_regular(0.006, 0.03, 0.001, 5.0) is False
    assert VC.predict_regular(1e-9, 0.03, 0.001, 5.0, linearly_stable=False) is False
    assert VC.predict_regular(1e-3, math.nan, 0.001, 5.0) is None
    assert VC.predict_regular(1e-3, 0.03, 0.001, 5.0, in_scope=False) is None


# ---------------- 4. stored development files ----------------
needs_results = pytest.mark.skipif(not (OUT / "orbit_table.csv").exists(), reason="results of experiment 117 not present")


@needs_results
def test_table_reproduces_the_stored_values():
    import pandas as pd
    t = pd.read_csv(OUT / "orbit_table.csv")
    assert len(t) == 362 and t.groupby("set").size().to_dict() == {"R2b": 38, "R3": 48, "R4": 48, "lagrange": 55, "opened": 141, "pilot2": 32}
    assert np.allclose(t.h3_rec_again, t.h3_rec, rtol=1e-6) and np.allclose(t.h2_rec_again, t.h2_rec, rtol=1e-6)
    for _, r in t.sample(20, random_state=1).iterrows():
        assert VC.N3(r.h3_rec, r.kappa_exact) == pytest.approx(r.N3, rel=1e-12)
        assert VC.N23(r.h2_rec, r.h3_rec, r.kappa_exact) == pytest.approx(r.N23, rel=1e-12)
        assert math.isnan(r.N3_worst) or r.N3_worst <= r.N3_typ * (1 + 1e-12)
    assert t[["N3", "N2", "N23", "N3c"]].notna().all().all()
    und = t[t.N3_worst.isna()]                           # undefined: fewer than 4 reliable sections
    assert len(und) == 1 and set(und["set"]) == {"R2b"} and int(und.reliable_norm.iloc[0]) < VC.MIN_RELIABLE
    assert int(t.report_apart.sum()) == 5 and set(t[t.report_apart]["set"]) == {"opened"}
    ok = t[t.N3_worst.notna()]
    assert (ok.N3x_worst >= ok.N3_worst * (1 - 1e-12)).all() and (ok.N3x_typ >= ok.N3_typ * (1 - 1e-12)).all()


@needs_results
def test_chart_of_the_neighbour_draw_on_a_pilot_orbit():
    """One pilot orbit of the Lagrange family: the chart of the neighbour draw gives the same twist
    as the default chart, and coefficients that do not change when the bodies are renumbered; the
    default chart's coefficients do change."""
    import c_lib as CL
    p = next(q for q in CL.V.read_jsonl(CL.V.R111 / "pilot_prep.jsonl") if q["id"] == "lag111-P1")
    g = p["given"]
    CL.V.assert_lagrange_allowed(p["id"], (g["beta"], g["q_m3_over_m2"], g["eccentricity"]))
    wk, orb = p["work"], p["orb"]
    a = {ch: VC.normalising_map(j["P1"], j["P2"], j["P3"], j["JS"]) for ch, j in CL.jets_at(wk, orb).items()}
    assert np.allclose(a["norm"]["tau"], a["default"]["tau"], rtol=1e-4)
    assert a["default"]["h3_max"] == pytest.approx(p["twist"]["h3_max"], rel=1e-6)
    perm = [2, 0, 1]
    w2 = dict(wk, q0=[wk["q0"][i] for i in perm], v0=[wk["v0"][i] for i in perm], masses=[wk["masses"][i] for i in perm])
    b = {ch: VC.normalising_map(j["P1"], j["P2"], j["P3"], j["JS"]) for ch, j in CL.jets_at(w2, orb).items()}
    assert b["norm"]["h3_max"] == pytest.approx(a["norm"]["h3_max"], rel=1e-5)
    assert b["norm"]["h2_max"] == pytest.approx(a["norm"]["h2_max"], rel=1e-5)
    assert abs(b["default"]["h3_max"] / a["default"]["h3_max"] - 1) > 0.5
    # the section of this chart is the space in which rfi.neighbourhood draws the neighbours
    from rfi import neighbourhood as nb
    x0, T_, th_, _ = CL.base_point(wk)
    fr = CL.make_norm_frame(x0, wk["masses"], orb["ell"], orb["u"])
    B = nb.normal_basis(nf.from_reduced(x0, wk["masses"]), np.asarray(wk["masses"], float), 2, orb["ell"], orb["u"])
    Wi = np.column_stack([nf.from_reduced_tangent(fr.W[:, i], wk["masses"]) for i in range(4)])
    resid = Wi - B @ np.linalg.lstsq(B, Wi, rcond=None)[0]
    assert B.shape == (12, 4) and np.abs(resid).max() < 1e-9 * np.abs(Wi).max()
    assert bool(CL.jets_at(wk, orb)["norm"]["form_is_constant"])
    # the orbit-level forms from the record equal the table of step 3
    import pandas as pd
    t = pd.read_csv(OUT / "orbit_table.csv").set_index("id").loc[p["id"]]
    worst, typ, info = VC.N3_orbit_of_record(wk, orb, p["twist"], float(t.kappa_exact))
    assert worst == pytest.approx(t.N3_worst, rel=1e-9) and typ == pytest.approx(t.N3_typ, rel=1e-9) and info["reliable"] == 16
    assert VC.N_from_record(p["twist"], float(t.kappa_exact))["N3"] == pytest.approx(t.N3, rel=1e-12)


@needs_results
def test_constants_and_recommendation():
    sc = json.loads((OUT / "scores.json").read_text())
    for key, c in VC.C_N.items():
        assert c == pytest.approx(sc["constants"][key], rel=5e-3)                    # the table holds the tuned values, rounded
    assert VC.RECOMMENDED is None or VC.RECOMMENDED in VC.C_N
    # the forms that the catalogue rule does not set aside, as the module says
    assert tuple(k for k in ("N3", "N2", "N23", "N3c") if not sc["forms"][k]["set aside on a catalogue set"]) == VC.NOT_SET_ASIDE
    assert all(sc["forms"][k]["set aside on a catalogue set"] for k in ("N3_worst", "N3_typ", "N3x_worst", "N3x_typ"))


@needs_results
def test_scores_recomputed_from_the_table():
    """The headline numbers of the stored form N3 (the one form that the catalogue rule does not set
    aside), recomputed here from orbit_table.csv and the share curves of experiment 115 with the
    functions of this module and the ROUNDED constant of the table C_N."""
    import pandas as pd
    sys.path.insert(0, str(ROOT / "experiments" / "115_lagrange_verify"))
    import v_data as D
    sc = json.loads((OUT / "scores.json").read_text())
    lag, S = D.lagrange()
    tab = pd.read_csv(OUT / "orbit_table.csv")
    t = tab[tab["set"] == "lagrange"].set_index("id").loc[list(lag.id)]
    for key in ("N3", "N3_worst", "N3_typ"):
        pred = np.array([VC.rho_capped(r, n, VC.C_N[key]) for r, n in zip(t.rho_geo, t[key])])
        for half in ("scoring", "pilot"):
            m = (lag.half == half).to_numpy()
            k, r = S.near_counts(pred, m)
            e = sc["forms"][key]["tuned"]["scoring half" if half == "scoring" else "pilot"]
            assert (k, r) == (e["near_pairs"], e["near_right"]), (key, half)
            assert int(sum(VC.cap_binds(a, b, VC.C_N[key]) for a, b, mm in zip(t.rho_geo, t[key], m) if mm)) == e["cap_binds"]
        x = np.log10(lag.rho50.to_numpy()[lag.half == "tuning"] / pred[(lag.half == "tuning").to_numpy()])
        assert abs(np.median(x)) < 2e-3                                              # the tuning rule, with the rounded constant
    # the stored form on the catalogue sets: binds on 4 orbits of the opened family and on no other
    cat = tab[tab["set"] != "lagrange"]
    binds = cat[[VC.cap_binds(a, b, VC.C_N["N3"]) for a, b in zip(cat.rho_geo, cat.N3)]]
    assert len(binds) == 4 and set(binds["set"]) == {"opened"}
