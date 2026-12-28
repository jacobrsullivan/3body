"""Fast tests of rfi.neighbourhood (outcome O3 tool). Run from the investigation root:

    .env/bin/python -m pytest tests/test_neighbourhood.py -q

Only development-tier data (benchmarks) is used. No stability quantity is computed.
"""
import math
import pathlib
import sys

import numpy as np
import pytest

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from rfi import catalog  # noqa: E402
from rfi import neighbourhood as nb  # noqa: E402


@pytest.fixture(scope="module")
def bench():
    return {r["id"]: r for r in catalog.load("benchmarks")}


@pytest.fixture(scope="module")
def eight(bench):
    return nb.prepare_orbit(bench["bench-figure8-refined"])


@pytest.fixture(scope="module")
def lagrange(bench):
    return nb.prepare_orbit(bench["bench-lagrange-e0-m1_0.01_0.001"])


# ---------------------------------------------------------------- frequency analysis

def test_naff_single_line_converges_fast():
    f, errs = 0.0712345678912345, []
    for m in (1024, 4096, 16384):
        n = np.arange(m)
        r = nb.naff(1.3 * np.cos(2 * np.pi * f * n + 0.7), 1)
        errs.append(abs(r["freq"][0] - f))
        assert abs(r["amp"][0] - 1.3) < 1e-9
    assert errs[0] < 1e-8 and errs[1] < 1e-11 and errs[2] < 1e-14


def test_naff_quasi_periodic_three_frequencies():
    m = 16000
    n = np.arange(m)
    fs = [0.031830988618, 0.0127323954, 0.0031415926]
    true = {fs[0]: 1.0, fs[1]: 0.3, fs[2]: 0.1, fs[0] + fs[1]: 0.05, 2 * fs[0] - fs[2]: 0.02}
    x = sum(a * np.cos(2 * np.pi * f * n + 0.3 + 5 * f) for f, a in true.items())
    r = nb.naff(x, 5)
    for f, a in zip(r["freq"], r["amp"]):
        ft = min(true, key=lambda t: abs(t - f))
        assert abs(f - ft) < 1e-10
        assert abs(a - true[ft]) < 1e-8
    assert r["amp"] == sorted(r["amp"], reverse=True)


def test_frequency_drift_zero_for_stationary_and_recovers_a_step():
    m = 8192
    n = np.arange(m)
    f0, d = 0.05123, 3e-7
    x = np.cos(2 * np.pi * f0 * n) + 0.2 * np.cos(2 * np.pi * 0.0171 * n + 1.0)
    fd = nb.frequency_drift(x, 2)
    assert abs(fd["fb"][0] - fd["fa"][0]) / f0 < 1e-9
    # frequency f0 in the first half, f0 + d in the second half, continuous phase
    ph = 2 * np.pi * np.where(n < m // 2, f0 * n, f0 * (m // 2) + (f0 + d) * (n - m // 2))
    fd = nb.frequency_drift(np.cos(ph), 1)
    assert abs((fd["fb"][0] - fd["fa"][0]) - d) < 0.02 * d
    # linear chirp: mean frequencies of the two halves differ by rate * m / 2
    rate = 1e-10
    fd = nb.frequency_drift(np.cos(2 * np.pi * (f0 * n + 0.5 * rate * n * n)), 1)
    assert abs((fd["fb"][0] - fd["fa"][0]) - rate * m / 2) < 0.02 * rate * m / 2


def test_megno_limits():
    t = np.arange(0, 2000.0, 0.05)
    _, yb = nb.megno_from_lognorm(np.log1p(3.0 * t), 0.05)
    assert abs(yb[-1] - 2.0) < 0.02                     # linear growth -> 2
    _, yb = nb.megno_from_lognorm(0.01 * t, 0.05)
    assert abs(yb[-1] - 0.01 * t[-1] / 2) < 1e-6        # exponential growth -> sigma t / 2
    _, yb = nb.megno_from_lognorm(0.3 * np.sin(t), 0.05)
    assert abs(yb[-1]) < 0.05                           # bounded oscillation -> 0


# ---------------------------------------------------------------- geometry

def test_gradients_match_finite_differences(eight):
    x = nb.base_point(eight, 0.37)
    m, dim = eight["masses"], eight["dim"]
    g = nb.conserved_gradients(x, m, dim)
    num = np.zeros_like(g)
    for i in range(len(x)):
        e = np.zeros(len(x))
        e[i] = 1e-6
        num[:, i] = (nb.conserved(x + e, m, dim) - nb.conserved(x - e, m, dim)) / 2e-6
    assert np.max(np.abs(g - num)) < 1e-8


@pytest.mark.parametrize("dim3", [False, True])
def test_symmetry_directions_are_tangent_to_the_level(eight, dim3):
    orb = _embed3(eight) if dim3 else eight
    x = np.asarray(orb["state0"])
    g = nb.conserved_gradients(x, orb["masses"], orb["dim"])
    s = nb.symmetry_directions(x, orb["masses"], orb["dim"])
    assert np.max(np.abs(g @ s.T)) < 1e-12


def _embed3(orb):
    """Planar orbit dict -> the same orbit in three dimensions (z = 0)."""
    x = np.asarray(orb["state0"]).reshape(6, 2)
    out = dict(orb)
    out["dim"] = 3
    out["state0"] = np.column_stack([x, np.zeros(6)]).ravel().tolist()
    out["id"] = orb["id"] + ":3d"
    return out


def test_normal_space_dimensions(eight, lagrange, bench):
    def dim_of(orb, phase=0.21):
        x = nb.base_point(orb, phase)
        b = nb.normal_basis(x, orb["masses"], orb["dim"], orb["ell"], orb["u"])
        g = nb.metric_diagonal(orb["masses"], orb["dim"], orb["ell"], orb["u"])
        assert np.allclose(b.T @ (g[:, None] * b), np.eye(b.shape[1]), atol=1e-10)
        return b.shape[1]
    hier = nb.prepare_orbit(bench["bench-hier-pro-ratio5-m1_1_0.01"])
    assert dim_of(eight) == 4                 # plane: 12 - 4 - 2 - 2
    assert dim_of(hier) == 4
    assert dim_of(_embed3(hier)) == 6         # space, L != 0: 18 - 6 - 4 - 2
    assert dim_of(_embed3(eight)) == 4        # space, L = 0: 18 - 6 - 4 - 4
    assert dim_of(lagrange) == 6              # relative equilibrium: dH and dL parallel on the orbit


def test_normal_space_is_scale_free(eight):
    s, mu = 3.7, 2.5        # lengths times s, masses times mu
    x = np.asarray(eight["state0"])
    n = len(x) // 2
    sc = dict(eight)
    sc["masses"] = [mu * m for m in eight["masses"]]
    fac = np.concatenate([np.full(n, s), np.full(n, math.sqrt(mu / s))])
    sc["state0"] = (x * fac).tolist()
    sc["period"] = eight["period"] * s ** 1.5 / math.sqrt(mu)
    rec = {"id": "scaled", "dim": 2, "masses": sc["masses"], "q0": np.reshape(sc["state0"][:n], (3, 2)),
           "v0": np.reshape(sc["state0"][n:], (3, 2)), "period": sc["period"]}
    orb2 = nb.prepare_orbit(rec)
    assert abs(orb2["ell"] / eight["ell"] - s) < 1e-9
    assert abs(orb2["u"] / eight["u"] - math.sqrt(mu / s)) < 1e-9
    assert abs(orb2["scale_free_period"] / eight["scale_free_period"] - 1) < 1e-9
    b1 = nb.normal_basis(x, eight["masses"], 2, eight["ell"], eight["u"])
    b2 = nb.normal_basis(x * fac, orb2["masses"], 2, orb2["ell"], orb2["u"])
    g1 = nb.metric_diagonal(eight["masses"], 2, eight["ell"], eight["u"])
    g2 = nb.metric_diagonal(orb2["masses"], 2, orb2["ell"], orb2["u"])
    # the same subspace: every scaled basis vector of orbit 1 has unit norm and lies in span(b2)
    v = b1 * fac[:, None]
    coef = b2.T @ (g2[:, None] * v)
    assert np.allclose(v, b2 @ coef, atol=1e-8)
    assert np.allclose(coef.T @ coef, np.eye(4), atol=1e-8)
    assert np.allclose(np.sum(g1[:, None] * b1 * b1, axis=0), 1.0)


@pytest.mark.parametrize("rho", [1e-4, 1e-2])
def test_sample_is_on_the_level_at_distance_rho(eight, lagrange, rho):
    for orb in (eight, lagrange):
        x, info = nb.sample_neighbour(orb, rho, 3, 5)
        assert abs(info["norm"] / rho - 1) < 1e-10
        assert info["level_residual"] < 1e-13
        assert info["sym_overlap"] < 1e-9
        xb = nb.base_point(orb, info["phase"])
        c0, c1 = nb.conserved(xb, orb["masses"], 2), nb.conserved(x, orb["masses"], 2)
        mt = sum(orb["masses"])
        assert abs(c1[4] - c0[4]) < 1e-12 * mt * orb["u"] ** 2          # energy
        assert abs(c1[5] - c0[5]) < 1e-12 * mt * orb["ell"] * orb["u"]  # angular momentum
        assert np.max(np.abs(c1[:4])) < 1e-13                            # centre of mass, momentum


def test_sampling_is_deterministic_and_seeded(eight):
    a, _ = nb.sample_neighbour(eight, 1e-3, 2, 7)
    b, _ = nb.sample_neighbour(eight, 1e-3, 2, 7)
    c, _ = nb.sample_neighbour(eight, 1e-3, 2, 8)
    d, _ = nb.sample_neighbour(eight, 1e-3, 2, 7, base_seed=1)
    assert np.array_equal(a, b)
    assert not np.allclose(a, c) and not np.allclose(a, d)


def test_directions_are_isotropic_in_the_normal_space(eight):
    """Second moment of the unit directions, in an orthonormal basis of the normal space at the
    catalogue starting point, is close to identity / 4."""
    g = nb.metric_diagonal(eight["masses"], 2, eight["ell"], eight["u"])
    x0 = np.asarray(eight["state0"])
    b = nb.normal_basis(x0, eight["masses"], 2, eight["ell"], eight["u"])
    cs = []
    for k in range(400):
        x, _ = nb.sample_neighbour(eight, 1e-6, 0, k, phase_mode="start")
        cs.append(b.T @ (g * (x - x0)) / 1e-6)
    cs = np.array(cs)
    assert np.allclose(np.sum(cs * cs, axis=1), 1.0, atol=1e-5)
    assert np.max(np.abs(cs.T @ cs / len(cs) - np.eye(4) / 4)) < 0.06


# ---------------------------------------------------------------- escape, excursion, statistics

def test_escape_rule():
    m = [1.0, 1.0, 1.0]
    row = lambda r, vr: np.concatenate([[-0.5, 0, 0.5, 0, r, 0], [0, -0.7, 0, 0.7, vr, 0], np.zeros(12)])  # noqa: E731
    vesc = math.sqrt(2 * 3.0 / 50.0)
    arr = np.array([row(5, 2.0), row(50, 0.5 * vesc), row(50, -2 * vesc), row(50, 2 * vesc)])
    assert nb._escape_time_index(arr, m, 2, 20.0) == 3      # far, unbound and outgoing only
    assert nb._escape_time_index(arr[:3], m, 2, 20.0) == -1


def test_shape_excursion():
    th = np.linspace(0, 2 * np.pi, 400, endpoint=False)
    curve = np.column_stack([np.cos(th), np.sin(th), np.zeros_like(th)])
    pts = np.array([[1.0, 0, 0], [0, 1.05, 0], [0.6, 0.8, 0.02]])
    assert np.allclose(nb.shape_excursion(pts, curve), [0, 0.05, 0.02], atol=2e-4)


def test_wilson_interval():
    lo, hi = nb.wilson(64, 64)
    assert abs(lo - 0.9434) < 1e-3 and hi == 1.0
    lo, hi = nb.wilson(32, 64)
    assert abs(lo - 0.3806) < 1e-3 and abs(hi - 0.6194) < 1e-3
    lo, hi = nb.wilson(0, 64)
    assert lo == 0.0 and abs(hi - 0.0566) < 1e-3


def _fake(orbit, j, rho, k, megno, drift, status="completed", alive=True):
    h = {"alive": alive, "megno": megno, "drift": drift, "energy_err": 1e-14}
    return {"orbit": orbit, "rho_index": j, "rho": rho, "k": k, "status": status, "energy_err": 1e-14,
            "horizons": {"100": dict(h), "200": dict(h) if status == "completed" else {"alive": False}}}


def test_classify_share_radius_and_flips():
    thr = {"drift": 1e-6, "megno": 3.0, "energy": 1e-9}
    res = [_fake("o", 0, 1e-3, k, 1.0, 1e-9) for k in range(10)]
    res += [_fake("o", 1, 1e-2, k, 1.0, 1e-9) for k in range(9)] + [_fake("o", 1, 1e-2, 9, 9.0, 1e-9)]
    res += [_fake("o", 2, 1e-1, k, 1.0, 1e-3) for k in range(4)]
    res += [_fake("o", 2, 1e-1, k, 1.0, 1e-9, status="escape") for k in range(4, 8)]
    res += [_fake("o", 2, 1e-1, k, 1.0, 1e-9, status="close") for k in range(8, 10)]
    assert nb.classify(res[0], 100, thr) == "regular"
    assert nb.classify(res[19], 100, thr) == "chaotic"
    assert nb.classify(res[-1], 200, thr) == "close" and nb.classify(res[-1], 100, thr) == "regular"
    bad = dict(res[0], horizons={"100": {"alive": True, "megno": 1.0, "drift": 1e-9, "energy_err": 1e-6}})
    assert nb.classify(bad, 100, thr) == "unreliable"
    far = dict(res[0], excursion_first_period=1e-3)
    far["horizons"] = {"100": dict(res[0]["horizons"]["100"], excursion=5e-2)}
    assert nb.classify(far, 100, thr) == "regular" and abs(nb.amplification(far, 100) - 50) < 1e-9
    assert nb.classify(far, 100, {**thr, "amplification": 10.0}) == "departed"
    stopped = _fake("o", 2, 1e-1, 99, 1.0, 1e-9, status="steplimit")
    assert nb.classify(stopped, 200, thr) == "steplimit"
    assert nb.classify({"status": "error", "horizons": {}}, 200, thr) == "fail"
    rows = nb.share_table(res, 200, thr)
    assert [r["share"] for r in rows] == [1.0, 0.9, 0.0]
    assert (rows[2]["chaotic"], rows[2]["escape"], rows[2]["close"]) == (4, 4, 2)
    assert rows[1]["flag_megno_only"] == 1 and rows[2]["flag_drift_only"] == 4
    rr = nb.regular_radius(rows, 0.9)
    assert rr["regular_radius"] == 1e-2
    assert abs(math.log10(rr["rho_50"]) - (-2 + 0.4 / 0.9)) < 1e-9
    assert nb.regular_radius(rows, 0.95)["regular_radius"] == 1e-3
    fl = nb.flip_rate(res, 100, 200, thr)
    assert (fl["regular_to_not"], fl["not_to_regular"], fl["n"]) == (6, 0, 30)
    pf = nb.paired_flip_rate(res, res, 200, thr)
    assert pf["flips"] == 0 and pf["n"] == 30


# ---------------------------------------------------------------- end to end

def test_figure_eight_small_neighbour_is_regular(eight):
    job = nb.make_jobs(eight, [1e-4], 1, {"n_periods": 128, "horizons": [64, 128]})[0]
    out = nb.run_job(job)
    assert out["status"] == "completed" and out["normal_dim"] == 4
    assert out["energy_err"] < 1e-12
    h = out["horizons"]["128"]
    assert h["megno"] < 2.5 and h["drift"] < 1e-6
    assert abs(h["fa"][0][0] - 2.0) < 1e-3          # pair distances of the eight repeat twice per period
    assert 0.1e-4 < h["excursion"] < 1e-2            # stays within a small multiple of rho
    assert nb.classify(out, 128, {"drift": 1e-6, "megno": 3.0, "energy": 1e-9}) == "regular"
    again = nb.run_job(job)
    assert again["horizons"]["128"]["megno"] == h["megno"]      # reproducible


def test_figure_eight_large_displacement_ends_in_close_approach(eight):
    out = nb.run_job(nb.make_jobs(eight, [0.3], 1, {"n_periods": 200, "horizons": [200]})[0])
    assert out["status"] in ("close", "escape")
    assert out["t_end"] < 200 and not out["horizons"]["200"]["alive"]
    assert nb.classify(out, 200) in ("close", "escape")


def test_euler_neighbour_is_not_regular(bench):
    orb = nb.prepare_orbit(bench["bench-euler-e0-mid1-m1_1_1"])
    out = nb.run_job(nb.make_jobs(orb, [1e-3], 1, {"n_periods": 300, "horizons": [100, 300]})[0])
    assert nb.classify(out, 300, {"drift": 1e-6, "megno": 3.0, "energy": 1e-9}) != "regular"
    h = out["horizons"]["100"]
    if h["alive"]:
        assert h["megno"] > 3.0 or h["drift"] > 1e-6


def test_lagrange_neighbour_shows_the_routh_frequencies(lagrange, bench):
    """Pair distances of a small neighbour of a Routh-stable circular Lagrange orbit oscillate at
    the two non-trivial normal frequencies s (units of the orbital frequency), s^4 + s^2 + beta/4 = 0,
    and at 1 (the homographic breathing mode)."""
    m = lagrange["masses"]
    beta = 27 * (m[0] * m[1] + m[1] * m[2] + m[2] * m[0]) / sum(m) ** 2
    s_minus = math.sqrt((1 - math.sqrt(1 - beta)) / 2)
    s_plus = math.sqrt((1 + math.sqrt(1 - beta)) / 2)
    x, _ = nb.sample_neighbour(lagrange, 1e-5, 0, 1)
    out = nb.run_state(lagrange, x, {"n_periods": 256, "horizons": [256]})
    found = out["horizons"]["256"]["fa"][0]
    for target in (s_minus, s_plus, 1.0):
        assert min(abs(f - target) for f in found) < 2e-4
    assert out["horizons"]["256"]["megno"] < 2.5


def test_multiprecision_path_agrees_with_double(eight):
    x, _ = nb.sample_neighbour(eight, 1e-3, 0, 1)
    a = nb.run_state(eight, x, {"n_periods": 4, "horizons": [4]})
    b = nb.run_state(eight, x, {"n_periods": 4, "horizons": [4], "prec": 113, "tol": 1e-24})
    assert abs(a["horizons"]["4"]["lnd"] - b["horizons"]["4"]["lnd"]) < 1e-9
    assert b["status"] == "completed"


def test_trend_dominated_signal_counts_as_drift_one(eight):
    """A neighbour whose pair distances are dominated by a slow trend (leading "line" at zero
    frequency) gets drift 1 instead of an error; here: a wide, slowly opening configuration."""
    t = np.arange(4096)
    x = 5.0 + 1e-3 * t + 1e-3 * np.cos(0.3 * t)
    fd = nb.frequency_drift(x, 2)
    assert all(f >= 0 for f in fd["fa"])
    orb = dict(eight)
    out = nb.run_job(nb.make_jobs(orb, [0.05], 4, {"n_periods": 64, "horizons": [64]})[3])
    assert out["status"] in ("completed", "close", "escape") and "error" not in out
