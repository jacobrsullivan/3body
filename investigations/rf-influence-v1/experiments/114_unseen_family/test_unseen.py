"""Experiment 114: tests. DEVELOPMENT PHASE, BLIND rehearsal of the family hier114.
(The fallback family hpro114 has its own file, test_unseen_pro.py, run in a process of its own.)

Run from the campaign folder (about 10 seconds, one process):
    .env/bin/python -B -m pytest experiments/114_unseen_family/test_unseen.py -q -p no:cacheprovider

The tests compute stability quantities only on points that are in neither list (two fixed
parameter triples and one seen pilot orbit of the Lagrange rehearsal); on test candidates they
rebuild the orbit only.
"""
import json
import math
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.dont_write_bytecode = True
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import os  # noqa: E402

import numpy as np  # noqa: E402
import pytest  # noqa: E402

if os.environ.get("RFI114_FAMILY", "retro") != "retro":
    pytest.skip("these are the tests of the family hier114 (unset RFI114_FAMILY)", allow_module_level=True)

import u_lib as U  # noqa: E402
from u_lib import uf  # noqa: E402

OUT = U.OUT
OFF_LIST = (0.33, 0.44, 2.2)          # in neither list and not a grid point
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


@pytest.fixture(scope="module")
def cfg():
    return U.frozen_config()[0]


@pytest.fixture(scope="module")
def off_list_prep(cfg):
    return U.prepare_blind(uf.record(*OFF_LIST, rid="hier114-X-offlist"), cfg)


def test_lists_disjoint_and_seeded():
    p = uf._draw()
    assert p.shape == (uf.N_TEST + uf.N_POOL, 3) and uf.SEED == 20270101
    assert np.array_equal(uf.test_params(), p[:uf.N_TEST])
    pilot = uf.pilot_params()
    assert len(pilot) == 6 and all(0 <= i < uf.N_POOL for i, *_ in pilot) and len({i for i, *_ in pilot}) == 6
    for i, a, b, c in pilot:                      # pilot members are pool draws, never test draws
        assert np.array_equal(p[uf.N_TEST + i], [a, b, c])
    assert uf.check_disjoint()["pilot"] > 0.01
    lo, hi = np.array([0.2, 0.2, 1.0]), np.array([0.6, 0.8, 8.0])
    assert np.all(p >= lo) and np.all(p <= hi)
    assert len(uf.test_candidates()) == uf.N_TEST >= 300
    assert uf.params_sha256() == json.loads((OUT / "lists_summary.json").read_text())["params_sha256"]


def test_masses_region():
    """Away from the dominant-mass corner of the Lagrange family and from equal masses."""
    for a, b, _ in uf.test_params():
        m = np.array(uf.masses_from(a, b))
        assert abs(m[1] + m[2] - 1.0) < 1e-15 and m[2] / m[1] == pytest.approx(a) and m[0] == b
        assert m.max() / m.sum() < 0.70                        # Lagrange region: largest share above 0.95
        assert m[1] / m[2] >= 1.0 / 0.6 - 1e-12                # inner pair never nearer to equal than 1 : 0.6


def test_record_format_convention_and_closure():
    from rfi import continuation as co
    rec = uf.record(*OFF_LIST, rid="hier114-X-offlist")
    assert set(rec) >= {"id", "source", "dim", "masses", "q0", "v0", "period", "relative_rotation", "ic_strings", "given"}
    slim = U.rrt.slim_rec(rec)
    assert slim["relative_rotation"] == pytest.approx(-2 * math.pi / (OFF_LIST[2] + 1), abs=1e-15)
    y, th = co.CollinearProblem.from_record(rec)               # raises unless the Shanghai convention holds
    assert th == rec["relative_rotation"] and y[0] > 1.0 and y[3] == rec["period"]
    q, v, m = np.array(rec["q0"]), np.array(rec["v0"]), np.array(rec["masses"])
    assert np.abs(m @ q).max() < 1e-14 and np.abs(m @ v).max() < 1e-14     # centre of mass at rest at the origin
    s0 = U.dyn.flatten(rec["q0"], rec["v0"])
    assert U.dyn.closure_error(s0, rec["masses"], rec["period"], 2, rec["relative_rotation"]) < 1e-12
    assert U.dyn.closure_error(s0, rec["masses"], rec["period"], 2, 0.0) > 0.1   # not periodic in the inertial frame
    idn = rec["given"]["refinement"]["identity"]
    assert idn["ok"] and idn["min_outer_over_inner_distance"] > 1.0
    assert float(np.ravel(U.dyn.angular_momentum(s0, rec["masses"], 2))[-1]) != 0.0
    # retrograde: the inner pair turns counter-clockwise, the outer body clockwise
    r_in, v_in = q[1] - q[2], v[1] - v[2]
    com, vcom = (m[1] * q[1] + m[2] * q[2]) / (m[1] + m[2]), (m[1] * v[1] + m[2] * v[2]) / (m[1] + m[2])
    r_out, v_out = q[0] - com, v[0] - vcom
    assert r_in[0] * v_in[1] - r_in[1] * v_in[0] > 0 > r_out[0] * v_out[1] - r_out[1] * v_out[0]


def test_identity_check_rejects_another_orbit():
    """Below the region the Newton iteration converges to orbits that are not the intended one."""
    rec, info = uf.try_record(0.25, 0.30, 0.70)
    assert rec is None and not info["accepted"]
    with pytest.raises(uf.NotAMember):
        uf.record(0.25, 0.30, 0.70)


def test_guard_refuses_test_ids(cfg):
    rec = dict(uf.test_list()[0])
    assert rec["id"] == "hier114-T0000"
    with pytest.raises(RuntimeError):
        U.prepare_blind(rec, cfg)
    with pytest.raises(RuntimeError):
        U.neighbour_blind({"orb": {"id": rec["id"]}})
    with pytest.raises(SystemExit):
        U.workers(3)


def test_blind_preparation_holds_no_prediction(off_list_prep):
    assert U.stubs_active()
    p = off_list_prep
    assert p["status"] == "ok" and p["twist"]["status"] == "ok"
    assert not (keys_of(p) & FORBIDDEN_KEYS), keys_of(p) & FORBIDDEN_KEYS
    assert set(p["twist"]) <= set(U.TWIST_KEEP) | {"unreliable"}
    sc = U.scope_of(p, 1, (0, 0))
    assert sc["in_scope"] and sc["linearly_stable"] and len(sc["angles"]) == 2
    assert p["twist"]["sigma"] == [1, -1]
    pr = U.primitive_of(p)
    assert pr["K"] == 1 and min(pr["mismatch_at_T_over_K"].values()) > 0.1


def test_blind_preparation_equals_the_frozen_one_on_the_kept_fields(cfg):
    """A seen pilot orbit of the Lagrange rehearsal (development data), prepared there with the
    frozen worker and its scores: the fields kept here are equal."""
    sys.path.insert(0, str(U.ROOT / "experiments" / "111_lagrange_rehearsal"))
    import lagrange_family as lf
    stored = {r["id"]: r for r in U.read_jsonl(U.ROOT / "results" / "111_lagrange_rehearsal" / "pilot_prep.jsonl")}["lag111-P2"]
    _, b, q, e = lf.pilot_params()[2]
    p = U.prepare_blind(lf.record(b, q, e, rid="lag111-P2"), cfg)
    assert p["label"]["verdict"] == stored["label"]["verdict"] and p["label"]["margin"] == stored["label"]["margin"]
    for k in ("status", "omega", "sigma", "delta4", "delta4_k", "tau_err_rel"):
        assert p["twist"][k] == stored["twist"][k], k
    assert p["orb"]["ell"] == stored["orb"]["ell"] and p["orb"]["state0"] == stored["orb"]["state0"]
    assert stored["scores"]["S2_twist_reach"] is not None and "scores" not in p     # there: computed; here: absent


def test_scope_rule():
    base = {"label_record": {"verdict": "stable"}, "twist": {"status": "ok", "omega": [0.21, 0.33], "sigma": [1, -1]}}
    assert U.scope_of(base)["in_scope"]
    for change, key in (({"label_record": {"verdict": "unstable"}}, "linearly_stable"),
                        ({"twist": {"status": "near_resonance", "unreliable": {"omega": [0.21, 0.33]}}}, "twist_ok"),
                        ({"twist": {"status": "ok", "omega": [0.21, 0.498]}}, "away_from_0_and_half"),
                        ({"twist": {"status": "ok", "omega": [0.009, 0.33]}}, "enough_turns"),
                        ({"twist": {"status": "ok", "omega": [0.25, 0.3]}}, None)):
        sc = U.scope_of({**base, **change})
        assert not sc["in_scope"]
        if key:
            assert sc[key] is False
        else:
            assert sc["on_a_line"] is True


def test_snapshot_is_the_generator_output():
    assert uf._snapshot_ok()
    snap = json.loads(uf.SNAPSHOT.read_text())
    recs = snap["records"]
    assert len(recs) + len(snap["rejected"]) == uf.N_TEST and snap["params_sha256"] == uf.params_sha256()
    assert [r["id"] for r in recs] == [rid for rid, *_ in uf.test_candidates() if rid not in {x["id"] for x in snap["rejected"]}]
    cand = {rid: (a, b, c) for rid, a, b, c in uf.test_candidates()}
    for r in recs[:3] + recs[600:602] + recs[-2:]:               # the orbit only: refinement again
        new = uf.record(*cand[r["id"]], rid=r["id"])
        for k in ("q0", "v0"):
            assert np.abs(np.array(new[k]) - np.array(r[k])).max() < 1e-12
        assert abs(new["period"] - r["period"]) < 1e-12 and new["relative_rotation"] == r["relative_rotation"]
        assert new["masses"] == r["masses"]
    clo = [r["given"]["refinement"]["closure_full_period"] for r in recs]
    assert max(clo) < 1e-12
    assert not (keys_of(snap) & (FORBIDDEN_KEYS | {"verdict", "margin", "omega", "sigma", "twist", "label", "scope"}))


def test_result_files_hold_no_prediction_and_no_test_orbit():
    names = [f for f in OUT.iterdir() if f.is_file()]
    assert names
    for f in names:
        text = f.read_text()
        if f.name not in ("test_list_records.json", "lists_summary.json"):
            assert "hier114-T" not in text and "lag111-T" not in text, f.name
        for w in ("rho_geo", "rho_S2", "rho_cov", "rho_self", "S2_twist_reach", "s2_detail", "tau_hat", "resonance_actions",
                  '"tau"', '"linear"', "kappa_exact"):
            assert w not in text, (f.name, w)
    for name in ("grid.jsonl", "pilot_prep.jsonl", "pilot_neighbours.jsonl", "pilot_horizon_neighbours.jsonl"):
        if (OUT / name).exists():
            for r in U.read_jsonl(OUT / name)[:400]:
                assert not (keys_of(r) & FORBIDDEN_KEYS), (name, keys_of(r) & FORBIDDEN_KEYS)


def test_grid_is_off_both_lists():
    import u02_grid as G
    pts = G.region_points() + G.edge_points()
    assert len(pts) == 696 and len({G.gid(p) for p in pts}) == 696
    d = uf.check_disjoint(pts)
    assert d["extra"] > 0 and d["pilot"] > 0
    xs = uf._scaled(np.array(pts))
    xp = uf._scaled(np.array([p[1:] for p in uf.pilot_params()]))
    assert np.sqrt(((xs[:, None, :] - xp[None, :, :]) ** 2).sum(axis=2)).min() > 0
    rows = U.read_jsonl(OUT / "grid.jsonl")
    assert {r["id"] for r in rows} == {G.gid(p) for p in pts}
    reg = [r for r in rows if r["grid"] == "region"]
    assert all(r["accepted"] and r["status"] == "ok" for r in reg)
    s = json.loads((OUT / "grid_summary.json").read_text())["region"]
    assert s["points"] == 640 and s["in_scope"] == sum(r["scope"]["in_scope"] for r in reg)


def test_pilot_rows_and_repeat_runs():
    import u04_pilot_neighbours as R
    rows = U.read_jsonl(OUT / "pilot_neighbours.jsonl")
    by = {}
    for r in rows:
        o, stage, rj, k = r["id"].split("|")
        assert o.startswith("hier114-P") and "label_v2" in r and "linear" not in r
        by.setdefault(stage, {})[(o, int(rj[1:]), int(k[1:]))] = r
    for stage, ladder in R.LADDERS.items():
        assert len(by[stage]) == 6 * len(ladder) * R.N_NEIGHBOURS
        for (o, j, k), r in by[stage].items():
            assert r["rho"] == ladder[j]
    # rung index 8 is rho = 0.1 in the stages half and quarter: the same neighbours, run twice
    same = [(by["half"][key]["label_v2"], by["half"][key]["t_end"]) == (by["quarter"][key]["label_v2"], by["quarter"][key]["t_end"])
            for key in by["half"] if key[1] == 8]
    assert len(same) == 96 and all(same)


def test_proposed_ladder_fits_the_measured_falls():
    import u05_pilot_analyse as A
    lad = A.CANDIDATE_LADDERS[A.PROPOSED]
    assert len(lad) == 22 and lad == sorted(lad) and lad[0] == 1e-5 and lad[-1] == 1.0
    s = json.loads((OUT / "pilot_summary.json").read_text())
    stable = [o for o in s["orbits"] if o["verdict"] == "stable"]
    assert len(stable) == 5 and sum(o["verdict"] == "unstable" for o in s["orbits"]) == 1
    for o in stable:
        for stage, st in o["stages"].items():
            assert st["rho_50_code"] == 0 and st["all_lost_at_top_rung"]
            assert st["fall"]["rungs_inside_by_candidate_ladder"][A.PROPOSED] >= 2, (o["id"], stage)
            assert lad[0] < st["rho_50"] < lad[-1]
    for o in s["orbits"]:
        if o["verdict"] == "unstable":
            assert all(max(st["shares"]) < 0.5 for st in o["stages"].values())
