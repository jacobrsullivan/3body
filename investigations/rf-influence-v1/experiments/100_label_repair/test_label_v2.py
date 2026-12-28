"""Tests of label_v2 (experiment 100, DEVELOPMENT). tests/ of the campaign is frozen, so they live here.

Run from the campaign folder:
    .env/bin/python -m pytest experiments/100_label_repair/test_label_v2.py -q

Three groups:
  1. pure functions (no file, no integration);
  2. the frozen base label: label_v2.base_label against rfi.neighbourhood.classify on stored records;
  3. integration on stored orbits (reference states of prep.jsonl of finished runs; skipped when
     the stage files are absent): mu, the linear excursion, and the two requirements the label was
     built for (bounded elongated linear motion is "near"; neighbours that leave a linearly
     unstable orbit and settle into regular motion elsewhere are "not near").
No sealed subset is touched and RFI_UNSEAL_LOCKBOX is never set.
"""
import json
import math
import os
import pathlib
import sys

import numpy as np
import pytest

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.dont_write_bytecode = True
for _p in (ROOT / "src", HERE):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

import label_v2 as V2  # noqa: E402

OPEN = ROOT / "results" / "080_lockbox" / "liliao_large__nonhier135445"
PILOT1 = ROOT / "results" / "070_regular_pilot" / "liliao_large__roadmap_case1"
OUT = ROOT / "results" / "100_label_repair"


def test_seal_not_lifted():
    assert not os.environ.get("RFI_UNSEAL_LOCKBOX")


# ------------------------------------------------------------------------------------------------
# 1. pure functions
# ------------------------------------------------------------------------------------------------

def rec(status="completed", alive=True, megno=1.9, energy=1e-12, excursion=1e-3, horizon=2000, linear=None, rid="n0"):
    r = {"id": rid, "status": status, "rho": 1e-4, "rho_index": 2, "k": 0,
         "horizons": {str(horizon): ({"alive": True, "megno": megno, "energy_err": energy, "excursion": excursion}
                                     if alive else {"alive": False})}}
    if linear is not None:
        r["linear"] = {str(horizon): linear}
    return r


def test_span_linearly_stable_orbit_gets_the_whole_horizon():
    assert V2.span_periods(1.0, 2000) == 2000
    assert V2.span_periods(1.0 + 1.3e-8, 2000) == 2000          # numerical noise of a linearly stable orbit
    assert V2.span_periods(0.999999, 300) == 300


def test_span_weak_instability_that_the_horizon_does_not_show():
    mu = math.exp(math.log(3.0) / 2000 * 0.99)                   # mu ** 2000 just below 3
    assert V2.span_periods(mu, 2000) == 2000
    mu = math.exp(math.log(3.0) / 2000 * 1.01)                   # just above 3
    assert V2.span_periods(mu, 2000) == 1980


def test_span_linearly_unstable_orbit():
    assert V2.span_periods(1.01, 2000) == 110                    # floor(ln 3 / ln 1.01)
    assert V2.span_periods(1.01, 2000, g=27.0) == 331
    assert V2.span_periods(1.01, 50) == 50
    assert V2.span_periods(5.0, 2000) == 1                       # never below one period
    assert V2.span_periods(1e6, 2000) == 1


def test_span_is_monotone_in_mu_and_in_g():
    mus = 1.0 + np.logspace(-9, 1, 60)
    s = [V2.span_periods(m, 2000) for m in mus]
    assert all(a >= b for a, b in zip(s[:-1], s[1:]))
    assert V2.span_periods(1.02, 2000, g=2.0) <= V2.span_periods(1.02, 2000, g=3.0) <= V2.span_periods(1.02, 2000, g=9.0)


@pytest.mark.parametrize("bad", [dict(mu=float("nan"), horizon=10), dict(mu=-1.0, horizon=10),
                                 dict(mu=1.1, horizon=0), dict(mu=1.1, horizon=10, g=1.0)])
def test_span_rejects_bad_input(bad):
    with pytest.raises(ValueError):
        V2.span_periods(**bad)


def test_base_label_cases():
    assert V2.base_label(rec(), 2000) == "regular"
    assert V2.base_label(rec(megno=3.01), 2000) == "chaotic"
    assert V2.base_label(rec(megno=float("nan")), 2000) == "chaotic"
    assert V2.base_label(rec(energy=2e-9), 2000) == "unreliable"
    assert V2.base_label(rec(status="escape", alive=False), 2000) == "escape"
    assert V2.base_label(rec(status="close", alive=False), 2000) == "close"
    assert V2.base_label(rec(status="steplimit", alive=False), 2000) == "steplimit"
    assert V2.base_label(rec(status="error"), 2000) == "fail"
    assert V2.base_label(rec(), 1000) == "fail"                  # horizon not stored


def test_requirement_1_elongated_bounded_linear_motion_is_near():
    # A beat of two modes: the excursion over the horizon is 50 times that of the first period (the
    # frozen bound of 10 called this "departed"), but it is what the linearised flow gives.
    r = rec(excursion=5.0e-2, linear={"span": 2000, "excursion": 4.9e-2})
    r["excursion_first_period"] = 1.0e-3
    assert V2.label(r, 2000, {"mu": 1.0}) == "regular_near"


def test_requirement_2_saturated_neighbour_of_a_weakly_unstable_orbit_is_not_near():
    # mu = 1.007: the linearised flow grows a displacement by 3 in 157 periods; over those the linear
    # excursion is 2e-3; the neighbour ends at 9e-2 with MEGNO below 3 (regular motion elsewhere).
    mu = 1.007
    assert V2.span_periods(mu, 2000) == 157
    r = rec(megno=1.6, excursion=9.0e-2, linear={"span": 157, "excursion": 2.0e-3})
    assert V2.label(r, 2000, {"mu": mu}) == "regular_not_near"
    # the same excursion would be "near" only if the linearised flow itself reached a third of it
    r2 = rec(megno=1.6, excursion=9.0e-2, linear={"span": 157, "excursion": 3.1e-2})
    assert V2.label(r2, 2000, {"mu": mu}) == "regular_near"


def test_near_boundary_and_constant():
    r = rec(excursion=3.0e-3, linear={"span": 2000, "excursion": 1.0e-3})
    assert V2.near(r, 2000) is True                              # equality counts as near
    r = rec(excursion=3.0001e-3, linear={"span": 2000, "excursion": 1.0e-3})
    assert V2.near(r, 2000) is False
    assert V2.near(r, 2000, c=9.0) is True


def test_labels_other_than_regular_do_not_need_the_linear_excursion():
    assert V2.label(rec(megno=7.0), 2000) == "chaotic"
    assert V2.label(rec(status="escape", alive=False), 2000) == "escape"


def test_linear_excursion_from_the_context_table():
    r = rec(excursion=1.0e-3, rid="abc")
    ctx = {"mu": 1.0, "linear": {"abc": {"2000": {"span": 2000, "excursion": 1.0e-3}}}}
    assert V2.label(r, 2000, ctx) == "regular_near"


def test_missing_linear_excursion_is_an_error_not_a_default():
    with pytest.raises(KeyError):
        V2.label(rec(), 2000, {"mu": 1.0})


def test_stored_span_must_match_the_rule():
    r = rec(linear={"span": 2000, "excursion": 1.0})
    with pytest.raises(ValueError):
        V2.label(r, 2000, {"mu": 1.01})                          # the rule asks for 110 periods


def test_near_is_not_defined_for_a_neighbour_that_did_not_reach_the_horizon():
    with pytest.raises(ValueError):
        V2.near(rec(status="escape", alive=False), 2000, {"mu": 1.0})


def test_outcomes():
    rn, no = "regular_near", "regular_not_near"
    labs = {1e-5: [no] * 16, 3e-5: [rn] * 7 + [no] * 9, 1e-4: [rn] * 15 + ["chaotic"], 3e-4: [rn] * 8 + ["escape"] * 8,
            1e-3: [rn] * 7 + ["close"] * 9}
    assert V2.outcome_Y(labs) == 1                               # 15 / 16 >= 0.9
    assert V2.outcome_Z(labs) == {1e-5: 0, 3e-5: 0, 1e-4: 1, 3e-4: 1, 1e-3: 0}
    assert V2.outcome_Z(labs, connected=True) == {1e-5: 0, 3e-5: 0, 1e-4: 0, 3e-4: 0, 1e-3: 0}
    labs[1e-4] = [rn] * 14 + ["chaotic"] * 2
    assert V2.outcome_Y(labs) == 0                               # 14 / 16 < 0.9
    with pytest.raises(KeyError):
        V2.outcome_Y({1e-5: [rn]})


# ------------------------------------------------------------------------------------------------
# 2. the base label against the frozen classify
# ------------------------------------------------------------------------------------------------

def _stored(path, limit=None, want=None):
    out = []
    with open(path) as fh:
        for line in fh:
            r = json.loads(line)
            if want is None or want(r):
                out.append(r)
                if limit and len(out) >= limit:
                    break
    return out


@pytest.mark.skipif(not (PILOT1 / "neighbours.jsonl").exists(), reason="stage files of experiment 070 absent")
def test_base_label_equals_frozen_classify_on_stored_records():
    from rfi import neighbourhood as nb
    path = ROOT / "results" / "070_regular_pilot" / "liliao_large__roadmap_case2" / "neighbours.jsonl"
    rows = _stored(path, limit=4000)
    thr = {"megno": 3.0, "energy": 1e-9, "drift": math.inf, "amplification": None}
    seen = set()
    for r in rows:
        for h in (1000, 2000):
            a, b = V2.base_label(r, h), nb.classify(r, h, thr)
            assert a == b
            seen.add(a)
    assert {"regular", "chaotic", "escape", "close"} <= seen


# ------------------------------------------------------------------------------------------------
# 3. integration on stored orbits
# ------------------------------------------------------------------------------------------------

def _prep(run, oid):
    with open(run / "prep.jsonl") as fh:
        for line in fh:
            if oid in line[:400] or f'"id": "{oid}"' in line:
                r = json.loads(line)
                if r.get("id") == oid:
                    return r
    raise KeyError(oid)


needs_pilot = pytest.mark.skipif(not (PILOT1 / "prep.jsonl").exists(), reason="stage files of experiment 070 absent")
needs_open = pytest.mark.skipif(not (OPEN / "prep.jsonl").exists() or not (OUT / "orbit_labels.csv").exists(),
                                reason="stage files of experiment 080 or results of experiment 100 absent")


@needs_pilot
def test_linear_excursion_reproduces_a_regular_neighbour_of_a_linearly_stable_orbit():
    # development-tier orbit; neighbours at rho = 1e-4: the measured excursion over 2,000 periods
    # equals the linear one within a few per cent (the motion is the bounded linear motion)
    samp = json.loads((PILOT1 / "sample.json").read_text())["sample"]
    oid = next(s["id"] for s in samp if s["stratum"] == "st3")
    orb = _prep(PILOT1, oid)["orb"]
    ctx = V2.orbit_context(orb)
    assert ctx["normal_dim"] == 4 and abs(ctx["mu"] - 1.0) < 1e-6
    rows = _stored(PILOT1 / "neighbours.jsonl", limit=3, want=lambda r: r["orbit"] == oid and r["rho_index"] == 0)
    cfg = json.loads((PILOT1 / "config_used.json").read_text())
    seed = cfg.get("config", cfg)["o3"]["run"]["base_seed"]
    for r in rows:
        lin = V2.neighbour_linear(orb, r, seed, [1000, 2000], ctx["mu"])
        assert lin["2000"]["span"] == 2000 and lin["1000"]["span"] == 1000
        assert lin["1000"]["excursion"] <= lin["2000"]["excursion"]
        ratio = r["horizons"]["2000"]["excursion"] / lin["2000"]["excursion"]
        assert 0.8 < ratio < 1.25
        # the label computes the linear excursion itself when the context holds the orbit and the seed
        assert V2.label(r, 2000, {"orb": orb, "base_seed": seed, "mu": ctx["mu"]}) == "regular_near"


@needs_pilot
def test_linear_excursion_scales_with_the_displacement():
    from rfi import neighbourhood as nb
    samp = json.loads((PILOT1 / "sample.json").read_text())["sample"]
    oid = next(s["id"] for s in samp if s["stratum"] == "st4")
    orb = _prep(PILOT1, oid)["orb"]
    x, info = nb.sample_neighbour(orb, 1e-3, 2, 0, 12345, "uniform")
    xb = nb.base_point(orb, info["phase"])
    a = V2.linear_excursion(orb, xb + (x - xb), info["phase"], [1, 20])
    b = V2.linear_excursion(orb, xb + 0.5 * (x - xb), info["phase"], [1, 20])
    assert a[1] <= a[20] and b[1] <= b[20]
    assert 1.8 < a[20] / b[20] < 2.2


def _orbit_rows(csv_path, **want):
    import csv
    with open(csv_path) as fh:
        return [r for r in csv.DictReader(fh) if all(r[k] == v for k, v in want.items())]


@needs_open
def test_requirements_on_the_opened_family_sample():
    """One of the 20 orbits that failed only through the frozen bound, and one of the 27 linearly
    unstable orbits with regular neighbours: the linear excursion is recomputed here for the
    first neighbours at rho = 1e-4 and compared with the stored tables of experiment 100."""
    cfg = json.loads((OPEN / "config_used.json").read_text())["config"]
    seed = cfg["o3"]["run"]["base_seed"]
    rows20 = _orbit_rows(OUT / "orbit_labels.csv", set="open", in_the_20="1")
    rows27 = _orbit_rows(OUT / "orbit_labels.csv", set="open", in_the_27="1", stratum="un2")
    assert len(rows20) == 20 and all(r["Y_frozen"] == "0" and r["Y_c"] == "1" for r in rows20)
    for row, expect in ((rows20[0], "regular_near"), (rows27[0], "regular_not_near")):
        orb = _prep(OPEN, row["id"])["orb"]
        ctx = V2.orbit_context(orb)
        assert abs(ctx["mu"] / float(row["mu"]) - 1.0) < 1e-9
        assert V2.span_periods(ctx["mu"], 2000) == int(row["span_g3"])
        recs = _stored(OPEN / "neighbours.jsonl", limit=4,
                       want=lambda r: r["orbit"] == row["id"] and r["rho_index"] == 2 and "|iso|" in r["id"]
                       and V2.base_label(r, 2000) == "regular")
        assert recs
        labels = []
        for r in recs:
            r["linear"] = V2.neighbour_linear(orb, r, seed, [2000], ctx["mu"])
            labels.append(V2.label(r, 2000, ctx))
            if expect == "regular_near":
                # elongated motion: the frozen bound of 10 is exceeded by some of these neighbours,
                # the linear bound is not
                assert r["horizons"]["2000"]["excursion"] <= 1.5 * r["linear"]["2000"]["excursion"]
        assert labels.count(expect) >= len(labels) - 1, labels


@needs_open
def test_stored_tables_agree_with_the_module():
    chk = json.loads((OUT / "d04_check.json").read_text())
    assert chk["labels_that_differ_from_d03"] == 0
    assert chk["orbits_whose_Y_differs_from_d03"] == 0 and chk["orbits_whose_Z_differs_from_d03"] == 0
    assert chk["C_LINEAR"] == V2.C_LINEAR and chk["G_GROWTH"] == V2.G_GROWTH
