"""Experiment 111, step 5: the pilot's share curves, radii, cost, and the ladders that follow.

DEVELOPMENT PHASE. Reads results/111_lagrange_rehearsal/pilot_prep.jsonl, pilot_predictions.json
(checked against its recorded SHA-256), pilot_neighbours.jsonl. Nothing is integrated.

Per pilot orbit and horizon (2,000 and 1,000 periods): per rung the counts of the labels of
label v2 (experiments/100_label_repair/label_v2.py, candidate "c": c_l = 3, g = 3) and the share
of 'regular_near'; rho_50 as rfi.neighbourhood.regular_radius reads the curve (lowest downward
crossing of 1/2), with the campaign's coding of a censored radius; the same with the condition
"near" left out (base label 'regular': diagnostic only); the width of the fall of the curve; the
predictions beside it with x = log10(measured rho_50 / predicted radius).

For every candidate ladder of TEST_LADDERS (sub-ladders of the pilot's ladder): how many pilot
radii lie inside it and how many rungs lie inside the fall of each curve.

Run from the campaign folder (a few seconds):
    .env/bin/python experiments/111_lagrange_rehearsal/l05_pilot_analyse.py
Writes results/111_lagrange_rehearsal/pilot_summary.json, pilot_orbits.csv, pilot_share_curves.csv,
pilot_tables.md.
"""
from __future__ import annotations

import collections
import csv
import json
import math

import l_lib as L
from l_lib import np

PRED_KEYS = ("rho_geo", "rho_S2", "rho_cov_c", "rho_self", "rho_geo_no_fraction", "rho_tw")
#: candidate test ladders: (name, lowest rung index, highest rung index, step) on the pilot's ladder
TEST_LADDERS = (
    ("quarter decades 1e-5 to 0.1 (17 rungs; the 4 rungs below 1e-4 were not run: cost of the 1e-4 rung assumed)", -4, 12, 1),
    ("quarter decades 1e-4 to 0.1 (13 rungs)", 0, 12, 1),
    ("quarter decades 3.16e-4 to 0.1 (11 rungs)", 2, 12, 1),
    ("quarter decades 3.16e-4 to 0.0562 (10 rungs)", 2, 11, 1),
    ("quarter decades 5.62e-4 to 0.0562 (9 rungs)", 3, 11, 1),
    ("quarter decades 1e-3 to 0.0562 (8 rungs)", 4, 11, 1),
    ("half decades 1e-4 to 0.1 (7 rungs)", 0, 12, 2),
    ("half decades 3.16e-4 to 0.0316 (5 rungs)", 2, 10, 2),
)


def fall(curve):
    """The fall of a share curve: from the last rung, before the lowest crossing of 1/2, whose
    share is at least 0.9 to the nearest rung after it whose share is at most 0.1.
    Returns (rho_top, rho_bottom, rungs strictly inside, i.e. with 0.1 < share < 0.9 between them)."""
    sh = [c["share"] for c in curve]
    rho = [c["rho"] for c in curve]
    cross = next((i for i in range(len(sh) - 1) if sh[i] >= 0.5 > sh[i + 1]), None)
    if cross is None:
        return None
    top = max((i for i in range(cross + 1) if sh[i] >= 0.9), default=None)
    bot = next((i for i in range(cross + 1, len(sh)) if sh[i] <= 0.1), None)
    lo = 0 if top is None else top
    hi = len(sh) - 1 if bot is None else bot
    inside = [i for i in range(lo, hi + 1) if 0.1 < sh[i] < 0.9]
    return {"rho_last_share_ge_0.9": None if top is None else rho[top], "rho_next_share_le_0.1": None if bot is None else rho[bot],
            "decades": (math.log10(rho[bot] / rho[top]) if top is not None and bot is not None else None),
            "rung_indices_strictly_inside": inside}


def main():
    import label_v2 as V2
    print(L.BANNER, flush=True)
    f = L.OUT / "pilot_predictions.json"
    sha_rec = (L.OUT / "pilot_predictions.sha256").read_text().split()[0]
    if L.sha256_file(f) != sha_rec:
        raise SystemExit("REFUSED: pilot_predictions.json does not have the recorded SHA-256")
    preds = {o["id"]: o for o in json.loads(f.read_text())["orbits"]}
    run = json.loads((L.OUT / "pilot_run.json").read_text())
    ladder = run["ladder"]
    prep = {p["id"]: p for p in L.read_jsonl(L.OUT / "pilot_prep.jsonl")}
    by = collections.defaultdict(list)
    for r in L.read_jsonl(L.OUT / "pilot_neighbours.jsonl"):
        by[r["orbit"]].append(r)
    orbits, curves_csv = [], []
    for oid in sorted(prep):
        P, rows = preds[oid], by[oid]
        mu = prep[oid]["mu"]
        o = {"id": oid, "beta": P["beta"], "q": P["q"], "e": P["e"], "verdict": P["verdict"], "in_scope": P["scope"]["in_scope"],
             "omega": P["omega"], "sigma": P["sigma"], "mu": mu, "turns_slow_angle": (min(P["scope"]["turns"]) if P["scope"]["turns"] else None),
             "n_results": len(rows)}
        for hz in (L.HORIZON, L.MID):
            cur = L.share_curve(rows, ladder, hz, mu)
            r50, code = L.rho50_of(cur)
            # diagnostic: the same without the condition "near"
            for c in cur:
                rs = [r for r in rows if int(r["rho_index"]) == c["rho_index"]]
                c["share_regular_without_near"] = sum(V2.base_label(r, hz) == "regular" for r in rs) / len(rs)
            cur2 = [dict(c, share=c["share_regular_without_near"]) for c in cur]
            r50b, codeb = L.rho50_of(cur2)
            tag = "" if hz == L.HORIZON else "_half"
            o["rho50" + tag], o["code" + tag] = r50, code
            o["rho50_without_near" + tag], o["code_without_near" + tag] = r50b, codeb
            if hz == L.HORIZON:
                o["curve"] = cur
                o["fall"] = fall(cur)
                for c in cur:
                    curves_csv.append({"id": oid, "rho_index": c["rho_index"], "rho": c["rho"], "n": c["n"],
                                       **{k: c[k] for k in V2.LABELS}, "share_regular_near": c["share"],
                                       "share_regular_without_near": c["share_regular_without_near"],
                                       "level_shift_median": c["level_shift_median"], "cpu_seconds_mean": c["cpu_mean"],
                                       "periods_mean": c["periods_mean"]})
            else:
                o["curve_half"] = [{"rho": c["rho"], "share": c["share"]} for c in cur]
        pr = P["prediction"]
        o["prediction_status"] = pr["status"]
        for k in PRED_KEYS:
            v = pr.get(k) if pr["status"] == "ok" else None
            o[k] = v
            o["x_" + k] = (math.log10(o["rho50"] / v) if v and o["code"] == 0 else None)
        o["lines_reached"] = pr.get("lines_reached_by_the_first_half_of_the_rays")
        # level shift and linear excursion at the rung nearest to the measured radius
        if o["code"] == 0:
            j = int(np.argmin([abs(math.log(r / o["rho50"])) for r in ladder]))
            rs = [r for r in rows if int(r["rho_index"]) == j]
            o["rung_nearest_rho50"] = ladder[j]
            o["level_shift_median_there"] = float(np.median([r["level_shift"] for r in rs]))
            lin = [r["linear"][str(L.HORIZON)]["excursion"] for r in rs if "linear" in r]
            o["linear_excursion_median_there"] = float(np.median(lin)) if lin else None
            o["linear_excursion_over_rho_median"] = float(np.median(lin)) / ladder[j] if lin else None
        # the angular-momentum check of step 3 read the wrong component (see l03_pilot_prepare.py);
        # corrected here from the stored orbit record, without touching the hashed predictions file
        o["angular_momentum_rel_err_corrected"] = abs(prep[oid]["orb"]["angular_momentum"][0]
                                                      / prep[oid]["given"]["angular_momentum_closed_form"] - 1.0)
        o["energy_rel_err"] = P["generator_checks"]["energy_rel_err"]
        o["closure_after_one_period"] = P["generator_checks"]["closure_after_one_period"]
        o["cpu_seconds"] = float(sum(r.get("cpu_integrate", 0.0) + r.get("cpu_indicators", 0.0) for r in rows))
        o["cpu_seconds_linear"] = float(sum(r.get("cpu_linear", 0.0) for r in rows))
        orbits.append(o)

    # ---- cost
    allrows = [r for rs in by.values() for r in rs]
    cost_rung = []
    for j, rho in enumerate(ladder):
        rs = [r for r in allrows if int(r["rho_index"]) == j]
        cost_rung.append({"rho": rho, "n": len(rs),
                          "cpu_seconds_mean": float(np.mean([r.get("cpu_integrate", 0.0) + r.get("cpu_indicators", 0.0) for r in rs])),
                          "periods_mean": float(np.mean([r.get("t_end", 0.0) for r in rs])),
                          "status": dict(collections.Counter(r["status"] for r in rs)),
                          "level_shift_median": float(np.median([r["level_shift"] for r in rs]))})
    full = [r for r in allrows if r["status"] == "completed"]
    cost = {"cpu_seconds_all_2176_runs": float(sum(o["cpu_seconds"] for o in orbits)),
            "cpu_seconds_linear_excursions": float(sum(o["cpu_seconds_linear"] for o in orbits)),
            "cpu_seconds_per_neighbour_that_reaches_2000_periods": L.nf.jsonable(
                {"n": len(full), "mean": float(np.mean([r["cpu_integrate"] + r["cpu_indicators"] for r in full])),
                 "q95": float(np.quantile([r["cpu_integrate"] + r["cpu_indicators"] for r in full], 0.95)),
                 "max": float(np.max([r["cpu_integrate"] + r["cpu_indicators"] for r in full])),
                 "of_which_integration_mean": float(np.mean([r["cpu_integrate"] for r in full]))}),
            "cpu_seconds_linear_excursion_per_neighbour_mean": float(np.mean([r.get("cpu_linear", 0.0) for r in allrows])),
            "cpu_seconds_preparation_per_orbit_mean": float(np.mean([preds[o["id"]]["cpu_prep"] for o in orbits])),
            "cpu_seconds_predictions_per_orbit_mean": float(np.mean([preds[o["id"]]["prediction"]["cpu_seconds"] for o in orbits
                                                                     if preds[o["id"]]["prediction"]["status"] == "ok"])),
            "cpu_seconds_per_orbit_full_17_rung_ladder": {o["id"]: o["cpu_seconds"] for o in orbits},
            "by_rung": cost_rung, "wall_seconds": [s["wall_seconds"] for s in run["starts"]]}

    # ---- candidate ladders
    lad = []
    stable = [o for o in orbits if o["verdict"] == "stable"]
    for name, a, b, step in TEST_LADDERS:
        n_below = max(0, -a)                 # rungs below the pilot's ladder (share 1 assumed, cost of rung 0)
        idx = list(range(max(a, 0), b + 1, step))
        rr = [ladder[0] * 10 ** (-0.25 * k) for k in range(n_below, 0, -1)] + [ladder[i] for i in idx]
        rows_l = []
        for o in stable:
            cur = [o["curve"][i] for i in idx]
            r50, code = L.rho50_of(cur)
            fl = fall(cur)
            rows_l.append({"id": o["id"], "rho50": r50, "code": code,
                           "rungs_inside_fall": (len(fl["rung_indices_strictly_inside"]) if fl else None),
                           "rungs_from_last_ge_0.9_to_first_le_0.1": (None if not fl or fl["decades"] is None else
                                                                        round(fl["decades"] / math.log10(rr[1] / rr[0])) + 1)})
        per_orbit_cpu = [(sum(o["curve"][i]["cpu_mean"] for i in idx) + n_below * o["curve"][0]["cpu_mean"]) * 32 for o in orbits]
        per_stable_cpu = [(sum(o["curve"][i]["cpu_mean"] for i in idx) + n_below * o["curve"][0]["cpu_mean"]) * 32 for o in stable]
        per_unst_cpu = [(sum(o["curve"][i]["cpu_mean"] for i in idx) + n_below * o["curve"][0]["cpu_mean"]) * 32
                        for o in orbits if o["verdict"] != "stable"]
        lad.append({"name": name, "rungs": rr, "n_inside": sum(r["code"] == 0 for r in rows_l), "n_stable_pilot": len(rows_l),
                    "min_rungs_strictly_inside_fall": min((r["rungs_inside_fall"] for r in rows_l if r["rungs_inside_fall"] is not None), default=None),
                    "per_orbit": rows_l,
                    "cpu_seconds_per_orbit_at_32_neighbours_mean_over_pilot": float(np.mean(per_orbit_cpu)),
                    "cpu_seconds_per_orbit_at_32_neighbours_max_over_pilot": float(np.max(per_orbit_cpu)),
                    "cpu_hours_64_stable_plus_16_unstable_at_32_neighbours_from_pilot_means":
                        (64 * float(np.mean(per_stable_cpu)) + 16 * float(np.mean(per_unst_cpu))) / 3600.0,
                    "cpu_hours_80_orbits_if_every_neighbour_ran_2000_periods_at_the_95_percent_cost": len(rr) * 32 * 80 *
                    cost["cpu_seconds_per_neighbour_that_reaches_2000_periods"]["q95"] / 3600.0,
                    "cpu_hours_linear_excursions_80_orbits": len(rr) * 32 * 80 * cost["cpu_seconds_linear_excursion_per_neighbour_mean"] / 3600.0})

    S = {"status": L.BANNER,
         "note": "the 8 pilot orbits are SEEN and excluded from any test; nothing in a candidate is changed because of them",
         "predictions_sha256": sha_rec, "ladder": ladder, "n_neighbours": run["n_neighbours"], "horizon": L.HORIZON,
         "orbits": orbits, "cost": cost, "candidate_ladders": lad}
    xs = {k: [o["x_" + k] for o in stable if o["x_" + k] is not None] for k in PRED_KEYS}
    S["x_summary_in_scope_pilot_orbits_inside_ladder"] = {
        k: {"n": len(v), "median": float(np.median(v)), "min": float(min(v)), "max": float(max(v)),
            "n_within_factor_2": int(sum(abs(t) <= math.log10(2) for t in v)),
            "n_within_half_decade": int(sum(abs(t) <= 0.5 for t in v))} for k, v in xs.items() if v}
    # how the neighbours of the linearly stable pilot orbits that are not regular were lost
    lost = collections.Counter()
    for o in stable:
        for r in by[o["id"]]:
            if ladder[int(r["rho_index"])] <= 0.1:
                lost[V2.label(r, L.HORIZON, {"mu": o["mu"]})] += 1
    S["labels_of_the_neighbours_of_the_7_stable_pilot_orbits_rungs_up_to_0.1"] = dict(lost)
    # descriptive only: x against the number of turns of the slow angle (7 orbits)
    from scipy.stats import spearmanr
    tt = [o["turns_slow_angle"] for o in stable if o["x_rho_geo"] is not None]
    S["spearman_of_x_with_turns_of_the_slow_angle_7_orbits_descriptive"] = {
        k: float(spearmanr(tt, [o["x_" + k] for o in stable if o["x_" + k] is not None])[0]) for k in ("rho_geo", "rho_S2")}
    # descriptive only: the yes/no rule on the near pairs of the 7 stable pilot orbits (13 rungs up to 0.1)
    pairs = []
    for o in stable:
        for c in o["curve"][:13]:
            if abs(math.log10(c["rho"] / o["rho50"])) <= 0.5:
                pairs.append((o, c["rho"], c["share"] >= 0.5))
    acc = {k: sum((rho <= o[k]) == y for o, rho, y in pairs) / len(pairs) for k in ("rho_geo", "rho_S2", "rho_cov_c", "rho_self")}
    cuts = [ladder[0] / 2] + [math.sqrt(a * b) for a, b in zip(ladder[:12], ladder[1:13])] + [2 * ladder[12]]
    best = max(cuts, key=lambda cut: sum((rho <= cut) == y for _, rho, y in pairs))
    acc["one_radius_refitted_on_these_pairs"] = sum((rho <= best) == y for _, rho, y in pairs) / len(pairs)
    S["near_pairs_7_stable_pilot_orbits_descriptive"] = {"n_pairs": len(pairs), "share_right": acc, "refitted_single_radius": best}
    L.write_json(L.OUT / "pilot_summary.json", S)
    with open(L.OUT / "pilot_share_curves.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(curves_csv[0].keys()))
        w.writeheader()
        w.writerows(curves_csv)
    cols = ["id", "beta", "q", "e", "verdict", "in_scope", "turns_slow_angle", "rho50", "code", "rho50_half", "code_half",
            "rho50_without_near", "code_without_near", "rho_geo", "x_rho_geo", "rho_S2", "x_rho_S2", "rho_cov_c", "x_rho_cov_c",
            "rho_self", "x_rho_self", "rho_geo_no_fraction", "x_rho_geo_no_fraction", "rung_nearest_rho50",
            "level_shift_median_there", "linear_excursion_over_rho_median", "cpu_seconds"]
    with open(L.OUT / "pilot_orbits.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=cols, extrasaction="ignore")
        w.writeheader()
        w.writerows(orbits)

    # ---- tables in Markdown
    g = lambda v, f="%.3g": "-" if v is None else f % v  # noqa: E731
    md = ["# Pilot of the Lagrange family: tables", "",
          "**" + L.BANNER + "** Written by `experiments/111_lagrange_rehearsal/l05_pilot_analyse.py`. The 8 pilot orbits",
          "are seen and excluded from any test. Label v2, 2,000 periods, 16 neighbours per rung, 17 rungs.", "",
          "## Share of neighbours that are regular and near, per rung", "",
          "| rho | " + " | ".join(o["id"].replace("lag111-", "") for o in orbits) + " |", "|---|" + "---|" * len(orbits)]
    for j, rho in enumerate(ladder):
        md.append("| %.3g | " % rho + " | ".join("%.2f" % o["curve"][j]["share"] for o in orbits) + " |")
    md += ["", "## Radii and predictions", "",
           "| orbit | beta | q | e | verdict | turns of the slow angle | rho_50 | code | rho_50 at 1,000 periods | P = rho_geo | x(P) | C1 = rho_S2 | x(C1) | rho_cov x 0.637 | rho_self | level shift at rho_50 |",
           "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for o in orbits:
        md.append("| %s | %.4f | %.4f | %.4f | %s | %s | %s | %d | %s | %s | %s | %s | %s | %s | %s | %s |" % (
            o["id"].replace("lag111-", ""), o["beta"], o["q"], o["e"], "linearly " + o["verdict"], g(o["turns_slow_angle"], "%.0f"), g(o["rho50"]),
            o["code"], g(o["rho50_half"]), g(o["rho_geo"]), g(o["x_rho_geo"], "%+.2f"), g(o["rho_S2"]), g(o["x_rho_S2"], "%+.2f"),
            g(o["rho_cov_c"]), g(o["rho_self"]), g(o.get("level_shift_median_there"))))
    md += ["", "x = log10(measured rho_50 / predicted radius); x < 0 means the prediction is too generous. Code 0: the radius",
           "lies inside the ladder; code -1: the share is below 1/2 already at the smallest rung (the value is that rung / 3).", "",
           "## Candidate ladders", "", "| ladder | pilot radii inside (of %d linearly stable) | smallest count of rungs strictly inside a fall | CPU hours for 64 linearly stable + 16 linearly unstable orbits at 32 neighbours (pilot means) | the same if every neighbour ran 2,000 periods at the 95 %% cost of a full run |" % len(stable),
           "|---|---|---|---|---|"]
    for l_ in lad:
        md.append("| %s | %d | %s | %.2f | %.2f |" % (l_["name"], l_["n_inside"], g(l_["min_rungs_strictly_inside_fall"], "%d"),
                                                   l_["cpu_hours_64_stable_plus_16_unstable_at_32_neighbours_from_pilot_means"],
                                                   l_["cpu_hours_80_orbits_if_every_neighbour_ran_2000_periods_at_the_95_percent_cost"]))
    md += ["", "## Cost per rung (all 8 pilot orbits)", "", "| rho | mean CPU seconds per neighbour | mean periods integrated | completed / close approach / escape | median level shift |",
           "|---|---|---|---|---|"]
    for c in cost_rung:
        st = c["status"]
        md.append("| %.3g | %.2f | %.0f | %d / %d / %d | %.3f |" % (c["rho"], c["cpu_seconds_mean"], c["periods_mean"],
                                                                 st.get("completed", 0), st.get("close", 0), st.get("escape", 0), c["level_shift_median"]))
    (L.OUT / "pilot_tables.md").write_text("\n".join(md) + "\n")
    print("\n".join(md))
    print(json.dumps(S["x_summary_in_scope_pilot_orbits_inside_ladder"], indent=1))
    print(json.dumps({k: v for k, v in cost.items() if k != "by_rung"}, indent=1))
    print("near pairs (descriptive):", S["near_pairs_7_stable_pilot_orbits_descriptive"])
    print("labels:", S["labels_of_the_neighbours_of_the_7_stable_pilot_orbits_rungs_up_to_0.1"])
    print("Spearman of x with the turns of the slow angle (7 orbits, descriptive):",
          S["spearman_of_x_with_turns_of_the_slow_angle_7_orbits_descriptive"])


if __name__ == "__main__":
    main()
