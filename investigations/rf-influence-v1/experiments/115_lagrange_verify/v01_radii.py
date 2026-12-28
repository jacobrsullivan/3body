"""Experiment 115, step 1: measured radii of the Lagrange development orbits, recomputed from the
stored neighbour records, and a check of label v2 on this family.

DEVELOPMENT PHASE, exploratory. Reads (read-only) results/113_lagrange_dev/dev_neighbours.jsonl,
dev_horizon_neighbours.jsonl, dev_orbit_table.csv, dev_share_curves.csv and
results/111_lagrange_rehearsal/pilot_neighbours.jsonl, pilot_prep.jsonl. Runs no neighbour.

Run from the campaign folder (about 20 seconds, one process):
    .env/bin/python -B experiments/115_lagrange_verify/v01_radii.py
Writes results/115_lagrange_verify/radii.csv, share_curves.csv, radii_check.json, label_check.json.
"""
from __future__ import annotations

import collections
import json
import math

import v_lib as V
from v_lib import np

#: the rungs of experiment 113 (README section 6): 13 main rungs 1e-4 .. 0.1 and 4 added below
MAIN = [1e-4, 1.78e-4, 3.16e-4, 5.62e-4, 1e-3, 1.78e-3, 3.16e-3, 5.62e-3, 1e-2, 1.78e-2, 3.16e-2, 5.62e-2, 0.1]
DOWN = [1e-5, 1.78e-5, 3.16e-5, 5.62e-5]
N_PER_RUNG = 32


def load_records():
    """Every stored neighbour of the development ladder: experiment 113's file, and from the pilot
    file the neighbours of the 13 main rungs (k = 0 .. 15), as experiment 113 states it reused them."""
    by = collections.defaultdict(dict)                 # orbit -> (rho, k) -> record
    n113 = n111 = dup = 0
    with open(V.R113 / "dev_neighbours.jsonl") as fh:
        for line in fh:
            if not line.strip():
                continue
            r = json.loads(line)
            key = (float(r["rho"]), int(r["k"]))
            if key in by[r["orbit"]]:
                dup += 1
            by[r["orbit"]][key] = r
            n113 += 1
    with open(V.R111 / "pilot_neighbours.jsonl") as fh:
        for line in fh:
            if not line.strip():
                continue
            r = json.loads(line)
            if not any(abs(float(r["rho"]) - m) <= 1e-9 * m for m in MAIN):
                continue                                # the pilot's rungs above 0.1 are not part of the development ladder
            key = (float(r["rho"]), int(r["k"]))
            if key in by[r["orbit"]]:
                dup += 1
            by[r["orbit"]][key] = r
            n111 += 1
    return by, {"records_113": n113, "records_111_on_the_13_main_rungs": n111, "duplicates": dup}


def curve(recs, horizon, near_on=True, kmax=None):
    per = collections.defaultdict(list)
    for (rho, k), r in recs.items():
        if kmax is not None and k >= kmax:
            continue
        per[rho].append(V.label_v2(r, horizon, near_on) == "regular_near")
    rhos = sorted(per)
    return rhos, [float(np.mean(per[r])) for r in rhos], [len(per[r]) for r in rhos]


def main():
    import pandas as pd
    print(V.BANNER, flush=True)
    V.OUT.mkdir(parents=True, exist_ok=True)
    by, counts = load_records()
    theirs = pd.read_csv(V.R113 / "dev_orbit_table.csv").set_index("id")
    their_sh = pd.read_csv(V.R113 / "dev_share_curves.csv")
    their_sh = their_sh[their_sh.horizon == 2000]
    rows, sh_rows = [], []
    for oid in sorted(by):
        recs = by[oid]
        rh, s2000, n = curve(recs, 2000)
        _, s1000, _ = curve(recs, 1000)
        _, s_off, _ = curve(recs, 2000, near_on=False)
        _, s16, _ = curve(recs, 2000, kmax=16)
        _, sodd, _ = curve({k: v for k, v in recs.items() if k[1] % 2 == 1}, 2000)
        _, seven, _ = curve({k: v for k, v in recs.items() if k[1] % 2 == 0}, 2000)
        r50, code = V.rho50_from_curve(rh, s2000)
        r1000, c1000 = V.rho50_from_curve(rh, s1000)
        roff, coff = V.rho50_from_curve(rh, s_off)
        r16, c16 = V.rho50_from_curve(rh, s16)
        ro, co = V.rho50_from_curve(rh, sodd)
        re_, ce = V.rho50_from_curve(rh, seven)
        # is the curve monotone after the fall? (rho_50 is the FIRST fall through 1/2)
        after = [s for r, s in zip(rh, s2000) if r > r50]
        rows.append({"id": oid, "verdict": theirs.loc[oid, "verdict"], "n_rungs": len(rh), "n_min": min(n), "n_max": max(n),
                     "rho50": r50, "code": code, "rho50_1000": r1000, "code_1000": c1000, "rho50_near_off": roff, "code_near_off": coff,
                     "rho50_k_below_16": r16, "code_k_below_16": c16, "rho50_odd_k": ro, "code_odd_k": co, "rho50_even_k": re_, "code_even_k": ce,
                     "largest_share_above_rho50": max(after) if after else float("nan"),
                     "rho50_113": theirs.loc[oid, "rho50"], "code_113": int(theirs.loc[oid, "code"]),
                     "rho50_1000_113": theirs.loc[oid, "rho50_1000"]})
        for r, s, s1, so, nn in zip(rh, s2000, s1000, s_off, n):
            sh_rows.append({"id": oid, "rho": r, "n": nn, "share": s, "share_1000": s1, "share_near_off": so})
    df = pd.DataFrame(rows)
    sh = pd.DataFrame(sh_rows)
    df.to_csv(V.OUT / "radii.csv", index=False)
    sh.to_csv(V.OUT / "share_curves.csv", index=False)
    st = df[df.verdict == "stable"]
    # --- comparison with experiment 113 ---
    rel = (df.rho50 / df.rho50_113 - 1).abs()
    rel1000 = (df.rho50_1000 / df.rho50_1000_113 - 1).abs()
    # share curves: column names of their file are found by inspection
    cols = list(their_sh.columns)
    key_rho = "rho"
    key_share = [c for c in cols if c.startswith("share")][0]
    m = sh.merge(their_sh[["id", key_rho] + [c for c in cols if c.startswith("share") or c == "n"]], on=["id", "rho"], how="outer",
                 suffixes=("", "_113"), indicator=True)
    both = m[m["_merge"] == "both"]
    their_col = key_share + "_113" if key_share + "_113" in both.columns else key_share
    check = {
        "status": V.BANNER, **counts,
        "orbits": int(len(df)), "linearly_stable": int(len(st)), "linearly_unstable": int((df.verdict == "unstable").sum()),
        "neighbours_per_rung_min_max": [int(df.n_min.min()), int(df.n_max.max())],
        "rho50_inside_ladder_linearly_stable": int((st.code == 0).sum()),
        "rho50_min_max_median_linearly_stable": [float(st.rho50.min()), float(st.rho50.max()), float(st.rho50.median())],
        "sd_log10_rho50_linearly_stable": float(np.std(np.log10(st.rho50), ddof=1)),
        "largest_relative_difference_of_rho50_from_113": float(rel.max()), "codes_equal_to_113": int((df.code == df.code_113).sum()),
        "largest_relative_difference_of_rho50_at_1000_from_113": float(rel1000.max()),
        "share_curve_columns_of_113": cols, "share_rows_here": int(len(sh)), "share_rows_113": int(len(their_sh)), "share_rows_matched": int(len(both)),
        "largest_difference_of_a_share_from_113": float((both["share"] - both[their_col]).abs().max()),
        "linearly_unstable_largest_share_at_any_rung": float(sh[sh.id.isin(df[df.verdict == "unstable"].id)].share.max()),
        # horizon: 1,000 against 2,000 periods (same neighbours)
        "log10_rho50_2000_over_1000_linearly_stable": {
            "median": float(np.median(np.log10(st.rho50 / st.rho50_1000))), "min": float(np.log10(st.rho50 / st.rho50_1000).min()),
            "max": float(np.log10(st.rho50 / st.rho50_1000).max()), "p16": float(np.percentile(np.log10(st.rho50 / st.rho50_1000), 16)),
            "n_changed": int((st.rho50 != st.rho50_1000).sum())},
        # sampling noise of a radius: odd-numbered against even-numbered neighbours (16 each), and neighbours k = 0 .. 15 against all 32
        "log10_rho50_odd_over_even_k": {
            "sd": float(np.std(np.log10(st.rho50_odd_k / st.rho50_even_k), ddof=1)),
            "abs_p68": float(np.percentile(np.abs(np.log10(st.rho50_odd_k / st.rho50_even_k)), 68)),
            "abs_max": float(np.abs(np.log10(st.rho50_odd_k / st.rho50_even_k)).max())},
        "log10_rho50_k_below_16_over_all32": {"sd": float(np.std(np.log10(st.rho50_k_below_16 / st.rho50), ddof=1)),
                                           "abs_max": float(np.abs(np.log10(st.rho50_k_below_16 / st.rho50)).max())},
        "orbits_with_a_share_of_at_least_half_again_above_rho50": int((st.largest_share_above_rho50 >= 0.5).sum()),
        "largest_share_above_rho50_max": float(st.largest_share_above_rho50.max()),
    }
    # --- 8,000 periods: the same neighbours of 12 orbits (experiment 113, d05) ---
    hz = collections.defaultdict(dict)
    with open(V.R113 / "dev_horizon_neighbours.jsonl") as fh:
        for line in fh:
            if line.strip():
                r = json.loads(line)
                hz[r["orbit"]][(float(r["rho"]), int(r["k"]))] = r
    hrows = []
    lab_equal = lab_n = 0
    for oid, recs in sorted(hz.items()):
        out = {"id": oid, "n_records": len(recs)}
        rungs = sorted({k[0] for k in recs})
        for H in (2000, 4000, 8000):
            per = collections.defaultdict(list)
            for (rho, k), r in recs.items():
                # "near" needs a linear excursion at that horizon; use the stored one when present, else regular only
                has_lin = "linear" in r and str(H) in r["linear"]
                per[rho].append(V.label_v2(r, H, near_on=has_lin) == "regular_near")
            # the rungs that were not run again keep the 2,000-period share of the main file when the share is 0 or 1 there
            full = {r_: float(np.mean(v)) for r_, v in per.items()}
            main_curve = {float(a): float(b) for a, b in zip(sh[sh.id == oid].rho, sh[sh.id == oid].share)}
            merged = dict(main_curve)
            merged.update(full)
            rr = sorted(merged)
            out["rho50_%d" % H], out["code_%d" % H] = V.rho50_from_curve(rr, [merged[x] for x in rr])
        for (rho, k), r in recs.items():
            if (rho, k) in by[oid]:
                lab_n += 1
                lab_equal += V.label_v2(r, 2000, near_on=False) == V.label_v2(by[oid][(rho, k)], 2000, near_on=False)
        out["rungs_rerun"] = len(rungs)
        out["rho50_main"] = float(df.set_index("id").loc[oid, "rho50"])
        hrows.append(out)
    hd = pd.DataFrame(hrows)
    hd.to_csv(V.OUT / "horizon_8000.csv", index=False)
    ok = (hd.code_8000 == 0) & (hd.code_2000 == 0)
    d8 = np.log10(hd.rho50_8000[ok] / hd.rho50_2000[ok])
    check["horizon_8000"] = {"orbits": int(len(hd)), "orbits_with_both_radii_inside": int(ok.sum()), "records": int(sum(len(v) for v in hz.values())),
                             "log10_rho50_8000_over_2000_min_median_max": [float(d8.min()), float(d8.median()), float(d8.max())],
                             "labels_at_2000_equal_to_main_file": [int(lab_equal), int(lab_n)],
                             "note": "share curve = the rungs run again to 8,000 periods, completed with the 2,000-period shares of the other rungs"}
    V.write_json(V.OUT / "radii_check.json", check)

    # --- label v2 on this family ---
    lab = {"status": V.BANNER}
    ratio_rows = []
    cnt = collections.Counter()
    notnear_ids = []
    st_ids = set(st.id)
    r50 = dict(zip(df.id, df.rho50))
    ell = {p["id"]: p["orb"]["ell"] for p in V.read_jsonl(V.R113 / "dev_prep.jsonl")}
    ell.update({p["id"]: p["orb"]["ell"] for p in V.read_jsonl(V.R111 / "pilot_prep.jsonl")})
    for oid in sorted(by):
        if oid not in st_ids:
            continue
        for (rho, k), r in by[oid].items():
            lb = V.label_v2(r, 2000)
            cnt[lb] += 1
            lin = r["linear"]["2000"]["excursion"]
            h = r["horizons"].get("2000") or {}
            row = {"id": oid, "rho": rho, "k": k, "label": lb, "status": r["status"], "t_end": r["t_end"],
                   "event_pair": "" if r.get("event_pair") is None else ("1-2", "1-3", "2-3")[int(r["event_pair"])],   # index into rfi.neighbourhood.PAIRS
                   "lin_over_rho": lin / rho, "span": r["linear"]["2000"]["span"],
                   "exc_opening_over_rho": r["excursion_first_period"] / rho,
                   "log_rho_over_rho50": math.log10(rho / r50[oid]), "lin_ell": lin * ell[oid]}
            if h.get("alive"):
                row["exc_over_lin"] = h["excursion"] / lin
                row["megno"] = h["megno"]
                row["exc"] = h["excursion"]
            ratio_rows.append(row)
            if lb == "regular_not_near":
                notnear_ids.append({"id": r["id"], "rho": rho, "excursion_over_linear": h["excursion"] / lin, "megno": h["megno"]})
    rt = pd.DataFrame(ratio_rows)
    rt.to_parquet(V.OUT / "neighbour_ratios.parquet", index=False)
    reg = rt[rt.label != "lost"]
    lab["labels_of_neighbours_of_linearly_stable_orbits"] = dict(cnt)
    lab["regular_not_near"] = notnear_ids
    lab["orbits_whose_rho50_changes_without_near"] = int((st.rho50 != st.rho50_near_off).sum())
    q = lambda v, ps=(1, 16, 50, 84, 95, 99, 100): [float(x) for x in np.percentile(v, ps)]  # noqa: E731
    lab["excursion_over_linear_excursion__regular_neighbours__percentiles_1_16_50_84_95_99_100"] = q(reg.exc_over_lin)
    near50 = reg[np.abs(reg.log_rho_over_rho50) <= 0.5]
    lab["the_same__rungs_within_half_a_decade_of_rho50"] = q(near50.exc_over_lin)
    lab["share_of_regular_neighbours_with_ratio_above_1.5_2_3"] = [float((reg.exc_over_lin > t).mean()) for t in (1.5, 2.0, 3.0)]
    # what would "near" decide with a stricter constant?
    for cl in (1.25, 1.5, 2.0):
        ch = 0
        worst = 0.0
        for oid in sorted(st_ids):
            per = collections.defaultdict(list)
            for (rho, k), r in by[oid].items():
                per[rho].append(V.label_v2(r, 2000, True, cl) == "regular_near")
            rr = sorted(per)
            v, c_ = V.rho50_from_curve(rr, [float(np.mean(per[x])) for x in rr])
            if v != r50[oid]:
                ch += 1
                worst = max(worst, abs(math.log10(v / r50[oid])))
        lab["rho50_changes_with_c_l_%g" % cl] = {"orbits": ch, "largest_abs_log10_change": worst}
    # resolution floor: stored excursion per unit rho against the rung, regular neighbours, lowest rungs
    floor = {}
    for rho in sorted(rt.rho.unique()):
        g = reg[reg.rho == rho]
        if len(g) >= 20:
            floor["%g" % rho] = {"n": int(len(g)), "median_excursion_over_linear": float(g.exc_over_lin.median()),
                                 "median_opening_period_excursion_over_rho": float(g.exc_opening_over_rho.median()),
                                 "median_linear_excursion_over_rho": float(g.lin_over_rho.median()),
                                 "median_excursion": float(g.exc.median()), "smallest_excursion": float(g.exc.min())}
    lab["by_rung__regular_neighbours"] = floor
    # how large is the yardstick? 3 x linear excursion in units of ell and of the triangle side, at rho_50
    at = rt[np.abs(rt.log_rho_over_rho50) <= 0.125]
    lab["yardstick_3_x_linear_excursion_at_the_rung_nearest_rho50"] = {
        "in_units_of_ell__percentiles_16_50_84": [float(x) for x in np.percentile(3 * at.lin_over_rho * at.rho, [16, 50, 84])],
        "in_units_of_the_triangle_side_a__percentiles_16_50_84": [float(x) for x in np.percentile(3 * at.lin_ell, [16, 50, 84])]}
    top = rt[rt.rho == rt.rho.max()]
    lab["yardstick_at_rho_0.1_in_units_of_the_triangle_side__median"] = float(np.median(3 * top.lin_ell))
    lab["linear_excursion_per_unit_rho__median_over_all_neighbours_by_orbit__min_median_max"] = [
        float(x) for x in rt.groupby("id").lin_over_rho.median().agg(["min", "median", "max"])]
    lab["span_is_the_horizon_for_every_neighbour"] = bool((rt.span == 2000).all())
    # how the lost neighbours on the rungs within half a decade of rho_50 ended (stored status only)
    nr = rt[np.abs(rt.log_rho_over_rho50) <= 0.5 + 1e-12]
    lost = nr[nr.label == "lost"]
    lab["rungs_within_half_a_decade_of_rho50"] = {
        "neighbours": int(len(nr)), "lost": int(len(lost)), "regular_and_near": int((nr.label == "regular_near").sum()),
        "lost_by_stored_status": {k: int(v) for k, v in lost.status.value_counts().items()},
        "close_approaches_by_pair_of_bodies (1 = largest mass)": {k: int(v) for k, v in lost[lost.status == "close"].event_pair.value_counts().items()},
        "lost_run_length_in_periods_p16_p50_p84": [float(x) for x in np.percentile(lost.t_end, [16, 50, 84])]}
    V.write_json(V.OUT / "label_check.json", lab)
    rt.groupby("id").lin_over_rho.median().rename("E_stored_median").to_csv(V.OUT / "stored_linear_excursion_by_orbit.csv")
    print(json.dumps({k: v for k, v in check.items() if k != "share_curve_columns_of_113"}, indent=1))
    print(json.dumps({k: v for k, v in lab.items() if k not in ("by_rung__regular_neighbours",)}, indent=1))
    for k, v in floor.items():
        print(k, v)


if __name__ == "__main__":
    main()
