"""Experiment 116: tests of this experiment's own code. DEVELOPMENT PHASE.

Run from the campaign folder (about 20 seconds, one process):
    .env/bin/python -B -m pytest experiments/116_hier_dev/test_hier_dev.py -q -p no:cacheprovider
Nothing is computed on a reserved test orbit: of unseen_family.test_params() only parameter
triples are compared. The prograde family hpro114 is not touched. The tests of the stored results
need the outputs of h01 to h06.
"""
from __future__ import annotations

import json
import math
import pathlib
import re
import sys

import pytest

HERE = pathlib.Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import h_lib as H  # noqa: E402
import h_predict as HP  # noqa: E402
import h_score as S  # noqa: E402
from h_lib import L, np, uf  # noqa: E402


def _pred():
    return json.loads((H.OUT / "dev_predictions.json").read_text())["orbits"]


# ---------------------------------------------------------------- ladder, guards, draws
def test_ladder_is_the_one_experiment_114_recommends():
    cands = json.loads((H.OUT114 / "pilot_summary.json").read_text())["candidate_ladders"]
    proposed = next(v for k, v in cands.items() if k.startswith("proposed"))
    assert len(H.LADDER) == 22 and H.LADDER == proposed
    assert len(H.PILOT_SOURCE) == 22
    for i, (stage, j) in enumerate(H.PILOT_SOURCE):
        assert H.PILOT_STAGE_LADDERS[stage][j] == H.LADDER[i]


def test_guard_refuses_reserved_and_blind_orbits():
    for rid in ("hier114-T0000", "hpro114-P0", "hpro114-T0001", "lag111-T003", "liliao_large:roadmap_case1:1", "hier116-X1"):
        with pytest.raises(RuntimeError):
            H.guard(rid)
    H.guard("hier116-D000")
    H.guard("hier116-U003")
    H.guard("hier114-P2")
    t = H.test_params()                        # parameters only
    with pytest.raises(RuntimeError):
        H.guard("hier116-D000", tuple(t[5]))
    H.guard("hier116-D000", tuple(H.main_draws(1)[0]))


def test_draws_are_seeded_inside_the_region_and_disjoint_from_the_test_list():
    a, b = H.main_draws(), H.main_draws()
    assert (a == b).all() and a.shape == (H.N_BLOCK, 3)
    assert (H.main_draws(10) == a[:10]).all()
    for p, xr in ((a, uf.REGION["X"]), (H.unstable_draws(), H.X_UNSTABLE)):
        assert (p[:, 0] >= uf.REGION["q_in"][0]).all() and (p[:, 0] <= uf.REGION["q_in"][1]).all()
        assert (p[:, 1] >= uf.REGION["q_out"][0]).all() and (p[:, 1] <= uf.REGION["q_out"][1]).all()
        assert (p[:, 2] >= xr[0]).all() and (p[:, 2] <= xr[1]).all()
        assert H.min_distance(H.unit_box(p), H.unit_box(H.test_params())) > 0.0
    # same distribution as the family's own stream: uniform in (q_in, q_out, log X); another seed
    assert abs(np.log(a[:, 2]).mean() - 0.5 * math.log(8.0)) < 0.05
    assert not (a[:48] == uf._draw()[:48]).all()


def test_lists_and_exclusion_list():
    d = json.loads((H.OUT / "dev_list.json").read_text())
    ex = json.loads((H.OUT / "dev_exclusion_list.json").read_text())
    ref = json.loads((H.ROOT / "results/113_lagrange_dev/dev_exclusion_list.json").read_text())
    assert set(ex) == set(ref) and len(ex["columns"]) == len(ref["columns"]) == 9
    assert ex["columns"][0] == "id" and ex["columns"][-2:] == ref["columns"][-2:]
    assert len(ex["orbits"]) == len(d["draws"]) == d["main_draw"]["examined"] + d["second_draw"]["examined"] + 6
    ids = [o[0] for o in ex["orbits"]]
    assert len(set(ids)) == len(ids) and all(i.startswith(("hier116-D", "hier116-U", "hier114-P")) for i in ids)
    kept = [o for o in ex["orbits"] if o[-1]]
    assert len(kept) == d["kept_total"] == len(H.all_prep())
    assert d["main_draw"]["kept_in_scope"] == H.N_STABLE_WANTED
    assert d["smallest_distance_in_the_unit_box_q_in_q_out_logX"]["every_development_orbit_examined_or_kept"] > 0.0
    tp = H.test_params()
    for o in ex["orbits"]:
        assert not (np.abs(tp - np.array(o[1:4])[None, :]).max(axis=1) == 0.0).any()
        m = uf.masses_from(o[1], o[2])
        assert max(abs(m[i] - o[4 + i]) for i in range(3)) < 1e-15
    # the walk kept draws in order: the kept main draws are the first 48 in-scope ones
    main = [r for r in d["draws"] if r["origin"].startswith("main")]
    assert [r["draw"] for r in main] == list(range(len(main)))
    assert sum(bool(r["in_scope"]) for r in main) == 48 and main[-1]["in_scope"]
    second = [r for r in d["draws"] if r["origin"].startswith("second")]
    assert all(r["kept"] == (r["verdict"] == "unstable") for r in second) and len(second) <= H.N_SECOND_MAX


# ---------------------------------------------------------------- the second cap
def test_n3_and_pn_functions():
    assert HP.n3_of(4.0, 0.25) == 1.0
    assert math.isnan(HP.n3_of(0.0, 1.0)) and math.isnan(HP.n3_of(1.0, -1.0)) and math.isnan(HP.n3_of(None, 1.0))
    assert math.isnan(HP.n3_of(float("inf"), 1.0))
    assert HP.rho_pn(0.3, 0.1, 2.0) == 0.2 and HP.pn_binds(0.3, 0.1, 2.0)
    assert HP.rho_pn(0.1, 0.1, 2.0) == 0.1 and not HP.pn_binds(0.1, 0.1, 2.0)
    assert HP.rho_pn(0.2, 0.1, 2.0) == 0.2 and not HP.pn_binds(0.2, 0.1, 2.0)      # a tie does not bind
    assert HP.rho_pn(math.inf, 0.1, 2.0) == 0.2
    assert math.isnan(HP.rho_pn(math.nan, 0.1, 2.0)) and math.isnan(HP.rho_pn(0.3, math.nan, 2.0))
    assert math.isnan(HP.rho_pn(0.3, 0.0, 2.0)) and not HP.pn_binds(0.3, math.nan, 2.0)
    with pytest.raises(ValueError):
        HP.rho_pn(0.3, 0.1, 0.0)


def test_prediction_file_is_hashed_before_the_runs_and_consistent():
    rec = (H.OUT / "dev_predictions.sha256").read_text().split()
    assert H.sha256_file(H.OUT / "dev_predictions.json") == rec[0]
    run = json.loads((H.OUT / "dev_run.json").read_text())
    assert run["predictions_sha256"] == rec[0]
    assert " ".join(rec[3:5]) < run["starts"][0]["started"][:19]          # written before the pool started
    hz = json.loads((H.OUT / "dev_horizon.json").read_text())
    assert hz["labels_at_2000_equal_to_the_2000_period_runs"][0] == hz["labels_at_2000_equal_to_the_2000_period_runs"][1] > 0
    import capped_radius as CR
    rows = _pred()
    assert len(rows) == len(H.all_prep())
    n_ok = 0
    for r in rows:
        H.guard(r["id"], (r["q_in"], r["q_out"], r["X"]))
        pr = r["prediction"]
        if r["verdict"] != "stable":
            assert set(pr) == {"status"} and "E_perp" not in r and "N3" not in r
            continue
        n_ok += 1
        assert pr["status"] == "ok" and r["scope"]["in_scope"] and pr["K"] == 1
        assert r["PE"] == min(pr["rho_geo"], CR.C_E / r["E_perp"]) and r["C_E"] == 1.41
        assert r["PE_binds"] == (CR.C_E / r["E_perp"] < pr["rho_geo"])
        assert abs(r["N3"] * math.sqrt(r["h3_max"] * r["kappa_exact"]) - 1.0) < 1e-12
        assert abs(r["kappa_exact"] - (pr["kappa_1"] + pr["kappa_2"])) < 1e-15
        for c in H.C_N_LIST:
            assert r["PN"]["%g" % c] == min(pr["rho_geo"], c * r["N3"])
            assert r["PN_binds"]["%g" % c] == (c * r["N3"] < pr["rho_geo"])
        for key, hm in (("quadratic", "h2_max"), ("cubic", "h3_max")):
            t = r["nf_terms"][key][0]
            assert abs(t["h"] / r[hm] - 1.0) < 1e-9
            assert (t["order"] % 2 == 1) == (key == "quadratic")
            div = 2.0 * abs(math.sin(math.pi * (t["k"][0] * r["omega"][0] + t["k"][1] * r["omega"][1])))
            assert abs(t["divisor"] / div - 1.0) < 1e-6
        assert abs(r["turns_of_slower_angle"] - 2000.0 * r["omega"][0]) < 1e-9
        assert abs(r["rho_geo_over_N3"] - pr["rho_geo"] / r["N3"]) < 1e-12
    assert n_ok == 53


def test_prediction_of_one_seen_pilot_orbit_is_reproduced():
    cfg, _ = L.frozen_config()
    p = H.all_prep()["hier114-P1"]
    new = HP.predict_row({"prep": p, "cfg": cfg})
    old = next(r for r in _pred() if r["id"] == "hier114-P1")
    for k in ("rho_geo", "rho_S2", "rho_cov_c", "rho_self"):
        assert abs(new["prediction"][k] / old["prediction"][k] - 1.0) < 1e-12
    for k in ("E_perp", "PE", "N3", "h2_max", "h3_max", "kappa_exact"):
        assert abs(new[k] / old[k] - 1.0) < 1e-12
    # rho_geo written out again from frozen_candidates.md section 2, for this orbit (K = 1)
    import candidates as C
    import g01_cmodes as g1
    tw = p["twist"]
    om, sg, tau, U = tw["omega"], [int(s) for s in tw["sigma"]], np.asarray(tw["tau"]), float(tw["action_unit"])
    mp_ = g1.mode_projections(p["orb"], om)
    xi = np.random.default_rng([20261228, 1]).standard_normal((128, 4))
    xi /= np.linalg.norm(xi, axis=1)[:, None]
    c, w = mp_["c"][::2], mp_["w"][::2]
    amp = np.abs(np.einsum("gjk,dk->gdj", c, xi)).reshape(-1, 2) ** 2
    wt = np.repeat(w, 128)
    wt = wt / wt.sum()
    a = 2.0 * math.pi * amp * np.array(sg, float)[None, :] / U
    frac = {1: 0.25, 2: 0.25, 3: 0.5, 4: 1.0}
    lines = {}
    for k1, k2 in C.resonance_vectors():
        xk = k1 * om[0] + k2 * om[1]
        for n in (math.floor(xk), math.floor(xk) + 1):
            g = math.gcd(math.gcd(abs(k1), abs(k2)), abs(n))
            key, order = (k1 // g, k2 // g, n // g), abs(k1) + abs(k2)
            if n - xk != 0.0 and (key not in lines or order < lines[key][1]):
                lines[key] = ((tau * U).T @ np.array([k1, k2], float) / (n - xk), order)
    lam = np.max([(a @ g) / frac[o] for g, o in lines.values()], axis=0)
    srt = np.argsort(-lam, kind="mergesort")
    cw = np.cumsum(wt[srt])
    level = lam[srt][int(np.searchsorted(cw, 0.5 * cw[-1] * (1 - 1e-12), side="left"))]
    assert abs(level ** -0.5 / old["prediction"]["rho_geo"] - 1.0) < 1e-9


# ---------------------------------------------------------------- scoring
def test_scoring_agrees_with_the_scoring_of_experiment_115_on_made_up_data():
    import v_lib as V
    rng = np.random.default_rng(3)
    n, lad = 30, np.array(H.LADDER)
    true = 10 ** rng.uniform(-2.5, -0.5, n)
    po, pr, ps, r50, code = [], [], [], [], []
    for i in range(n):
        sh = np.clip(1.0 / (1.0 + (lad / true[i]) ** 4) + rng.normal(0, 0.05, len(lad)), 0, 1)
        r, cd = S.rho50_from_curve(lad, sh)
        r2, cd2 = L.rho50_of([{"rho": float(a), "share": float(b)} for a, b in zip(lad, sh)])
        assert cd == cd2 and abs(r / r2 - 1.0) < 1e-12
        r50.append(r)
        code.append(cd)
        po += [i] * len(lad)
        pr += list(lad)
        ps += list(sh)
    ids = ["o%d" % i for i in range(n)]
    mine, ref = S.Set(ids, r50, code, po, pr, ps), V.Scored(ids, r50, code, po, pr, ps)
    pred = true * 10 ** rng.normal(0.1, 0.3, n)
    mask = rng.random(n) < 0.6
    for m in (None, mask):
        a, b = mine.stats(pred, m), ref.stats(pred, m)
        assert (a["near_pairs"], a["near_right"]) == (b["near_pairs"], b["near_right"])
        for ka, kb in (("median_x", "median_x"), ("half_width", "half_width"), ("sd_x", "sd_x"), ("rank_corr", "rank_corr")):
            assert abs(a[ka] - b[kb]) < 1e-12
        assert a["within_factor_2"] == b["within_factor_2"]
        assert mine.best_single_radius(m) == ref.best_single_radius(m)
    d = mine.paired_difference(pred, pred)
    assert d["difference"] == 0.0 and d["lo"] == 0.0 and d["hi"] == 0.0
    d = mine.paired_difference(true, np.full(n, 1e-9), n_boot=500)
    assert d["difference"] > 0 and d["lo"] > 0


def test_censor_codes_and_sampling_error():
    lad = [0.01, 0.1, 1.0]
    assert S.rho50_from_curve(lad, [0.2, 0.0, 0.0]) == (0.01 / 3.0, -1)
    assert S.rho50_from_curve(lad, [1.0, 1.0, 0.75]) == (3.0, 1)
    r, code = S.rho50_from_curve(lad, [1.0, 0.0, 0.0])
    assert code == 0 and abs(r - math.sqrt(0.001)) < 1e-12
    r, code = S.rho50_from_curve(lad, [1.0, 0.5, 0.0])
    assert code == 0 and abs(r - 0.1) < 1e-12                              # a share of exactly 1/2 still counts as regular
    reg = [np.ones(32), np.r_[np.ones(16), np.zeros(16)], np.zeros(32)]
    sd, ok = S.sampling_sd_log10_rho50(reg, lad, n_boot=200)
    assert ok == 1.0 and 0.02 < sd < 0.3
    sd0, _ = S.sampling_sd_log10_rho50([np.ones(32), np.zeros(32), np.zeros(32)], lad, n_boot=50)
    assert sd0 == 0.0


# ---------------------------------------------------------------- runner and stored results
def test_worker_reproduces_a_stored_pilot_neighbour():
    cfg, _ = L.frozen_config()
    p = H.all_prep()["hier114-P1"]
    mu = json.loads((H.OUT / "dev_mu.json").read_text())["hier114-P1"]
    s = next(r for r in H.read_jsonl(H.OUT114 / "pilot_neighbours.jsonl")
             if r["id"] == "hier114-P1|eighth|r6|k5")
    job = {"id": "check", "orb": p["orb"], "rho": s["rho"], "rho_index": 6, "k": 5, "cfg": H.run_config(cfg), "mu": mu}
    r = H.neighbour(job)
    import label_v2 as V2
    assert (r["status"], r["t_end"], r["event_pair"], r["level_shift"]) == (s["status"], s["t_end"], s["event_pair"], s["level_shift"])
    assert V2.label(r, 2000, {"mu": mu}) == s["label_v2"]["2000"]
    with pytest.raises(RuntimeError):
        H.neighbour({"orb": {"id": "hier114-T0001"}})


def test_stored_neighbours_are_complete_and_the_tables_follow_from_them():
    import pandas as pd
    rows = H.all_rows()
    prep = H.all_prep()
    cnt = {}
    for r in rows:
        H.guard(r["orbit"])
        cnt[(r["orbit"], int(r["rho_index"]))] = cnt.get((r["orbit"], int(r["rho_index"])), 0) + 1
        assert abs(r["rho"] / H.LADDER[int(r["rho_index"])] - 1.0) < 1e-12
    assert set(cnt.values()) == {32} and len(cnt) == len(prep) * 22
    mine = [r for r in rows if "|d116|" in r["id"]]
    assert all(r.get("linear") and "linear_error" not in r for r in mine)
    assert len(mine) == 54 * 22 * 32 + 6 * 22 * 16 and len(rows) - len(mine) == 6 * 22 * 16
    ot = pd.read_csv(H.OUT / "dev_orbit_table.csv")
    sc = pd.read_csv(H.OUT / "dev_share_curves.csv")
    nt = pd.read_parquet(H.OUT / "dev_neighbour_table.parquet")
    assert len(ot) == len(prep) and len(sc) == len(prep) * 22 and len(nt) == len(rows)
    for oid in ("hier116-D000", "hier116-D030", "hier114-P3"):
        c = sc[sc["id"] == oid].sort_values("rho")
        t = nt[nt["orbit"] == oid]
        share = t.groupby("rho_index")["label_2000"].apply(lambda s: (s == "regular_near").mean()).to_numpy()
        assert np.allclose(share, c["share"].to_numpy())
        r, code = S.rho50_from_curve(c["rho"].to_numpy(), c["share"].to_numpy())
        o = ot[ot["id"] == oid].iloc[0]
        assert code == o["code"] and abs(r / o["rho50"] - 1.0) < 1e-12
        if code == 0:
            assert abs(o["x_rho_geo"] - math.log10(o["rho50"] / o["rho_geo"])) < 1e-12


def test_no_result_file_names_a_reserved_or_blind_orbit():
    # ids of reserved or blind generated orbits, and anything that looks like a catalogue record id
    pat = re.compile(r"hier114-T\d|hpro114-[A-Za-z]*\d|lag111-T\d|(?:liliao_large|liliao_planar|hristov)[:\-/][A-Za-z0-9_:\-]*\d")
    for f in sorted(H.OUT.glob("*")):
        if f.suffix in (".json", ".jsonl", ".csv", ".md", ".log", ".sha256", ".txt"):
            assert not pat.search(f.read_text()), f.name
    assert not (H.OUT / "prograde").exists()


def test_scores_file_agrees_with_the_scoring_code_of_experiment_115_on_the_real_set():
    import pandas as pd
    import v_lib as V
    ot = pd.read_csv(H.OUT / "dev_orbit_table.csv")
    sc = pd.read_csv(H.OUT / "dev_share_curves.csv")
    ins = ot[ot["group"] == "in_scope"].reset_index(drop=True)
    pos = {o: i for i, o in enumerate(ins["id"])}
    sh = sc[sc["id"].isin(pos)]
    ref = V.Scored(list(ins["id"]), ins["rho50"], ins["code"], [pos[o] for o in sh["id"]], sh["rho"], sh["share"])
    scores = json.loads((H.OUT / "scores.json").read_text())
    g = scores["groups"]["all in-scope orbits"]["candidates"]
    pred = {r["id"]: r for r in _pred()}
    for c in ("rho_geo", "rho_S2", "rho_cov_c", "PE", "PN_5.25"):
        p = ins[c].to_numpy(float)
        # the table column must be the hashed prediction
        for o, v in zip(ins["id"], p):
            h = pred[o]
            w = h["PE"] if c == "PE" else h["PN"]["5.25"] if c == "PN_5.25" else h["prediction"][c]
            assert abs(v / w - 1.0) < 1e-12
        b = ref.stats(p)
        assert (g[c]["near_pairs"], g[c]["near_right"]) == (b["near_pairs"], b["near_right"])
        assert abs(g[c]["median_x"] - b["median_x"]) < 1e-12 and abs(g[c]["half_width"] - b["half_width"]) < 1e-12
        assert abs(g[c]["rank_corr"] - b["rank_corr"]) < 1e-12 and g[c]["within_factor_2"] == b["within_factor_2"]
    assert abs(g["C0"]["radius"] - ref.best_single_radius()) < 1e-15
    caps = scores["caps"]
    assert abs(caps["largest_rho_geo_over_N3"]["value"] - max(r["rho_geo_over_N3"] for r in pred.values() if "N3" in r)) < 1e-12
    assert abs(caps["largest_rho_geo_times_E_perp_over_1p41"]["value"]
               - max(r["rho_geo_times_E_perp_over_C_E"] for r in pred.values() if "N3" in r)) < 1e-12
    assert caps["PE_binds_on"] == sum(bool(r.get("PE_binds")) for r in pred.values())
    for c in H.C_N_LIST:
        assert caps["PN_binds_on"]["%g" % c] == sum(bool(r["PN_binds"]["%g" % c]) for r in pred.values() if "PN_binds" in r)
