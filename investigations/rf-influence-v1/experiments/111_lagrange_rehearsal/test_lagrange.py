"""Tests of experiment 111 (DEVELOPMENT PHASE). Run from the campaign folder (about 15 seconds):

    .env/bin/python -B -m pytest experiments/111_lagrange_rehearsal/test_lagrange.py -q

No test computes anything on a test candidate: tests that integrate use grid points, the stored
pilot files, or development orbits of the replication sets R3 and R4.
"""
import json
import math
import pathlib
import sys

import pytest

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import l_lib as L  # noqa: E402
from l_lib import dyn, lf, np, rrt  # noqa: E402

GRID_POINTS = [(0.30, 0.2, 0.3), (0.95, 0.5, 0.12), (0.12, 0.05, 0.55), (1.2, 1.0, 0.2)]


def test_masses_from_gives_the_requested_beta_and_ratio():
    for b, q, _ in GRID_POINTS + [(0.08, 10 ** -1.5, 0.1), (1.25, 1.0, 0.6)]:
        m = lf.masses_from(b, q)
        assert abs(sum(m) - 1.0) < 1e-15
        assert m[0] > 0.9 and m[0] > m[1] >= m[2] > 0
        assert abs(lf.beta_of(m) - b) < 1e-13
        assert abs(m[2] / m[1] - q) < 1e-13


def test_record_has_the_campaign_format_and_rests_at_the_centre_of_mass():
    rec = lf.record(0.3, 0.2, 0.3)
    assert set(rrt.REC_KEYS) <= set(rec)
    slim = rrt.slim_rec(rec)
    assert slim["relative_rotation"] == 0.0 and slim["dim"] == 2
    m = np.array(rec["masses"])
    assert np.abs((m[:, None] * np.array(rec["q0"])).sum(0)).max() < 1e-16
    assert np.abs((m[:, None] * np.array(rec["v0"])).sum(0)).max() < 1e-16
    assert abs(rec["period"] - 2 * math.pi) < 1e-15
    with pytest.raises(ValueError):
        lf.record(0.3, 0.2, 0.0)          # e = 0 is a relative equilibrium: excluded


@pytest.mark.parametrize("b,q,e", GRID_POINTS)
def test_closed_form_state_equals_the_integrated_orbit(b, q, e):
    rec = lf.record(b, q, e)
    s0 = dyn.flatten(rec["q0"], rec["v0"])
    T = rec["period"]
    fr = np.array([0.2, 0.5, 0.77, 1.0])
    arr = dyn.propagate(s0, rec["masses"], T, 2, grid=np.concatenate([[0.0], fr * T]))[1:]
    for f, x in zip(fr, arr):
        qq, vv = lf.state_at(rec["masses"], e, f * T)
        # linearly unstable members amplify rounding errors; 1e-9 is far above that for these four
        assert np.abs(np.concatenate([qq.ravel(), vv.ravel()]) - x).max() < 1e-9
    assert np.abs(arr[-1] - s0).max() < 1e-9
    assert abs(dyn.energy(s0, rec["masses"], 2) / rec["given"]["energy_closed_form"] - 1) < 1e-13
    lz = float(np.ravel(dyn.angular_momentum(s0, rec["masses"], 2))[-1])      # (0, 0, L_z) for a planar state
    assert abs(lz / rec["given"]["angular_momentum_closed_form"] - 1) < 1e-13


def test_triangle_stays_equilateral_along_the_closed_form():
    m = lf.masses_from(0.4, 0.3)
    for t in (0.0, 1.0, 2.5, 4.0):
        qq, _ = lf.state_at(m, 0.4, t)
        d = [np.linalg.norm(qq[i] - qq[j]) for i, j in ((0, 1), (0, 2), (1, 2))]
        assert max(d) - min(d) < 1e-14


def test_labeller_angles_tend_to_the_circular_formula_at_small_e():
    cfg, _ = L.frozen_config()
    b = 0.3
    diffs = []
    for e in (0.01, 0.02):
        rec = lf.record(b, 0.2, e, rid="lag111-G-test-e%g" % e)
        lab = rrt.label_work({"id": rec["id"], "rec": rrt.slim_rec(rec), "cfg": cfg["labels"]})
        assert lab["verdict"] == "stable"
        a = sorted(min(x % 1, 1 - x % 1) for x in lab["angles_turns"])
        diffs.append(max(abs(x - y) for x, y in zip(a, lf.routh_angles(b))))
    assert diffs[0] < 1e-3
    assert 3.5 < diffs[1] / diffs[0] < 4.5          # the difference is of second order in e


def test_lists_are_deterministic_disjoint_and_inside_the_region():
    tp, tp2 = lf.test_params(), lf.test_params()
    assert tp.shape == (lf.N_TEST, 3) and np.array_equal(tp, tp2) and lf.N_TEST >= 400
    pp = lf.pilot_params()
    assert len(pp) == 8 and len({p[0] for p in pp}) == 8
    assert pp == lf.pilot_params()
    R = lf.REGION
    for b, q, e in list(tp) + [p[1:] for p in pp]:
        assert R["beta"][0] <= b <= R["beta"][1] and R["e"][0] <= e <= R["e"][1]
        assert R["log10_q"][0] <= math.log10(q) <= R["log10_q"][1]
    # pilot members come from pool draws, which lie after the test draws in the one stream
    assert lf.check_disjoint()["pilot"] > 0
    assert len({tuple(r) for r in np.round(tp, 12)}) == lf.N_TEST
    tl = lf.test_list()
    assert [r["id"] for r in tl[:2]] == ["lag111-T000", "lag111-T001"] and len({r["id"] for r in tl}) == lf.N_TEST
    assert [r["id"] for r in lf.pilot_list()] == ["lag111-P%d" % j for j in range(8)]


def test_nothing_is_computed_on_a_test_candidate():
    rec = lf.test_list()[0]
    cfg, _ = L.frozen_config()
    with pytest.raises(RuntimeError):
        L.prepare(rec, cfg)
    with pytest.raises(RuntimeError):
        L.predict({"id": rec["id"]})
    with pytest.raises(RuntimeError):
        L.neighbour_with_linear({"orb": {"id": rec["id"]}})
    # and no result file of the experiment names one
    for f in L.OUT.glob("*"):
        if f.suffix in (".json", ".jsonl", ".csv", ".md"):
            assert "lag111-T" not in f.read_text(), f.name


def test_scope_condition():
    def row(verdict="stable", status="ok", om=(0.05, 0.3)):
        return {"label_record": {"verdict": verdict}, "twist": {"status": status, "omega": list(om)}}
    assert L.scope_of(row())["in_scope"]
    assert not L.scope_of(row(verdict="unstable"))["in_scope"]
    assert not L.scope_of(row(status="near_resonance"))["in_scope"]
    s = L.scope_of(row(om=(0.0099, 0.3)))                    # 19.8 turns in 2,000 periods
    assert not s["in_scope"] and s["short_horizon_only"]
    assert L.scope_of(row(om=(0.0099, 0.3)), horizon=8000)["in_scope"]
    assert not L.scope_of(row(om=(0.05, 0.498)))["in_scope"]    # within 0.003 of 1/2
    assert not L.scope_of(row(om=(0.002, 0.3)), horizon=20000)["in_scope"]   # within 0.003 of 0
    assert not L.scope_of(row(om=(0.25, 0.3)))["in_scope"]      # 4 x 0.25 = 1: on a line of order 4


def test_rho50_coding():
    lad = [1e-3, 1e-2, 1e-1]
    mk = lambda sh: [{"rho": r, "share": s} for r, s in zip(lad, sh)]  # noqa: E731
    assert L.rho50_of(mk([1.0, 1.0, 1.0])) == (0.1 * 3, 1)
    assert L.rho50_of(mk([0.4, 0.0, 0.0])) == (1e-3 / 3, -1)
    r, c = L.rho50_of(mk([1.0, 0.0, 0.0]))
    assert c == 0 and abs(r - math.sqrt(1e-3 * 1e-2)) < 1e-12
    r, c = L.rho50_of(mk([1.0, 0.0, 1.0]))                  # lowest downward crossing
    assert c == 0 and r < 1e-2


@pytest.mark.parametrize("set_name", ["R4", "R3"])
def test_predict_reproduces_the_judges_stored_values_on_a_development_orbit(set_name):
    """The wiring of l_lib.predict (K and m, mode projections, kappa_exact, candidates) against
    results/106_refine_judge/predictions.csv for one orbit of a development set."""
    import csv
    prep = L.read_jsonl(L.ROOT / "results" / "090_replication" / set_name / "prep.jsonl")
    stored = {r["orbit_id"]: r for r in csv.DictReader(open(L.ROOT / "results" / "106_refine_judge" / "predictions.csv"))
              if r["set"] == set_name}
    p = next(r for r in prep if r["id"] in stored and (r.get("twist") or {}).get("status") == "ok")
    out = L.predict(p)
    s = stored[p["id"]]
    assert out["K"] == int(s["K"]) and out["m"] == [int(s["m_1"]), int(s["m_2"])]
    assert out["K"] == (3 if set_name == "R3" else 1)
    for mine, theirs in (("rho_geo", "rho_geo"), ("rho_S2", "rho_S2"), ("rho_cov_c", "rho_cov_c"), ("rho_self", "rho_self"),
                         ("rho_geo_K1", "rho_geo_K1"), ("rho_geo_no_fraction", "rho_first_prim")):
        assert abs(out[mine] / float(s[theirs]) - 1.0) < 1e-6, (mine, out[mine], s[theirs])


def test_stored_pilot_files_are_consistent():
    f = L.OUT / "pilot_predictions.json"
    if not f.exists():
        pytest.skip("pilot not run")
    assert L.sha256_file(f) == (L.OUT / "pilot_predictions.sha256").read_text().split()[0]
    P = json.loads(f.read_text())["orbits"]
    assert [o["id"] for o in P] == ["lag111-P%d" % j for j in range(8)]
    for o, (i, b, q, e) in zip(P, lf.pilot_params()):
        assert (o["beta"], o["q"], o["e"]) == (b, q, e)
        assert o["generator_checks"]["closure_after_one_period"] < 1e-12
    rows = L.read_jsonl(L.OUT / "pilot_neighbours.jsonl")
    if rows:
        assert len(rows) == 8 * 17 * 16 and len({r["id"] for r in rows}) == len(rows)
        assert all(r["orbit"].startswith("lag111-P") for r in rows)
        assert all(r["status"] != "error" and "linear_error" not in r for r in rows)
        assert all(abs(r["norm"] / r["rho"] - 1.0) < 1e-9 for r in rows)
