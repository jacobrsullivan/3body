"""Experiment 112, step 6: the analysis script end to end, through tables in the pipeline's format.

DEVELOPMENT PHASE, EXPLORATORY. For each of the six sets a DEVELOPMENT stand-in is written as a
run folder in the form that experiments/110_round3_test/r3_tables.py writes (orbit_table.csv with
the columns orbit_id, verdict "stable" / "unstable", in_scope 0 / 1, out_of_scope_only_turns, the
candidate radii P, PE, rho_geo, rho_S2, C3 and the readings, E_perp, P_abstains, the strata
stratum_X_band, stratum_beta_band, large_displacement, X_nominal, beta, rho50_v2_final;
share_curves.csv with the columns set, orbit_id, which, horizon, rho, rho_index, n, n_regular_v2).
Then the script is called exactly as stage 3b of the pipeline calls it,
    r3_analyse.py --config <config> --set <set>
for A, D, C2, L, H and U, and once more with --conclude for the overall conclusion.

Stand-ins (all measured before; outcomes known; nothing of hpro114 is read):
  A   the 417 sampled orbits of the opened family (141 linearly stable, 276 linearly unstable)
  D   R3; to rehearse the second measurement the stored 1,000-period shares stand in for the
      main horizon and the stored 2,000-period shares of the 17 short-horizon orbits for the long one
  C2  R4
  L   the Lagrange development set (55 linearly stable, 9 linearly unstable)
  H   the hier114 development set (53 linearly stable, 7 linearly unstable)
  U   the hier114 development set again, with the bands of X of set U, and the 8,000-period
      second measurement of experiment 116 (8 orbits) as the registered second measurement
The config of this rehearsal is a development-phase config; it carries the key
"rehearsal_design_overrides" (a lower minimum number of orbits, ladders of unequal length
allowed), which the script refuses in the test phase.

Writes results/112_round3_stats/e2e/ (config_e2e.json, one run folder per set with the two
tables and analysis/, r3_conclusion.md) and results/112_round3_stats/end_to_end.md, .json.
Run from the campaign folder (about 1 minute, one process):
    .env/bin/python experiments/112_round3_stats/st06_end_to_end.py
"""
from __future__ import annotations

import contextlib
import io
import json
import sys
import time

import numpy as np
import pandas as pd

import st_lib as L

R = L.R
OUT_ROOT = "results/112_round3_stats/e2e"
RADII = ["PE", "rho_geo", "rho_S2", "rho_cov_c", "rho_cov_c_PE", "PN", "PEN", "rho_self", "aLb", "rho_geo_K1", "rho_first_prim"]
PASS = ["m1", "m2", "m3", "X", "q_in", "q_out", "beta", "q", "e", "E_perp", "N3", "X_band", "beta_band", "large_displacement", "stratum"]
# the names under which r3_run.py writes the strata and the family parameters
PIPELINE_NAMES = {"X_band": "stratum_X_band", "beta_band": "stratum_beta_band", "X": "X_nominal", "q_in": "par_q_in", "q_out": "par_q_out", "e": "par_e", "q": "par_q"}
OVERRIDES = {"min_in_scope": 10, "min_class": 5, "require_full_ladder": False, "min_neighbours_share": 0.0}


def to_pipeline(o, s, set_name, horizon, rho50_cols=("rho50", "rho50_code"), long=None, long_horizon=None):
    """(orbit_table, share_curves) in the column layout of r3_tables.py."""
    stable = o["linearly_stable"].to_numpy(bool)
    t = pd.DataFrame({"orbit_id": o["orbit"].astype(str), "set": set_name, "verdict": np.where(stable, "stable", "unstable"),
                      "in_scope": o["in_scope"].astype(int), "out_of_scope_only_turns": o["short_horizon_only"].astype(int)})
    for c in PASS:
        if c in o.columns:
            t[PIPELINE_NAMES.get(c, c)] = o[c].to_numpy()
    for c in RADII:
        if c in o.columns:
            t[c] = np.where(stable, pd.to_numeric(o[c], errors="coerce").to_numpy(float), 0.0)     # the pipeline writes 0 for a linearly unstable orbit
    # the pipeline writes the primary twice (P and PE), names it, marks abstentions and writes C3 for every orbit of the set
    t["P"], t["primary"], t["P_abstains"] = t["PE"], "PE", np.where(stable, 0.0, np.nan)
    t["C3"] = np.where(stable, float(R.REGISTERED[set_name]["c3"]), 0.0)
    t["prediction_kind"] = np.where(stable, "radius", "not_regular")
    t["rho50_v2_final"] = o[rho50_cols[0]].to_numpy() if rho50_cols[0] in o.columns else np.nan
    t["rho50_code_v2_final"] = o[rho50_cols[1]].to_numpy() if rho50_cols[1] in o.columns else np.nan
    t["complete"] = 1
    rungs = np.sort(np.unique(np.round(np.log10(s["rho"].to_numpy(float)), 9)))

    def curves(tab, which, hz):
        idx = np.searchsorted(rungs, np.round(np.log10(tab["rho"].to_numpy(float)), 9))
        c = pd.DataFrame({"set": set_name, "orbit_id": tab["orbit"].astype(str).to_numpy(), "which": which, "horizon": hz, "rho": tab["rho"].to_numpy(float),
                          "rho_index": idx, "n": tab["n"].to_numpy(int), "n_regular_v2": tab["n_regular"].to_numpy(int), "n_regular_off": tab["n_regular"].to_numpy(int)})
        if "level_shift_median" in tab.columns:
            c["level_shift_median"] = tab["level_shift_median"].to_numpy(float)
        return c
    c = curves(s, "final", horizon)
    if long is not None:
        c = pd.concat([c, curves(long, "long", long_horizon)], ignore_index=True)
    return t, c


def main():
    t0 = time.time()
    print("DEVELOPMENT PHASE, EXPLORATORY: end-to-end run of the analysis script on development stand-ins in the pipeline's table format; nothing here is a test.")
    root = L.ROOT / OUT_ROOT
    root.mkdir(parents=True, exist_ok=True)
    cfg = {"config_name": "e2e_dev_standins_of_experiment_112", "phase": "development_rehearsal",
           "status": "DEVELOPMENT PHASE. Development orbits with known outcomes stand in for the six test sets, to run experiments/110_round3_test/r3_analyse.py end to end. Nothing here is a test.",
           "out_root": OUT_ROOT, "sets": {}}
    tables = {}
    m = L.master()
    for name in ["A", "D", "C2", "L", "H", "U"]:
        o, s = L.stand_in(name)
        sc = {"analyse_as": name, "horizon": {"n_periods": 2000}, "rehearsal_design_overrides": dict(OVERRIDES)}
        if name == "D":
            # 1,000 periods as the main horizon and 2,000 as the long one, to rehearse the second measurement
            g = m[m["set"] == "R3"].set_index("orbit")
            o = o.copy()
            o["rho50_half"], o["rho50_code_half"] = g.loc[o["orbit"], "rho50_v2_half"].to_numpy(), g.loc[o["orbit"], "rho50_code_v2_half"].to_numpy()
            short_ids = o.loc[o["short_horizon_only"].astype(bool), "orbit"]
            t, c = to_pipeline(o, L.share_table("R3", "half"), name, 1000, ("rho50_half", "rho50_code_half"), s[s["orbit"].isin(short_ids)], 2000)
            sc["horizon"] = {"n_periods": 1000}
            sc["second_measurement"] = {"n_periods": 2000}
            sc["rehearsal_design_overrides"]["horizon"] = {"main": 2000, "long": 8000, "min_pairs": 10}
            sc["comment"] = "the stored 1,000-period shares stand in for the main horizon and the stored 2,000-period shares for the long one"
        elif name == "U":
            t, c = to_pipeline(o, s, name, 2000, long=L.hier_long(), long_horizon=8000)
            sc["second_measurement"] = {"n_periods": 8000}
            sc["comment"] = "hier114 DEVELOPMENT orbits stand in for the family hpro114; nothing of hpro114 is read"
        else:
            t, c = to_pipeline(o, s, name, 2000)
        run = root / name
        run.mkdir(parents=True, exist_ok=True)
        t.to_csv(run / "orbit_table.csv", index=False, float_format="%.17g")
        c.to_csv(run / "share_curves.csv", index=False, float_format="%.17g")
        cfg["sets"][name] = sc
        tables[name] = (len(t), len(c))
    cfg_path = root / "config_e2e.json"
    cfg_path.write_text(json.dumps(cfg, indent=1) + "\n")

    out = {"status": "DEVELOPMENT PHASE, exploratory", "config": str(cfg_path.relative_to(L.ROOT)), "sets": {}}
    md = ["# Experiment 112: the analysis script end to end on development stand-ins (DEVELOPMENT PHASE, EXPLORATORY)", "",
          "Written by `experiments/112_round3_stats/st06_end_to_end.py`. Each stand-in was written as `orbit_table.csv` and `share_curves.csv` in the column layout of `experiments/110_round3_test/r3_tables.py`, "
          "and `experiments/110_round3_test/r3_analyse.py --config results/112_round3_stats/e2e/config_e2e.json --set <set>` was called for each. **Development orbits; no verdict word below is a test result.** "
          "The config lowers the minimum numbers of orbits (key `rehearsal_design_overrides`, refused in the test phase); bars, statistics, strata and sentences are the registered ones.", "",
          "| set | stand-in | rows of the orbit table / of the share curves | return code | in scope scored | negative controls | bars (observed) | verdict line printed | equal to the direct call of step 2 |", "|---|---|---|---|---|---|---|---|---|"]
    standin = {"A": "opened family, 417 sampled orbits", "D": "R3 (1,000 periods as main, 2,000 as long)", "C2": "R4", "L": "Lagrange development set", "H": "hier114 development set", "U": "hier114 development set with the bands of set U"}
    direct = json.loads((L.OUT / "reproduce.json").read_text())["sets"] if (L.OUT / "reproduce.json").exists() else {}
    for name in ["A", "D", "C2", "L", "H", "U"]:
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            rc = R.main(["--config", str(cfg_path), "--set", name, "--boot", "2000"])
        res = json.loads((root / name / "analysis" / f"r3_analysis_{name}.json").read_text())
        bars = "; ".join(f"{b['id']} {'met' if b['met'] else 'not met'} ({L.fmt(b['observed'], 3, b['statistic'].startswith('diff'))})" for b in res["bars"])
        if res.get("orbit_level", {}).get("bar"):
            b = res["orbit_level"]["bar"]
            bars += f"; {b['id']} {'met' if b['met'] else 'not met'} ({L.fmt(b['observed'], 3)})"
        same = "-"
        d = (direct.get(name) or {}).get("in_scope")
        if d and name != "D":
            keys = [k for k in d["bar_statistics"] if d["bar_statistics"][k] is not None and res["bar_statistics"].get(k) is not None]
            diff = max(abs(d["bar_statistics"][k] - res["bar_statistics"][k]) for k in keys)
            same = f"yes ({len(keys)} statistics, largest difference {diff:.1e})" if diff < 1e-12 else f"NO ({diff:.1e})"
            assert diff < 1e-12, (name, diff)
        elif name == "D":
            same = "not compared (other horizons)"
        e = {"returncode": rc, "console": buf.getvalue().strip().splitlines(), "in_scope_scored": res["counts"]["in_scope_scored"], "negative_controls": res["counts"]["negative_controls_scored"],
             "verdict": res["verdict"]["set"], "sentence": res["verdict"]["sentence"], "bars": res["bars"], "orbit_level_verdict": (res.get("orbit_level") or {}).get("verdict"),
             "horizon": (res.get("horizon") or {}).get("verdict"), "second_measurement": res.get("second_measurement"), "strata_levels": {k: {lv: v["n"] for lv, v in b["levels"].items()} for k, b in (res.get("strata") or {}).items()},
             "primary": res.get("primary"), "rho50_check": res.get("rho50_check_against_table"), "design_notes": res.get("design_notes")}
        out["sets"][name] = e
        md.append(f"| {name} | {standin[name]} | {tables[name][0]} / {tables[name][1]} | {rc} | {e['in_scope_scored']} | {e['negative_controls']} | {bars} | {e['verdict']}" +
                  (f"; orbit-level: {e['orbit_level_verdict']}" if e["orbit_level_verdict"] else "") + (f"; horizon hypothesis: {e['horizon']}" if e["horizon"] else "") + f" | {same} |")
        assert rc == 0
        assert res["primary"]["source"] == "column PE of the orbit table" and res["primary"]["check_against_min_of_rho_geo_and_cap"]["orbits_that_differ_by_more_than_1e-9"] == 0
        assert res["rho50_check_against_table"]["consistent"], name
    md += ["", "In every run the column PE was compared with min(rho_geo, 1.41 / E_perp) computed by the script from the columns rho_geo and E_perp (no orbit differs), and rho_50 read from the share curves was compared with the column of the orbit table (consistent in all six).", ""]
    for name in ["L", "H", "U"]:
        md.append(f"Strata of set {name} (in-scope orbits per level): " + "; ".join(f"{k}: " + ", ".join(f"{lv} {n}" for lv, n in v.items()) for k, v in out["sets"][name]["strata_levels"].items()) + ".")
    sm = out["sets"]["U"]["second_measurement"]
    md += ["", f"Second measurement of set U (8,000 periods, rungs around the fall): {sm['orbits_scored']} orbits scored, median change of log10 rho_50 {sm['median_change_log10_rho50']:+.4f}, passed: {sm['passed']}.",
           f"Horizon hypothesis of set D (rehearsed with 1,000 and 2,000 periods): {out['sets']['D']['horizon']}.", ""]
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        rc = R.main(["--conclude", "--config", str(cfg_path)])
    con = json.loads((root / "r3_conclusion.json").read_text())
    out["conclusion"] = {"returncode": rc, "pattern": con["pattern"], "sentence": con["sentence"], "console": buf.getvalue().strip().splitlines()}
    md += ["## The overall conclusion as the script prints it on these development stand-ins", "", f"`r3_analyse.py --conclude --config ...` returned {rc}. Pattern: **{con['pattern']}** ({con['listing']}).", "", "> " + con["sentence"], "",
           "This is the wording for the pattern that the development stand-ins happen to give; it is shown to check the code path, and it is not a result.", ""]
    # the other patterns, from hypothetical verdicts, to show every sentence once
    md += ["## Every pattern of the conclusion, from hypothetical verdicts (wording check only)", ""]
    hyp = {"all sets": dict.fromkeys(R.CONCLUSION_SETS, "met"),
           "seen families only": {**dict.fromkeys(R.CONCLUSION_SETS, "met"), "U": "level only"},
           "catalogue families only": {**dict.fromkeys(R.CONCLUSION_SETS, "met"), "L": "not met", "U": "not met"},
           "none": dict.fromkeys(R.CONCLUSION_SETS, "not met"),
           "mixed": {**dict.fromkeys(R.CONCLUSION_SETS, "met"), "D": "not met"},
           # since version 2.1 of the script an uninformative set is never counted with the sets that missed their bars
           "mixed (one set uninformative, the others not met)": {**dict.fromkeys(R.CONCLUSION_SETS, "not met"), "H": "uninformative"}}
    out["conclusion_patterns"] = {}
    for want, v in hyp.items():
        got = R.conclude(v)
        assert got["pattern"] == want.split(" (")[0], (want, got["pattern"])
        out["conclusion_patterns"][want] = got
        md += [f"**{want}** ({got['listing']}):", "", "> " + got["sentence"], ""]
    out["seconds"] = round(time.time() - t0, 1)
    L.dump(out, L.OUT / "end_to_end.json")
    (L.OUT / "end_to_end.md").write_text("\n".join(md) + "\n")
    print("\n".join(md))
    print("seconds", out["seconds"])
    return 0


if __name__ == "__main__":
    sys.exit(main())
