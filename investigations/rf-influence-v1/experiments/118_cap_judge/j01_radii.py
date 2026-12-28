"""Experiment 118, step 1: measured radii from the raw neighbour records, with this experiment's
own label and radius code, and the check of the hashed prediction file of experiment 116.
DEVELOPMENT PHASE; nothing here is frozen.

Reads  results/116_hier_dev/dev_neighbours.jsonl, dev_prep.jsonl, dev_run.json, dev_predictions.*
       results/114_unseen_family/pilot_neighbours.jsonl (retrograde pilot; top-level file only)
       results/113_lagrange_dev/dev_neighbours.jsonl, results/111_lagrange_rehearsal/pilot_neighbours.jsonl
       for comparison: results/116_hier_dev/dev_orbit_table.csv, dev_share_curves.csv,
       results/115_lagrange_verify/radii.csv, share_curves.csv
Writes results/118_cap_judge/hier_radii.csv, hier_share_curves.csv, lagrange_radii.csv,
       lagrange_share_curves.csv, radii_check.json
Run    .env/bin/python -B experiments/118_cap_judge/j01_radii.py        (about 15 s)
"""
import math
import os
import time

import pandas as pd

import j_lib as J
from j_lib import FC, np

STAGES_FINEST_TO_COARSEST = ("eighth", "quarter", "half")


def hier_rows():
    """Neighbour rows of the hier114 development orbits on the 22-rung ladder. New rows of
    experiment 116, and for each pilot orbit and rung the 16 stored rows of the finest pilot stage
    of experiment 114 that holds the rung (re-indexed to the ladder)."""
    run = pd.read_json(J.R116 / "dev_run.json", typ="series")
    ladder = [float(r) for r in run["ladder"]]
    rows = J.read_jsonl(J.R116 / "dev_neighbours.jsonl")
    for r in rows:
        J.guard(r["orbit"])
        if abs(math.log(r["rho"] / ladder[int(r["rho_index"])])) > 1e-9:
            raise RuntimeError("a rung of experiment 116 is not on the ladder")
    stored = J.read_jsonl(J.R114 / "pilot_neighbours.jsonl")
    by_stage = {}
    for r in stored:
        J.guard(r["orbit"])
        by_stage.setdefault(r["id"].split("|")[1], []).append(r)
    stage_rho = {st: sorted({round(math.log10(r["rho"]), 9) for r in rs}) for st, rs in by_stage.items()}
    used = []
    for j, rho in enumerate(ladder):
        key = round(math.log10(rho), 9)
        stage = next(st for st in STAGES_FINEST_TO_COARSEST if any(abs(key - v) < 1e-6 for v in stage_rho.get(st, [])))
        for r in by_stage[stage]:
            if abs(math.log(r["rho"] / rho)) < 1e-9 and r.get("status") != "error":
                r2 = dict(r)
                r2["rho_index"], r2["stage_114"] = j, stage
                used.append(r2)
    return ladder, rows, used


def curves_and_radii(rows, id_key="orbit"):
    by = {}
    for r in rows:
        by.setdefault(r[id_key], []).append(r)
    curves, radii = [], []
    for oid in sorted(by):
        cur, cur_mid = J.share_curve(by[oid], J.HORIZON), J.share_curve(by[oid], J.MID)
        rho = [v[0] for v in cur.values()]
        r50, code = FC.measured_radius(rho, [v[2] for v in cur.values()])
        r50m, codem = FC.measured_radius(rho, [v[2] for v in cur_mid.values()])
        radii.append({"id": oid, "n_rungs": len(cur), "n_min": min(v[1] for v in cur.values()), "n_max": max(v[1] for v in cur.values()),
                      "rho50": r50, "code": code, "rho50_1000": r50m, "code_1000": codem})
        shift = {}
        for r in by[oid]:
            shift.setdefault(int(r["rho_index"]), []).append(float(r.get("level_shift", math.nan)))
        for j, (rh, n, sh) in cur.items():
            curves.append({"id": oid, "rho_index": j, "rho": rh, "n": n, "share": sh, "share_1000": cur_mid[j][2],
                           "level_shift_median": float(np.nanmedian(shift[j]))})
    return pd.DataFrame(radii), pd.DataFrame(curves)


def main():
    t0 = time.time()
    print(J.BANNER)
    J.OUT.mkdir(parents=True, exist_ok=True)
    check = {"status": J.BANNER}

    # ---- the hashed prediction file of experiment 116
    pred, sha_file, neigh = J.R116 / "dev_predictions.json", J.R116 / "dev_predictions.sha256", J.R116 / "dev_neighbours.jsonl"
    sha = J.sha256_file(pred)
    recorded = sha_file.read_text().split()[0]
    st_p, st_n = os.stat(pred), os.stat(neigh)
    run = pd.read_json(J.R116 / "dev_run.json", typ="series")
    fmt = lambda t: time.strftime("%Y-%m-%d %H:%M:%S GMT", time.gmtime(t))  # noqa: E731
    check["prediction_file"] = {
        "sha256_now": sha, "sha256_recorded": recorded, "equal": sha == recorded,
        "predictions_last_modified": fmt(st_p.st_mtime), "predictions_created": fmt(getattr(st_p, "st_birthtime", st_p.st_mtime)),
        "neighbour_file_created": fmt(getattr(st_n, "st_birthtime", math.nan)), "neighbour_file_last_modified": fmt(st_n.st_mtime),
        "pool_started_as_logged": run["starts"][0]["started"],
        "seconds_from_last_change_of_predictions_to_creation_of_neighbour_file": getattr(st_n, "st_birthtime", math.nan) - st_p.st_mtime,
        "predates_the_runs": bool(st_p.st_mtime < getattr(st_n, "st_birthtime", -math.inf)),
        "note": "file times are those of the file system; they show order, they are not a signed record",
    }
    print("prediction hash equal:", sha == recorded, "| predictions modified", fmt(st_p.st_mtime), "| neighbour file created",
          fmt(getattr(st_n, "st_birthtime", math.nan)))

    # ---- hier114
    ladder, rows, stored = hier_rows()
    prep = {p["id"]: p for p in J.read_jsonl(J.R116 / "dev_prep.jsonl")}
    rad, cur = curves_and_radii(rows + stored)
    rad["verdict"] = [prep[i]["label_record"]["verdict"] for i in rad.id]
    rad["in_scope"] = [bool(prep[i]["scope"]["in_scope"]) for i in rad.id]
    rad["X"] = [prep[i]["dev"]["X"] for i in rad.id]
    rad["origin"] = [prep[i]["dev"]["origin"] for i in rad.id]
    rad.to_csv(J.OUT / "hier_radii.csv", index=False)
    cur.to_csv(J.OUT / "hier_share_curves.csv", index=False)
    t116 = pd.read_csv(J.R116 / "dev_orbit_table.csv").set_index("id")
    c116 = pd.read_csv(J.R116 / "dev_share_curves.csv")
    m = rad.merge(t116[["rho50", "code", "rho50_1000", "code_1000"]].reset_index(), on="id", suffixes=("", "_116")).set_index("id")
    ins = m[m.in_scope]
    cm = cur.merge(c116[["id", "rho_index", "share", "share_1000", "n"]], on=["id", "rho_index"], suffixes=("", "_116"))
    check["hier114"] = {
        "neighbour_rows_new": len(rows), "neighbour_rows_stored_pilot_used": len(stored), "orbits": int(len(rad)),
        "in_scope_orbits": int(len(ins)), "rungs": len(ladder), "neighbours_per_rung_min_max": [int(rad.n_min.min()), int(rad.n_max.max())],
        "rho50_inside_ladder_in_scope": int((ins.code == 0).sum()),
        "rho50_min_median_max_in_scope": [float(ins.rho50.min()), float(ins.rho50.median()), float(ins.rho50.max())],
        "largest_relative_difference_of_rho50_to_116": float((m.rho50 / m.rho50_116 - 1).abs().max()),
        "codes_equal_to_116": int((m.code == m.code_116).sum()), "of": int(len(m)),
        "largest_relative_difference_of_rho50_1000_to_116": float((m.rho50_1000 / m.rho50_1000_116 - 1).abs().max()),
        "share_values_compared": int(len(cm)), "share_values_equal": int((np.abs(cm.share - cm.share_116) < 1e-12).sum()),
        "share_1000_values_equal": int((np.abs(cm.share_1000 - cm.share_1000_116) < 1e-12).sum()),
        "linearly_unstable_orbits": int((rad.verdict == "unstable").sum()),
    }
    # the linearly unstable orbits: where the rule "not regular" is wrong
    un = cur[cur.id.isin(rad[rad.verdict == "unstable"].id)]
    check["hier114"]["linearly_unstable_pairs"] = int(len(un))
    check["hier114"]["linearly_unstable_pairs_with_share_at_least_half"] = un[un.share >= 0.5][["id", "rho", "share"]].to_dict("records")
    print("hier114:", check["hier114"])

    # ---- Lagrange (experiments 113 and 111), compared with experiment 115
    lrows = J.read_jsonl(J.R113 / "dev_neighbours.jsonl") + J.read_jsonl(J.R111 / "pilot_neighbours.jsonl")
    allowed = J.allowed_ids()
    lrows = [r for r in lrows if r["orbit"] in allowed and r.get("status") != "error"]       # the 55 linearly stable orbits
    lrad, lcur = curves_and_radii(lrows)
    lrad.to_csv(J.OUT / "lagrange_radii.csv", index=False)
    lcur.to_csv(J.OUT / "lagrange_share_curves.csv", index=False)
    r115 = pd.read_csv(J.R115 / "radii.csv").set_index("id")
    lm = lrad.merge(r115[["rho50", "code"]].reset_index(), on="id", suffixes=("", "_115")).set_index("id")
    c115 = pd.read_csv(J.R115 / "share_curves.csv")
    lcm = lcur.assign(key=np.round(np.log10(lcur.rho), 9)).merge(
        c115.assign(key=np.round(np.log10(c115.rho), 9))[["id", "key", "share"]], on=["id", "key"], suffixes=("", "_115"))
    check["lagrange"] = {
        "neighbour_rows": len(lrows), "orbits": int(len(lrad)), "rho50_inside_ladder": int((lrad.code == 0).sum()),
        "rho50_min_median_max": [float(lrad.rho50.min()), float(lrad.rho50.median()), float(lrad.rho50.max())],
        "largest_relative_difference_of_rho50_to_115": float((lm.rho50 / lm.rho50_115 - 1).abs().max()),
        "codes_equal_to_115": int((lm.code == lm.code_115).sum()), "of": int(len(lm)),
        "share_values_compared": int(len(lcm)), "share_values_equal": int((np.abs(lcm.share - lcm.share_115) < 1e-12).sum()),
    }
    print("lagrange:", check["lagrange"])
    check["seconds"] = time.time() - t0
    J.write_json(J.OUT / "radii_check.json", check)


if __name__ == "__main__":
    main()
