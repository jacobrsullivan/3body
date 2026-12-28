"""Fast tests of rfi.continuation (development-tier data and benchmarks only).

Run from the investigation root:  .env/bin/python -m pytest tests/test_continuation.py -q
"""
import math
import pathlib
import sys

import numpy as np
import pytest

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from rfi import catalog, continuation as co, dynamics as dyn  # noqa: E402

T8 = 6.32591398
# figure-eight with q1 on the x axis (benchmark values turned; refined again in the tests)
Y8 = [1.0, 0.347116888, 0.532724945]


@pytest.fixture(scope="module")
def case2():
    assert catalog.tier("liliao_large", "roadmap_case2") == "dev"
    recs = catalog.load("liliao_large", "roadmap_case2")
    return {r["id"].split(":")[-1]: r for r in recs}


@pytest.fixture(scope="module")
def eight():
    pb = co.EightSymmetricProblem(T8)
    r = co.refine(pb, Y8, [1.0, 1.0, 1.0])
    assert r["converged"]
    return pb, np.asarray(r["y"], float)


def _fd(fun, x, h=1e-6):
    cols = []
    for k in range(len(x)):
        xp, xm = np.array(x, float), np.array(x, float)
        xp[k] += h
        xm[k] -= h
        cols.append((fun(xp) - fun(xm)) / (2 * h))
    return np.array(cols).T


def test_reduce_cyclic_and_pair_types():
    assert co._reduce_cyclic("1223") == "13"
    assert co._reduce_cyclic("2112") == ""
    assert co._reduce_cyclic("231231") == "123123"
    assert co.pair_types(1.4, 0.81) == "EE"          # figure-eight like
    assert co.pair_types(0.0, 3.0) == "CC"
    assert co.pair_types(2.5 - 0.6, 2.0 - 1.5) == "EH"     # rho = 2.5, -0.6
    assert co.pair_types(-2.5 + 0.6, 2.0 - 1.5) == "EI"
    mk = lambda r1, r2: {"rho": [r1, r2], "disc": (r1 - r2) ** 2}  # noqa: E731
    assert co.which_crossing(mk(1.99, -0.5), mk(2.01, -0.5)) == "2-rho1"
    assert co.which_crossing(mk(1.0, -1.99), mk(1.0, -2.01)) == "2+rho2"
    assert co.which_crossing(mk(1.0, -1.0), mk(1.1, -0.9)) is None


def test_jacobians_against_finite_differences(case2):
    rec = case2["10.0000_5.0000"]
    y, th = co.CollinearProblem.from_record(rec)
    m = np.array(rec["masses"], float)
    for mode in ("half", "full"):
        pb = co.CollinearProblem(th, mode)
        F, Jy, Jm = pb.eval(y, m, mass_deriv=True)
        assert np.max(np.abs(Jy - _fd(lambda v: pb.eval(v, m)[0], y))) < 2e-6 * (1 + np.max(np.abs(Jy)))
        assert np.max(np.abs(Jm - _fd(lambda v: pb.eval(y, v)[0], m))) < 2e-6 * (1 + np.max(np.abs(Jm)))
    pb8 = co.EightSymmetricProblem(T8)
    m8 = np.array([1.0, 1.0, 1.0])
    F, Jy, Jm = pb8.eval(Y8, m8, mass_deriv=True)
    assert np.max(np.abs(Jy - _fd(lambda v: pb8.eval(v, m8)[0], Y8))) < 1e-6
    fd3 = (pb8.eval(Y8, [1, 1, 1 + 1e-6])[0] - pb8.eval(Y8, [1, 1, 1 - 1e-6])[0]) / 2e-6
    assert np.max(np.abs(Jm[:, 2] - fd3)) < 1e-6
    z = pb8.state(Y8, m8)
    fs = co.FullStateProblem((("T", T8), ("L", 0.0)), z, m8)
    yy = np.concatenate([z, [T8, 0.01]]) + 1e-3 * np.sin(np.arange(14))
    mm = np.array([1.01, 0.98, 1.02])
    F, Jy, Jm = fs.eval(yy, mm, mass_deriv=True)
    assert np.max(np.abs(Jy - _fd(lambda v: fs.eval(v, mm)[0], yy))) < 1e-5 * (1 + np.max(np.abs(Jy)))
    assert np.max(np.abs(Jm - _fd(lambda v: fs.eval(yy, v)[0], mm))) < 1e-5 * (1 + np.max(np.abs(Jm)))


def test_refine_catalogue_orbits_to_roundoff(case2):
    for tag in ("0.1000_0.1000", "10.0000_5.0000", "2.5000_37.9000"):
        rec = case2[tag]
        y, th = co.CollinearProblem.from_record(rec)
        m = np.array(rec["masses"], float)
        z_cat = dyn.flatten(rec["q0"], rec["v0"])
        assert np.max(np.abs(co.CollinearProblem(th).state(y, m) - z_cat)) < 1e-14
        assert dyn.closure_error(z_cat, m, y[3], 2, th) > 1e-11            # catalogue accuracy
        rh = co.refine(co.CollinearProblem(th, "half"), y, m)
        rf = co.refine(co.CollinearProblem(th, "full"), y, m)
        assert rh["converged"] and rf["converged"]
        yh = np.asarray(rh["y"], float)
        assert np.max(np.abs(yh - np.asarray(rf["y"], float))) < 1e-10
        assert np.max(np.abs(yh - y)) < 1e-6                                # same orbit
        assert dyn.closure_error(co.CollinearProblem(th).state(yh, m), m, yh[3], 2, th) < 2e-12


def test_figure_eight_refine_and_stability(eight):
    pb, y = eight
    z = pb.state(y, [1, 1, 1])
    assert dyn.closure_error(z, [1, 1, 1], T8, 2) < 1e-13
    st = co.stability(z, [1, 1, 1], T8, 0.0)
    # rotation numbers of Simo (read in data/benchmarks/PROVENANCE.md, tag [FT preprint])
    rho = [2 * math.cos(2 * math.pi * 0.008422724708131), 2 * math.cos(2 * math.pi * 0.298092529004750)]
    assert abs(st["rho"][0] - rho[0]) < 1e-9 and abs(st["rho"][1] - rho[1]) < 1e-9
    assert st["types"] == "EE"
    fp = co.fingerprint(z, [1, 1, 1], T8)
    assert fp["n_syz"] == 6 and fp["key"].endswith("|0,0,0") and len(fp["syz_reduced"]) == 6


def test_full_state_problem_agrees_with_symmetric(eight):
    pb, y = eight
    m = [1.0, 1.0, 0.9999]
    ys = np.asarray(co.refine(pb, y, m)["y"], float)
    z = pb.state(ys, m)
    for cons in ((("T", T8), ("theta", 0.0)), (("T", T8), ("L", 0.0))):
        fs = co.FullStateProblem(cons, pb.state(y, [1, 1, 1]), [1, 1, 1])
        r = co.refine(fs, list(pb.state(y, [1, 1, 1])) + [T8, 0.0], m)
        assert r["converged"]
        yf = np.asarray(r["y"], float)
        # same orbit up to the phase / orientation gauge: compare invariants and stability
        a = co.scale_invariants(z, m, T8)
        b = co.scale_invariants(yf[:12], m, yf[12])
        assert abs(a["E"] - b["E"]) < 1e-10 and abs(b["L"]) < 1e-10 and abs(yf[13]) < 1e-10
        sa, sb = co.stability(z, m, T8, 0.0), co.stability(yf[:12], m, yf[12], yf[13])
        assert abs(sa["a"] - sb["a"]) < 1e-8 and abs(sa["b"] - sb["b"]) < 1e-8


def test_natural_and_arclength_reach_a_catalogue_point(case2):
    seed, tgt = case2["10.0000_5.0000"], case2["10.4000_5.3000"]
    y0, th = co.CollinearProblem.from_record(seed)
    yt, _ = co.CollinearProblem.from_record(tgt)
    pb = co.CollinearProblem(th)
    path = co.MassPath.between(seed["masses"], tgt["masses"])
    ends = []
    for method in ("arclength", "natural"):
        res = co.continue_path(pb, path, y0, 0.0, 1.0, ds=0.1, method=method)
        assert res["status"] == "reached"
        assert len({p["fp"]["key"] for p in res["points"]}) == 1
        ends.append(np.array(res["points"][-1]["y"]))
        assert np.max(np.abs(ends[-1] - yt)) < 1e-7            # the catalogue row, to its accuracy
        assert res["points"][-1]["stab"]["closure"] < 1e-12
    assert np.max(np.abs(ends[0] - ends[1])) < 1e-10


def test_figure_eight_stable_interval_ends(eight):
    """Lower end (multiplier pair through +1, no fold) and upper end (fold) of the linearly
    stable interval in m3 with m1 = m2 = 1; reference values computed by the benchmark agent
    (data/benchmarks/PROVENANCE.md, tag [NUM]): 0.999879110 and 1.000040301."""
    pb, y = eight
    path = co.MassPath([1, 1, 1], [0, 0, 1])
    mg = lambda sol: co.stability(sol["state"], sol["masses"], sol["T"], sol["theta"])["margin"]  # noqa: E731
    down = co.continue_path(pb, path, y, 0.0, -1.5e-4, ds=5e-5, ds_max=2e-4, with_fingerprint=False)
    assert down["status"] == "reached" and not [e for e in down["events"] if e["type"] == "fold"]
    i = [e["i"] for e in down["events"] if e["type"] == "stability_change"][0]
    lo = co.locate_root(pb, path, down["points"][i], down["points"][i + 1], mg)
    assert abs(1 + lo["lam"] - 0.999879110) < 2e-9
    up = co.continue_path(pb, path, y, 0.0, 1.0, ds=5e-5, ds_max=2e-4, with_fingerprint=False,
                          stop=lambda pt: "past_fold" if pt["t_lam"] < -0.005 else None)
    assert up["status"] == "stopped:past_fold"
    assert [e for e in up["events"] if e["type"] == "fold"]
    i = [e["i"] for e in up["events"] if e["type"] == "stability_change"][0]
    hi = co.locate_root(pb, path, up["points"][i], up["points"][i + 1], mg)
    assert abs(1 + hi["lam"] - 1.000040301) < 2e-9
    assert max(p["lam"] for p in up["points"]) < 4.0301e-5       # nothing beyond the fold


def test_second_representation_is_the_same_orbit(case2):
    rec = case2["10.0000_5.0000"]
    y, th = co.CollinearProblem.from_record(rec)
    m = np.array(rec["masses"], float)
    pb = co.CollinearProblem(th)
    y1 = np.asarray(co.refine(pb, y, m)["y"], float)
    z1 = pb.state(y1, m)
    h = co.half_period_test(z1, m, y1[3], th)
    assert h["offaxis"] < 1e-11 and abs(h["ratio"] - 1) > 1e-3
    r2 = co.refine(pb, h["second"], m)
    assert r2["history"][0][0] < 1e-10                          # already a solution
    z2 = pb.state(np.asarray(r2["y"], float), m)
    s1, s2 = co.stability(z1, m, y1[3], th), co.stability(z2, m, r2["y"][3], th)
    assert abs(s1["a"] - s2["a"]) < 1e-8 and abs(s1["b"] - s2["b"]) < 1e-8
    i1, i2 = co.scale_invariants(z1, m, y1[3]), co.scale_invariants(z2, m, r2["y"][3])
    assert abs(i1["T_E32"] / i2["T_E32"] - 1) < 1e-11


def test_multiprecision_refinement(case2):
    rec = case2["2.5000_37.9000"]                 # short period, cheap in multiprecision
    y, th = co.CollinearProblem.from_record(rec)
    m = [2.5, 37.9, 1.0]
    pb = co.CollinearProblem(th)
    yd = co.refine(pb, y, m)["y"]
    r = co.refine(pb, yd, m, prec=113)
    assert r["converged"] and r["residual"] < 1e-28
    assert max(abs(float(a) - float(b)) for a, b in zip(r["y"], yd)) < 1e-11
    z = pb.state([float(v) for v in r["y"]], m)
    s = co.stability_mp(z, m, r["y"][3], th, 113)
    sd = co.stability(z, m, float(r["y"][3]), th)
    assert abs(s["margin"] - sd["margin"]) < 1e-8
