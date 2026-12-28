"""Tests of experiment 105 (DEVELOPMENT phase). They reproduce the numbers of the README from the
stored inputs. Run from the campaign folder:
    .env/bin/python -m pytest experiments/105_refine_geometry/test_g105.py -q
(about 40 s; delete experiments/105_refine_geometry/__pycache__ afterwards if one was written).
Needs results/104_dev_master/dev_orbits.parquet and the outputs of steps g01, g02, g06, g03, g04.
"""
import json
import math
import os
import pathlib
import sys

os.environ.setdefault("PYTHONDONTWRITEBYTECODE", "1")
sys.dont_write_bytecode = True
HERE = pathlib.Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
import pytest  # noqa: E402

import g_geom as GG  # noqa: E402
import g_lib as GL  # noqa: E402
import g_recommended as GR  # noqa: E402
import g_score as GS  # noqa: E402
from g_lib import M  # noqa: E402


@pytest.fixture(scope="module")
def tables():
    D = pd.read_parquet(GL.MASTER / "dev_orbits.parquet")
    D = D[D["set"].isin(GL.SETS_USED)].reset_index(drop=True)
    C = pd.read_parquet(GL.OUT / "candidates.parquet")
    C = D[["set", "orbit_id"]].merge(C, on=["set", "orbit_id"], validate="one_to_one")
    return D, C


def test_lines_single_circuit():
    tau_hat = np.array([[-3.0, 1.0], [1.0, 2.0]])
    near = GG.resonance_lines((0.26, 0.38), (-1, 1), tau_hat, 4, "near")
    both = GG.resonance_lines((0.26, 0.38), (-1, 1), tau_hat, 4, "both")
    assert len(near) == 18 and len(both) == 33          # of the 20 vectors, (2,-2)=0 and (0,4)=2 lie on (1,-1)=0 and (0,2)=1
    by = {(ln["k"], ln["n"]): ln for ln in both}
    assert by[((1, 0), 0)]["d"] == pytest.approx(-0.26) and by[((1, 0), 1)]["side"] == "far"
    assert by[((1, 1), 1)]["type"] == "exch" and by[((1, -1), 0)]["type"] == "joint"      # sigma = (-1, +1)
    assert by[((4, 0), 1)]["type"] == "single" and by[((4, 0), 1)]["d"] == pytest.approx(1 - 4 * 0.26)
    g = by[((1, 2), 1)]["g"]
    assert g == pytest.approx(tau_hat.T @ np.array([1.0, 2.0]) / (1 - 0.26 - 0.76))


def test_lines_three_circuits():
    """omega = 3 omega' - m with m = (2, 1): the line omega_1 = 0 of the record is the line
    (3, 0) = 2 of the primitive orbit (order 3); (3, -1) = 0 of the record is not a line of order
    <= 4 of the primitive orbit."""
    tau_hat = np.array([[-3.0, 1.0], [1.0, 2.0]])
    lines = GG.resonance_lines((0.012, 0.104), (-1, -1), tau_hat, 4, "near", 3, (2, 1))
    keys = {(ln["k"], ln["n"]): ln for ln in lines}
    assert ((3, 0), 0) in keys and keys[((3, 0), 0)]["order"] == 3
    assert ((1, 0), 0) not in keys and ((3, -1), 0) not in keys
    for ln in lines:
        assert (ln["n"] + 2 * ln["k"][0] + ln["k"][1]) % 3 == 0


def test_weighted_median_and_never():
    v = np.array([3.0, 1.0, 2.0, np.inf])
    assert GG.wquantile(v, np.full(4, 0.25), 0.5) == 2.0
    assert GG.wquantile(np.array([1.0, np.inf, np.inf]), np.full(3, 1 / 3), 0.5) == math.inf


def test_S2_is_the_two_axis_rays(tables):
    """rho_S2 of the master table = the nearer of the two points where the rays along the axes
    (all of kappa_exact in one mode) meet their first near line."""
    D, _ = tables
    for _, r in D.groupby("set").head(4).iterrows():
        sg = (int(r["sigma_1"]), int(r["sigma_2"]))
        tau = np.array([[r["tau_11"], r["tau_12"]], [r["tau_21"], r["tau_22"]]])
        near = GG.resonance_lines((r["omega_1"], r["omega_2"]), sg, tau * r["U"], 4, "near")
        rays = [2 * math.pi * r["kappa_exact"] * np.array(e) / r["U"] for e in ((sg[0], 0.0), (0.0, sg[1]))]
        mine = min(GG.radius_ray(a, near, GG.select(near)) for a in rays)
        assert mine == pytest.approx(r["rho_S2"], rel=1e-9)
        assert GG.rho_S2((r["omega_1"], r["omega_2"]), sg, tau, r["U"], r["kappa_exact"])[1] == pytest.approx(r["S2"], rel=1e-12)


def test_tuned_numbers():
    t = json.loads((GL.OUT / "tuned.json").read_text())
    assert (t["f12"], t["f3"], t["f4_fixed"]) == (GR.F12, GR.F3, 1.0) == (0.25, 0.5, 1.0)
    assert t["n_orbits"] == 137 and "opened family only" in t["fitted_on"]


def test_recommended_function_reproduces_candidates(tables):
    D, C = tables
    P = pd.read_csv(GL.OUT / "primitive.csv").set_index(["set", "orbit_id"])
    pick = D.groupby("set").head(3)
    for i, r in pick.iterrows():
        cm = np.load(GL.CMODES / f"{r['set']}__{M.safe_name(r['orbit_id'])}.npz")
        p = P.loc[(r["set"], r["orbit_id"])]
        tau = np.array([[r["tau_11"], r["tau_12"]], [r["tau_21"], r["tau_22"]]])
        v = GR.rho_geo((r["omega_1"], r["omega_2"]), (int(r["sigma_1"]), int(r["sigma_2"])), tau, r["U"], cm["c"], cm["w"],
                       int(p["prim_mult"]), (int(p["m_1"]), int(p["m_2"])))
        assert v == pytest.approx(C.loc[i, "frac_prim"], rel=1e-12)


def test_end_to_end_from_prep(tables):
    D, C = tables
    banned = M.test_orbit_ids()
    for name, idx in (("opened", 3), ("R3", 5)):
        o = M.orbit_list(name)[idx]
        assert o["id"] not in banned
        p = M.prep_by_id(name)[o["id"]]
        v = GR.rho_geo_from_prep(p["orb"], p["twist"])
        ref = C[(C["set"] == name) & (C["orbit_id"] == o["id"])]["frac_prim"].iloc[0]
        assert v == pytest.approx(ref, rel=1e-9)


def test_no_test_orbit_was_computed_on(tables):
    D, C = tables
    banned = M.test_orbit_ids()
    assert len(banned) > 2000 and not (set(C["orbit_id"]) & banned)
    assert len(C) == 401 and set(C["set"]) == set(GL.SETS_USED)


EXPECTED = {   # set: median, half width, Spearman, near accuracy, orbits scored, near pairs (README table 7.1)
    "frac_prim": {"opened": (-0.020, 0.187, 0.925, 0.845, 137, 278), "R4": (-0.108, 0.126, 0.943, 0.823, 48, 96),
                  "pilot2": (-0.097, 0.210, 0.810, 0.820, 29, 61), "R3": (-0.012, 0.122, 0.402, 0.885, 48, 130),
                  "R2b": (0.595, 1.171, 0.202, 0.638, 95, 196), "R2b_long": (0.022, 0.313, 0.889, 0.757, 36, 74)},
    "ref_S2": {"opened": (0.094, 0.229, 0.915, 0.799, 137, 278), "R4": (0.009, 0.159, 0.932, 0.885, 48, 96),
               "pilot2": (-0.007, 0.331, 0.760, 0.770, 29, 61), "R3": (0.275, 0.198, 0.329, 0.738, 48, 130),
               "R2b": (0.847, 1.011, 0.320, 0.592, 95, 196), "R2b_long": (0.321, 0.419, 0.874, 0.662, 36, 74)},
}
EXPECTED_TRANSFER = {"frac_prim": (0.057, 0.130, 0.168), "ref_S2": (0.151, 0.328, 0.263)}   # sd, range, pooled half width


@pytest.mark.parametrize("name", ["frac_prim", "ref_S2"])
def test_table(tables, name):
    D, C = tables
    sc = GS.score_candidate(D, C[name].to_numpy(), n_boot=0)
    stored = json.loads((GL.OUT / "scores.json").read_text())["candidates"][name]
    for s, (med, hw, rs, acc, n, pairs) in EXPECTED[name].items():
        x = sc["sets"][s]
        assert (round(x["med"], 3), round(x["half_width"], 3), round(x["spearman"], 3), round(x["near_acc"], 3),
                x["n_scored"], x["near_pairs"]) == (med, hw, rs, acc, n, pairs)
        assert x["med"] == pytest.approx(stored["sets"][s]["med"], abs=1e-12)
    t = sc["transfer"]
    assert (round(t["set_median_sd"], 3), round(t["set_median_range"], 3), round(t["pooled_half_width"], 3)) == EXPECTED_TRANSFER[name]
