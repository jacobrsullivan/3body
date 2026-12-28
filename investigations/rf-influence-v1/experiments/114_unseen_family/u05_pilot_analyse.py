"""Experiment 114, step 5: share curves, measured radii, falls, candidate ladders and cost of the
blind pilot.

DEVELOPMENT PHASE, BLIND. Reads results/114_unseen_family/pilot_prep.jsonl and
pilot_neighbours.jsonl only. Reports MEASURED quantities: per orbit and rung the share of
neighbours that are regular and near (label v2) at 2,000 and at 1,000 periods, rho_50 (the
distance at which the share falls through 1/2), the fall of each curve, how many rungs of a
candidate ladder lie strictly inside each fall, why neighbours are lost, the level shift, the
cost. Nothing about a prediction: none exists for these orbits.

Run from the campaign folder (about 2 seconds):
    .env/bin/python -B experiments/114_unseen_family/u05_pilot_analyse.py
Writes results/114_unseen_family/pilot_summary.json, pilot_orbits.csv, pilot_share_curves.csv
and pilot_tables.md.
"""
from __future__ import annotations

import collections
import csv
import json
import math

import u_lib as U
from u_lib import np

import u04_pilot_neighbours as R

HORIZON, MID = U.HORIZON, U.MID


def quarter_ladder(lo_exp, hi_exp):
    """Quarter decades from 10^lo_exp to 10^hi_exp, three significant digits."""
    n = int(round((hi_exp - lo_exp) * 4))
    return [float("%.3g" % 10 ** (lo_exp + i / 4)) for i in range(n + 1)]


def half_ladder(lo_exp, hi_exp):
    n = int(round((hi_exp - lo_exp) * 2))
    return [float("%.3g" % 10 ** (lo_exp + i / 2)) for i in range(n + 1)]


def eighth_ladder(lo_exp, hi_exp):
    n = int(round((hi_exp - lo_exp) * 8))
    return [float("%.3g" % 10 ** (lo_exp + i / 8)) for i in range(n + 1)]


#: per family: the ladders whose fit to the measured falls is tabulated; the first is the proposal
LADDER_SETS = {
    "hier114": {
        "proposed: half decades 1e-5 to 3.16e-4, quarter decades 1e-3 to 0.0178, eighth decades 0.0316 to 0.562, and 1 (22 rungs)":
            half_ladder(-5, -3.5) + quarter_ladder(-3, -1.75) + eighth_ladder(-1.5, -0.25) + [1.0],
        "quarter decades, 1e-5 to 1 (21 rungs)": quarter_ladder(-5, 0),
        "quarter decades, 1e-5 to 0.1 (17 rungs; the ladder recommended for the Lagrange set)": quarter_ladder(-5, -1),
        "half decades, 1e-5 to 1 (11 rungs; stage 'half' of the pilot)": half_ladder(-5, 0),
    },
    "hpro114": {
        "proposed: half decades 1e-5 to 3.16e-4, quarter decades 1e-3 and 1.78e-3, eighth decades 0.00316 to 0.562 (25 rungs)":
            half_ladder(-5, -3.5) + quarter_ladder(-3, -2.75) + eighth_ladder(-2.5, -0.25),
        "quarter decades, 1e-5 to 1 (21 rungs)": quarter_ladder(-5, 0),
        "quarter decades, 1e-5 to 0.1 (17 rungs; the ladder recommended for the Lagrange set)": quarter_ladder(-5, -1),
        "half decades, 1e-5 to 1 (11 rungs; stage 'half' of the pilot)": half_ladder(-5, 0),
    },
}
CANDIDATE_LADDERS = LADDER_SETS[U.uf.SOURCE]
PROPOSED = next(iter(CANDIDATE_LADDERS))
PFX = U.uf.PREFIX + "-"
FAMILY_TEXT = {"hier114": "retrograde hierarchical relative periodic orbits", "hpro114": "prograde hierarchical relative periodic orbits (the fallback family)"}[U.uf.SOURCE]


def inside_fall(ladder, lo, hi):
    """Rungs of `ladder` strictly between the distances lo and hi."""
    return [r for r in ladder if lo * (1 + 1e-9) < r < hi * (1 - 1e-9)]


def main():
    print(U.BANNER, flush=True)
    prep = {p["id"]: p for p in U.read_jsonl(U.OUT / "pilot_prep.jsonl")}
    rows = U.read_jsonl(U.OUT / "pilot_neighbours.jsonl")
    by = collections.defaultdict(list)
    for r in rows:
        oid, stage = r["id"].split("|")[0], r["id"].split("|")[1]
        by[(oid, stage)].append(r)
    stages = [s for s in R.LADDERS if any(k[1] == s for k in by)]
    orbits, curves_csv = [], []
    for oid, p in prep.items():
        sc, pil = p["scope"], p["pilot"]
        o = {"id": oid, "q_in": pil["q_in"], "q_out": pil["q_out"], "X": pil["X"], "masses": p["masses"],
             "verdict": p["label_record"]["verdict"], "mu": p["mu"], "in_scope": sc["in_scope"],
             "angles": sc["angles"], "turns_of_slow_angle": min(sc["turns"]) if sc["turns"] else None,
             "beats_of_the_two_angles": (HORIZON * abs(sc["angles"][1] - sc["angles"][0])) if sc["angles"] else None,
             "ell": p["orb"]["ell"], "steps_per_period": p["orb"]["steps_per_period"], "stages": {}}
        for stage in stages:
            ladder = R.LADDERS[stage]
            rs = by.get((oid, stage), [])
            if not rs:
                continue
            cur = U.share_curve(rs, ladder, HORIZON)
            cur_mid = U.share_curve(rs, ladder, MID)
            r50, code = U.rho50_of(cur)
            r50m, codem = U.rho50_of(cur_mid)
            fall = U.fall_of(cur)
            st = {"ladder": ladder, "n_runs": len(rs), "shares": [c["share"] for c in cur],
                  "shares_at_1000_periods": [c["share"] for c in cur_mid],
                  "rho_50": r50, "rho_50_code": code, "rho_50_at_1000_periods": r50m, "rho_50_code_at_1000_periods": codem,
                  "log10_rho50_2000_over_1000": (math.log10(r50 / r50m) if code == 0 and codem == 0 else None),
                  "regular_radius_level_0p9": U.nb.regular_radius([{"rho": c["rho"], "share": c["share"]} for c in cur], level=0.9)["regular_radius"],
                  "fall": None, "all_lost_at_top_rung": bool(cur[-1]["share"] == 0.0),
                  "largest_rung_with_a_regular_near_neighbour": max((c["rho"] for c in cur if c["share"]), default=None),
                  "labels_total": {k: int(sum(c[k] for c in cur)) for k in ("regular_near", "regular_not_near", "chaotic", "unreliable", "escape", "close", "steplimit", "fail")},
                  "level_shift_median_by_rung": [c["level_shift_median"] for c in cur],
                  "cpu_mean_by_rung": [c["cpu_mean"] for c in cur], "periods_mean_by_rung": [c["periods_mean"] for c in cur]}
            if code == 0:
                jn = int(np.argmin([abs(math.log(c["rho"] / r50)) for c in cur]))
                st["rung_nearest_rho_50"] = cur[jn]["rho"]
                st["level_shift_median_at_rung_nearest_rho_50"] = cur[jn]["level_shift_median"]
            if fall:
                lo, hi = ladder[fall[0]], ladder[fall[1]]
                st["fall"] = {"last_rung_with_share_ge_0p9": lo, "first_later_rung_with_share_le_0p1": hi,
                              "width_decades": math.log10(hi / lo), "rungs_of_this_ladder_strictly_inside": fall[1] - fall[0] - 1,
                              "rungs_inside_by_candidate_ladder": {k: len(inside_fall(v, lo, hi)) for k, v in CANDIDATE_LADDERS.items()}}
            # non-monotone curves: a later rung with a larger share than an earlier one by more than 2 of 16
            sh = [c["share"] for c in cur]
            st["non_monotone_steps"] = [[ladder[i], ladder[i + 1], sh[i], sh[i + 1]] for i in range(len(sh) - 1) if sh[i + 1] - sh[i] > 2.0 / 16 + 1e-12]
            o["stages"][stage] = st
            for c, cm in zip(cur, cur_mid):
                curves_csv.append({"orbit": oid, "stage": stage, "rho": c["rho"], "n": c["n"], "share_2000": c["share"],
                                   "share_1000": cm["share"], **{k: c[k] for k in ("regular_near", "regular_not_near", "chaotic", "unreliable", "escape", "close", "steplimit", "fail")},
                                   "level_shift_median": c["level_shift_median"], "cpu_mean": c["cpu_mean"], "periods_mean": c["periods_mean"]})
        orbits.append(o)

    # cost
    done = [r for r in rows if r.get("status") == "completed"]
    cpu_all = [r.get("cpu_integrate", 0.0) + r.get("cpu_indicators", 0.0) for r in rows]
    cpu_done = [r.get("cpu_integrate", 0.0) + r.get("cpu_indicators", 0.0) for r in done]
    cpu_lin = [r.get("cpu_linear", 0.0) for r in rows]
    cost = {"runs": len(rows), "runs_reaching_2000_periods": len(done),
            "cpu_seconds_per_run_reaching_the_horizon": {"mean": float(np.mean(cpu_done)), "p50": float(np.median(cpu_done)),
                                                         "p95": float(np.percentile(cpu_done, 95)), "max": float(np.max(cpu_done))},
            "cpu_seconds_per_run_all": {"mean": float(np.mean(cpu_all))},
            "cpu_seconds_label_linear_part_per_run": {"mean": float(np.mean(cpu_lin)), "max": float(np.max(cpu_lin))},
            "cpu_hours_total_neighbours": float(sum(cpu_all) / 3600), "cpu_hours_total_label_linear_part": float(sum(cpu_lin) / 3600),
            "cpu_seconds_preparation_per_orbit": float(np.mean([p["cpu_prep"] for p in prep.values()]))}
    # projection for the proposed ladder: mean cpu per run by rung of stage quarter (rungs 1e-4..0.1) and of stage half below 1e-4
    proj = None
    if PROPOSED.startswith("proposed"):
        lad = CANDIDATE_LADDERS[PROPOSED]
        per_rung = []
        for rho in lad:
            vals = []
            for (oid, stage), rs in by.items():
                if prep[oid]["label_record"]["verdict"] != "stable":
                    continue
                vals += [r.get("cpu_integrate", 0.0) + r.get("cpu_indicators", 0.0) + r.get("cpu_linear", 0.0) for r in rs
                         if abs(math.log10(r["rho"] / rho)) < 0.01]
            per_rung.append(float(np.mean(vals)) if vals else None)
        full = float(np.mean(cpu_done) + np.mean(cpu_lin))
        filled = [v if v is not None else full for v in per_rung]
        un = [r.get("cpu_integrate", 0.0) + r.get("cpu_indicators", 0.0) + r.get("cpu_linear", 0.0)
              for (oid, stage), rs in by.items() if prep[oid]["label_record"]["verdict"] != "stable" for r in rs ]
        proj = {"ladder": lad, "mean_cpu_seconds_per_run_by_rung_linearly_stable_pilot_orbits": per_rung,
                "rungs_not_piloted_filled_with_full_run_cost": [lad[i] for i, v in enumerate(per_rung) if v is None],
                "cpu_seconds_per_orbit_at_32_neighbours": 32 * sum(filled),
                "cpu_seconds_per_orbit_upper_all_runs_full": 32 * len(lad) * full,
                "mean_cpu_seconds_per_run_linearly_unstable_pilot_orbit": float(np.mean(un)) if un else None}
        n_st, n_un = 64, 16
        un_orbit = 32 * len(lad) * (proj["mean_cpu_seconds_per_run_linearly_unstable_pilot_orbit"] or full)
        proj["cpu_hours_64_in_scope_plus_16_linearly_unstable"] = (n_st * proj["cpu_seconds_per_orbit_at_32_neighbours"] + n_un * un_orbit) / 3600
        proj["cpu_hours_upper_80_orbits_all_runs_full"] = (n_st + n_un) * proj["cpu_seconds_per_orbit_upper_all_runs_full"] / 3600

    stable = [o for o in orbits if o["verdict"] == "stable"]
    head = {}
    for stage in stages:
        r50 = [o["stages"][stage]["rho_50"] for o in stable if stage in o["stages"] and o["stages"][stage]["rho_50_code"] == 0]
        head[stage] = {
            "rho_50_linearly_stable": {o["id"]: [o["stages"][stage]["rho_50"], o["stages"][stage]["rho_50_code"]] for o in stable if stage in o["stages"]},
            "rho_50_range": [min(r50), max(r50)] if r50 else None,
            "rho_50_span_decades": math.log10(max(r50) / min(r50)) if len(r50) > 1 else None,
            "sd_log10_rho_50": float(np.std(np.log10(r50), ddof=1)) if len(r50) > 1 else None,
            "fall_width_decades": {o["id"]: (o["stages"][stage]["fall"] or {}).get("width_decades") for o in stable if stage in o["stages"]},
            "rungs_strictly_inside_each_fall": {o["id"]: (o["stages"][stage]["fall"] or {}).get("rungs_inside_by_candidate_ladder") for o in stable if stage in o["stages"]},
            "regular_not_near_runs_linearly_stable": int(sum(o["stages"][stage]["labels_total"]["regular_not_near"] for o in stable if stage in o["stages"])),
            "all_lost_at_top_rung": {o["id"]: o["stages"][stage]["all_lost_at_top_rung"] for o in orbits if stage in o["stages"]},
            "log10_rho50_2000_over_1000": {o["id"]: o["stages"][stage]["log10_rho50_2000_over_1000"] for o in stable if stage in o["stages"]},
        }
    # the same orbit in independent draws of 16 neighbours per rung (one draw per stage)
    rep = {}
    for o in stable:
        v = {s: o["stages"][s]["rho_50"] for s in stages if s in o["stages"] and o["stages"][s]["rho_50_code"] == 0}
        if len(v) > 1:
            rep[o["id"]] = {"rho_50_by_stage": v, "spread_decades": math.log10(max(v.values()) / min(v.values())),
                            "geometric_mean": float(np.exp(np.mean(np.log(list(v.values())))))}
    head["rho_50_across_stages"] = rep
    if rep:
        gm = [r["geometric_mean"] for r in rep.values()]
        head["rho_50_geometric_mean_range"] = [min(gm), max(gm)]
        head["rho_50_geometric_mean_span_decades"] = math.log10(max(gm) / min(gm))
        head["largest_spread_across_stages_decades"] = max(r["spread_decades"] for r in rep.values())
    head["level_shift_median_at_rung_nearest_rho_50"] = {
        o["id"]: {s: o["stages"][s].get("level_shift_median_at_rung_nearest_rho_50") for s in stages if s in o["stages"]} for o in stable}
    un = [o for o in orbits if o["verdict"] != "stable"]
    head["linearly_unstable_largest_share_at_any_rung"] = {
        o["id"]: {s: [max(o["stages"][s]["shares"]), o["stages"][s]["ladder"][int(np.argmax(o["stages"][s]["shares"]))]]
                  for s in stages if s in o["stages"]} for o in un}
    summary = {"status": U.BANNER, "horizon_periods": HORIZON, "mid_horizon_periods": MID, "n_neighbours_per_rung": R.N_NEIGHBOURS,
               "label": "label v2, candidate c of experiments/100_label_repair/label_v2.py, unchanged",
               "headline": head, "candidate_ladders": CANDIDATE_LADDERS, "cost": cost, "cost_projection_proposed_ladder": proj,
               "orbits": orbits}
    U.write_json(U.OUT / "pilot_summary.json", summary)
    with (U.OUT / "pilot_share_curves.csv").open("w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(curves_csv[0].keys()))
        w.writeheader()
        w.writerows(curves_csv)
    with (U.OUT / "pilot_orbits.csv").open("w", newline="") as fh:
        cols = ["id", "q_in", "q_out", "X", "m1", "m2", "m3", "verdict", "mu", "in_scope", "omega_1", "omega_2", "turns_of_slow_angle",
                "beats_of_the_two_angles", "ell", "steps_per_period"]
        for stage in stages:
            cols += [f"rho_50_{stage}", f"rho_50_code_{stage}", f"rho_50_at_1000_periods_{stage}", f"fall_lo_{stage}", f"fall_hi_{stage}"]
        w = csv.writer(fh)
        w.writerow(cols)
        for o in orbits:
            row = [o["id"], o["q_in"], o["q_out"], o["X"], *o["masses"], o["verdict"], o["mu"], o["in_scope"],
                   *(o["angles"] or [None, None]), o["turns_of_slow_angle"], o["beats_of_the_two_angles"], o["ell"], o["steps_per_period"]]
            for stage in stages:
                st = o["stages"].get(stage) or {}
                f = st.get("fall") or {}
                row += [st.get("rho_50"), st.get("rho_50_code"), st.get("rho_50_at_1000_periods"),
                        f.get("last_rung_with_share_ge_0p9"), f.get("first_later_rung_with_share_le_0p1")]
            w.writerow(row)

    # tables
    L = ["# Experiment 114: tables of the blind pilot", "",
         f"**DEVELOPMENT PHASE, BLIND.** Six pilot orbits of the family {U.uf.SOURCE} ({FAMILY_TEXT}). "
         "They are seen and excluded from any test. Every number below is measured; no prediction of a radius was computed for "
         "these orbits and none is compared here. Written by `u05_pilot_analyse.py` from `pilot_neighbours.jsonl`.", "",
         "Terms: a *neighbour* starts at scale-free distance rho from the orbit; it is *regular and near* (label v2) when it reaches the "
         "horizon without escape or close approach, its energy error is at most 1e-9, its chaos indicator MEGNO is at most 3 and its "
         "excursion is at most 3 times that of the linearised motion of the same displacement. *Share*: the part of the 16 neighbours "
         "of a rung that are regular and near. *rho_50*: the distance at which the share falls through 1/2 (interpolated in log rho; "
         "code 0 inside the ladder, -1 below it, +1 above it). *Fall*: from the last rung with share at least 0.9 to the nearest later "
         "rung with share at most 0.1.", "",
         "## Orbits", "",
         "| Orbit | q_in | q_out | X | Verdict | mu | In scope | Angles (turns per period) | Turns of the slower angle in 2,000 periods | Steps per period |",
         "|---|---|---|---|---|---|---|---|---|---|"]
    for o in orbits:
        L.append("| %s | %.4f | %.4f | %.4f | %s | %.6f | %s | %s | %s | %d |" % (
            o["id"].replace(PFX, ""), o["q_in"], o["q_out"], o["X"], "linearly " + o["verdict"], o["mu"], "yes" if o["in_scope"] else "no",
            "-" if not o["angles"] else "%.4f, %.4f" % tuple(o["angles"]), "-" if o["turns_of_slow_angle"] is None else "%.0f" % o["turns_of_slow_angle"],
            o["steps_per_period"]))
    for stage in stages:
        ladder = R.LADDERS[stage]
        L += ["", f"## Stage '{stage}': share of regular-and-near neighbours at 2,000 periods (16 per rung)", "",
              "| rho | " + " | ".join(o["id"].replace(PFX, "") for o in orbits) + " |", "|---|" + "---|" * len(orbits)]
        for i, rho in enumerate(ladder):
            L.append("| %.3g | " % rho + " | ".join("%.2f" % o["stages"][stage]["shares"][i] for o in orbits) + " |")
        L += ["", "| Orbit | rho_50 (code) | rho_50 at 1,000 periods | Fall from | to | Width (decades) | Rungs of this ladder strictly inside | Regular, not near | Lost by close approach | by escape | chaotic (MEGNO) |",
              "|---|---|---|---|---|---|---|---|---|---|---|"]
        for o in orbits:
            st = o["stages"][stage]
            f = st["fall"] or {}
            lt = st["labels_total"]
            L.append("| %s | %.3g (%+d) | %.3g | %s | %s | %s | %s | %d | %d | %d | %d |" % (
                o["id"].replace(PFX, ""), st["rho_50"], st["rho_50_code"], st["rho_50_at_1000_periods"],
                "-" if not f else "%.3g" % f["last_rung_with_share_ge_0p9"], "-" if not f else "%.3g" % f["first_later_rung_with_share_le_0p1"],
                "-" if not f else "%.2f" % f["width_decades"], "-" if not f else "%d" % f["rungs_of_this_ladder_strictly_inside"],
                lt["regular_not_near"], lt["close"], lt["escape"], lt["chaotic"]))
    # rungs that have the same index and the same distance in two stages: the same neighbours, run twice
    twice = []
    for i, sa in enumerate(stages):
        for sb in stages[i + 1:]:
            for j, (ra, rb) in enumerate(zip(R.LADDERS[sa], R.LADDERS[sb])):
                if ra == rb:
                    A = {(r["orbit"], r["k"]): r for (oid, st), rs in by.items() if st == sa for r in rs if r["rho_index"] == j}
                    B = {(r["orbit"], r["k"]): r for (oid, st), rs in by.items() if st == sb for r in rs if r["rho_index"] == j}
                    same = sum(A[k]["label_v2"] == B[k]["label_v2"] and A[k]["t_end"] == B[k]["t_end"] for k in A if k in B)
                    twice.append("Rung %.3g has index %d in the stages '%s' and '%s': the same %d neighbours run twice, labels and end times equal for %d"
                                 % (ra, j, sa, sb, len(A), same))
    twice_text = ("; ".join(twice) + ".") if twice else "No rung has the same index and distance in two stages."
    L += ["", "## Measured rho_50 of the linearly stable pilot orbits in the stages", "",
          "The sampler's random draw depends on the orbit, the index of the rung in its ladder and the number of the neighbour, "
          "not on the distance or the stage. The stages are therefore not independent samples: the 16 directions and "
          "phases of rung index j are the same in every stage and are only placed at different distances. " + twice_text, "",
          "| Orbit | X | " + " | ".join(f"rho_50, stage '{s}'" for s in stages) + " | Geometric mean | Spread (decades) | Level shift (median) at the rung nearest rho_50, by stage |",
          "|---|---|" + "---|" * (len(stages) + 3)]
    for o in stable:
        r = rep.get(o["id"])
        L.append("| %s | %.2f | " % (o["id"].replace(PFX, ""), o["X"]) + " | ".join("%.3g" % o["stages"][s]["rho_50"] for s in stages)
                 + " | %s | %s | %s |" % ("-" if not r else "%.3g" % r["geometric_mean"], "-" if not r else "%.2f" % r["spread_decades"],
                                           ", ".join("%.3f" % (o["stages"][s].get("level_shift_median_at_rung_nearest_rho_50") or float("nan")) for s in stages)))
    for o in un:
        L += ["", "Linearly unstable pilot orbit %s (mu = %.4f per period): largest share at any rung %s." % (
            o["id"].replace(PFX, ""), o["mu"],
            "; ".join("stage '%s' %.2f at rho = %.3g" % (s, *head["linearly_unstable_largest_share_at_any_rung"][o["id"]][s]) for s in stages))]
    hz = U.OUT / "pilot_horizon.json"
    if hz.exists():
        H = json.loads(hz.read_text())
        L += ["", "## Horizon check: the neighbours of stage '%s' followed for 8,000 periods (`u06_pilot_horizon.py`)" % H.get("stage", "eighth"), "",
              "| Orbit | rho_50 at 2,000 periods | at 4,000 | at 8,000 | log10(8,000 / 2,000) | Regular and near at 2,000 periods | of these lost by 8,000 |",
              "|---|---|---|---|---|---|---|"]
        for o in H["orbits"]:
            L.append("| %s | %.3g | %.3g | %.3g | %s | %d | %d |" % (
                o["id"].replace(PFX, ""), o["rho50_2000"], o["rho50_4000"], o["rho50_8000"],
                "-" if o["log10_rho50_8000_over_2000"] is None else "%+.3f" % o["log10_rho50_8000_over_2000"],
                o["neighbours_regular_near_at_2000"], o["neighbours_regular_near_at_2000_lost_by_8000"]))
        L += ["", "Labels at 2,000 periods of the 8,000-period runs equal to those of the 2,000-period runs: %d of %d." % tuple(H["labels_at_2000_equal_to_the_2000_period_runs"])]
    L += ["", "## Rungs of candidate ladders strictly inside each measured fall", ""]
    for stage in stages:
        L += [f"Falls as measured in stage '{stage}':", "", "| Orbit | " + " | ".join(CANDIDATE_LADDERS) + " |", "|---|" + "---|" * len(CANDIDATE_LADDERS)]
        for o in stable:
            f = o["stages"][stage]["fall"]
            L.append("| %s | " % o["id"].replace(PFX, "") + " | ".join("-" if not f else str(f["rungs_inside_by_candidate_ladder"][k]) for k in CANDIDATE_LADDERS) + " |")
        L.append("")
    L += ["## Cost", "",
          "- runs: %d, of which %d reached 2,000 periods" % (cost["runs"], cost["runs_reaching_2000_periods"]),
          "- CPU seconds per run that reaches 2,000 periods: mean %.2f, median %.2f, 95 %% point %.2f, largest %.2f" % (
              cost["cpu_seconds_per_run_reaching_the_horizon"]["mean"], cost["cpu_seconds_per_run_reaching_the_horizon"]["p50"],
              cost["cpu_seconds_per_run_reaching_the_horizon"]["p95"], cost["cpu_seconds_per_run_reaching_the_horizon"]["max"]),
          "- the linearised motion that the label needs: mean %.3f CPU s per run" % cost["cpu_seconds_label_linear_part_per_run"]["mean"],
          "- all pilot runs: %.3f CPU hours for the neighbours and %.3f for the label" % (cost["cpu_hours_total_neighbours"], cost["cpu_hours_total_label_linear_part"])]
    if proj:
        L += ["- proposed ladder, 32 neighbours per rung: %.0f CPU s per linearly stable orbit from the pilot means; "
              "64 in-scope + 16 linearly unstable orbits: %.1f CPU hours (upper estimate with every run at full length: %.1f)" % (
                  proj["cpu_seconds_per_orbit_at_32_neighbours"], proj["cpu_hours_64_in_scope_plus_16_linearly_unstable"],
                  proj["cpu_hours_upper_80_orbits_all_runs_full"])]
    (U.OUT / "pilot_tables.md").write_text("\n".join(L) + "\n")
    print(json.dumps(head, indent=1))
    print(json.dumps(cost, indent=1))
    if proj:
        print(json.dumps(proj, indent=1))
    for stage in stages:
        print("stage", stage)
        for o in orbits:
            st = o["stages"][stage]
            print("  %-11s X %.2f %-8s rho_50 %.3g (%+d)  shares %s" % (o["id"], o["X"], o["verdict"], st["rho_50"], st["rho_50_code"],
                                                                       " ".join("%.2f" % s for s in st["shares"])))


if __name__ == "__main__":
    main()
