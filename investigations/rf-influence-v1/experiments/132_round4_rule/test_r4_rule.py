"""Checks of r4_rule.py, the library of the two registered forms of round 4.

Run from this folder, either way:

    ../../.env/bin/python -B test_r4_rule.py
    ../../.env/bin/python -B -m pytest -p no:cacheprovider -q test_r4_rule.py

Development orbits only (r4_dev.py); no neighbour is integrated. The checks that read
results/132_round4_rule/dev_per_orbit.csv and standin_per_orbit.csv need r4_dev_run.py and
r4_standins.py to have been run with the present library.

What is checked
    generator        numpy's 64-bit arithmetic against whole numbers of Python; the check values
                     of RULE_TEXT_ROUND4.md; nested clouds; another seed
    lines            classes; the list against the frozen function of round 3; a made-up case K = 3;
                     the rule "the entry found first stays" of the text against the library
    text             RULE_TEXT_ROUND4.md holds the stored worked numbers word for word and the
                     constants of the library
    phases           step R4-2 of the text in plain loops gives the fractions of the library to the last bit
    conditions       against the frozen gradients; the projector is symmetric, idempotent, of trace 4
    levels           the level rule with equal values; the search for the best shape point against
                     the plain maximum
    rho_S2           against the frozen function of round 3
    scout's numbers  one orbit per set computed now, against the stored numbers of the scout and
                     against the stored table of this library (equal to the last digit); the full
                     table of 855 orbits against the scout's tables
    bases            three bases against the projector on three orbits, computed now
    determinism      two calls give equal numbers
    undefined cases  made-up or altered inputs: non-finite input, Krein sign, action unit, K
                     missing, angles that are not those of the record, a relative equilibrium,
                     no limit found, no line left, cap not defined, the ill-conditioned flag
    missing entries  (added 27 December 2026, LOGBOOK.md entry 26, decision 2) each entry of
                     section 2.1 of the text taken out of the row in turn, and an empty
                     `orb.relative_rotation`: both forms abstain and nothing is integrated; a
                     stored rotation of exactly 0 is read as the number 0; a rotation of 0 in
                     place of a stored rotation that is not 0 gives no radius
    not numbers      (added 27 December 2026, amendment 1 of the rule text, LOGBOOK.md entry 27,
                     decision 7; library version 1.1) an entry of section 2.1 given as a text, a
                     truth value, null or a list: both forms abstain under case 1 (a Krein sign:
                     case 2) and nothing is integrated; a K or an m that is not a whole number,
                     and an m that is not a pair: both forms abstain under case 3, no error is
                     raised, rho_S2 and kappa_exact are returned; the six altered rows of the
                     comparison with the second code (experiment 136); whole numbers given as
                     floating-point numbers are read; K and m have no default; `twist.tau` as two
                     rows or as four numbers; a cloud with a ray without a direction (cases 9
                     and 22) and a second cloud without E_perp; cases 23 and 24 through the whole
                     prediction
    stand-ins        the stored table of the light-mass stand-ins: every orbit ran, two calls equal
"""
from __future__ import annotations

import json
import math
import sys

import numpy as np
import pandas as pd

import r4_dev as D
import r4_rule as R
import r4_bases as B

sys.path.insert(0, str(D.ROOT / "experiments" / "110_round3_test"))
sys.path.insert(0, str(D.ROOT / "experiments" / "111_lagrange_rehearsal"))

SCOUT = D.ROOT / "results" / "130_round4_design" / "rule"
_CACHE = {}


def records():
    if "recs" not in _CACHE:
        _CACHE["recs"] = D.all_records()
    return _CACHE["recs"]


def one_per_set():
    """The middle orbit of each of the thirteen sets."""
    out = []
    for s in D.R3_SETS + D.DEV_SETS:
        rr = [r for r in records() if r["set"] == s]
        out.append(rr[len(rr) // 2])
    return out


def predicted(rec, **kw):
    key = (rec["key"], tuple(sorted(kw.items())))
    if key not in _CACHE:
        _CACHE[key] = R.predict(rec["orb"], rec["twist"], rec["K"], rec["m"], **kw)
    return _CACHE[key]


def python_uniform(seed, g, k, a):
    mask = (1 << 64) - 1
    c = ((seed << 40) + (g << 24) + (k << 4) + a + 1) & mask
    z = (c * 0x9E3779B97F4A7C15) & mask
    z = ((z ^ (z >> 30)) * 0xBF58476D1CE4E5B9) & mask
    z = ((z ^ (z >> 27)) * 0x94D049BB133111EB) & mask
    z ^= z >> 31
    return ((z >> 11) + 0.5) / 9007199254740992.0


# ------------------------------------------------------------------------------------------------
def test_generator_equals_whole_number_arithmetic():
    phases = np.array([0, 1, 777, 2047])
    for seed in (1, 2, 5):
        u = R.uniforms(phases, 1024, seed)
        for gi, g in enumerate(phases):
            for k in (0, 1, 100, 255, 1023):
                for a in range(12):
                    assert u[gi, k, a] == python_uniform(seed, int(g), k, a)


def test_generator_check_values_of_the_text():
    u = R.uniforms(np.array([0]), 1, 1)[0, 0]
    n = R.normals(np.array([0]), 1, 1)[0, 0]
    assert u[0] == 0.09849682405779553 and u[1] == 0.04539659207210006
    assert abs(n[0] - 2.06602091) < 5e-9 and abs(n[1] - 0.6058214) < 5e-8
    u2 = R.uniforms(np.array([0]), 1, 2)[0, 0]
    assert u2[0] == python_uniform(2, 0, 0, 0) and u2[0] != u[0]


def test_generator_nested_and_standard():
    assert np.array_equal(R.normals(np.arange(4), 64, 1), R.normals(np.arange(4), 1024, 1)[:, :64])
    n = R.normals(np.arange(64), 1024, 1)
    assert abs(n.mean()) < 0.005 and abs(n.var() - 1.0) < 0.005
    assert not np.array_equal(R.normals(np.arange(2), 8, 1), R.normals(np.arange(2), 8, 2))


def test_line_classes():
    signs = ((1, 1), (1, -1), (-1, 1), (-1, -1))
    for k1 in range(-4, 5):
        for k2 in range(-4, 5):
            for s in signs:
                assert R.line_class(k1, k2, s) == R.line_class(-k1, -k2, s)
                assert R.line_class(k1, k2, s) == R.line_class(-k1, k2, (-s[0], s[1]))
    assert R.line_class(1, -1, (1, 1)) == "definite" and R.line_class(1, -1, (1, -1)) == "indefinite"
    assert R.line_class(0, 3, (1, -1)) == "single" and R.line_class(1, 2, (-1, -1)) == "indefinite"
    assert len(R.resonance_vectors()) == 20 and R.resonance_vectors()[:5] == [(0, 1), (0, 2), (0, 3), (0, 4), (1, -3)]


def test_lines_against_the_frozen_function_and_a_made_up_case():
    import r3_candidates as C
    for rec in one_per_set():
        om = rec["twist"]["omega"]
        assert R.primitive_lines(om, rec["K"], rec["m"]) == C.primitive_lines(om, rec["K"], rec["m"])
        assert R.sits_on_a_line(om, rec["K"], rec["m"]) == C.sits_on_a_line(om, rec["K"], rec["m"]) is False
    # the made-up case of the text (section 7.3): K = 3, m = (2, 1), omega = (0.12, 0.37)
    lines = R.primitive_lines((0.12, 0.37), 3, (2, 1))
    by = {(k1, k2, n): (d, o) for k1, k2, n, d, o in lines}
    assert len(lines) == 33 and lines[0][:3] == (0, 1, -1) and lines[2][:3] == (0, 2, 1) and lines[-1][:3] == (4, 0, 1)
    assert abs(by[(0, 1, -1)][0] + 1.37) < 1e-15 and abs(by[(0, 1, 2)][0] - 1.63) < 1e-15
    assert abs(by[(1, 0, -2)][0] + 2.12) < 1e-15 and abs(by[(1, 0, 1)][0] - 0.88) < 1e-15
    assert all(((n + 2 * k1 + k2) % 3) == 0 for k1, k2, n in by)
    assert sum(R.line_class(l[0], l[1], (1, 1)) == "definite" for l in lines) == 11
    # one circuit: k and 2k give one line of the lower order
    one = R.primitive_lines((0.12, 0.37), 1, (0, 0))
    assert len(one) == 33 and sum(1 for l in one if (l[0], l[1]) == (0, 2)) == 1 and (0, 1, 0, -0.37, 1) in one and (0, 1, 1, 1 - 0.37, 1) in one
    # on a line: 2 omega_1 = 1 is a line of a one-circuit record; with K = 3, m = (2, 1) the whole number 1 is not admitted for k = (2, 0)
    assert R.sits_on_a_line((0.5, 0.37), 1, (0, 0)) and not R.sits_on_a_line((0.5, 0.37), 3, (2, 1))
    assert not R.sits_on_a_line((0.12, 0.37), 3, (2, 1)) and R.sits_on_a_line((0.25, 0.37), 3, (2, 1))


def test_lines_entry_found_first_has_the_lowest_order():
    """Step R4-7 of the text says that a line already in the list is left alone. The library
    would replace an entry by one of lower order; this check shows on random inputs that the
    two rules give the same list, in the same order."""
    rng = np.random.default_rng(11)
    for _ in range(3000):
        om = (float(rng.uniform(0.003, 0.497)), float(rng.uniform(0.003, 0.497)))
        K = int(rng.integers(1, 7))
        m = (int(rng.integers(-3, 4)), int(rng.integers(-3, 4)))
        first = {}
        for k in R.resonance_vectors():
            y = k[0] * om[0] + k[1] * om[1]
            r = (-(k[0] * m[0] + k[1] * m[1])) % K
            lo = r + K * math.floor((y - r) / K)
            for n in (lo, lo + K):
                if n - y == 0.0:
                    continue
                c = math.gcd(math.gcd(abs(k[0]), abs(k[1])), abs(n))
                first.setdefault((k[0] // c, k[1] // c, n // c), (k[0], k[1], n, n - y, abs(k[0]) + abs(k[1])))
        assert list(first.values()) == R.primitive_lines(om, K, m)


def test_text_holds_the_worked_numbers_and_the_constants():
    text = (D.ROOT / "experiments" / "132_round4_rule" / "RULE_TEXT_ROUND4.md").read_text()
    worked = (D.OUT / "worked_examples.md").read_text()
    assert worked.strip() in text, "sections 7.1 and 7.2 of the text are not the stored worked numbers"
    assert "@@" not in text
    for token in ("9E3779B97F4A7C15", "BF58476D1CE4E5B9", "94D049BB133111EB", "0.09849682405779553", "0.04539659207210006",
                  "32,768", "2,048", "1,024", "1.41", "1e-12", "1e-9", "1e-6", "1e-4", "0.45", "0.55"):
        assert token in text, token
    assert "%X" % R._GOLDEN == "9E3779B97F4A7C15" and "%X" % R._M1 == "BF58476D1CE4E5B9" and "%X" % R._M2 == "94D049BB133111EB"
    assert (R.G, R.N_FINE, R.N_DIR, R.SEED, R.SEED_SECOND, R.C_E, R.ORDER_CAP) == (2048, 32768, 1024, 1, 2, 1.41, 4)
    assert R.F_R == {1: 0.25, 2: 0.25, 3: 0.5, 4: 1.0} and set(R.F_V.values()) == {0.25}
    assert (R.SHARE, R.SHARE_LOW, R.SHARE_HIGH, R.ILL_FACTOR, R.N_ANGLE, R.TANGENT_FLOOR, R.TURN_MAX, R.EIG_TOL, R.RANK_TOL) == (0.5, 0.45, 0.55, 1.5, 180, 1e-6, 8, 1e-4, 1e-9)
    assert "## 11. Amendment 1 (27 December 2026)" in text and R.VERSION in text and R.VERSION == "r4_rule 1.1 (27 December 2026)"
    ex = json.loads((D.OUT / "worked_examples.json").read_text())
    assert ex["library"] == R.VERSION and len(ex["examples"]) == 2
    mine = pd.read_csv(D.OUT / "dev_per_orbit.csv").set_index("key")
    for e in ex["examples"]:
        assert e["R4-10"]["P_R"] == mine.loc[e["name"], "P_R"] and e["R4-10"]["P_V"] == mine.loc[e["name"], "P_V"]


def test_phase_arithmetic_of_the_text_gives_the_bits_of_the_library():
    """Step R4-2 written out in plain loops, from the same states at the fine steps."""
    from rfi import dynamics as dyn
    for rec in (one_per_set()[0], one_per_set()[11]):
        orb = rec["orb"]
        x0, m, T, N = np.asarray(orb["state0"], dtype=float), np.asarray(orb["masses"], dtype=float), float(orb["period"]), R.N_FINE
        fine = dyn.propagate(x0, m, T, 2, grid=T * np.arange(N + 1) / N)
        gi = R.stretch_weight(fine[:, :6].reshape(-1, 3, 2))
        sig = np.zeros(N + 1)
        for i in range(1, N + 1):
            sig[i] = sig[i - 1] + (1.0 / gi[i] + 1.0 / gi[i - 1]) / 2.0
        si = sig / N
        f = np.empty(R.G)
        for g in range(R.G):
            S = (g * si[N]) / R.G
            j = int(np.searchsorted(si, S, side="right")) - 1
            f[g] = ((j + 1) / N - j / N) / (si[j + 1] - si[j]) * (S - si[j]) + j / N
        lib, s_total = R.phase_fractions(x0, m, T)
        assert np.array_equal(f, lib) and s_total == si[N]


def test_conditions_and_projector():
    from rfi import neighbourhood as nb
    for rec in one_per_set()[::4]:
        pd_ = R.phase_data(rec["orb"], rec["twist"]["omega"])
        sg = R.metric_sqrt(pd_["masses"], pd_["ell"], pd_["u"])
        for g in (0, 511, 1300):
            x = pd_["X"][g]
            a = np.vstack([nb.conserved_gradients(x, pd_["masses"], 2) / sg[None, :], nb.symmetry_directions(x, pd_["masses"], 2) * sg[None, :]])
            a = a / np.linalg.norm(a, axis=1)[:, None]
            mine = R.condition_rows(pd_["X"][g:g + 1], pd_["masses"], pd_["ell"], pd_["u"])[0]
            assert np.abs(a - mine).max() < 1e-13
        Q, ratio = R.complement(pd_)
        Pi = np.eye(12)[None] - Q @ Q.transpose(0, 2, 1)
        assert ratio > 1e-3
        assert np.abs(Pi - Pi.transpose(0, 2, 1)).max() < 1e-14 and np.abs(Pi @ Pi - Pi).max() < 1e-13
        assert np.abs(np.trace(Pi, axis1=1, axis2=2) - 4.0).max() < 1e-12
        A = R.condition_rows(pd_["X"], pd_["masses"], pd_["ell"], pd_["u"])
        assert np.abs(A @ Pi).max() < 1e-13
        assert abs(pd_["w"].sum() - 1.0) < 1e-12 and pd_["f"][0] == 0.0 and np.all(np.diff(pd_["f"]) > 0) and pd_["f"][-1] < 1.0


def test_level_rule():
    v = np.array([3.0, 1.0, 2.0, 2.0, 0.5])
    w = np.array([0.2, 0.2, 0.2, 0.2, 0.2])
    assert R.weighted_levels(v, w, (0.5,)) == [2.0]
    assert R.weighted_levels(v, w, (0.2, 0.4, 0.6, 0.8, 1.0)) == [3.0, 2.0, 2.0, 1.0, 0.5]
    assert R.weighted_levels(v, w, (0.21,)) == [2.0] and R.weighted_levels(v, w, (0.61,)) == [1.0]
    assert R.radius_of_level(4.0) == 0.5 and R.radius_of_level(0.0) == math.inf and R.radius_of_level(-1.0) == math.inf


def test_excursion_search_equals_plain_maximum():
    rec = one_per_set()[4]
    pd_ = R.phase_data(rec["orb"], rec["twist"]["omega"])
    hull, _n_turn, _n = R.shape_hull(pd_)
    Q, _ = R.complement(pd_)
    s, _wt = R.rays(pd_, Q, 64, 1)
    a, b = R.excursions(s, hull), R.excursions(s, hull, brute=True)
    assert len(hull) >= 8 and np.abs(a / b - 1.0).max() < 1e-13


def test_rho_S2_against_the_frozen_function():
    import r3_candidates as C
    for rec in one_per_set():
        tw = rec["twist"]
        o = predicted(rec, n_dir=256, second_seed=None)
        frozen = C.rho_S2(tw["omega"], tw["sigma"], np.asarray(tw["tau"], dtype=float), tw["action_unit"], o["kappa_exact"])
        assert abs(o["rho_S2"] / frozen - 1.0) < 1e-12


def test_one_orbit_per_set_against_the_scout_and_the_stored_table():
    tr = pd.read_csv(SCOUT / "tolerance_per_orbit.csv").set_index("key")
    tp = pd.read_csv(SCOUT / "tolerance_pu_per_orbit.csv").set_index("key")
    mine = pd.read_csv(D.OUT / "dev_per_orbit.csv").set_index("key")
    worst = 0.0
    for rec in one_per_set():
        k = rec["key"]
        o256 = predicted(rec, n_dir=256, second_seed=None)
        for a, b in ((o256["P_R"], tr.loc[k, "P_proj"]), (o256["rho_geo"], tr.loc[k, "rho_geo_proj"]), (o256["E_perp"], tr.loc[k, "E_perp_proj"]),
                     (o256["P_V"], tp.loc[k, "P_proj"]), (o256["rho_res"], tp.loc[k, "rho_res_proj"])):
            worst = max(worst, abs(a / b - 1.0))
        assert o256["cap_binds_R"] == tr.loc[k, "cap_binds_proj"] and o256["cap_binds_V"] == tp.loc[k, "cap_binds_proj"]
        o = predicted(rec)
        for q in ("P_R", "P_V", "rho_geo", "rho_res", "E_perp", "rho_S2", "P_R_cloud2", "P_V_cloud2", "kappa_1", "kappa_2"):
            assert o[q] == mine.loc[k, q], (k, q)
        for q in ("cap_binds_R", "cap_binds_V", "definite_carrier_R", "ill_conditioned_R", "ill_conditioned_V"):
            assert int(o[q]) == int(mine.loc[k, q]), (k, q)
        assert o["status"] == "radius" and o["abstain_reason"] == ""
    assert worst < 1e-9, worst
    _CACHE["worst_sample"] = worst


def test_full_table_against_the_scout():
    import r4_dev_run as RUN
    t = pd.read_csv(D.OUT / "dev_per_orbit.csv")
    assert len(t) == 855 and (t["run_status"] == "ok").all() and (t["status"] == "radius").all()
    cmp_ = RUN.compare(t)
    worst = max(v["largest_relative_difference"] for k, v in cmp_.items() if isinstance(v, dict) and not k.startswith("rho_S2"))
    assert worst < 1e-9, worst
    assert cmp_["form R, 256 directions per phase: P"]["orbits_compared"] == 855
    assert cmp_["form V, 256: P"]["orbits_compared"] == 855
    assert all(v == 0 for k, v in cmp_.items() if not isinstance(v, dict))
    stored = json.loads((D.OUT / "dev_reproduction.json").read_text())
    assert abs(stored["largest_relative_difference_to_a_number_of_the_scout"] - worst) < 1e-18
    assert np.isfinite(t[["P_R", "P_V", "P_R_cloud2", "P_V_cloud2"]].to_numpy()).all()
    sm = t[t["in_basis_sample"] == 1]
    assert len(sm) == 130
    for name in B.BASES:
        for q in ("P_R", "P_V", "rho_geo", "rho_res", "E_perp"):
            assert sm["rel_%s_%s" % (q, name)].max() < 1e-9
        assert (sm["flags_equal_" + name] == 1).all()
    _CACHE["worst_full"] = worst


def test_three_bases_computed_now():
    worst = 0.0
    for rec in one_per_set()[1::5]:
        o = predicted(rec)
        for name in B.BASES:
            ob = B.predict_in_basis(rec["orb"], rec["twist"], rec["K"], rec["m"], name)
            for q in ("P_R", "P_V", "rho_geo", "rho_res", "E_perp"):
                worst = max(worst, abs(ob[q] / o[q] - 1.0))
            assert ob["carrier_R"] == o["carrier_R"] and ob["cap_binds_R"] == o["cap_binds_R"] and ob["cap_binds_V"] == o["cap_binds_V"]
    assert worst < 1e-9, worst
    _CACHE["worst_bases"] = worst


def test_determinism():
    rec = one_per_set()[3]
    a = R.predict(rec["orb"], rec["twist"], rec["K"], rec["m"])
    b = R.predict(rec["orb"], rec["twist"], rec["K"], rec["m"])
    for k in R.KEYS:
        if k.startswith("cpu"):
            continue
        assert a[k] == b[k] or (isinstance(a[k], float) and math.isnan(a[k]) and math.isnan(b[k])), k
    assert set(a) == set(R.KEYS)


def test_undefined_inputs():
    rec = one_per_set()[3]
    orb, tw = rec["orb"], dict(rec["twist"])
    for bad, word in ((dict(tw, omega=[math.nan, tw["omega"][1]]), "non-finite"), (dict(tw, sigma=[0, 1]), "Krein"),
                      (dict(tw, action_unit=0.0), "action unit"), (dict(tw, tau=[[1.0, math.inf], [0.0, 1.0]]), "non-finite")):
        o = R.predict(orb, bad, rec["K"], rec["m"])
        assert o["status"] == "abstain" and word in o["abstain_reason"] and math.isnan(o["P_R"]) and math.isnan(o["P_V"])
    o = R.predict(dict(orb, ell=0.0), tw, rec["K"], rec["m"])
    assert o["status"] == "abstain" and "not positive" in o["abstain_reason"]
    # K and m without an agreed value: both forms abstain; E_perp is not needed; rho_S2 has a value
    o = R.predict(orb, tw, None, None, second_seed=None)
    assert o["status"] == "abstain" and o["abstain_reason"].startswith("K and m") and math.isnan(o["P_R"]) and math.isfinite(o["rho_S2"])
    # angles that are not eigenvalue angles of the record
    o = R.predict(orb, dict(tw, omega=[tw["omega"][0] + 0.01, tw["omega"][1]]), rec["K"], rec["m"], second_seed=None)
    assert o["status"] == "abstain" and "eigenvalue angles" in o["abstain_reason"] and o["eig_miss"] > R.EIG_TOL


MISSING = "an input of the prediction is missing or not a number"


def _abstained_before_any_integration(o, reason):
    assert o["status"] == "abstain" and o["abstain_reason"] == reason, (o["status"], o["abstain_reason"])
    for k in ("P_R", "P_V", "P_R_cloud2", "P_V_cloud2", "rho_geo", "rho_res", "E_perp", "cap", "rho_S2"):
        assert math.isnan(o[k]), k
    assert o["cpu_phase_data"] is None and o["eig_miss"] is None and o["kappa_exact"] is None and o["s_total"] is None


def test_missing_or_empty_entry_abstains():
    """Case 1 of section 4.2 of the text: an entry of section 2.1 that is missing makes both forms
    abstain. Until 27 December 2026 the library read a missing or empty `orb.relative_rotation`
    as 0 (LOGBOOK.md entry 26, decision 2); it now reads the entry without a default."""
    rec = one_per_set()[1]                                    # set D: the stored rotation is not 0
    orb, tw, K, m = rec["orb"], rec["twist"], rec["K"], rec["m"]
    assert float(orb["relative_rotation"]) != 0.0 and R.check_inputs(orb, tw, K, m) == ""
    # every entry of section 2.1 of the text, taken out of the row in turn
    for k in ("masses", "state0", "period", "relative_rotation", "ell", "u"):
        less = {a: b for a, b in orb.items() if a != k}
        assert R.check_inputs(less, tw, K, m) == MISSING, k
        _abstained_before_any_integration(R.predict(less, tw, K, m), MISSING)
    for k in ("omega", "sigma", "tau", "action_unit"):
        less = {a: b for a, b in tw.items() if a != k}
        assert R.check_inputs(orb, less, K, m) == MISSING, k
        _abstained_before_any_integration(R.predict(orb, less, K, m), MISSING)
    # an empty entry in place of the rotation
    for empty in (None, "", [], {}):
        assert R.check_inputs(dict(orb, relative_rotation=empty), tw, K, m) == MISSING, repr(empty)
        _abstained_before_any_integration(R.predict(dict(orb, relative_rotation=empty), tw, K, m), MISSING)
    # a rotation that is not a finite number
    for bad in (math.nan, math.inf, -math.inf):
        _abstained_before_any_integration(R.predict(dict(orb, relative_rotation=bad), tw, K, m), "a non-finite input")
    # the missing entry is the reason given even when K and m have no agreed value (case 1 before case 3)
    no_rotation = {a: b for a, b in orb.items() if a != "relative_rotation"}
    _abstained_before_any_integration(R.predict(no_rotation, tw, None, None), MISSING)
    # the function that integrates the period does not supply a rotation either
    try:
        R.phase_data(no_rotation, tw["omega"])
        raised = False
    except KeyError:
        raised = True
    assert raised
    # the two places of the library read the entry without a default, and no input is read with one
    # (since version 1.1 the place in check_inputs reads the entry as it is and tests that it is a number)
    src = open(R.__file__).read()
    assert src.count('float(orb["relative_rotation"])') == 1 and src.count('orb["relative_rotation"]') == 2 and src.count("relative_rotation") == 4
    assert "orb.get(" not in src and "twist.get(" not in src and "or 0.0" not in src


def test_stored_zero_rotation_is_a_number_and_not_a_missing_entry():
    """A row that stores the rotation 0 (sets A and L and their development sets, the stand-ins)
    is read as before: 0 is a finite number."""
    rec = one_per_set()[0]                                    # set A: the stored rotation is exactly 0
    orb, tw, K, m = rec["orb"], rec["twist"], rec["K"], rec["m"]
    assert orb["relative_rotation"] == 0.0 and isinstance(orb["relative_rotation"], float)
    assert R.check_inputs(orb, tw, K, m) == "" and R.check_inputs(dict(orb, relative_rotation=0), tw, K, m) == ""
    a = predicted(rec, n_dir=64, second_seed=None)
    b = R.predict(dict(orb, relative_rotation=0), tw, K, m, n_dir=64, second_seed=None)
    assert a["status"] == b["status"] == "radius" and math.isfinite(a["P_R"]) and math.isfinite(a["P_V"])
    for k in R.KEYS:
        if not k.startswith("cpu"):
            assert a[k] == b[k] or (isinstance(a[k], float) and math.isnan(a[k]) and math.isnan(b[k])), k
    assert predicted(rec)["status"] == "radius"


def test_zero_in_place_of_a_stored_rotation_gives_no_radius():
    """What the earlier reading (a missing rotation is 0) would have returned for a development
    orbit whose rotation is not 0: one orbit per set with such a rotation, with 0 in its place.
    No radius comes out: either the stored angles are not eigenvalue angles of the record (case 4
    of section 4.2 of the text: both forms abstain) or a chosen eigenvector cannot be scaled
    (case 6: the computation fails)."""
    seen = {"case 4": 0, "case 6": 0}
    for rec in one_per_set():
        orb = rec["orb"]
        if float(orb["relative_rotation"]) == 0.0:
            continue
        try:
            o = R.predict(dict(orb, relative_rotation=0.0), rec["twist"], rec["K"], rec["m"], n_dir=16, second_seed=None)
        except ArithmeticError as exc:
            assert "cannot be scaled" in str(exc)
            seen["case 6"] += 1
            continue
        assert o["status"] == "abstain" and "eigenvalue angles" in o["abstain_reason"] and o["eig_miss"] > R.EIG_TOL
        assert math.isnan(o["P_R"]) and math.isnan(o["P_V"])
        seen["case 4"] += 1
    assert sum(seen.values()) == 8 and seen["case 4"] >= 1 and seen["case 6"] >= 1, seen
    _CACHE["zero_rotation_outcomes"] = dict(seen)


def test_relative_equilibrium_abstains():
    import lagrange_family as lf
    masses = lf.masses_from(0.3, 0.5)
    q0, v0 = lf.state_at(masses, 0.0, 0.0)                    # the circular solution: a relative equilibrium
    m = np.asarray(masses)
    ell = float(np.sqrt((m[:, None] * q0 ** 2).sum() / m.sum()))
    u = float(np.sqrt((m[:, None] * v0 ** 2).sum() / m.sum()))
    orb = {"masses": list(masses), "state0": np.concatenate([q0.ravel(), v0.ravel()]).tolist(), "period": 2.0 * math.pi,
           "relative_rotation": 0.0, "ell": ell, "u": u}
    om = lf.routh_angles(0.3)
    tw = {"omega": list(om), "sigma": [1, -1], "tau": [[1.0, 0.0], [0.0, 1.0]], "action_unit": 1.0}
    o = R.predict(orb, tw, 1, (0, 0), second_seed=None)
    assert o["status"] == "abstain" and math.isnan(o["P_R"]) and math.isnan(o["P_V"])
    assert "rank below 8" in o["abstain_reason"] and o["rank_ratio_min"] < R.RANK_TOL
    # case 8 is decided before kappa_exact and rho_S2 are formed: neither is returned (section 4.2 of the text, [A1.21])
    assert math.isnan(o["rho_S2"]) and o["kappa_exact"] is None


# ------------------------------------------------------------------------------------------------
# amendment 1 of the rule text (27 December 2026): inputs that are not numbers; no default for K and m
# ------------------------------------------------------------------------------------------------
WHOLE = "K or m is not a whole number"
KREIN = "a Krein sign that is not +1 or -1"


def _dev(key):
    return next(r for r in records() if r["key"] == key)


def _same_but_cpu(a, b):
    for k in R.KEYS:
        if not k.startswith("cpu"):
            assert a[k] == b[k] or (isinstance(a[k], float) and math.isnan(a[k]) and math.isnan(b[k])), k


def _not_numbers(v):
    """Values that are not numbers, to put in the place of the number v."""
    return (repr(v), "x", "", True, False, None, [v], {"a": v}, complex(v, 0.0), np.bool_(True))


def test_entries_that_are_not_numbers_abstain_under_case_1_or_2():
    """Cases 1 and 2 of section 4.2 of the text say "not a finite number" and "not +1 or -1".
    Version 1.0 of the library read a text that reads as a number, and a truth value, as a number
    (rows 10, 11 and 15 of results/136_round4_second_code/compare/altered_inputs_round2.csv).
    Version 1.1 reads no text and no truth value as a number."""
    rec = _dev("devH#008")                                    # orbit B of the text, the base row of the comparison
    orb, tw, K, m = rec["orb"], rec["twist"], rec["K"], rec["m"]
    assert R.check_inputs(orb, tw, K, m) == ""
    n = 0
    # case 1: every single number of the table of section 2.1 but the Krein signs, replaced in turn
    for k in ("period", "relative_rotation", "ell", "u"):
        for b in _not_numbers(orb[k]):
            assert R.check_inputs(dict(orb, **{k: b}), tw, K, m) == R.MISSING, (k, b)
            n += 1
    for b in _not_numbers(tw["action_unit"]):
        assert R.check_inputs(orb, dict(tw, action_unit=b), K, m) == R.MISSING, b
        n += 1
    for k in ("masses", "state0"):
        for i in range(len(orb[k])):
            for b in _not_numbers(orb[k][i]):
                lst = list(orb[k])
                lst[i] = b
                assert R.check_inputs(dict(orb, **{k: lst}), tw, K, m) == R.MISSING, (k, i, b)
                n += 1
    for i in range(2):
        for b in _not_numbers(tw["omega"][i]):
            lst = list(tw["omega"])
            lst[i] = b
            assert R.check_inputs(orb, dict(tw, omega=lst), K, m) == R.MISSING, (i, b)
            n += 1
        for j in range(2):
            for b in _not_numbers(tw["tau"][i][j]):
                tau = [list(tw["tau"][0]), list(tw["tau"][1])]
                tau[i][j] = b
                assert R.check_inputs(orb, dict(tw, tau=tau), K, m) == R.MISSING, (i, j, b)
                n += 1
    assert n == (4 + 1 + 3 + 12 + 2 + 4) * 10
    # an entry that is not a list where the table gives several numbers; a text is not taken apart
    for b in ("abc", "123", 1.0, True, None, {"a": 1.0}):
        for k in ("masses", "state0"):
            assert R.check_inputs(dict(orb, **{k: b}), tw, K, m) == R.MISSING, (k, b)
        for k in ("omega", "tau", "sigma"):
            assert R.check_inputs(orb, dict(tw, **{k: b}), K, m) == R.MISSING, (k, b)
    assert R.check_inputs(None, tw, K, m) == R.MISSING and R.check_inputs(orb, "twist", K, m) == R.MISSING and R.check_inputs([1.0], tw, K, m) == R.MISSING
    # a list of another length
    for bad_orb, bad_tw in ((dict(orb, masses=list(orb["masses"])[:2]), tw), (dict(orb, masses=list(orb["masses"]) + [1.0]), tw),
                            (dict(orb, state0=list(orb["state0"])[:11]), tw), (orb, dict(tw, omega=list(tw["omega"]) + [0.1])),
                            (orb, dict(tw, sigma=[1])), (orb, dict(tw, sigma=[1, -1, 1])), (orb, dict(tw, sigma=[]))):
        assert R.check_inputs(bad_orb, bad_tw, K, m) == R.WRONG_LENGTH
    # case 2: a Krein sign that is anything other than the number +1 or -1
    for b in ("1", "-1", "+1", "x", True, False, None, 0, 2, -2, 1.5, 1.0000001, math.nan, math.inf, -math.inf, [1], np.bool_(True)):
        assert R.check_inputs(orb, dict(tw, sigma=[b, tw["sigma"][1]]), K, m) == KREIN, b
        assert R.check_inputs(orb, dict(tw, sigma=[tw["sigma"][0], b]), K, m) == KREIN, b
    assert R.check_inputs(orb, dict(tw, action_unit=-1.0), K, m) == "a non-positive action unit"
    # whole numbers given as floating-point numbers, and numbers of numpy, are numbers
    assert R.check_inputs(orb, dict(tw, sigma=[float(s) for s in tw["sigma"]]), K, m) == ""
    assert R.check_inputs(dict(orb, masses=np.asarray(orb["masses"]), state0=tuple(orb["state0"]), period=np.float64(orb["period"])),
                          dict(tw, sigma=np.asarray(tw["sigma"]), tau=np.asarray(tw["tau"]), omega=tuple(tw["omega"])), np.int64(K), np.asarray(m)) == ""
    assert R.is_number(1) and R.is_number(1.5) and R.is_number(np.float64(1.5)) and R.is_number(np.int64(3)) and R.is_number(math.nan)
    assert not any(R.is_number(b) for b in (True, False, "1", "1.0", None, [1.0], np.bool_(False), 1j))
    # the order of the cases: case 1 before case 2 before case 3
    assert R.check_inputs(dict(orb, u="x"), dict(tw, sigma=["1", "-1"]), "one", m) == R.MISSING
    assert R.check_inputs(orb, dict(tw, sigma=["1", "-1"]), "one", m) == KREIN
    assert R.check_inputs(orb, dict(tw, action_unit=0.0), "one", m) == "a non-positive action unit"
    assert R.check_inputs(orb, tw, "one", m) == WHOLE
    # through the whole prediction, the three rows of the comparison: both forms abstain, nothing is integrated
    masses = list(orb["masses"])
    masses[1] = repr(masses[1])
    assert float(masses[1]) == orb["masses"][1]
    _abstained_before_any_integration(R.predict(dict(orb, masses=masses), tw, K, m), R.MISSING)                             # row 10
    _abstained_before_any_integration(R.predict(dict(orb, u=True), tw, K, m), R.MISSING)                                    # row 11
    _abstained_before_any_integration(R.predict(orb, dict(tw, sigma=[str(s) for s in tw["sigma"]]), K, m), KREIN)           # row 15
    _abstained_before_any_integration(R.predict(dict(orb, relative_rotation=False), tw, K, m), R.MISSING)
    _abstained_before_any_integration(R.predict(dict(orb, relative_rotation=repr(orb["relative_rotation"])), tw, K, m), R.MISSING)
    _abstained_before_any_integration(R.predict(orb, dict(tw, sigma=[True, tw["sigma"][1]]), K, m), KREIN)


def test_K_or_m_that_is_not_a_whole_number_abstains_under_case_3():
    """Case 3 of section 4.2 of the text: K and m that "are not whole numbers with K >= 1" make
    both forms abstain, and rho_S2 and kappa_exact are still computed. Version 1.0 raised an
    error for K = "one" and for m = [0], and read K = True as 1 (rows 23, 25 and 24 of
    results/136_round4_second_code/compare/altered_inputs_round2.csv)."""
    rec = _dev("devH#008")
    orb, tw, K, m = rec["orb"], rec["twist"], rec["K"], rec["m"]
    for Kb in ("one", "1", "", True, False, 0, -1, 2.5, math.nan, math.inf, [1], (1,), {"K": 1}, 1 + 0j, np.bool_(True)):
        assert R.check_km(Kb, m) == WHOLE and R.check_inputs(orb, tw, Kb, m) == WHOLE, Kb
    for mb in ([0], [], [0, 0, 0], 5, 0.0, "00", "ab", [0.5, 0], [True, 0], [0, False], ["0", 0], [None, 0], [math.nan, 0], [math.inf, 0],
               {"a": 0, "b": 0}, [[0, 0]], [[0], [0]], True):
        assert R.check_km(K, mb) == WHOLE and R.check_inputs(orb, tw, K, mb) == WHOLE, mb
    for Kn, mn in ((None, m), (K, None), (None, None), (None, "x")):
        assert R.check_km(Kn, mn) == "K and m: no agreed value"
    for Kg, mg in ((1, (0, 0)), (1.0, [0.0, 0.0]), (np.int64(1), np.array([0, 0])), (np.float64(1.0), (0, 0)), (3, [2.0, -1]), (7, (-3, 5))):
        assert R.check_km(Kg, mg) == "", (Kg, mg)
    assert R.is_whole(3) and R.is_whole(3.0) and R.is_whole(-2) and R.is_whole(np.int64(4)) and not any(R.is_whole(b) for b in (2.5, math.nan, math.inf, True, "3", None))
    # through the whole prediction: no error is raised; both forms abstain; rho_S2 and kappa_exact are those of the row; K, m_1, m_2 have no value
    ref = predicted(rec, n_dir=64, second_seed=None)
    assert ref["status"] == "radius" and math.isfinite(ref["rho_S2"]) and (ref["K"], ref["m_1"], ref["m_2"]) == (1, 0, 0)
    for Kb, mb in (("one", m), (True, m), (K, [0]),                 # rows 23, 24 and 25 of the comparison
                   ("1", m), (math.nan, m), (2.5, m), (0, m), (K, 5), (K, [math.nan, 0]), (K, [0.5, 0]), (K, [True, 0])):
        o = R.predict(orb, tw, Kb, mb, n_dir=64, second_seed=None)
        assert o["status"] == "abstain" and o["abstain_reason"] == WHOLE, (Kb, mb, o["abstain_reason"])
        for k in ("P_R", "P_V", "rho_geo", "rho_res", "E_perp", "cap"):
            assert math.isnan(o[k]), k
        assert o["rho_S2"] == ref["rho_S2"] and o["kappa_exact"] == ref["kappa_exact"] and o["eig_miss"] == ref["eig_miss"]
        assert o["K"] is None and o["m_1"] is None and o["m_2"] is None and o["n_lines_R"] is None and o["cpu_cloud"] is None
    # whole numbers given as floating-point numbers: the radii of the row
    _same_but_cpu(R.predict(orb, tw, 1.0, [0.0, 0.0], n_dir=64, second_seed=None), ref)
    _same_but_cpu(R.predict(orb, tw, np.int64(1), np.array([0, 0]), n_dir=64, second_seed=None), ref)


def test_K_and_m_have_no_default():
    """Section 2.1 of the text calls K and m inputs that the pipeline hands over. Version 1.0 of
    the library supplied K = 1 and m = (0, 0) to a caller that handed over none."""
    import inspect
    for fn in (R.predict, R.primitive_lines, R.sits_on_a_line, R.check_inputs, R.check_km):
        p = inspect.signature(fn).parameters
        assert p["K"].default is inspect.Parameter.empty and p["m"].default is inspect.Parameter.empty, fn.__name__
    rec = _dev("devH#008")
    for call in (lambda: R.predict(rec["orb"], rec["twist"]), lambda: R.predict(rec["orb"], rec["twist"], rec["K"]),
                 lambda: R.predict(rec["orb"], rec["twist"], n_dir=64), lambda: R.primitive_lines((0.12, 0.37)),
                 lambda: R.primitive_lines((0.12, 0.37), 1), lambda: R.sits_on_a_line((0.12, 0.37)), lambda: R.sits_on_a_line((0.12, 0.37), 1)):
        try:
            call()
            raised = False
        except TypeError:
            raised = True
        assert raised
    src = open(R.__file__).read()
    assert "K=1" not in src and "m=(0, 0)" not in src and R.VERSION == "r4_rule 1.1 (27 December 2026)"


def test_tau_as_two_rows_or_as_four_numbers():
    """Section 2.1 of the text, [A1.4]: two rows of two numbers, or the four numbers in one list."""
    rec = _dev("devH#008")
    orb, tw, K, m = rec["orb"], rec["twist"], rec["K"], rec["m"]
    tau = [list(tw["tau"][0]), list(tw["tau"][1])]
    flat = tau[0] + tau[1]
    assert R.tau_entries(tau) == (flat, True) and R.tau_entries(flat) == (flat, True) and R.tau_entries(np.asarray(tau)) == (flat, True)
    assert R.tau_entries("abcd") is None and R.tau_entries(None) is None and R.tau_entries(1.0) is None
    for bad in ([flat], [[x] for x in flat], [tau[0], tau[1], tau[0]], [tau[0], tau[1][:1]], [tau[0] + tau[1][:1], tau[1][1:]], flat[:3], flat + [0.0], [], [[], []]):
        assert R.check_inputs(orb, dict(tw, tau=bad), K, m) == R.WRONG_LENGTH, bad
    assert R.check_inputs(orb, dict(tw, tau=[tau[0][0], tau[0][1], tau[1]]), K, m) == R.MISSING
    assert R.check_inputs(orb, dict(tw, tau=flat), K, m) == ""
    _same_but_cpu(R.predict(orb, dict(tw, tau=flat), K, m, n_dir=64, second_seed=None), predicted(rec, n_dir=64, second_seed=None))


def test_a_cloud_with_a_ray_without_a_direction_and_a_second_cloud_without_E_perp():
    """Cases 9 and 22 of section 4.2 of the text and the sentence [A1.24], through the whole
    prediction. No input of a row was found that gives a ray without a direction, so the function
    that forms the rays is replaced by one that returns one mode square that is not finite."""
    rec = _dev("devH#008")
    orb, tw, K, m = rec["orb"], rec["twist"], rec["K"], rec["m"]
    ref = R.predict(orb, tw, K, m, n_dir=64)
    assert ref["status"] == "radius" and all(math.isfinite(ref[k]) for k in ("P_R_cloud2", "P_V_cloud2", "rho_geo_cloud2", "rho_res_cloud2", "E_perp_cloud2"))
    true_rays, true_e = R.rays, R.e_perp_levels

    def spoiled(which):
        def f(pd_, Q, n_dir=R.N_DIR, seed=R.SEED, basis=None, chunk=128):
            s, wt = true_rays(pd_, Q, n_dir, seed, basis, chunk)
            if seed == which:
                s = s.copy()
                s[5, 0] = math.nan
            return s, wt
        return f

    calls = []

    def second_cloud_without(s, wt, hull):
        calls.append(1)
        return true_e(s, wt, hull) if len(calls) == 1 else None

    try:
        R.rays = spoiled(R.SEED_SECOND)                       # case 22: the second cloud has a ray without a direction
        o22 = R.predict(orb, tw, K, m, n_dir=64)
        R.rays = spoiled(R.SEED)                              # case 9: the registered cloud has one
        o9 = R.predict(orb, tw, K, m, n_dir=64)
        R.rays = true_rays
        R.e_perp_levels = second_cloud_without                # [A1.24]: E_perp of the second cloud has no value
        o16 = R.predict(orb, tw, K, m, n_dir=64)
    finally:
        R.rays, R.e_perp_levels = true_rays, true_e
    # case 22: the forms keep their values; no radius of the second cloud is returned, the base radii included
    assert o22["status"] == "radius" and o22["abstain_reason"] == ""
    for k in R.KEYS:
        if not k.startswith("cpu") and "cloud2" not in k:
            assert o22[k] == ref[k] or (isinstance(ref[k], float) and math.isnan(ref[k]) and math.isnan(o22[k])), k
    for k in ("P_R_cloud2", "P_V_cloud2", "rho_geo_cloud2", "rho_res_cloud2", "E_perp_cloud2"):
        assert math.isnan(o22[k]), k
    assert o22["cap_binds_R_cloud2"] is None and o22["cap_binds_V_cloud2"] is None
    # case 9: both forms abstain; rho_S2 and kappa_exact are returned
    assert o9["status"] == "abstain" and o9["abstain_reason"].startswith("a ray without a direction")
    for k in ("P_R", "P_V", "P_R_cloud2", "P_V_cloud2", "rho_geo", "rho_res", "E_perp"):
        assert math.isnan(o9[k]), k
    assert o9["rho_S2"] == ref["rho_S2"] and o9["kappa_exact"] == ref["kappa_exact"] and o9["cpu_cloud2"] is None
    # a second cloud without E_perp: the forms keep their values; its base radii are returned, its E_perp and forms are not
    assert len(calls) == 2 and o16["status"] == "radius" and o16["P_R"] == ref["P_R"] and o16["P_V"] == ref["P_V"] and o16["E_perp"] == ref["E_perp"]
    assert o16["rho_geo_cloud2"] == ref["rho_geo_cloud2"] and o16["rho_res_cloud2"] == ref["rho_res_cloud2"]
    assert math.isnan(o16["P_R_cloud2"]) and math.isnan(o16["P_V_cloud2"]) and math.isnan(o16["E_perp_cloud2"])
    assert o16["cap_binds_R_cloud2"] is None and o16["cap_binds_V_cloud2"] is None
    # the functions of the library are back in place
    assert R.rays is true_rays and R.e_perp_levels is true_e
    _same_but_cpu(R.predict(orb, tw, K, m, n_dir=64), ref)


def test_cases_23_and_24_through_the_whole_prediction():
    rec = _dev("devH#008")
    orb, tw, K, m = rec["orb"], rec["twist"], rec["K"], rec["m"]
    # a twist matrix of 0: no pair is admissible for rho_S2 (case 23); no ray reaches a line, so both base radii are
    # +infinity and both forms are the cap (cases 12 and 19)
    o = R.predict(orb, dict(tw, tau=[[0.0, 0.0], [0.0, 0.0]]), K, m, n_dir=64, second_seed=None)
    assert o["status"] == "radius" and math.isnan(o["rho_S2"]) and math.isinf(o["rho_geo"]) and math.isinf(o["rho_res"])
    assert o["P_R"] == o["P_V"] == o["cap"] and math.isfinite(o["cap"]) and o["cap_binds_R"] == o["cap_binds_V"] == 1
    assert o["rho_geo_infinite"] == o["rho_res_infinite"] == 1 and o["definite_carrier_R"] is None
    # two bodies at one place: the integration fails, an error is raised and no result is returned (case 24;
    # "prediction failed" is not an abstention)
    x = list(orb["state0"])
    x[2:4] = x[0:2]
    try:
        R.predict(dict(orb, state0=x), tw, K, m, n_dir=64, second_seed=None)
        raised = False
    except Exception:  # noqa: BLE001
        raised = True
    assert raised


def test_infinite_radius_no_line_no_cap_and_flags():
    rng = np.random.default_rng(5)
    s = rng.random((4000, 2))
    wt = np.full(4000, 1.0 / 4000)
    lines = R.primitive_lines((0.11, 0.37), 1, (0, 0))
    e_lev = (2.0, 2.2, 1.8)
    # no ray reaches a line: every g . a is 0 with a zero twist
    f = R.form_radius(s, wt, (1, 1), np.zeros((2, 2)), 1.0, lines, R.F_R, e_lev)
    assert math.isinf(f["rho"]) and f["infinite"] == 1 and f["P"] == R.C_E / 2.0 and f["cap_binds"] == 1 and f["carrier"] is None
    assert f["weight_reaching_a_line"] == 0.0
    # no line left
    f = R.form_radius(s, wt, (1, 1), np.eye(2), 1.0, [], R.F_V, e_lev)
    assert math.isinf(f["rho"]) and f["P"] == R.C_E / 2.0 and f["cap_binds"] == 1
    # cap not defined
    f = R.form_radius(s, wt, (1, 1), np.eye(2), 1.0, lines, R.F_R, None)
    assert math.isfinite(f["rho"]) and math.isnan(f["P"]) and f["cap_binds"] is None
    assert R.e_perp_levels(s, wt, np.zeros((0, 2))) is None
    # with every sign-definite line left out a single-mode line is always left
    for sig in ((1, 1), (1, -1), (-1, 1), (-1, -1)):
        kept = [l for l in lines if R.line_class(l[0], l[1], sig) != "definite"]
        assert any(l[0] == 0 or l[1] == 0 for l in kept) and len(kept) < len(lines)
    # the cap equal to the radius does not bind
    f = R.form_radius(s, wt, (1, 1), np.eye(2), 1.0, lines, R.F_R, e_lev)
    f2 = R.form_radius(s, wt, (1, 1), np.eye(2), 1.0, lines, R.F_R, (R.C_E / f["rho"],) * 3)
    assert f2["cap_binds"] == int(R.C_E / (R.C_E / f["rho"]) < f["rho"]) and f2["P"] <= f["rho"]
    # the ill-conditioned flag: P at the share 0.55 over P at the share 0.45
    assert f["conditioning_factor"] == f["P_share_055"] / f["P_share_045"] >= 1.0
    lev = np.concatenate([np.full(1900, 100.0), np.full(2100, 1.0)])          # the level falls steeply at the share 0.475
    one_line = [(1, 0, 1, 1.0, 1)]
    s2 = np.column_stack([lev, np.zeros(4000)])
    f = R.form_radius(s2, wt, (1, 1), np.eye(2) / (2.0 * math.pi), 1.0, one_line, {1: 1.0}, (1e-9, 1e-9, 1e-9))
    assert abs(f["P_share_045"] - 0.1) < 1e-12 and abs(f["P_share_055"] - 1.0) < 1e-12 and f["ill_conditioned"] == 1 and abs(f["rho"] - 1.0) < 1e-12


def test_carrier_flag():
    # two lines; the sign-definite one gives the level on most rays near the level
    rng = np.random.default_rng(7)
    s = rng.random((6000, 2)) + 0.1
    wt = np.full(6000, 1.0 / 6000)
    lines = [(1, -1, 0, 0.01, 2), (0, 1, 0, -0.3, 1)]
    tau = np.array([[1.0, 0.0], [0.0, -1.0]])
    f = R.form_radius(s, wt, (1, 1), tau, 1.0, lines, R.F_R, (1.0, 1.0, 1.0))
    assert f["carrier"][0] == "1,-1,0" and f["carrier"][2] == "definite" and f["carrier"][3] > 0.99
    kept = [l for l in lines if R.line_class(l[0], l[1], (1, 1)) != "definite"]
    fv = R.form_radius(s, wt, (1, 1), tau, 1.0, kept, R.F_V, (1.0, 1.0, 1.0))
    assert fv["carrier"][0] == "0,1,0" and fv["carrier"][2] == "single" and fv["rho"] > f["rho"]


def test_standins_stored_table():
    t = pd.read_csv(D.OUT / "standin_per_orbit.csv")
    assert len(t) == 24 and (t["run_status"] == "ok").all() and (t["deterministic"] == 1).all()
    assert (t["rel_basis_max"] < 1e-9).all()
    for q in ("P_R", "P_V"):
        assert (t["rel_%s_pert" % q] < 1e-4).all() and (t["rel_%s_tol15" % q] < 1e-4).all() and (t["rel_%s_seed2" % q] < 0.01).all()


def main():
    tests = [(k, v) for k, v in sorted(globals().items(), key=lambda kv: kv[1].__code__.co_firstlineno if callable(kv[1]) and hasattr(kv[1], "__code__") else 0)
             if k.startswith("test_") and callable(v)]
    for name, fn in tests:
        fn()
        print("ok    " + name)
    print("largest relative difference to a number of the scout: one orbit per set computed now %.2e; stored table of 855 orbits %.2e"
          % (_CACHE.get("worst_sample", math.nan), _CACHE.get("worst_full", math.nan)))
    print("largest relative difference between a basis and the projector, three orbits computed now: %.2e" % _CACHE.get("worst_bases", math.nan))
    print("a rotation of 0 in place of a stored rotation that is not 0, one orbit per set: %s" % (_CACHE.get("zero_rotation_outcomes"),))
    print("ALL CHECKS PASSED (%d)" % len(tests))


if __name__ == "__main__":
    main()
