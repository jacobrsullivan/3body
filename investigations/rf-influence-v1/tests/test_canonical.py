"""Invariance tests for rfi.canonical.

Run from the investigation root:   .env/bin/python -m pytest tests/test_canonical.py -q

The canonical description of an orbit must not change when the SAME orbit is given in another
scale (length unit, mass unit), orientation, mirror image, body order, starting phase or time
direction.  Orbits: figure-eight (benchmarks), an elliptic Lagrange orbit with unequal masses,
an elliptic Lagrange orbit with equal masses, one orbit of each development mass family
(roadmap_case1: periodic up to a rotation and a triple cover; roadmap_case2), and a Sofia
development orbit with a type-II partner row.  Development tier only; no stability field read.
"""
import math
import pathlib
import sys

import numpy as np
import pytest

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from rfi import canonical as cn  # noqa: E402
from rfi import catalog  # noqa: E402

TOL_T = 1e-9      # relative, on T* and on the primitive T*
TOL_FP = 1e-7     # fingerprint distance between two views of one orbit (double precision)


def _records():
    bench = {r["id"]: cn.identity_view(r) for r in catalog.load("benchmarks")}
    c1 = cn.identity_view(catalog.load("liliao_large", "roadmap_case1")[12345])
    c2 = cn.identity_view(catalog.load("liliao_large", "roadmap_case2")[23456])
    return {
        "figure8": bench["bench-figure8-refined"],
        "lagrange_e0.3_unequal": bench["bench-lagrange-e0.3-m1_0.01_0.001"],
        "lagrange_e0.5_equal": bench["bench-lagrange-e0.5-m1_1_1"],
        "dev_roadmap_case1": c1,
        "dev_roadmap_case2": c2,
    }


RECS = _records()
VIEWS = {
    "rescale_length": dict(scale=2.7),
    "rescale_mass": dict(mass_scale=0.37),
    "rotate": dict(rotate=1.234),
    "reflect": dict(reflect=True),
    "relabel_cyclic": dict(perm=(1, 2, 0)),
    "relabel_swap": dict(perm=(0, 2, 1)),
    "time_reversal": dict(reverse=True),
    "all_at_once": dict(scale=0.31, mass_scale=5.0, rotate=-2.2, reflect=True, perm=(2, 0, 1),
                        reverse=True),
}


def _fp(rec):
    return cn.attach_masses(cn.fingerprint_record(rec), rec["masses"])


@pytest.fixture(scope="module")
def base():
    return {k: _fp(r) for k, r in RECS.items()}


def _check_same(fa, fb):
    assert fa["ok"] and fb["ok"]
    assert np.allclose(fa["mass_fractions"], fb["mass_fractions"], atol=1e-12)
    assert abs(fa["tstar"] - fb["tstar"]) <= TOL_T * fa["tstar"]
    assert abs(fa["tstar_prim"] - fb["tstar_prim"]) <= TOL_T * fa["tstar_prim"]
    assert abs(fa["lstar"] - fb["lstar"]) <= 1e-9 * max(1.0, fa["lstar"])
    assert fa["prim_mult"] == fb["prim_mult"]
    assert abs(cn.wrap_angle(fa["theta_prim"] - fb["theta_prim"])) < 1e-7
    assert cn.fp_distance(fa, fb) < TOL_FP
    assert cn.same_orbit(fa, fb)


@pytest.mark.parametrize("orbit", sorted(RECS))
@pytest.mark.parametrize("view", sorted(VIEWS))
def test_invariance_under_symmetries(base, orbit, view):
    rec2 = cn.transform_record(RECS[orbit], **VIEWS[view])
    _check_same(base[orbit], _fp(rec2))


@pytest.mark.parametrize("orbit", sorted(RECS))
@pytest.mark.parametrize("fraction", [0.137, 0.5, 0.731])
def test_invariance_under_phase_shift(base, orbit, fraction):
    rec2 = cn.phase_shift_record(RECS[orbit], fraction)
    _check_same(base[orbit], _fp(rec2))


def test_phase_shift_then_everything(base):
    for orbit in ("figure8", "dev_roadmap_case2"):
        rec2 = cn.transform_record(cn.phase_shift_record(RECS[orbit], 0.3), **VIEWS["all_at_once"])
        _check_same(base[orbit], _fp(rec2))


def test_different_orbits_are_different(base):
    keys = sorted(base)
    for i, a in enumerate(keys):
        for b in keys[i + 1:]:
            assert not cn.same_orbit(base[a], base[b]), (a, b)
    # neighbouring mass points of one development family are different orbits
    recs = catalog.load("liliao_large", "roadmap_case2")
    fa, fb = _fp(cn.identity_view(recs[23456])), _fp(cn.identity_view(recs[23457]))
    assert not cn.same_orbit(fa, fb)


def test_scale_free_values(base):
    # figure-eight: T* of the Sofia databases (data/hristov, first row of fig8sat821)
    assert abs(base["figure8"]["tstar"] - 9.2376812507245) < 1e-7
    assert base["figure8"]["lstar"] < 1e-12
    assert base["figure8"]["prim_mult"] == 1
    # Lagrange: T |E|^(3/2) / mbar^(5/2) does not depend on the eccentricity
    b = {r["id"]: cn.identity_view(r) for r in catalog.load("benchmarks")}
    t0 = cn.scale_free(b["bench-lagrange-e0-m1_1_1"]["masses"], b["bench-lagrange-e0-m1_1_1"]["q0"],
                       b["bench-lagrange-e0-m1_1_1"]["v0"], b["bench-lagrange-e0-m1_1_1"]["period"])
    assert abs(t0["tstar"] - base["lagrange_e0.5_equal"]["tstar"]) < 1e-9
    # virial identity sum m_i m_j <1/r_ij> = 2 |E| holds for a periodic orbit
    for k, fp in base.items():
        assert abs(fp["virial"]) < 1e-8, k


def test_multiple_cover_and_relative_equilibrium(base):
    # roadmap_case1 records are (to the accuracy of the data) three circuits of a shorter
    # relative periodic orbit (data/liliao_large/PROVENANCE.md, caveat 6)
    f1 = base["dev_roadmap_case1"]
    assert f1["prim_mult"] == 3
    assert abs(f1["tstar_prim"] - f1["tstar"] / 3) < 1e-12
    # a k-fold repetition of an orbit is recognised and reduced to the same primitive orbit
    rec = RECS["figure8"]
    twice = dict(rec, period=2 * rec["period"])
    f2 = _fp(twice)
    assert f2["prim_mult"] == 2
    assert cn.same_orbit(base["figure8"], f2)
    # a circular Lagrange orbit is a relative equilibrium: no primitive period
    b = {r["id"]: cn.identity_view(r) for r in catalog.load("benchmarks")}
    fl = _fp(b["bench-lagrange-e0-m1_1_1"])
    assert fl["relative_equilibrium"] and fl["prim_mult"] == 0
    assert not base["lagrange_e0.5_equal"]["relative_equilibrium"]


def test_relative_rotation_is_canonical(base):
    rec = RECS["dev_roadmap_case2"]
    f0 = base["dev_roadmap_case2"]
    assert abs(abs(f0["theta_prim"]) - abs(rec["relative_rotation"])) < 1e-12
    for view in ("reflect", "time_reversal"):
        f1 = _fp(cn.transform_record(rec, **VIEWS[view]))
        assert abs(f1["theta_prim"] - f0["theta_prim"]) < 1e-9
        assert abs(f1["closure"]) < 1e-8          # the transformed record still closes


def test_two_published_states_of_one_sofia_orbit():
    # fig8sat821 rows 603 and 604 are two starting states of one solution
    # (data/hristov/PROVENANCE.md, "Two starting states of one orbit inside one file")
    recs = [cn.identity_view(r) for r in catalog.load("hristov", "fig8sat821")]
    a, b = recs[602], recs[603]
    assert a["ic_strings"]["T_star"] == b["ic_strings"]["T_star"]
    fa, fb = _fp(a), _fp(b)
    assert cn.same_orbit(fa, fb)
    # rows 607 and 608 share T* to 50 digits and are different orbits (same file, caveat 4)
    fc, fd = _fp(recs[606]), _fp(recs[607])
    assert abs(fc["tstar"] - fd["tstar"]) < 1e-12 * fc["tstar"]
    assert not cn.same_orbit(fc, fd)
    labels, gaps, spread = cn.cluster_tstar_strings(
        [(r["id"], r["ic_strings"]["T_star"], 150) for r in recs])
    assert labels[a["id"]] == labels[b["id"]]
    assert labels[recs[606]["id"]] != labels[recs[607]["id"]]


def test_identity_view_drops_stability_fields():
    bad = ("stab", "eigen", "multiplier", "linearly", "angle", "lyap", "classification",
           "max_abs", "ln_max", "winding", "exponent", "verdict", "flag")
    for source, subset in (("hristov", "stab971"), ("hristov", "chor164_triv259"),
                           ("liliao_large", "roadmap_case2"), ("liliao_planar", "equal695"),
                           ("benchmarks", None)):
        v = cn.identity_view(catalog.load(source, subset)[0])
        for d in (v, v["given"], v["derived"]):
            for k in d:
                assert not any(s in k.lower() for s in bad), (source, subset, k)


def test_topological_symbols():
    # figure-eight: (abAB)^1 in the Sofia tables, BabA in the Shanghai table, bABa elsewhere
    c = {cn.canonical_word(w) for w in ("(abAB)^1", "BabA", "bABa", "abAB")}
    assert len(c) == 1
    assert cn.topological_class(word="BabA")[1:] == ("123", 2)
    assert cn.topological_class(word="(abAB)^3")[1:] == ("123", 6)
    # syzygy sequence of the figure-eight in two Sofia conventions
    assert cn.topological_class(syzygy="213213")[1:] == ("123", 2)
    assert cn.canonical_syzygy("213213") == cn.canonical_syzygy("132132") == "123123"
    # a free-fall (brake) orbit retraces its path: its class is trivial
    assert cn.topological_class(syzygy="3213223123")[0] == ""
    assert cn.reduce_word("BbaA") == ""
    assert cn.primitive_root("abab") == ("ab", 2)


def test_fit_rotation_planar_and_spatial():
    rng = np.random.default_rng(7)
    m = [1.0, 2.0, 0.5]
    for dim in (2, 3):
        q, v = rng.normal(size=(3, dim)), rng.normal(size=(3, dim))
        ang = 0.7
        c, s = math.cos(ang), math.sin(ang)
        R = np.eye(dim)
        R[0, 0], R[0, 1], R[1, 0], R[1, 1] = c, -s, s, c
        a, mis = cn.fit_rotation(m, q, v, q @ R.T, v @ R.T, 1.0, 1.0)
        assert abs(abs(a) - ang) < 1e-12 and mis < 1e-12
