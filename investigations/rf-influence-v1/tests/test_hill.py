"""Software checks of rfi.hill against the monodromy route (rfi.labels.analyse_double).

Agreement at large K and N is a check that two programs compute the same number (Floquet's
theorem); it is never a prediction score (PROTOCOL.md section 1).

Run from the campaign folder:  .env/bin/python -m pytest tests/test_hill.py -q
Development tier only. Runtime about 2 to 4 minutes on one core.
"""
import os
import pathlib
import sys

for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_k, "1")

import numpy as np
import pytest

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from rfi import catalog, dynamics as dyn, hill, labels, stability as stab  # noqa: E402

BENCH = {r["id"]: r for r in catalog.load("benchmarks")}
TOL = 1e-6          # scaled agreement of the characteristic coefficients, |dc| / (1 + |c|)


def unpack(r, dim=None):
    th = float(r.get("relative_rotation") or 0.0)
    return dyn.flatten(r["q0"], r["v0"]), [float(x) for x in r["masses"]], float(r["period"]), th


def scaled_diff(c, ref):
    c, ref = np.asarray(c, dtype=float), np.asarray(ref, dtype=float)
    return float(np.max(np.abs(c - ref) / (1.0 + np.abs(ref))))


def same_side(m, mref, band=1e-5):
    """Margins agree in sign unless the reference is inside a band around zero."""
    return abs(mref) < band or (m > 0) == (mref > 0)


# ---------------------------------------------------------------- benchmarks, all 21

@pytest.mark.parametrize("rid", sorted(BENCH))
def test_benchmark_hill_clock(rid):
    """Hill matrix, every harmonic, clock p = 1.5, N raised until its own output settles."""
    s0, m, T, th = unpack(BENCH[rid])
    ref = labels.analyse_double(s0, m, T, 2, th)
    tab = hill.table(s0, m, T, 2, th, 1.5, 2048)
    h = hill.floquet_hill_converged(tab, None, N0=24, N_max=96)
    assert h["converged"], h
    assert abs(h["weight_defect"]) < 1e-6
    assert scaled_diff(h["coeffs"], ref["coeffs"]) < TOL
    assert same_side(h["margin"], ref["margin"])


@pytest.mark.parametrize("rid", sorted(BENCH))
def test_benchmark_ode_route(rid):
    """Direct integration of the truncated field (the N -> infinity limit) at K = 64, p = 1.5."""
    s0, m, T, th = unpack(BENCH[rid])
    ref = labels.analyse_double(s0, m, T, 2, th)
    tab = hill.table(s0, m, T, 2, th, 1.5, 2048)
    o = hill.floquet_ode(tab, 64)
    assert scaled_diff(o["coeffs"], ref["coeffs"]) < TOL
    assert same_side(o["margin"], ref["margin"])


@pytest.mark.parametrize("rid", sorted(k for k in BENCH if "e0.8" not in k))
def test_benchmark_hill_plain_time(rid):
    """Plain time, N = 48, every harmonic. The e = 0.8 Lagrange orbit is left out: in plain time
    its table is too long for this size (see test_clock_shortens_eccentric_lagrange)."""
    s0, m, T, th = unpack(BENCH[rid])
    ref = labels.analyse_double(s0, m, T, 2, th)
    h = hill.floquet_hill(hill.table(s0, m, T, 2, th, 0.0, 2048), 48, None)
    assert scaled_diff(h["coeffs"], ref["coeffs"]) < TOL
    assert same_side(h["margin"], ref["margin"])


def test_clock_shortens_eccentric_lagrange():
    s0, m, T, th = unpack(BENCH["bench-lagrange-e0.8-m1_0.01_0.001"])
    ref = labels.analyse_double(s0, m, T, 2, th)
    plain = hill.floquet_hill(hill.table(s0, m, T, 2, th, 0.0, 2048), 40, None)
    clock = hill.floquet_hill(hill.table(s0, m, T, 2, th, 1.5, 2048), 40, None)
    assert scaled_diff(clock["coeffs"], ref["coeffs"]) < TOL
    assert scaled_diff(plain["coeffs"], ref["coeffs"]) > 1e-3


# ---------------------------------------------------------------- development orbits

def _dev_sample():
    out = []
    for sub, n, seed in (("roadmap_case2", 10, 11), ("roadmap_case1", 6, 12)):
        recs = catalog.load("liliao_large", sub)
        assert recs[0]["tier"] == "dev"
        rng = np.random.default_rng(seed)
        out += [recs[i] for i in sorted(rng.choice(len(recs), n, replace=False))]
    return out


DEV = _dev_sample()


@pytest.mark.parametrize("rec", DEV, ids=[r["id"].split(":", 1)[1] for r in DEV])
def test_dev_orbits_relative_periodic(rec):
    """Orbits periodic up to a rotation (roadmap_case1/2): rotating-frame Hill matrix (N = 64,
    every harmonic, clock p = 1.5) and the direct route at K = 256 against the twisted monodromy."""
    s0, m, T, th = unpack(rec)
    assert th != 0.0
    ref = labels.analyse_double(s0, m, T, 2, th)
    tab = hill.table(s0, m, T, 2, th, 1.5, 4096)
    h = hill.floquet_hill(tab, 64, None)
    o = hill.floquet_ode(tab, 256)
    assert scaled_diff(h["coeffs"], ref["coeffs"]) < TOL
    assert scaled_diff(o["coeffs"], ref["coeffs"]) < TOL
    assert same_side(h["margin"], ref["margin"]) and same_side(o["margin"], ref["margin"])


def test_frame_choice_does_not_change_the_answer():
    """Any frame in which the orbit is periodic gives the same multipliers when every harmonic is
    read: w = (theta + 2 pi n) / T for n = 0, 1, -1."""
    s0, m, T, th = unpack(BENCH["bench-hier-pro-ratio5-m1_1_0.01"])
    ref = labels.analyse_double(s0, m, T, 2, th)
    for n in (0, 1, -1):
        tab = hill.table(s0, m, T, 2, th, 0.0, 2048, frame_turns=n)
        assert scaled_diff(hill.floquet_hill(tab, 40, None)["coeffs"], ref["coeffs"]) < TOL


# ---------------------------------------------------------------- K and N are separate

@pytest.mark.parametrize("p", [0.0, 1.0, 1.5])
@pytest.mark.parametrize("K", [0, 3, 8, 16])
def test_truncated_field_two_routes(K, p):
    """For a K-truncated table the Hill matrix (N converged by its own rule) and the direct
    integration solve the same Floquet problem."""
    for rid in ("bench-figure8-refined", "bench-hier-retro-ratio5-m1_1_0.01"):
        s0, m, T, th = unpack(BENCH[rid])
        tab = hill.table(s0, m, T, 2, th, p, 2048)
        h = hill.floquet_hill_converged(tab, K, N_max=96)
        o = hill.floquet_ode(tab, K)
        assert h["converged"]
        assert hill.index_change(h, o) < 1e-7
        assert h["verdict"] == o["verdict"]


def test_K0_does_not_depend_on_the_clock():
    """g_0 (gG)_0 Ttau^2 = G_0 T^2: the time-averaged field gives the same multipliers in every
    clock."""
    s0, m, T, th = unpack(BENCH["bench-hier-pro-ratio8-m1_0.5_0.1"])
    res = [hill.floquet_ode(hill.table(s0, m, T, 2, th, p, 2048), 0)["coeffs"] for p in (0.0, 1.0, 1.5)]
    assert scaled_diff(res[1], res[0]) < 1e-8 and scaled_diff(res[2], res[0]) < 1e-8


def test_figure_eight_truncation_table():
    """Experiment 004 again with the new code: wrong verdict at K <= 8, right at K >= 12."""
    s0, m, T, th = unpack(BENCH["bench-figure8-refined"])
    tab = hill.table(s0, m, T, 2, th, 0.0, 2048)
    verdicts = {K: hill.floquet_ode(tab, K)["verdict"] for K in (0, 2, 4, 8, 12, 16, 24)}
    assert all(verdicts[K] == "unstable" for K in (0, 2, 4, 8))
    assert all(verdicts[K] == "stable" for K in (12, 16, 24))


def test_diagnostics_without_reference():
    s0, m, T, th = unpack(BENCH["bench-figure8-refined"])
    tab = hill.table(s0, m, T, 2, th, 0.0, 2048)
    small = hill.predict(s0, m, T, 2, th, K=None, N=8, tab=tab, vectors=True)
    large = hill.predict(s0, m, T, 2, th, K=None, N=40, tab=tab, vectors=True)
    assert small["dN"] > 1e-3 > 1e-8 > large["dN"]            # change between N and 1.5 N
    assert small["tail_weight"] > 1e-6 > large["tail_weight"]  # eigenvector spread


# ---------------------------------------------------------------- three dimensions

def _embed(r, tilt=None):
    q, v = np.zeros((3, 3)), np.zeros((3, 3))
    q[:, :2], v[:, :2] = r["q0"], r["v0"]
    if tilt is not None:
        q, v = q @ tilt.T, v @ tilt.T
    return dyn.flatten(q, v)


def _tilt():
    a, b = 0.7, -0.4
    rx = np.array([[1, 0, 0], [0, np.cos(a), -np.sin(a)], [0, np.sin(a), np.cos(a)]])
    ry = np.array([[np.cos(b), 0, np.sin(b)], [0, 1, 0], [-np.sin(b), 0, np.cos(b)]])
    return rx @ ry


@pytest.mark.parametrize("rid,tilted", [("bench-figure8-refined", False), ("bench-figure8-refined", True),
                                        ("bench-lagrange-e0.2-m1_0.03_0.012", True),
                                        ("bench-euler-e0.3-mid2-m1_2_3", True),
                                        ("bench-hier-pro-ratio5-m1_1_0.01", False),
                                        ("bench-hier-retro-ratio5-m1_1_0.01", False)])
def test_three_dimensions(rid, tilted):
    """Planar benchmark orbits placed in space (tilted out of the x-y plane when truly periodic;
    relative periodic ones keep their rotation axis z). Three index pairs when L != 0, two when
    L = 0. No genuinely non-planar orbit is available in the development tier."""
    r = BENCH[rid]
    _, m, T, th = unpack(r)
    s0 = _embed(r, _tilt() if tilted else None)
    ref = labels.analyse_double(s0, m, T, 3, th)
    tab = hill.table(s0, m, T, 3, th, 1.5, 2048)
    assert tab.d == 6
    h = hill.floquet_hill(tab, 32, None)
    o = hill.floquet_ode(tab, 64)
    assert len(h["coeffs"]) == len(ref["coeffs"]) == (2 if ref["zero_L"] else 3)
    assert scaled_diff(h["coeffs"], ref["coeffs"]) < TOL
    assert scaled_diff(o["coeffs"], ref["coeffs"]) < TOL


# ---------------------------------------------------------------- small pieces

def test_window_is_a_partition_of_unity():
    x = np.linspace(-0.5, 0.5, 1001)
    tot = sum(hill.strip_window(x + l, 1.0) for l in range(-3, 4))
    assert np.allclose(tot, 1.0)


def test_reduced_trivial_sums():
    for th in (0.0, 0.3):
        for k in (1, 2, 3):
            assert hill.reduced_trivial_power_sum(2, False, th, k) == pytest.approx(4.0)
            assert hill.reduced_trivial_power_sum(3, False, th, k) == pytest.approx(4.0 + 2.0 * np.cos(k * th))
            assert hill.reduced_trivial_power_sum(3, True, th, k) == pytest.approx(4.0 + 4.0 * np.cos(k * th))
            assert stab.trivial_power_sum(2, False, th, k) == pytest.approx(
                hill.reduced_trivial_power_sum(2, False, th, k) + hill.com_power_sum(2, th, k))


def test_tidal_matrix_properties():
    rng = np.random.default_rng(3)
    m = [1.0, 0.3, 2.0]
    for dim in (2, 3):
        G = hill.weighted_tidal(rng.standard_normal((3, dim)), m, dim)[0]
        B = hill.com_basis(m, dim)
        assert np.allclose(G, G.T)
        assert np.allclose(B.T @ B, np.eye(2 * dim))
        u = np.kron(np.sqrt(m), np.eye(dim)).T            # translations, mass-weighted
        assert np.allclose(G @ u, 0.0, atol=1e-12) and np.allclose(B.T @ u, 0.0, atol=1e-12)
        if dim == 3:
            assert abs(np.trace(G)) < 1e-12               # Laplace
        else:
            assert np.trace(G) > 0                        # the plane always has a repelling direction


def test_legacy_interface_still_runs():
    s0, m, T, th = unpack(BENCH["bench-figure8-refined"])
    assert hill.analyse(s0, m, T, 2, 30)["verdict"] == "stable"
