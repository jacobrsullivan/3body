"""Experiment 110: checks of the round-3 pipeline code on DEVELOPMENT orbits.

DEVELOPMENT PHASE. This script is not part of the test pipeline and is not on the list of files
of the round-3 freeze. It touches development orbits only: the rows of
results/104_dev_master/dev_orbits.parquet (every id is asserted not to be a candidate of a test
set). It reads stored stage files of earlier runs and writes under
results/110_round3_test/dev_checks/.

    PY=.env/bin/python; E=experiments/110_round3_test
    nice -n 5 $PY $E/r3_dev_checks.py predict --workers 3      # about 25 CPU minutes
    nice -n 5 $PY $E/r3_dev_checks.py tables  --workers 3      # about 25 CPU minutes
    $PY $E/r3_dev_checks.py rehearsal                          # after the rehearsal run; seconds

predict     For the 401 development orbits of the sets opened, R2b, R3, R4, pilot1, pilot2 (the
            sets of experiment 105; R2 holds records of R2b orbits and is left out): the stored
            prep row is given to r3_predict.predict_orbit and the result is compared with the
            originals: c_j(phi) and the weights with results/105_refine_geometry/cmodes/, kappa, L
            and mu with the master table of experiment 104, K and m (both calculations) with
            results/105_refine_geometry/primitive.csv, every candidate radius with
            results/106_refine_judge/predictions.csv and design_sensitivity.csv.
tables      For the development sets R4 and R3 (R3 also with the extended ladder of experiment
            102): the linear excursion of every stored neighbour is computed with the function the
            pipeline uses (r3_workers.linear_for), the share curves and rho_50 are built with
            r3_tables.py and compared with the master table of experiment 104.
rehearsal   Compares the output of the rehearsal run (the folder `out_root` of
            config_rehearsal.json) with the stored predictions (experiment 106 for the catalogue
            sets, experiment 118 for every set), with the stored neighbour records of the same
            draws (experiments 080, 090, 113, 116) and with the stored development tables.
caps        (added 26 December 2026) For the 415 rows of results/118_cap_judge/orbit_radii.csv
            (seven development sets): the stored prep row is given to r3_predict.predict_orbit and
            rho_geo, E_perp, PE, PN, rho_S2 and the other radii are compared with that file. Also
            reports the three calculations of K and m, the scope and the abstentions per set.
c3          (added 26 December 2026) Writes results/110_round3_test/sets/C3_radii.json: comparator
            C3, one radius per test set, the median measured rho_50 of the development orbits of
            the same family. Development outcomes only; must be run before the freeze.
levelshift  (added 26 December 2026) The stratum "large displacement" on the 53 linearly stable
            development orbits of hier114: the median level shift of the sampler's draws at the
            rung nearest the predicted radius of the hashed predictions of experiment 116, against
            the count of results/118_cap_judge/verdict.md section 8.3 (26 of 53 above 0.05).
"""
from __future__ import annotations

import argparse
import collections
import json
import math
import sys
import time

sys.dont_write_bytecode = True
import r3_lib as RL  # noqa: E402
from r3_lib import ROOT  # noqa: E402

import numpy as np  # noqa: E402

OUT = RL.RESULTS / "dev_checks"
SETS_PREDICT = ("opened", "R2b", "R3", "R4", "pilot1", "pilot2")
FOLDERS = {
    "opened": ROOT / "results/080_lockbox/liliao_large__nonhier135445",
    "R2b": ROOT / "results/090_replication/R2b",
    "R3": ROOT / "results/090_replication/R3",
    "R4": ROOT / "results/090_replication/R4",
    "pilot1": ROOT / "results/070_regular_pilot/liliao_large__roadmap_case1",
    "pilot2": ROOT / "results/070_regular_pilot/liliao_large__roadmap_case2",
}
D_PILOT = ROOT / "results/102_round3_sets/D_pilot_neighbours.jsonl"
GEO = ROOT / "results/105_refine_geometry"
JUDGE = ROOT / "results/106_refine_judge"
BANNER = "DEVELOPMENT PHASE (checks of the pipeline code on development orbits; nothing here is a test result)"
J118 = ROOT / "results/118_cap_judge"
#: where the stored preparation rows of the seven development sets of experiment 118 are
CAPS_PREP = {
    "opened": ["results/080_lockbox/liliao_large__nonhier135445/prep.jsonl"],
    "R4": ["results/090_replication/R4/prep.jsonl"],
    "R3": ["results/090_replication/R3/prep.jsonl"],
    "R2b": ["results/090_replication/R2b/prep.jsonl"],
    "pilot2": ["results/070_regular_pilot/liliao_large__roadmap_case2/prep.jsonl"],
    "lagrange_all": ["results/113_lagrange_dev/dev_prep.jsonl", "results/111_lagrange_rehearsal/pilot_prep.jsonl"],
    "hier114": ["results/116_hier_dev/dev_prep.jsonl"],
}
CAPS_COLUMNS = ("rho_geo", "E_perp", "PE", "PN", "rho_S2", "rho_cov_c", "cap_E", "cap_N", "PEN", "rho_cov_c_PE",
                "rho_cov_c_PN", "N3", "kappa_exact", "h3_max")
#: comparator C3: which development sets of experiment 118 are "the development orbits of the same family"
C3_SOURCES = {
    "A": ["opened"], "D": ["R3"], "C2": ["R4", "pilot2"], "L": ["lagrange_all"], "H": ["hier114"],
    "U": ["hier114", "lagrange_all"],
}
C3_TEXT = {
    "A": "liliao_large/nonhier135445: the 141 linearly stable orbits sampled by opening 1",
    "D": "liliao_large/roadmap_case1: the 48 orbits of the replication set R3, merged ladder",
    "C2": "liliao_large/roadmap_case2: the 48 orbits of R4 and the 32 of pilot2",
    "L": "elliptic Lagrange family: the 48 development draws of experiment 113 and the 7 linearly stable pilot orbits of experiment 111",
    "H": "hier114: the 48 development draws of experiment 116 and the 5 linearly stable pilot orbits of experiment 114",
    "U": "no development orbit of hpro114 exists: the hier114 and the Lagrange development orbits together",
}


def master():
    import pandas as pd
    import r3_sets as S
    df = pd.read_parquet(S.MASTER)
    hit = set(df["orbit_id"]) & S.test_candidate_ids()
    assert not hit, f"{len(hit)} development orbits are listed as test candidates"
    return df


def prep_rows(name):
    return {r["id"]: r for r in RL.read_jsonl(FOLDERS[name] / "prep.jsonl") if r.get("status") == "ok"}


def rel(a, b):
    a, b = float(a), float(b)
    if a == b:
        return 0.0
    return abs(a - b) / max(abs(b), 1e-300)


# ---------------------------------------------------------------------------------------------
def predict_work(item):
    import r3_predict as P
    row = P.predict_orbit(item["item"])
    out = {"id": item["id"], "set": item["set"], "orbit_id": item["orbit_id"], "status": row.get("status"),
           "error": row.get("error"), "cpu_predict": row.get("cpu_predict")}
    if row.get("status") != "ok":
        return out
    m, j, prim, sens = item["master"], item["judge"], item["primitive"], item["sens"]
    # the stored mode projections of experiment 105
    z = np.load(GEO / "cmodes" / f"{item['set']}__{RL.safe_name(item['orbit_id'])}.npz")
    mp = P.mode_projections(item["item"]["prep"]["orb"], item["item"]["prep"]["twist"]["omega"])
    out["c_max_abs_diff_over_max_abs"] = float(np.max(np.abs(mp["c"] - z["c"])) / np.max(np.abs(z["c"])))
    out["w_max_abs_diff"] = float(np.max(np.abs(mp["w"] - z["w"])))
    for k_new, k_old, src in (("kappa_1", "kappa_1", m), ("kappa_2", "kappa_2", m), ("kappa_exact", "kappa_exact", m),
                              ("L", "L", m), ("L_half", "L_half_horizon", m), ("mu", "mu", m),
                              ("rho_S2", "rho_S2", j), ("aLb", "aLb", j), ("rho_self", "rho_self", j),
                              ("rho_cov", "rho_cov", j), ("rho_cov_c", "rho_cov_c", j), ("rho_geo", "rho_geo", j),
                              ("rho_geo_K1", "rho_geo_K1", j), ("rho_first_prim", "rho_first_prim", j),
                              ("S2", "S2_judge", j), ("rho_geo_dense", "geo_512dir_all_phases", sens)):
        out[f"rel_{k_new}"] = rel(row[k_new], src[k_old]) if src is not None and k_old in src else None
    for k in ("K_A", "m1_A", "m2_A", "K_B", "m1_B", "m2_B", "K_C", "m1_C", "m2_C", "km_agree", "K", "m_1", "m_2", "mismatch_A_at_K",
              "smallest_mismatch_A_other_K", "off_class_B_at_K", "smallest_off_class_B_other_K", "eigen_distance_B",
              "rotation_difference", "angle_defect_A", "in_scope", "out_of_scope_only_turns", "scope_off_line",
              "scope_angle_margin", "scope_turns", "turns_min", "angle_distance_min", "prediction_kind",
              "abstain_reason", "P_abstains", "P_infinite", "sigma_from_monodromy_equals_stored"):
        out[k] = row.get(k)
    out["K_stored_105"], out["m1_stored_105"], out["m2_stored_105"] = int(prim["prim_mult"]), int(prim["m_1"]), int(prim["m_2"])
    out["S2_pair_equal"] = bool(str(row.get("S2_pair")) == str(j.get("S2_pair")))
    out["turns_master"] = float(m["turns_slow_angle"])
    return out


def check_predict(workers, limit=0):
    import pandas as pd
    from rfi import jobs
    df = master()
    judge = pd.read_csv(JUDGE / "predictions.csv").set_index(["set", "orbit_id"])
    prim = pd.read_csv(GEO / "primitive.csv").set_index(["set", "orbit_id"])
    sens = pd.read_csv(JUDGE / "design_sensitivity.csv")
    sens = sens.set_index(["set", "orbit_id"]) if {"set", "orbit_id"} <= set(sens.columns) else None
    items = []
    for name in SETS_PREDICT:
        prep = prep_rows(name)
        sub = df[df["set"] == name]
        if limit:
            sub = sub.iloc[:limit]
        for _, r in sub.iterrows():
            p = prep[r["orbit_id"]]
            key = (name, r["orbit_id"])
            item = {"id": r["orbit_id"], "set": name, "prep": {"orb": p["orb"], "twist": p["twist"], "label": {"verdict": "stable"},
                                                              "refine": p.get("refine")},
                    "stored_label": None, "n_periods": int(r["n_final"]), "mid": int(r["n_half"]), "long": None,
                    "lin_seed_index": int(r["index_in_set"]), "scope": None}
            items.append({"id": f"{name}|{r['orbit_id']}", "set": name, "orbit_id": r["orbit_id"], "item": item,
                          "master": {k: float(r[k]) for k in ("kappa_1", "kappa_2", "kappa_exact", "L", "L_half_horizon", "mu",
                                                              "turns_slow_angle")},
                          "judge": {k: (judge.loc[key, k] if k == "S2_pair" else float(judge.loc[key, k]))
                                    for k in ("rho_S2", "aLb", "rho_self", "rho_cov", "rho_cov_c", "rho_geo", "rho_geo_K1",
                                              "rho_first_prim", "S2_judge", "S2_pair")},
                          "primitive": {k: prim.loc[key, k] for k in ("prim_mult", "m_1", "m_2")},
                          "sens": ({"geo_512dir_all_phases": float(sens.loc[key, "geo_512dir_all_phases"])}
                                   if sens is not None and key in sens.index else None)})
    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / ("predict_check.jsonl" if not limit else f"predict_check_limit{limit}.jsonl")
    RL.drop_error_lines(path)
    t0 = time.time()
    info = jobs.run(predict_work, items, path, workers=workers, log_every=50)
    rows = {r["id"]: r for r in RL.read_jsonl(path)}
    rows = [rows[i["id"]] for i in items if i["id"] in rows]
    P = pd.DataFrame(rows)
    P.to_csv(path.with_suffix(".csv"), index=False)
    ok = P[P["status"] == "ok"]
    s = {"status": BANNER, "orbits": len(items), "rows": len(P), "rows_ok": int(len(ok)),
         "errors": P[P["status"] != "ok"][["id", "error"]].to_dict("records"),
         "wall_seconds_now": time.time() - t0, "ran_now": info["ran"],
         "cpu_predict_seconds": {"sum": float(ok["cpu_predict"].sum()), "median": float(ok["cpu_predict"].median()),
                                 "max": float(ok["cpu_predict"].max()),
                                 "median_by_set": {k: float(v) for k, v in ok.groupby("set")["cpu_predict"].median().items()}},
         "largest_differences_from_the_originals": {
             c: {"max": float(ok[c].max()), "n_compared": int(ok[c].notna().sum())}
             for c in ["c_max_abs_diff_over_max_abs", "w_max_abs_diff"] + [c for c in ok.columns if c.startswith("rel_")]},
         "S2_pair_equal": int(ok["S2_pair_equal"].sum()),
         "K_and_m": {
             "both_calculations_agree": int((ok["km_agree"] == 1).sum()), "disagree": int((ok["km_agree"] == 0).sum()),
             "calculation_C_gives_the_K_of_A": int((ok["K_C"] == ok["K_A"]).sum()) if "K_C" in ok else None,
             "method_A_equals_stored_experiment_105": int(((ok["K_A"] == ok["K_stored_105"]) & (ok["m1_A"] == ok["m1_stored_105"])
                                                          & (ok["m2_A"] == ok["m2_stored_105"])).sum()),
             "by_set": {name: {f"K={int(k)}, m=({int(a)}, {int(b)})": int(n) for (k, a, b), n in
                               g[g["km_agree"] == 1].groupby(["K", "m_1", "m_2"]).size().items()}
                        for name, g in ok.groupby("set")},
             "method_A_mismatch_at_K_max": float(ok["mismatch_A_at_K"].max()),
             "method_A_smallest_mismatch_at_a_rejected_K": float(ok["smallest_mismatch_A_other_K"].min()),
             "method_B_off_class_at_K_max_for_K_above_1": float(ok.loc[ok["K_B"] > 1, "off_class_B_at_K"].max()) if (ok["K_B"] > 1).any() else None,
             "method_B_smallest_off_class_at_a_rejected_K": float(ok["smallest_off_class_B_other_K"].min()),
             "method_B_eigen_distance_max": float(ok["eigen_distance_B"].max()),
             "rotation_difference_max": float(ok["rotation_difference"].max())},
         "scope": {name: {"in_scope": int((g["in_scope"] == 1).sum()), "out_only_turns": int((g["out_of_scope_only_turns"] == 1).sum()),
                          "on_a_line": int((g["scope_off_line"] == 0).sum()), "angle_margin_fails": int((g["scope_angle_margin"] == 0).sum()),
                          "n": int(len(g))} for name, g in ok.groupby("set")},
         "turns_equal_master_where_omega_1_is_the_slower": float(np.max(np.abs(ok["turns_min"] - ok["turns_master"]))),
         "P_abstains": int((ok["P_abstains"] == 1).sum()), "P_infinite": int((ok["P_infinite"] == 1).sum()),
         "sigma_from_monodromy_differs_from_stored": int((ok["sigma_from_monodromy_equals_stored"] == 0).sum())}
    RL.write_json(path.with_name(path.stem + "_summary.json"), s)
    print(BANNER)
    print(json.dumps(s, indent=1, default=RL._default))
    return s


# ---------------------------------------------------------------------------------------------
def linear_work(item):
    import r3_workers as W
    out = {"id": item["id"], "orbit": item["orb"]["id"], "n": len(item["recs"])}
    t0 = time.process_time()
    lin = {}
    try:
        for r in item["recs"]:
            lin[r["id"]] = W.linear_for(item["orb"], r, item["base_seed"], item["horizons"], item["mu"])
        out["linear"], out["status"] = lin, "ok"
    except Exception as exc:  # noqa: BLE001
        out["status"], out["error"] = "error", repr(exc)[:300]
    out["cpu_seconds"] = time.process_time() - t0
    return out


def check_tables(workers, limit=0):
    import pandas as pd
    import r3_tables as T
    from rfi import jobs
    df = master()
    sh = pd.read_parquet(ROOT / "results/104_dev_master/dev_share_curves.parquet")
    OUT.mkdir(parents=True, exist_ok=True)
    res = {"status": BANNER, "sets": {}}
    for name in ("R4", "R3"):
        prep = prep_rows(name)
        sub = df[df["set"] == name]
        if limit:
            sub = sub.iloc[:limit]
        cfgu = json.loads((FOLDERS[name] / "config_used.json").read_text())
        cfg080 = cfgu.get("effective_config_080_layout") or cfgu["config"]
        base_seed = int(cfg080["o3"]["run"]["base_seed"])
        by = collections.defaultdict(list)
        for r in RL.read_jsonl(FOLDERS[name] / "neighbours.jsonl"):
            by[r["orbit"]].append(r)
        ext = collections.defaultdict(list)
        if name == "R3":
            for r in RL.read_jsonl(D_PILOT):
                ext[r["orbit"]].append(r)
        items = []
        for _, r in sub.iterrows():
            oid = r["orbit_id"]
            items.append({"id": f"{name}|{oid}", "orb": prep[oid]["orb"], "recs": by[oid] + ext.get(oid, []),
                          "base_seed": base_seed, "horizons": [int(r["n_half"]), int(r["n_final"])], "mu": float(r["mu"])})
        path = OUT / f"linear_{name}.jsonl"
        RL.drop_error_lines(path)
        t0 = time.time()
        info = jobs.run(linear_work, items, path, workers=workers, log_every=10)
        lin = {r["id"]: r for r in RL.read_jsonl(path)}
        cmp_rows, n_share, n_share_diff, cpu, n_lin = [], 0, 0, 0.0, 0
        for it, (_, r) in zip(items, sub.iterrows()):
            L = lin[it["id"]]
            assert L["status"] == "ok", L
            cpu += L["cpu_seconds"]
            n_lin += sum(1 for v in L["linear"].values() if v)
            oid = r["orbit_id"]
            row = {"set": name, "orbit_id": oid}
            for label, recs in (("own", by[oid]), ("merged", by[oid] + ext.get(oid, []))):
                for which, N in (("final", int(r["n_final"])), ("half", int(r["n_half"]))):
                    curve = T.share_curve(recs, N, float(r["mu"]), linear_table=L["linear"])
                    s = T.summarise(curve)
                    if label == "merged":
                        want = (r[f"rho50_v2_{which}"], r[f"rho50_code_v2_{which}"])
                        mine = sh[(sh["set"] == name) & (sh["orbit_id"] == oid)].set_index("rho")
                        for c in curve:
                            n_share += 1
                            n_share_diff += float(mine.loc[c["rho"], f"share_v2_{which}"]) != c["share_v2"]
                            if which == "final":
                                n_share += 1
                                n_share_diff += float(mine.loc[c["rho"], "share_off_final"]) != c["share_off"]
                        row[f"rho50_v2_{which}_equal"] = bool(float(want[0]) == s["rho50_v2"] and int(want[1]) == s["rho50_code_v2"])
                        if which == "final":
                            row["rho50_off_final_equal"] = bool(float(r["rho50_off_final"]) == s["rho50_off"]
                                                                and int(r["rho50_code_off_final"]) == s["rho50_code_off"])
                    elif which == "final":
                        row["rho50_v2_final_own_ladder_equal"] = bool(float(r["rho50_v2_final_own_ladder"]) == s["rho50_v2"]
                                                                      and int(r["rho50_code_v2_final_own_ladder"]) == s["rho50_code_v2"])
            cmp_rows.append(row)
        C = pd.DataFrame(cmp_rows)
        C.to_csv(OUT / f"tables_check_{name}.csv", index=False)
        res["sets"][name] = {"orbits": len(C), "neighbour_records": int(sum(len(i["recs"]) for i in items)),
                             "records_with_a_linear_excursion": int(n_lin),
                             "cpu_seconds_linear_excursions": cpu, "wall_seconds_now": time.time() - t0, "ran_now": info["ran"],
                             "shares_compared": int(n_share), "shares_that_differ": int(n_share_diff),
                             **{c: f"{int(C[c].sum())} of {len(C)}" for c in C.columns if c.endswith("_equal")}}
    RL.write_json(OUT / ("tables_check_summary.json" if not limit else f"tables_check_limit{limit}_summary.json"), res)
    print(BANNER)
    print(json.dumps(res, indent=1))
    return res


# ---------------------------------------------------------------------------------------------
STRIP = ("cpu_integrate", "cpu_indicators", "cpu_linear", "cpu_total", "wall_seconds", "linear", "id")
#: stored neighbour records of the generated development sets: (file, tag of the main runs), and of the 8,000-period runs
GEN_TWINS = {
    "dev_L": {"main": [("results/113_lagrange_dev/dev_neighbours.jsonl", "iso")], "long": [], "set118": "lagrange_all",
              "prep": "results/113_lagrange_dev/dev_prep.jsonl"},
    "dev_H": {"main": [("results/116_hier_dev/dev_neighbours.jsonl", "d116")], "long": [], "set118": "hier114",
              "prep": "results/116_hier_dev/dev_prep.jsonl"},
    "dev_U": {"main": [("results/116_hier_dev/dev_neighbours.jsonl", "d116")],
              "long": [("results/116_hier_dev/dev_horizon_neighbours.jsonl", "d116x8k")], "set118": "hier114",
              "prep": "results/116_hier_dev/dev_prep.jsonl"},
}
SET118 = {"opened": "opened", "R4": "R4", "R3": "R3"}


def _twins(files, orbits):
    out = collections.defaultdict(dict)
    for f, tag in files:
        for r in RL.read_jsonl(ROOT / f):
            if r["orbit"] in orbits and r["id"].split("|")[1] == tag:
                out[r["orbit"]][(int(r["rho_index"]), int(r["k"]))] = r
    return out


def _compare(mine, stored):
    """(records with a stored twin, equal field for field except timing, id and `linear`,
    linear excursions compared, of them equal). The pipeline stores a linear excursion only at the
    horizons where label v2 needs one; the stored records of experiments 113 and 116 hold one at
    every horizon. Each (record, horizon) that the pipeline stores is compared with the stored
    value of the same horizon."""
    n_cmp = n_same = n_lin = n_lin_same = 0
    for r in mine:
        t = stored.get(r["orbit"], {}).get((int(r["rho_index"]), int(r["k"])))
        if t is None:
            continue
        n_cmp += 1
        a = {k: v for k, v in r.items() if k not in STRIP}
        b = {k: v for k, v in t.items() if k not in STRIP}
        n_same += json.dumps(a, sort_keys=True) == json.dumps(b, sort_keys=True)
        if "linear" in t:
            for h, v in (r.get("linear") or {}).items():
                n_lin += 1
                n_lin_same += t["linear"].get(h) == v
    return n_cmp, n_same, n_lin, n_lin_same


def check_rehearsal():
    """The rehearsal run against stored development values."""
    import pandas as pd
    cfg, _, _ = RL.load_config(RL.HERE / "config_rehearsal.json")
    df = master().set_index(["set", "orbit_id"])
    judge = pd.read_csv(JUDGE / "predictions.csv").set_index(["set", "orbit_id"])
    r118 = pd.read_csv(J118 / "orbit_radii.csv").set_index(["set", "id"])
    root = ROOT / cfg["out_root"]
    res = {"status": BANNER, "config": cfg["config_name"], "sets": {}}
    worst, worst118 = collections.defaultdict(float), collections.defaultdict(float)
    tot = collections.Counter()
    for name, sc in cfg["sets"].items():
        run = root / name
        if not (run / "orbit_table.csv").exists():
            res["sets"][name] = {"missing": True}
            continue
        generated = sc["kind"].startswith("development_generated")
        pred = pd.read_csv(run / "predictions.csv")
        table = pd.read_csv(run / "orbit_table.csv")
        orbits = set(pred["orbit_id"])
        if generated:
            tw = GEN_TWINS[name]
            stored, stored_long = _twins(tw["main"], orbits), _twins(tw["long"], orbits)
            old_prep = {r["id"]: r for r in RL.read_jsonl(ROOT / tw["prep"])}
            set118 = tw["set118"]
        else:
            dev = sc["development_set"]
            stored, stored_long = _twins([(str((FOLDERS[dev] / "neighbours.jsonl").relative_to(ROOT)), "iso")], orbits), {}
            old_prep = prep_rows(dev)
            set118 = SET118[dev]
        mine = RL.read_jsonl(run / "neighbours.jsonl")
        mine_long = RL.read_jsonl(run / "neighbours_long.jsonl")
        n_cmp, n_same, n_lin, n_lin_same = _compare(mine, stored)
        l_cmp, l_same, l_lin, l_lin_same = _compare(mine_long, stored_long)
        tot.update(main_compared=n_cmp, main_equal=n_same, long_compared=l_cmp, long_equal=l_same,
                   linear_compared=n_lin + l_lin, linear_equal=n_lin_same + l_lin_same, records=len(mine), long_records=len(mine_long))
        rows = []
        n118 = 0
        for _, p in pred.iterrows():
            row = {"orbit_id": p["orbit_id"], "group": p["group"], "K": p["K"], "km_agree": p["km_agree"]}
            if not generated and p["linearly_stable"] == 1 and (dev, p["orbit_id"]) in judge.index:
                key = (dev, p["orbit_id"])
                for c in ("rho_S2", "aLb", "rho_self", "rho_cov", "rho_cov_c", "rho_geo", "rho_geo_K1", "rho_first_prim"):
                    row[f"rel_{c}"] = rel(p[c], judge.loc[key, c])
                    worst[c] = max(worst[c], row[f"rel_{c}"])
                for c_new, c_old in (("kappa_exact", "kappa_exact"), ("L", "L"), ("mu", "mu"), ("omega_1", "omega_1"),
                                     ("tau_11", "tau_11"), ("tau_12", "tau_12"), ("tau_22", "tau_22"), ("U", "U")):
                    row[f"rel_{c_new}"] = rel(p[c_new], df.loc[key, c_old])
                    worst[c_new] = max(worst[c_new], row[f"rel_{c_new}"])
            if p["linearly_stable"] == 1 and (set118, p["orbit_id"]) in r118.index:
                n118 += 1
                ref = r118.loc[(set118, p["orbit_id"])]
                for c in CAPS_COLUMNS:
                    row[f"rel118_{c}"] = rel(p[c], ref[c])
                    worst118[c] = max(worst118[c], row[f"rel118_{c}"])
                row["rel118_P_against_PE"] = rel(p["P"], ref["PE"])
                worst118["P_against_PE"] = max(worst118["P_against_PE"], row["rel118_P_against_PE"])
                t = table[table["orbit_id"] == p["orbit_id"]].iloc[0]
                if int(sc["n_neighbours"]) == 32 and t.get("complete") == 1:
                    row["rho50_pipeline"], row["rho50_stored_118"] = float(t["rho50_v2_final"]), float(ref["rho50"])
                    row["rho50_equal_stored"] = bool(rel(t["rho50_v2_final"], ref["rho50"]) < 1e-12 and int(t["rho50_code_v2_final"]) == int(ref["code"]))
            rows.append(row)
        prep_same = 0
        for r in RL.read_jsonl(run / "prep.jsonl"):
            if r["id"] in orbits:
                o = old_prep[r["id"]]
                prep_same += (json.dumps(r["orb"]["state0"]) == json.dumps(o["orb"]["state0"])
                              and (r.get("twist") or {}).get("tau") == (o.get("twist") or {}).get("tau")
                              and (r.get("twist") or {}).get("omega") == (o.get("twist") or {}).get("omega"))
        sel = json.loads((run / "selection.json").read_text())
        meta = json.loads((run / "tables_meta.json").read_text())
        plan = json.loads((run / "second_plan.json").read_text())["orbits"] if (run / "second_plan.json").exists() else None
        s = {"orbits": int(len(pred)), "groups": dict(collections.Counter(pred["group"])),
             "walked": sel["n_walked"], "walked_by_group": sel["walked_by_group"], "quota_state": sel["quota_state"],
             "counted_not_measured": sel["counted_not_measured"],
             "reference_state_and_twist_equal_the_stored_prep_rows": f"{prep_same} of {len(pred)}",
             "neighbour_records": len(mine), "neighbour_records_with_a_stored_twin": n_cmp,
             "of_them_equal_field_for_field_except_timing_id_and_linear": n_same,
             "linear_excursions_compared_with_the_stored_value_of_the_same_horizon": n_lin, "of_them_equal_linear": n_lin_same,
             "status_counts": dict(collections.Counter(r["status"] for r in mine)),
             "long_records": len(mine_long), "long_records_with_a_stored_twin": l_cmp, "of_them_equal": l_same,
             "orbits_compared_with_experiment_118": n118,
             "rho50_equal_the_stored_radius_of_experiment_118": (f"{sum(bool(r.get('rho50_equal_stored')) for r in rows)} of "
                                                                 f"{sum('rho50_equal_stored' in r for r in rows)}"),
             "orbit_table_rows": int(len(table)), "orbit_table_complete": int(table["complete"].sum()),
             "recheck": meta.get("recheck"), "second_measurement": meta.get("second_measurement"),
             "verdict_differs_from_the_stored_label": int((pred["verdict_equals_stored"] == 0).sum()) if "verdict_equals_stored" in pred else None,
             "strata": {c: dict(collections.Counter(str(v) for v in pred.loc[pred["group"] == "in_scope", c]))
                        for c in ("X_band", "beta_band", "large_displacement") if c in pred},
             "per_orbit": rows}
        if plan is not None and name == "dev_U":
            hz = {o["id"]: o["rungs"] for o in json.loads((ROOT / "results/116_hier_dev/dev_horizon.json").read_text())["orbits"]}
            s["second_measurement_rungs_equal_those_of_experiment_116"] = (
                f"{sum(plan[o]['rungs'] == hz.get(o) for o in plan)} of {len(plan)}")
        if not generated:
            s["rho50_v2_final"] = {r["orbit_id"]: [r.get("rho50_v2_final"), r.get("rho50_code_v2_final")] for _, r in table.iterrows()}
        res["sets"][name] = s
    res["largest_relative_difference_from_experiment_106_and_the_master_table"] = dict(worst)
    res["largest_relative_difference_from_experiment_118"] = dict(worst118)
    res["predictions_equal_experiment_106_to_1e-9"] = bool(worst and all(worst[c] < 1e-9 for c in
                                                                         ("rho_S2", "aLb", "rho_self", "rho_cov", "rho_cov_c", "rho_geo",
                                                                          "rho_geo_K1", "rho_first_prim")))
    res["predictions_equal_experiment_118_to_1e-9"] = bool(worst118 and all(v < 1e-9 for v in worst118.values()))
    res["totals"] = dict(tot)
    RL.write_json(root / "rehearsal_check.json", res)
    print(BANNER)
    print(json.dumps({k: ({n: {kk: vv for kk, vv in v.items() if kk != "per_orbit"} for n, v in res["sets"].items()} if k == "sets" else v)
                      for k, v in res.items()}, indent=1, default=RL._default))
    return res


# ---------------------------------------------------------------------------------------------
# added 26 December 2026: the caps, comparator C3, the stratum "large displacement"
# ---------------------------------------------------------------------------------------------
def caps_work(item):
    import r3_predict as P
    row = P.predict_orbit(item["item"])
    out = {"id": item["id"], "set": item["set"], "orbit_id": item["orbit_id"], "status": row.get("status"),
           "error": row.get("error"), "cpu_predict": row.get("cpu_predict")}
    if row.get("status") != "ok":
        return out
    for c in CAPS_COLUMNS:
        out[c] = row.get(c)
        out[f"rel_{c}"] = rel(row[c], item["ref"][c])
    for k in ("P", "P_dense", "rho_geo_dense", "E_perp_dense", "PE_binds", "PN_binds", "K_A", "K_B", "K_C", "m1_A", "m2_A",
              "m1_B", "m2_B", "m1_C", "m2_C", "km_agree", "K", "in_scope", "out_of_scope_only_turns", "scope_off_line",
              "scope_angle_margin", "scope_turns", "prediction_kind", "abstain_reason", "P_abstains", "P_infinite",
              "E_perp_turning_points", "E_perp_eig_miss", "E_perp_report_apart", "twist_shifted_start", "alignment_C"):
        out[k] = row.get(k)
    return out


def check_caps(workers, limit=0):
    """The 415 rows of results/118_cap_judge/orbit_radii.csv against the pipeline."""
    import pandas as pd
    import r3_sets as S
    from rfi import jobs
    ref = pd.read_csv(J118 / "orbit_radii.csv")
    RL.refuse_unfrozen(list(ref["id"]), "check")
    assert not any(S.is_test_or_blind_id(i) for i in ref["id"])
    assert not (set(ref["id"]) & S.test_candidate_ids()), "a row of orbit_radii.csv is a test candidate"
    m = pd.read_parquet(S.MASTER).set_index(["set", "orbit_id"])
    items, missing = [], collections.Counter()
    for name, files in CAPS_PREP.items():
        prep = {}
        for f in files:
            for r in RL.read_jsonl(ROOT / f):
                if r.get("status") == "ok":
                    prep.setdefault(r["id"], r)
        sub = ref[ref["set"] == name]
        if limit:
            sub = sub.iloc[:limit]
        for k, (_, r) in enumerate(sub.iterrows()):
            p = prep.get(r["id"])
            if p is None or (p.get("twist") or {}).get("status") != "ok":
                missing[name] += 1
                continue
            key = (name, r["id"])
            n_final, n_half, idx = (int(m.loc[key, "n_final"]), int(m.loc[key, "n_half"]), int(m.loc[key, "index_in_set"])) \
                if key in m.index else (2000, 1000, k)
            item = {"id": r["id"], "set": name, "prep": {"orb": p["orb"], "twist": p["twist"], "label": {"verdict": "stable"},
                                                        "refine": p.get("refine")},
                    "stored_label": None, "n_periods": n_final, "mid": n_half, "long": None, "lin_seed_index": idx, "scope": None}
            items.append({"id": f"{name}|{r['id']}", "set": name, "orbit_id": r["id"], "item": item,
                          "ref": {c: float(r[c]) for c in CAPS_COLUMNS}})
    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / ("caps_check.jsonl" if not limit else f"caps_check_limit{limit}.jsonl")
    RL.drop_error_lines(path)
    t0 = time.time()
    info = jobs.run(caps_work, items, path, workers=workers, log_every=50)
    rows = {r["id"]: r for r in RL.read_jsonl(path)}
    rows = [rows[i["id"]] for i in items if i["id"] in rows]
    P = pd.DataFrame(rows)
    P.to_csv(path.with_suffix(".csv"), index=False)
    ok = P[P["status"] == "ok"]
    five = ["rel_rho_geo", "rel_E_perp", "rel_PE", "rel_PN", "rel_rho_S2"]
    dense = ok[np.isfinite(ok["P_dense"].astype(float)) & np.isfinite(ok["P"].astype(float))]
    s = {"status": BANNER, "rows_of_orbit_radii_csv": int(len(ref)) if not limit else None, "rows_prepared_from_stored_rows": len(items),
         "rows_without_a_stored_prep_row_with_twist_ok": dict(missing), "rows_ok": int(len(ok)),
         "errors": P[P["status"] != "ok"][["id", "error"]].to_dict("records"),
         "largest_relative_difference": {c[4:]: {"max": float(ok[c].max()), "n_compared": int(ok[c].notna().sum())}
                                         for c in ok.columns if c.startswith("rel_")},
         "largest_relative_difference_of_rho_geo_E_perp_PE_PN_rho_S2": float(ok[five].max().max()),
         "all_five_within_1e-9": bool(ok[five].max().max() < 1e-9),
         "by_set": {name: {"orbits": int(len(g)), "largest_relative_difference_of_the_five": float(g[five].max().max()),
                           "K_and_m_three_calculations_agree": int((g["km_agree"] == 1).sum()),
                           "K_values": {str(k): int(v) for k, v in g["K"].value_counts().items()},
                           "in_scope": int((g["in_scope"] == 1).sum()),
                           "out_of_scope_only_by_the_20_turn_condition": int((g["out_of_scope_only_turns"] == 1).sum()),
                           "PE_binds": int((g["PE_binds"] == 1).sum()), "PN_binds": int((g["PN_binds"] == 1).sum()),
                           "P_abstains": int((g["P_abstains"] == 1).sum()), "P_infinite": int((g["P_infinite"] == 1).sum()),
                           "E_perp_turning_points_max": int(g["E_perp_turning_points"].max()),
                           "E_perp_reported_apart": int((g["E_perp_report_apart"] == 1).sum()),
                           "twist_from_a_shifted_start": int((g["twist_shifted_start"] == 1).sum())}
                    for name, g in ok.groupby("set")},
         "dense_cloud": {"orbits": int(len(dense)),
                         "P_dense_differs_from_P_by_more_than_10_percent": int((np.abs(np.log(dense["P_dense"].astype(float) / dense["P"].astype(float))) > math.log(1.1)).sum()),
                         "largest_factor": float(np.exp(np.abs(np.log(dense["P_dense"].astype(float) / dense["P"].astype(float))).max()))},
         "smallest_alignment_of_calculation_C": float(ok["alignment_C"].min()),
         "cpu_predict_seconds": {"sum": float(ok["cpu_predict"].sum()), "median": float(ok["cpu_predict"].median()),
                                 "max": float(ok["cpu_predict"].max()),
                                 "median_by_set": {k: float(v) for k, v in ok.groupby("set")["cpu_predict"].median().items()}},
         "wall_seconds_now": time.time() - t0, "ran_now": info["ran"]}
    RL.write_json(path.with_name(path.stem + "_summary.json"), s)
    print(BANNER)
    print(json.dumps(s, indent=1, default=RL._default))
    return s


def write_c3():
    """Comparator C3: one radius per test set, fixed from development data. For each test set the
    median of the measured rho_50 (label v2, 2,000 periods; a censored value enters with its coded
    value) over all linearly stable development orbits of the same family, as
    results/118_cap_judge/orbit_radii.csv lists them. Set U has no development orbit: the hier114
    and the Lagrange development orbits together (decision U1). For information the file also
    holds the median over the development orbits that are in scope by the pipeline's scope
    condition (results/110_round3_test/dev_checks/caps_check.csv). The analysis script
    r3_analyse.py holds the same six numbers and compares the column C3 with them. Written to
    results/110_round3_test/sets/C3_radii.json."""
    import pandas as pd
    import r3_sets as S
    f = J118 / "orbit_radii.csv"
    ref = pd.read_csv(f)
    assert not any(S.is_test_or_blind_id(i) for i in ref["id"])
    assert not (set(ref["id"]) & S.test_candidate_ids()), "a row of orbit_radii.csv is a test candidate"
    sc_file = OUT / "caps_check.csv"
    if not sc_file.exists():
        raise SystemExit("run `r3_dev_checks.py caps` first: the scope of every development orbit is read from its output")
    c = pd.read_csv(sc_file)
    if len(c) != len(ref) or not (c["status"] == "ok").all():
        raise SystemExit("caps_check.csv does not hold every row of orbit_radii.csv")
    scope = {(a, b): int(v) for a, b, v in zip(c["set"], c["orbit_id"], c["in_scope"])}
    radii = {}
    for key, sets in C3_SOURCES.items():
        sub = ref[ref["set"].isin(sets)]
        ins = sub[[scope[(a, b)] == 1 for a, b in zip(sub["set"], sub["id"])]]
        radii[key] = {"C3": float(np.median(sub["rho50"])), "n_orbits": int(len(sub)), "development_sets": sets,
                      "development_orbits": C3_TEXT[key],
                      "n_orbits_with_a_censored_radius": int((sub["code"] != 0).sum()),
                      "rho50_16_50_84_percent": [float(v) for v in np.percentile(sub["rho50"], [16, 50, 84])],
                      "for_information_median_over_the_in_scope_orbits_only": float(np.median(ins["rho50"])),
                      "for_information_n_in_scope": int(len(ins))}
    obj = {"status": "DEVELOPMENT PHASE. Comparator C3 of round 3: one radius per test set, fixed from development data "
                     "before the freeze. Nothing here is a test result; no orbit of a test set was read.",
           "rule": " ".join(write_c3.__doc__.split()),
           "source": "results/118_cap_judge/orbit_radii.csv", "source_sha256": RL.sha256(f),
           "columns_used": ["set", "id", "rho50", "code"],
           "scope_from": "results/110_round3_test/dev_checks/caps_check.csv, column in_scope", "scope_from_sha256": RL.sha256(sc_file),
           "radii": radii}
    out = RL.RESULTS / "sets" / "C3_radii.json"
    RL.write_json(out, obj)
    print(BANNER)
    print(json.dumps({k: {"C3": v["C3"], "n": v["n_orbits"], "in_scope_only": v["for_information_median_over_the_in_scope_orbits_only"],
                          "n_in_scope": v["for_information_n_in_scope"]} for k, v in radii.items()}, indent=1))
    print("SHA-256 of C3_radii.json:", RL.sha256(out))
    return obj


#: comparator NN: the development sets of experiment 118 whose orbits lie on the mass grid of a catalogue test set
NN_SOURCES = {"A": ("liliao_large", "nonhier135445", ["opened"]), "D": ("liliao_large", "roadmap_case1", ["R3"]),
              "C2": ("liliao_large", "roadmap_case2", ["R4", "pilot2"])}
NN_FAR_ABOVE = 10


def write_nn():
    """Reported comparator NN (review finding leakage-3; no bar). For the catalogue sets A, D and
    C2, whose orbits lie on a grid in the masses of bodies 1 and 2: the prediction for an orbit is
    the measured rho_50 of the nearest development orbit of the same family that has a radius
    inside its ladder (results/118_cap_judge/orbit_radii.csv, code 0). It uses nothing of the
    orbit but its two masses. Distance: the larger of the two mass differences, each divided by
    the grid step of the family (the median difference between consecutive distinct mass values
    of the family's records in data/derived/orbit_index.parquet; ids and masses only). The file
    names no orbit id in plain text: each development orbit carries the opening 12 hexadecimal
    characters of the SHA-256 of its id, so that a rehearsal on development orbits can leave the
    orbit itself out. Also written, for the protocol: the same comparison inside the development
    sets with each orbit left out in turn. Written to results/110_round3_test/sets/NN_reference.json."""
    import pandas as pd
    import r3_sets as S
    f = J118 / "orbit_radii.csv"
    ref = pd.read_csv(f)
    assert not any(S.is_test_or_blind_id(i) for i in ref["id"])
    assert not (set(ref["id"]) & S.test_candidate_ids()), "a row of orbit_radii.csv is a test candidate"
    ix = pd.read_parquet(ROOT / "data/derived/orbit_index.parquet", columns=["record_id", "subset", "is_view"])
    hw = lambda x: float((np.quantile(x, .84) - np.quantile(x, .16)) / 2)      # noqa: E731
    sets = {}
    for key, (source, subset, devsets) in NN_SOURCES.items():
        fam = ix[(ix["subset"] == subset) & (~ix["is_view"])]["record_id"].tolist()
        F = np.array([S.masses_of_id(i) for i in fam])
        step = [float(np.median(np.diff(np.unique(F[:, 0])))), float(np.median(np.diff(np.unique(F[:, 1]))))]
        step = [float(f"{v:.6g}") for v in step]
        sub = ref[ref["set"].isin(devsets)].drop_duplicates("id")
        ins = sub[(sub["code"] == 0)].reset_index(drop=True)
        rows = [[*S.masses_of_id(i), float(r), S.id_key(i)] for i, r in zip(ins["id"], ins["rho50"])]
        # leave one out inside the development set (orbits with a positive finite PE, as the reviewer scored them)
        sc_ = ins[(ins["PE"] > 0) & np.isfinite(ins["PE"])].reset_index(drop=True)
        lr = np.log10(sc_["rho50"].to_numpy(float))
        x_p = lr - np.log10(sc_["PE"].to_numpy(float))
        G = np.array([S.masses_of_id(i) for i in sc_["id"]]) / np.array(step)
        Dm = np.abs(G[:, None, :] - G[None, :, :]).max(axis=2)
        np.fill_diagonal(Dm, 1e9)
        j = Dm.argmin(axis=1)
        x_nn = lr - lr[j]
        sets[key] = {"family": f"{source}/{subset}", "development_sets": devsets, "grid_step": step,
                     "n_development_orbits_with_a_radius_inside_the_ladder": int(len(rows)),
                     "leave_one_out_on_the_development_orbits": {
                         "orbits": int(len(sc_)), "median_grid_steps_to_the_nearest_other": float(np.median(Dm.min(axis=1))),
                         "half_width_of_x_P": hw(x_p), "half_width_of_x_NN": hw(x_nn), "half_width_of_x_one_radius": hw(lr - np.median(lr)),
                         "median_x_P": float(np.median(x_p)), "median_x_NN": float(np.median(x_nn)),
                         "within_a_factor_2_P": int((np.abs(x_p) <= math.log10(2)).sum()), "within_a_factor_2_NN": int((np.abs(x_nn) <= math.log10(2)).sum())},
                     "columns": ["mass of body 1", "mass of body 2", "measured rho_50", "fingerprint of the id"], "orbits": rows}
    obj = {"status": "DEVELOPMENT PHASE. Reference table of the reported comparator NN of round 3, fixed from development data "
                     "before the freeze. Nothing here is a test result; no orbit of a test set was read.",
           "rule": " ".join(write_nn.__doc__.split()),
           "source": "results/118_cap_judge/orbit_radii.csv", "source_sha256": RL.sha256(f),
           "far_above_grid_steps": NN_FAR_ABOVE, "sets": sets}
    out = RL.RESULTS / "sets" / "NN_reference.json"
    RL.write_json(out, obj)
    print(BANNER)
    print(json.dumps({k: {kk: vv for kk, vv in v.items() if kk != "orbits"} for k, v in sets.items()}, indent=1))
    print("SHA-256 of NN_reference.json:", RL.sha256(out))
    return obj


def levelshift_work(item):
    import r3_predict as P
    out = {"id": item["id"]}
    for name, radius in item["radii"].items():
        got = P.level_shift_at(item["orb"], radius, item["ladder"], item["n"], item["base_seed"])
        out[name] = got
    return out


def check_levelshift(workers):
    """The stratum "large displacement" on the hier114 development set, three ways:
    (a) as the pipeline computes it: median level shift of the sampler's 32 draws at the rung
        nearest the predicted radius, before any neighbour run (r3_predict.level_shift_at);
    (b) from the stored neighbour records: median of the field level_shift at the same rung
        (results/118_cap_judge/hier_share_curves.csv);
    (c) as results/118_cap_judge/verdict.md section 8.3 computed its count of 26 of 53: the stored
        per-rung medians interpolated in log-log at the predicted radius.
    The predicted radii are those of the hashed file results/116_hier_dev/dev_predictions.json
    (rho_geo, and PE = the primary)."""
    import pandas as pd
    from rfi import jobs
    d116 = ROOT / "results/116_hier_dev"
    sha = (d116 / "dev_predictions.sha256").read_text().split()[0]
    assert RL.sha256(d116 / "dev_predictions.json") == sha, "dev_predictions.json does not have its recorded SHA-256"
    pred = {o["id"]: o for o in json.loads((d116 / "dev_predictions.json").read_text())["orbits"]}
    prep = {r["id"]: r for r in RL.read_jsonl(d116 / "dev_prep.jsonl") if r.get("status") == "ok"}
    cfg, _, _ = RL.load_config(RL.HERE / "config_round3.json")
    ladder = [float(r) for r in cfg["sets"]["H"]["rho_ladder"]]
    base_seed = int(RL.frozen_config(cfg)["o3"]["run"]["base_seed"])
    ids = [i for i, o in pred.items() if o.get("group") == "in_scope"]
    RL.refuse_unfrozen(ids, "check")
    items = [{"id": i, "orb": prep[i]["orb"], "radii": {"rho_geo": pred[i]["prediction"]["rho_geo"], "PE": pred[i]["PE"]}, "ladder": ladder,
              "n": 32, "base_seed": base_seed} for i in ids]
    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / "levelshift_check.jsonl"
    if path.exists():
        path.unlink()
    jobs.run(levelshift_work, items, path, workers=workers, log_every=20)
    got = {r["id"]: r for r in RL.read_jsonl(path)}
    cur = pd.read_csv(J118 / "hier_share_curves.csv")
    rows = []
    for i in ids:
        g = cur[cur["id"] == i].sort_values("rho")
        g = g[np.isfinite(g["level_shift_median"]) & (g["level_shift_median"] > 0)]
        row = {"id": i, "X": pred[i]["X"], "origin": pred[i].get("origin")}
        radius_of = {"rho_geo": pred[i]["prediction"]["rho_geo"], "PE": pred[i]["PE"]}
        for name in ("rho_geo", "PE"):
            a = got[i][name]
            stored = g[g["rho_index"] == a["rung_index"]]["level_shift_median"]
            r_cl = min(max(radius_of[name], g["rho"].min()), g["rho"].max())
            row.update({f"{name}": radius_of[name], f"{name}_rung": a["rung"], f"{name}_sampler_median": a["median"],
                        f"{name}_stored_median_same_rung": float(stored.iloc[0]) if len(stored) else None,
                        f"{name}_stored_interpolated_at_radius": float(np.exp(np.interp(math.log(r_cl), np.log(g["rho"]), np.log(g["level_shift_median"]))))})
        rows.append(row)
    T = pd.DataFrame(rows)
    T.to_csv(OUT / "levelshift_check.csv", index=False)
    draws = T[T["origin"] == "main"]
    s = {"status": BANNER, "orbits": int(len(T)), "threshold": 0.05, "predictions_sha256": sha,
         "count_in_verdict_md_section_8_3": 26}
    for name in ("rho_geo", "PE"):
        s[name] = {
            "a_pipeline_rung_nearest_the_radius_sampler_draws_above_0.05": int((T[f"{name}_sampler_median"] > 0.05).sum()),
            "b_stored_records_same_rung_above_0.05": int((T[f"{name}_stored_median_same_rung"] > 0.05).sum()),
            "c_stored_medians_interpolated_at_the_radius_above_0.05": int((T[f"{name}_stored_interpolated_at_radius"] > 0.05).sum()),
            "orbits_where_a_and_c_differ": int(((T[f"{name}_sampler_median"] > 0.05) != (T[f"{name}_stored_interpolated_at_radius"] > 0.05)).sum()),
            "a_equals_b_exactly_on_the_48_draws_of_experiment_116": int((draws[f"{name}_sampler_median"] == draws[f"{name}_stored_median_same_rung"]).sum()),
            "a_above_0.05_by_band_of_X": {S_: int(((T[f"{name}_sampler_median"] > 0.05) & (T["X"] >= lo) & ((T["X"] < hi) | (hi == 8.0))).sum())
                                         for S_, lo, hi in (("1 to 1.5", 1.0, 1.5), ("1.5 to 2.5", 1.5, 2.5), ("2.5 to 4", 2.5, 4.0), ("4 to 8", 4.0, 8.0))}}
    RL.write_json(OUT / "levelshift_check_summary.json", s)
    print(BANNER)
    print(json.dumps(s, indent=1))
    return s


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("check", choices=("predict", "tables", "rehearsal", "caps", "c3", "nn", "levelshift"))
    ap.add_argument("--workers", type=int, default=3)
    ap.add_argument("--limit", type=int, default=0, help="only the first LIMIT orbits of each set (trial)")
    a = ap.parse_args()
    RL.require_sealed()
    if a.workers < 1 or a.workers > 6:
        raise SystemExit("REFUSED: this development check runs with 1 to 6 worker processes")
    RL.be_nice(5)
    if a.check == "predict":
        check_predict(a.workers, a.limit)
    elif a.check == "tables":
        check_tables(a.workers, a.limit)
    elif a.check == "caps":
        check_caps(a.workers, a.limit)
    elif a.check == "c3":
        write_c3()
    elif a.check == "nn":
        write_nn()
    elif a.check == "levelshift":
        check_levelshift(a.workers)
    else:
        check_rehearsal()


if __name__ == "__main__":
    main()
