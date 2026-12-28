"""Tests of experiment 131 (round 4, families). DEVELOPMENT PHASE, before the round-4 freeze.

Run from the campaign folder, with PYTHONDONTWRITEBYTECODE=1 exported:
    .env/bin/python -B -m pytest experiments/131_round4_families/test_r4_families.py -p no:cacheprovider -q

What the tests may compute on an orbit of a test family: the orbit (a rebuild of some
candidates), and for the tests "records load in the frozen preparation", "a record closed by the
preparation ..." and "a record that stays not closed ..." the blind chain (label, linear
stability quantities, twist status, scope flags) on at most three candidates per list, which
LOGBOOK.md entry 25, decision 8, allows before the freeze. No neighbour, no radius.

Closure (LOGBOOK.md entry 26, decision 1): a record is used if it closes to 1e-12 after the
frozen preparation. The tests of the second half check the records that the frozen preparation
closed, the records that stay not closed, what is served to later stages, that no list file
changed, the walks, and the exclusion of the stand-in draws of experiment 132.
"""
from __future__ import annotations

import json
import os
import pathlib
import re
import sys

os.environ["PYTHONDONTWRITEBYTECODE"] = "1"
sys.dont_write_bytecode = True
HERE = pathlib.Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import numpy as np  # noqa: E402
import pytest  # noqa: E402

import r4f_lib as F  # noqa: E402
import r4f_lists as L  # noqa: E402
import check_exclusions as X  # noqa: E402
import n2_hierarchy as H  # noqa: E402
import counts as C  # noqa: E402
from label_lists import USED, closure_state, label_one, labels_path  # noqa: E402

LISTS = L.all_lists()
ID_FORM = re.compile(r"^r4(n1|n2|n3|k|u4)-(T\d{4}|P\d{3}|E\d{3})$")
#: names that no stored row may hold: a radius, a score, the twist itself, or an input of a radius
FORBIDDEN = ("rho_geo", "rho_res", "rho_s2", "rho_cov", "rho_self", "rho_50", "e_perp", "s2", "tau", "tau_hat",
             "det_tau_hat", "action", "action_unit", "h3_max", "delta4", "delta4_k", "delta_by_order", "p4", "pu",
             "scores", "s2_detail", "level_shift", "share", "radius")
PROBES = F.ROOT / "results" / "130_round4_design" / "families" / "probe_coq.jsonl"
#: SHA-256 of the eight list files as built on 27 December 2026, before LOGBOOK.md entry 26. The
#: closure rework of entry 26, decision 1, changes no list file.
LIST_SHA256_AS_BUILT = {
    ("N1", "test"): "d5fe146a052773f3ee9361d9c483e57d7b5708c72059bafcc58200116a00c309",
    ("N1", "pilot"): "4986184d74b833f9d4a59b25bc93b51717311237204202bad095874cb855274a",
    ("N2", "test"): "76e4dd826cba2147a85e4a54312d3c84eb9edc3bad664a32d1efe60365023aa0",
    ("N2", "pilot"): "8f43f9f8b176b4a57c303ed963a81148736abbbce701cff6347c798b104f944f",
    ("N3", "test"): "fbf318f3c191c27360a0d755a76da8796fd7d315e194db8d8a235d734f855c1b",
    ("N3", "pilot"): "0e0a953149f7f89261d1980c7661ad5ee140179b121c9211be074036cb9d3a57",
    ("K", "test"): "dc8692f8849b47c030c7b36a90468a699eeac87bb7a39cd3058151bbdf80153e",
    ("U4", "test"): "51c4511812659a7ecf2cce129e2326c25cec627336f26292192658eeb888dab6"}
#: the fields that a label row of a record that stays not closed may hold, and nothing else
NOT_CLOSED_ROW = set(F.NOT_CLOSED_KEEP) | {"record_sha256", "group", "state", "list_index", "pilot_kind", "closure_state",
                                           "closed_by_preparation"}
#: names of a label: none of them may stand in a row of a record that stays not closed
LABEL_FIELDS = ("verdict", "margin", "lam_max", "label_angles", "omega", "sigma", "twist_status", "scope", "K", "m", "mu",
                "hierarchy", "steps_per_period", "verdict_prep_state", "decided_by")


def stored(key, kind):
    return L.load(key, kind)


def keys_of(obj, out=None):
    out = set() if out is None else out
    if isinstance(obj, dict):
        for k, v in obj.items():
            out.add(str(k).lower())
            keys_of(v, out)
    elif isinstance(obj, list):
        for v in obj:
            keys_of(v, out)
    return out


# ---- the draws -------------------------------------------------------------------------------
@pytest.mark.parametrize("key,kind", LISTS)
def test_draws_are_deterministic_and_a_longer_list_keeps_the_shorter_one(key, kind):
    mod = L.module(key)
    a, b = mod.draws(kind), mod.draws(kind)
    assert F.dump_compact(a) == F.dump_compact(b)
    n = (mod.N_TEST if kind == "test" else mod.N_PILOT)
    longer = mod.draws(kind, n + 7)
    assert longer[:len(a)] == a and len(longer) == len(a) + (7 if kind == "test" else 14)
    # the stored list holds exactly these draws, in this order
    cand = stored(key, kind)["candidates"]
    strip = [{k: v for k, v in c.items() if k not in ("state", "closure", "period", "relative_rotation")} for c in cand]
    assert strip == F.plain(a)


def test_streams_are_the_registered_ones_and_no_two_lists_share_one():
    seeds = {}
    for key, kind in LISTS:
        seeds[(key, kind)] = tuple(stored(key, kind)["seed"])
    assert seeds[("N1", "test")] == (20270104, 11) and seeds[("N2", "test")] == (20270104, 12)
    assert seeds[("N3", "test")] == (20270104, 13) and seeds[("K", "test")] == (20270104, 14)
    assert seeds[("U4", "test")] == (20270104, 15)
    assert seeds[("N1", "pilot")] == (20270104, 21) and seeds[("N2", "pilot")] == (20270104, 22)
    assert seeds[("N3", "pilot")] == (20270104, 23)
    assert len(set(seeds.values())) == len(seeds)


def test_regions_are_those_of_the_design():
    assert L.module("N1").REGION == {"mu_in": (3e-5, 3e-4), "mu_out": (3e-5, 3e-4), "c": (0.15, 0.60)}
    assert L.module("N2").REGION == {"m_in": (0.005, 0.05), "m_out": (0.005, 0.05), "abs_eps_in": (0.25, 0.60)}
    assert L.module("N3").REGION == {"mass": {"2:1": (0.003, 0.03), "3:1": (0.003, 0.03), "3:2": (0.001, 0.006)},
                                     "abs_eps_in": (0.02, 0.45)}
    assert L.module("K").REGION == {"beta": (0.08, 1.25), "log10_q": (-1.5, 0.0), "e": (0.10, 0.60)}
    assert L.module("U4").REGION == {"q_in": (0.20, 0.60), "q_out": (0.20, 0.80), "X": (3.0, 9.0)}
    for key, kind in LISTS:
        mod = L.module(key)
        for d in mod.draws(kind):
            if key == "N1":
                assert 3e-5 <= d["mu_in"] <= 3e-4 and 3e-5 <= d["mu_out"] <= 3e-4 and 0.15 <= d["c"] <= 0.60
            elif key == "N2":
                assert 0.005 <= d["m_in"] <= 0.05 and 0.005 <= d["m_out"] <= 0.05 and 0.25 <= abs(d["eps_in"]) <= 0.60
            elif key == "N3":
                lo, hi = mod.REGION["mass"]["%d:%d" % (d["p"], d["q"])]
                assert lo <= d["m_in"] <= hi and lo <= d["m_out"] <= hi and 0.02 <= abs(d["eps_in"]) <= 0.45
            elif key == "K":
                assert 0.08 <= d["beta"] <= 1.25 and 10 ** -1.5 <= d["q"] <= 1.0 and 0.10 <= d["e"] <= 0.60
            else:
                assert 0.2 <= d["q_in"] <= 0.6 and 0.2 <= d["q_out"] <= 0.8 and 3.0 <= d["X"] <= 9.0


def test_n3_resonances_alternate_and_edge_draws_cycle():
    mod = L.module("N3")
    t = mod.draws("test", 12)
    assert [(d["p"], d["q"]) for d in t] == [(2, 1), (3, 1), (3, 2)] * 4
    p = mod.draws("pilot", 18)
    plain, edge = p[0::2], p[1::2]
    assert [(d["p"], d["q"]) for d in plain[:6]] == [(2, 1), (3, 1), (3, 2)] * 2
    kinds = {(d["edge_label"], d["edge_place"], d["p"], d["q"]) for d in edge}
    assert len(kinds) == 18          # six edge kinds, each at every resonance once
    assert [d["edge_label"] for d in edge[:6]] == ["m_in", "m_in", "m_out", "m_out", "abs_eps_in", "abs_eps_in"]
    assert [d["edge_place"] for d in edge[:6]] == [0.05, 0.95] * 3


def test_edge_draws_sit_at_5_and_95_per_cent_of_the_range():
    for key in ("N1", "N2", "N3"):
        mod = L.module(key)
        for d in mod.draws("pilot")[1::2]:
            lab, place = d["edge_label"], d["edge_place"]
            if key == "N3":
                lo, hi = mod.REGION["mass"]["%d:%d" % (d["p"], d["q"])] if lab != "abs_eps_in" else mod.REGION[lab]
            else:
                lo, hi = mod.REGION[lab]
            val = abs(d["eps_in"]) if lab == "abs_eps_in" else d[lab]
            want = lo + place * (hi - lo) if lab in ("c", "abs_eps_in") else lo * (hi / lo) ** place
            assert abs(val - want) <= 1e-15 * max(1.0, abs(want)) * 4


def test_ids_encode_set_and_position_and_never_a_mass():
    ids = []
    for key, kind in LISTS:
        snap = stored(key, kind)
        for i, c in enumerate(snap["candidates"]):
            assert ID_FORM.match(c["id"]), c["id"]
            assert c["id"].startswith(L.module(key).PREFIX + "-")
            if kind == "test":
                assert c["id"].endswith("-T%04d" % i) and c["index"] == i
            else:
                assert c["id"].endswith("-%s%03d" % ("P" if i % 2 == 0 else "E", i // 2)) and c["index"] == i // 2
        ids += [c["id"] for c in snap["candidates"]]
    assert len(ids) == len(set(ids))


# ---- determinism of the stored lists ----------------------------------------------------------------
@pytest.mark.parametrize("key,kind", LISTS)
def test_a_sample_of_every_list_rebuilds_to_the_stored_bytes_twice(key, kind):
    """Eight candidates of the list (the first four and four spread over the list) are built twice
    here; both builds give the stored candidate row and the stored record, byte for byte. The whole
    of every list is rebuilt by rebuild_check.py (next test)."""
    mod = L.module(key)
    snap = stored(key, kind)
    ds = mod.draws(kind)
    n = len(ds)
    pick = sorted(set([0, 1, 2, 3, n // 4, n // 2, (3 * n) // 4, n - 1]))
    recs = {r["id"]: r for r in snap["records"] + snap["not_closed"]}
    rej = {r["id"]: r["info"] for r in snap["rejected"]}
    for i in pick:
        rows = [L.build_one({"set": key, "d": ds[i]}) for _ in range(2)]
        for r in rows:
            c = snap["candidates"][i]
            assert c["id"] == r["id"] and c["state"] == r["state"]
            assert F.dump_compact([c["closure"], c["period"], c["relative_rotation"]]) == F.dump_compact(
                [r["closure"], r["period"], r["relative_rotation"]])
            if r["record"] is not None:
                assert F.dump_compact(r["record"]) == F.dump_compact(recs[r["id"]])
            else:
                assert F.dump_compact(r["info"]) == F.dump_compact(rej[r["id"]])


def test_every_list_was_rebuilt_from_nothing_to_the_stored_bytes():
    f = F.OUT / "rebuild_check.json"
    assert f.exists(), "run rebuild_check.py"
    res = json.loads(f.read_text())["lists"]
    for key, kind in LISTS:
        e = res["%s_%s" % (key, kind)]
        assert e["byte_equal"] and e["stored_sha256"] == e["rebuilt_sha256"]
        assert e["stored_sha256"] == F.sha256_file(L.list_path(key, kind)), "the list changed after the rebuild check"


@pytest.mark.parametrize("key,kind", LISTS)
def test_list_file_is_in_its_one_text_form(key, kind):
    p = L.list_path(key, kind)
    assert p.read_text() == F.dump_compact(json.loads(p.read_text()))


def test_lists_sha256_file_names_the_current_files():
    f = F.OUT / "LISTS_SHA256.txt"
    assert f.exists(), "run write_sha256.py"
    seen = {}
    for line in f.read_text().splitlines():
        if line.strip() and not line.startswith("#"):
            sha, name = line.split(None, 1)
            seen[name.strip()] = sha
    for key, kind in LISTS:
        rel = str(L.list_path(key, kind).relative_to(F.ROOT))
        assert seen[rel] == F.sha256_file(L.list_path(key, kind))
        rel = str(labels_path(key, kind).relative_to(F.ROOT))
        assert seen[rel] == F.sha256_file(labels_path(key, kind))
    for name in L.MODULES.values():
        rel = "experiments/131_round4_families/%s.py" % name
        assert seen[rel] == F.sha256_file(F.ROOT / rel)
    for rel, sha in seen.items():
        assert F.sha256_file(F.ROOT / rel) == sha, rel


# ---- exclusions and shared masses ---------------------------------------------------------------------
def test_exclusions_hold_and_no_two_lists_share_masses():
    ok, res = X.run(verbose=False)
    assert res["scout_orbits_excluded"] == 259
    for name, row in res["lists"].items():
        assert row["candidates_with_the_masses_of_a_scout_orbit"] == [], name
        assert row["nearest_scout_orbit_relative_distance_of_masses"] > F.REL_TOL
        assert row["records_whose_masses_differ_from_the_draw"] == []
    assert len(res["pairs_of_lists"]) == len(LISTS) * (len(LISTS) - 1) // 2
    for row in res["pairs_of_lists"]:
        assert row["shared_mass_triples"] == 0 and row["nearest_relative_distance_of_mass_triples"] > F.REL_TOL
        assert row.get("shared_light_mass_pairs", 0) == 0 and row.get("shared_single_light_masses", 0) == 0
    for block in (res["set_K"], res["set_U4"]):
        assert block
        for row in block.values():
            assert row["candidates_with_the_parameters_of_an_entry"] == 0
    assert res["duplicate_ids"] == [] and ok


def test_the_exclusion_test_can_fail():
    ex_m, _ = F.scout_exclusion_masses()
    assert any(F.same_params(ex_m[0], e) for e in ex_m)
    assert F.same_params([1.0, 2.0, 3.0], [1.0, 2.0 * (1 + 5e-10), 3.0])
    assert not F.same_params([1.0, 2.0, 3.0], [1.0, 2.0 * (1 + 5e-9), 3.0])
    assert F.nearest_rel([1.0, 2.0, 3.0], [[1.0, 2.0, 3.0], [5.0, 5.0, 5.0]]) == 0.0


# ---- the records and the frozen preparation -------------------------------------------------------------
@pytest.mark.parametrize("key,kind", LISTS)
def test_records_have_the_campaign_format(key, kind):
    from rfi import continuation as co
    snap = stored(key, kind)
    states = [c["state"] for c in snap["candidates"]]
    assert snap["n_candidates"] == len(states)
    assert len(snap["records"]) == states.count("closed") and len(snap["not_closed"]) == states.count("not_closed")
    assert len(snap["rejected"]) == states.count("not_built")
    order = [c["id"] for c in snap["candidates"] if c["state"] == "closed"]
    assert [r["id"] for r in snap["records"]] == order
    for r in snap["records"] + snap["not_closed"]:
        assert set(r) == {"id", "source", "dim", "masses", "q0", "v0", "period", "relative_rotation", "ic_strings", "given"}
        assert r["dim"] == 2 and r["source"] == L.module(key).SOURCE
        q, v, m = np.asarray(r["q0"]), np.asarray(r["v0"]), np.asarray(r["masses"])
        assert q.shape == (3, 2) and v.shape == (3, 2) and m.shape == (3,) and np.all(m > 0)
        assert np.all(np.isfinite(q)) and np.all(np.isfinite(v)) and r["period"] > 0
        assert np.max(np.abs((m[:, None] * q).sum(axis=0))) < 1e-12 and np.max(np.abs((m[:, None] * v).sum(axis=0))) < 1e-12
        if key != "K":
            y, th = co.CollinearProblem.from_record(r)        # the collinear convention of the half-period refinement
            assert th == r["relative_rotation"] and y[3] == r["period"]
    for r in snap["records"]:
        assert r["given"]["closure_full_period"] <= F.CLOSURE_MAX
    for r in snap["not_closed"]:
        assert r["given"]["closure_full_period"] > F.CLOSURE_MAX


@pytest.mark.parametrize("key,kind", LISTS)
def test_records_load_in_the_frozen_preparation(key, kind):
    """One record per list goes through the frozen preparation worker as the blind chain runs it
    (experiments/114_unseen_family/u_lib.prepare_blind: run_regular_test.slim_rec, label_work,
    prep_work, score functions switched off). The preparation takes the record as it is (no
    refinement attempted), finds the stored closure error, and the row equals the stored label row."""
    import u_lib as U
    assert U.stubs_active()
    snap = stored(key, kind)
    rec = snap["records"][0]
    cfg, _ = U.frozen_config()
    p = U.prepare_blind(rec, cfg)
    assert p["status"] == "ok"
    assert p["refine"]["attempted"] is False and p["refine"]["meets_bound"] is True
    assert p["refine"]["closure_catalogue"] == rec["given"]["closure_full_period"]
    assert p["label_record"]["verdict"] in ("stable", "unstable", "undecided")
    assert set(p["twist"]) <= set(U.TWIST_KEEP) | {"unreliable"}      # no twist matrix leaves the worker
    assert p.get("scores") is None and "s2_detail" not in p["twist"]
    row, _cpu = label_one({"set": key, "rec": rec})
    old = next(r for r in F.read_jsonl(labels_path(key, kind)) if r["id"] == rec["id"])
    new = dict(row, state="closed", closure_state="closed_as_generated", closed_by_preparation=False,
               list_index=old["list_index"], **({"pilot_kind": old["pilot_kind"]} if "pilot_kind" in old else {}))
    assert json.dumps(F.plain(new), sort_keys=True) == json.dumps(old, sort_keys=True)


@pytest.mark.parametrize("key,kind", LISTS)
def test_every_used_candidate_has_a_label_row_and_nothing_else_is_stored(key, kind):
    """A candidate whose record closes to 1e-12 after the frozen preparation (closed as generated,
    or closed by the preparation) has a full label row; a record that stays not closed has its
    closure before and after the preparation and no label; a candidate that is not built has
    nothing."""
    snap = stored(key, kind)
    rows = F.read_jsonl(labels_path(key, kind))
    assert [r["id"] for r in rows] == [c["id"] for c in snap["candidates"]]
    recs = {r["id"]: r for r in snap["records"] + snap["not_closed"]}
    for r, c in zip(rows, snap["candidates"]):
        assert r["state"] == c["state"]                       # the state of the list file: the generated closure
        assert r["closed_by_preparation"] == (r["closure_state"] == "closed_by_preparation")
        if c["state"] == "not_built":
            assert set(r) <= {"id", "state", "list_index", "pilot_kind", "group", "closure_state", "closed_by_preparation"}
            assert r["group"] == "not_built" and r["closure_state"] == "not_built"
            continue
        assert r["record_sha256"] == F.sha256_text(F.dump_compact(recs[r["id"]]))
        assert r["status"] == "ok", (r["id"], r.get("error"))
        assert r["closure_state"] == closure_state(c["state"], r)
        assert r["closure_prep"] == c["closure"] == recs[r["id"]]["given"]["closure_full_period"]
        assert (c["state"] == "closed") == (r["closure_prep"] <= F.CLOSURE_MAX) == (r["refine_attempted_by_prep"] is False)
        assert r["meets_closure_bound"] == (r["closure_used"] <= F.CLOSURE_MAX)
        assert ("refine_by_prep" in r) == (c["state"] == "not_closed")
        if c["state"] == "closed":
            assert r["closure_state"] == "closed_as_generated" and r["closure_used"] == r["closure_prep"]
        if r["closure_state"] == "not_closed_after_preparation":
            assert c["state"] == "not_closed" and r["group"] == "not_closed" and r["meets_closure_bound"] is False
            assert r["closure_used"] > F.CLOSURE_MAX and r["closure_used"] <= r["closure_prep"]
            assert set(r) <= NOT_CLOSED_ROW, sorted(set(r) - NOT_CLOSED_ROW)
            assert not (set(r) & set(LABEL_FIELDS))           # no label for a record that stays not closed
            continue
        assert r["closure_state"] in USED and r["meets_closure_bound"] is True and r["closure_used"] <= F.CLOSURE_MAX
        if r["closure_state"] == "closed_by_preparation":
            rf = r["refine_by_prep"]
            assert c["state"] == "not_closed" and r["closure_prep"] > F.CLOSURE_MAX
            assert r["refine_attempted_by_prep"] is True and r["refine_accepted_by_prep"] is True
            assert rf["converged"] is True and rf["closure_refined"] == r["closure_used"] < r["closure_prep"]
            assert rf["state_shift"] <= 1e-6                  # the identity condition of the frozen preparation
        assert r["group"] in ("in_scope", "short_horizon", "stable_out_of_scope", "unstable", "undecided")
        assert (r["group"] == "in_scope") == bool(r["scope"]["in_scope"])
        if r["group"] == "in_scope":
            assert r["verdict"] == "stable" and r["twist_status"] == "ok" and min(r["scope"]["turns"]) >= 20.0
        assert ("hierarchy" in r) == (key == "N2")
    assert not (keys_of(rows) & set(FORBIDDEN)), sorted(keys_of(rows) & set(FORBIDDEN))
    assert not (keys_of(snap) & set(FORBIDDEN)), sorted(keys_of(snap) & set(FORBIDDEN))


def test_no_file_of_this_experiment_holds_a_radius_or_an_id_of_a_round3_test_orbit():
    pat = re.compile(r"(hier114|hpro114)-T\d{4}|lag111-T\d{3}|\"rho_(geo|res|S2|50)\"\s*:")
    for folder in (F.OUT, HERE):
        for p in sorted(folder.rglob("*")):
            if p.is_file() and p.suffix in (".json", ".jsonl", ".md", ".txt", ".py", ".csv", ".log"):
                assert not pat.search(p.read_text(errors="replace")), p
    assert not list(HERE.rglob("__pycache__"))


# ---- the hierarchy criterion of set N2 ------------------------------------------------------------------
def test_n2_criterion_on_the_probes_of_the_scout():
    rows = [json.loads(line) for line in PROBES.read_text().splitlines() if line.strip()]
    built = [r for r in rows if r.get("built")]
    assert len(rows) == 40 and len(built) == 35
    flagged, in_scope = [], []
    for r in built:
        rec = {"masses": r["masses"], "q0": r["q0"], "v0": r["v0"], "period": r["y"][3], "relative_rotation": r["y"][4]}
        h = H.hierarchy(rec)
        scout = bool(r["describe"]["hierarchical"] and r["describe"]["close_pair"] == "12")
        assert h["hierarchical"] == scout, r["id"]
        # on the probes the stricter reading of the design text gives the same flag
        assert (h["light_pair_is_close_pair"] and h["min_outer_over_max_inner"] > 1.0) == h["hierarchical"]
        assert abs(h["h_min_outer_over_inner"] - r["describe"]["winding"]["pair12"]["min_outer_over_inner"]) < 2e-3
        scope = ((r.get("blind") or {}).get("scope") or {}).get("in_scope")
        if scope:
            in_scope.append(r["id"])
        if h["hierarchical"]:
            flagged.append((r["id"], bool(scope), h["light_pair_turns_in_rotating_frame"]))
    assert len(in_scope) == 19
    assert [f[0][-3:] for f in flagged] == ["002", "007", "011", "024", "026", "033"]
    assert [f[0][-3:] for f in flagged if f[1]] == ["002", "007", "024", "026"]      # 4 of the 19 in-scope probes
    assert [f[2] for f in flagged] == [-1, 0, -2, 0, 0, -1]


def test_n2_criterion_is_stable_under_the_number_of_samples():
    rows = [json.loads(line) for line in PROBES.read_text().splitlines() if line.strip()]
    for r in [x for x in rows if x.get("built")][:12]:
        rec = {"masses": r["masses"], "q0": r["q0"], "v0": r["v0"], "period": r["y"][3], "relative_rotation": r["y"][4]}
        a, b = H.hierarchy(rec), H.hierarchy(rec, n=8192)
        assert a["hierarchical"] == b["hierarchical"] and abs(a["h_min_outer_over_inner"] - b["h_min_outer_over_inner"]) < 1e-5


def test_n2_threshold_is_the_fixed_one():
    assert H.THRESHOLD == 1.0 and H.N_SAMPLES == 4096 and H.LIGHT == (0, 1) and H.HEAVY == 2


# ---- the generators are the scout's ---------------------------------------------------------------------
@pytest.mark.parametrize("key,name", [("N1", "chs"), ("N2", "coq"), ("N3", "pmr")])
def test_generator_gives_the_solutions_of_the_scout_bit_for_bit(key, name):
    """The first three draws of the scout's seeded probe, built with the generator of this folder:
    the same built flag and the same five numbers (x1, v1, v2, T, theta) as the scout stored. All
    draws of the three probes are compared by check_against_scout.py."""
    mod = L.module(key)
    rows = F.read_jsonl(F.ROOT / "results" / "130_round4_design" / "families" / ("probe_%s.jsonl" % name))
    for r in rows[:3]:
        _m, y, _info = mod.solve(dict(r["draw"]))
        assert (y is not None) == bool(r.get("built"))
        if y is not None:
            assert np.array_equal(np.asarray(y, dtype=float), np.asarray(r["y"], dtype=float))
    res = json.loads((F.OUT / "scout_reproduction.json").read_text())["sets"][key]
    assert res["same_built_flag"] == res["draws"] == len(rows)
    assert res["solutions_equal_bit_for_bit"] == res["built_by_the_scout"]


# ---- the blind chain -----------------------------------------------------------------------------------------
def test_the_chain_refuses_an_unsealing_and_keeps_its_stubs():
    import u_lib as U
    assert U.stubs_active()
    assert not os.environ.get("RFI_UNSEAL_LOCKBOX")
    src = (HERE / "r4f_lib.py").read_text()
    assert "RFI_UNSEAL_LOCKBOX" in src and "REFUSED" in src
    for name in ("label_lists.py", "counts.py", "r4f_lib.py", "n2_hierarchy.py"):
        text = (HERE / name).read_text()
        assert "sample_neighbour" not in text and "neighbour_work" not in text and "neighbour_blind" not in text


# ---- closure after the frozen preparation (LOGBOOK.md entry 26, decision 1) --------------------------------------
@pytest.mark.parametrize("key,kind", LISTS)
def test_no_list_file_changed_since_it_was_built(key, kind):
    assert F.sha256_file(L.list_path(key, kind)) == LIST_SHA256_AS_BUILT[(key, kind)]


def _rows_in_state(key, kind, state):
    return [r for r in F.read_jsonl(labels_path(key, kind)) if r["closure_state"] == state]


def test_the_counts_of_records_closed_by_the_preparation_are_the_stored_ones():
    got = {"%s_%s" % (key, kind): (len(_rows_in_state(key, kind, "closed_as_generated")),
                                   len(_rows_in_state(key, kind, "closed_by_preparation")),
                                   len(_rows_in_state(key, kind, "not_closed_after_preparation")),
                                   len(_rows_in_state(key, kind, "not_built"))) for key, kind in LISTS}
    assert got == {"N1_test": (165, 39, 63, 53), "N1_pilot": (58, 7, 31, 16), "N2_test": (320, 4, 1, 75),
                   "N2_pilot": (65, 0, 1, 14), "N3_test": (1135, 3, 5, 357), "N3_pilot": (179, 0, 1, 60),
                   "K_test": (300, 0, 0, 0), "U4_test": (200, 0, 0, 0)}
    res = json.loads((F.OUT / "counts.json").read_text())["lists"]
    for name, (a, b, c, d) in got.items():
        s = res[name]
        assert (s["closed_as_generated"], s["closed_by_preparation"], s["not_closed_after_preparation"], s["not_built"]) == (a, b, c, d)
        assert s["closed_after_preparation"] == a + b and s["built"] == a + b + c and s["n_candidates"] == a + b + c + d
        assert s["prep_failed"] == 0 and s["undecided"] == 0


@pytest.mark.parametrize("key,kind", [lk for lk in LISTS if lk in (("N1", "test"), ("N1", "pilot"), ("N2", "test"), ("N3", "test"))])
def test_a_record_closed_by_the_preparation_goes_through_the_frozen_preparation_as_stored(key, kind):
    """The earliest record of the list that the frozen preparation closed: the stored record has a
    closure error above the bound; the frozen preparation worker, as the blind chain runs it,
    attempts its own refinement, accepts it, and uses a state at or below the bound that differs
    from the stored one by no more than its identity condition allows; the row of the blind chain
    equals the stored label row."""
    import u_lib as U
    assert U.stubs_active()
    snap = stored(key, kind)
    old = _rows_in_state(key, kind, "closed_by_preparation")[0]
    rec = next(r for r in snap["not_closed"] if r["id"] == old["id"])
    assert rec["given"]["closure_full_period"] > F.CLOSURE_MAX
    cfg, _ = U.frozen_config()
    assert cfg["refine"]["closure_bound"] == F.CLOSURE_MAX == 1e-12
    p = U.prepare_blind(rec, cfg)
    assert p["status"] == "ok"
    assert p["refine"]["attempted"] is True and p["refine"]["accepted"] is True and p["refine"]["meets_bound"] is True
    assert p["refine"]["closure_catalogue"] == rec["given"]["closure_full_period"]
    assert p["refine"]["closure_used"] == old["closure_used"] <= F.CLOSURE_MAX
    assert p["refine"]["state_shift"] <= cfg["refine"]["max_state_shift"]
    work = np.asarray(p["work"]["q0"] + p["work"]["v0"], dtype=float).ravel()
    have = np.asarray(rec["q0"] + rec["v0"], dtype=float).ravel()
    assert float(np.max(np.abs(work - have))) == p["refine"]["state_shift"]
    assert set(p["twist"]) <= set(U.TWIST_KEEP) | {"unreliable"}
    assert p.get("scores") is None and "s2_detail" not in p["twist"]
    row, _cpu = label_one({"set": key, "rec": rec})
    new = dict(row, state="not_closed", closure_state="closed_by_preparation", closed_by_preparation=True,
               list_index=old["list_index"], **({"pilot_kind": old["pilot_kind"]} if "pilot_kind" in old else {}))
    assert json.dumps(F.plain(new), sort_keys=True) == json.dumps(old, sort_keys=True)


@pytest.mark.parametrize("key,kind", [lk for lk in LISTS if lk[0] in ("N1", "N2", "N3")])
def test_a_record_that_stays_not_closed_leaves_the_worker_without_a_label(key, kind):
    snap = stored(key, kind)
    old = _rows_in_state(key, kind, "not_closed_after_preparation")[0]
    rec = next(r for r in snap["not_closed"] if r["id"] == old["id"])
    row, _cpu = label_one({"set": key, "rec": rec})
    assert set(row) <= set(F.NOT_CLOSED_KEEP) | {"record_sha256", "group"}
    assert not (set(row) & set(LABEL_FIELDS))
    assert row["group"] == "not_closed" and row["meets_closure_bound"] is False and row["refine_attempted_by_prep"] is True
    assert row["closure_prep"] == rec["given"]["closure_full_period"] and row["closure_used"] > F.CLOSURE_MAX
    new = dict(row, state="not_closed", closure_state="not_closed_after_preparation", closed_by_preparation=False,
               list_index=old["list_index"], **({"pilot_kind": old["pilot_kind"]} if "pilot_kind" in old else {}))
    assert json.dumps(F.plain(new), sort_keys=True) == json.dumps(old, sort_keys=True)


def test_closure_state_follows_the_list_state_and_the_bound_after_the_preparation():
    ok = {"id": "x", "status": "ok", "meets_closure_bound": True}
    no = {"id": "x", "status": "ok", "meets_closure_bound": False}
    assert closure_state("not_built", {}) == "not_built"
    assert closure_state("closed", ok) == "closed_as_generated"
    assert closure_state("not_closed", ok) == "closed_by_preparation"
    assert closure_state("not_closed", no) == "not_closed_after_preparation"
    assert closure_state("not_closed", {"id": "x", "status": "error"}) == "not_closed_after_preparation"
    with pytest.raises(RuntimeError):
        closure_state("closed", no)


@pytest.mark.parametrize("key,kind", LISTS)
def test_what_is_served_is_the_stored_records_closed_after_the_preparation_in_draw_order(key, kind):
    snap = stored(key, kind)
    rows = {r["id"]: r for r in F.read_jsonl(labels_path(key, kind))}
    sha, lsha = F.sha256_file(L.list_path(key, kind)), F.sha256_file(labels_path(key, kind))
    served = L.served_checked(key, kind, sha, lsha)
    want = [c["id"] for c in snap["candidates"] if rows[c["id"]]["closure_state"] in USED]
    assert [s["record"]["id"] for s in served] == want
    recs = {r["id"]: r for r in snap["records"] + snap["not_closed"]}
    closed = {r["id"] for r in snap["records"]}
    for s in served:
        rid = s["record"]["id"]
        assert F.dump_compact(s["record"]) == F.dump_compact(recs[rid])          # the stored record, unchanged
        assert s["closed_by_preparation"] == (rid not in closed) == rows[rid]["closed_by_preparation"]
        assert s["closure_generated"] == recs[rid]["given"]["closure_full_period"]
        assert s["closure_after_preparation"] == rows[rid]["closure_used"] <= F.CLOSURE_MAX
        assert (s["closure_generated"] > F.CLOSURE_MAX) == s["closed_by_preparation"]
    assert sum(s["closed_by_preparation"] for s in served) == len(_rows_in_state(key, kind, "closed_by_preparation"))
    # every record closed as generated is served, and no record that stays not closed is
    assert closed <= {s["record"]["id"] for s in served}
    assert not ({r["id"] for r in _rows_in_state(key, kind, "not_closed_after_preparation")} & {s["record"]["id"] for s in served})
    # the records alone, and the default label checksum (LISTS_SHA256.txt)
    assert [r["id"] for r in L.records_checked(key, kind, sha, lsha)] == want
    assert L.registered_sha256(labels_path(key, kind)) == lsha, "run write_sha256.py"
    assert [r["id"] for r in L.records_checked(key, kind, sha)] == want
    with pytest.raises(RuntimeError, match="REFUSED"):
        L.served_checked(key, kind, "0" * 64, lsha)
    with pytest.raises(RuntimeError, match="REFUSED"):
        L.served_checked(key, kind, sha, "0" * 64)


def test_serving_refuses_a_label_file_that_is_not_of_the_list(tmp_path, monkeypatch):
    key, kind = "N2", "pilot"
    sha = F.sha256_file(L.list_path(key, kind))
    rows = F.read_jsonl(labels_path(key, kind))
    bad = [dict(r) for r in rows]
    victim = next(r for r in bad if r["closure_state"] == "not_closed_after_preparation")
    victim["closure_state"] = "closed_by_preparation"          # a row that claims a record it has no label for
    victim["record_sha256"] = "0" * 64
    f = tmp_path / "N2_pilot_labels.jsonl"
    f.write_text("".join(json.dumps(r, sort_keys=True) + "\n" for r in bad))
    monkeypatch.setattr(L, "labels_file", lambda k, kd: f)
    with pytest.raises(RuntimeError, match="REFUSED"):
        L.served_checked(key, kind, sha, F.sha256_file(f))
    f.write_text("".join(json.dumps(r, sort_keys=True) + "\n" for r in rows[:-1]))
    with pytest.raises(RuntimeError, match="REFUSED"):
        L.served_checked(key, kind, sha, F.sha256_file(f))


# ---- the walks ---------------------------------------------------------------------------------------------------
def _row(i, group, hier=False):
    return {"id": "x%03d" % i, "group": group, "hierarchy": {"hierarchical": hier}, "closure_state": "closed_as_generated"}


def test_the_walk_of_the_lock_stops_where_every_quota_that_is_waited_for_is_full():
    q = {"deciding": 2, "unstable": 1, "unstable_limit": 5}
    g = ["not_closed", "in_scope", "not_built", "in_scope", "in_scope", "unstable", "in_scope"]
    rows = [_row(i, x) for i, x in enumerate(g)]
    w = C.lock_walk("N1", rows, q)                 # deciding full at 4; no unstable among the earliest 5: stops at 5
    assert w["candidate_at_which_the_deciding_quota_is_full"] == 4 and w["candidate_at_which_the_walk_stops"] == 5
    assert w["deciding_taken"] == 2 and w["unstable_taken"] == 0 and w["taken"]["deciding"] == ["x001", "x003"]
    w = C.lock_walk("N1", rows, dict(q, unstable_limit=7))     # waited for: the unstable orbit comes at 6
    assert w["candidate_at_which_the_walk_stops"] == 6 and w["unstable_taken"] == 1
    w = C.lock_walk("N1", rows, dict(q, unstable_limit=1))     # the limit lies before the deciding quota is full
    assert w["candidate_at_which_the_walk_stops"] == 4
    w = C.lock_walk("N1", rows, dict(q, deciding=9))           # the list ends first
    assert w["candidate_at_which_the_walk_stops"] is None and w["list_ended_first"] and w["deciding_taken"] == 4
    assert w["unstable_taken"] == 1
    # N2: an in-scope hierarchical orbit is not a deciding orbit; it is taken when met and never waited for
    rows = [_row(0, "in_scope", True), _row(1, "in_scope"), _row(2, "unstable", True), _row(3, "in_scope"), _row(4, "in_scope", True)]
    w = C.lock_walk("N2", rows, {"deciding": 2, "unstable": 1, "unstable_limit": 9, "hierarchical": 5})
    assert w["candidate_at_which_the_walk_stops"] == 4 and w["hierarchical_in_scope_taken"] == 1 and w["deciding_taken"] == 2


def test_counts_walks_and_pilot_selection_are_those_of_the_stored_labels():
    """counts.json and pilot_selection.json are formed again here from the label files: the walks
    under the quotas and search limits of the first lock, the README quota check, the pilot orbits
    and the two gate orbits of N1 (the first two in-scope pilot orbits in walk order)."""
    res = json.loads((F.OUT / "counts.json").read_text())
    pil = json.loads((F.OUT / "pilot_selection.json").read_text())["sets"]
    assert res["walk_of_the_first_lock"] == C.LOCK_WALK
    assert C.LOCK_WALK == {"N1": {"deciding": 64, "unstable": 8, "unstable_limit": 320},
                           "N2": {"deciding": 64, "unstable": 8, "unstable_limit": 400, "hierarchical": 16},
                           "N3": {"deciding": 64, "unstable": 16, "unstable_limit": 100},
                           "K": {"deciding": 32, "unstable": 8, "unstable_limit": 40},
                           "U4": {"deciding": 32, "unstable": 8, "unstable_limit": 160}}
    stops = {}
    for key, kind in LISTS:
        rows = F.read_jsonl(labels_path(key, kind))
        s = res["lists"]["%s_%s" % (key, kind)]
        assert s["labels_file_sha256"] == F.sha256_file(labels_path(key, kind)), "run counts.py"
        assert s["list_file_sha256"] == F.sha256_file(L.list_path(key, kind))
        dec = [C.deciding(key, r) for r in rows]
        assert s["deciding"] == sum(dec) and s["linearly_unstable"] == sum(r["group"] == "unstable" for r in rows)
        assert s["in_scope"] == sum(r["group"] == "in_scope" for r in rows)
        assert all(C.used(r) for r in rows if r["group"] in ("in_scope", "unstable", "short_horizon", "stable_out_of_scope"))
        if kind == "test":
            w = C.lock_walk(key, rows)
            assert json.dumps(F.plain(w), sort_keys=True) == json.dumps(s["walk_of_the_first_lock"], sort_keys=True)
            assert w["deciding_taken"] == C.LOCK_WALK[key]["deciding"] and not w["list_ended_first"]
            assert w["unstable_taken"] == C.LOCK_WALK[key]["unstable"]
            stops[key] = w["candidate_at_which_the_walk_stops"]
            # the lengthening rule of the README: 1.5 times the quota of deciding orbits, 12 linearly unstable
            assert s["quota"]["deciding_long_enough"] and s["quota"]["unstable_long_enough"]
            assert sum(dec) >= 1.5 * C.QUOTAS[key]["deciding"] and s["linearly_unstable"] >= 12
        else:
            recs = {r["id"]: r for r in stored(key, kind)["records"] + stored(key, kind)["not_closed"]}
            p = C.pilot_selection(key, rows, recs)
            assert json.dumps(F.plain(p), sort_keys=True) == json.dumps(pil[key], sort_keys=True)
            assert all(p["full"].values()) and all(p["long_enough_by_margin_1.5"].values())
            by = {r["id"]: r for r in rows}
            assert all(by[i]["group"] == "in_scope" and C.used(by[i]) for i in p["taken"]["plain"] + p["taken"]["edge"])
            assert all(by[i]["pilot_kind"] == "plain" for i in p["taken"]["plain"])
            assert all(by[i]["pilot_kind"] == "edge" for i in p["taken"]["edge"])
            assert all(by[i]["group"] == "unstable" for i in p["taken"]["unstable"])
    assert stops == {"N1": 147, "N2": 199, "N3": 304, "K": 195, "U4": 102}
    # the gate orbits of N1: the first two in-scope candidates of the pilot list in list order
    rows = F.read_jsonl(labels_path("N1", "pilot"))
    first_two = [r["id"] for r in rows if r["group"] == "in_scope"][:2]
    assert [g["id"] for g in pil["N1"]["gate_orbits"]] == first_two == ["r4n1-E000", "r4n1-P001"]
    assert all(g["closure_state"] == "closed_as_generated" for g in pil["N1"]["gate_orbits"])
    # N2: the in-scope hierarchical orbits met before the stop are a group of their own, without a quota
    assert pil["N2"]["taken"]["hierarchical_in_scope"] == ["r4n2-P009", "r4n2-E015"]
    assert set(pil["N1"]["taken"]) == set(pil["N3"]["taken"]) == {"plain", "edge", "unstable"}
    assert pil["N1"]["candidates_walked"] == 41 and pil["N2"]["candidates_walked"] == 40 and pil["N3"]["candidates_walked"] == 74
    # no pilot orbit is a test candidate, and no test list holds a pilot id
    for key in ("N1", "N2", "N3"):
        ids = {c["id"] for c in stored(key, "test")["candidates"]}
        assert not (ids & set(sum(pil[key]["taken"].values(), [])))


def test_n1_closure_table_adds_up():
    res = json.loads((F.OUT / "counts.json").read_text())["lists"]
    for name in ("N1_test", "N1_pilot"):
        t = res[name]["closure_table"]
        for block in (t["by_c"], t["by_period"]):
            for k in ("built", "closed_as_generated", "closed_by_preparation", "closed_after_preparation", "not_closed_after_preparation"):
                assert sum(v[k] for v in block.values()) == t["all"][k]
        for v in [t["all"]] + list(t["by_c"].values()) + list(t["by_period"].values()):
            assert v["closed_as_generated"] + v["closed_by_preparation"] == v["closed_after_preparation"]
            assert v["closed_after_preparation"] + v["not_closed_after_preparation"] == v["built"]
    assert res["N1_test"]["closure_table"]["all"] == {"built": 267, "closed_as_generated": 165, "closed_by_preparation": 39,
                                                      "closed_after_preparation": 204, "not_closed_after_preparation": 63}


# ---- the stand-in draws of experiment 132 (LOGBOOK.md entry 26, decision 11) -----------------------------------------
def test_no_candidate_coincides_with_a_standin_draw_of_experiment_132():
    ok, res = X.run(verbose=False)
    blk = res["standin_draws_of_experiment_132"]
    assert blk["n_draws"] == 136 and blk["n_kept"] == 24 and ok
    assert set(blk["lists"]) == {"%s_%s" % lk for lk in LISTS}
    for name, row in blk["lists"].items():
        assert row["candidates_with_the_mass_shares_of_a_standin_draw"] == [], name
        assert row["nearest_relative_distance_of_mass_shares"] > F.REL_TOL
    k = blk["set_K_by_beta_q_e"]
    assert k["candidates_with_the_parameters_of_a_standin_draw"] == [] and k["nearest_relative_distance"] > F.REL_TOL
    assert 0.019 < k["smallest_distance_in_the_unit_box"] < 0.020 and k["standin_draws_closer_than_0.01_in_the_unit_box"] == 0
    assert "nothing was removed" in blk["consequence"]
    stored_res = json.loads((F.OUT / "exclusions.json").read_text())
    assert json.dumps(F.plain(stored_res["standin_draws_of_experiment_132"]), sort_keys=True) == json.dumps(F.plain(blk), sort_keys=True)


def test_the_standin_exclusion_can_fail():
    st = X.standin_draws()
    assert len(st["params"]) == len(st["masses"]) == 136
    assert any(F.same_params(st["params"][5], t) for t in st["params"])
    assert not any(F.same_params([x * (1 + 1e-6) for x in st["params"][5]], t) for t in st["params"])
    a = X.shares([3.0, 1.0, 2.0])
    assert a == X.shares([0.2, 0.6, 0.4]) or F.same_params(a, X.shares([0.2, 0.6, 0.4]), 1e-15)      # shares do not see the scale
    assert X.unit_box_K([0.08, 10 ** -1.5, 0.10]) == pytest.approx([0.0, 0.0, 0.0], abs=1e-12)
    assert X.unit_box_K([1.25, 1.0, 0.60]) == pytest.approx([1.0, 1.0, 1.0], abs=1e-12)
