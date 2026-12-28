"""Shared helpers of the exploratory analyses of round 3 (experiment 120).

EXPLORATORY.  Nothing here was registered before the test; nothing computed with it is a
verdict or changes one.  The verdicts are those of the frozen script.

Reads only: the orbit tables, share curves and report JSONs under
results/110_round3_test/test_run/ and the checker's file under
results/110_round3_test/recompute/v_check/.  Imports no module of the campaign, runs no
pipeline entry point, integrates nothing.  Writes nothing by itself.

Definitions follow PROTOCOL_ROUND3.md, sections 2, 3.5, 3.6, 5.4, 7.2 and 7.3:
  x          log10(measured rho_50 / predicted radius), orbits with censoring code 0 only
  half width half of the 16 % to 84 % range (numpy's default percentile rule)
  near pair  (orbit, rung) with abs(log10(rung / rho_50)) <= 0.5 (1e-12 allowed)
  right      [rung <= predicted radius] equals [share >= 1/2]
  C0         one radius for every orbit: the cut with the most near pairs right
"""
import json
import math
import os

import numpy as np
import pandas as pd

SETS = ["A", "D", "C2", "L", "H", "U"]
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
TEST = os.path.join(ROOT, "results", "110_round3_test", "test_run")
OUT = os.path.join(ROOT, "results", "110_round3_test", "exploratory")
CHECKER_FILE = os.path.join(ROOT, "results", "110_round3_test", "recompute", "v_check",
                            "first_pass_code_of_agent_c_on_all_in_scope_orbits.jsonl")
CHECKER_BARS = os.path.join(ROOT, "results", "110_round3_test", "recompute", "v_check",
                            "v6_other_basis.json")

# Verdicts as the frozen script printed them (r3_conclusion.json is read and compared in
# load_verdicts(); this copy only fixes the order of the keys).
VERDICT_KEYS = ["A", "A-orbit", "D", "C2", "L", "H", "U"]

# The registered bars (PROTOCOL_ROUND3.md, section 7.3): name, set, statistic, sense, threshold.
BARS = [
    ("A1", "A", "diff_P_C0", ">=", 0.10),
    ("A2", "A", "abs_median_x", "<=", 0.10),
    ("A3", "A", "ba_ref", ">=", 0.88),
    ("D1", "D", "abs_median_x", "<=", 0.15),
    ("D2", "D", "half_width_x", "<=", 0.14),
    ("D3", "D", "ratio_half_widths", "<=", 0.80),
    ("C2-1", "C2", "abs_median_x", "<=", 0.20),
    ("C2-2", "C2", "diff_P_C0", ">=", 0.03),
    ("L1", "L", "abs_median_x", "<=", 0.20),
    ("L2", "L", "diff_P_C0", ">=", 0.03),
    ("H1", "H", "abs_median_x", "<=", 0.25),
    ("U1", "U", "abs_median_x", "<=", 0.30),
    ("U2", "U", "diff_P_C0", ">=", 0.03),
]
BAR_WORDS = {
    "diff_P_C0": "share of near pairs right of P minus that of one refitted radius",
    "abs_median_x": "abs(median x) of P",
    "ba_ref": "balanced accuracy at distance 0.001, linearly unstable orbits counted as predicted 'not regular'",
    "half_width_x": "half width of x of P",
    "ratio_half_widths": "half width of x of P divided by the half width of log10 rho_50 of the same orbits",
}
REFERENCE_RHO_A = 1e-3


def report_json(s):
    with open(os.path.join(TEST, s, "analysis", "r3_analysis_%s.json" % s)) as f:
        return json.load(f)


def load_verdicts():
    with open(os.path.join(TEST, "r3_conclusion.json")) as f:
        return json.load(f)


def orbit_table(s):
    return pd.read_csv(os.path.join(TEST, s, "orbit_table.csv"), low_memory=False)


def share_curves(s):
    return pd.read_csv(os.path.join(TEST, s, "share_curves.csv"), low_memory=False)


def share_matrix(tab, n_rungs):
    cols = ["share_v2_final_r%02d" % j for j in range(n_rungs)]
    return tab[cols].to_numpy(dtype=float)


def checker_values():
    """{set: {orbit id: record}} of the checker's run of agent c's first-pass code."""
    out = {}
    with open(CHECKER_FILE) as f:
        for line in f:
            r = json.loads(line)
            out.setdefault(r["set"], {})[r["orbit_id"]] = r
    return out


def half_width(v):
    v = np.asarray(v, dtype=float)
    return 0.5 * (np.percentile(v, 84) - np.percentile(v, 16))


def near_mask(rungs, rho50):
    """Boolean matrix (orbit, rung): the near pairs."""
    r = np.asarray(rungs, dtype=float)[None, :]
    return np.abs(np.log10(r / np.asarray(rho50, dtype=float)[:, None])) <= 0.5 + 1e-12


def cuts_of(rungs):
    r = list(rungs)
    return [r[0] / 2.0] + [math.sqrt(a * b) for a, b in zip(r[:-1], r[1:])] + [2.0 * r[-1]]


def set_statistics(s, pred=None, tab=None, rep=None):
    """Statistics of the bars of set s on its in-scope scored orbits.

    pred: predicted radii by orbit id (dict or Series); None takes column P of the orbit
    table (the registered radii).  The measured radii and shares are those of the table.
    """
    tab = orbit_table(s) if tab is None else tab
    rep = report_json(s) if rep is None else rep
    rungs = rep["rungs"]
    ins = tab[(tab["in_scope"] == 1) & (tab["complete"] == 1)].reset_index(drop=True)
    P = ins["P"].to_numpy(dtype=float) if pred is None else np.array([float(pred[o]) for o in ins["orbit_id"]])
    S = share_matrix(ins, len(rungs))
    rho50 = ins["rho50_v2_final"].to_numpy(dtype=float)
    code = ins["rho50_code_v2_final"].to_numpy(dtype=int)
    near = near_mask(rungs, rho50)
    yes = S >= 0.5
    r = np.asarray(rungs, dtype=float)[None, :]
    right_P = (r <= P[:, None]) == yes
    n_near = int(near.sum())
    n_right = int((right_P & near).sum())
    best_c, best_n = None, -1
    for c in cuts_of(rungs):
        n = int((((r <= c) == yes) & near).sum())
        if n > best_n:
            best_c, best_n = c, n
    ok = (code == 0) & np.isfinite(P) & (P > 0)
    x = np.log10(rho50[ok] / P[ok])
    lr = np.log10(rho50[ok])
    out = {
        "set": s, "in_scope_scored": int(len(ins)), "near_pairs": n_near,
        "near_right_P": n_right, "near_right_C0": best_n, "cut_C0": best_c,
        "near_P": n_right / n_near, "diff_P_C0": (n_right - best_n) / n_near,
        "n_x": int(ok.sum()), "median_x": float(np.median(x)), "abs_median_x": float(abs(np.median(x))),
        "half_width_x": float(half_width(x)), "half_width_log10_rho50": float(half_width(lr)),
        "ratio_half_widths": float(half_width(x) / half_width(lr)) if half_width(lr) > 0 else None,
        "spread_log10_rho50": float(np.percentile(np.log10(rho50[code == 0]), 84)
                                    - np.percentile(np.log10(rho50[code == 0]), 16)),
        "n_within_factor_2": int((np.abs(x) <= math.log10(2.0)).sum()),
    }
    if s == "A":
        j = int(np.argmin(np.abs(np.log10(np.asarray(rungs) / REFERENCE_RHO_A))))
        neg = tab[(tab["group"] == "linearly_unstable") & (tab["complete"] == 1)]
        Sn = share_matrix(neg, len(rungs))
        m_yes = np.concatenate([yes[:, j], Sn[:, j] >= 0.5])
        p_yes = np.concatenate([rungs[j] <= P, np.zeros(len(neg), dtype=bool)])
        tp = int((m_yes & p_yes).sum()); fn = int((m_yes & ~p_yes).sum())
        tn = int((~m_yes & ~p_yes).sum()); fp = int((~m_yes & p_yes).sum())
        out["ba_ref"] = 0.5 * (tp / (tp + fn) + tn / (tn + fp))
        out["ba_ref_counts_tp_fn_tn_fp"] = [tp, fn, tn, fp]
    return out


def bars_of(stats_by_set):
    """List of dicts: the thirteen bar statistics with the side of the bar on which each lies."""
    rows = []
    for name, s, key, op, thr in BARS:
        v = stats_by_set[s][key]
        met = (v >= thr) if op == ">=" else (v <= thr)
        rows.append({"bar": name, "set": s, "statistic": BAR_WORDS[key], "sense": op, "threshold": thr,
                     "value": v, "on_the_side_met": bool(met)})
    return rows


def md_table(header, rows):
    out = ["| " + " | ".join(header) + " |", "|" + "|".join(["---"] * len(header)) + "|"]
    for r in rows:
        out.append("| " + " | ".join(str(c) for c in r) + " |")
    return "\n".join(out) + "\n"


def sgn(v, nd=3):
    return ("%+." + str(nd) + "f") % v


# First line of every *_tables.md file, so that a table file opened alone shows its status.
TABLES_HEAD = ("Exploratory. These tables were not registered before the test; they decide nothing and "
               "change no verdict. Text and terms: README.md in this folder.\n\n")


def write_text(name, text):
    p = os.path.join(OUT, name)
    with open(p, "w") as f:
        f.write(text)
    return p


def write_json(name, obj):
    p = os.path.join(OUT, name)
    with open(p, "w") as f:
        json.dump(obj, f, indent=1)
        f.write("\n")
    return p
