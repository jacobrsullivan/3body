"""Tests of the round-4 analysis (r4_stats.py, r4_sentences.py, r4_analyse.py, r4_conclude.py).

STATUS: DEVELOPMENT PHASE of round 4. The tests use (a) made-up tables: numbers that this file
invents, with no orbit behind them, and (b) the round-3 test record of sets L and U, which is
development data since LOGBOOK.md entry 24 and is only read. No test opens a list, a label file
or a pilot file of a round-4 family, and none writes inside the campaign folder (pytest's
temporary folder is used). Run from the campaign folder:

    PYTHONDONTWRITEBYTECODE=1 .env/bin/python -B -m pytest experiments/137_round4_test/test_r4_analysis.py -q

    PYTHONDONTWRITEBYTECODE=1 .env/bin/python -B experiments/137_round4_test/test_r4_analysis.py --write-examples
writes the made-up example runs under results/137_round4_test/rehearsal_tables/ and analyses
them through the command lines of r4_analyse.py and r4_conclude.py.
"""
from __future__ import annotations

import csv
import itertools
import json
import math
import os
import pathlib
import subprocess
import sys
from fractions import Fraction

import numpy as np
import pandas as pd
import pytest

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))
import r4_stats as S  # noqa: E402
import r4_sentences as T  # noqa: E402
import r4_analyse as A  # noqa: E402
import r4_conclude as C  # noqa: E402

LOCK_FILE = ROOT / "PREPILOT_LOCK_ROUND4.md"
R3 = ROOT / "results" / "110_round3_test" / "test_run"
WHAT = "made-up tables; no orbit was measured"
LADDER = [float(f"{10 ** (-j / 4):.3g}") for j in range(16, 0, -1)]      # 1e-4 ... 0.562, 16 rungs
PLAYS = ("K", "U4", "N2", "N3", "N1")


# ---------------------------------------------------------------------------------------------
# made-up tables
# ---------------------------------------------------------------------------------------------
MADE_UP_FIGURES = {
    "simulation_figures": {
        "S1": {"by_quota": {"64": {"sd": 0.05, "p_lo": 0.3, "p_hi": 0.6}, "48": {"sd": 0.06, "p_lo": None, "p_hi": None}}},
        "S2": {"clause": "made-up clause of simulation S2"},
        "S5": {"clause_K": None, "clause_C": None, "no_figure_by_the_rule_of_row_S5": {"K": 0.0005, "C": 0.931}}},
    "fixed_readings": {
        "one_radius_from_all_development_families": 0.01,
        "label_rule_fitted_on_pilot_orbits": {
            "N1": {"x": [["mu_in", "log10"], ["mu_out", "log10"], ["c", "id"]], "intercept": -2.0, "coefficients": [0.1, 0.1, 0.5]},
            "N2": {"x": [["m_in", "log10"], ["m_out", "log10"], ["eps_in", "id"]], "intercept": -2.0, "coefficients": [0.1, 0.1, 0.1]},
            "N3": {"x": [["m_in", "log10"], ["m_out", "log10"], ["eps_in", "id"]], "intercept": -2.0, "coefficients": [0.1, 0.1, 0.1]}}}}


def with_made_up_figures(cfg):
    """The config with made-up figures of simulations S1, S2, S5 and made-up fixed readings (a test
    run refuses while they are null; LOGBOOK.md entry 29 and the review of 27 December 2026)."""
    cfg = json.loads(json.dumps(cfg))
    cfg["simulation_figures"].update(json.loads(json.dumps(MADE_UP_FIGURES["simulation_figures"])))
    cfg["fixed_readings"].update(json.loads(json.dumps(MADE_UP_FIGURES["fixed_readings"])))
    return cfg


def made_up_config(n_boot=120, n_shuffles=40, band=0.03, withdrawn=False, cuts=(), gate=True, criterion=None):
    """The config of the round-4 test with the phase 'made_up_tables': the registered designs of
    the T3 opponents, bars and tolerances are those of config_round4.json; the keys that name a
    list or a ladder file of a round-4 family are removed (the analysis reads neither)."""
    cfg = json.loads((HERE / "config_round4.json").read_text())
    # The figures of simulations S1, S2, S5 and the two fixed readings of config_round4.json (entered by LOGBOOK.md
    # entry 33, decision 15) are set to null here, as they stood before they were entered: a made-up table is
    # analysed with made-up figures (with_made_up_figures) or with none, never with those of the test.
    cfg["simulation_figures"].update(S1=None, S2=None, S5=None)
    cfg["fixed_readings"].update(one_radius_from_all_development_families=None,
                                 label_rule_fitted_on_pilot_orbits={"N1": None, "N2": None, "N3": None})
    cfg["phase"] = "made_up_tables"
    cfg["what_this_is"] = WHAT
    cfg["status"] = "MADE-UP TABLES. Written by test_r4_analysis.py; no number produced with this file is a test result."
    cfg["out_root"] = "results/137_round4_test/rehearsal_tables"
    cfg["analysis"]["n_boot"] = n_boot
    cfg["analysis"]["n_shuffles"] = n_shuffles
    # made-up projections above the ceiling of 240 CPU hours (LOGBOOK.md entry 28, decision 1)
    cfg["cost_rule"]["cuts_applied_before_the_freeze"] = [{"cut": i, "projected_cpu_hours": 250.0 + i} for i in cuts]
    for name, sc in cfg["sets"].items():
        sc.pop("list", None)
        sc.pop("ladder", None)
        if "t3" in sc:
            sc["t3"]["band"] = None if withdrawn else band
            sc["t3"]["words_ahead_and_behind_withdrawn"] = bool(withdrawn)
        if "gate" in sc:
            sc["gate"] = {"met": bool(gate), "criterion_text": criterion}
    return cfg


def _labels(plays, n, rng):
    """Made-up labels of the family that the set plays, and the three numbers z (standardised)
    from which a made-up radius can be formed."""
    u = rng.random((n, 6))
    d = {}
    if plays == "N1":
        d["mu_in"] = 10 ** (np.log10(3e-5) + u[:, 0])
        d["mu_out"] = 10 ** (np.log10(3e-5) + u[:, 1])
        d["c"] = 0.15 + 0.45 * u[:, 2]
        d["c_band"] = np.where(d["c"] < 0.30, "below 0.30", np.where(d["c"] <= 0.45, "0.30 to 0.45", "above 0.45"))
        raw = [np.log10(d["mu_in"]), np.log10(d["mu_out"]), d["c"]]
    elif plays == "N2":
        d["m_in"] = 10 ** (np.log10(0.005) + u[:, 0])
        d["m_out"] = 10 ** (np.log10(0.005) + u[:, 1])
        d["eps_in"] = (0.25 + 0.35 * u[:, 2]) * np.where(u[:, 3] < 0.5, -1.0, 1.0)
        d["eps_sign"] = np.where(d["eps_in"] < 0, "negative", "positive")
        d["abs_eps_band"] = np.where(np.abs(d["eps_in"]) < 0.40, "below 0.40", "from 0.40")
        d["closest_pair"] = np.where(u[:, 4] < 0.5, "13", "23")
        d["hierarchical"] = np.zeros(n, int)
        d["h_min_outer_over_inner"] = 0.4 + 0.5 * u[:, 5]
        d["near_threshold"] = np.zeros(n, int)
        d["light_pair_turns_in_rotating_frame"] = np.zeros(n, int)
        raw = [np.log10(d["m_in"]), np.log10(d["m_out"]), d["eps_in"]]
    elif plays == "N3":
        d["resonance"] = np.array(["2:1", "3:1", "3:2"])[np.arange(n) % 3]
        d["m_in"] = 10 ** (np.log10(0.003) + u[:, 0])
        d["m_out"] = 10 ** (np.log10(0.003) + u[:, 1])
        d["eps_in"] = (0.02 + 0.43 * u[:, 2]) * np.where(u[:, 3] < 0.5, -1.0, 1.0)
        d["sign_out"] = np.where(u[:, 4] < 0.5, -1, 1)
        d["side"] = np.where(u[:, 5] < 0.5, -1, 1)
        raw = [np.log10(d["m_in"]), np.log10(d["m_out"]), np.abs(d["eps_in"])]     # the terms that rule Q of N3 holds
    elif plays == "K":
        d["beta"] = 0.08 + 1.17 * u[:, 0]
        d["q"] = 10 ** (-1.5 * u[:, 1])
        d["e"] = 0.10 + 0.5 * u[:, 2]
        d["beta_band"] = np.where(d["beta"] <= 0.12, "0.08 to 0.12", "the rest")
        raw = [d["beta"], np.log10(d["q"]), d["e"]]
    else:
        d["q_in"] = 0.2 + 0.4 * u[:, 0]
        d["q_out"] = 0.2 + 0.6 * u[:, 1]
        d["X"] = 3.0 * 3.0 ** u[:, 2]
        d["X_band"] = np.where(d["X"] < 4, "3 to 4", np.where(d["X"] < 5.5, "4 to 5.5", np.where(d["X"] < 7, "5.5 to 7", "7 to 9")))
        raw = [d["q_in"], d["q_out"], np.log10(d["X"])]
    z = np.stack([(r - r.mean()) / (r.std() if r.std() > 0 else 1.0) for r in raw], axis=1)
    return d, z


def _counts(log_r, ladder, slope=4.0, n=32):
    """Made-up numbers of regular neighbours per rung for a radius 10 ** log_r."""
    lad = np.asarray(ladder, float)
    share = 1.0 / (1.0 + (lad[None, :] / (10.0 ** np.asarray(log_r))[:, None]) ** slope)
    return np.rint(n * share).astype(int)


def _txt(v):
    if v is None or (isinstance(v, float) and math.isnan(v)):
        return ""
    if isinstance(v, (bool, np.bool_)):
        return str(int(v))
    if isinstance(v, (int, np.integer)):
        return str(int(v))
    if isinstance(v, (float, np.floating)):
        return "inf" if math.isinf(v) and v > 0 else f"{float(v):.17g}"
    return str(v)


# rules for a made-up predicted radius, from the measured radius and the labels
def perfect(r50, z, i):
    return r50.copy()


def offset(d):
    return lambda r50, z, i: r50 * 10.0 ** (-d)


def constant(r50, z, i):
    return np.full(len(r50), 10.0 ** float(np.median(np.log10(r50))))


def noisy(sd):
    return lambda r50, z, i: r50 * 10.0 ** (sd * np.where(np.arange(len(r50)) % 2 == 0, 1.0, -1.0))


def label_fit(r50, z, i):
    A_ = np.column_stack([np.ones(len(r50)), z])
    return 10.0 ** (A_ @ np.linalg.lstsq(A_, np.log10(r50), rcond=None)[0])


def label_fit_noisy(sd):
    return lambda r50, z, i: label_fit(r50, z, i) * 10.0 ** (sd * np.where(np.arange(len(r50)) % 2 == 0, 1.0, -1.0))


def abstain(k):
    def f(r50, z, i):
        p = r50.copy()
        p[:k] = np.nan
        return p
    return f


def build_set(plays, name=None, *, family="smooth", n=64, n_unstable=8, R=perfect, V=None, second=None, cloud2=None,
              seed=1, ladder=LADDER, incomplete=0, censored_below=0, censored_above=0, quota=None, n_hier=0,
              unstable_regular_rungs=0, n_failed_predictions=0, same_labels=False, unstable_incomplete=0):
    """Made-up tables of one set: (pred, table, curves, selection), all as the pipeline writes
    them (text). family: 'smooth' (the radius is a function of the labels), 'hidden' (it is not),
    'narrow' (the radii span about 0.15 decades), 'mixed'. R, V: rules for the radius of the two
    forms in evaluation 1; second, cloud2: {form: rule} for evaluations 2 and 5 (default: the
    rule of evaluation 1)."""
    name = name or plays
    V = V or R
    rng = np.random.default_rng([20270199, seed, PLAYS.index(plays)])
    lab, z = _labels(plays, n, rng)
    h = rng.random(n)
    if family == "smooth":
        log_r = -2.0 + 0.35 * z[:, 0] - 0.25 * z[:, 1] + 0.30 * z[:, 2]
    elif family == "hidden":
        log_r = -2.0 + 1.3 * (h - 0.5)
    elif family == "narrow":
        log_r = -2.0 + 0.16 * (h - 0.5)
    elif family == "mixed":
        log_r = -2.0 + 0.40 * z[:, 0] - 0.30 * z[:, 1] + 0.9 * (h - 0.5)
    else:
        raise ValueError(family)
    log_r = np.clip(log_r, -3.4, -0.8)
    lad = np.asarray(ladder, float)
    if censored_below:
        log_r[:censored_below] = np.log10(lad[0]) - 1.0
    if censored_above:
        log_r[n - censored_above:] = np.log10(lad[-1]) + 1.0
    k = _counts(log_r, lad)
    cur = S.Curves(lad, k / 32.0)
    r50 = cur.rho50
    ids = [f"madeup-{name}-{i:03d}" for i in range(n + n_unstable + n_hier)]
    second = second or {}
    cloud2 = cloud2 or {}
    cols = {}
    rules = {"R": R, "V": V}
    for f in "RV":
        cols[f"P_{f}"] = rules[f](r50, z, 0)
        cols[f"P_{f}_second"] = second.get(f, rules[f])(r50, z, 1)
        cols[f"P_{f}_cloud2"] = cloud2.get(f, rules[f])(r50, z, 4)
    rows = []
    for i in range(n):
        row = {"set": name, "orbit_id": ids[i], "draw_index": 2 * i, "selection_index": i, "group": "in_scope", "role": "deciding",
               "deciding": 1, "n_periods": 2000, "mid": 1000, "verdict": "stable", "linearly_stable": 1, "mu": 1.0, "in_scope": 1,
               "prediction_kind": "radius" if not math.isnan(cols["P_R"][i]) else "abstain"}
        for f in "RV":
            for c in (f"P_{f}", f"P_{f}_second", f"P_{f}_cloud2"):
                row[c] = cols[c][i]
            row[f"cap_binds_{f}"] = int(i % 3 == 0)
            row[f"large_displacement_{f}"] = int(i % 16 == 5)
            row[f"ill_conditioned_{f}"] = int(i % 32 == 7)
        row.update({"rho_geo": cols["P_R"][i] * (3.0 if i % 3 == 0 else 1.0), "rho_res": cols["P_V"][i] * (3.0 if i % 3 == 0 else 1.0),
                    "rho_S2": r50[i] * 10 ** (0.3 * (h[i] - 0.5)), "cloud2_missing": 0, "second_status": "radius",
                    "second_beyond_T_text": 0, "definite_carrier_R": int(i % 5 == 0),
                    "turns_band": "20 to 40" if i % 4 == 0 else "more than 40", "krein_signs": "equal" if i % 2 else "opposite"})
        with np.errstate(invalid="ignore"):
            rel = max(abs(cols["P_R_second"][i] / cols["P_R"][i] - 1), abs(cols["P_V_second"][i] / cols["P_V"][i] - 1))
        row["second_beyond_T_text"] = int(rel > 1e-4) if rel == rel else 0
        for c, v in lab.items():
            row[c] = v[i]
        rows.append(row)
    for j in range(n_hier):                               # N2: in-scope hierarchical members, measured, in no verdict
        row = dict(rows[j % n])
        row.update({"orbit_id": ids[n + j], "role": "hierarchical_in_scope", "deciding": 0, "selection_index": n + j,
                    "hierarchical": 1, "light_pair_turns_in_rotating_frame": int(j % 2)})
        rows.append(row)
    for j in range(n_unstable):
        row = {c: "" for c in rows[0]}
        mu = [1.0011, 1.05, 1.31, 2.0, 2.4, 7.14, 15.1, 905.0][j % 8]
        row.update({"set": name, "orbit_id": ids[n + n_hier + j], "draw_index": 2 * j + 1, "selection_index": n + n_hier + j,
                    "group": "linearly_unstable", "role": "linearly_unstable", "deciding": 0, "verdict": "unstable", "linearly_stable": 0,
                    "mu": mu, "in_scope": 0, "prediction_kind": "not_regular", "second_status": "not_asked", "cloud2_missing": 0,
                    "P_R": 0.0, "P_V": 0.0, "P_R_second": 0.0, "P_V_second": 0.0, "P_R_cloud2": 0.0, "P_V_cloud2": 0.0})
        if plays == "N2":
            row["hierarchical"] = 1
        rows.append(row)
    columns = list(rows[0].keys())
    pred = pd.DataFrame([[_txt(r.get(c, "")) for c in columns] for r in rows], columns=columns)
    # the measured part
    k_all = np.zeros((len(rows), len(lad)), int)
    k_all[:n] = k
    for j in range(n_hier):
        k_all[n + j] = k[j % n]
    for j in range(n_unstable):
        k_all[n + n_hier + j, :unstable_regular_rungs if j < 2 else 0] = 32
    complete = np.ones(len(rows), int)
    if incomplete:
        complete[n - incomplete:n] = 0
    if unstable_incomplete:
        complete[len(rows) - unstable_incomplete:] = 0
    table = pred.copy()
    table["complete"] = [str(c) for c in complete]
    allc = S.Curves(lad, k_all / 32.0)
    table["rho50_v2_final"] = [_txt(float(v)) if complete[i] else "" for i, v in enumerate(allc.rho50)]
    table["rho50_code_v2_final"] = [str(int(v)) if complete[i] else "" for i, v in enumerate(allc.code)]
    table["tail"] = [str(int(i % 20 == 3)) for i in range(len(rows))]
    table["recrossing"] = "0"
    table["n_recheck"] = str(len(lad) * 4)
    table["n_recheck_label_changed"] = "0"
    crow = []
    for i, r in enumerate(rows):
        for j, rho in enumerate(lad):
            if complete[i] or j < 3:                     # an incomplete orbit has rows for a part of the ladder only
                crow.append([name, r["orbit_id"], "final", "2000", _txt(float(rho)), str(j), "32" if complete[i] else "20",
                             str(int(k_all[i, j])), _txt(k_all[i, j] / 32.0)])
    curves = pd.DataFrame(crow, columns=["set", "orbit_id", "which", "horizon", "rho", "rho_index", "n", "n_regular_v2", "share_v2"])
    quota = quota or (64 if plays in ("N1", "N2", "N3") else 32)
    limit = {64: 40, 48: 30, 32: 20}[quota]
    selection = {"status": WHAT, "set": name, "plays": plays,
                 "effective_plan": {"sets": {name: {"plays": plays, "run": True, "quota": {"deciding": quota, "linearly_unstable": n_unstable},
                                                    "condition_1_min_deciding_scored": limit,
                                                    "horizon_first_n": {"N1": 8, "N2": 24, "N3": 24}.get(plays, 0)}}},
                 "ladder": {"rho_ladder": [float(x) for x in lad], "source": "made up"},
                 "horizon_list": ids[:{"N1": 8, "N2": 24, "N3": 24}.get(plays, 0)],
                 "for_the_sentences": {"linearly_stable_candidates_examined": n + 11, "of_them_out_of_scope": 11,
                                       "predict_failed_not_linearly_unstable": n_failed_predictions, "built_candidates_not_closed": 30,
                                       "not_closed_by_band_of_c": [14, 9, 7], "not_closed_by_period": [2, 18, 10]},
                 "entries": []}
    return pred, table, curves, selection


SCENARIOS = {
    # class or word -> keyword arguments of build_set
    "met in full": dict(family="hidden", R=perfect),
    "size and order, level": dict(family="smooth", R=perfect),
    "size and order, behind": dict(family="smooth", R=noisy(0.21)),
    "size and order, not decided": dict(family="mixed", R=perfect, second={"R": label_fit_noisy(0.08), "V": label_fit_noisy(0.08)}),
    "size only: order tested and missed": dict(family="smooth", R=constant),
    "size only: order could not be tested": dict(family="narrow", R=perfect),
    "size only: order not decided": dict(family="smooth", R=perfect, second={"R": constant, "V": constant}),
    "not met": dict(family="smooth", R=offset(0.5)),
    "size not decided": dict(family="smooth", R=offset(0.248)),
    "uninformative, condition 1": dict(family="smooth", R=perfect, incomplete=30),
    "uninformative, condition 2": dict(family="smooth", R=perfect, incomplete=8),
    "uninformative, condition 3": dict(family="smooth", R=lambda r50, z, i: np.where(np.arange(len(r50)) < 40, LADDER[0], r50), censored_below=40),
}
CLASS_SCENARIO = {"O+": "met in full", "O-": "size only: order tested and missed", "O?": "size only: order could not be tested",
                  "X": "not met", "out": "size not decided"}
_CACHE = {}


def analysed(plays, scenario=None, cfg=None, name=None, **kw):
    """analyse_set on made-up tables (cached for the default config)."""
    plain = all(isinstance(v, (int, str, bool, type(None))) for v in kw.values())      # a rule (a function) has no stable name
    key = (plays, scenario, name, json.dumps(sorted((k, str(v)) for k, v in kw.items()))) if (cfg is None and plain) else None
    if key is not None and key in _CACHE:
        return _CACHE[key]
    args = dict(SCENARIOS[scenario]) if scenario else {}
    args.update(kw)
    pred, table, curves, sel = build_set(plays, name, **args)
    res = A.jsonable(A.analyse_set(cfg or made_up_config(), name or plays, pred, table, curves, sel))
    if key is not None:
        _CACHE[key] = res
    return res


def entry(plays, res=None, why=None):
    return {"name": plays, "run": res is not None, "why_not_run": why, "analysis": res}


def conclusion(n1, n2, cfg=None, k="default"):
    """The conclusion from made-up analyses of N1 and N2 (None = not run: the gate)."""
    cfg = cfg or made_up_config(gate=n1 is not None, criterion="criterion c: 9 of 768, fails from 8")
    sets = {"N1": entry("N1", n1, None if n1 is not None else "gate"), "N2": entry("N2", n2)}
    if k == "default":
        k = analysed("K", None, R=offset(0.02))
    sets["K"] = entry("K", k)
    return C.conclude(cfg, None, sets, None, with_horizon=False)


# ---------------------------------------------------------------------------------------------
# pure functions: definitions and edge cases
# ---------------------------------------------------------------------------------------------
def test_rho50_and_codes():
    r = np.array([0.01, 0.1, 1.0])
    assert S.rho50_coded(r, [0.4, 0.2, 0.0]) == (0.01 / 3, -1)
    assert S.rho50_coded(r, [1.0, 0.9, 0.5]) == (3.0, 1)
    v, c = S.rho50_coded(r, [1.0, 0.25, 0.0])
    assert c == 0 and v == pytest.approx(math.exp(math.log(0.01) + (0.5 / 0.75) * math.log(10)))
    # the lowest crossing counts, also when the share comes back above 1/2
    v2, _ = S.rho50_coded(np.array([1, 2, 4, 8.0]), [1.0, 0.0, 1.0, 0.0])
    assert 1 < v2 < 2
    # a share of exactly 1/2 at a rung is "at least 1/2"
    assert S.rho50_coded(r, [0.5, 0.5, 0.5]) == (3.0, 1)


def test_near_pairs_tolerance_and_coded_values():
    r = np.array([1e-3, 10 ** -2.5, 1e-2, 1e-1])
    m = S.near_pairs(r, 10 ** -2.5)
    assert m.tolist() == [True, True, True, False]            # exactly 0.5 decades away counts
    assert S.near_pairs(r, 1e-3 / 3).tolist() == [True, False, False, False]   # censored below: coded value
    assert S.near_pairs(np.array([1e-3, 1e-1]), 1e-2).tolist() == [False, False]   # zero near pairs


def test_right_and_abstention():
    r = np.array([1.0, 2.0, 4.0])
    yes = np.array([[True, True, False]] * 4)
    near = np.ones((4, 3), bool)
    k = S.pairs_right(r, yes, near, np.array([2.0, 0.0, np.inf, np.nan]))
    assert k.tolist() == [3, 1, 2, 0]        # a distance equal to P counts as regular; an abstention is wrong everywhere


def test_x_and_bounds_and_medians():
    rho = np.array([0.1, 3.0, 0.001 / 3, 0.1])
    code = np.array([0, 1, -1, 0])
    xb = S.x_and_bounds(rho, code, np.array([0.1, 0.5, 0.01, np.nan]), 0.001, 1.0)
    assert xb["x"][0] == 0 and np.isnan(xb["x"][1:]).all()
    assert xb["low"][1] == pytest.approx(math.log10(2.0)) and xb["high"][1] == np.inf
    assert xb["low"][2] == -np.inf and xb["high"][2] == pytest.approx(-1.0)
    assert xb["enters"].tolist() == [True, True, True, False]
    lo, hi = S.t1_medians(xb)
    assert lo == 0.0 and hi == 0.0
    # an even count: the mean of the two middle values, infinite when one of them is
    assert S.median([1.0, 2.0, 3.0, 5.0]) == 2.5
    assert S.median([-np.inf, -np.inf, 0.1, 0.2]) == -np.inf
    assert S.median([-np.inf, 0.1, 0.2, 0.3]) == pytest.approx(0.15)
    assert S.median([0.1, 0.2, np.inf, np.inf]) == np.inf
    assert math.isnan(S.median([]))
    # ties
    assert S.median([0.2, 0.2, 0.2, 0.7]) == 0.2
    # the same definition as numpy's default on finite numbers
    rng = np.random.default_rng(5)
    for n in (2, 3, 10, 63, 64):
        v = rng.normal(size=n)
        for q in (2.5, 16, 50, 84, 97.5):
            assert S.percentile(v, q) == pytest.approx(np.percentile(v, q), abs=1e-14)


def test_every_radius_censored():
    lad = np.array(LADDER)
    below = S.Curves(lad, np.zeros((50, len(lad))))
    assert (below.code == -1).all() and below.n_near.sum() == 50       # one near pair each: the lowest rung
    fb = S.form_bars(below, [np.full(50, 1e-2)] * 5)
    e = fb["T1"]["evaluations"][0]
    assert e["m_low"] == -np.inf and e["m_high"] == pytest.approx(-2.0) and e["outcome"] == "not met"
    assert fb["T1"]["word"] == "not met" and fb["T1"]["side"] == "generous"
    assert fb["T2"]["word"] == "could not be tested" and fb["T2"]["reason"] == "few radii"
    assert fb["class"] == "X"
    above = S.Curves(lad, np.ones((50, len(lad))))
    fb = S.form_bars(above, [np.full(50, 1e-2)] * 5)
    assert fb["T1"]["evaluations"][0]["m_high"] == np.inf and fb["T1"]["word"] == "not met" and fb["T1"]["side"] == "strict"
    # bounds that leave the size open: the low median inside, the high median infinite: split
    fb = S.form_bars(above, [np.full(50, LADDER[-1])] * 5)
    assert fb["T1"]["evaluations"][0]["outcome"] == "split" and fb["word"] == "uninformative" and fb["class"] == "out"


def test_t1_three_outcomes_and_the_rule_over_five():
    assert S.t1_outcome(0.25, 0.25) == "met" and S.t1_outcome(-0.25, 0.25) == "met"
    assert S.t1_outcome(0.2500001, 0.3) == "not met" and S.t1_outcome(-np.inf, -0.26) == "not met"
    assert S.t1_outcome(0.2, 0.26) == "split" and S.t1_outcome(-0.3, 0.3) == "split" and S.t1_outcome(-np.inf, 0.0) == "split"
    assert S.t1_outcome(0.0, 0.0, five_percent=True) == "not met"       # the 5 % rule is read first
    assert S.t1_outcome(-np.inf, 0.0, five_percent=True) == "not met"   # and "split" is not read
    seen = set()
    for o in itertools.product(("met", "not met", "split"), repeat=5):
        w = S.t1_of_form(o)
        seen.add(w)
        want = ("uninformative" if o[0] == "split" else "met" if set(o) == {"met"} else "not met" if set(o) == {"not met"} else "not decided")
        assert w == want
    assert seen == {"met", "not met", "uninformative", "not decided"}
    for f in itertools.product((True, False), repeat=5):
        assert S.decide_over_five(f) == ("met" if all(f) else "not met" if not any(f) else "not decided")


def test_five_percent_rule_on_whole_numbers():
    assert S.five_percent_rule(3, 64, 0)[0] is False          # 60 > 64 is false
    assert S.five_percent_rule(4, 64, 0)[0] is True           # 80 > 64
    assert S.five_percent_rule(2, 40, 0)[0] is False          # exactly 5 %: 40 > 40 is false
    assert S.five_percent_rule(2, 39, 1) == (True, 3, 40)     # a failed prediction counts in both places
    lad = np.array(LADDER)
    cur = S.Curves(lad, _counts(np.full(64, -2.0), lad) / 32.0)
    p = cur.rho50.copy()
    p[:4] = np.nan
    fb = S.form_bars(cur, [p] * 5)
    assert fb["T1"]["evaluations"][0]["five_percent_rule"] and fb["T1"]["word"] == "not met" and fb["class"] == "X"
    assert "counts as not having the registered size: the form gave no radius for 4 of 64 deciding orbits" == T.size_fragment(fb["T1"])
    # the 5 % rule in evaluation 1 only: not "uninformative", the class follows from the five evaluations
    fb = S.form_bars(cur, [p, cur.rho50, cur.rho50, cur.rho50, cur.rho50])
    assert fb["T1"]["word"] == "not decided" and fb["word"] == "size not decided" and fb["class"] == "out"


def test_spread_exactly_half_and_few_radii():
    lr = np.array([0.0, 0.5])                       # two radii: 16 % and 84 % of the range 0.5 -> s = 0.34
    assert S.spread_s(10 ** lr, [0, 0])["s"] == pytest.approx(0.34)
    assert S.spread_s([1.0], [0])["s"] is None and S.spread_s([1.0, 2.0], [0, 1])["s"] is None
    v = np.concatenate([np.zeros(16), np.full(16, 0.5)])
    sp = S.spread_s(10 ** v, np.zeros(32, int))
    assert sp["s"] == 0.5                           # exactly 0.5 decades: the first form is read
    assert S.t2_testable(sp, [0.25] * 5) == (True, None)
    assert S.t2_testable({"s": 0.4999999, "n_inside": 32}, [0.25] * 5) == (False, "narrow")
    assert S.t2_testable({"s": None, "n_inside": 1}, [0.25] * 5) == (False, "few radii")
    assert S.t2_testable(sp, [0.25, 0.25, 0.0, 0.25, 0.25]) == (False, "few radii")
    # PL-64: the fragment for few radii is printed when the condition on few radii holds, that of a narrow set only when it does not
    assert S.t2_testable({"s": 0.2, "n_inside": 32}, [0.25, 0.25, 0.0, 0.25, 0.25]) == (False, "few radii")
    assert S.t2_testable({"s": 0.2, "n_inside": 32}, [0.1] * 5) == (False, "narrow")
    blk = {"word": "could not be tested", "reason": "few radii", "evaluation_of_the_reason": 0, "n_inside": 1, "spread": None,
           "evaluations": [{"half_width_log10_rho50_over_x": float("nan")}]}
    assert T.order_fragment(blk) == "; 1 of the measured radii lie inside the ladder: order could not be tested, which is not a miss of the order bar"
    blk.update({"n_inside": 0})
    assert T.order_fragment(blk) == "; 0 of the measured radii lie inside the ladder: order could not be tested, which is not a miss of the order bar"
    blk.update({"n_inside": 5, "evaluations": [{"half_width_log10_rho50_over_x": 0.0}]})
    assert T.order_fragment(blk) == ("; 5 of the measured radii lie inside the ladder, with a half width of 0.00 decades: order could not be tested, "
                                     "which is not a miss of the order bar")


def test_quotients_against_exact_fractions():
    """Bars on a difference of two shares: the quotient in double precision gives the verdict of
    the exact fraction for every count up to 800 near pairs (PROTOCOL_ROUND3.md 7.3)."""
    for n in range(1, 801):
        for d in {int(math.floor(b * n)) + e for b in S.T3_BANDS for e in (-1, 0, 1)} | {0}:
            assert S.t2_first_form(d + 5, 5, n)[1] == (Fraction(d, n) >= Fraction(3, 100))
            assert S.bar_c(d + 5, 5, n)[1] == (Fraction(d, n) >= Fraction(3, 100))
            for band in S.T3_BANDS:
                fb = Fraction(str(band))
                want = "ahead" if Fraction(d, n) >= fb else "behind" if Fraction(-d, n) >= fb else "level"
                assert S.t3_word(d + 5, 5, n, band)[1] == want
                assert S.t3_word(5, d + 5, n, band)[1] == {"ahead": "behind", "behind": "ahead", "level": "level"}[want]
            assert S.t2_clause_window(d + 5, 5, n) == (0 <= Fraction(d, n) <= Fraction(6, 100))
    assert S.t2_first_form(3, 0, 100) == (0.03, True) and S.t2_first_form(5, 5, 0) == (None, False)
    for n in range(1, 400):
        for j in range(0, n + 1):
            assert (S.bar_w(n, j, 8)[0] == "met") == (Fraction(j, n) <= Fraction(1, 10))
    assert S.bar_w(100, 0, 7)[0] == "not testable" and S.bar_w(80, 8, 8)[0] == "met" and S.bar_w(80, 9, 8)[0] == "not met"


def test_c0_cut_and_ties():
    r = np.array([1.0, 2.0, 4.0])
    assert S.c0_cuts(r).tolist() == [0.5, math.sqrt(2.0), math.sqrt(8.0), 8.0]
    yes = np.array([[True, False, False], [True, True, False]])
    near = np.ones((2, 3), bool)
    c0 = S.c0_cut(r, yes, near)
    assert c0["right"] == 5 and c0["cut"] == math.sqrt(2.0)       # two cuts are right on 5 pairs: the smallest is taken


def test_rule_q_and_rule_n_and_their_edge_cases():
    rng = np.random.default_rng(3)
    L = rng.normal(size=(30, 3))
    y = 0.3 + L @ np.array([0.2, -0.1, 0.4]) + 0.05 * L[:, 0] * L[:, 1]
    z = S.standardise(L, np.arange(30))
    A_ = S.t3_design(z, "quadratic")
    assert A_.shape == (30, 10)
    p, why = S.rule_q_predict(A_[1:], y[1:], A_[0])
    assert why is None and p == pytest.approx(y[0], abs=0.2)
    # fewer fitted orbits than the coefficients plus one: rule Q takes rule N
    assert S.rule_q_predict(A_[:10], y[:10], A_[0])[0] is None
    assert S.rule_q_predict(A_[:11], y[:11], A_[11])[0] is not None
    # a design matrix of deficient rank (a label that does not vary is set to 0 for every orbit)
    L2 = L.copy()
    L2[:, 2] = 7.0
    z2 = S.standardise(L2, np.arange(30))
    assert (z2[:, 2] == 0).all()
    assert S.rule_q_predict(S.t3_design(z2, "quadratic"), y, z2[0])[1].startswith("the design matrix")
    # designs of N2 and N3
    assert S.t3_design(z, "quadratic_plus_sign", sign=np.sign(L[:, 0])).shape[1] == 12
    assert S.t3_design(z, "linear_class_signs", classes=np.array(["2:1", "3:1", "3:2"] * 10), class_levels=["3:1", "3:2"],
                       signs=np.sign(L)).shape[1] == 9
    # rule N: six nearest, equal distances in draw order, all fitted orbits when fewer than six
    zf = np.array([[0.0], [1.0], [1.0], [2.0], [3.0], [4.0], [5.0], [-1.0]])
    yf = np.arange(8.0)
    assert S.rule_n_predict(zf, yf, np.array([0.0])) == pytest.approx(np.mean([0, 1, 2, 7, 3, 4]))
    assert S.rule_n_predict(zf, yf, np.array([0.5]), k=1) == 0.0                       # tie: the earlier in draw order
    assert S.rule_n_predict(zf[:3], yf[:3], np.array([0.0])) == 1.0
    assert S.rule_n_predict(zf[:0], yf[:0], np.array([0.0])) is None
    # N3: within the resonance when it has at least 7 fitted orbits, else among all
    cls = np.array(["a"] * 7 + ["b"])
    assert S.rule_n_predict(zf, yf, np.array([5.0]), class_fit=cls, class_target="b") == pytest.approx(np.mean([6, 5, 4, 3, 1, 2]))
    assert S.rule_n_predict(zf, yf, np.array([-1.0]), class_fit=cls, class_target="a") == pytest.approx(np.mean([0, 1, 2, 3, 4, 5]))


def test_failed_opponent_fit_takes_rule_n():
    """A set with fewer radii inside the ladder than rule Q needs: rule Q takes the prediction of
    rule N for every orbit, the number is printed, and T3 is read against it."""
    cfg = made_up_config()
    pred, table, curves, sel = build_set("N1", family="smooth", R=perfect, n=64, censored_below=27, censored_above=27)
    res = A.jsonable(A.analyse_set(cfg, "N1", pred, table, curves, sel))
    assert res["opponent"]["radii_inside_the_ladder"] == 10
    assert res["opponent"]["orbits_where_Q_took_N"] == 64 and res["opponent"]["right_Q"] == res["opponent"]["right_N"]
    assert res["opponent"]["chosen"] == "Q" and res["opponent"]["testable"] is True
    # one radius inside the ladder: that orbit has no fitted orbit, and T3 could not be tested
    lad = np.array(LADDER)
    logs = np.concatenate([[-2.0], np.full(9, -9.0)])
    cur = S.Curves(lad, _counts(logs, lad) / 32.0)
    lab = np.random.default_rng(1).normal(size=(10, 3))
    opp = S.set_opponent(cur, S.t3_opponents(cur.rho50, cur.code, lab, lab, "quadratic"))
    assert opp["testable"] is False and opp["fitted_orbits_min"] == 0
    assert S.t3_of_form(["level"] * 5, testable=False) == "could not be tested"


def test_w_bins_and_words():
    assert S.w_bins([1.0011, 1.0099, 1.01, 1.0999, 1.1, 2.0, 2.0001, 905.0]).tolist() == [0, 0, 1, 1, 2, 2, 3, 3]
    res = analysed("N3", None, n_unstable=16, unstable_regular_rungs=9)
    w = res["W"]
    assert w["measured_orbits"] == 16 and w["pairs"] == 16 * 16 and w["pairs_at_half_or_more"] == 18 and w["word"] == "met"
    assert "of 256 (orbit, rung) pairs of 16 linearly unstable orbits measured over 2,000 periods, 18 had at least half of the neighbours regular (share 0.070; bar: at most 0.10): bar W met. Their multipliers ran from 1.0011 to 905;" in res["sentences"]["W"]
    assert sum(b["orbits"] for b in w["bins"]) == 16 and sum(b["pairs_at_half_or_more"] for b in w["bins"]) == 18
    res = analysed("N1", None, unstable_regular_rungs=9)
    assert res["W"]["word"] == "not met" and "bar W not met" in res["sentences"]["W"]
    res = analysed("N1", None, n_unstable=7)
    assert res["W"]["word"] == "not testable"
    assert res["sentences"]["W"] == "Set N1, linearly unstable orbits: bar W not testable: 7 linearly unstable orbits measured, fewer than 8."
    res = analysed("N1", None, n_unstable=9, unstable_incomplete=2)
    assert res["W"]["measured_orbits"] == 7 and res["W"]["left_out_orbits"] == 2 and res["W"]["word"] == "not testable"
    # N2: hierarchical members are in no verdict; the list holds no linearly unstable orbit that is not hierarchical
    res = analysed("N2", None, n_hier=12, unstable_regular_rungs=2)
    assert res["W"]["word"] == "not testable" and res["W"]["measured_orbits"] == 0 and res["W"]["hierarchical"]["measured_orbits"] == 8
    assert res["sentences"]["W"] == T.fill(T.LOCK["W_N2"], {"{n}": 128, "{k}": 8, "{j}": 4})
    assert res["no_verdict"]["hierarchical_members"]["measured"] == 12 and res["counts"]["deciding"] == 64
    assert set(res["no_verdict"]["division_by_turning_number"]) >= {"light pair revolves", "light pair swings"}


def test_uninformative_conditions_and_why():
    u = S.uninformative(39, 64, 6, 40, {"R": "met", "V": "split"})
    assert u["condition_1"] and not u["condition_2"] and u["first"] == {"R": 1, "V": 1}
    assert T.why_text(u, "R") == "fewer than 40 deciding orbits were scored: 39"
    u = S.uninformative(57, 64, 7, 40, {"R": "met", "V": "split"})
    assert not u["condition_1"] and u["condition_2"] and T.why_text(u, "V") == "more than 10 % of the deciding orbits were technical failures: 7 of 64"
    u = S.uninformative(58, 64, 6, 40, {"R": "met", "V": "split"})
    assert u["first"] == {"R": 0, "V": 3} and T.why_text(u, "V") == "its size bar was split between the low and the high median"
    assert S.uninformative(60, 60, 6, 40)["condition_2"] is False            # exactly 10 %: not more
    u = S.uninformative(19, 32, 0, 20, None)                                 # K and U4: condition 3 is not read
    assert u["condition_1"] and u["condition_3"] == {"R": False, "V": False}
    assert T.why_text(u, "R") == "fewer than 20 deciding orbits were scored: 19"


def test_evaluation_radii():
    p = np.array([1.0, 2.0, np.nan])
    ev = S.evaluation_radii(p, [1.1, np.nan, 3.0], [np.nan, 2.2, np.nan], [1, 0, 0], 0.0111)
    assert ev[0] is not None and ev[2][0] == 1.0 * (1 - 0.0111) and ev[3][1] == 2.0 * (1 + 0.0111)
    assert ev[4][0] == 1.0 and ev[4][1] == 2.2 and math.isnan(ev[4][2]) and math.isnan(ev[1][1])
    assert S.evaluation_radii(p, p, p, [0, 0, 0], 0.01)[2][0] == 0.99
    with pytest.raises(ValueError, match="not a value that the rule of the tolerances can give"):
        S.evaluation_radii(p, p, p, [0, 0, 0], 0.004)                           # T_own is the larger of 1 % and the measured difference


# ---------------------------------------------------------------------------------------------
# the word table: exactly one word and one sentence for every combination of outcomes
# ---------------------------------------------------------------------------------------------
T1_WORDS = ("met", "not met", "uninformative", "not decided")
T2_WORDS = ("met", "not met", "not decided", "could not be tested")
T3_WORDS = ("ahead", "level", "behind", "not decided", "could not be tested", "not read")


def test_every_combination_gives_exactly_one_word():
    words = set()
    n = 0
    for o in itertools.product(("met", "not met", "split"), repeat=5):
        t1 = S.t1_of_form(o)
        assert t1 in T1_WORDS
        for t2 in T2_WORDS:
            for t3 in T3_WORDS:
                w, cls, t3w = S.word_and_class(t1, t2, t3)
                n += 1
                assert cls in S.CLASSES and isinstance(w, str)
                words.add((w, cls, t3w))
                # the level stops below a bar that is not met or not decided
                if t1 != "met":
                    assert cls in ("out", "X") and t3w is None
                elif t2 != "met":
                    assert cls in ("O-", "O?") and t3w is None
                else:
                    assert cls == "O+"
    assert n == 243 * 4 * 6
    assert {w for w, _, _ in words} == {"uninformative", "size not decided", "not met", "size only: order tested and missed",
                                        "size only: order could not be tested", "size only: order not decided", "size and order",
                                        "met in full"}
    # the rows of the lock's table, one by one
    rows = [(("not decided", None, None), ("size not decided", "out")), (("not met", None, None), ("not met", "X")),
            (("met", "not met", None), ("size only: order tested and missed", "O-")),
            (("met", "could not be tested", None), ("size only: order could not be tested", "O?")),
            (("met", "not decided", None), ("size only: order not decided", "O?")),
            (("met", "met", "behind"), ("size and order", "O+")), (("met", "met", "level"), ("size and order", "O+")),
            (("met", "met", "not decided"), ("size and order", "O+")), (("met", "met", "could not be tested"), ("size and order", "O+")),
            (("met", "met", "not read"), ("size and order", "O+")),                 # the row of PL-62: the T3 words are withdrawn
            (("met", "met", "ahead"), ("met in full", "O+"))]
    assert tuple(rows) == S.WORD_TABLE
    for (t1, t2, t3), (w, c) in rows:
        assert S.word_and_class(t1, t2, t3)[:2] == (w, c)
    for five in itertools.product(("met", "not met"), repeat=5):                 # T2 over five
        assert S.decide_over_five([v == "met" for v in five]) in ("met", "not met", "not decided")
    for five in itertools.product(("ahead", "level", "behind"), repeat=5):       # T3 over five
        w = S.t3_of_form(five)
        assert w == (five[0] if len(set(five)) == 1 else "not decided")
    assert S.t3_of_form(["ahead"] * 5, withdrawn=True) == "not read"
    # PL-62: the fragment of the withdrawn words is printed "when a fit could be made"; with no fitted orbit T3 could not be tested
    assert S.t3_of_form([None] * 5, testable=False, withdrawn=True) == "could not be tested"
    assert S.t3_of_form([None] * 5, withdrawn=True) == "not read"                # no T3 word in any evaluation, "level" included


def _fake_form(t1, t2, t3, five_pct=False):
    """A block as r4_stats.form_bars writes it, with the given outcomes (made-up numbers)."""
    o = {"met": ["met"] * 5, "not met": ["not met"] * 5, "uninformative": ["split", "met", "met", "met", "met"],
         "not decided": ["met", "met", "not met", "met", "met"]}[t1]
    m = {"met": (0.1, 0.1), "not met": (0.4, 0.5), "uninformative": (-math.inf, 0.1), "not decided": (0.248, 0.248)}[t1]
    ev1 = [{"m_low": m[0], "m_high": m[1], "outcome": v, "five_percent_rule": five_pct, "without_a_finite_radius": 5,
            "five_percent_denominator": 64} for v in o]
    T1 = {"evaluations": ev1, "word": t1, "side": "strict", "factor": 10 ** 0.4, "factor_is_a_lower_limit": m[0] != m[1],
          "censored_deciding_radii": 0 if m[0] == m[1] else 3}
    T2 = {"word": t2, "reason": "narrow" if t2 == "could not be tested" else None, "spread": 0.31, "n_inside": 60,
          "evaluations": [{"difference": 0.05, "half_width_log10_rho50_over_x": 0.2}] * 5, "lowest": 0.01, "highest": 0.06,
          "within_0.03_of_the_bar": True, "evaluation_of_the_reason": None}
    T3 = {"word": t3, "band": 0.04, "evaluations": [{"difference": 0.045}] * 5, "lowest": 0.02, "highest": 0.05}
    w, c, t = S.word_and_class(t1, t2, t3)
    return {"T1": T1, "T2": T2, "T3": T3, "word": w, "class": c, "t3_with_the_word": t}


def test_every_combination_gives_exactly_one_sentence():
    """For every combination of T1, T2 and T3 the fragments of a form are one text that begins
    with exactly one size fragment and stops where the level stops."""
    size_starts = ("had the registered size", "did not have the registered size", "has no decided size bar",
                   "counts as not having the registered size", "gave no reading")
    seen = set()
    for t1, t2, t3 in itertools.product(T1_WORDS, T2_WORDS, T3_WORDS):
        for five in ((False, True) if t1 == "not met" else (False,)):
            fb = _fake_form(t1, t2, t3, five)
            txt = T.form_fragments(fb, {"radii_inside_the_ladder": 1})
            assert sum(txt.startswith(s) for s in size_starts) == 1
            n_order = sum(k in txt for k in ("met the order bar", "did not meet the order bar", "order could not be tested", "the order bar was not decided"))
            n_label = sum(k in txt for k in ("it met its three registered bars", "It is not shown that this form adds", "could not be made",
                                              "are withdrawn for this set"))
            assert n_order == (1 if t1 == "met" else 0)
            assert n_label == (1 if (t1 == "met" and t2 == "met") else 0)
            assert "{" not in txt and "}" not in txt
            seen.add(txt)
    assert len(seen) == 3 + 1 + 3 + 6       # T1 not met (two fragments), not decided, uninformative; T2 three; T3 six
    fb = _fake_form("met", "met", "ahead")
    assert T.form_fragments(fb, {}) == ("had the registered size (median x +0.100; bar: abs at most 0.25) and met the order bar (difference to the best "
                                         "single radius in the share of near pairs right +0.050; bar: at least +0.03); it was right on more near pairs "
                                         "than a fit of the measured radii of the set on its parameters, made without the scored orbit (difference "
                                         "+0.045; bar: at least +0.04): it met its three registered bars")
    fb = _fake_form("not met", "met", "ahead")
    assert T.form_fragments(fb, {}) == ("did not have the registered size: median x between +0.400 and +0.500; at the median the predicted radius was "
                                         "too strict by a factor at least 2.51 (bar: at most 1.78)")
    fb = _fake_form("not decided", "met", "ahead")
    assert T.form_fragments(fb, {}) == ("has no decided size bar (median x +0.248 in evaluation 1; the five evaluations read met, met, not met, met, "
                                         "met); no level is given")
    s1 = {"p_lo": 0.31, "p_hi": 0.66, "sd": 0.021}
    assert "within 0.03 of the bar; in simulation S1, sets of this size drawn from stand-in families whose own difference lay between 0.00 and +0.06 met the bar in 0.31 to 0.66 of the samples; standard deviation" in T.order_fragment(_fake_form("met", "met", "level")["T2"], s1)
    assert "no stand-in family of simulation S1 had a difference this close to the bar" in T.order_fragment(_fake_form("met", "not met", "level")["T2"], {"p_lo": None, "sd": None})


def _undecided_T2(differences, window):
    """A T2 block that is "not decided" (made-up numbers), as r4_stats.form_bars writes it."""
    T2 = dict(_fake_form("met", "not decided", "level")["T2"])
    T2.update({"evaluations": [{"difference": d, "half_width_log10_rho50_over_x": 0.2} for d in differences],
               "lowest": min(differences), "highest": max(differences), "within_0.03_of_the_bar": window})
    return T2


S1_SD = "standard deviation of the difference in simulation S1 at this size "
S1_IN = ("within 0.03 of the bar; in simulation S1, sets of this size drawn from stand-in families whose own difference lay between 0.00 and "
         "+0.06 met the bar in ")
S1_NONE = "within 0.03 of the bar; no stand-in family of simulation S1 had a difference this close to the bar"


def test_an_order_bar_that_is_not_decided_carries_the_texts_of_simulation_S1():
    """LOGBOOK.md entry 33, decision 2 (finding D1 of notes/21_round4_lock_vs_pipeline.md). Lock
    section 11, row S1: "The T2 sentence carries 'within 0.03 of the bar; ...'" (read on evaluation
    1) and "Every T2 sentence of the first form carries the standard deviation of the difference
    in simulation S1 at the size of the set". Up to r4_sentences 1.2 the fragment "not decided"
    carried neither."""
    lock = LOCK_FILE.read_text()
    assert S1_IN + "{p_lo} to {p_hi} of the samples" in lock and S1_NONE in lock and S1_NONE == T.LOCK["S1_window_none"]
    head = "; the order bar was not decided within the recomputation tolerance ("
    s1 = {"p_lo": 0.0, "p_hi": 0.35675, "sd": 0.04586042613437784}
    inside = _undecided_T2([0.031, 0.031, 0.029, 0.031, 0.031], True)
    outside = _undecided_T2([0.07, 0.02, 0.07, 0.07, 0.07], False)
    # case 1: not decided, inside the window of evaluation 1: the clause with the two shares, then the standard deviation
    assert T.order_fragment(inside, s1) == (head + "+0.031 in evaluation 1; +0.029 to +0.031 over the five evaluations; " + S1_IN
                                            + "0.00 to 0.36 of the samples; " + S1_SD + "0.046), and the level stops here")
    # case 2: not decided, outside the window: no clause, and the standard deviation, which every T2 sentence of the first form carries
    assert T.order_fragment(outside, s1) == (head + "+0.070 in evaluation 1; +0.020 to +0.070 over the five evaluations; " + S1_SD
                                             + "0.046), and the level stops here")
    # case 3: simulation S1 holds no stand-in family in the window (p_lo and p_hi null in the config): the second text of the lock
    none = {"p_lo": None, "p_hi": None, "sd": 0.06}
    assert T.order_fragment(inside, none) == (head + "+0.031 in evaluation 1; +0.029 to +0.031 over the five evaluations; " + S1_NONE + "; "
                                              + S1_SD + "0.060), and the level stops here")
    assert T.order_fragment(outside, none) == (head + "+0.070 in evaluation 1; +0.020 to +0.070 over the five evaluations; " + S1_SD
                                               + "0.060), and the level stops here")
    # without a figure of S1 (a set that carries none; a rehearsal config without the entry) the fragment is that of the lock alone
    for no_figures in (None, {}):
        assert T.order_fragment(inside, no_figures) == T.fill(T.LOCK["order_not_decided"], {"{values}": "+0.031 in evaluation 1; +0.029 to +0.031 over the five evaluations"})
    # the fragment is the template of the lock with its one slot filled, in every case
    pre, post = T.LOCK["order_not_decided"].split("{values}")
    for blk, fig in ((inside, s1), (outside, s1), (inside, none), (outside, none), (inside, None)):
        txt = T.order_fragment(blk, fig)
        assert txt.startswith(pre) and txt.endswith(post) and "{" not in txt and "}" not in txt and txt.count("within 0.03 of the bar") <= 1
    # the three fragments of the first form carry the same texts of S1 under the same condition
    for window in (True, False):
        for fig in (s1, none, {"p_lo": 0.3, "p_hi": 0.6, "sd": None}):
            tails = set()
            for word, key in (("met", "order_met"), ("not met", "order_missed"), ("not decided", "order_not_decided")):
                blk = _undecided_T2([0.031, 0.031, 0.029, 0.031, 0.031], window)
                blk["word"] = word
                with_s1, without = T.order_fragment(blk, fig), T.order_fragment(blk, None)
                cut = len(without) - len(T.LOCK[key].split("}")[-1])           # where the brackets of the fragment close
                assert with_s1[:cut] == without[:cut] and with_s1.endswith(without[cut:])
                tails.add(with_s1[cut:len(with_s1) - len(without[cut:])])
            assert len(tails) == 1 and tails == {T.s1_texts(blk, fig)}
            tail = tails.pop()
            assert ("within 0.03 of the bar" in tail) == window and (S1_SD in tail) == (fig["sd"] is not None)
    # the fragments "met" and "did not meet" read as they did in r4_sentences 1.2
    blk = _undecided_T2([0.04, 0.04, 0.04, 0.04, 0.04], True)
    blk["word"] = "met"
    assert T.order_fragment(blk, s1) == (" and met the order bar (difference to the best single radius in the share of near pairs right +0.040; bar: at "
                                         "least +0.03; " + S1_IN + "0.00 to 0.36 of the samples; " + S1_SD + "0.046)")
    blk = _undecided_T2([0.02, 0.02, 0.02, 0.02, 0.02], True)
    blk["word"] = "not met"
    assert T.order_fragment(blk, s1) == (" and did not meet the order bar (difference to the best single radius in the share of near pairs right +0.020; "
                                         "bar: at least +0.03; " + S1_IN + "0.00 to 0.36 of the samples; " + S1_SD + "0.046)")
    # a T2 that could not be tested is no sentence of the first form and carries neither text
    assert "simulation S1" not in T.order_fragment(_fake_form("met", "could not be tested", "level")["T2"], s1)


def test_the_texts_of_S1_in_the_set_sentence_of_an_undecided_order_bar():
    """The same through analyse_set on made-up tables, with the made-up figures of simulation S1
    (64 orbits: shares 0.30 to 0.60, standard deviation 0.05; 48 orbits: no stand-in family in
    the window, standard deviation 0.06). The window is read on evaluation 1 by r4_stats."""
    cfg = with_made_up_figures(made_up_config())
    head = "the order bar was not decided within the recomputation tolerance ("
    in_window = dict(family="smooth", R=noisy(0.3), second={"R": perfect, "V": perfect})       # evaluation 1 below the bar, evaluation 2 above it
    # (a) inside the window, 64 deciding orbits
    res = analysed("N2", None, cfg=cfg, **in_window)
    for f in "RV":
        t2 = res["forms"][f]["T2"]
        e1 = t2["evaluations"][0]
        assert t2["word"] == "not decided" and t2["within_0.03_of_the_bar"] is True
        assert 0 <= e1["difference"] <= 0.06 and not e1["met"] and S.t2_clause_window(e1["right_form"], e1["right_C0"], e1["near_pairs"])
        frag = res["forms"][f]["fragments"]
        assert frag.endswith("; " + S1_IN + "0.30 to 0.60 of the samples; " + S1_SD + "0.050), and the level stops here") and head in frag
        assert frag == T.form_fragments(res["forms"][f], res.get("opponent"), {"sd": 0.05, "p_lo": 0.3, "p_hi": 0.6}, "made-up clause of simulation S2")
        assert frag in res["sentences"]["set"]
    assert res["absent_clauses"] == [] and res["sentences"]["set"].count("within 0.03 of the bar") == 2
    # (b) outside the window (evaluation 1 far above the bar, evaluation 2 below it): the standard deviation and no clause
    res = analysed("N2", "size only: order not decided", cfg=cfg)
    for f in "RV":
        t2 = res["forms"][f]["T2"]
        assert t2["word"] == "not decided" and t2["within_0.03_of_the_bar"] is False and t2["evaluations"][0]["difference"] > 0.06
        assert res["forms"][f]["fragments"].endswith(" over the five evaluations; " + S1_SD + "0.050), and the level stops here")
    assert "within 0.03 of the bar" not in res["sentences"]["set"] and res["sentences"]["set"].count(S1_SD + "0.050") == 2
    # (c) a set of 48 deciding orbits (N3 after cut 5), for which the made-up config says that S1 holds no stand-in family in the window
    cfg48 = with_made_up_figures(made_up_config(cuts=(5,)))
    # p_lo and p_hi both null is how the config says it, and the check of a test config accepts that entry
    assert A.simulation_entries_problems(cfg48, {"sets": {"N3": {"plays": "N3", "run": True, "quota": {"deciding": 48}}}}) == []
    res = analysed("N3", None, cfg=cfg48, quota=48, n=48, family="smooth", R=noisy(0.28), second={"R": perfect, "V": perfect})
    for f in "RV":
        t2 = res["forms"][f]["T2"]
        assert t2["word"] == "not decided" and t2["within_0.03_of_the_bar"] is True and t2["evaluations"][0]["near_pairs"] > 0
        frag = res["forms"][f]["fragments"]
        assert frag.endswith(" over the five evaluations; " + S1_NONE + "; " + S1_SD + "0.060), and the level stops here")
        assert "met the bar in" not in frag and frag in res["sentences"]["set"]
    assert res["absent_clauses"] == []
    # (d) the same set with a difference of evaluation 1 below 0: outside the window on its lower side, the standard deviation alone
    res = analysed("N3", None, cfg=cfg48, quota=48, n=48, **in_window)
    for f in "RV":
        t2 = res["forms"][f]["T2"]
        assert t2["word"] == "not decided" and t2["within_0.03_of_the_bar"] is False and t2["evaluations"][0]["difference"] < 0
        assert res["forms"][f]["fragments"].endswith(" over the five evaluations; " + S1_SD + "0.060), and the level stops here")
    assert "within 0.03 of the bar" not in res["sentences"]["set"]
    # the figures and the bar are untouched by the texts: with and without the figures of S1 every number of the forms is equal
    plain = analysed("N2", None, cfg=made_up_config(), **in_window)
    with_figures = analysed("N2", None, cfg=cfg, **in_window)
    for f in "RV":
        a, b = dict(plain["forms"][f]), dict(with_figures["forms"][f])
        fa, fb = a.pop("fragments"), b.pop("fragments")
        assert json.dumps(a, sort_keys=True) == json.dumps(b, sort_keys=True)
        assert fa.endswith(" over the five evaluations), and the level stops here") and fb.startswith(fa[:-len("), and the level stops here")])


# ---------------------------------------------------------------------------------------------
# every row of the word table from a made-up table
# ---------------------------------------------------------------------------------------------
@pytest.mark.parametrize("scenario,word,cls,t3", [
    ("size not decided", "size not decided", "out", None),
    ("not met", "not met", "X", None),
    ("size only: order tested and missed", "size only: order tested and missed", "O-", None),
    ("size only: order could not be tested", "size only: order could not be tested", "O?", None),
    ("size only: order not decided", "size only: order not decided", "O?", None),
    ("size and order, behind", "size and order", "O+", "behind"),
    ("size and order, level", "size and order", "O+", "level"),
    ("size and order, not decided", "size and order", "O+", "not decided"),
    ("met in full", "met in full", "O+", None),
])
@pytest.mark.parametrize("plays", ["N1", "N2", "N3"])
def test_word_table_rows_from_made_up_tables(plays, scenario, word, cls, t3):
    res = analysed(plays, scenario)
    for f in "RV":
        fb = res["forms"][f]
        assert (fb["word"], fb["class"], fb["t3_with_the_word"]) == (word, cls, t3), (fb["T1"]["word"], fb["T2"]["word"], (fb["T3"] or {}).get("word"))
    s = res["sentences"]["set"]
    assert s.startswith(f"Set {plays} ({T.STATUS_CLAUSE[plays]}): on 64 in-scope orbits measured after the freeze, over 2,000 periods. Form R, the round-3 form on the text-fixed cloud, ")
    assert " Form V, the form changed in hindsight on the outcomes of round 3, " in s and "{" not in s
    assert s.endswith("it enters no statement about families that played no part in building the rule.") == (plays == "N3")
    key = {"size not decided": "no level is given", "not met": "did not have the registered size",
           "size only: order tested and missed": "and did not meet the order bar",
           "size only: order could not be tested": "order could not be tested, which is not a miss of the order bar",
           "size only: order not decided": "the order bar was not decided within the recomputation tolerance",
           "size and order, behind": "it was behind (difference", "size and order, level": "it was level (difference",
           "size and order, not decided": "it was not decided within the recomputation tolerance (difference",
           "met in full": "it met its three registered bars"}[scenario]
    assert s.count(key) == 2


def test_word_table_row_with_no_fitted_orbit():
    """The row 'met | met | could not be tested' cannot come from a table: T2 is met only with at
    least two radii inside the ladder, and then every scored orbit has a fitted orbit. The row is
    reached through the functions alone."""
    assert S.word_and_class("met", "met", "could not be tested") == ("size and order", "O+", "could not be tested")
    fb = _fake_form("met", "met", "could not be tested")
    assert T.form_fragments(fb, {"radii_inside_the_ladder": 1}).endswith("; a fit of the measured radii of the set on its parameters could not be made (1 radii inside the ladder)")
    assert T.slot_w("size and order", "could not be tested") == "size and order, not tested"


def test_uninformative_sets_from_made_up_tables():
    res = analysed("N1", "uninformative, condition 1")
    assert res["uninformative"]["condition_1"] and res["forms"]["R"]["class"] == "out" and res["forms"]["V"]["word"] == "uninformative"
    assert res["sentences"]["set"] == ("Set N1 is uninformative (fewer than 40 deciding orbits were scored: 34); no statement about co-orbital horseshoe "
                                       "orbits of one heavy and two light bodies is made.")
    assert len(res["counts"]["technical_failure_ids"]) == 30
    res = analysed("N2", "uninformative, condition 2")
    assert not res["uninformative"]["condition_1"] and res["uninformative"]["condition_2"]
    assert "more than 10 % of the deciding orbits were technical failures: 8 of 64" in res["sentences"]["set"]
    res = analysed("N1", "uninformative, condition 3")
    assert res["uninformative"]["condition_3"] == {"R": True, "V": True} and res["forms"]["R"]["class"] == "out"
    assert res["sentences"]["set"].startswith("Set N1 is uninformative (its size bar was split between the low and the high median)")
    # for one form only: the fragment inside the set sentence
    res = analysed("N1", "uninformative, condition 3", V=lambda r50, z, i: np.where(np.arange(len(r50)) < 40, 10 * LADDER[0], r50))
    assert res["uninformative"]["condition_3"] == {"R": True, "V": False}
    assert res["forms"]["R"]["class"] == "out" and res["forms"]["V"]["word"] == "not met" and res["forms"]["V"]["T1"]["side"] == "generous"
    assert ("Form R, the round-3 form on the text-fixed cloud, gave no reading: with the radii outside the ladder entered as bounds its median x lay "
            "between minus infinity and ") in res["sentences"]["set"]
    assert "which does not decide the size bar; the set is uninformative for this form. Form V" in res["sentences"]["set"]
    # the 5 % rule comes first: abstentions never make a set uninformative
    res = analysed("N1", None, family="smooth", R=abstain(4))
    assert res["forms"]["R"]["word"] == "not met" and res["forms"]["R"]["class"] == "X"
    assert "counts as not having the registered size: the form gave no radius for 4 of 64 deciding orbits" in res["sentences"]["set"]
    res = analysed("N1", None, family="smooth", R=abstain(3), n_failed_predictions=1)
    assert res["forms"]["R"]["T1"]["evaluations"][0]["five_percent_rule"] is True
    res = analysed("N1", None, family="smooth", R=abstain(3))
    assert res["forms"]["R"]["T1"]["evaluations"][0]["five_percent_rule"] is False and res["forms"]["R"]["T1"]["word"] == "met"
    assert any("gave no radius for 3 of the 64 deciding scored orbits" in c for c in res["sentences"]["appended_clauses"])


def test_set_cut_to_48():
    res = analysed("N3", "met in full", n=48, quota=48)
    assert res["uninformative"]["numbers"]["limit"] == 30 and res["forms"]["R"]["class"] == "O+"
    res = analysed("N3", None, n=48, quota=48, family="hidden", R=perfect, incomplete=4)       # 44 scored, 4 of 48 failed: 40 > 48 is false
    assert not res["uninformative"]["condition_1"] and not res["uninformative"]["condition_2"]
    res = analysed("N3", None, n=48, quota=48, family="hidden", R=perfect, incomplete=19)
    assert res["uninformative"]["condition_1"] and "fewer than 30 deciding orbits were scored: 29" in res["sentences"]["set"]


def test_withdrawn_words_and_band():
    cfg = made_up_config(withdrawn=True)
    res = analysed("N1", "met in full", cfg=cfg)
    fb = res["forms"]["R"]
    assert fb["word"] == "size and order" and fb["class"] == "O+" and fb["T3"]["word"] == "not read" and fb["t3_with_the_word"] == "not read"
    assert "three registered bars" not in res["sentences"]["set"]
    # the fragment of lock section 6 (PL-62), with the difference of evaluation 1 in the slot {d3}
    d3 = T.num(fb["T3"]["evaluations"][0]["difference"], sign=True)
    assert all(e["word"] is None for e in fb["T3"]["evaluations"])               # no T3 word is formed in any evaluation
    assert ("; against a fit of the measured radii of the set on its parameters, made without the scored orbit, the difference in the share of near "
            f"pairs right was {d3}; the words 'ahead', 'level' and 'behind' are not read on this set, because no registered band met the rule of "
            "simulation S3. It is not shown that this form adds to what the parameters of this family tell. The form had none of those measured radii; "
            "the fit had all but one.") in res["sentences"]["set"]
    assert T.slot_t("not read") == "not read" and "t3_withdrawn" not in T.OWN
    wide = analysed("N1", "size and order, behind", cfg=made_up_config(band=0.08))
    d = wide["forms"]["R"]["T3"]["evaluations"][0]["difference"]
    assert wide["forms"]["R"]["T3"]["band"] == 0.08 and wide["forms"]["R"]["T3"]["word"] == ("behind" if d <= -0.08 else "level")
    cfg = made_up_config()
    cfg["sets"]["N1"]["t3"]["band"] = None
    cfg["sets"]["N1"]["t3"]["words_ahead_and_behind_withdrawn"] = None
    with pytest.raises(SystemExit, match="entry 27, decision 1"):
        A.analyse_set(cfg, "N1", *build_set("N1"))
    cfg["sets"]["N1"]["t3"].update({"band": 0.07, "words_ahead_and_behind_withdrawn": False})
    with pytest.raises(SystemExit, match="is none of"):
        A.analyse_set(cfg, "N1", *build_set("N1"))


def test_cap_clause_and_flags():
    res = analysed("N1", "met in full")
    assert res["forms"]["R"]["cap_binds_orbits"] == 22 and res["forms"]["R"]["cap_clause"] is False
    assert T.LOCK["cap_clause"] not in res["sentences"]["set"]
    pred, table, curves, sel = build_set("N1", family="hidden", R=perfect)
    pred["cap_binds_R"] = "1"
    table["cap_binds_R"] = "1"
    res = A.jsonable(A.analyse_set(made_up_config(), "N1", pred, table, curves, sel))
    assert res["forms"]["R"]["cap_clause"] and not res["forms"]["V"]["cap_clause"]
    assert res["sentences"]["set"].count(T.LOCK["cap_clause"]) == 1
    assert res["sentences"]["set"].index(T.LOCK["cap_clause"]) < res["sentences"]["set"].index("Form V,")
    assert res["counts"]["flags"]["tail"] == 4 and res["counts"]["flags"]["large displacement (form R)"] == 4
    assert res["same_radius_on_every_deciding_orbit"] is True
    assert any("the two forms gave the same radius on every deciding orbit" in c for c in res["sentences"]["appended_clauses"])
    # single orbits beyond T_text are flags; more than 5 % of the selected orbits is a deviation
    res = analysed("N1", "size and order, not decided")
    assert res["counts"]["second_code"]["beyond_T_text"] == 64 and res["counts"]["second_code"]["more_than_5_percent_of_the_selected_orbits"]
    assert any("the text did not fix the prediction within the registered tolerance" in c for c in res["sentences"]["appended_clauses"])
    assert analysed("N1", "met in full")["counts"]["second_code"]["beyond_T_text"] == 0


# ---------------------------------------------------------------------------------------------
# K and C
# ---------------------------------------------------------------------------------------------
def test_control_k_words_and_sentences():
    res = analysed("K", None, R=offset(0.02), V=offset(-0.03), n=32)
    assert res["control"]["R"]["word"] == "met" and res["control"]["V"]["word"] == "met"
    assert res["sentences"]["K"] == (f"Control K ({T.STATUS_CLAUSE['K']}): on 32 in-scope orbits, over 2,000 periods, the median x was +0.020 for form R "
                                     "and -0.030 for form V (bar: abs at most 0.20): control as expected for form R, as expected for form V.")
    res = analysed("K", None, R=offset(0.3), V=offset(0.198), n=32)
    assert res["control"]["R"]["word"] == "not met" and res["control"]["V"]["word"] == "not decided"
    assert res["sentences"]["K"].endswith("control not as expected for form R, not decided within the recomputation tolerance for form V.")
    assert any("simulation S5" in a for a in res["absent_clauses"])
    res = analysed("K", None, R=abstain(2), n=32)                     # 2 of 32: 40 > 32, the 5 % rule
    assert res["control"]["R"]["word"] == "not met" and res["control"]["R"]["evaluations"][0]["five_percent_rule"]
    res = analysed("K", None, R=perfect, n=32, incomplete=13)
    assert res["control"]["R"]["word"] == "uninformative" and res["sentences"]["K"].startswith("Set K is uninformative (fewer than 20 deciding orbits were scored: 19)")
    assert "forms" not in res and res["W"]["word"] == "met"
    # the clause that every set sentence of a form carries
    assert T.k_clause("met") is None
    assert T.k_clause("not met") == "the control set of the same run did not reproduce, for this form, the size found on development data, so that a fault of the round-4 pipeline cannot be excluded"
    assert T.k_clause("not decided") == T.k_clause("uninformative") == "the control set of the same run gave no decided reading for this form"
    con = conclusion(analysed("N1", "met in full"), analysed("N2", "not met"), k=analysed("K", None, R=offset(0.3), V=offset(0.198), n=32))
    s = con["sentences_of_the_sets"]["N1"]
    assert "it met its three registered bars; the control set of the same run did not reproduce, for this form, the size found on development data, so that a fault of the round-4 pipeline cannot be excluded. Form V" in s
    assert s.endswith("it met its three registered bars; the control set of the same run gave no decided reading for this form.")


def test_bar_c_words_and_sentences():
    res = analysed("U4", None, family="hidden", R=constant, V=perfect, n=32)
    assert res["C"]["word"] == "met" and res["sentences"]["C"].startswith(f"Control U4 ({T.STATUS_CLAUSE['U4']}): on 32 fresh in-scope orbits, over 2,000 periods, the share of near pairs on which form V was right, minus that of form R, was +0.")
    assert res["sentences"]["C"].endswith("(bar: at least +0.03): bar C met.")
    assert res["no_verdict"]["T1_T2_of_the_forms"]["R"]["T1"]["word"] == "met" and "forms" not in res
    res = analysed("U4", None, family="hidden", R=perfect, V=perfect, n=32)
    assert res["C"]["word"] == "not met" and res["C"]["evaluations"][0]["difference"] == 0.0 and res["sentences"]["C"].endswith("bar C not met.")
    res = analysed("U4", None, family="hidden", R=constant, V=perfect, second={"V": constant}, n=32)
    assert res["C"]["word"] == "not decided" and res["sentences"]["C"].endswith("bar C not decided within the recomputation tolerance.")


# ---------------------------------------------------------------------------------------------
# patterns, mark, combinations
# ---------------------------------------------------------------------------------------------
def test_pattern_of_every_pair_of_classes():
    want = {"A": {("O+", "O+")}, "D": {("X", "X")}}
    for c1, c2 in itertools.product(S.CLASSES, repeat=2):
        p = S.pattern_of(c1, c2)
        assert p in "ABCDEFG"
        lev = (c1 != "out") + (c2 != "out")
        if lev == 0:
            assert p == "G"
        elif lev == 1:
            assert p == "F"
        elif (c1, c2) in want["A"]:
            assert p == "A"
        elif (c1, c2) in want["D"]:
            assert p == "D"
        elif "X" in (c1, c2):
            assert p == "E"
        elif "O-" in (c1, c2):
            assert p == "B"
        else:
            assert p == "C" and "O?" in (c1, c2)
    assert sorted({S.pattern_of(a, b) for a, b in itertools.product(S.CLASSES, repeat=2)}) == list("ABCDEFG")


def test_mark_and_combination():
    no = {"N1": False, "N2": False}
    assert S.mark_of({"N1": "O+", "N2": "O+"}, no)["reached"] and S.mark_of({"N1": "O+", "N2": "O+"}, no)["sets"] == ["N1", "N2"]
    assert not S.mark_of({"N1": "O+", "N2": "O?"}, no)["reached"]
    assert not S.mark_of({"N1": "O+", "N2": "out"}, no)["reached"]               # out and not excused (condition 3, or size not decided)
    m = S.mark_of({"N1": "out", "N2": "O+"}, {"N1": True, "N2": False})
    assert m["reached"] and m["sets"] == ["N2"] and m["one_family_only"]
    assert not S.mark_of({"N1": "out", "N2": "out"}, {"N1": True, "N2": True})["reached"]     # at least one set must not be excused
    assert S.combination_of(True, True) == ("both", "V") and S.combination_of(False, True) == ("V only", "V")
    assert S.combination_of(True, False) == ("R only", "R") and S.combination_of(False, False) == ("neither", "none")


PATTERN_CASES = [
    # N1 scenario, N2 scenario, letter, a piece of the sentence
    ("met in full", "size and order, level", "A", "it was ahead on set N1 and level on set N2. Regions and ladders"),
    ("size and order, not decided", "size and order, behind", "A", "it was not decided on set N1 and behind on set N2."),
    ("size only: order tested and missed", "size only: order tested and missed", "B", "On N1 and N2 the order bar was tested and not met."),
    ("size only: order tested and missed", "met in full", "B", "On N1 the order bar was tested and not met; on N2 it was met."),
    ("size only: order could not be tested", "size only: order tested and missed", "B", "On N2 the order bar was tested and not met; on N1 it could not be tested."),
    ("size only: order tested and missed", "size only: order not decided", "B", "On N1 the order bar was tested and not met; on N2 it was not decided."),
    ("met in full", "size only: order could not be tested", "C", "The order bar was met on N1; on N2 order could not be tested. This is not a miss of the order bar."),
    ("size only: order not decided", "size only: order could not be tested", "C",
     "The order bar was met on neither set; on N1 order was not decided within the recomputation tolerance; on N2 order could not be tested. This is not a miss of the order bar."),
    ("not met", "not met", "D", "did the predicted radius of form R have the registered size. Form R did not transfer as a radius to these families."),
    ("not met", "size and order, behind", "E", "no summary is given: set N1: not met; set N2: size and order, behind."),
    ("not met", "size only: order could not be tested", "E", "set N1: not met; set N2: size only: order could not be tested."),
    ("met in full", "size not decided", "F", "N1, where it was given the word 'met in full'. Set N2 had no decided size bar; nothing is said about its family."),
    ("uninformative, condition 1", "size and order, level", "F",
     "N2, where it was given the word 'size and order, level'. Set N1 was uninformative (fewer than 40 deciding orbits were scored: 34); nothing is said"),
    (None, "not met", "F", "N2, where it was given the word 'not met'. Set N1 was not run because the criteria of the horseshoe gate were not met (criterion c: 9 of 768, fails from 8); nothing"),
    ("size not decided", "uninformative, condition 3", "G",
     "nothing is decided about families that played no part: set N1 had no decided size bar; set N2 was uninformative (its size bar was split between the low and the high median)."),
    (None, "uninformative, condition 2", "G",
     "set N1 was not run because the criteria of the horseshoe gate were not met (criterion c: 9 of 768, fails from 8); set N2 was uninformative (more than 10 % of the deciding orbits were technical failures: 8 of 64)."),
]


@pytest.mark.parametrize("s1,s2,letter,piece", PATTERN_CASES)
def test_pattern_rows_from_made_up_tables(s1, s2, letter, piece):
    con = conclusion(analysed("N1", s1) if s1 else None, analysed("N2", s2))
    for f in "RV":
        p = con["patterns"][f]
        assert p["letter"] == letter and p["name"] == S.PATTERN_NAMES[letter]
        assert piece.replace("form R", f"form {f}").replace("Form R", f"Form {f}") in p["sentence"], p["sentence"]
        assert "{" not in p["sentence"] and f"form {f}" in p["sentence"]
        if letter in "ABCD":
            assert T.BOTH in p["sentence"]
    assert con["combination"]["always_sentence"] == T.LOCK["two_forms"]


def test_every_pair_of_classes_gives_one_pattern_sentence():
    """All 25 pairs of classes, through made-up tables for the classes with a level and for the
    three reasons of a set without one."""
    out_variants = {"size": "size not decided", "uninformative": "uninformative, condition 3"}
    n = 0
    for c1, c2 in itertools.product(S.CLASSES, repeat=2):
        for v1 in (list(out_variants.values()) + [None] if c1 == "out" else [CLASS_SCENARIO[c1]]):
            for v2 in (list(out_variants.values()) if c2 == "out" else [CLASS_SCENARIO[c2]]):
                con = conclusion(analysed("N1", v1) if v1 else None, analysed("N2", v2))
                p = con["patterns"]["R"]
                assert p["letter"] == S.pattern_of(c1, c2) and p["classes"] == {"N1": c1, "N2": c2}
                assert p["sentence"].endswith(".") and "{" not in p["sentence"]
                assert con["combination"]["case"] in ("both", "neither")
                n += 1
    assert n == 16 + 4 * 3 + 4 * 2 + 3 * 2


def test_the_four_combination_sentences():
    def two(r, v, plays):
        return analysed(plays, None, family="hidden", R=r, V=v)
    con = conclusion(two(perfect, perfect, "N1"), two(perfect, perfect, "N2"))
    assert con["combination"]["case"] == "both" and con["named_rule"] == "V"
    assert con["combination"]["sentence"] == ("Both registered forms reached the registered mark for transfer on N1 and N2. By the rule fixed before the test "
                                              "the campaign names form V as its rule: it also repairs the development misfit on set U and has a stated reason. "
                                              "Form R is the only one of the two that was fixed before set U was measured.")
    con = conclusion(two(constant, perfect, "N1"), two(constant, perfect, "N2"))
    assert con["combination"]["case"] == "V only" and con["named_rule"] == "V" and con["patterns"]["R"]["letter"] == "B"
    assert con["combination"]["sentence"] == ("Form V reached the registered mark for transfer on N1 and N2; form R did not (pattern B, size on both, order missed). "
                                              "By the rule fixed before the test the campaign names form V as its rule. Form V was chosen in hindsight on the "
                                              "outcomes of round 3; this is its first prospective result.")
    con = conclusion(two(perfect, offset(0.5), "N1"), two(perfect, offset(0.5), "N2"))
    assert con["combination"]["case"] == "R only" and con["named_rule"] == "R"
    assert con["combination"]["sentence"] == ("Form R reached the registered mark for transfer on N1 and N2; form V did not (pattern D, no transfer). By the rule "
                                              "fixed before the test the campaign names form R as its rule. The two changes of form chosen in hindsight did not "
                                              "reach the mark on these families.")
    con = conclusion(two(constant, offset(0.5), "N1"), two(perfect, offset(0.5), "N2"))
    assert con["combination"]["case"] == "neither" and con["named_rule"] == "none"
    assert con["combination"]["sentence"] == ("Neither registered form reached the registered mark for transfer (pattern B, size on both, order missed; "
                                              "pattern D, no transfer). The campaign names no rule.")
    # MD-1: one set excused (the gate; condition 1 or 2), the other O+: "on one family only"
    con = conclusion(None, two(perfect, perfect, "N2"))
    assert con["patterns"]["V"]["letter"] == "F" and con["mark"]["V"]["reached"] and con["mark"]["V"]["one_family_only"]
    assert con["combination"]["sentence"].startswith("Both registered forms reached the registered mark for transfer on N2, on one family only. By the rule")
    con = conclusion(analysed("N1", "uninformative, condition 1"), two(constant, perfect, "N2"))
    assert con["combination"]["sentence"].startswith("Form V reached the registered mark for transfer on N2, on one family only; form R did not (pattern F, one set).")
    # a set that is out for a reason a form can influence is not excused: no mark
    con = conclusion(analysed("N1", "uninformative, condition 3"), two(perfect, perfect, "N2"))
    assert con["patterns"]["V"]["letter"] == "F" and not con["mark"]["V"]["reached"] and con["combination"]["case"] == "neither"
    con = conclusion(analysed("N1", "size not decided"), two(perfect, perfect, "N2"))
    assert not con["mark"]["R"]["reached"] and con["named_rule"] == "none"
    # N3 is in no pattern, whatever it gave
    assert set(con["patterns"]["R"]["classes"]) == {"N1", "N2"}


# ---------------------------------------------------------------------------------------------
# the horizon part
# ---------------------------------------------------------------------------------------------
def test_horizon_scored_change_and_h1():
    assert S.horizon_scored(True, True) and not S.horizon_scored(False, True) and not S.horizon_scored(True, False)
    assert S.horizon_change(0.1, [(0.09, 0), (0.08, 0)], 0.03, 0.3) == (pytest.approx(math.log10(0.8)), "value")
    # entry 27, decision 4: below the lowest planned rung at 8,000 or at 32,000 periods: the bound, counted as smaller
    assert S.horizon_change(0.1, [(0.09, 0), (0.01, -1)], 0.03, 0.3) == (pytest.approx(math.log10(0.3)), "bound_below")
    assert S.horizon_change(0.1, [(0.01, -1), (0.09, 0)], 0.03, 0.3)[1] == "bound_below"          # reading (ii): also when inside at the other
    assert S.horizon_change(0.1, [(0.09, 0), (0.9, 1)], 0.03, 0.3) == (pytest.approx(math.log10(3.0)), "bound_above")
    assert S.horizon_change(0.1, [(0.9, 1), (0.01, -1)], 0.03, 0.3)[1] == "bound_below"           # below decides before above
    assert S.horizon_change(0.1, [(0.01, -1)], 0.03, 0.3)[1] == "bound_below"                     # N1: the one horizon 8,000
    H = S.h1([-0.02, 0.0, 0.01, math.log10(0.3), math.log10(3.0)], ["value", "value", "value", "bound_below", "bound_above"])
    assert (H["n"], H["smaller"], H["equal"], H["larger"]) == (5, 2, 1, 2) and H["M"] == 0.0 and H["M_words"] is None and H["met"] is True
    assert H["entered_with_a_bound_below"] == 1 and H["entered_with_a_bound_above"] == 1 and H["changed_by_more_than_0.10_dex"] == 2
    # reading (v): an orbit entered as a bound counts as changed by more than 0.10 dex, whatever the size of its bound
    assert S.h1([-0.02, -0.03, 0.2], ["value", "bound_below", "value"])["changed_by_more_than_0.10_dex"] == 2
    # a loss can not leave the statistic by being large: three of five orbits below their rungs move the median
    H = S.h1([-0.01, -0.02, -0.4, -0.5, -0.6], ["value", "value", "bound_below", "bound_below", "bound_below"])
    assert H["M"] == -0.4 and H["M_words"] == "at most" and H["met"] is False
    # reading (vi): a median that rests on a bound below reads "beyond" whatever the value
    H = S.h1([-0.01, -0.02, 0.0], ["value", "bound_below", "value"])
    assert H["M"] == -0.01 and H["M_words"] is None and H["met"] is True
    H = S.h1([0.0, -0.02, -0.03], ["value", "bound_below", "value"])
    assert H["M"] == -0.02 and H["M_words"] == "at most" and H["met"] is False
    H = S.h1([0.0, -0.02, -0.03, -0.04], ["value", "value", "bound_below", "value"])            # an even count: either of the two middle values
    assert H["M"] == pytest.approx(-0.025) and H["M_words"] == "at most" and H["met"] is False
    H = S.h1([0.0, 0.3, -0.03], ["value", "bound_above", "value"])
    assert H["M_words"] is None and S.h1([0.0, 0.01, 0.3], ["value", "bound_above", "value"])["M_words"] == "at least"
    assert S.h1([0.0, -0.07, 0.3], ["value", "value", "bound_above"])["met"] is True
    H = S.h1([-0.02, -0.02, -0.5], ["value", "bound_below", "value"])                            # equal values in the middle: the harder reading
    assert H["M_words"] == "at most" and H["met"] is False
    assert S.h1([-0.05, -0.05, -0.05], ["value"] * 3)["met"] is True and S.h1([-0.0500001] * 3, ["value"] * 3)["met"] is False
    assert S.h1([], [])["met"] is None
    # reading (vi) as widened by PL-61. The made-up case of the lock: "the changes -0.10, -0.06, -0.04, a bound below of -0.02 and 0.00,
    # the first wording printed -0.04 and 'inside', and this wording prints 'at most -0.04' and 'beyond'"
    H = S.h1([-0.10, -0.06, -0.04, -0.02, 0.00], ["value", "value", "value", "bound_below", "value"])
    assert H["M"] == -0.04 and H["M_words"] == "at most" and H["met"] is False
    assert "The median change was at most -0.040 dex (a factor at most 0.91), beyond the registered limit of 0.05 dex" in T.h1_sentence(
        H, ["N2"], {"N2": (-0.04, 5, "at most")}, {"20 to 40": (float("nan"), 0, None), "more than 40": (-0.04, 5, "at most")})
    # a bound below that lies under the lower middle value leaves the median as it is
    H = S.h1([-0.10, -0.06, -0.04, -0.07, 0.00], ["value", "value", "value", "bound_below", "value"])
    assert H["M"] == -0.06 and H["M_words"] is None and H["met"] is False
    H = S.h1([-0.03, -0.02, -0.01, -0.5, 0.00], ["value", "value", "value", "bound_below", "value"])
    assert H["M"] == -0.02 and H["M_words"] is None and H["met"] is True
    # the mirror: a bound above that is not larger than the higher middle value: "at least", and the limit is read on the value
    H = S.h1([-0.5, 0.0, 0.1], ["bound_above", "value", "value"])
    assert H["M"] == 0.0 and H["M_words"] == "at least" and H["met"] is True
    H = S.h1([-0.5, -0.2, -0.1], ["bound_above", "value", "value"])
    assert H["M"] == -0.2 and H["M_words"] == "at least" and H["met"] is False
    # both hold: bounded on neither side; printed as it is with the words after "dex"; H1 reads "beyond" whatever the value
    H = S.h1([-0.3, 0.2, 0.0], ["bound_above", "bound_below", "value"])
    assert H["M"] == 0.0 and H["M_words"] == "neither side" and H["met"] is False
    txt = T.h1_sentence(H, ["N2"], {"N2": (0.0, 3, "neither side")}, {"20 to 40": (float("nan"), 0, None), "more than 40": (0.0, 3, "neither side")})
    assert ("The median change was +0.000 dex, which the orbits entered as bounds limit on neither side (a factor 1.00), beyond the registered limit "
            "of 0.05 dex: the radius read at 2,000 periods does not carry to 32,000 periods at the registered level.") in txt
    assert ("Median per set: N2 +0.000 dex, which the orbits entered as bounds limit on neither side (3 orbits); per band of turns of the slower "
            "rhythm: 20 to 40 turns no scored orbit, more than 40 turns +0.000 dex, which the orbits entered as bounds limit on neither side (3 orbits).") in txt
    assert T.h_n1_sentence(H).endswith("(1 below, counted as smaller; 1 above, counted as larger); median change +0.000 dex, which the orbits "
                                       "entered as bounds limit on neither side.")
    assert S.median_with_bounds([0.1, 0.1], ["bound_below", "bound_above"])[1] == "neither side"
    # the sentences
    H = S.h1([-0.01, -0.02, -0.4, -0.5, 0.6], ["value", "value", "bound_below", "bound_below", "bound_above"])
    grp = {"N2": (-0.02, 3, None), "N3": (-0.45, 2, "at most")}
    band = {"20 to 40": (float("nan"), 0, None), "more than 40": (-0.02, 5, None)}
    txt = T.h1_sentence(H, ["N2", "N3"], grp, band)
    assert txt == ("Horizon, size: for 5 in-scope orbits of N2 and N3, followed with the same neighbours for 32,000 periods (16 times the registered horizon), "
                   "the measured radius at 32,000 periods was smaller than at 2,000 periods for 4, equal for 0 and larger for 1; in these counts 3 orbits whose "
                   "radius left the planned rungs at 8,000 or at 32,000 periods entered as bounds: 2 below the lowest planned rung, counted as smaller, each "
                   "with the change to that rung, which is the least that such an orbit lost; 1 above the top planned rung, counted as larger, each with the "
                   "change to that rung. The median change was -0.020 dex (a factor 0.95), inside the registered limit of 0.05 dex. 3 of 5 of the orbits changed "
                   "by more than 0.10 dex, the orbits entered as bounds among them. Median per set: N2 -0.020 dex (3 orbits), N3 at most -0.450 dex (2 orbits); "
                   "per band of turns of the slower rhythm: 20 to 40 turns no scored orbit, more than 40 turns -0.020 dex (5 orbits). Label v2 becomes stricter as "
                   "the horizon grows, because its chaos indicator has more time to cross its limit; a smaller radius at a longer horizon mixes a change of the "
                   "motion with a change of what the indicator can detect.")
    H = S.h1([-0.01, -0.3, -0.4], ["value", "bound_below", "value"])
    txt = T.h1_sentence(H, ["N2"], {"N2": (-0.3, 3, "at most")}, band)
    assert "The median change was at most -0.300 dex (a factor at most 0.50), beyond the registered limit of 0.05 dex: the radius read at 2,000 periods does not carry to 32,000 periods at the registered level. 2 of 3 of the orbits" in txt
    H = S.h1([-0.01, 0.0, -0.2], ["value"] * 3)
    txt = T.h1_sentence(H, ["N3"], {"N3": (-0.01, 3, None)}, band)
    assert "equal for 1 and larger for 0; no orbit left its planned rungs. The median change was -0.010 dex (a factor 0.98), inside the registered limit of 0.05 dex. 1 of 3 of the orbits changed by more than 0.10 dex. Median per set: N3 -0.010 dex (3 orbits);" in txt
    assert T.h_n1_sentence(H) == ("Horizon, set N1, to 8,000 periods only: of 3 orbits the measured radius at 8,000 periods was smaller than at 2,000 for 2, "
                                  "equal for 1 and larger for 0; no orbit left its planned rungs; median change -0.010 dex.")
    H = S.h1([-0.01, -0.3, 0.4], ["value", "bound_below", "bound_above"])
    assert T.h_n1_sentence(H) == ("Horizon, set N1, to 8,000 periods only: of 3 orbits the measured radius at 8,000 periods was smaller than at 2,000 for 2, "
                                  "equal for 0 and larger for 1; 2 of them left their planned rungs and entered as bounds (1 below, counted as smaller; 1 above, "
                                  "counted as larger); median change -0.010 dex.")


def test_h2_words_and_the_30_net_losses():
    rng = lambda: np.random.default_rng([20270111, 4])     # noqa: E731
    out = S.h2([1] * 29, [0] * 29, rng(), 500)
    assert out["word"] == "not read" and out["N1"] == 29
    assert T.h2_sentence(out) == "Horizon, trend: the net number of regular neighbours lost between 2,000 and 8,000 periods was 29, fewer than the 30 that the registered reading needs; no trend was read."
    out = S.h2([3] * 30, [1] * 30, rng(), 500)
    assert out["word"] == "shrinking" and out["q"] == pytest.approx(1 / 3) and out["interval"] == [pytest.approx(1 / 3)] * 2
    assert T.h2_sentence(out).endswith("(each step is a fourfold increase of the horizon; a loss that is constant per period would give a ratio of 4): the losses shrank over the horizons measured. They did not stop.")
    out = S.h2([3] * 30, [0] * 30, rng(), 500)
    assert out["word"] == "shrinking" and T.h2_sentence(out).endswith("the losses shrank over the horizons measured. None was lost in the last step.")
    out = S.h2([2] * 30, [2] * 30, rng(), 500)
    assert out["word"] == "not shrinking" and "the losses did not shrink over the horizons measured. The measurements give no ground for a statement about horizons longer than 32,000 periods." in T.h2_sentence(out)
    a = [0] * 20 + [6] * 10
    b = [0] * 10 + [5] * 10 + [0] * 10
    out = S.h2(a, b, rng(), 2000)
    assert out["word"] == "not decided" and out["interval"][0] < 1 < out["interval"][1]
    assert "the interval holds 1, and whether the losses shrink was not decided." in T.h2_sentence(out)
    # a resample whose first step has a net loss of 0 or less counts as plus infinity
    out = S.h2([40] + [0] * 5, [1] + [0] * 5, rng(), 2000)
    assert out["resamples_with_a_first_step_of_0_or_less"] > 50 and out["interval"][1] == math.inf and out["word"] == "not decided"
    assert "plus infinity" in T.h2_sentence(out)
    assert S.percentile_interval([1.0, np.inf, np.inf, np.inf]) == [math.inf, math.inf]
    assert S.percentile_interval([1.0] * 39 + [np.inf]) == [1.0, math.inf] and S.percentile_interval([np.nan]) == [None, None]


def test_h3_and_conditions():
    assert S.h3([1, 1, 0, 1], [0, 1, 0, 0], [0.05, 0.05, 0.05, 0.06], [0.1, 0.1, 0.1, 0.1]) == (2, 1)
    assert S.horizon_conditions(24, 18, 0, 0, 100, 2, 0) == ""            # 72 < 72 false; L = 0; 100 > 100 false
    assert S.horizon_conditions(24, 17, 0, 0, 100, 2, 0) == "a"
    assert S.horizon_conditions(24, 18, 40, 2, 100, 2, 0) == ""           # 40 > 40 false
    assert S.horizon_conditions(24, 18, 40, 3, 100, 3, 1) == "bcd"
    assert S.horizon_conditions(24, 18, 0, 0, 0, 0, 0) == ""


def _horizon_files(folder, name, pred, ladder, n_orbits=24, final=32000, lose=0, below=0, above=0, incomplete=0, energy=0, differ=0,
                   horizons=(2000, 4000, 8000, 16000, 32000), censored=0):
    """Made-up horizon files of one set (formats of INTERFACE.md 5.6)."""
    lad = np.asarray(ladder, float)
    ids = list(pred["orbit_id"][:n_orbits])
    hrows, nrows, crows, plan = [], [], [], []
    p_r, p_v = pd.to_numeric(pred["P_R"]).to_numpy(), pd.to_numeric(pred["P_V"]).to_numpy()
    for i, oid in enumerate(ids):
        if i < censored:
            plan.append({"id": oid, "rank": i, "planned": False, "why_no_plan": "censored", "rungs": []})
            hrows.append({"set": name, "orbit_id": oid, "rank": i, "planned": 0, "complete_long": 0, "turns_band": "more than 40"})
            continue
        j0 = 5 + i % 3
        rungs = list(range(j0 - 2, j0 + 4))
        row = {"set": name, "orbit_id": oid, "rank": i, "planned": 1, "n_long_expected": 192, "n_long_found": 192,
               "complete_long": int(i >= censored + incomplete), "labels_2000_compared": 192, "labels_2000_differ": 0,
               "lowest_planned_rho": lad[rungs[0]], "top_planned_rho": lad[rungs[-1]], "n_rungs": 6,
               "turns_band": "20 to 40" if i % 4 == 0 else "more than 40", "P_R": p_r[i], "P_V": p_v[i]}
        kind = "below" if i < censored + incomplete + below else "above" if i < censored + incomplete + below + above else "normal"
        for h in horizons:
            late = h >= 8000
            k = np.array([32, 32, 24, 8, 0, 0])
            if kind == "below" and late:
                k = np.array([8, 4, 0, 0, 0, 0])
            elif kind == "above" and late:
                k = np.array([32, 32, 32, 32, 32, 20])
            elif h > 2000:
                k = k - np.array([0, 0, min(lose, 8) if h >= 8000 else 0, min(lose, 4) if h >= 32000 else 0, 0, 0])
            v, c = S.rho50_coded(lad[rungs], k / 32.0)
            row[f"rho50_{h}"], row[f"rho50_code_{h}"] = v, c
            for a, j in enumerate(rungs):
                crows.append({"set": name, "orbit_id": oid, "which": "long", "horizon": h, "rho": lad[j], "rho_index": j, "n": 32, "n_regular_v2": int(k[a])})
            row[f"_k_{h}"] = k
        row["rho50_main"], row["code_main"] = row["rho50_2000"], 0
        for a, j in enumerate(rungs):
            for kk in range(32):
                reg = {h: int(kk < row[f"_k_{h}"][a]) for h in horizons}
                lost = reg[2000] == 1 and reg[final] == 0
                nrows.append({"set": name, "orbit_id": oid, "rho_index": j, "rho": lad[j], "k": kk, "status": "completed",
                              "regular_main_2000": reg[2000] if not (i == censored and a == 0 and kk < differ) else 1 - reg[2000],
                              **{f"regular_{h}": reg[h] for h in horizons}, "energy_err_final": 1e-12,
                              "energy_miss_final": int(lost and energy > 0 and (kk % 2 == 0)),
                              "rechecked": int(kk % 8 == 0), "regular_final_recheck": reg[final] if kk % 8 == 0 else ""})
        plan.append({"id": oid, "rank": i, "planned": True, "rungs": rungs})
        hrows.append({k: v for k, v in row.items() if not k.startswith("_k_")})
    folder.mkdir(parents=True, exist_ok=True)
    for fname, rows in (("horizon_table.csv", hrows), ("horizon_neighbours.csv", nrows), ("share_curves_long.csv", crows)):
        cols = []
        for r in rows:
            cols += [c for c in r if c not in cols]
        with open(folder / fname, "w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=cols)
            w.writeheader()
            for r in rows:
                w.writerow({c: _txt(r.get(c, "")) for c in cols})
    (folder / "horizon_plan.json").write_text(json.dumps({"what_this_is": WHAT, "set": name, "n_periods_long": final, "horizons": list(horizons), "orbits": plan}))


def write_run(root, cfg, sets, horizon=None, not_run=None, cost=None):
    """A made-up run folder: per set the four files that the analysis reads; the config."""
    root = pathlib.Path(root)
    root.mkdir(parents=True, exist_ok=True)
    cfg_path = root / "config_made_up.json"
    cfg_path.write_text(json.dumps(cfg, indent=1))
    for name, (pred, table, curves, sel) in sets.items():
        d = root / name
        d.mkdir(exist_ok=True)
        pred.to_csv(d / "predictions.csv", index=False)
        table.to_csv(d / "orbit_table.csv", index=False)
        curves.to_csv(d / "share_curves.csv", index=False)
        (d / "selection.json").write_text(json.dumps({"what_this_is": WHAT, **sel}, indent=1))
        if horizon and name in horizon:
            _horizon_files(d, name, pred, sel["ladder"]["rho_ladder"], **horizon[name])
    for name, why in (not_run or {}).items():
        (root / name).mkdir(exist_ok=True)
        (root / name / "not_run.json").write_text(json.dumps({"what_this_is": WHAT, "set": name, "why": why, "text": "made up"}))
    if cost:
        (root / "cost_after_main.json").write_text(json.dumps({"what_this_is": WHAT, **cost}))
    return cfg_path


def default_sets(**over):
    sets = {"K": build_set("K", R=offset(0.02), n=32), "U4": build_set("U4", family="hidden", R=constant, V=perfect, n=32),
            "N2": build_set("N2", family="hidden", R=perfect, n_hier=12), "N3": build_set("N3", family="smooth", R=perfect, n_unstable=16),
            "N1": build_set("N1", family="hidden", R=perfect)}
    sets.update(over)
    return sets


def run_all(root, cfg, sets, **kw):
    cfg_path = write_run(root, cfg, sets, **kw)
    for name in cfg["order_of_sets"]:
        assert A.main(["--config", str(cfg_path), "--set", name, "--root", str(root)]) == 0
    assert C.main(["--config", str(cfg_path), "--root", str(root)]) == 0
    return json.loads((pathlib.Path(root) / "r4_conclusion.json").read_text())


def test_a_whole_made_up_run_with_the_horizon_part(tmp_path, capsys):
    cfg = made_up_config()
    hz = {"N2": dict(lose=6, below=2, above=1), "N3": dict(lose=6), "N1": dict(n_orbits=8, final=8000, horizons=(2000, 4000, 8000), lose=2)}
    con = run_all(tmp_path, cfg, default_sets(), horizon=hz)
    out = capsys.readouterr().out
    assert "set N1: form R: met in full; form V: met in full" in out and "set K: form R: control as expected; form V: control as expected" in out
    assert out.strip().splitlines()[-1] == "conclusion: form R: pattern A; form V: pattern A; combination: both; named rule: V"
    assert con["what_this_is"] == WHAT and con["named_rule"] == "V"
    assert (tmp_path / "r4_conclusion.md").read_text().startswith(WHAT)
    assert json.loads((tmp_path / "N1" / "analysis" / "r4_analysis_N1.json").read_text())["what_this_is"] == WHAT
    h = con["horizon"]
    assert h["families_entering"] == ["N2", "N3"] and h["left_out"] == {}
    H1 = h["H1"]
    assert H1["n"] == 48 and H1["entered_with_a_bound_below"] == 2 and H1["entered_with_a_bound_above"] == 1
    assert H1["smaller"] == 47 and H1["larger"] == 1 and H1["equal"] == 0
    assert H1["sentence"].startswith("Horizon, size: for 48 in-scope orbits of N2 and N3, followed with the same neighbours for 32,000 periods (16 times the registered horizon), the measured radius at 32,000 periods was smaller than at 2,000 periods for 47, equal for 0 and larger for 1; in these counts 3 orbits whose radius left the planned rungs at 8,000 or at 32,000 periods entered as bounds: 2 below the lowest planned rung, counted as smaller, each with the change to that rung, which is the least that such an orbit lost; 1 above the top planned rung, counted as larger, each with the change to that rung. The median change was ")
    assert " of 48 of the orbits changed by more than 0.10 dex, the orbits entered as bounds among them. Median per set: N2 " in H1["sentence"]
    assert "Median per set: N2 " in H1["sentence"] and "per band of turns of the slower rhythm: 20 to 40 turns " in H1["sentence"] and "{" not in H1["sentence"]
    assert H1["sentence"].endswith("a smaller radius at a longer horizon mixes a change of the motion with a change of what the indicator can detect.")
    assert h["H2"]["word"] in ("shrinking", "not shrinking", "not decided") and h["H2"]["N1"] > 30
    assert h["H3"]["sentence"].startswith("Horizon, inner region: of ")
    assert h["N1"]["read"] and h["N1"]["sentence"].startswith("Horizon, set N1, to 8,000 periods only: of 8 orbits the measured radius at 8,000 periods was smaller than at 2,000 for 8, equal for 0 and larger for 0; no orbit left its planned rungs; median change -")
    assert h["sentences"][-1] == "Nothing was measured beyond 32,000 periods. No measurement of this campaign bears on all time."
    assert set(h["H4"]) == {"N2", "N3"} and set(h["H4"]["N2"]) >= {"2000", "32000"}
    # no sentence extrapolates
    text = (tmp_path / "r4_conclusion.md").read_text().lower()
    for bad in ("unlimited time", "forever", "extrapolat"):
        assert bad not in text.replace("an extrapolation within the construction of set u", "")


def test_horizon_conditions_leave_families_out(tmp_path):
    cfg = made_up_config()
    hz = {"N2": dict(lose=6, incomplete=7), "N3": dict(lose=6, energy=1, differ=1), "N1": dict(n_orbits=8, final=8000, horizons=(2000, 4000, 8000), incomplete=3)}
    con = run_all(tmp_path, cfg, default_sets(), horizon=hz)
    h = con["horizon"]
    assert h["families_entering"] == [] and h["left_out"] == {"N2": ["a"], "N3": ["b", "d"]}
    assert h["sentence"] == "Horizon: no family met the registered conditions (set N2: condition a; set N3: condition b, d); no horizon statistic is given."
    assert h["sentences"] == [h["sentence"], "Horizon, set N1, to 8,000 periods only: the registered conditions were not met (condition a); no reading is given.",
                              T.LOCK["H_always"]]
    assert "H1" not in h and "H2" not in h
    # one family enters; an orbit censored at 2,000 periods counts as planned and not scored
    con = run_all(tmp_path / "b", cfg, default_sets(), horizon={"N2": dict(lose=1, censored=6), "N3": dict(lose=6, incomplete=7)})
    h = con["horizon"]
    assert h["families_entering"] == ["N2"] and h["conditions"]["N2"]["scored"] == 18 and h["conditions"]["N2"]["planned"] == 24
    # (review, statistics lens) lock section 7: a family is "left out of H1 to H4, and named": a sentence names it
    assert h["left_out"] == {"N3": ["a"]} and h["left_out_sentence"] == "Horizon: left out of H1 to H4 by the registered conditions: set N3: condition a."
    assert h["sentences"][h["sentences"].index(h["H3"]["sentence"]) + 1] == h["left_out_sentence"] and h["sentences"][-1] == T.LOCK["H_always"]
    assert "H2_cut_3" in T.OWN and h["H2"]["cut_3_applied"] is False and T.OWN["H2_cut_3"] not in h["sentences"]
    assert "for 18 in-scope orbits of N2, followed" in h["H1"]["sentence"] and "larger for 0; no orbit left its planned rungs. The median change was" in h["H1"]["sentence"]
    assert h["H2"]["word"] == "not read" and h["N1"]["read"] is False       # no horizon files of N1: 0 of 8 scored


# cost_after_main.json as stage `cost` of r4_run.py writes it: one step before any cut of the second decision
# point (projection above the ceiling) and one step after each cut; {h} of the cut sentence is the projection
# at which the cut was applied
COST_WITH_CUT_3 = {"terms": {"projection": 227.9}, "ceiling_cpu_hours": 240.0,
                   "steps": [{"cuts_applied_after_the_main_runs": [], "horizon_first_n": {"N1": 0, "N2": 24, "N3": 24}, "terms": {"projection": 243.4}},
                             {"cuts_applied_after_the_main_runs": [3], "horizon_first_n": {"N1": 0, "N2": 16, "N3": 16}, "terms": {"projection": 227.9}}],
                   "cuts_applied_after_the_main_runs": [3], "horizon_first_n": {"N1": 0, "N2": 16, "N3": 16}, "cuts_applied_before_the_freeze": [1, 2]}


def test_sets_not_run_and_cuts(tmp_path):
    # the gate of N1 not met; U4 cut (cut 2, with cut 1 before it); cut 3 after the main runs
    cfg = made_up_config(gate=False, criterion="criterion d: 11 of 768, fails from 8", cuts=(1, 2))
    sets = default_sets()
    del sets["N1"], sets["U4"]
    cost = COST_WITH_CUT_3
    con = run_all(tmp_path, cfg, sets, not_run={"N1": "gate", "U4": "cut 2"}, cost=cost,
                  horizon={"N2": dict(lose=6), "N3": dict(lose=6)})
    assert con["sets"]["N1"]["run"] is False and con["C"] == {"set": "U4", "word": "not run", "why": "cut 2"}
    assert con["patterns"]["R"]["letter"] == "F" and "Set N1 was not run because the criteria of the horseshoe gate were not met (criterion d: 11 of 768, fails from 8)" in con["patterns"]["R"]["sentence"]
    assert con["mark"]["R"]["reached"] and con["combination"]["sentence"].startswith("Both registered forms reached the registered mark for transfer on N2, on one family only.")
    assert [c["sentence"] for c in con["cuts"]] == [
        "The horizon list of N1 was not run: cut 1 of the registered order of cuts was applied before the freeze, at a projected cost of 251.0 CPU hours against the ceiling of 240.",
        "Control U4 was not run: cut 2 of the registered order of cuts was applied before the freeze, at a projected cost of 252.0 CPU hours against the ceiling of 240.",
        "The part of the horizon lists of N2 and of N3 after the earliest 16 orbits of each was not run: cut 3 of the registered order of cuts was applied after the main runs, at a projected cost of 243.4 CPU hours against the ceiling of 240."]
    # a cost file that names another ceiling than the config stops the conclusion
    (tmp_path / "cost_after_main.json").write_text(json.dumps({"what_this_is": WHAT, **dict(COST_WITH_CUT_3, ceiling_cpu_hours=200.0)}))
    with pytest.raises(SystemExit, match="names the ceiling 200.0 and the config 240.0"):
        C.main(["--config", str(tmp_path / "config_made_up.json"), "--root", str(tmp_path)])
    (tmp_path / "cost_after_main.json").write_text(json.dumps({"what_this_is": WHAT, **COST_WITH_CUT_3}))
    h = con["horizon"]
    assert h["conditions"]["N2"]["planned"] == 16 and h["H1"]["n"] == 32 and h["N1"]["read"] is False
    # (review, two lenses) lock section 10: "With cut 3 the H2 sentence says in advance that 'not decided' is the likely
    # word": the sentence of cut 3 follows the H2 sentence
    assert h["H2"]["cut_3_applied"] is True and h["sentences"][h["sentences"].index(h["H2"]["sentence"]) + 1] == T.OWN["H2_cut_3"]
    assert "left_out_sentence" not in h
    # a criterion text that is not one of the three forms of lock section 6 stops the conclusion
    bad = json.loads((tmp_path / "config_made_up.json").read_text())
    bad["sets"]["N1"]["gate"]["criterion_text"] = "criterion d (typed by hand)"
    (tmp_path / "config_bad_criterion.json").write_text(json.dumps(bad))
    with pytest.raises(SystemExit, match="does not have a form that lock section 6 fixes for the slot"):
        C.main(["--config", str(tmp_path / "config_bad_criterion.json"), "--root", str(tmp_path)])
    # a set that was not run for a reason without a fixed sentence stops the conclusion
    (tmp_path / "N2" / "not_run.json").write_text(json.dumps({"why": "no ladder"}))
    with pytest.raises(SystemExit, match="the lock fixes a sentence only"):
        C.main(["--config", str(tmp_path / "config_made_up.json"), "--root", str(tmp_path)])


# ---------------------------------------------------------------------------------------------
# intervals
# ---------------------------------------------------------------------------------------------
def test_intervals_are_fixed_by_the_seeds_of_the_config():
    cfg = made_up_config()
    assert cfg["analysis"]["seed"] == 20270111 and cfg["sets"]["N1"]["cell_coords"] == [["mu_in", "c"]]
    a = analysed("N1", "size and order, behind")
    b = A.jsonable(A.analyse_set(cfg, "N1", *build_set("N1", **SCENARIOS["size and order, behind"])))
    iv = a["no_verdict"]["intervals"]
    assert iv == b["no_verdict"]["intervals"] and a["no_verdict"]["shuffled"] == b["no_verdict"]["shuffled"]
    assert iv["cells_info"] == {"coordinates": ["mu_in", "c"], "cells": 16}
    for kind in ("orbits", "cells"):
        lo, hi = iv[kind]["R"]["difference_to_C0"]
        assert lo <= a["forms"]["R"]["T2"]["evaluations"][0]["difference"] <= hi
        lo, hi = iv[kind]["R"]["m_low"]
        assert lo <= a["forms"]["R"]["T1"]["evaluations"][0]["m_low"] <= hi
    # the first resample of the orbits is the first row of rng.integers of the registered stream
    rng = np.random.default_rng([20270111, 1, 1])
    W = S.weights_orbits(rng, 64, 3)
    rng2 = np.random.default_rng([20270111, 1, 1])
    assert W[0].tolist() == np.bincount(rng2.integers(0, 64, size=(3, 64))[0], minlength=64).tolist()
    cells = S.mass_cells(np.arange(64.0), np.arange(64.0)[::-1], [f"o{i:02d}" for i in range(64)])
    assert np.bincount(cells).tolist() == [4] * 16
    Wc = S.weights_cells(np.random.default_rng([20270111, 2, 1, 0]), cells, 50)
    assert (Wc.sum(axis=1) == 64).all() and set(np.unique(Wc)) <= set(range(17))
    # a set with fewer than 32 deciding scored orbits: no block bootstrap
    res = analysed("K", None, R=perfect, n=32, incomplete=3)
    assert res["no_verdict"]["intervals"]["cells_info"]["cells"] == 0


def test_weighted_medians_with_bounds():
    xb = {"low": np.array([-np.inf, 0.0, 0.1, 0.2]), "high": np.array([-1.0, 0.0, 0.1, np.inf]), "enters": np.ones(4, bool)}
    lo, hi = S.weighted_median_low_high(xb, np.array([[1, 1, 1, 1], [3, 1, 0, 0], [0, 0, 1, 3], [0, 2, 1, 0]]))
    assert lo.tolist() == [0.05, -np.inf, 0.2, 0.0] and hi.tolist() == [0.05, -1.0, np.inf, 0.0]
    assert lo[0] == S.median(xb["low"]) and hi[0] == S.median(xb["high"])


# ---------------------------------------------------------------------------------------------
# the round-3 record (development data): the functions shared with round 3
# ---------------------------------------------------------------------------------------------
def _round3(set_name):
    d = R3 / set_name
    tab = [r for r in csv.DictReader(open(d / "orbit_table.csv")) if r["group"] == "in_scope"]
    cur = {}
    for r in csv.DictReader(open(d / "share_curves.csv")):
        if r["which"] == "final":
            cur.setdefault(r["orbit_id"], []).append((float(r["rho"]), int(r["n_regular_v2"]), int(r["n"])))
    rungs = np.array(sorted(x[0] for x in cur[tab[0]["orbit_id"]]))
    share = np.array([[k / n for _, k, n in sorted(cur[r["orbit_id"]])] for r in tab])
    ref = json.loads((d / "analysis" / f"r3_analysis_{set_name}.json").read_text())
    return tab, S.Curves(rungs, share), ref


@pytest.mark.parametrize("set_name", ["L", "U"])
def test_round3_values_are_reproduced_to_the_last_digit(set_name):
    """x, near pairs, half width and the round-3 bars on the round-3 record of sets L and U
    against the frozen analysis values (exact equality of the doubles)."""
    tab, cur, ref = _round3(set_name)
    assert ref["rungs"] == cur.rungs.tolist()
    for i, r in enumerate(tab):
        assert cur.rho50[i] == float(r["rho50_v2_final"]) and cur.code[i] == int(r["rho50_code_v2_final"])
    cnt, pe, c0r, bs = ref["counts"], ref["candidates"]["PE"], ref["candidates"]["C0"], ref["bar_statistics"]
    assert int(cur.n_near.sum()) == cnt["near_pairs_in_scope"]
    assert int((cur.near & cur.yes).sum()) == cnt["near_pairs_in_scope_measured_yes"]
    assert [int((cur.code == c).sum()) for c in (-1, 0, 1)] == [cnt["in_scope_radius_below_ladder"], cnt["in_scope_radius_inside_ladder"], cnt["in_scope_radius_above_ladder"]]
    P = np.array([float(r["P"]) for r in tab])
    k = int(cur.right(P).sum())
    assert k == pe["near_right"] and k / int(cur.n_near.sum()) == pe["near_accuracy"]
    xb = S.x_and_bounds(cur.rho50, cur.code, P, cur.rungs[0], cur.rungs[-1])
    x = xb["x"][~np.isnan(xb["x"])]
    assert len(x) == pe["n_x"] and S.median(x) == pe["median_x"] == bs["median_x_P"] and S.half_range(x) == pe["half_width_x"]
    c0 = S.c0_cut(cur.rungs, cur.yes, cur.near)
    assert c0["cut"] == c0r["cut"] and c0["right"] == c0r["near_right"]
    assert S.t2_first_form(k, c0["right"], cur.n_near.sum())[0] == bs["diff_P_C0"]
    assert S.spread_s(cur.rho50, cur.code)["s"] == bs["spread_log10_rho50"]
    assert S.half_range(np.log10(cur.rho50[xb["enters"] & (cur.code == 0)])) == bs["half_width_log10_rho50_same_orbits"]
    assert S.half_range(x) / S.half_range(np.log10(cur.rho50[xb["enters"] & (cur.code == 0)])) == bs["ratio_half_width_x_P_to_radii"]
    # the round-3 bars: L1, L2 / U1, U2 (the statistic of the control check of K is that of bar L1)
    bars = {b["id"]: b for b in ref["bars"]}
    size, second = (("L1", "L2") if set_name == "L" else ("U1", "U2"))
    m, met = S.control_k(xb["x"], bar=bars[size]["value"])
    assert abs(m) == bars[size]["observed"] and met == bars[size]["met"]
    d, met2 = S.t2_first_form(k, c0["right"], cur.n_near.sum(), bar=bars[second]["value"])
    assert d == bars[second]["observed"] and met2 == bars[second]["met"]
    # the same for the comparator of round 3 and for one more candidate
    for cand in ("rho_S2", "rho_geo"):
        p = np.array([float(r[cand]) for r in tab])
        xc = S.x_and_bounds(cur.rho50, cur.code, p, cur.rungs[0], cur.rungs[-1])["x"]
        xc = xc[~np.isnan(xc)]
        rc = ref["candidates"][cand]
        assert int(cur.right(p).sum()) == rc["near_right"] and S.median(xc) == rc["median_x"] and S.half_range(xc) == rc["half_width_x"]
    # intervals with orbits resampled: the frozen stream [20261231, 1] gives the frozen interval of the median x
    W = S.weights_orbits(np.random.default_rng([20261231, 1]), cur.n, 10000)
    xs = np.where(np.isnan(xb["x"]), 0.0, xb["x"])
    o = np.argsort(np.where(np.isnan(xb["x"]), np.inf, xb["x"]), kind="stable")
    med = S.expanded_percentile(xs[o], (W * ~np.isnan(xb["x"]))[:, o], 50.0)
    assert [float(np.percentile(med, 2.5)), float(np.percentile(med, 97.5))] == pe["median_x_ci_orbits"]
    rs = S.resampled_statistics(cur, P, W)
    assert [float(np.percentile(rs["share_right"], q)) for q in (2.5, 97.5)] == pe["near_accuracy_ci_orbits"]
    assert S.percentile_interval(rs["difference_to_C0"]) == pytest.approx(ref["paired"]["P_minus_C0"]["ci_orbits"], abs=1e-15)


def test_t3_opponents_against_the_worked_case_of_the_statistical_reading():
    """Rule Q (10 coefficients) and rule N on round-3 sets L and U: the near pairs right and the
    choice of the opponent equal those of results/134_round4_sims/stat_review/cases.json, which
    another agent computed with other code (hindsight on development data; no verdict)."""
    cases = json.loads((ROOT / "results" / "134_round4_sims" / "stat_review" / "cases.json").read_text())["case3"]
    dev = list(csv.DictReader(open(ROOT / "results" / "132_round4_rule" / "dev_per_orbit.csv")))
    labels = {"L": [("beta", "id"), ("q", "log10"), ("e", "id")], "U": [("q_in", "id"), ("q_out", "id"), ("X", "log10")]}
    for s in ("L", "U"):
        tab, cur, _ = _round3(s)
        L = np.stack([S.transform([float(r[c]) for r in tab], t) for c, t in labels[s]], axis=1)
        opp = S.set_opponent(cur, S.t3_opponents(cur.rho50, cur.code, L, L, "quadratic"))
        ref = cases[s]
        assert (opp["right_Q"], opp["right_N"], opp["chosen"]) == (ref["right_rule_Q"], ref["right_rule_N"], ref["opponent"])
        assert int(cur.n_near.sum()) == ref["near_pairs"] and opp["radii_inside_the_ladder"] == ref["inside_the_ladder"]
        rows = [r for r in dev if r["set"] == s]
        assert len(rows) == cur.n
        for f in "RV":
            p = np.array([float(r[f"P_{f}"]) for r in rows])
            k = int(cur.right(p).sum())
            assert k == ref[f]["right"] and (k - opp["right"]) / int(cur.n_near.sum()) == pytest.approx(ref[f]["difference"], abs=1e-15)


def _round3_as_round4(set_name, plays, labels):
    """The round-3 record of a set (development data) in the table formats of round 4, in memory:
    the in-scope orbits as deciding orbits, the linearly unstable orbits, forms R and V from
    results/132_round4_rule/dev_per_orbit.csv, the same radii for the second code and the seed-2
    cloud."""
    d = R3 / set_name
    tab = list(csv.DictReader(open(d / "orbit_table.csv")))
    dev = [r for r in csv.DictReader(open(ROOT / "results" / "132_round4_rule" / "dev_per_orbit.csv")) if r["set"] == set_name]
    ins = [r for r in tab if r["group"] == "in_scope"]
    assert len(ins) == len(dev) and all(abs(float(a["rho50_v2_final"]) / float(b["rho50"]) - 1) < 1e-12 for a, b in zip(ins, dev))
    rows = []
    for r, v in zip(ins, dev):
        row = {"set": plays, "orbit_id": r["orbit_id"], "group": "in_scope", "role": "deciding", "deciding": "1", "mu": r["mu"],
               "second_status": "radius", "cloud2_missing": "0", "second_beyond_T_text": "0", "rho_S2": v["rho_S2"],
               "rho_geo": v["rho_geo"], "rho_res": v["rho_res"]}
        for f in "RV":
            row.update({f"P_{f}": v[f"P_{f}"], f"P_{f}_second": v[f"P_{f}"], f"P_{f}_cloud2": v[f"P_{f}"], f"cap_binds_{f}": v[f"cap_binds_{f}"]})
        row.update({new: r[old] for new, old in labels.items()})
        rows.append(row)
    for r in tab:
        if r["group"] == "linearly_unstable":
            row = {c: "" for c in rows[0]}
            row.update({"set": plays, "orbit_id": r["orbit_id"], "group": "linearly_unstable", "role": "linearly_unstable", "deciding": "0",
                        "mu": r["mu"], "second_status": "not_asked", "cloud2_missing": "0"})
            rows.append(row)
    pred = pd.DataFrame(rows)
    table = pred.copy()
    by_id = {r["orbit_id"]: r for r in tab}
    for c in ("complete", "rho50_v2_final", "rho50_code_v2_final"):
        table[c] = [by_id[i][c] for i in pred["orbit_id"]]
    curves = pd.read_csv(d / "share_curves.csv", dtype=str, keep_default_na=False)
    ladder = json.loads((d / "tables_meta.json").read_text())["rho_ladder"]
    quota = int((pred["deciding"] == "1").sum())
    sel = {"effective_plan": {"sets": {plays: {"quota": {"deciding": quota}, "condition_1_min_deciding_scored": 20}}},
           "ladder": {"rho_ladder": ladder}, "for_the_sentences": {}}
    return pred, table, curves, sel


def test_development_sets_L_and_U_through_the_analysis():
    """Development data, hindsight, no verdict of the test: the round-3 record of set U read as
    control U4 gives the development value of bar C that the lock states (+0.099; shares of near
    pairs right 0.845 against 0.746), and the record of set L read as control K gives a median x
    of form R within 0.010 of that of the registered P of round 3 (lock section 2)."""
    cfg = made_up_config()
    cfg["what_this_is"] = "development orbits of round 3 in memory; no file is written"
    res = A.jsonable(A.analyse_set(cfg, "U4", *_round3_as_round4("U", "U4", {"q_in": "q_in", "q_out": "q_out", "X": "X"})))
    e = res["C"]["evaluations"][0]
    assert (round(e["share_V"], 3), round(e["share_R"], 3), round(e["difference"], 3)) == (0.845, 0.746, 0.099)
    assert e["near_pairs"] == 496 and res["C"]["word"] == "met" and res["counts"]["deciding_scored"] == 64
    assert res["rho50_check_against_table"]["consistent"] and res["rho50_check_against_table"]["n_compared"] == 80
    assert res["W"]["measured_orbits"] == 16 and res["W"]["pairs"] == 16 * 25
    res = A.jsonable(A.analyse_set(cfg, "K", *_round3_as_round4("L", "K", {"beta": "beta", "q": "q", "e": "e"})))
    ref = json.loads((R3 / "L" / "analysis" / "r3_analysis_L.json").read_text())
    assert abs(res["control"]["R"]["evaluations"][0]["median_x"] - ref["candidates"]["PE"]["median_x"]) <= 0.010
    assert res["control"]["R"]["evaluations"][0]["n_x"] == 63 and res["control"]["R"]["evaluations"][0]["censored"] == 1
    assert res["control"]["R"]["word"] == "met" and res["counts"]["near_pairs"] == 253 and res["W"]["measured_orbits"] == 16


# ---------------------------------------------------------------------------------------------
# the fixed sentences against the lock; wording
# ---------------------------------------------------------------------------------------------
def test_templates_stand_in_the_lock_letter_for_letter():
    lock = LOCK_FILE.read_text()
    missing = [k for k, v in T.LOCK.items() if v not in lock]
    assert missing == [], missing
    # The cost ceiling: 240 CPU hours in place of 200 (LOGBOOK.md entry 28, decision 1). The lock as rebuilt after
    # that entry prints 240 in the cut sentence (PL-66); the config, the fixed sentence and the lock name one ceiling.
    cfg_ceiling = json.loads((HERE / "config_round4.json").read_text())["cost_rule"]["ceiling_cpu_hours"]
    assert cfg_ceiling == 240.0 == float(T.CUT_CEILING_IN_THE_TEMPLATE) and T.LOCK["cut"].endswith("against the ceiling of 240.")
    assert "**Ceiling:** 240 CPU hours" in lock and "against the ceiling of 200." not in lock
    with pytest.raises(ValueError, match="is not the ceiling of the fixed cut sentence"):
        T.cut_sentence(1, "before the freeze", 251.0, ceiling=200.0)
    for plays, clause in T.STATUS_CLAUSE.items():
        assert f'"{clause}"' in lock, plays
    assert T.EVERY_SET in lock and T.BOTH in lock
    assert "- **Every set:** " + T.EVERY_SET in lock and T.EVERY_SET_SENTENCE == "Every set: " + T.EVERY_SET
    assert "### 4.3 Status clauses (fixed text in every sentence of the set)" in lock
    # the slot {criterion}: the three forms of lock section 6 and the whole numbers of the gate table of section 8.3
    assert 'for each gate criterion that failed, in the order a, b, c, d, e, "criterion {letter}: {count} of {768 or 192}, fails from {limit}", joined by "; "' in lock
    assert '"criterion b on the 16 in-scope pilot orbits: {count} of 6,144, fails from 123"' in lock and f'"{T.GATE_RUNS_DID_NOT_END}"' in lock
    for row in ("| a, a record lacks a field that label v2 reads | 1 or more | 768 |", "| b, label A and label B differ | 16 or more (more than 2 %) | 768 |",
                "| c, runs that end at the step limit | 8 or more (1 % or more) | 768 |", "| 8 or more (1 % or more) | 768 |",
                "| e, re-checked neighbours that change between regular and not regular | 2 or more (1 % or more) | 192 |",
                "| b again, on the 16 in-scope pilot orbits of N1 | 123 or more (more than 2 %) | 6,144 |"):
        assert row in lock, row
    assert T.GATE_LIMITS == {"a": (768, 1), "b": (768, 16), "c": (768, 8), "d": (768, 8), "e": (192, 2)} and T.GATE_B16 == (6144, 123)
    # lock sentences behind the texts of OWN that this repair added
    assert "A family is left out of H1 to H4, and named, when one of four conditions holds" in lock
    assert "With cut 3 the H2 sentence says in advance that \"not decided\" is the likely word." in lock
    assert "{d3} is the difference of evaluation 1." in lock
    for letter, name in T.PATTERN_NAMES.items():
        assert f"| {letter}, {name} |" in lock
    assert S.PATTERN_NAMES == T.PATTERN_NAMES
    for w, _ in dict(S.WORD_TABLE).values():
        assert f'"{w}"' in lock
    for fam in T.FAMILY.values():
        assert fam in lock
    # the lock as built after LOGBOOK.md entry 27 holds the H1 sentence with the bounds (decision 4)
    # and the accepted sentence on two forms (decision 6); the lock of 15:13 GMT did not hold the first
    assert "entered as bounds" in T.LOCK["H1"] and "entered as bounds" in T.LOCK["H_N1"]
    assert "are not in the median because their radius left the planned rungs" not in lock
    assert "at most to twice the chance of one form, and not at all where the two forms give the same radius" in T.LOCK["two_forms"]
    # the lock as repaired after the check of the lock of 16:55 GMT (PL-61, PL-62, PL-64): the first wording of reading (vi) is gone,
    # and the three texts that the repair fixed stand in it
    assert "When none is, and a middle value is the bound of an orbit that enters above" not in lock
    for key in ("labels_withdrawn", "order_few_half_width", "H1_neither_side"):
        assert T.LOCK[key] in lock, key
    assert '| met | met | not read: the words of T3 are withdrawn for the set and a fit could be made' in lock


# ---------------------------------------------------------------------------------------------
# the fixed sentences against the protocol (design 6.3: "A test compares the fixed sentences in the
# script with the protocol"). Appendix C of PROTOCOL_ROUND4.md prints each fixed text in one fenced
# block under its key. The comparison is made in both directions: every text of the code stands in
# the appendix under its key, letter for letter, and every block of the appendix is a text of the code.
# ---------------------------------------------------------------------------------------------
PROTOCOL_FILE = ROOT / "PROTOCOL_ROUND4.md"
APPENDIX_C_HEADING = "## Appendix C. The fixed sentences as the code holds them"


def fixed_texts_of_the_code():
    """Every fixed text that r4_sentences.py, r4_conclude.py and config_round4.json hold, under the
    key that Appendix C of the protocol gives it: the 80 templates of LOCK, the status clauses and
    names, the texts of OWN, of S5_WHAT, of CUT_PARTS and of FAMILY, N1_VOID, and two config texts."""
    cfg = json.loads((HERE / "config_round4.json").read_text())
    out = {}

    def add(key, text):
        assert key not in out, key
        out[key] = text

    for k, v in T.LOCK.items():
        add(f"LOCK.{k}", v)
    for k, v in T.STATUS_CLAUSE.items():
        add(f"STATUS_CLAUSE.{k}", v)
    add("EVERY_SET", T.EVERY_SET)
    add("BOTH", T.BOTH)
    for k, v in T.PATTERN_NAMES.items():
        add(f"PATTERN_NAMES.{k}", v)
    for k, v in T.FORM_HEAD.items():
        add(f"FORM_HEAD.{k}", v)
    for k, v in T.K_WORDS.items():
        add(f"K_WORDS.{k}", v)
    add("GATE_RUNS_DID_NOT_END", T.GATE_RUNS_DID_NOT_END)
    add("H1_INSIDE", T.H1_INSIDE)
    add("H1_BEYOND", T.H1_BEYOND)
    add("EVERY_SET_SENTENCE", T.EVERY_SET_SENTENCE)
    for k, v in T.OWN.items():
        add(f"OWN.{k}", v)
    for k, (what, when) in T.S5_WHAT.items():
        add(f"S5_WHAT.{k}.what", what)
        add(f"S5_WHAT.{k}.when", when)
    for k, v in T.CUT_PARTS.items():
        add(f"CUT_PARTS.{k}", v)
    for k, v in T.FAMILY.items():
        add(f"FAMILY.{k}", v)
    add("r4_conclude.N1_VOID", C.N1_VOID)
    add("config: simulation_figures.S2.clause", cfg["simulation_figures"]["S2"]["clause"])
    add("config: sets.N1.gate.criterion_text", cfg["sets"]["N1"]["gate"]["criterion_text"])
    return out


def appendix_c_blocks(path):
    """(key, text) of every block of Appendix C of the protocol at `path`, in the order of the file,
    and the number of fenced blocks of the appendix. A block is a line that holds the key between
    backticks and nothing else, an empty line, and a fenced block of one line. The appendix runs from
    its heading to the end of the file."""
    lines = pathlib.Path(path).read_text().split("\n")
    starts = [i for i, line in enumerate(lines) if line == APPENDIX_C_HEADING]
    assert len(starts) == 1, f"the heading of Appendix C stands {len(starts)} times in {path}"
    lines = lines[starts[0]:]
    assert not any(line.startswith("## ") for line in lines[1:]), "a section follows Appendix C"
    blocks, fences = [], sum(line.startswith("```") for line in lines)
    for i in range(len(lines) - 4):
        key = lines[i]
        if (len(key) > 2 and key.startswith("`") and key.endswith("`") and "`" not in key[1:-1]
                and lines[i + 1] == "" and lines[i + 2] == "```" and lines[i + 4] == "```"):
            blocks.append((key[1:-1], lines[i + 3]))
    return blocks, fences


def protocol_against_code(path):
    """The differences between the fixed texts of the code and Appendix C of the protocol at `path`,
    in both directions; an empty list when there is none."""
    code = fixed_texts_of_the_code()
    blocks, fences = appendix_c_blocks(path)
    problems = []
    if fences != 2 * len(blocks):
        problems.append(f"Appendix C has {fences} fence lines and {len(blocks)} blocks under a key: a fenced block stands without a key")
    keys = [k for k, _ in blocks]
    for k in sorted(set(keys)):
        if keys.count(k) > 1:
            problems.append(f"the key {k} stands {keys.count(k)} times in Appendix C")
    proto = dict(blocks)
    for k, v in code.items():                      # code -> protocol
        if k not in proto:
            problems.append(f"the text {k} of the code is not printed in Appendix C")
        elif proto[k] != v:
            problems.append(f"the text {k} differs: the code holds {v!r}, Appendix C holds {proto[k]!r}")
    for k in proto:                                # protocol -> code
        if k not in code:
            problems.append(f"the block {k} of Appendix C is no text of the code")
    if not problems and keys != list(code):
        problems.append("the blocks of Appendix C are not in the order of the code")
    return problems


def test_the_fixed_sentences_stand_in_appendix_c_of_the_protocol_letter_for_letter():
    code = fixed_texts_of_the_code()
    assert len(T.LOCK) == 80 and len(T.OWN) == 17 and len(code) == 137
    blocks, _ = appendix_c_blocks(PROTOCOL_FILE)
    assert len(blocks) == 137
    problems = protocol_against_code(PROTOCOL_FILE)
    assert problems == [], problems


def test_a_changed_letter_in_appendix_c_of_the_protocol_is_found(tmp_path):
    """The comparison with the protocol refuses a copy of the protocol in which one letter of one
    fixed text is changed, a block is removed, a block is added, or a key stands twice."""
    text = PROTOCOL_FILE.read_text()
    head, appendix = text[:text.index(APPENDIX_C_HEADING)], text[text.index(APPENDIX_C_HEADING):]
    copy = tmp_path / "PROTOCOL_ROUND4.copy.md"

    def problems_of(changed_appendix):
        copy.write_text(head + changed_appendix)
        return protocol_against_code(copy)

    assert problems_of(appendix) == []
    code = fixed_texts_of_the_code()
    for key in ("LOCK.set", "LOCK.F", "LOCK.cut", "OWN.not_run_gate", "OWN.t2_sd", "STATUS_CLAUSE.N2", "CUT_PARTS.3", "FAMILY.N3",
                "r4_conclude.N1_VOID", "config: simulation_figures.S2.clause"):
        block = f"`{key}`\n\n```\n{code[key]}\n```\n"
        assert appendix.count(block) == 1, key
        v = code[key]
        j = next(i for i, ch in enumerate(v) if ch.isalpha() and ch.islower() and i > len(v) // 2)
        other = "x" if v[j] != "x" else "y"
        one_letter = f"`{key}`\n\n```\n{v[:j] + other + v[j + 1:]}\n```\n"
        found = problems_of(appendix.replace(block, one_letter))
        assert len(found) == 1 and found[0].startswith(f"the text {key} differs"), (key, found)
        found = problems_of(appendix.replace(block, ""))                                   # the block is gone
        assert found == [f"the text {key} of the code is not printed in Appendix C"], (key, found)
        found = problems_of(appendix.replace(block, block + "\n" + block))                 # the key stands twice
        assert any(f.startswith(f"the key {key} stands 2 times") for f in found), (key, found)
    for v in T.LOCK.values():                      # a change in the first or in the last letter of a template
        for j in (0, len(v) - 1):
            changed = v[:j] + ("#" if v[j] != "#" else "%") + v[j + 1:]
            assert appendix.count("```\n" + v + "\n```") >= 1
            found = problems_of(appendix.replace("```\n" + v + "\n```", "```\n" + changed + "\n```", 1))
            assert len(found) == 1 and " differs: " in found[0], found
    found = problems_of(appendix + "\n`LOCK.made_up`\n\n```\na text that the code does not hold\n```\n")
    assert found == ["the block LOCK.made_up of Appendix C is no text of the code"], found
    found = problems_of(appendix + "\n```\na fenced block without a key\n```\n")
    assert len(found) == 1 and "a fenced block stands without a key" in found[0], found
    assert appendix.count("```\nSet {S} (") == 1
    found = problems_of(appendix.replace("```\nSet {S} (", "```\nSet {S}  (", 1))            # one space added
    assert len(found) == 1 and found[0].startswith("the text LOCK.set differs"), found


def test_wording_rules():
    text = " ".join(list(T.LOCK.values()) + list(T.OWN.values()) + list(T.CUT_PARTS.values()) + [C.N1_VOID, T.EVERY_SET_SENTENCE]
                    + [w for pair in T.S5_WHAT.values() for w in pair])
    low = text.lower()
    for bad in ("forever", "proves", "proved", "validated", "confirmed", "works", "novel", "mostly", "largely", "partly", "unlimited time"):
        assert bad not in low, bad
    import re
    for m in re.finditer(r"\bstable\b|\bunstable\b", low):
        assert low[max(0, m.start() - 9):m.start()].endswith("linearly "), low[max(0, m.start() - 30):m.end()]
    for k in ("set", "W", "C", "K", "A"):
        assert "2,000 periods" in T.LOCK[k]
    assert "8,000 periods" in T.LOCK["H_N1"] and "32,000 periods" in T.LOCK["H1"]


# ---------------------------------------------------------------------------------------------
# guards
# ---------------------------------------------------------------------------------------------
def test_a_test_run_is_refused_before_the_freeze(tmp_path):
    if (ROOT / "ROUND4_FREEZE_MANIFEST.txt").exists():
        pytest.skip("the round-4 freeze manifest exists; this test is written for the time before the freeze")
    test_run_before = (ROOT / "results" / "137_round4_test" / "test_run").exists()
    for mod in (A, C):
        args = ["--config", str(HERE / "config_round4.json"), "--anchor", "0" * 64] + (["--set", "N1"] if mod is A else [])
        with pytest.raises(SystemExit, match="REFUSED: phase 'test' and the round-4 freeze does not hold"):
            mod.main(args)
    with pytest.raises(SystemExit, match="--root is not allowed"):
        A.main(["--config", str(HERE / "config_round4.json"), "--set", "N1", "--root", str(tmp_path)])
    assert (ROOT / "results" / "137_round4_test" / "test_run").exists() == test_run_before


def test_round4_ids_and_lists_are_refused_outside_a_test_run(tmp_path):
    cfg = made_up_config()
    sets = {"N1": build_set("N1")}
    sets["N1"][0].loc[0, "orbit_id"] = "r4n1-T0003"
    sets["N1"][1].loc[0, "orbit_id"] = "r4n1-T0003"
    cfg_path = write_run(tmp_path, cfg, sets)
    with pytest.raises(SystemExit, match="orbit ids of a round-4 list"):
        A.main(["--config", str(cfg_path), "--set", "N1", "--root", str(tmp_path)])
    assert not (tmp_path / "N1" / "analysis").exists()
    bad = json.loads((HERE / "config_round4.json").read_text())
    bad["phase"] = "made_up_tables"
    (tmp_path / "bad.json").write_text(json.dumps(bad))
    with pytest.raises(SystemExit, match="names results/13"):
        A.main(["--config", str(tmp_path / "bad.json"), "--set", "N1", "--root", str(tmp_path)])
    with pytest.raises(SystemExit, match="made-up tables lie under"):
        A.main(["--config", str(cfg_path), "--set", "N1", "--root", str(ROOT / "results" / "110_round3_test")])
    reh = json.loads((HERE / "config_rehearsal.json").read_text())
    reh["sets"]["N1dev"]["list"]["source"] = "served_list"
    (tmp_path / "reh.json").write_text(json.dumps(reh))
    with pytest.raises(SystemExit, match="not a development stand-in"):
        A.main(["--config", str(tmp_path / "reh.json"), "--set", "N1dev", "--anchor", "0" * 64])
    cfg3 = made_up_config()
    cfg3["tolerance"]["T_own"] = 0.004
    (tmp_path / "tol.json").write_text(json.dumps(cfg3))
    with pytest.raises(SystemExit, match="tolerance.T_own must be at least 0.01"):
        A.main(["--config", str(tmp_path / "tol.json"), "--set", "N1", "--root", str(tmp_path)])
    cfg2 = made_up_config()
    cfg2["bars"]["T1_abs_median_x_max"] = 0.3
    (tmp_path / "bars.json").write_text(json.dumps(cfg2))
    with pytest.raises(SystemExit, match="differ from the registered ones"):
        A.main(["--config", str(tmp_path / "bars.json"), "--set", "N1", "--root", str(tmp_path)])


def test_unseal_variable_stops_every_module():
    env = dict(os.environ, RFI_UNSEAL_LOCKBOX="1", PYTHONDONTWRITEBYTECODE="1")
    for script in ("r4_analyse.py", "r4_conclude.py"):
        r = subprocess.run([sys.executable, "-B", str(HERE / script), "--help"], env=env, capture_output=True, text=True)
        assert r.returncode != 0 and "RFI_UNSEAL_LOCKBOX is set" in r.stderr


def test_the_seal_recipe_and_the_table_check(tmp_path, monkeypatch):
    """The seal as the analysis forms it again (INTERFACE.md section 4), on made-up files: nine
    lines, the digest of the inputs, the anchor; a changed sealed column stops the analysis."""
    cfg = made_up_config()
    pred, table, curves, sel = build_set("N1")
    sel["entries"] = [{"id": i, "selected": True} for i in pred["orbit_id"]]
    cfg_path = write_run(tmp_path, cfg, {"N1": (pred, table, curves, sel)})
    run = tmp_path / "N1"
    (run / "second_input.jsonl").write_text("{}\n")
    (run / "second_code.csv").write_text("id,status\n")
    prep = [{"id": i, "status": "ok", "orb": {"masses": [1, 2, 3], "period": 7.5, "cpu_per_period": 0.1 * k},
             "twist": {"status": "ok", "omega": [0.1, 0.2], "sigma": [1, 1], "tau": [[1, 2], [2, 3]], "action_unit": 1.5, "err": 1e-9}}
            for k, i in enumerate(pred["orbit_id"])]
    (run / "prep.jsonl").write_text("".join(json.dumps(r) + "\n" for r in prep))
    (run / "predict.jsonl").write_text("".join(json.dumps({"id": i, "status": "ok", "K": 1, "m_1": 0, "m_2": 0, "mu": 1.0}) + "\n" for i in pred["orbit_id"]))
    import hashlib
    h = hashlib.sha256()
    for r in prep:
        obj = {"id": r["id"], "orb": {"masses": [1, 2, 3], "period": 7.5},
               "twist": {"status": "ok", "omega": [0.1, 0.2], "sigma": [1, 1], "tau": [[1, 2], [2, 3]], "action_unit": 1.5},
               "K": 1, "m": [0, 0], "mu": 1.0}
        h.update((json.dumps(obj, sort_keys=True) + "\n").encode())
    shas = {n: A.sha256(run / n) for n in ("predictions.csv", "selection.json", "second_input.jsonl", "second_code.csv")}
    shas["prediction_inputs_of_selected_orbits"] = h.hexdigest()
    shas["ladder"] = A.sha256_text(json.dumps({"set": "N1", "rho_ladder": [float(x) for x in LADDER], "n_neighbours": 32, "n_periods": 2000, "mid": 1000}, sort_keys=True) + "\n")
    for rel in A.RULE_FILES:
        shas[rel] = A.sha256(ROOT / rel)
    lines = "".join(f"{shas[n]}  {n}\n" for n in A.SEAL_NAMES)
    (run / "predictions.sha256").write_text(lines + "# seal\n")
    seal = A.sha256_text(lines)
    got = A.check_seal(run, "N1", {"seals": {"N1": seal}}, {}, "development_rehearsal")
    assert got["seal"] == seal and len(A.SEAL_NAMES) == 9
    with pytest.raises(SystemExit, match="is not the one that the anchor holds"):
        A.check_seal(run, "N1", {"seals": {"N1": "0" * 64}}, {}, "development_rehearsal")
    (run / "prep.jsonl").write_text("".join(json.dumps({**r, "twist": {**r["twist"], "omega": [0.1, 0.2000001]}}) + "\n" for r in prep))
    with pytest.raises(SystemExit, match="prediction_inputs_of_selected_orbits"):
        A.check_seal(run, "N1", {"seals": {"N1": seal}}, {}, "development_rehearsal")
    # a sealed column that differs in the orbit table
    t2 = table.copy()
    t2.loc[3, "P_V"] = "0.5"
    with pytest.raises(SystemExit, match=r"the columns \['P_V'\] of orbit_table.csv differ"):
        A.compare_with_predictions(pred, t2)
    assert A.compare_with_predictions(pred, table)["equal"] is True
    assert cfg_path.exists()


def _seal_a_made_up_set(run, name, root):
    """Write the files behind the nine lines of the seal for a made-up set and predictions.sha256;
    return the seal. `root` is the folder that stands for the campaign folder (rule files)."""
    import hashlib
    sel = json.loads((run / "selection.json").read_text())
    pred = pd.read_csv(run / "predictions.csv", dtype=str, keep_default_na=False)
    sel["entries"] = [{"id": i, "selected": True} for i in pred["orbit_id"]]
    (run / "selection.json").write_text(json.dumps(sel, indent=1))
    (run / "second_input.jsonl").write_text("{}\n")
    (run / "second_code.csv").write_text("id,status\n")
    h = hashlib.sha256()
    prep, predict = [], []
    for k, i in enumerate(pred["orbit_id"]):
        orb = {"masses": [1, 2, 3], "period": 7.5 + k}
        tw = {"status": "ok", "omega": [0.1, 0.2], "sigma": [1, 1], "tau": [[1, 2], [2, 3]], "action_unit": 1.5}
        prep.append({"id": i, "status": "ok", "orb": {**orb, "cpu_per_period": 0.1 * k}, "twist": {**tw, "err": 1e-9}})
        predict.append({"id": i, "status": "ok", "K": 1, "m_1": 0, "m_2": 0, "mu": 1.0})
        h.update((json.dumps({"id": i, "orb": orb, "twist": tw, "K": 1, "m": [0, 0], "mu": 1.0}, sort_keys=True) + "\n").encode())
    (run / "prep.jsonl").write_text("".join(json.dumps(r) + "\n" for r in prep))
    (run / "predict.jsonl").write_text("".join(json.dumps(r) + "\n" for r in predict))
    shas = {n: A.sha256(run / n) for n in ("predictions.csv", "selection.json", "second_input.jsonl", "second_code.csv")}
    shas["prediction_inputs_of_selected_orbits"] = h.hexdigest()
    shas["ladder"] = A.sha256_text(json.dumps({"set": name, "rho_ladder": [float(x) for x in sel["ladder"]["rho_ladder"]],
                                               "n_neighbours": 32, "n_periods": 2000, "mid": 1000}, sort_keys=True) + "\n")
    for rel in A.RULE_FILES:
        shas[rel] = A.sha256(root / rel)
    lines = "".join(f"{shas[n]}  {n}\n" for n in A.SEAL_NAMES)
    (run / "predictions.sha256").write_text(lines + "# seal\n")
    return A.sha256_text(lines)


def test_the_rehearsal_path_with_seal_and_anchor(tmp_path, monkeypatch, capsys):
    """Phase development_rehearsal from the command functions, in a temporary folder that stands
    for results/137_round4_test/rehearsal_dev: stand-in names, seal, anchor. Made-up tables."""
    monkeypatch.setattr(A, "REHEARSAL_ROOT", tmp_path)
    cfg = json.loads((HERE / "config_rehearsal.json").read_text())
    cfg["out_root"] = str(tmp_path)
    cfg["analysis"]["n_boot"], cfg["analysis"]["n_shuffles"] = 100, 20
    names = {"Kdev": "K", "U4dev": "U4", "N2dev": "N2", "N3dev": "N3", "N1dev": "N1"}
    sets = {n: build_set(p, name=n, family="hidden", n=32 if p in ("K", "U4") else 64) for n, p in names.items()}
    cfg_path = write_run(tmp_path, cfg, sets)
    seals = {n: _seal_a_made_up_set(tmp_path / n, n, ROOT) for n in names}
    (tmp_path / "seals_anchor.json").write_text(json.dumps({"manifest_sha256": None, "config_sha256": A.sha256(cfg_path), "seals": seals, "sets_not_run": {}}))
    anchor = A.sha256(tmp_path / "seals_anchor.json")
    with pytest.raises(SystemExit, match="does not have the SHA-256 given with --anchor"):
        A.main(["--config", str(cfg_path), "--set", "N1dev", "--anchor", "0" * 64])
    with pytest.raises(SystemExit, match="--root is not allowed in a rehearsal"):
        A.main(["--config", str(cfg_path), "--set", "N1dev", "--anchor", anchor, "--root", str(tmp_path)])
    for n in cfg["order_of_sets"]:
        assert A.main(["--config", str(cfg_path), "--set", n, "--anchor", anchor]) == 0
    assert C.main(["--config", str(cfg_path), "--anchor", anchor]) == 0
    out = capsys.readouterr().out
    assert "set N1dev: form R: met in full; form V: met in full" in out
    res = json.loads((tmp_path / "N1dev" / "analysis" / "r4_analysis_N1dev.json").read_text())
    assert res["what_this_is"] == "rehearsal on development orbits" and res["inputs"]["seal"] == seals["N1dev"] and res["plays"] == "N1"
    assert len(res["inputs"]["seal_lines"]) == 9 and res["inputs"]["anchor_sha256"] == anchor
    con = json.loads((tmp_path / "r4_conclusion.json").read_text())
    assert con["what_this_is"] == "rehearsal on development orbits" and con["seals"] == seals and con["patterns"]["R"]["letter"] == "A"
    assert (tmp_path / "r4_conclusion.md").read_text().startswith("rehearsal on development orbits")
    # (review, blindness-and-sims lens) every sentence of a rehearsal carries its mark, in the JSON and in the Markdown,
    # and the words "measured after the freeze", which are untrue of a stand-in, are replaced
    mark1 = "[rehearsal on development orbits; stand-in for N1: round-3 set D]"
    s = res["sentences"]
    assert s["rehearsal_mark"] == mark1 and s["set"].startswith(mark1 + " Set N1dev (") and s["W"].startswith(mark1 + " Set N1dev, linearly unstable orbits")
    assert s["every_set"].startswith(mark1 + " Every set: ") and all(a.startswith(mark1) for a in s["appended_clauses"])
    assert "on 64 in-scope orbits of the round-3 record, over 2,000 periods" in s["set"] and "measured after the freeze" not in s["set"]
    markc = con["rehearsal_mark"]
    assert markc.startswith("[rehearsal on development orbits; stand-ins: Kdev for K (round-3 set L), U4dev for U4 (round-3 set U), N2dev for N2 (round-3 set H), ")
    assert con["patterns"]["R"]["sentence"].startswith(markc + " On both sets") and "of the round-3 record over 2,000 periods" in con["patterns"]["R"]["sentence"]
    assert con["combination"]["sentence"].startswith(markc) and con["combination"]["always_sentence"].startswith(markc)
    assert con["sentences_of_the_sets"]["N1dev"].startswith(mark1 + " Set N1dev (") and con["sentences_of_the_sets"]["N1dev"].count("[rehearsal") == 1
    assert con["K"]["sentence"].startswith("[rehearsal on development orbits; stand-in for K: round-3 set L] Control K (")
    assert all(x.startswith("[rehearsal on development orbits") for x in con["horizon"]["sentences"])
    for f in (tmp_path / "r4_conclusion.md", tmp_path / "N1dev" / "analysis" / "r4_analysis_N1dev.md", tmp_path / "Kdev" / "analysis" / "r4_analysis_Kdev.md"):
        text = f.read_text()
        assert "measured after the freeze" not in text
        for line in text.splitlines():
            if line.startswith(("Set ", "Control ", "On both", "On neither", "Horizon", "Both registered", "Neither registered", "Form V reached", "Form R reached", "Every set:")):
                raise AssertionError(f"a sentence of a rehearsal without its mark in {f.name}: {line[:80]}")
    assert T.marked(T.marked("x", markc), markc) == markc + " x" and T.marked("x", None) == "x"
    # a sealed file changed after the seal: the analysis stops
    f = tmp_path / "N2dev" / "predictions.csv"
    f.write_text(f.read_text().replace("madeup-N2dev-000", "madeup-N2dev-00x"))
    with pytest.raises(SystemExit, match="the seal of set N2dev does not hold"):
        A.main(["--config", str(cfg_path), "--set", "N2dev", "--anchor", anchor])


def test_the_test_path_in_a_scratch_copy(tmp_path, monkeypatch, capsys):
    """Phase 'test' in a temporary tree that stands for the campaign folder (made-up tables, a
    made-up manifest and logbook): the freeze guard, the anchor and the seal, one refusal after
    another, then a run. Nothing of the campaign folder is written or read except the modules."""
    test_run_before = (ROOT / "results" / "137_round4_test" / "test_run").exists()
    root = tmp_path / "campaign"
    exp = root / "experiments" / "137_round4_test"
    exp.mkdir(parents=True)
    for rel in A.ANALYSIS_FILES:
        (root / rel).write_text((ROOT / rel).read_text())
    for rel in A.RULE_FILES:
        (root / rel).parent.mkdir(parents=True, exist_ok=True)
        (root / rel).write_text(f"made-up stand-in for {rel}\n")
    monkeypatch.setattr(A, "ROOT", root)
    monkeypatch.setattr(A, "MANIFEST", root / "ROUND4_FREEZE_MANIFEST.txt")
    monkeypatch.setattr(A, "LOGBOOK", root / "LOGBOOK.md")
    monkeypatch.setattr(A, "RESULTS", root / "results" / "137_round4_test")
    cfg = with_made_up_figures(made_up_config())
    cfg["phase"] = "test"
    cfg["out_root"] = "results/137_round4_test/test_run"
    run_root = root / "results" / "137_round4_test" / "test_run"
    sets = default_sets()
    tmp_cfg = write_run(run_root, cfg, sets)
    cfg_path = exp / "config_round4.json"
    cfg_path.write_text(tmp_cfg.read_text())
    tmp_cfg.unlink()
    args = ["--config", str(cfg_path), "--set", "N1"]
    with pytest.raises(SystemExit, match="ROUND4_FREEZE_MANIFEST.txt does not exist"):
        A.main(args + ["--anchor", "0" * 64])
    listed = list(A.ANALYSIS_FILES) + list(A.RULE_FILES) + ["experiments/137_round4_test/config_round4.json"]
    A.MANIFEST.write_text("".join(f"{A.sha256(root / rel)}  {rel}\n" for rel in listed[:-1]))
    (root / "LOGBOOK.md").write_text("made-up logbook\n")
    with pytest.raises(SystemExit, match="not listed on the manifest.*config_round4.json.*does not stand in LOGBOOK.md"):
        A.main(args + ["--anchor", "0" * 64])
    A.MANIFEST.write_text("".join(f"{A.sha256(root / rel)}  {rel}\n" for rel in listed))
    manifest_sha = A.sha256(A.MANIFEST)
    (root / "LOGBOOK.md").write_text(f"made-up logbook\nmanifest {manifest_sha}\n")
    with pytest.raises(SystemExit, match="seals_anchor.json does not exist"):
        A.main(args + ["--anchor", "0" * 64])
    seals = {n: _seal_a_made_up_set(run_root / n, n, root) for n in sets}
    (run_root / "seals_anchor.json").write_text(json.dumps({"manifest_sha256": manifest_sha, "config_sha256": A.sha256(cfg_path), "seals": seals}))
    anchor = A.sha256(run_root / "seals_anchor.json")
    with pytest.raises(SystemExit, match="the SHA-256 of the anchor does not stand in LOGBOOK.md"):
        A.main(args + ["--anchor", anchor])
    (root / "LOGBOOK.md").write_text(f"made-up logbook\nmanifest {manifest_sha}\nanchor {anchor}\n")
    with pytest.raises(SystemExit, match="--boot is allowed for made-up tables only"):
        A.main(args + ["--anchor", anchor, "--boot", "50"])
    # (review, stages lens, major) another file of phase 'test' is refused, also when the manifest lists it: quotas,
    # cuts, the ceiling, the T3 bands and the gate are registered through the one file config_round4.json
    other = exp / "other_test_config.json"
    changed = json.loads(cfg_path.read_text())
    changed["sets"]["N1"]["t3"]["band"] = 0.08
    other.write_text(json.dumps(changed, indent=1))
    with pytest.raises(SystemExit, match="the config in use is experiments/137_round4_test/other_test_config.json, not experiments/137_round4_test/config_round4.json"):
        A.main(["--config", str(other), "--set", "N1", "--anchor", anchor])
    kept_manifest, kept_logbook = A.MANIFEST.read_text(), (root / "LOGBOOK.md").read_text()
    A.MANIFEST.write_text(kept_manifest + f"{A.sha256(other)}  experiments/137_round4_test/other_test_config.json\n")
    (root / "LOGBOOK.md").write_text(kept_logbook + f"manifest {A.sha256(A.MANIFEST)}\n")
    for mod, more in ((A, ["--set", "N1"]), (C, [])):
        with pytest.raises(SystemExit, match="not experiments/137_round4_test/config_round4.json, the one config that the manifest fixes"):
            mod.main(["--config", str(other)] + more + ["--anchor", anchor])
    A.MANIFEST.write_text(kept_manifest)
    (root / "LOGBOOK.md").write_text(kept_logbook)
    other.unlink()
    assert not (run_root / "N1" / "analysis").exists()
    # (review, blindness-and-sims lens, major) a test run is refused while a figure that a fixed sentence carries, or a
    # fixed reading, is null. The manifest must list the config as it is, so the check is made on the functions.
    plan = {"sets": {n: sets[n][3]["effective_plan"]["sets"][n] for n in sets}}      # the plan in force of all five sets
    assert A.simulation_entries_problems(cfg, plan) == []
    bare = made_up_config()
    missing = A.simulation_entries_problems(bare, plan)
    assert len(missing) == 10 and sum("S1.by_quota.64.sd" in m for m in missing) == 3 and any("S2.clause" in m for m in missing)
    assert sum("simulation_figures.S5" in m for m in missing) == 2 and any("one_radius_from_all_development_families" in m for m in missing)
    assert sum("label_rule_fitted_on_pilot_orbits" in m for m in missing) == 3
    with pytest.raises(SystemExit, match="lacks entries that fixed sentences and fixed readings of the lock need"):
        A.refuse_missing_simulation_entries(bare, plan, "test")
    A.refuse_missing_simulation_entries(bare, plan, "made_up_tables")            # outside a test run the absence is listed, not refused
    one = with_made_up_figures(made_up_config())
    one["simulation_figures"]["S5"] = {"clause_K": "a figure", "clause_C": None, "no_figure_by_the_rule_of_row_S5": {}}
    assert A.simulation_entries_problems(one, plan) == ["simulation_figures.S5: clause_C (a text), or no_figure_by_the_rule_of_row_S5.C (the chance that "
                                                        "simulation S5 gave, when by the rule of row S5 the sentence carries no figure)"]
    one = with_made_up_figures(made_up_config())
    one["simulation_figures"]["S1"]["by_quota"]["64"]["p_hi"] = None
    assert len(A.simulation_entries_problems(one, plan)) == 3 and "both null" in A.simulation_entries_problems(one, plan)[0]
    gate_plan = json.loads(json.dumps(plan))
    gate_plan["sets"]["N1"]["run"] = False                                       # N1 not run: its label rule is not asked for
    one = with_made_up_figures(made_up_config())
    one["fixed_readings"]["label_rule_fitted_on_pilot_orbits"]["N1"] = None
    assert A.simulation_entries_problems(one, gate_plan) == [] and len(A.simulation_entries_problems(one, plan)) == 1
    for n in cfg["order_of_sets"]:
        assert A.main(["--config", str(cfg_path), "--set", n, "--anchor", anchor]) == 0
    assert C.main(["--config", str(cfg_path), "--anchor", anchor]) == 0
    res = json.loads((run_root / "N1" / "analysis" / "r4_analysis_N1.json").read_text())
    assert "what_this_is" not in res and res["inputs"]["manifest_sha256"] == manifest_sha and res["inputs"]["seal"] == seals["N1"]
    # no sentence of a test run carries the mark of a rehearsal, and the clauses of S1 and S2 are printed
    text = (run_root / "r4_conclusion.md").read_text() + (run_root / "N1" / "analysis" / "r4_analysis_N1.md").read_text()
    assert "[rehearsal" not in text and "rehearsal_mark" not in res["sentences"] and "of the round-3 record" not in text
    assert res["absent_clauses"] == [] and "standard deviation of the difference in simulation S1 at this size 0.050" in res["sentences"]["set"]
    assert "Every set: one body holds at least 0.9 of the mass" in text
    con = json.loads((run_root / "r4_conclusion.json").read_text())
    assert con["manifest_sha256"] == manifest_sha and con["anchor_sha256"] == anchor and con["named_rule"] == "V"
    # a module changed after the freeze: refused
    (root / A.ANALYSIS_FILES[0]).write_text((ROOT / A.ANALYSIS_FILES[0]).read_text() + "\n# changed\n")
    with pytest.raises(SystemExit, match="files that differ from the manifest"):
        C.main(["--config", str(cfg_path), "--anchor", anchor])
    (root / A.ANALYSIS_FILES[0]).write_text((ROOT / A.ANALYSIS_FILES[0]).read_text())
    # a rule file changed after the seal: the manifest no longer holds
    (root / A.RULE_FILES[2]).write_text("changed\n")
    with pytest.raises(SystemExit, match="files that differ from the manifest"):
        A.main(args + ["--anchor", anchor])
    assert (ROOT / "results" / "137_round4_test" / "test_run").exists() == test_run_before


def test_rho50_is_formed_again_and_compared_with_the_table():
    pred, table, curves, sel = build_set("N1", family="hidden")
    res = A.jsonable(A.analyse_set(made_up_config(), "N1", pred, table, curves, sel))
    assert res["rho50_check_against_table"]["consistent"] and res["rho50_check_against_table"]["n_compared"] == 72
    table.loc[5, "rho50_v2_final"] = "0.5"
    res = A.jsonable(A.analyse_set(made_up_config(), "N1", pred, table, curves, sel))
    assert not res["rho50_check_against_table"]["consistent"]
    # an orbit marked complete whose share curve lacks a rung is a technical failure
    c2 = curves[~((curves["orbit_id"] == pred["orbit_id"][0]) & (curves["rho_index"] == "4"))]
    res = A.jsonable(A.analyse_set(made_up_config(), "N1", pred, build_set("N1", family="hidden")[1], c2, sel))
    assert res["counts"]["technical_failures"] == 1 and res["counts"]["marked_complete_without_a_full_share_curve"] == [pred["orbit_id"][0]]


# ---------------------------------------------------------------------------------------------
# the repair after the three adversarial reviews of 27 December 2026 (README.md section 7)
# ---------------------------------------------------------------------------------------------
def test_the_slot_d3_of_a_T3_that_is_not_decided_is_the_difference_of_evaluation_1():
    """Review, statistics lens, major. Lock section 6: "{d3} is the difference of evaluation 1." The labels fragment
    has no slot {values}; the five differences of a T3 that is not decided stand in the table of the report."""
    # the reviewer's made-up case: band 0.08, evaluation 1 at +0.080, the five evaluations from +0.075 to +0.080
    fb = _fake_form("met", "met", "not decided")
    fb["T3"] = {"word": "not decided", "band": 0.08, "evaluations": [{"difference": d} for d in (0.08, 0.08, 0.075, 0.08, 0.08)], "lowest": 0.075, "highest": 0.08}
    txt = T.labels_fragment(fb["T3"], {"radii_inside_the_ladder": 60})
    assert txt == ("; against a fit of the measured radii of the set on its parameters, made without the scored orbit, it was not decided within the "
                   "recomputation tolerance (difference +0.080). It is not shown that this form adds to what the parameters of this family tell. The "
                   "form had none of those measured radii; the fit had all but one")
    assert txt == T.fill(T.LOCK["labels_otherwise"], {"{level / behind / not decided within the recomputation tolerance}": "not decided within the recomputation tolerance", "{d3}": "+0.080"})
    # the same from a made-up table, for each set
    for plays in ("N1", "N2", "N3"):
        res = analysed(plays, "size and order, not decided")
        for f in "RV":
            t3 = res["forms"][f]["T3"]
            assert t3["word"] == "not decided" and t3["lowest"] != t3["highest"]
            d3 = T.num(t3["evaluations"][0]["difference"], sign=True)
            assert f"it was not decided within the recomputation tolerance (difference {d3}). It is not shown" in res["sentences"]["set"]
        labels_part = res["sentences"]["set"].split("against a fit of the measured radii")[1]
        assert "in evaluation 1" not in labels_part and "over the five evaluations" not in labels_part
    # the order fragment and the size fragment keep their slot {values}, which the lock gives them
    assert "{values}" in T.LOCK["order_not_decided"] and "{values}" in T.LOCK["size_not_decided"] and "{values}" not in T.LOCK["labels_otherwise"]


def test_a_printed_figure_shows_on_which_side_of_its_bar_the_statistic_lies():
    """Review, statistics and stages lenses. The words are decided in double precision; a figure rounded to three
    decimals can equal the bar while the word lies on the other side. `num_side` prints as many more digits as show
    the side; in every other case the text is that of `num`."""
    assert T.BAR == {"T1": S.T1_BAR, "T2": S.T2_BAR, "C": S.C_BAR, "K": S.K_BAR, "W": 1 / S.W_BAR_TIMES, "H1": S.H1_BAR, "spread": S.T2_MIN_SPREAD}
    rng = np.random.default_rng(5)
    for v in rng.normal(0, 0.2, 400):
        for bars in ((0.03,), (-0.25, 0.25), (-0.05,)):
            txt = T.num_side(float(v), bars, sign=True)
            assert all((float(txt) > b) == (v > b) and (float(txt) < b) == (v < b) for b in bars)
            assert txt == T.num(float(v), sign=True) or len(txt) > len(T.num(float(v), sign=True))
    assert T.num_side(0.0299999, (0.03,), sign=True) == "+0.0299999" and T.num_side(0.03, (0.03,), sign=True) == "+0.030"
    assert T.num_side(0.0312, (0.03,), sign=True) == "+0.031" and T.num_side(None, (0.03,)) == "no value"
    assert T.num_side(float("-inf"), (-0.25, 0.25), sign=True) == "minus infinity"
    # bar C: "was +0.030 (bar: at least +0.03): bar C not met" is no longer printed
    block = {"word": "not met", "evaluations": [{"difference": 0.0299999}] * 5}
    assert "was +0.0299999 (bar: at least +0.03): bar C not met." in T.c_sentence(32, block)
    assert "was +0.030 (bar: at least +0.03): bar C met." in T.c_sentence(32, {"word": "met", "evaluations": [{"difference": 0.03}] * 5})
    # H1: a median just beyond the limit
    H = S.h1([-0.0500001] * 3, ["value"] * 3)
    s = T.h1_sentence(H, ["N2"], {"N2": (H["M"], 3, None)}, {"20 to 40": (None, 0, None), "more than 40": (H["M"], 3, None)})
    assert H["met"] is False and "The median change was -0.0500001 dex (a factor 0.89), beyond the registered limit of 0.05 dex" in s
    # a narrow set whose spread rounds to the limit
    fb = _fake_form("met", "could not be tested", "level")
    fb["T2"]["spread"] = 0.4999999999999996
    assert "; the radii span 0.4999999999999996 decades, fewer than 0.5," in T.order_fragment(fb["T2"])
    fb["T2"]["spread"] = 0.31
    assert "; the radii span 0.31 decades, fewer than 0.5," in T.order_fragment(fb["T2"])
    # the cut sentence: one decimal, and a projection above the ceiling is never printed as the ceiling
    assert T.cut_sentence(1, "after the main runs", 240.4).endswith("at a projected cost of 240.4 CPU hours against the ceiling of 240.")
    assert T.cut_sentence(1, "after the main runs", 240.04).endswith("at a projected cost of 240.04 CPU hours against the ceiling of 240.")
    assert T.cut_sentence(3, "before the freeze", 250.125).endswith("at a projected cost of 250.1 CPU hours against the ceiling of 240.")


def test_the_opponents_of_T3_refuse_a_class_or_a_sign_that_the_config_does_not_list():
    """Review, statistics lens. A resonance written in another way than the levels of the config would get no
    indicator column; the design would lose rank and rule Q would take rule N on every orbit without a word."""
    cfg = made_up_config()
    pred, table, curves, sel = build_set("N3")
    for t in (pred, table):
        t["resonance"] = t["resonance"].str.replace(":", "/")
    with pytest.raises(SystemExit, match="holds values that the config does not list as levels"):
        A.analyse_set(cfg, "N3", pred, table, curves, sel)
    pred, table, curves, sel = build_set("N3")
    for t in (pred, table):
        t.loc[5, "sign_out"] = "0"
    with pytest.raises(SystemExit, match="the sign column sign_out of the T3 opponents holds a value other than \\+1 or -1 on 1 deciding scored orbits"):
        A.analyse_set(cfg, "N3", pred, table, curves, sel)
    pred, table, curves, sel = build_set("N2")
    for t in (pred, table):
        t.loc[7, "eps_in"] = "0.0"
    with pytest.raises(SystemExit, match="the sign column eps_in of the T3 opponents"):
        A.analyse_set(cfg, "N2", pred, table, curves, sel)
    # rule Q took rule N on every scored orbit: said in the report of the set
    pred, table, curves, sel = build_set("N1", family="smooth", R=perfect, n=64, censored_below=27, censored_above=27)
    res = A.jsonable(A.analyse_set(cfg, "N1", pred, table, curves, sel))
    assert res["opponent"]["rule_Q_took_rule_N_on_every_scored_orbit"] is True
    assert "NOTE: rule Q took the prediction of rule N on every scored orbit" in A.to_markdown(res)
    res = analysed("N3", "met in full")
    assert res["opponent"]["rule_Q_took_rule_N_on_every_scored_orbit"] is False and "NOTE: rule Q took" not in A.to_markdown(res)


def test_the_text_every_set_of_lock_section_4_3_is_printed():
    """Review, statistics lens. Lock 4.3 lists a text under "Every set:"; it was defined and printed nowhere."""
    for plays in ("N1", "K", "U4"):
        res = analysed(plays, None) if plays != "N1" else analysed("N1", "met in full")
        assert res["sentences"]["every_set"] == ("Every set: one body holds at least 0.9 of the mass; one solver, one pipeline, one kind of agent; regions "
                                                 "chosen with linear stability data in view. A result reaches systems of one heavy and two light bodies and no further.")
        md = A.to_markdown(res)
        main = res["sentences"]["set" if plays == "N1" else ("K" if plays == "K" else "C")]
        assert md.index(main) < md.index("Every set: one body holds") < md.index(res["sentences"]["W"])
    con = conclusion(analysed("N1", "met in full"), analysed("N2", "not met"))
    assert con["every_set_sentence"] == T.EVERY_SET_SENTENCE and C.to_markdown(A.jsonable(con)).count("Every set: one body holds") == 1


def test_the_slot_criterion_takes_the_three_forms_of_the_lock_and_no_other():
    """Review, statistics lens. Lock section 6 (PL-44): the slots are filled "as follows and by nothing else"."""
    ok = ["criterion b: 19 of 768, fails from 16", "criterion a: 1 of 768, fails from 1; criterion c: 8 of 768, fails from 8; criterion e: 192 of 192, fails from 2",
          "criterion b on the 16 in-scope pilot orbits: 123 of 6,144, fails from 123", "criterion b on the 16 in-scope pilot orbits: 1,200 of 6,144, fails from 123",
          "the gate runs did not end within the registered number of starts"]
    bad = ["", None, "criterion b (typed by hand)", "criterion b: 15 of 768, fails from 16", "criterion e: 2 of 768, fails from 2",
           "criterion b: 19 of 768, fails from 8", "criterion c: 9 of 768, fails from 8; criterion b: 19 of 768, fails from 16",
           "criterion b: 19 of 768, fails from 16; criterion b: 19 of 768, fails from 16", "criterion b: 19 of 768, fails from 16.",
           "criterion b on the 16 in-scope pilot orbits: 122 of 6,144, fails from 123", "criterion b: 769 of 768, fails from 16"]
    assert [T.criterion_text_problem(t) for t in ok] == [None] * len(ok)
    assert all(T.criterion_text_problem(t) for t in bad)
    con = conclusion(None, analysed("N2", "met in full"), cfg=made_up_config(gate=False, criterion=ok[0]))
    assert "Set N1 was not run because the criteria of the horseshoe gate were not met (criterion b: 19 of 768, fails from 16)" in con["patterns"]["R"]["sentence"]
    with pytest.raises(SystemExit, match="does not have a form that lock section 6 fixes for the slot"):
        conclusion(None, analysed("N2", "met in full"), cfg=made_up_config(gate=False, criterion="criterion b (typed by hand)"))
    with pytest.raises(SystemExit, match="criterion_text is not entered"):
        conclusion(None, analysed("N2", "met in full"), cfg=made_up_config(gate=False, criterion=None))


def test_a_figure_that_the_rule_of_simulation_S5_withholds_is_not_listed_as_absent():
    """Review, blindness-and-sims lens. By the rule of row S5 a sentence can carry no figure; that is said, and it is
    not what 'not supplied' means."""
    cfg = with_made_up_figures(made_up_config())
    pred, table, curves, sel = build_set("U4", family="hidden", R=perfect, V=perfect, n=32)
    res = A.jsonable(A.analyse_set(cfg, "U4", pred, table, curves, sel))
    assert res["C"]["word"] == "not met" and res["sentences"]["C"].endswith("bar C not met.") and res["absent_clauses"] == []
    assert ("By the rule of simulation S5 this sentence carries no figure (the share of the draws of simulation S5 in which bar C was met at its "
            "development difference was 0.931; the figure is carried when that share is below 0.80).") in res["sentences"]["appended_clauses"]
    pred, table, curves, sel = build_set("K", R=offset(0.3), V=offset(0.02), n=32)
    res = A.jsonable(A.analyse_set(cfg, "K", pred, table, curves, sel))
    assert res["control"]["R"]["word"] == "not met" and res["absent_clauses"] == []
    assert ("By the rule of simulation S5 this sentence carries no figure (the chance in simulation S5 that the control check is missed by sampling "
            "alone was 0.0005; the figure is carried when that chance is above 0.10).") in res["sentences"]["appended_clauses"]
    # with a clause in the config the sentence carries it; with neither the absence is listed (outside a test run)
    cfg["simulation_figures"]["S5"]["clause_K"] = "A made-up figure; " + T.LOCK["S5_words"] + "."
    res = A.jsonable(A.analyse_set(cfg, "K", pred, table, curves, sel))
    assert res["sentences"]["K"].endswith("registered before the test; it says nothing about the cause of the miss observed.")
    res = A.jsonable(A.analyse_set(made_up_config(), "K", pred, table, curves, sel))
    assert any("simulation S5" in a for a in res["absent_clauses"])


# ---------------------------------------------------------------------------------------------
# example runs on made-up tables, written under results/137_round4_test/rehearsal_tables/
# ---------------------------------------------------------------------------------------------
EXAMPLES = {
    "case_01_both_forms_reach_the_mark": dict(sets={}, horizon={"N2": dict(lose=6, below=2, above=1), "N3": dict(lose=6),
                                                               "N1": dict(n_orbits=8, final=8000, horizons=(2000, 4000, 8000), lose=2)}),
    "case_02_form_V_only_narrow_N3": dict(sets={"N1": dict(family="hidden", R=constant, V=perfect), "N2": dict(family="hidden", R=constant, V=perfect, n_hier=12),
                                                "N3": dict(family="narrow", R=perfect, n_unstable=16, unstable_regular_rungs=9)},
                                          horizon={"N2": dict(lose=1), "N3": dict(lose=1)}),
    "case_03_no_transfer_control_missed": dict(sets={"N1": dict(family="smooth", R=offset(0.5)), "N2": dict(family="smooth", R=offset(-0.5), n_hier=12),
                                                     "K": dict(R=offset(0.3), V=offset(0.198), n=32),
                                                     "U4": dict(family="hidden", R=perfect, V=perfect, n=32)},
                                               horizon={"N2": dict(lose=6, incomplete=7), "N3": dict(lose=6, energy=1)}),
    "case_04_gate_not_met_U4_cut": dict(sets={"N2": dict(family="smooth", R=perfect, n_hier=12), "N3": dict(family="hidden", R=perfect, n=48, quota=48, n_unstable=16)},
                                        cfg=dict(gate=False, criterion="criterion d: 11 of 768, fails from 8", cuts=(1, 2)),
                                        not_run={"N1": "gate", "U4": "cut 2"}, horizon={"N2": dict(lose=6), "N3": dict(lose=6)},
                                        cost=COST_WITH_CUT_3),
    "case_05_mixed_and_uninformative": dict(sets={"N1": dict(family="smooth", R=perfect, V=lambda r50, z, i: np.where(np.arange(len(r50)) < 40, LADDER[0], r50), censored_below=40),
                                                  "N2": dict(family="smooth", R=offset(0.248), V=noisy(0.21), n_hier=12),
                                                  "N3": dict(family="smooth", R=perfect, incomplete=30, n_unstable=16)},
                                            cfg=dict(withdrawn=True)),
    # added with r4_sentences 1.3 (LOGBOOK.md entry 33, decision 2): an order bar that is not decided, with made-up figures of
    # simulation S1 in the config. N2: evaluation 1 inside the clause window (64 orbits, made-up shares); N1: evaluation 1 outside
    # it; N3: cut to 48 orbits, for which the made-up config says that S1 holds no stand-in family in the window.
    "case_06_order_not_decided_near_the_bar": dict(sets={"N2": dict(family="smooth", R=noisy(0.3), second={"R": perfect, "V": perfect}),
                                                         "N1": dict(family="smooth", R=perfect, second={"R": constant, "V": constant}),
                                                         "N3": dict(family="smooth", R=noisy(0.28), second={"R": perfect, "V": perfect}, n=48, quota=48)},
                                                   cfg=dict(cuts=(5,)), figures=True,
                                                   set_sentence_holds={"N2": [S1_IN + "0.30 to 0.60 of the samples; " + S1_SD + "0.050), and the level stops here"],
                                                                       "N1": [" over the five evaluations; " + S1_SD + "0.050), and the level stops here"],
                                                                       "N3": [" over the five evaluations; " + S1_NONE + "; " + S1_SD + "0.060), and the level stops here"]}),
}


def write_examples():
    base = A.MADE_UP_ROOT
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
    env.pop("RFI_UNSEAL_LOCKBOX", None)
    for case, spec in EXAMPLES.items():
        root = base / case
        cfg = made_up_config(n_boot=2000, n_shuffles=500, **spec.get("cfg", {}))
        if spec.get("figures"):
            cfg = with_made_up_figures(cfg)
        cfg["out_root"] = f"results/137_round4_test/rehearsal_tables/{case}"
        defaults = {"K": dict(R=offset(0.02), n=32), "U4": dict(family="hidden", R=constant, V=perfect, n=32),
                    "N2": dict(family="hidden", R=perfect, n_hier=12), "N3": dict(family="smooth", R=perfect, n_unstable=16),
                    "N1": dict(family="hidden", R=perfect)}
        defaults.update(spec["sets"])
        sets = {name: build_set(name, **kw) for name, kw in defaults.items() if name not in (spec.get("not_run") or {})}
        cfg_path = write_run(root, cfg, sets, horizon=spec.get("horizon"), not_run=spec.get("not_run"), cost=spec.get("cost"))
        lines = []
        for name in cfg["order_of_sets"]:
            r = subprocess.run([sys.executable, "-B", str(HERE / "r4_analyse.py"), "--config", str(cfg_path), "--set", name],
                               env=env, capture_output=True, text=True, cwd=str(ROOT))
            assert r.returncode == 0, r.stderr
            lines.append(r.stdout.strip().splitlines()[-1])
        r = subprocess.run([sys.executable, "-B", str(HERE / "r4_conclude.py"), "--config", str(cfg_path)], env=env, capture_output=True, text=True, cwd=str(ROOT))
        assert r.returncode == 0, r.stderr
        lines.append(r.stdout.strip().splitlines()[-1])
        (root / "LAST_LINES.txt").write_text(WHAT + "\n" + "\n".join(lines) + "\n")
        for name, texts in (spec.get("set_sentence_holds") or {}).items():          # the script stops when a text that the case is for is not printed
            sentence = json.loads((root / name / "analysis" / f"r4_analysis_{name}.json").read_text())["sentences"]["set"]
            con = (root / "r4_conclusion.md").read_text()
            for t in texts:
                assert sentence.count(t) == 2 and con.count(t) >= 2, (case, name, t)
        print(case)
        for ln in lines:
            print("   ", ln)
    (base / "README.md").write_text(
        WHAT + "\n\n# Made-up example runs of the round-4 analysis\n\n"
        "Written by `experiments/137_round4_test/test_r4_analysis.py --write-examples`. Every table in this folder was made up by that "
        "script; no orbit stands behind any number, and no number here is a result. Each case folder holds the tables of five sets in the "
        "formats of `INTERFACE.md` section 5, the analysis of each set (`<set>/analysis/`), the conclusion (`r4_conclusion.json`, `.md`) and "
        "the last lines that the two scripts printed (`LAST_LINES.txt`).\n\n" + "\n".join(f"- `{c}`" for c in EXAMPLES) + "\n")


if __name__ == "__main__":
    if "--write-examples" in sys.argv:
        write_examples()
    else:
        print(__doc__)
