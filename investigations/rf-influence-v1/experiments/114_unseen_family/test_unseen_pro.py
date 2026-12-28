"""Experiment 114: tests of the FALLBACK family hpro114. DEVELOPMENT PHASE, BLIND rehearsal.

Run from the campaign folder in a process of its own (about 10 seconds; the family is chosen by
the environment variable, so these tests cannot share a process with test_unseen.py):
    RFI114_FAMILY=pro .env/bin/python -B -m pytest experiments/114_unseen_family/test_unseen_pro.py -q -p no:cacheprovider

Stability quantities are computed only on one parameter triple that is in neither list; on test
candidates the orbit only is rebuilt.
"""
import json
import math
import os
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.dont_write_bytecode = True
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import numpy as np  # noqa: E402
import pytest  # noqa: E402

if os.environ.get("RFI114_FAMILY") != "pro":
    pytest.skip("set RFI114_FAMILY=pro to run the tests of the fallback family", allow_module_level=True)

import u_lib as U  # noqa: E402
from u_lib import uf  # noqa: E402

FORBIDDEN_KEYS = {"tau", "tau_hat", "det_tau", "det_tau_hat", "tau_eig", "d_KS", "resonances", "resonance_actions",
                  "scores", "s2_detail", "S2_twist_reach", "S3_nf_radius", "S4_combined", "S1_resdist", "S5_twist_cond",
                  "linear", "rho_geo", "rho_S2", "rho_cov", "rho_self", "rho_tw", "kappa_exact", "h2_max", "h3_max",
                  "mode_vectors_inertial", "action_unit", "tau_cond_inv", "tau_inv_norm_inf"}


def keys_of(obj, acc=None):
    acc = set() if acc is None else acc
    if isinstance(obj, dict):
        for k, v in obj.items():
            acc.add(k)
            keys_of(v, acc)
    elif isinstance(obj, list):
        for v in obj:
            keys_of(v, acc)
    return acc


OUT = U.OUT
OFF_LIST = (0.33, 0.44, 5.2)


def test_family_and_lists():
    assert uf.SOURCE == "hpro114" and OUT.name == "prograde" and uf.SEED == 20270101
    p = uf._draw()
    assert np.array_equal(uf.test_params(), p[:uf.N_TEST]) and uf.N_TEST >= 300
    pilot = uf.pilot_params()
    assert len(pilot) == 6 and len({i for i, *_ in pilot}) == 6
    for i, a, b, c in pilot:
        assert np.array_equal(p[uf.N_TEST + i], [a, b, c])
    assert uf.check_disjoint()["pilot"] > 0.01
    assert np.all(p >= [0.2, 0.2, 3.0]) and np.all(p <= [0.6, 0.8, 9.0])
    assert uf.params_sha256() == json.loads((OUT / "lists_summary.json").read_text())["params_sha256"]


def test_record_is_prograde_and_closes():
    from rfi import continuation as co
    rec = uf.record(*OFF_LIST, rid="hpro114-X-offlist")
    assert rec["relative_rotation"] == pytest.approx(2 * math.pi / (OFF_LIST[2] - 1), abs=1e-15)
    co.CollinearProblem.from_record(rec)
    q, v, m = np.array(rec["q0"]), np.array(rec["v0"]), np.array(rec["masses"])
    s0 = U.dyn.flatten(rec["q0"], rec["v0"])
    assert U.dyn.closure_error(s0, rec["masses"], rec["period"], 2, rec["relative_rotation"]) < 1e-12
    r_in, v_in = q[1] - q[2], v[1] - v[2]
    com, vcom = (m[1] * q[1] + m[2] * q[2]) / (m[1] + m[2]), (m[1] * v[1] + m[2] * v[2]) / (m[1] + m[2])
    r_out, v_out = q[0] - com, v[0] - vcom
    assert r_in[0] * v_in[1] - r_in[1] * v_in[0] > 0 and r_out[0] * v_out[1] - r_out[1] * v_out[0] > 0     # same sense
    idn = rec["given"]["refinement"]["identity"]
    assert idn["ok"] and idn["min_outer_over_inner_distance"] > 1.0
    assert rec["given"]["refinement"]["route"] in ("direct", "continuation")


def test_continuation_route_gives_the_same_orbit_as_the_direct_one():
    """Where the direct Newton iteration is accepted, the continuation from X_START arrives at the same solution."""
    a, b, x = 0.33, 0.44, 7.3
    rec = uf.record(a, b, x)
    assert rec["given"]["refinement"]["route"] == "direct"
    y, crec = uf._follow(a, b, x)
    sol = rec["given"]["refinement"]["solution"]
    assert y is not None and crec["steps"] > 0
    assert np.abs(y - np.array([sol["x1"], sol["v1"], sol["v2"], sol["T"]])).max() < 1e-10


def test_blind_preparation_holds_no_prediction():
    cfg = U.frozen_config()[0]
    p = U.prepare_blind(uf.record(*OFF_LIST, rid="hpro114-X-offlist"), cfg)
    assert U.stubs_active() and p["status"] == "ok" and p["twist"]["status"] == "ok"
    assert not (keys_of(p) & FORBIDDEN_KEYS)
    assert U.scope_of(p)["in_scope"] and p["twist"]["sigma"] == [1, 1]
    with pytest.raises(RuntimeError):
        U.prepare_blind(dict(uf.test_list()[0]), cfg)


def test_snapshot_is_the_generator_output():
    assert uf._snapshot_ok()
    snap = json.loads(uf.SNAPSHOT.read_text())
    recs = snap["records"]
    assert len(recs) + len(snap["rejected"]) == uf.N_TEST and snap["params_sha256"] == uf.params_sha256()
    cand = {rid: (a, b, c) for rid, a, b, c in uf.test_candidates()}
    for r in recs[:2] + recs[300:302] + recs[-2:]:
        new = uf.record(*cand[r["id"]], rid=r["id"])
        for k in ("q0", "v0"):
            assert np.abs(np.array(new[k]) - np.array(r[k])).max() < 1e-11
        assert abs(new["period"] - r["period"]) < 1e-11 and new["relative_rotation"] == r["relative_rotation"]
    assert max(r["given"]["refinement"]["closure_full_period"] for r in recs) < 1e-12
    assert not (keys_of(snap) & (FORBIDDEN_KEYS | {"verdict", "margin", "omega", "sigma", "twist", "label", "scope"}))


def test_result_files_hold_no_prediction_and_no_test_orbit():
    names = [f for f in OUT.iterdir() if f.is_file()]
    assert names
    for f in names:
        text = f.read_text()
        if f.name not in ("test_list_records.json", "lists_summary.json"):
            assert "hpro114-T" not in text and "hier114-T" not in text and "lag111-T" not in text, f.name
        for w in ("rho_geo", "rho_S2", "rho_cov", "rho_self", "S2_twist_reach", "s2_detail", "tau_hat", "resonance_actions",
                  '"tau"', '"linear"', "kappa_exact"):
            assert w not in text, (f.name, w)


def test_grid_and_pilot_rows():
    import u02_grid as G
    import u04_pilot_neighbours as R
    pts = G.region_points() + G.edge_points()
    assert uf.check_disjoint(pts)["extra"] > 0
    rows = U.read_jsonl(OUT / "grid.jsonl")
    assert {r["id"] for r in rows} == {G.gid(p) for p in pts}
    nrows = U.read_jsonl(OUT / "pilot_neighbours.jsonl")
    n = {}
    for r in nrows:
        o, stage, rj, k = r["id"].split("|")
        assert o.startswith("hpro114-P") and "label_v2" in r and "linear" not in r
        n[stage] = n.get(stage, 0) + 1
    assert n == {s: 6 * len(lad) * R.N_NEIGHBOURS for s, lad in R.LADDERS.items()}


def test_proposed_ladder_fits_the_measured_falls():
    import u05_pilot_analyse as A
    lad = A.CANDIDATE_LADDERS[A.PROPOSED]
    assert A.PROPOSED.startswith("proposed") and len(lad) == 25 and lad == sorted(lad)
    s = json.loads((OUT / "pilot_summary.json").read_text())
    stable = [o for o in s["orbits"] if o["verdict"] == "stable"]
    assert len(stable) == 5
    for o in stable:
        for stage, st in o["stages"].items():
            assert st["rho_50_code"] == 0 and lad[0] < st["rho_50"] < lad[-1]
            if st["fall"]:
                assert st["fall"]["rungs_inside_by_candidate_ladder"][A.PROPOSED] >= 2, (o["id"], stage)
