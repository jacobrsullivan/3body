"""Tests of labeller A (src/rfi/labels.py).

Run from the investigation root:
    .env/bin/python -m pytest tests/test_labels.py -q -p no:cacheprovider
(pytest takes its rootdir from the pytest.ini of the parent repository; that is harmless.)
Data used: benchmarks (all 21), and a few records of development-tier subsets (hristov
fig8sat821 and sym4860_free, liliao_large roadmap_case2, liliao_planar equal695 and
freefall316). No validation or lock-box data is read. About 10 to 25 s.
"""
import math
import os
import pathlib
import sys

import mpmath as mp
import numpy as np
import pytest

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from rfi import catalog, dynamics as dyn, labels  # noqa: E402

BENCH = catalog.load("benchmarks", None)
BY_ID = {r["id"]: r for r in BENCH}
HIER = [r for r in BENCH if r["relative_rotation"] != 0.0]


def ab(r1, r2):
    """Reduced coefficients (a, b) of two pairs with indices r1, r2 (real, or a complex
    conjugate couple given as r1 = x + iy, r2 = x - iy)."""
    a = (r1 + r2).real if isinstance(r1, complex) else r1 + r2
    b = (r1 * r2).real + 2 if isinstance(r1, complex) else r1 * r2 + 2
    return a, b


# ------------------------------------------------------------------------------------------------
# margin function, every case
# ------------------------------------------------------------------------------------------------
MARGIN_CASES = [
    # name, rho_1, rho_2, expected margin
    ("EE", 0.5, -1.2, 0.8),                                  # min(1.5, 0.8, gap 1.7)
    ("EE gap-limited", 0.5, 0.9, 0.4),                       # gap 0.4 < 1.1
    ("EH", 0.5, 3.0, -1.0),
    ("HH", 3.0, 5.0, -3.0),
    ("inverse hyperbolic", -2.5, 0.3, -0.5),
    ("inverse hyperbolic + hyperbolic", -4.0, 7.0, -5.0),
    ("complex quadruplet near the circle", 0.5 + 0.3j, 0.5 - 0.3j, -0.6),          # -2 |Im rho|
    ("complex quadruplet far out", 3.0 + 0.1j, 3.0 - 0.1j, 2 - abs(3.0 + 0.1j)),   # 2 - |rho|
    ("near Krein collision, real side", 0.5, 0.5 + 1e-5, 1e-5),
    ("near Krein collision, complex side", 0.5 + 5e-6j, 0.5 - 5e-6j, -1e-5),
    ("near +1 (elliptic)", 2 - 1e-9, 0.3, 1e-9),
    ("near +1 (hyperbolic)", 2 + 1e-9, 0.3, -1e-9),
    ("near -1 (elliptic)", -2 + 1e-9, 0.3, 1e-9),
    ("near -1 (inverse hyperbolic)", -2 - 1e-9, 0.3, -1e-9),
]


@pytest.mark.parametrize("name,r1,r2,expected", MARGIN_CASES, ids=[c[0] for c in MARGIN_CASES])
def test_margin_two_pairs_cases(name, r1, r2, expected):
    a, b = ab(r1, r2)
    got = labels.margin_two_pairs(a, b)
    assert got == pytest.approx(expected, rel=2e-4, abs=1e-15)
    assert (got > 0) == (expected > 0)
    # the generic function on the indices themselves agrees
    assert labels.margin_from_rho([r1, r2]) == pytest.approx(expected, rel=1e-12)
    # and so does the multiprecision routine used at rungs >= 1
    with mp.workprec(200):
        mg, rho = labels._mp_margin((mp.mpf(a), mp.mpf(b)))
        assert float(mg) == pytest.approx(expected, rel=2e-4, abs=1e-15)


def test_margin_sign_is_the_stability_criterion():
    rng = np.random.default_rng(7)
    for _ in range(2000):
        if rng.random() < 0.5:
            r1, r2 = rng.uniform(-4, 4, 2)
            stable = abs(r1) < 2 and abs(r2) < 2 and r1 != r2
            m = labels.margin_two_pairs(*ab(float(r1), float(r2)))
        else:
            z = complex(rng.uniform(-4, 4), rng.uniform(0.01, 3))
            stable = False
            m = labels.margin_two_pairs(*ab(z, z.conjugate()))
        assert (m > 0) == stable


def test_margin_is_continuous_across_a_double_hyperbolic_pair():
    # two real indices far outside [-2, 2] that merge and turn complex: the margin must not jump
    # to zero (the original version of the module returned -sqrt(-disc) alone on the complex side)
    left = labels.margin_two_pairs(*ab(138.0, 138.0 + 1e-6))
    right = labels.margin_two_pairs(*ab(138.0 + 5e-7j, 138.0 - 5e-7j))
    assert left == pytest.approx(-136.0, rel=1e-6)
    assert right == pytest.approx(-136.0, rel=1e-6)


def test_equal_mass_lagrange_margins_are_not_near_zero():
    """The equal-mass Lagrange benchmarks have an exactly double hyperbolic pair; rounding splits
    it either way. The margin must be 2 - |rho| (about -83 and -136), not the tiny
    -sqrt(-disc) that the original formula returned whenever the split came out complex."""
    for rid, expected in (("bench-lagrange-e0-m1_1_1", -83.03), ("bench-lagrange-e0.5-m1_1_1", -135.85)):
        out = labels.label_record(BY_ID[rid], max_rung=0)
        assert out["verdict"] == "unstable" and out["margin"] == pytest.approx(expected, abs=0.01)
        a, b = out["runs"][-1]["coeffs"]
        disc = a * a - 4 * (b - 2)
        assert abs(disc) < 1e-6 * a * a                  # the pair is double to rounding
        assert math.sqrt(abs(disc)) < 1e-2               # what the original formula could return


def test_margin_multiprecision_resolves_tiny_slacks():
    with mp.workprec(400):
        eps = mp.mpf(10) ** -40
        # elliptic pair at distance 1e-40 from +1 (stability angle about 1.6e-21 turns)
        mg, _ = labels._mp_margin((2 - eps + mp.mpf("0.3"), (2 - eps) * mp.mpf("0.3") + 2))
        assert abs(mg / eps - 1) < mp.mpf(10) ** -30
        mg, _ = labels._mp_margin((2 + eps + mp.mpf("0.3"), (2 + eps) * mp.mpf("0.3") + 2))
        assert abs(mg / (-eps) - 1) < mp.mpf(10) ** -30
        # Krein collision resolved at 1e-30
        g = mp.mpf(10) ** -30
        mg, _ = labels._mp_margin((1 + g, mp.mpf("0.5") * (mp.mpf("0.5") + g) + 2))
        assert abs(mg / g - 1) < mp.mpf(10) ** -20


def test_margin_three_pairs():
    def coeffs(r):       # e1, e2, e3 of the six multipliers from three indices
        s1, s2, s3 = sum(r), r[0] * r[1] + r[0] * r[2] + r[1] * r[2], r[0] * r[1] * r[2]
        return s1, s2 + 3, s3 + 2 * s1
    cases = [([0.5, -1.2, 1.0], 0.5),           # gap 1.0 - 0.5
             ([0.5, -1.2, 3.0], -1.0),
             ([-2.5, 0.0, 1.0], -0.5)]
    for r, expected in cases:
        assert labels.margin_from_rho(r) == pytest.approx(expected)
        with mp.workprec(160):
            mg, _ = labels._mp_margin(tuple(mp.mpf(x) for x in coeffs(r)))
        assert float(mg) == pytest.approx(expected, rel=1e-12)
    z = 0.5 + 0.3j
    r = [z, z.conjugate(), 1.0]
    c = [x.real for x in coeffs(r)]
    assert labels.margin_from_rho(r) == pytest.approx(-0.6)
    assert labels.cubic_discriminant(*c) < 0
    with mp.workprec(160):
        mg, _ = labels._mp_margin(tuple(mp.mpf(x) for x in c))
    assert float(mg) == pytest.approx(-0.6, rel=1e-12)
    assert labels.margin_from_rho([1.3]) == pytest.approx(0.7)           # one pair
    assert labels.margin_from_rho([-2.4]) == pytest.approx(-0.4)


# ------------------------------------------------------------------------------------------------
# decision rule
# ------------------------------------------------------------------------------------------------
def run(margin, prec=0, closure=1e-13, jac=10.0, lam=1.0, ok=True):
    return {"prec": prec, "ok": ok, "margin": margin, "closure": closure, "jac_max": jac,
            "lam_max": lam, "rho_max": lam}


def test_decide_rule():
    d = labels.decide
    assert d(run(1e-3), run(1.00001e-3))[0] == "stable"
    assert d(run(-1e-3), run(-1.00001e-3))[0] == "unstable"
    assert d(run(1e-3), run(1.2e-3))[0] == "undecided"            # |m| < 10 * difference
    assert d(run(1e-9), run(-1e-9))[0] == "undecided"             # sign change
    assert d(run(1e-3), run(1.00001e-3, closure=1e-5))[0] == "undecided"   # closure above the bound
    assert d(run(1e-3, ok=False), run(1e-3))[0] == "undecided"    # only one finite run
    assert d(run(1e-3), run(float("nan"), ok=False))[:2] == ("undecided", 1e-3)
    # a state that is not converged: the two runs agree to 1e-12, but the closure error 1e-8
    # stands for a state error 1e-9, about 4.5e6 units of the last place; the response measured
    # for one unit is scaled accordingly and the small margin is not decided
    v, m, e, by = d(run(1e-6, jac=10.0), run(1e-6 + 1e-12, closure=1e-8, jac=10.0))
    assert v == "undecided" and e == pytest.approx(1e-12 * 1e-8 / (10 * 2.0 ** -52), rel=1e-6)
    assert d(run(1e-2, jac=10.0), run(1e-2 + 1e-12, closure=1e-8, jac=10.0))[0] == "stable"
    # multiprecision pair: eps is 2^-prec of the lower rung
    assert d(run(1e-20, prec=113, closure=1e-30), run(1.000001e-20, prec=160, closure=1e-45))[0] == "stable"


def test_decide_large_multiplier_shortcut():
    d = labels.decide
    big = dict(closure=1e-11, jac=1e6)
    v = d(run(-1.0e6, lam=1.0e6, **big), run(-1.3e6, lam=1.3e6, **big))
    assert v[0] == "unstable" and v[3] == "large_multiplier"
    assert d(run(-1.0e6, lam=1.0e6, **big), run(-5e6, lam=5e6, **big))[0] == "undecided"   # factor 5
    # consistent garbage with a poor closure is NOT accepted (33 such cases among the 971
    # published linearly stable Sofia orbits in double precision)
    poor = dict(closure=1e-5, jac=1e7)
    assert d(run(-1.0e6, lam=1.0e6, **poor), run(-1.3e6, lam=1.3e6, **poor))[0] == "undecided"
    assert d(run(-30.0, lam=30.0, **big), run(-40.0, lam=40.0, **big))[0] == "undecided"   # below BIG_MULT


# ------------------------------------------------------------------------------------------------
# the 21 benchmark records
# ------------------------------------------------------------------------------------------------
def _kinds(runrec):
    out = []
    for re, im in runrec["rho"]:
        out.append("C" if im != 0 else ("E" if abs(re) < 2 else "H"))
    return "".join(sorted(out))


@pytest.mark.parametrize("rec", BENCH, ids=[r["id"] for r in BENCH])
def test_benchmark_verdicts(rec):
    out = labels.label_record(rec, max_rung=2)
    expected = rec["given"]["linearly_stable_expected"]
    assert out["verdict"] == ("stable" if expected else "unstable"), out
    assert out["decided_by"] in ("margin", "large_multiplier")
    assert math.isfinite(out["margin"]) and (out["margin"] > 0) == expected
    last = [r for r in out["runs"] if r["ok"]][-1]
    assert last["closure"] < 1e-6
    assert last["recip_defect"] < 1e-5 and last["symplectic_defect"] < 1e-2
    cls = rec["given"]["stability_class_expected"]
    got = _kinds(last)
    if cls in ("EE", "EH"):
        assert got == cls
    elif cls == "CS":
        assert got == "CC"
    else:   # "HH", "CS/HH edge", "EH or HH": an exactly double hyperbolic pair may come out as
        assert got in ("HH", "CC", "EH")        # a complex couple with a negligible imaginary part
        assert last["lam_max"] > 10


def test_benchmark_count():
    assert len(BENCH) == 21
    assert sum(bool(r["given"]["linearly_stable_expected"]) for r in BENCH) == 10


@pytest.mark.parametrize("rid", ["bench-figure8-refined", "bench-lagrange-e0.3-m1_0.01_0.001",
                                 "bench-euler-e0-mid1-m3_4_5", "bench-hier-retro-ratio5-m1_1_0.01",
                                 "bench-hier-pro-ratio8-m1_0.5_0.1"])
def test_multiprecision_rungs_agree_with_double(rid):
    """Force the ladder to 113 bits: the reduced multiprecision formulation, started from the
    rebuilt strings, must give the same indices as the full double-precision formulation."""
    rec = BY_ID[rid]
    out = labels.label_record(rec, max_rung=2, min_rung=2)
    assert [r["prec"] for r in out["runs"]] == [0, 0, 0, 80, 113]
    assert [r["role"] for r in out["runs"][:3]] == ["lo", "lo_p2", "hi_p1"]
    d, m80, m113 = out["runs"][2], out["runs"][3], out["runs"][4]
    assert m113["formulation"] == "reduced" and m113["ok"]
    scale = max(1.0, abs(d["coeffs"][0]), abs(d["coeffs"][1]))
    assert np.allclose(d["coeffs"], m113["coeffs"], rtol=0, atol=2e-7 * scale)
    assert np.allclose(m80["coeffs"], m113["coeffs"], rtol=0, atol=1e-12 * scale)
    assert out["verdict"] == ("stable" if rec["given"]["linearly_stable_expected"] else "unstable")
    assert m113["symplectic_defect"] < 1e-20
    if rec["ic_strings"]:
        assert not out["ic_origin"].startswith("floats")


def test_reduced_formulation_in_double_matches_full():
    for rid in ("bench-figure8-refined", "bench-hier-pro-ratio5-m1_1_0.01", "bench-lagrange-e0-m3_4_5"):
        rec = BY_ID[rid]
        full = labels.analyse_double(dyn.flatten(rec["q0"], rec["v0"]), rec["masses"], rec["period"],
                                     2, rec["relative_rotation"])
        red = labels.analyse_reduced(rec["masses"], rec["q0"], rec["v0"], rec["period"], 2, 0,
                                     rec["relative_rotation"])
        assert red["ok"] and full["ok"]
        assert full["n_trivial"] == 8 and red["n_trivial"] == 4
        assert np.allclose(full["coeffs"], red["coeffs"], rtol=1e-8, atol=1e-8)
        assert full["margin"] == pytest.approx(red["margin"], rel=1e-5, abs=1e-9)


def test_analyse_mp_keeps_its_original_signature():
    rec = BY_ID["bench-figure8-refined"]
    state = [repr(float(x)) for x in dyn.flatten(rec["q0"], rec["v0"])]
    out = labels.analyse_mp(state, ["1", "1", "1"], repr(rec["period"]), 2, 113)
    assert out["ok"] and out["prec"] == 113
    # Kapela and Simo's multipliers (benchmarks PROVENANCE): rho_j = 2 Re(lambda_j)
    rho = sorted(r[0] for r in out["rho"])
    assert rho[0] == pytest.approx(2 * -0.297596667518713, abs=2e-8)
    assert rho[1] == pytest.approx(2 * 0.99859998209203843, abs=2e-8)
    assert sorted(out["angles_turns"]) == pytest.approx([0.008422724708131, 0.298092529004750], abs=2e-8)


# ------------------------------------------------------------------------------------------------
# orbits periodic up to a rotation
# ------------------------------------------------------------------------------------------------
def test_relative_periodic_benchmarks_at_every_rung():
    for rec in HIER:
        out = labels.label_record(rec, max_rung=2, min_rung=2)
        assert out["verdict"] == "stable"
        ms = [r["margin"] for r in out["runs"]]
        assert max(ms) - min(ms) < 1e-7, ms
        assert all(r["closure"] < 1e-12 for r in out["runs"])


def test_relative_periodic_wrong_trivial_multipliers_would_fail():
    """Guard for the bug the benchmarks caught: with the rotation ignored in the symmetry-forced
    multipliers (all eight taken as 1) the hierarchical orbits come out unstable."""
    rec = HIER[0]
    s0 = dyn.flatten(rec["q0"], rec["v0"])
    good = labels.analyse_double(s0, rec["masses"], rec["period"], 2, rec["relative_rotation"])
    assert good["margin"] > 0
    from rfi import stability as stab
    M, _ = stab.monodromy(s0, rec["masses"], rec["period"], 2, rec["relative_rotation"])
    p1 = np.trace(M) - 8.0
    p2 = np.trace(M @ M) - 8.0
    assert labels.margin_two_pairs(p1, (p1 * p1 - p2) / 2) < 0


@pytest.mark.parametrize("prec", [0, 80])
def test_relative_periodic_two_periods_gives_squared_multipliers(prec):
    """After two relative periods (2T, rotation 2 theta) every multiplier is squared, so each
    index goes to rho^2 - 2. This checks the exp(+-i k theta) bookkeeping at k = 1..4."""
    rec = HIER[1]
    T, th = rec["period"], rec["relative_rotation"]
    if prec == 0:
        s0 = dyn.flatten(rec["q0"], rec["v0"])
        one = labels.analyse_double(s0, rec["masses"], T, 2, th)
        two = labels.analyse_double(s0, rec["masses"], 2 * T, 2, 2 * th)
        tol = 1e-8
    else:
        with mp.workprec(200):
            m, q, v, Tm, thm, origin = labels.highprec_inputs(rec)
            assert origin == "benchmarks:hierarchical"
            one = labels.analyse_reduced(m, q, v, Tm, 2, prec, thm)
            two = labels.analyse_reduced(m, q, v, 2 * Tm, 2, prec, 2 * thm)
        tol = 1e-9          # the starting state itself is refined only to double precision
    r1 = sorted(x[0] for x in one["rho"])
    r2 = sorted(x[0] for x in two["rho"])
    assert r2 == pytest.approx(sorted(x * x - 2 for x in r1), abs=tol)


def test_relative_periodic_frame_and_phase_invariance():
    """The indices do not depend on the orientation of the frame or on the starting point."""
    rec = HIER[2]
    T, th, masses = rec["period"], rec["relative_rotation"], rec["masses"]
    s0 = dyn.flatten(rec["q0"], rec["v0"])
    ref = labels.analyse_double(s0, masses, T, 2, th)
    turned = dyn.rotation_matrix(0.7, 2) @ s0
    later = dyn.propagate(s0, masses, 0.37 * T, 2)
    for s in (turned, later):
        got = labels.analyse_double(s, masses, T, 2, th)
        assert sorted(x[0] for x in got["rho"]) == pytest.approx(sorted(x[0] for x in ref["rho"]), abs=1e-8)
        assert got["closure"] < 1e-11


@pytest.mark.parametrize("prec", [0, 80])
def test_planar_orbits_embedded_in_space(prec):
    """dim = 3 bookkeeping. A planar relative periodic orbit with non-zero angular momentum has
    12 symmetry-forced multipliers in space (6 at 1, 6 at exp(+-i theta)) and three pairs: its two
    planar indices and one vertical index. The zero-angular-momentum figure-eight has 14 and keeps
    exactly its two planar indices."""
    def embed(a):
        return [list(row) + [0.0] for row in a]

    rec = HIER[0]
    planar = labels.analyse_double(dyn.flatten(rec["q0"], rec["v0"]), rec["masses"], rec["period"], 2,
                                   rec["relative_rotation"])
    q3, v3 = embed(rec["q0"]), embed(rec["v0"])
    if prec == 0:
        space = labels.analyse_double(dyn.flatten(q3, v3), rec["masses"], rec["period"], 3,
                                      rec["relative_rotation"])
        assert space["n_trivial"] == 12
    else:
        space = labels.analyse_reduced(rec["masses"], q3, v3, rec["period"], 3, prec,
                                       rec["relative_rotation"], zero_L=False)
        assert space["n_trivial"] == 6
    assert space["ok"] and len(space["rho"]) == 3 and not space["zero_L"]
    got = sorted(x[0] for x in space["rho"])
    for r in sorted(x[0] for x in planar["rho"]):
        assert min(abs(r - g) for g in got) < 1e-6
    assert all(abs(x[1]) == 0 for x in space["rho"])
    assert space["recip_defect"] < 1e-6

    f8 = BY_ID["bench-figure8-refined"]
    planar = labels.analyse_double(dyn.flatten(f8["q0"], f8["v0"]), f8["masses"], f8["period"], 2)
    q3, v3 = embed(f8["q0"]), embed(f8["v0"])
    if prec == 0:
        space = labels.analyse_double(dyn.flatten(q3, v3), f8["masses"], f8["period"], 3)
        assert space["zero_L"] and space["n_trivial"] == 14
    else:
        space = labels.analyse_reduced(f8["masses"], q3, v3, f8["period"], 3, prec, 0, zero_L=True)
        assert space["n_trivial"] == 8
    assert len(space["rho"]) == 2
    assert sorted(x[0] for x in space["rho"]) == pytest.approx(sorted(x[0] for x in planar["rho"]), abs=1e-6)


# ------------------------------------------------------------------------------------------------
# full-precision starting states, ladder bookkeeping, guards
# ------------------------------------------------------------------------------------------------
@pytest.mark.parametrize("source,subset,origin", [
    ("hristov", "fig8sat821", "hristov:euler_half_twist"),
    ("hristov", "sym4860_free", "hristov:free_fall"),
    ("liliao_large", "roadmap_case2", "liliao_large:planar_collinear"),
    ("liliao_planar", "equal695", "liliao_planar:isosceles"),
    ("liliao_planar", "freefall316", "liliao_planar:free_fall"),
])
def test_highprec_inputs_rebuild_the_catalogue_state(source, subset, origin):
    recs = catalog.load(source, subset)
    for rec in (recs[0], recs[len(recs) // 2], recs[-1]):
        with mp.workprec(400):
            m, q, v, T, th, got = labels._checked_inputs(rec)
            assert got == origin                      # no fall-back to the floats
            # the strings carry more digits than a double where the source has them
            if source == "hristov":
                assert mp.nstr(T, 60) != mp.nstr(mp.mpf(rec["period"]), 60)
            assert float(T) == pytest.approx(rec["period"], rel=1e-15)
            assert float(th) == pytest.approx(rec["relative_rotation"], abs=1e-15)


def test_highprec_inputs_fall_back_to_floats():
    rec = BY_ID["bench-lagrange-e0-m3_4_5"]
    assert rec["ic_strings"] == {}
    assert labels.highprec_inputs(rec)[5] == "floats"
    bad = dict(BY_ID["bench-figure8-refined"])
    bad["ic_strings"] = dict(bad["ic_strings"], x1="0.5")        # strings that contradict the floats
    assert labels._checked_inputs(bad)[5].startswith("floats(rebuild")
    odd = dict(bad, ic_strings={"something": "else"})
    assert labels.highprec_inputs(odd)[5].startswith("floats(unknown")


def test_published_angles_reproduced_in_multiprecision():
    """hristov fig8sat821 row 1 (development tier) is the figure-eight itself, with published
    stability angles 0.2980925... and 0.0084227... (about 30 digits). The ladder is forced to
    113 bits from the 150-digit starting state and must reproduce them."""
    recs = catalog.load("hristov", "fig8sat821")
    rec = recs[0]
    out = labels.label_record(rec, max_rung=2, min_rung=2)
    assert out["verdict"] == "stable" and out["ic_origin"] == "hristov:euler_half_twist"
    last = out["runs"][-1]
    assert last["prec"] == 113 and last["closure"] < 1e-28
    pub = sorted(float(x) for x in rec["given"]["stability_angles"])
    with mp.workprec(200):
        got = sorted(last["angles_turns"])
        assert got == pytest.approx(pub, rel=1e-13)
        # full-precision comparison through the strings kept by the run
        a, b = (mp.mpf(x) for x in last["coeffs_str"])
        w = [mp.mpf(x) for x in rec["given"]["stability_angles"]]
        a_pub = sum(2 * mp.cos(2 * mp.pi * x) for x in w)
        assert abs(a - a_pub) < mp.mpf(10) ** -25
    assert out["decisions"][-1][1] == "stable" and out["margin_err"] < 1e-20


def test_prior_continues_the_ladder_without_recomputation():
    rec = BY_ID["bench-hier-pro-ratio8-m1_0.5_0.1"]
    base = labels.label_record(rec, max_rung=0)
    more = labels.label_record(rec, max_rung=2, min_rung=2, prior=base)
    assert more["runs"][:3] == base["runs"]
    assert [r["prec"] for r in more["runs"]] == [0, 0, 0, 80, 113]
    assert more["rung"] == 2 and more["prec"] == 113
    direct = labels.label_record(rec, max_rung=2, min_rung=2)
    assert more["runs"][4]["coeffs_str"] == direct["runs"][4]["coeffs_str"]
    assert [d[0] for d in more["decisions"]] == [0, 1, 2]
    # a prior that lacks one of the rung-0 runs gets it added, and the result equals a fresh one
    partial = dict(base, runs=[r for r in base["runs"] if r["role"] != "lo_p2"])
    again = labels.label_record(rec, max_rung=0, prior=partial)
    assert [r["role"] for r in again["runs"]] == ["lo", "lo_p2", "hi_p1"]
    assert [r["coeffs"] for r in again["runs"]] == [r["coeffs"] for r in base["runs"]]
    assert again["decisions"] == base["decisions"]


def test_rung0_second_run_starts_one_unit_in_the_last_place_away():
    rec = BY_ID["bench-figure8-refined"]
    s0 = dyn.flatten(rec["q0"], rec["v0"])
    s1 = labels.ulp_perturbed(s0, rec["masses"], 2)
    assert np.all(np.abs(s1 - s0) <= 2 * np.spacing(1.0))      # all components are below 1 here
    assert np.count_nonzero(s1 != s0) >= 6
    m = np.asarray(rec["masses"])
    for blk in (slice(0, 6), slice(6, 12)):       # centre of mass and momentum not moved
        shift = m @ (s1[blk] - s0[blk]).reshape(3, 2)
        assert np.all(np.abs(shift) < 1e-15)
    assert np.array_equal(labels.ulp_perturbed(s0, rec["masses"], 2), s1)     # fixed seed
    assert not np.array_equal(labels.ulp_perturbed(s0, rec["masses"], 2, seed=1), s1)
    out = labels.label_record(rec, max_rung=0)
    assert [(r["role"], r["ulp_seed"], r["tol"]) for r in out["runs"]] == [
        ("lo", None, 1e-15), ("lo_p2", 1, 1e-15), ("hi_p1", 0, 1e-18)]
    assert out["rung"] == 0 and out["prec"] == 0
    legacy = labels.label_record(rec, max_rung=0, perturb_ulp=False)
    assert [(r["role"], r["ulp_seed"]) for r in legacy["runs"]] == [("lo", None), ("hi", None)]


def test_rung0_needs_all_three_runs_to_agree():
    d = labels.decide_rung0
    assert d([run(1e-3), run(1.00002e-3), run(1.00001e-3)])[0] == "stable"
    # the last two agree by chance, the other one shows the real scatter
    v, m, e, by = d([run(1.5e-3), run(1.00002e-3), run(1.00001e-3, closure=1e-16)])
    assert v == "undecided" and e == pytest.approx(5e-4, rel=1e-3)     # closure scaling is 1 here
    # so does a disagreement between the two lower runs
    assert d([run(1.00001e-3), run(1.5e-3), run(1.00001e-3)])[0] == "undecided"
    assert d([run(-1e-3), run(1.00002e-3), run(1.00001e-3)])[0] == "undecided"
    assert d([run(1e-3, ok=False), run(1.00002e-3), run(1.00001e-3)])[0] == "undecided"
    big = dict(closure=1e-11, jac=1e6)
    v = d([run(-1.1e6, lam=1.1e6, **big), run(-1.0e6, lam=1.0e6, **big), run(-1.3e6, lam=1.3e6, **big)])
    assert v[0] == "unstable" and v[3] == "large_multiplier"
    v = d([run(-9e6, lam=9e6, **big), run(-1.0e6, lam=1.0e6, **big), run(-1.3e6, lam=1.3e6, **big)])
    assert v[0] == "undecided"


def test_redecide_reproduces_the_stored_decisions():
    rec = BY_ID["bench-hier-pro-ratio8-m1_0.5_0.1"]
    out = labels.label_record(rec, max_rung=2, min_rung=2)
    keep = {k: out[k] for k in ("decisions", "verdict", "margin", "margin_err", "decided_by", "rung", "prec")}
    again = labels.redecide(dict(out, decisions=None, verdict=None))
    assert {k: again[k] for k in keep} == keep


def test_lockbox_records_are_refused():
    assert not os.environ.get("RFI_UNSEAL_LOCKBOX"), "the tests must run with the lock-box sealed"
    base = dict(BY_ID["bench-figure8-refined"])
    for fake in (dict(base, id="hristov-free24582-00001"),
                 dict(base, id="liliao_large:nonhier135445:x"),
                 dict(base, id="liliao_large:spatial10059:O1_m3=1"),
                 dict(base, id="liliao_planar:unequal1349:I.A-1_m3=0.5"),
                 dict(base, id="anything", tier="lockbox"),
                 dict(base, id="anything", sealed=True)):
        out = labels.label_record(fake)
        assert out["verdict"] == "sealed" and out["runs"] == [] and math.isnan(out["margin"])


def test_failed_double_run_is_reported_not_raised():
    rec = BY_ID["bench-figure8-refined"]
    s0 = dyn.flatten(rec["q0"], rec["v0"])
    s0[0:2] = s0[2:4]                    # two bodies at the same point
    out = labels.analyse_double(s0, rec["masses"], rec["period"], 2)
    assert out["ok"] is False and math.isnan(out["margin"])
    v, m, e, by = labels.decide(out, out)
    assert v == "undecided" and e == float("inf")
