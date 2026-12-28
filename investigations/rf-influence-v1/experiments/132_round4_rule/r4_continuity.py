"""Round 4, rule library: continuity table. Form R and form V on the text-fixed cloud against the
registered radius P of round 3, on the 512 in-scope orbits of the six round-3 test sets.

DEVELOPMENT DATA; HINDSIGHT. The verdicts of round 3 are those of the frozen script with the
registered P and are not changed by anything here. This table only shows how the two registered
forms of round 4 read on the same orbits and the same measured outcomes, so that the protocol of
round 4 can state in what sense the result of round 3 speaks for form R. Form V was formed with
the outcomes of these orbits in view; for it every number here is hindsight in the full sense.

Per set and per radius: median x, half width of x, share of near pairs right (definitions of
PROTOCOL_ROUND3.md section 2, as r4_stats.py implements them), and the statistic of every
round-3 bar with its side of the bar value. Each statistic is formed four times: with the radii
of the registered cloud (seed 1), with all of them times 0.99, times 1.01, and with the radii of
the second cloud (seed 2). (The tolerance rule of round 4 has a fifth evaluation, the second
code, which does not exist yet.)

Reads results/132_round4_rule/dev_per_orbit.csv (r4_dev_run.py) and, read-only, the tables of
results/110_round3_test/test_run/. Nothing is integrated.

Run:  ../../.env/bin/python -B r4_continuity.py
Writes results/132_round4_rule/continuity_tables.md and continuity.json.
"""
from __future__ import annotations

import json
import math

import numpy as np
import pandas as pd

import r4_dev as D
import r4_stats as S

BARS = [("A", "A1", "share of near pairs right minus that of one refitted radius", ">=", 0.10),
        ("A", "A2", "abs(median x)", "<=", 0.10),
        ("A", "A3", "balanced accuracy at rho = 1e-3, linearly unstable orbits counted as predicted \"not regular\"", ">=", 0.88),
        ("D", "D1", "abs(median x)", "<=", 0.15), ("D", "D2", "half width of x", "<=", 0.14),
        ("D", "D3", "half width of x over half width of log10 rho_50", "<=", 0.80),
        ("C2", "C2-1", "abs(median x)", "<=", 0.20), ("C2", "C2-2", "share of near pairs right minus that of one refitted radius", ">=", 0.03),
        ("L", "L1", "abs(median x)", "<=", 0.20), ("L", "L2", "share of near pairs right minus that of one refitted radius", ">=", 0.03),
        ("H", "H1", "abs(median x)", "<=", 0.25),
        ("U", "U1", "abs(median x)", "<=", 0.30), ("U", "U2", "share of near pairs right minus that of one refitted radius", ">=", 0.03)]
#: what the frozen reports of round 3 print for the registered P (REPORT_round3.md section 1), for the check of this script
FROZEN = {"A1": 0.160, "A2": 0.076, "A3": 0.919, "D1": 0.055, "D2": 0.049, "D3": 0.555, "C2-1": 0.142, "C2-2": 0.115, "L1": 0.048, "L2": 0.115, "H1": 0.167}
FROZEN_NEAR_RIGHT = {"A": (213, 256), "D": (372, 384), "C2": (165, 192), "L": (209, 253), "H": (401, 499), "U": (370, 496)}


def a3_table():
    """Orbit-level outcome of set A at the rung 0.001: measured yes for the 128 in-scope orbits (by
    key) and the count of measured yes among the 80 linearly unstable orbits (predicted "no")."""
    run = D.RUN / "A"
    t = pd.read_csv(run / "orbit_table.csv")
    c = pd.read_csv(run / "share_curves.csv")
    c = c[(c["which"] == "final") & (np.abs(c["rho"] - 1e-3) < 1e-12)]
    yes = dict(zip(c["orbit_id"], (c["n_regular_v2"] / c["n"]) >= 0.5))
    ins = t[t["in_scope"] == 1].reset_index(drop=True)
    uns = t[t["group"] == "linearly_unstable"]
    return np.array([bool(yes[i]) for i in ins["orbit_id"]]), np.array([bool(yes[i]) for i in uns["orbit_id"]])


def bar_value(what, recs, pred, cut_right, a3=None):
    st = S.score(recs, pred)
    if what.startswith("share"):
        return (st["near_right"] - cut_right) / st["near_pairs"]
    if what == "abs(median x)":
        return abs(st["median_x"])
    if what == "half width of x":
        return st["half_width_x"]
    if what.startswith("half width of x over"):
        xs = np.array([S.x_of(r, p) for r, p in zip(recs, pred)])
        lr = np.log10(np.array([r["rho50"] for r in recs]))[np.isfinite(xs)]
        return st["half_width_x"] / ((np.percentile(lr, 84) - np.percentile(lr, 16)) / 2)
    yes_in, yes_un = a3
    pred_yes = np.array([p is not None and math.isfinite(p) and 1e-3 <= p for p in pred])
    measured = np.concatenate([yes_in, yes_un])
    predicted = np.concatenate([pred_yes, np.zeros(len(yes_un), dtype=bool)])
    sens = (predicted & measured).sum() / measured.sum()
    spec = (~predicted & ~measured).sum() / (~measured).sum()
    return float((sens + spec) / 2)


def main():
    recs_all = D.all_records(D.R3_SETS)
    mine = pd.read_csv(D.OUT / "dev_per_orbit.csv").set_index("key")
    a3 = a3_table()
    radii = {"registered P of round 3": lambda r: float(r["P"]),
             "form R": lambda r: float(mine.loc[r["key"], "P_R"]), "form V": lambda r: float(mine.loc[r["key"], "P_V"]),
             "form R, second cloud": lambda r: float(mine.loc[r["key"], "P_R_cloud2"]), "form V, second cloud": lambda r: float(mine.loc[r["key"], "P_V_cloud2"])}
    out = {"sets": {}, "bars": {}, "per_orbit": {}}
    md = ["# Continuity table: forms R and V on the text-fixed cloud against the registered P of round 3\n",
          "Built by `experiments/132_round4_rule/r4_continuity.py`. Development data; hindsight; no verdict attaches to any number here. The verdicts of round 3 are those of the frozen "
          "script with the registered P. x = log10(measured rho_50 / predicted radius); x above 0 means that the prediction is too strict. A near pair is an (orbit, rung) pair with the rung "
          "within half a decade of rho_50. Registered cloud: 2,048 phases, 1,024 directions per phase, seed 1; second cloud: seed 2.\n",
          "## 1. Per set\n",
          "| Set | orbits | radius | median x | half width of x | near pairs right | share | share of one refitted radius | orbits within a factor 2 | the cap is the smaller radius |\n|---|---|---|---|---|---|---|---|---|---|"]
    for s in D.R3_SETS:
        recs = [r for r in recs_all if r["set"] == s]
        cut, kc = S.best_cut(recs)
        out["sets"][s] = {"orbits": len(recs), "C0_cut": cut, "C0_near_right": kc}
        for name, fn in radii.items():
            pred = [fn(r) for r in recs]
            st = S.score(recs, pred)
            capn = ""
            if name in ("form R", "form V"):
                capn = str(int(sum(mine.loc[r["key"], "cap_binds_" + name[-1]] == 1 for r in recs)))
            out["sets"][s][name] = {**st, "cap_binds": capn}
            md.append(f"| {s} | {len(recs)} | {name} | {st['median_x']:+.3f} | {st['half_width_x']:.3f} | {st['near_right']} of {st['near_pairs']} | {st['share_near_right']:.3f} | "
                      f"{kc / st['near_pairs']:.3f} | {st['within_factor_2']} | {capn} |")
        got = out["sets"][s]["registered P of round 3"]
        assert (got["near_right"], got["near_pairs"]) == FROZEN_NEAR_RIGHT[s], "the statistics of this script do not reproduce the frozen report of set " + s
    md.append("\nCheck of this script: with the registered P it returns the near pairs right of the frozen reports of round 3 for all six sets (" +
              ", ".join("%s %d of %d" % (s, *FROZEN_NEAR_RIGHT[s]) for s in D.R3_SETS) + ").\n")
    # ---- per-orbit difference of the radii
    md.append("## 2. Orbit by orbit: the form on the text-fixed cloud against the registered P\n")
    md.append("| Set | orbits | log10(form R / registered P): median | 16 % to 84 % | largest size, as a factor | orbits that differ by more than 5 % | by more than 10 % | "
              "log10(form V / registered P): median | 16 % to 84 % | orbits with form V below form R | equal | above |\n|---|---|---|---|---|---|---|---|---|---|---|---|")
    tot5 = tot10 = 0
    for s in list(D.R3_SETS) + ["all six"]:
        recs = recs_all if s == "all six" else [r for r in recs_all if r["set"] == s]
        reg = np.array([float(r["P"]) for r in recs])
        pr = np.array([float(mine.loc[r["key"], "P_R"]) for r in recs])
        pv = np.array([float(mine.loc[r["key"], "P_V"]) for r in recs])
        lr, lv = np.log10(pr / reg), np.log10(pv / reg)
        big = lr[np.argmax(np.abs(lr))]
        n5, n10 = int((np.abs(pr / reg - 1) > 0.05).sum()), int((np.abs(pr / reg - 1) > 0.10).sum())
        out["per_orbit"][s] = {"median_log10_R_over_reg": float(np.median(lr)), "p16": float(np.percentile(lr, 16)), "p84": float(np.percentile(lr, 84)),
                               "largest_relative": float(10 ** big - 1), "above_5_percent": n5, "above_10_percent": n10,
                               "median_log10_V_over_reg": float(np.median(lv)), "V_below_R": int((pv < pr).sum()), "V_equal_R": int((pv == pr).sum()), "V_above_R": int((pv > pr).sum())}
        md.append(f"| {s} | {len(recs)} | {np.median(lr):+.4f} | {np.percentile(lr, 16):+.4f} to {np.percentile(lr, 84):+.4f} | {100 * (10 ** big - 1):+.1f} % | {n5} | {n10} | "
                  f"{np.median(lv):+.3f} | {np.percentile(lv, 16):+.3f} to {np.percentile(lv, 84):+.3f} | {int((pv < pr).sum())} | {int((pv == pr).sum())} | {int((pv > pr).sum())} |")
    # ---- the round-3 bars
    md.append("\n## 3. The statistics behind the round-3 bars\n")
    md.append("\"Side\" says on which side of the round-3 bar value the statistic lies: \"met side\" or \"not-met side\". It is not a verdict. \"Four evaluations\": the radii of the registered cloud, "
              "all of them times 0.99, times 1.01, and the radii of the second cloud; \"one side\" means that the four lie on the same side. Set U was uninformative in round 3 whatever the "
              "radius; its two rows carry no verdict in any column.\n")
    md.append("| Bar | set | statistic | bar value | registered P: frozen report | registered P: this script | form R | side | four evaluations of form R (smallest to largest) | "
              "form V | side | four evaluations of form V |\n|---|---|---|---|---|---|---|---|---|---|---|---|")
    for s, name, what, op, val in BARS:
        recs = [r for r in recs_all if r["set"] == s]
        cut, kc = S.best_cut(recs)
        extra = a3 if name == "A3" else None
        row = {"set": s, "statistic": what, "op": op, "bar": val, "frozen_report": FROZEN.get(name)}

        def side(v):
            return "met side" if ((v >= val) if op == ">=" else (v <= val)) else "not-met side"

        v_reg = bar_value(what, recs, [radii["registered P of round 3"](r) for r in recs], kc, extra)
        row["registered P"] = v_reg
        if name in FROZEN:
            assert abs(v_reg - FROZEN[name]) < 6e-4, (name, v_reg)
        cells = []
        for form in ("form R", "form V"):
            base = np.array([radii[form](r) for r in recs])
            four = {"registered cloud": bar_value(what, recs, list(base), kc, extra), "times 0.99": bar_value(what, recs, list(base * 0.99), kc, extra),
                    "times 1.01": bar_value(what, recs, list(base * 1.01), kc, extra),
                    "second cloud": bar_value(what, recs, [radii[form + ", second cloud"](r) for r in recs], kc, extra)}
            sides = {side(v) for v in four.values()}
            row[form] = {**four, "side": side(four["registered cloud"]), "one_side": len(sides) == 1}
            sgn = "+" if what.startswith("share") else ""
            cells += [f"{four['registered cloud']:{sgn}.3f}", side(four["registered cloud"]),
                      f"{min(four.values()):{sgn}.3f} to {max(four.values()):{sgn}.3f}; " + ("one side" if len(sides) == 1 else "BOTH SIDES")]
        out["bars"][name] = row
        sgn = "+" if what.startswith("share") else ""
        md.append(f"| {name} | {s} | {what} | {'at least' if op == '>=' else 'at most'} {val:g} | " + (f"{FROZEN[name]:{sgn}.3f}" if name in FROZEN else "none printed here") +
                  f" | {v_reg:{sgn}.3f} | " + " | ".join(cells) + " |")
    same_R = [n for n, r in out["bars"].items() if n not in ("U1", "U2") and r["form R"]["side"] == "met side" and r["form R"]["one_side"]]
    same_V = [n for n, r in out["bars"].items() if n not in ("U1", "U2") and r["form V"]["side"] == "met side" and r["form V"]["one_side"]]
    out["bars_met_side_in_all_four_evaluations"] = {"form R": same_R, "form V": same_V}
    md.append(f"\n- Form R: the statistic lies on the met side of the round-3 bar value in all four evaluations for {len(same_R)} of the 11 bars of sets A, D, C2, L and H ({', '.join(same_R)}).")
    md.append(f"- Form V: for {len(same_V)} of the 11 ({', '.join(same_V)}).")
    dm = max(abs(out["sets"][s]["form R"]["median_x"] - out["sets"][s]["registered P of round 3"]["median_x"]) for s in D.R3_SETS)
    dh = max(abs(out["sets"][s]["form R"]["half_width_x"] - out["sets"][s]["registered P of round 3"]["half_width_x"]) for s in D.R3_SETS)
    ds = max(abs(out["sets"][s]["form R"]["share_near_right"] - out["sets"][s]["registered P of round 3"]["share_near_right"]) for s in D.R3_SETS)
    out["largest_change_form_R_against_registered_P"] = {"median_x": dm, "half_width_x": dh, "share_near_right": ds}
    md.append(f"- Largest change of a set statistic between the registered P and form R: {dm:.3f} in the median x, {dh:.3f} in the half width of x, {ds:.3f} in the share of near pairs right.")
    md.append("- The frozen-report column is `REPORT_round3.md`, section 1. This script reproduces each of those eleven values to the three digits printed.\n")
    (D.OUT / "continuity_tables.md").write_text("\n".join(md) + "\n")
    (D.OUT / "continuity.json").write_text(json.dumps(out, indent=1, default=float) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
