"""Round 4, experiment 133: tests of the pilot code. DEVELOPMENT ORBITS ONLY.

Run from the campaign folder, with PYTHONDONTWRITEBYTECODE=1 exported:
    .env/bin/python -B -m pytest experiments/133_round4_pilot/test_p4_pilot.py -p no:cacheprovider -q

No test here starts an entry point in pilot mode: a test that did so would start the pilots once
the lock checksum stands in LOGBOOK.md. The guard is tested through its functions, with stand-in
files in a temporary folder. Every neighbour that a test integrates belongs to a development
orbit of rounds 1 to 3 (the orbits of rehearsal_dev_selection.json); the test file refuses to be
collected if that selection names an id that begins with r4.
"""
from __future__ import annotations

import copy
import hashlib
import json
import os
import pathlib
import sys

os.environ["PYTHONDONTWRITEBYTECODE"] = "1"
sys.dont_write_bytecode = True
HERE = pathlib.Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import numpy as np  # noqa: E402
import pytest  # noqa: E402

import p4_lib as PL  # noqa: E402
import p4_worker as PW  # noqa: E402
import p4_gate as GATE  # noqa: E402
import p4_ladder as LAD  # noqa: E402
import p4_cost as COST  # noqa: E402

SEL = json.loads(PL.REHEARSAL_SELECTION.read_text())
assert not any(str(o["id"]).lower().startswith("r4") for o in SEL["orbits"]), "the rehearsal selection names a round-4 id"


# ---------------------------------------------------------------------------------------------
# numbers of the lock
# ---------------------------------------------------------------------------------------------
def test_grid_and_pilot_ladder_are_those_of_the_lock():
    assert PL.check_grid()
    assert len(PL.PILOT_LADDER) == 24 and PL.PILOT_LADDER[0] == 1e-06 and PL.PILOT_LADDER[-1] == 0.562
    assert list(PL.PILOT_LADDER) == sorted(PL.PILOT_LADDER)
    assert PL.PILOT_LADDER[4] == 1e-05 and PL.PILOT_LADDER[12] == 0.001 and PL.PILOT_LADDER[20] == 0.1
    assert PL.N_NEIGHBOURS == 16 and PL.N_PERIODS == 2000 and PL.RECHECK_STEP == 4 and PL.RECHECK_TOL == 1e-15


def test_whole_number_limits_of_the_gate():
    assert PL.GATE_NEIGHBOURS == 768 and PL.GATE_RECHECKED == 192 and PL.B16_NEIGHBOURS == 6144
    assert PL.gate_limits(768, 192) == {"a": 1, "b": 16, "c": 8, "d": 8, "e": 2}
    assert PL.fails_from_more_than(0.02, 6144) == 123 == PL.B16_FAILS_FROM
    assert PL.fails_from_more_than(0.02, 100) == 3 and PL.fails_from_at_least(0.01, 100) == 1
    assert PL.fails_from_at_least(0.01, 200) == 2 and PL.fails_from_more_than(0.02, 50) == 2


def test_n_of_label_b():
    assert PL.samples_b(33.28) == 544 and PL.samples_b(47.34) == 768
    assert PL.samples_b(1.0) == 16 and PL.samples_b(0.73) == 16 and PL.samples_b(1.0000001) == 32 and PL.samples_b(3) == 48
    with pytest.raises(ValueError):
        PL.samples_b(0.0)


# ---------------------------------------------------------------------------------------------
# the guard (stand-in files only)
# ---------------------------------------------------------------------------------------------
def _stand_ins(tmp_path, lock_text="a stand-in lock\n"):
    lock, log, lst, own = (tmp_path / n for n in ("LOCK.md", "LOGBOOK.md", "LOCK.sha256", "SHA256.txt"))
    lock.write_text(lock_text)
    code = tmp_path / "code.py"
    code.write_text("x = 1\n")
    return lock, log, lst, own, code


def test_guard_refuses_when_the_checksum_is_not_in_the_logbook(tmp_path):
    lock, log, lst, own, code = _stand_ins(tmp_path)
    log.write_text("entry: nothing here\n")
    with pytest.raises(SystemExit) as e:
        PL.lock_guard([code], lock, log, lst, own)
    assert "does not stand in" in str(e.value)
    with pytest.raises(SystemExit):
        PL.lock_guard([code], tmp_path / "absent.md", log, lst, own)


def test_guard_refuses_code_that_the_lock_does_not_cover_and_accepts_covered_code(tmp_path):
    lock, log, lst, own, code = _stand_ins(tmp_path)
    log.write_text("lock checksum " + PL.sha256(lock) + "\n")
    with pytest.raises(SystemExit) as e:
        PL.lock_guard([code], lock, log, lst, own)
    assert "does not cover" in str(e.value)
    # covered by the checksum list of the lock
    lst.write_text(PL.sha256(code) + "  experiments/133_round4_pilot/code.py\n")
    info = PL.lock_guard([code], lock, log, lst, own)
    assert info["lock_sha256"] == PL.sha256(lock) and info["lock_sha256_stands_in_logbook"]
    # covered through SHA256.txt of this folder, whose checksum the lock states
    own.write_text(PL.sha256(code) + "  code.py\n")
    lst.write_text(PL.sha256(own) + "  experiments/133_round4_pilot/SHA256.txt\n")
    assert PL.lock_guard([code], lock, log, lst, own)["code_covered"]
    # the code changes after the lock: refused again
    code.write_text("x = 2\n")
    with pytest.raises(SystemExit):
        PL.lock_guard([code], lock, log, lst, own)


def test_guard_refuses_the_first_lock_although_its_checksum_is_in_the_logbook(tmp_path, monkeypatch):
    lock, log, lst, own, code = _stand_ins(tmp_path)
    log.write_text("lock checksum " + PL.sha256(lock) + "\n")
    lst.write_text(PL.sha256(code) + "  code.py\n")
    monkeypatch.setattr(PL, "FIRST_LOCK_SHA256", PL.sha256(lock))
    with pytest.raises(SystemExit) as e:
        PL.lock_guard([code], lock, log, lst, own)
    assert "first pre-pilot lock" in str(e.value)
    # the checksum that entry 26 names is the one written in the code
    assert "ab066f1450bdf44e916d5170ba2f0cd436b90ab2ae902004a4e889472bfd6fe3" in PL.LOGBOOK.read_text()
    monkeypatch.undo()
    assert PL.FIRST_LOCK_SHA256 == "ab066f1450bdf44e916d5170ba2f0cd436b90ab2ae902004a4e889472bfd6fe3"


def test_the_real_lock_is_refused_while_it_is_the_first_lock_or_not_in_the_logbook():
    """States what holds NOW; it never starts anything. Once the rebuilt lock stands in the
    logbook and covers the code, the guard holds and this test only reports that."""
    sha = PL.sha256(PL.LOCK) if PL.LOCK.exists() else None
    if sha is None or sha == PL.FIRST_LOCK_SHA256 or sha not in PL.LOGBOOK.read_text():
        with pytest.raises(SystemExit):
            PL.lock_guard([PL.HERE / "p4_lib.py"])
    else:
        pytest.skip("the rebuilt lock stands in LOGBOOK.md: the guard is no longer expected to refuse")


def test_rehearsal_refuses_round_4_ids_and_pilot_refuses_other_families(tmp_path):
    with pytest.raises(SystemExit):
        PL.refuse_r4_in_rehearsal(["lag113-D033", "r4zz-P001"])
    PL.refuse_r4_in_rehearsal(["lag113-D033"])
    bad = copy.deepcopy(SEL)
    bad["orbits"][0]["id"] = "r4zz-E000"
    f = tmp_path / "sel.json"
    f.write_text(json.dumps(bad))
    with pytest.raises(SystemExit):
        PL.rehearsal_family(f)
    for fam in ("K", "U4", "DEV", "L"):
        with pytest.raises(SystemExit):
            PL.pilot_family(fam)
    with pytest.raises(SystemExit):
        PL.Mode(False, tmp_path)                         # a pilot has one output folder
    with pytest.raises(SystemExit):
        PL.Mode(True, tmp_path).fam_dir("N1")            # a rehearsal has no round-4 family
    fam = PL.rehearsal_family()
    with pytest.raises(SystemExit):
        PL.refuse_unselected(fam, ["lag113-D001"])       # a development orbit that is not in the selection
    PL.refuse_unselected(fam, [o["id"] for o in fam["orbits"]])
    assert len(fam["gate_orbits"]) == 2 and all(o["role"] == "in_scope" for o in fam["orbits"] if o["id"] in fam["gate_orbits"])


def test_rehearsal_names_say_rehearsal(tmp_path):
    m = PL.Mode(True, tmp_path)
    assert "rehearsal_on_development_orbits" in m.path("DEV", "neighbours.jsonl").name
    assert m.stamp({})["what_this_is"] == "rehearsal on development orbits"
    assert "rehearsal on development orbits" in PL.rehearsal_family()["orbits"][0]["record"]["given"]["what_this_is"]


# ---------------------------------------------------------------------------------------------
# the worker: grids, the two identities
# ---------------------------------------------------------------------------------------------
@pytest.mark.parametrize("s,n_b", [(32, 16), (64, 16), (512, 16), (32, 48), (64, 32), (512, 544), (512, 768), (32, 544)])
def test_union_grid(s, n_b):
    period, chunk = 271.04398464091, 4
    union, idx_a, idx_b, grid_a = PW.union_grid(period, chunk, s, n_b)
    assert np.array_equal(grid_a, period * np.arange(chunk * s + 1) / s)       # the frozen grid, bit for bit
    assert np.array_equal(union[idx_a], grid_a)
    assert np.all(np.diff(union) > 0) and union[0] == 0.0 and union[-1] == grid_a[-1]
    assert len(idx_b) == chunk * n_b + 1 and np.all(np.diff(idx_b) > 0)
    assert np.allclose(union[idx_b], period * np.arange(chunk * n_b + 1) / n_b, rtol=1e-15, atol=0)
    # the 16-per-period times of label A are among the times of label B, as the same numbers
    stride_a, stride_b = s // 16, n_b // 16
    assert np.array_equal(union[idx_a[::stride_a]], union[idx_b[::stride_b]])
    if n_b == 16:
        assert len(union) == len(grid_a)


def _dev_jobs(n_b_of, n_periods=200, rungs=(4, 12, 16, 20, 23), ks=(0, 1)):
    """Jobs on development orbits of the rehearsal selection, with the stored reference orbit."""
    from rfi import neighbourhood as nb
    frozen = PL.frozen_config()
    cfg = PL.run_cfg(frozen, n_periods, n_periods // 2)
    fam = PL.rehearsal_family()
    jobs = []
    for o in fam["orbits"]:
        if o["id"] not in n_b_of:
            continue
        row = {r["id"]: r for r in PL.read_jsonl(PL.ROOT / o["record"]["given"]["prep_file"])}[o["id"]]
        import label_v2 as V2
        mu = V2.orbit_context(row["orb"])["mu"]
        for j in rungs:
            for k in ks:
                job = nb.make_jobs(row["orb"], PL.PILOT_LADDER, 16, cfg, tag="t")[j * 16 + k]
                assert job["rho_index"] == j and job["k"] == k
                job["mu"] = mu
                job["pilot"] = {"family": "DEV", "role": o["role"], "label_b_n": n_b_of[o["id"]],
                                "revolutions_per_period": o["revolutions_per_period"], "what_this_is": PL.REHEARSAL_WORDS}
                jobs.append(job)
    return jobs


def _same(a, b):
    return json.dumps(a, sort_keys=True) == json.dumps(b, sort_keys=True)


def test_identity_i_pilot_path_gives_the_frozen_record_and_ii_label_b_with_16_is_label_a():
    """(i) field by field against the frozen worker; (ii) label B with n = 16 is label A; and the
    second run reproduces the frozen record for other n."""
    ids = {"lag113-D033": 16, "hier116-D000": 16, "liliao_large:roadmap_case2:12.5000_7.9000": 16}
    jobs16 = _dev_jobs(ids)
    n_second = 0
    for job in jobs16:
        p = PW.neighbour_pilot(job)                  # frozen worker, then the second run in the same process
        f = PW.frozen_only(job)                      # the frozen worker again, after second runs were made
        assert _same({k: v for k, v in f.items() if k not in PW.TIMING_KEYS}, PW.frozen_part(p)), job["id"]
        assert set(p) - set(f) <= set(PW.ADDED_KEYS)
        for h in ("100", "200"):
            assert p["label_a"][h] == PL.label_a(f, job["mu"], int(h))
        b = p["label_b"]
        assert b["n"] == 16 and b["labels"] == p["label_a"], job["id"]
        if b["second_run"]:
            n_second += 1
            assert b["second_run_equals_first"] is True and b["fields_that_differ"] == []
            for h, d in b["horizons"].items():
                assert d["excursion"] == p["horizons"][h]["excursion"]
                assert d["linear_excursion"] == p["linear"][h]["excursion"] and d["linear_span"] == p["linear"][h]["span"]
    assert n_second >= 8
    # other n: the second run is the first run again, whatever the output times
    n_second = 0
    for n_b in (48, 544):
        for job in _dev_jobs({"liliao_large:roadmap_case2:12.5000_7.9000": n_b, "lag113-D033": n_b}, rungs=(4, 14, 18), ks=(2,)):
            p = PW.neighbour_pilot(job)
            b = p["label_b"]
            assert b["n"] == n_b and "error" not in b
            if b["second_run"]:
                n_second += 1
                assert b["second_run_equals_first"] is True
                for h, d in b["horizons"].items():
                    assert d["excursion"] >= p["horizons"][h]["excursion"]      # more sample times that include those of label A
            else:
                assert b["labels"] == p["label_a"]
    assert n_second >= 3


def test_linear_excursion_with_16_samples_is_the_frozen_one():
    import label_v2 as V2
    from rfi import neighbourhood as nb
    job = _dev_jobs({"hier116-D000": 16}, rungs=(12,), ks=(3,))[0]
    orb = job["orb"]
    x, info = nb.sample_neighbour(orb, job["rho"], job["rho_index"], job["k"], PL.BASE_SEED, "uniform")
    a = V2.linear_excursion(orb, x, info["phase"], [1, 7, 50])
    b = PW.linear_excursion_n(orb, x, info["phase"], [1, 7, 50], 16)
    assert a == b
    c = PW.linear_excursion_n(orb, x, info["phase"], [1, 7, 50], 48)
    assert all(c[p] >= a[p] for p in a)


def test_unstable_orbit_and_an_early_end():
    """A linearly unstable development orbit: runs that end early carry a label word and no second run."""
    jobs = _dev_jobs({"lag113-D000": 16}, rungs=(4, 20), ks=(0, 1, 2))
    words = set()
    for job in jobs:
        p = PW.neighbour_pilot(job)
        assert not PL.missing_label_fields(p, 200)
        assert p["end_reason"] == p["status"] and p["relative_energy_error"] == p["energy_err"]
        words.add(p["label_a"]["200"])
        assert p["label_b"]["labels"]["200"] == p["label_a"]["200"]
    assert words & {"escape", "close", "chaotic"}


def test_second_run_equals_the_frozen_run_at_every_kind_of_end():
    """`second_run` against the frozen rfi.neighbourhood.run_state, called directly, for runs that
    end by completion, close approach, escape and step limit (the last one forced by a small step
    allowance), with output times that are no multiple of the frozen ones."""
    from rfi import neighbourhood as nb
    seen = set()
    cases = [("lag113-D033", j, k, {}) for j in (4, 12, 16, 20, 23) for k in (0, 1)]
    cases += [("lag113-D033", 4, 0, {"max_steps_factor": 0.9}), ("hier116-D000", 22, 1, {"max_steps_factor": 0.9}),
              ("liliao_large:roadmap_case2:12.5000_7.9000", 20, 0, {})]
    for oid, j, k, over in cases:
        job = _dev_jobs({oid: 16}, rungs=(j,), ks=(k,))[0]
        cfg = dict(job["cfg"], **over)
        x, info = nb.sample_neighbour(job["orb"], job["rho"], j, k, PL.BASE_SEED, "uniform")
        frozen = nb.run_state(job["orb"], x, cfg)
        for n_b in (16, 48, 272):
            sec = PW.second_run(job["orb"], x, cfg, n_b)
            same, diff = PW.equals_first_run(frozen, sec)
            assert same, (oid, j, k, n_b, diff)
        seen.add(frozen["status"])
    assert {"completed", "close", "escape", "steplimit"} <= seen


# ---------------------------------------------------------------------------------------------
# fields that label v2 reads
# ---------------------------------------------------------------------------------------------
def _rec(oid, j, k, label="regular", b=None, tag="pilot", **over):
    """A made-up neighbour record at the horizon 2,000."""
    alive = label not in ("escape", "close", "steplimit")
    h = {"alive": alive}
    if alive:
        h.update({"megno": 5.0 if label == "chaotic" else 2.0, "energy_err": 1e-8 if label == "unreliable" else 1e-13,
                  "excursion": 9.0 if label == "regular_not_near" else 1.0})
    r = {"id": f"{oid}|{tag}|r{j}|k{k}", "orbit": oid, "rho_index": j, "k": k, "rho": PL.PILOT_LADDER[j],
         "status": "completed" if alive else label, "horizons": {"2000": h}, "level_shift": 0.001 * (j + 1), "cpu_total": 1.0}
    word = {"regular": "regular_near", "regular_not_near": "regular_not_near"}.get(label, label)
    if label in ("regular", "regular_not_near"):
        r["linear"] = {"2000": {"span": 2000, "excursion": 1.0}}
    r["base_label"] = {"2000": "regular" if label in ("regular", "regular_not_near") else label}
    r["label_a"] = {"2000": word}
    r["label_b"] = {"n": 544, "second_run": alive, "second_run_equals_first": True if alive else None, "labels": {"2000": b or word}}
    r.update(over)
    return r


def test_fields_that_label_v2_reads():
    r = _rec("o", 0, 0)
    assert PL.missing_label_fields(r, 2000) == [] and PL.label_a(r, 1.0, 2000) == "regular_near"
    assert PL.missing_label_fields(None) == ["the record itself"]
    r2 = copy.deepcopy(r)
    del r2["linear"]
    assert PL.missing_label_fields(r2, 2000) == ["linear[2000]"] and PL.label_a(r2, 1.0, 2000) == "no_label"
    r3 = copy.deepcopy(r)
    del r3["horizons"]["2000"]["megno"]
    assert PL.missing_label_fields(r3, 2000) == ["horizons[2000].megno"]
    assert PL.missing_label_fields({"status": "error", "horizons": {}}, 2000) == ["horizons[2000]"]
    assert PL.missing_label_fields(_rec("o", 0, 0, "escape"), 2000) == []
    assert PL.label_a(_rec("o", 0, 0, "regular_not_near"), 1.0, 2000) == "regular_not_near"
    assert PL.label_a(_rec("o", 0, 0, "chaotic"), 1.0, 2000) == "chaotic"
    assert PL.label_a(_rec("o", 0, 0, "unreliable"), 1.0, 2000) == "unreliable"


# ---------------------------------------------------------------------------------------------
# the gate on made-up records
# ---------------------------------------------------------------------------------------------
def _gate_inputs():
    gate = ["g1", "g2"]
    plan_file = {"family": "N1", "gate_orbits": gate, "plan": PL.registered_plan(),
                 "orbits": [{"id": g, "role": "in_scope"} for g in gate]}
    main = {}
    for g in gate:
        for j in range(24):
            for k in range(16):
                r = _rec(g, j, k, "regular" if j < 12 else "chaotic")
                main[r["id"]] = r
    re = {}
    for g in gate:
        for j in range(24):
            for k in range(0, 16, 4):
                r = _rec(g, j, k, "regular" if j < 12 else "chaotic", tag="tol")
                re[r["id"]] = r
    prep = {g: {"id": g, "mu": 1.0} for g in gate}
    return plan_file, main, re, prep


def _verdicts(res):
    return {c["criterion"]: (c["count"], c["fails_from"], c["of"], c["verdict"]) for c in res["criteria"]}


def test_gate_all_criteria_hold_and_each_limit_is_a_whole_number_of_the_lock():
    plan_file, main, re, prep = _gate_inputs()
    res = GATE.evaluate_gate(plan_file, main, re, prep)
    v = _verdicts(res)
    assert res["gate_met"] and res["gate_neighbours"] == 768 and res["gate_neighbours_run_again"] == 192
    assert v == {"a": (0, 1, 768, "holds"), "b": (0, 16, 768, "holds"), "c": (0, 8, 768, "holds"), "d": (0, 8, 768, "holds"),
                 "e": (0, 2, 192, "holds")}
    assert res["printed_and_deciding_nothing"]["largest_relative_energy_error_of_a_neighbour_labelled_regular"] == 1e-13
    ids = sorted(main)

    def with_changes(n, change):
        m = copy.deepcopy(main)
        for jid in [i for i in ids if "|r0|" in i or "|r1|" in i][:n]:
            change(m, jid)
        return _verdicts(GATE.evaluate_gate(plan_file, m, re, prep))

    # b: 15 differing neighbours hold, 16 fail
    flip = lambda m, jid: m[jid]["label_b"]["labels"].update({"2000": "regular_not_near"})  # noqa: E731
    assert with_changes(15, flip)["b"] == (15, 16, 768, "holds") and with_changes(16, flip)["b"] == (16, 16, 768, "fails")
    # b: a label B that could not be formed counts as differing
    lost = lambda m, jid: m[jid].update({"label_b": {"n": 544, "labels": {}, "error": "x"}})  # noqa: E731
    assert with_changes(16, lost)["b"][3] == "fails"
    # c: 7 runs at the step limit hold, 8 fail
    def steplimit(m, jid):
        oid, _, rj, kk = jid.split("|")
        m[jid] = _rec(oid, int(rj[1:]), int(kk[1:]), "steplimit")
    assert with_changes(7, steplimit)["c"] == (7, 8, 768, "holds") and with_changes(8, steplimit)["c"] == (8, 8, 768, "fails")
    # d: 7 neighbours that miss the energy condition only hold, 8 fail; one that also misses MEGNO does not count
    def energy_only(m, jid):
        oid, _, rj, kk = jid.split("|")
        m[jid] = _rec(oid, int(rj[1:]), int(kk[1:]), "unreliable",
                      energy_only={"2000": {"energy_err": 1e-8, "megno_ok": True, "near": True, "meets_every_other_condition_of_regular": True}})
    assert with_changes(7, energy_only)["d"] == (7, 8, 768, "holds") and with_changes(8, energy_only)["d"] == (8, 8, 768, "fails")
    def energy_and_megno(m, jid):
        oid, _, rj, kk = jid.split("|")
        m[jid] = _rec(oid, int(rj[1:]), int(kk[1:]), "unreliable",
                      energy_only={"2000": {"energy_err": 1e-8, "megno_ok": False, "near": None, "meets_every_other_condition_of_regular": False}})
    assert with_changes(20, energy_and_megno)["d"] == (0, 8, 768, "holds")
    # a: one record without its linear excursion, or one missing record, fails
    assert with_changes(1, lambda m, jid: m[jid].pop("linear"))["a"] == (1, 1, 768, "fails")
    assert with_changes(1, lambda m, jid: m.pop(jid))["a"] == (1, 1, 768, "fails")


def test_gate_criterion_e_and_the_energy_criterion_of_the_first_lock_is_gone():
    plan_file, main, re, prep = _gate_inputs()
    ids = sorted(re)
    def change(n):
        r2 = copy.deepcopy(re)
        for jid in ids[:n]:
            oid, _, rj, kk = jid.split("|")
            was_regular = int(rj[1:]) < 12
            r2[jid] = _rec(oid, int(rj[1:]), int(kk[1:]), "chaotic" if was_regular else "regular", tag="tol")
        return _verdicts(GATE.evaluate_gate(plan_file, main, r2, prep))
    assert change(1)["e"] == (1, 2, 192, "holds") and change(2)["e"] == (2, 2, 192, "fails")
    # a change between two words that are both "not regular" is not a change of the label
    r2 = copy.deepcopy(re)
    for jid in [i for i in ids if "|r20|" in i]:
        oid, _, rj, kk = jid.split("|")
        r2[jid] = _rec(oid, 20, int(kk[1:]), "escape", tag="tol")
    res = GATE.evaluate_gate(plan_file, main, r2, prep)
    assert _verdicts(res)["e"][0] == 0 and res["printed_and_deciding_nothing"]["re-checked_neighbours_whose_label_word_changes_at_all"] == 8
    # a planned re-check without a record counts as a change
    r2 = copy.deepcopy(re)
    r2.pop(ids[0]); r2.pop(ids[1])
    assert _verdicts(GATE.evaluate_gate(plan_file, main, r2, prep))["e"][3] == "fails"
    # an energy error of 5e-10 on every regular neighbour (above the 1e-10 of the first lock, inside the label) decides nothing
    m = copy.deepcopy(main)
    for r in m.values():
        if r["horizons"]["2000"].get("alive"):
            r["horizons"]["2000"]["energy_err"] = 5e-10
    res = GATE.evaluate_gate(plan_file, m, re, prep)
    assert res["gate_met"] and res["printed_and_deciding_nothing"]["largest_relative_energy_error_of_a_neighbour_labelled_regular"] == 5e-10


def test_criterion_b_on_all_sixteen_in_scope_orbits():
    orbits = [{"id": f"o{i:02d}", "role": "in_scope"} for i in range(16)] + [{"id": f"u{i}", "role": "unstable"} for i in range(2)]
    plan_file = {"family": "N1", "gate_orbits": ["o00", "o01"], "plan": PL.registered_plan(), "orbits": orbits}
    main = {}
    for o in orbits:
        for j in range(24):
            for k in range(16):
                r = _rec(o["id"], j, k, "regular" if j < 10 else "escape")
                main[r["id"]] = r
    prep = {o["id"]: {"mu": 1.0} for o in orbits}
    ids = [i for i in sorted(main) if i.startswith("o") and "|r3|" in i or i.startswith("o") and "|r4|" in i]
    def n_differ(n, also_unstable=0):
        m = copy.deepcopy(main)
        for jid in ids[:n]:
            m[jid]["label_b"]["labels"]["2000"] = "regular_not_near"
        for jid in [i for i in sorted(main) if i.startswith("u") and "|r2|" in i][:also_unstable]:
            m[jid]["label_b"]["labels"]["2000"] = "regular_not_near"
        return GATE.evaluate_b16(plan_file, m, prep)
    r = n_differ(122, also_unstable=30)
    assert r["criteria"][0]["count"] == 122 and r["criteria"][0]["fails_from"] == 123 and r["criteria"][0]["of"] == 6144 and r["gate_met"]
    assert r["printed_and_deciding_nothing"]["of_them_label_A_and_label_B_differ"] == 30
    r = n_differ(123)
    assert r["criteria"][0]["verdict"] == "fails" and not r["gate_met"]


# ---------------------------------------------------------------------------------------------
# the ladder rule
# ---------------------------------------------------------------------------------------------
def test_ladder_rule_seven_steps():
    G = LAD.GRID
    assert len(G) == 24 and G[0] == 1e-06 and G[-1] == 0.562
    # step 2: no radius inside the ladder
    r = LAD.ladder_rule([1e-06 / 3, 0.562 * 3], [-1, 1])
    assert r["ladder"] == list(G) and r["a"] is None
    assert LAD.ladder_rule([], [])["ladder"] == list(G)
    # the ordinary case: radii within one decade give 12 to 14 rungs
    r = LAD.ladder_rule([0.003, 0.008, 0.02], [0, 0, 0])
    assert r["a"] == 0.003 and r["b"] == 0.02 and r["lowest_rung"] == 0.000178 and r["top_rung"] == 0.178
    assert r["ladder"][0] == 0.000178 and r["ladder"][-1] == 0.178 and len(r["ladder"]) == 13
    # step 4: a grid value equal to a / 10 is taken; a radius with code -1 gives 1e-06
    r = LAD.ladder_rule([0.01, 0.02], [0, 0])
    assert r["a_over_10"] == 0.01 / 10.0 and r["lowest_rung"] == max(g for g in G if g <= 0.01 / 10.0)
    assert LAD.ladder_rule([0.01, 0.02, 1e-06 / 3], [0, 0, -1])["lowest_rung"] == 1e-06
    assert LAD.ladder_rule([5e-06, 0.02], [0, 0])["lowest_rung"] == 1e-06          # no grid value at most a / 10
    # step 5: code +1 gives 0.562; no grid value at least b x 10^0.75 gives 0.562
    assert LAD.ladder_rule([0.01, 0.02, 1.686], [0, 0, 1])["top_rung"] == 0.562
    assert LAD.ladder_rule([0.01, 0.2], [0, 0])["top_rung"] == 0.562
    r = LAD.ladder_rule([0.01, 0.0999], [0, 0])
    assert r["top_rung"] == 0.562 and r["b_times_10_to_0.75"] == 0.0999 * 10.0 ** 0.75
    assert LAD.ladder_rule([0.0178], [0])["top_rung"] == min(g for g in G if g >= 0.0178 * 10.0 ** 0.75)
    # one radius: both ends from the same number. 0.001 x 10^0.75 = 0.0056234 lies above the rounded grid value
    # 0.00562, so the top rung is the next grid value: the comparison is made on the rounded values (step 7)
    r = LAD.ladder_rule([0.001], [0])
    assert r["lowest_rung"] == 0.0001 and r["top_rung"] == 0.01 and len(r["ladder"]) == 9
    r = LAD.ladder_rule([0.00099], [0])
    assert r["lowest_rung"] == 5.62e-05 and r["top_rung"] == 0.00562
    with pytest.raises(ValueError):
        LAD.ladder_rule([0.1], [2])


def test_rho50_codes():
    lad = list(PL.PILOT_LADDER)
    sh = [1.0] * 10 + [0.75, 0.25] + [0.0] * 12
    v, c = PL.rho50_coded(lad, sh)
    assert c == 0 and lad[10] < v < lad[11] and abs(np.log(v) - 0.5 * (np.log(lad[10]) + np.log(lad[11]))) < 1e-12
    assert PL.rho50_coded(lad, [0.25] + [1.0] * 23) == (lad[0] / 3.0, -1)
    assert PL.rho50_coded(lad, [1.0] * 24) == (lad[-1] * 3.0, 1)
    # the lowest downward crossing is read
    sh = [1.0, 0.0, 1.0, 1.0, 0.0] + [0.0] * 19
    v, c = PL.rho50_coded(lad, sh)
    assert c == 0 and lad[0] < v < lad[1]


# ---------------------------------------------------------------------------------------------
# the cost rule
# ---------------------------------------------------------------------------------------------
def test_cost_formula_by_hand():
    c, R, n = {"N1": 7.0, "N2": 1.1, "N3": 1.2}, {"N1": 13, "N2": 13, "N3": 13}, {"N1": 72, "N2": 84, "N3": 80}
    p = COST.project(c, R, n)
    t = p["steps"][0]["terms"]
    assert abs(t["main_N1"] - 72 * 13 * 32 * 7.0 / 3600) < 1e-12 and abs(t["main_N2"] - 84 * 13 * 32 * 1.1 / 3600) < 1e-12
    assert abs(t["main_N3"] - 80 * 13 * 32 * 1.2 / 3600) < 1e-12 and t["main_K"] == 3.0 and t["main_U4"] == 6.5
    mains = t["main_N1"] + t["main_N2"] + t["main_N3"] + 9.5
    assert abs(t["recheck"] - 0.13 * mains) < 1e-12
    assert abs(t["long_N1"] - 8 * 6 * 32 * 7.0 * 4 * 1.3 / 3600) < 1e-12
    assert abs(t["long_N2"] - 24 * 6 * 32 * 1.1 * 16 * 1.3 / 3600) < 1e-12
    assert abs(t["long_N3"] - 24 * 6 * 32 * 1.2 * 16 * 1.3 / 3600) < 1e-12
    assert abs(t["projection"] - (mains * 1.13 + t["long_N1"] + t["long_N2"] + t["long_N3"] + 5.0)) < 1e-9
    assert p["cuts_triggered"] == [] and t["projection"] < 240                   # the ceiling (LOGBOOK.md entry 28, decision 1)


def test_cost_cuts_in_the_registered_order():
    R, n = {"N1": 14, "N2": 14, "N3": 14}, {"N1": 72, "N2": 84, "N3": 80}
    seen = set()
    for scale in (1.0, 1.12, 1.2, 1.25, 1.5, 1.7, 3.0):
        c = {"N1": 7.0 * scale, "N2": 1.1 * scale, "N3": 1.2 * scale}
        p = COST.project(c, R, n)
        k = len(p["cuts_triggered"])
        seen.add(k)
        assert p["cuts_triggered"] == list(range(1, k + 1))                         # one at a time, in order
        for i, s in enumerate(p["steps"]):
            assert s["cuts_applied"] == list(range(1, i + 1))
            if i < len(p["steps"]) - 1:
                assert s["terms"]["projection"] > 240                               # a cut is applied only above the ceiling
        if k < 5:
            assert p["final"]["projection"] <= 240
        prev = p["steps"][0]["terms"]
        for s in p["steps"][1:]:
            t, i = s["terms"], s["cuts_applied"][-1]
            changed = {x for x in t if abs(t[x] - prev[x]) > 1e-12}
            want = {1: {"long_N1"}, 2: {"main_U4", "recheck"}, 3: {"long_N2", "long_N3"}, 4: {"main_N1", "recheck"},
                    5: {"main_N3", "recheck"}}[i] | {"projection"}
            assert changed == want, (i, changed)
            prev = t
        st = p["state_after_the_cuts"]
        assert st["orbits"]["N1"] == (56 if k >= 4 else 72) and st["orbits"]["N3"] == (64 if k >= 5 else 80)
        assert st["horizon_list_orbits"]["N2"] == (16 if k >= 3 else 24) and st["horizon_list_orbits"]["N1"] == (0 if k >= 1 else 8)
    assert {0, 5} <= seen and len(seen) >= 4
    # set N1 not run (the gate is not met): its terms are zero and cuts 1 and 4 change nothing but are counted in order
    p = COST.project({"N1": 0.0, "N2": 1.1, "N3": 1.2}, {"N1": 0, "N2": 14, "N3": 14}, n, run={"N1": False, "N2": True, "N3": True})
    assert p["steps"][0]["terms"]["main_N1"] == 0.0 and p["steps"][0]["terms"]["long_N1"] == 0.0 and p["cuts_triggered"] == []


def test_orders_of_the_cuts_are_those_of_entry_25_decision_10():
    cuts = PL.COST["cuts"]
    assert "horizon list of N1" in cuts[0] and "U4" in cuts[1] and "24 to 16" in cuts[2]
    assert "N1 from 64 to 48" in cuts[3] and "N3 from 64 to 48" in cuts[4]
    # the ceiling: 240 CPU hours in place of 200 (LOGBOOK.md entry 28, decision 1), set in p4_cost.py; the entry of
    # p4_lib.COST is left as rehearsed (200.0), is read by no code and is replaced in the constants of the cost script
    assert COST.CEILING_CPU_HOURS == 240.0 and COST.C["ceiling_cpu_hours"] == 240.0 and PL.COST["recheck_factor"] == 0.13
    assert COST.project({"N1": 7.0, "N2": 1.1, "N3": 1.2}, {"N1": 14, "N2": 14, "N3": 14}, {"N1": 72, "N2": 84, "N3": 80})["ceiling_cpu_hours"] == 240.0
    assert {k: v for k, v in COST.C.items() if k != "ceiling_cpu_hours"} == {k: v for k, v in PL.COST.items() if k != "ceiling_cpu_hours"}


# ---------------------------------------------------------------------------------------------
# the prediction dry run: nothing but "ran" and CPU seconds leaves the worker
# ---------------------------------------------------------------------------------------------
def test_prediction_dry_run_returns_no_number_of_the_rule():
    import p4_predict_dryrun as DRY
    fam = PL.rehearsal_family()
    recs = {o["id"]: o["record"] for o in fam["orbits"]}
    out = DRY.predict_discard({"id": "lag113-D033", "rec": recs["lag113-D033"], "what_this_is": PL.REHEARSAL_WORDS})
    assert set(out) == set(DRY.RETURNED_KEYS) and out["outcome"] == "ran" and out["cpu_seconds"] > 0
    out = DRY.predict_discard({"id": "lag113-D000", "rec": recs["lag113-D000"], "what_this_is": PL.REHEARSAL_WORDS})
    assert set(out) == set(DRY.RETURNED_KEYS) and out["outcome"].startswith("not called")
    broken = dict(recs["lag113-D033"], masses=[1.0, 1.0])
    out = DRY.predict_discard({"id": "x", "rec": broken, "what_this_is": PL.REHEARSAL_WORDS})
    assert set(out) == set(DRY.RETURNED_KEYS) and out["outcome"].startswith("error")


# ---------------------------------------------------------------------------------------------
# a small rehearsal end to end (reduced plan), in a temporary folder
# ---------------------------------------------------------------------------------------------
def test_reduced_rehearsal_end_to_end_and_resume(tmp_path):
    import p4_run as RUN
    out = str(tmp_path / "reh")
    base = ["--rehearsal-dev", "--rehearsal-reduced", "--out", out]
    # the remaining pilots are refused before the gate result exists
    with pytest.raises(SystemExit) as e:
        RUN.main(["pilot", "--workers", "1"] + base)
    assert "gate result does not exist" in str(e.value)
    assert RUN.main(["gate", "--workers", "2"] + base) == 0
    mode = PL.Mode(True, out)
    nb_file = mode.path("DEV", "neighbours.jsonl")
    rows = PL.read_jsonl(nb_file)
    assert len(rows) == 2 * 6 * 4 and all(r["what_this_is"] == PL.REHEARSAL_WORDS for r in rows)
    assert all(p.name.startswith("rehearsal_on_development_orbits__") for p in mode.fam_dir("DEV").iterdir())
    # resume: cut the last line, turn one record into an error, start again
    text = nb_file.read_text().splitlines()
    broken = json.loads(text[3])
    broken["status"] = "error"
    text[3] = json.dumps(broken)
    nb_file.write_text("\n".join(text[:-1]) + "\n" + text[-1][:40])
    before = {r["id"]: r for r in PL.read_jsonl(nb_file) if r.get("status") != "error"}
    assert len(before) == 46
    assert RUN.main(["gate", "--workers", "2", "--stage", "main"] + base) == 0
    after = PL.records_by_id(nb_file)
    assert len(after) == 48 and len(PL.read_jsonl(nb_file)) == 48
    for jid, r in before.items():                                   # finished jobs are kept as they were
        assert after[jid] == r
    again = after[broken["id"]]                                     # the two jobs run again give the first records
    first = json.loads(text[3]); first["status"] = again["status"]
    assert PW.frozen_part(again) == PW.frozen_part(first)
    j = PL.read_jsonl(mode.path("DEV", "journal.jsonl"))
    assert [e["event"] for e in j if e["stage"] == "main"] == ["start", "end", "start", "end"]
    # the gate, the remaining orbits, criterion b on all in-scope orbits, the ladder, the cost
    assert GATE.main(["--rehearsal-dev", "--out", out]) == 0
    g = json.loads(mode.path("DEV", "gate_result.json").read_text())
    assert [c["criterion"] for c in g["criteria"]] == ["a", "b", "c", "d", "e"] and g["what_this_is"] == PL.REHEARSAL_WORDS
    assert g["limits_are_the_whole_numbers_of_the_lock"] is False and g["gate_neighbours"] == 48
    assert RUN.main(["pilot", "--workers", "2"] + base) == 0
    assert len(PL.records_by_id(nb_file)) == 5 * 6 * 4
    assert GATE.main(["--part", "b16", "--rehearsal-dev", "--out", out]) == 0
    assert LAD.main(["--rehearsal-dev", "--out", out]) == 0
    lad = json.loads(mode.top("ladder_result.json").read_text())["families"][0]
    assert lad["orbits_that_enter_the_rule"] == 4 and lad["ladder"] == LAD.ladder_rule([r["rho_50"] for r in lad["radii"]],
                                                                                         [r["code"] for r in lad["radii"]])["ladder"]
    assert COST.main(["--rehearsal-dev", "--out", out]) == 0
    cost = json.loads(mode.top("cost_result.json").read_text())
    assert cost["projection"]["cuts_triggered"] == [] and "say nothing about the cost of the test" in cost["stand_in"]
    # another plan in the same folder is refused
    with pytest.raises(SystemExit):
        RUN.main(["gate", "--workers", "1", "--rehearsal-dev", "--out", out])


def test_an_orbit_whose_verdict_is_not_that_of_its_group_is_left_out():
    """Design 3.1 and README section 7, reading 20: a selected orbit whose state misses the
    closure bound (no row of status "ok"), or whose verdict is not that of its group, is left out
    of the neighbour runs and reported. Made-up preparation rows; nothing is integrated."""
    import p4_run as RUN
    orbits = [{"id": "dev-a", "role": "in_scope", "group": "plain"}, {"id": "dev-b", "role": "in_scope", "group": "edge"},
              {"id": "dev-c", "role": "unstable", "group": "unstable"}, {"id": "dev-d", "role": "unstable", "group": "unstable"},
              {"id": "dev-e", "role": "hierarchical_in_scope", "group": "hierarchical_in_scope"},
              {"id": "dev-f", "role": "in_scope", "group": "plain"}]
    prep = {"dev-a": {"id": "dev-a", "status": "ok", "verdict": "stable"},
            "dev-b": {"id": "dev-b", "status": "ok", "verdict": "unstable"},       # not the verdict of its group
            "dev-c": {"id": "dev-c", "status": "ok", "verdict": "unstable"},
            "dev-d": {"id": "dev-d", "status": "ok", "verdict": "stable"},         # not the verdict of its group
            "dev-e": {"id": "dev-e", "status": "ok", "verdict": "undecided"}}      # not the verdict of its group
    usable, left_out = RUN.usable_orbits(orbits, prep)                             # dev-f: no usable preparation row
    assert [o["id"] for o in usable] == ["dev-a", "dev-c"]
    assert left_out == ["dev-b", "dev-d", "dev-e", "dev-f"]
    assert RUN.verdict_wanted(orbits[0]) == "stable" and RUN.verdict_wanted(orbits[2]) == "unstable"
    # the neighbour jobs are made for the usable orbits only: make_jobs reads prep[o["id"]] of each orbit it is given
    import inspect
    src = inspect.getsource(RUN.stage_neighbours)
    assert "usable, left_out = usable_orbits(orbits, prep)" in src and "make_jobs(mode, fam, usable, prep, plan, stage)" in src


def test_checksum_file_of_this_folder_holds():
    table = PL.own_sha_table()
    if not table:
        pytest.skip("SHA256.txt is not written yet")
    for name, sha in table.items():
        p = PL.ROOT / name if (PL.ROOT / name).exists() else PL.HERE / name
        assert hashlib.sha256(p.read_bytes()).hexdigest() == sha, name
