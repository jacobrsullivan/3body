"""Design numbers for round 3: sample sizes of (A), expected class counts, the set (D), the
open sets (E), the cost table and the wall time.

DEVELOPMENT-PHASE design work; everything here is exploratory and uses development data only:
the 417 orbits sampled in opening 1 (results/084_opening1_diagnosis/orbits.json, built from the
frozen run), R3 and its pilot (D_orbits.csv, D_pilot_orbits.csv), the open orbit index
(identity columns only). Nothing is integrated. Reads the outputs of s01 to s05.

Run from the investigation root (a few seconds):
    nice -n 5 .env/bin/python experiments/102_round3_sets/s06_design.py
Writes results/102_round3_sets/design.json, D_candidates.json, tables.md.
"""
from __future__ import annotations

import collections
import csv
import json
import math
import re

import numpy as np

import r3lib as L

LADDER = [1e-5, 3e-5, 1e-4, 3e-4, 1e-3, 3e-3, 1e-2, 3e-2, 1e-1]
DESIGNS = {"frozen (32 per rung, 64 at 1e-4; 320 per orbit)": [32, 32, 64, 32, 32, 32, 32, 32, 32],
           "P (32 on each of the nine rungs; 288 per orbit)": [32] * 9,
           "L64 (16 per rung, 64 at 1e-4; 192 per orbit)": [16, 16, 64, 16, 16, 16, 16, 16, 16],
           "L (16 on each of the nine rungs; 144 per orbit)": [16] * 9}
PROPOSED = dict(L.PROPOSED_A)
PROPOSED_DESIGN = "P (32 on each of the nine rungs; 288 per orbit)"
BUDGET_H = 40.0
WORKERS, EFFICIENCY = 8, 0.98
SEED_D, STREAM_D = 20261227, "liliao_large/roadmap_case1:round3"
D_LADDER = [0.01, 0.018, 0.03, 0.056, 0.1, 0.178, 0.3, 0.56]
D_N_ORBITS, D_N_NB = 96, 32


def spearman(a, b):
    from scipy.stats import spearmanr
    return float(spearmanr(a, b).statistic)


def main():
    L.require_sealed()
    res = {"status": "development-phase design work; exploratory; nothing here is frozen"}
    basis = json.loads((L.OUT / "A_cost_basis.json").read_text())
    cand = json.loads((L.OUT / "A_candidates.json").read_text())
    orbits = json.loads((L.ROOT / "results/084_opening1_diagnosis/orbits.json").read_text())

    # ---------------- A: cost per orbit by design and stratum
    per = {s: np.array(v["mean_cpu_seconds_per_neighbour_by_rung"]) for s, v in basis["by_stratum"].items()}
    cost_orbit = {d: {s: float(np.dot(per[s], n)) for s in per} for d, n in DESIGNS.items()}
    res["A_cost_per_orbit_seconds"] = cost_orbit

    def total_h(design, counts):
        return sum(cost_orbit[design][s] * n for s, n in counts.items()) / 3600.0
    res["A_proposed"] = {"design": PROPOSED_DESIGN, "orbits_per_stratum": PROPOSED,
                         "eligible_per_stratum": {s: cand["strata"][s]["eligible"] for s in cand["strata"]},
                         "neighbour_runs": int(sum(PROPOSED.values()) * sum(DESIGNS[PROPOSED_DESIGN])),
                         "cpu_hours_by_stratum": {s: cost_orbit[PROPOSED_DESIGN][s] * n / 3600 for s, n in PROPOSED.items()},
                         "cpu_hours_neighbours": total_h(PROPOSED_DESIGN, PROPOSED)}
    alt = {}
    for d in DESIGNS:
        fixed = {k: v for k, v in PROPOSED.items() if k != "st4"}
        room = BUDGET_H * 3600 - sum(cost_orbit[d][s] * n for s, n in fixed.items())
        alt[d] = {"cpu_hours_with_the_proposed_counts": total_h(d, PROPOSED),
                  "largest_st4_count_under_40_cpu_hours_other_strata_as_proposed": int(room // cost_orbit[d]["st4"])}
    res["A_alternative_designs"] = alt

    # ---------------- A: class balance by rung in the development sample (label with the departure bound off)
    def yes(o, label, j):
        return o["o3"][label]["share"][j] >= 0.5
    bal = {}
    for label in ("departure_off", "primary"):
        bal[label] = {}
        for s in ("st1", "st2", "st3", "st4", "un1", "un2", "un3", "un4", "un5"):
            oo = [o for o in orbits if o["stratum"] == s]
            bal[label][s] = {"n": len(oo), "orbits_with_at_least_half_regular_by_rung": [int(sum(yes(o, label, j) for o in oo)) for j in range(9)],
                             "orbits_with_Y_1": int(sum(o["o3"][label]["Y"] for o in oo))}
    res["dev_class_balance_by_rung"] = {"rho_ladder": LADDER, **bal}
    n_st_all = sum(PROPOSED[s] for s in ("st2", "st3", "st4"))
    exp = {}
    for label in ("departure_off", "primary"):
        e_yes = np.zeros(9); e_no = np.zeros(9)
        for s in ("st2", "st3", "st4"):
            p = np.array(bal[label][s]["orbits_with_at_least_half_regular_by_rung"]) / bal[label][s]["n"]
            e_yes += PROPOSED[s] * p; e_no += PROPOSED[s] * (1 - p)
        ey = sum(PROPOSED[s] * bal[label][s]["orbits_with_Y_1"] / bal[label][s]["n"] for s in ("st2", "st3", "st4"))
        exp[label] = {"expected_yes_by_rung": e_yes.round(1).tolist(), "expected_no_by_rung": e_no.round(1).tolist(),
                      "expected_Y1_at_1e-4": round(ey, 1), "expected_Y0_at_1e-4": round(sum(PROPOSED[s] for s in ("st2", "st3", "st4")) - ey, 1)}
    res["A_expected_class_counts_linearly_stable_proposed_sample"] = exp

    # probability that both classes hold at least 20 orbits, with the development rates uncertain (Jeffreys posterior per stratum)
    from scipy.stats import beta as beta_dist
    rng = np.random.default_rng(20261227)
    n_sim = 20000
    prob = {}
    for label in ("departure_off", "primary"):
        prob[label] = {}
        for key, j in (("at least half regular at 3e-4", 3), ("at least half regular at 1e-3", 4), ("at least half regular at 3e-3", 5),
                       ("at least half regular at 1e-4", 2), ("Y at 1e-4 (share at least 0.9)", None)):
            yes_tot = np.zeros(n_sim)
            for s in ("st2", "st3", "st4"):
                k = bal[label][s]["orbits_with_Y_1"] if j is None else bal[label][s]["orbits_with_at_least_half_regular_by_rung"][j]
                n = bal[label][s]["n"]
                pp = rng.beta(k + 0.5, n - k + 0.5, n_sim)
                yes_tot += rng.binomial(PROPOSED[s], pp)
            no_tot = n_st_all - yes_tot
            prob[label][key] = {"P_both_classes_at_least_20": float(((yes_tot >= 20) & (no_tot >= 20)).mean()),
                                "no_class_q05_q50_q95": [float(x) for x in np.quantile(no_tot, [0.05, 0.5, 0.95])]}
    res["A_probability_both_classes_at_least_20"] = prob
    lb = {}
    for n in (10, 20, 30, 45, 60, 96):
        full = float(beta_dist.ppf(0.05, n, 1))
        kmin = next((k for k in range(n + 1) if k > 0 and beta_dist.ppf(0.05, k, n - k + 1) >= 0.8), None)
        lb[str(n)] = {"exact_one_sided_95_lower_bound_when_all_n_agree": full, "smallest_number_agreeing_for_a_lower_bound_of_0.8": kmin}
    res["class_size_and_exact_lower_bounds"] = lb

    # ---------------- A: how alike are orbits at neighbouring mass-grid points (development sample)
    st = [o for o in orbits if o["S_bin"] == 1]
    g = np.array([[int(round(o["masses"][0] * 1000)), int(round(o["masses"][1] * 1000))] for o in st])
    lr = np.log10(np.array([o["o3"]["departure_off"]["rho50"] if o["o3"]["departure_off"]["rho50_code"] == 0
                            else (LADDER[0] / 3 if o["o3"]["departure_off"]["rho50_code"] < 0 else LADDER[-1] * 3) for o in st]))
    strat = np.array([o["stratum"] for o in st])
    dist = np.abs(g[:, None, :] - g[None, :, :]).max(axis=2)
    iu = np.triu_indices(len(st), 1)
    dl = np.abs(lr[:, None] - lr[None, :])[iu]
    dd = dist[iu]
    same = (strat[:, None] == strat[None, :])[iu]
    res["A_neighbouring_grid_points_dev"] = {
        "quantity": "absolute difference of log10 rho_50 (departure bound off) between two sampled linearly stable orbits",
        "pairs_at_grid_distance_1": {"n": int((dd == 1).sum()), "median": float(np.median(dl[dd == 1])) if (dd == 1).any() else None},
        "pairs_at_grid_distance_2": {"n": int((dd == 2).sum()), "median": float(np.median(dl[dd == 2])) if (dd == 2).any() else None},
        "pairs_at_grid_distance_3_to_5": {"n": int(((dd >= 3) & (dd <= 5)).sum()), "median": float(np.median(dl[(dd >= 3) & (dd <= 5)]))},
        "pairs_of_the_same_stratum_at_grid_distance_above_20": {"n": int((same & (dd > 20)).sum()), "median": float(np.median(dl[same & (dd > 20)]))}}

    # ---------------- A: cost of the re-checks in opening 1, relative to the neighbour runs
    def cpu_sum(path):
        tot = 0.0; n = 0
        with open(path) as f:
            for line in f:
                r = json.loads(line)
                tot += r.get("cpu_integrate", 0.0) + r.get("cpu_indicators", 0.0); n += 1
        return tot / 3600, n
    tol_h, tol_n = cpu_sum(L.RUN080 / "recheck_tol.jsonl")
    mp_h, mp_n = cpu_sum(L.RUN080 / "recheck_mp.jsonl")
    stages = {r["stage"]: r for r in L.read_jsonl(L.RUN080 / "stages.jsonl")}
    res["opening_1_other_costs"] = {
        "neighbours_cpu_hours": basis["cpu_hours_all_417_orbits"], "neighbours_wall_seconds_10_workers": stages["neighbours"]["wall_seconds"],
        "recheck_tolerance": {"runs": tol_n, "cpu_hours": tol_h, "share_of_neighbour_cpu": tol_h / basis["cpu_hours_all_417_orbits"]},
        "recheck_113_bits": {"runs": mp_n, "cpu_hours": mp_h},
        "wall_seconds": {k: stages[k]["wall_seconds"] for k in ("labeller_b", "prep", "conversion", "modewise")}}

    # ---------------- D: all 48 orbits of R3 with the pilot rungs
    d0 = {r["id"]: r for r in csv.DictReader(open(L.OUT / "D_orbits.csv"))}
    dp = {r["id"]: r for r in csv.DictReader(open(L.OUT / "D_pilot_orbits.csv"))}
    rows = []
    for i, r in d0.items():
        r50 = float(dp[i]["rho50_primary"]) if i in dp else float(r["rho50_primary"])
        code = int(dp[i]["code_primary"]) if i in dp else int(r["code_primary"])
        sh = {0.03: float(r["share_at_0.03_primary"]), 0.1: float(r["share_at_0.1_primary"]),
              0.178: float(dp[i]["share_primary_0.178"]) if i in dp else None,
              0.3: float(dp[i]["share_primary_0.3"]) if i in dp else None}
        rows.append({"id": i, "rho_S2": float(r["rho_S2"]), "S2": float(r["S2"]), "S0": float(r["S0_margin"]), "rho50": r50, "code": code, "share": sh})
    r50 = np.array([r["rho50"] for r in rows]); rs2 = np.array([r["rho_S2"] for r in rows])
    rule = {}
    for c in (1.0, 1.26, 2.0, 2.26):
        rule[f"c = {c}"] = {}
        for rho in (0.03, 0.1):
            pred = c * rs2 > rho
            meas = np.array([r["share"][rho] >= 0.5 for r in rows])
            rule[f"c = {c}"][f"rho = {rho}"] = {"predicted_yes": int(pred.sum()), "measured_yes": int(meas.sum()),
                                                 "agree": int((pred == meas).sum()), "of": len(rows)}
    res["D_all_48"] = {
        "rho50_inside_extended_ladder": int(sum(r["code"] == 0 for r in rows)),
        "rho50_quantiles": L.quantiles(r50), "rho_S2_quantiles": L.quantiles(rs2),
        "rho50_over_rho_S2_quantiles": L.quantiles(r50 / rs2),
        "spearman_rho_S2_with_rho50": spearman(rs2, r50), "spearman_S2_with_rho50": spearman([r["S2"] for r in rows], r50),
        "spearman_S0_margin_with_rho50": spearman([r["S0"] for r in rows], r50),
        "rule_regular_at_rho_iff_rho_below_c_rho_S2": rule,
        "note": "rho_50 of the 33 orbits above the old ladder comes from two rungs (0.1 and 0.178) with 16 neighbours each: coarse"}
    # cost of a fresh D set on the proposed ladder
    dl_ = json.loads((L.OUT / "D_ladder.json").read_text())["measured_cost_R3"]
    pil = json.loads((L.OUT / "D_pilot.json").read_text())["cost_new_rungs"]
    known = {0.01: dl_["mean_cpu_seconds_per_neighbour_by_rung"][6], 0.03: dl_["mean_cpu_seconds_per_neighbour_by_rung"][7],
             0.1: dl_["mean_cpu_seconds_per_neighbour_by_rung"][8], 0.178: pil["0.178"]["mean_cpu_seconds_per_neighbour"],
             0.3: pil["0.3"]["mean_cpu_seconds_per_neighbour"], 0.56: pil["0.56"]["mean_cpu_seconds_per_neighbour"],
             1.0: pil["1"]["mean_cpu_seconds_per_neighbour"]}
    known[0.018] = known[0.03]; known[0.056] = known[0.1]      # not measured: taken as the next larger measured rung
    per_orbit = D_N_NB * sum(known[r] for r in D_LADDER)
    res["D_proposed"] = {"ladder": D_LADDER, "neighbours_per_rung": D_N_NB, "orbits": D_N_ORBITS, "n_periods": 2000,
                         "cpu_seconds_per_neighbour_by_rung_used": {str(r): known[r] for r in D_LADDER},
                         "cpu_seconds_per_orbit": per_orbit, "cpu_hours_neighbours": per_orbit * D_N_ORBITS / 3600,
                         "note": "the pilot's costs at 0.178 and above are those of the 33 orbits with the largest radii, so they are upper estimates for a fresh draw"}

    # ---------------- D: candidate list (development tier): fresh seeded order, measured orbits excluded
    import pandas as pd
    from rfi import catalog
    ix = pd.read_parquet(L.ROOT / "data/derived/orbit_index.parquet", columns=["record_id", "subset", "is_view", "orbit_id"])
    ix1 = ix[(ix.subset == "roadmap_case1") & (~ix.is_view)]
    oid = dict(zip(ix1.record_id, ix1.orbit_id))
    ids = sorted(r["id"] for r in catalog.load("liliao_large", "roadmap_case1"))
    pat = re.compile(rb"liliao_large:roadmap_case1:\d+\.\d{4}_\d+\.\d{4}")
    named = set()
    files = []
    whole = []
    for d in sorted(x for x in (L.ROOT / "results").iterdir() if x.is_dir()):
        for p in sorted(d.rglob("*")):
            if p.is_file() and p.name not in ("D_candidates.json", "design.json", "tables.md") and p.stat().st_size < 3e8:
                found = {m.group(0).decode() for m in pat.finditer(p.read_bytes())}
                if len(found) > len(ids) // 2:        # a row for every orbit of the family (labels, fingerprints): not a use
                    whole.append(str(p.relative_to(L.ROOT)))
                elif found:
                    named |= found; files.append({"file": str(p.relative_to(L.ROOT)), "ids_named": len(found)})
    named &= set(ids)
    bad_orbits = {oid[i] for i in named if i in oid}
    elig = [i for i in ids if i not in named and oid.get(i) not in bad_orbits]
    rng = L.stable_rng(SEED_D, STREAM_D, 0)
    order = [elig[j] for j in rng.permutation(len(elig))]
    seen, out_order = set(), []
    for i in order:                      # one record per orbit (the catalogue lists 85 orbits twice)
        if oid.get(i) in seen:
            continue
        seen.add(oid.get(i)); out_order.append(i)
        if len(out_order) == 256:
            break
    L.write_json(L.OUT / "D_candidates.json", {
        "status": "development-phase proposal; development-tier family; no outcome of a listed orbit was computed here",
        "family": "liliao_large/roadmap_case1", "n_records": len(ids), "seed": SEED_D, "stream_text": STREAM_D,
        "exclusion": "every record id of the family named in a file under results/ (any experiment; files that name more than half "
                     "of the family are not counted and are listed), and every record with the same orbit_id "
                     "(data/derived/orbit_index.parquet) as one of them",
        "files_with_ids": files, "whole_family_files_not_counted": whole, "n_ids_named": len(named), "n_eligible": len(elig),
        "order_rule": "sorted eligible ids -> numpy.random.default_rng(SeedSequence([seed, crc32(stream_text), 0])).permutation; "
                      "walk the order and keep the first record of each orbit_id; the first 256 are listed. As in R3, an orbit "
                      "enters the set only if its preparation and its twist status are ok; walk on until the wanted number is reached.",
        "candidates_in_draw_order": out_order})
    res["D_candidates"] = {"n_ids_named_in_earlier_results": len(named), "n_eligible": len(elig), "n_listed": len(out_order)}

    # ---------------- E: open equal-mass orbits with a stored twist that have no stored neighbour runs
    prof = json.loads((L.OUT / "profiles.json").read_text())
    ixs = ix[ix.subset.isin(["stab971", "fig8sat821", "chor462"]) & (~ix.is_view)]
    orbit_of = dict(zip(ixs.record_id, ixs.orbit_id))
    measured = set()
    for s in ("R2", "R2b"):
        for r in json.loads((L.ROOT / f"results/090_replication/{s}/set.json").read_text())["selected"]:
            measured.add(orbit_of.get(r["id"]))
    from rfi import normal_form as nf
    tw_ok = collections.defaultdict(set)
    for name, path in (("stab971", "results/061_twist_stab971/stab971.jsonl"), ("fig8sat821", "results/060_twist_dev/fig8sat821.jsonl"),
                       ("chor462", "results/060_twist_dev/chor462.jsonl")):
        for r in L.read_jsonl(L.ROOT / path):
            tw = r.get("twist")
            if isinstance(tw, dict) and (r.get("label") or {}).get("verdict") == "stable" and nf.apply_thresholds(tw).get("status") == "ok":
                tw_ok[name].add(orbit_of.get(r["id"]))
    all_ok = set().union(*tw_ok.values())
    ixt = pd.read_parquet(L.ROOT / "data/derived/orbit_index.parquet", columns=["subset", "is_view", "orbit_id", "tstar"])
    ixt = ixt[ixt.subset.isin(["stab971", "fig8sat821", "chor462"]) & (~ixt.is_view)]
    t_of = ixt.groupby("orbit_id").tstar.min().to_dict()
    t_new = np.array(sorted(t_of[o] for o in (all_ok - measured)))
    cm = json.loads((L.OUT / "cost_models.json").read_text())
    spt = cm["a_steps_per_period"]["by_set"]["R2b of experiment 090"]["steps_per_unit_tstar"]["q50"]

    def nb_cost(t):
        n = max(300, int(round(9238 / t))); spp = spt * t
        s_ = int(min(512, max(32, 2 ** math.ceil(math.log2(spp / 4.0)))))
        return n * spp * 1.15 * 6.0e-6 + s_ * (n + n // 2) * 4.9e-6
    e_cost = float(sum(144 * nb_cost(t) for t in t_new) / 3600)
    res["E_equal_mass_with_stored_twist"] = {
        "distinct_orbits_with_rung0_verdict_stable_and_twist_ok": {k: len(v) for k, v in tw_ok.items()},
        "distinct_orbits_union": len(all_ok), "of_those_with_neighbour_runs_in_R2_or_R2b": len(all_ok & measured),
        "of_those_not_yet_measured": len(all_ok - measured),
        "tstar_quantiles_of_those_not_yet_measured": L.quantiles(t_new),
        "cpu_hours_neighbours_all_alive_144_per_orbit_rule_of_R2b": e_cost,
        "cpu_hours_expected_at_the_R2b_ratio_of_spent_to_estimated": e_cost * cm["d_neighbours"]["R2b hristov/stab971"]["spent_cpu_hours"]
        / cm["d_neighbours"]["R2b hristov/stab971"]["estimate_all_alive_cpu_hours"],
        "source": "results/060_twist_dev/fig8sat821.jsonl, chor462.jsonl (first pass, frozen thresholds applied here), "
                  "results/061_twist_stab971/stab971.jsonl; identities from data/derived/orbit_index.parquet"}

    # ---------------- cost table and wall time
    a_nb = res["A_proposed"]["cpu_hours_neighbours"]
    n_st = sum(PROPOSED[s] for s in ("st2", "st3", "st4"))
    tw_s = basis["by_stratum"]["st4"]["cpu_twist_seconds_mean"]; pr_s = basis["by_stratum"]["st4"]["cpu_prep_seconds_mean"]
    a_prep = sum(PROPOSED.values()) * pr_s / 3600
    a_conv = stages["conversion"]["wall_seconds"] * 6 / 141 * n_st / 3600
    a_tol = a_nb * res["opening_1_other_costs"]["recheck_tolerance"]["share_of_neighbour_cpu"]
    d_nb = res["D_proposed"]["cpu_hours_neighbours"]
    d_prep = D_N_ORBITS * 1.34 * 1.8 / 3600
    table = [
        ["A", "labels (rung 0)", "0 (stored for all 135,445 orbits in labels.jsonl of the run folder)"],
        ["A", f"preparation with twist, {sum(PROPOSED.values())} orbits", f"{a_prep:.2f}"],
        ["A", f"conversion of S2 to a distance, {n_st} linearly stable orbits", f"{a_conv:.2f}"],
        ["A", f"neighbour runs, {res['A_proposed']['neighbour_runs']:,} runs", f"{a_nb:.1f}"],
        ["A", "tolerance re-check of every fourth neighbour, if kept as in opening 1", f"{a_tol:.1f}"],
        ["A", "re-check at 113 bits, if kept as in opening 1 (144 runs of 500 periods cost this much there)", f"{mp_h:.1f}"],
        ["D", f"labels, preparation and twist, {D_N_ORBITS} orbits (walk of about 1.34 times as many, as in R3: 64 for 48)", f"{d_prep:.2f}"],
        ["D", f"neighbour runs, {D_N_ORBITS * D_N_NB * len(D_LADDER):,} runs", f"{d_nb:.1f}"],
        ["D", "tolerance re-check of every fourth neighbour", f"{0.25 * d_nb:.1f}"]]
    total = a_prep + a_conv + a_nb + a_tol + mp_h + d_prep + d_nb + 0.25 * d_nb
    res["cost_table"] = {"rows": table, "total_cpu_hours": total, "total_cpu_hours_without_rechecks": total - a_tol - mp_h - 0.25 * d_nb,
                         "wall_hours_on_8_workers": total / (WORKERS * EFFICIENCY),
                         "wall_hours_on_8_workers_without_rechecks": (total - a_tol - mp_h - 0.25 * d_nb) / (WORKERS * EFFICIENCY),
                         "efficiency_basis": "opening 1: 52.6 CPU hours of neighbour runs in 19,354 s of wall time on 10 workers (0.98 per worker); "
                                             "R2b: 18.3 CPU hours in 8,411 s on 8 workers (0.98)"}
    L.write_json(L.OUT / "design.json", res)

    md = ["Development-phase design work (experiment 102); written by experiments/102_round3_sets/s06_design.py. Exploratory.", "",
          "### A1. Eligible orbits and proposed numbers per stratum", "",
          "| stratum | margin band | family | excluded | eligible | at least 3 grid steps from every orbit of the 417 | proposed | last draw position used | CPU hours (design P) |", "|---|---|---|---|---|---|---|---|---|"]
    for s, v in cand["strata"].items():
        pos = v["proposed_sample_draw_positions"]
        md.append(f"| {s} | {v['text']} | {v['population_family']:,} | {v['excluded']} | {v['eligible']:,} | "
                  f"{v['eligible_by_guard_distance']['at_least_3_grid_steps_from_every_sampled_orbit']:,} | {PROPOSED.get(s, 0)} | "
                  f"{pos[-1] if pos else '-'} | {res['A_proposed']['cpu_hours_by_stratum'].get(s, 0):.2f} |")
    md += ["", f"Total: {sum(PROPOSED.values())} orbits, {res['A_proposed']['neighbour_runs']:,} neighbour runs, {a_nb:.1f} CPU hours.", "",
           "### A2. Measured cost per orbit (CPU seconds) by design and stratum, from the 417 orbits of opening 1", "",
           "| design | st2 | st3 | st4 | un3 | un4 | un5 | CPU hours with the proposed counts | largest st4 count under 40 CPU hours |", "|---|---|---|---|---|---|---|---|---|"]
    for d in DESIGNS:
        md.append(f"| {d} | " + " | ".join(f"{cost_orbit[d][s]:.0f}" for s in ("st2", "st3", "st4", "un3", "un4", "un5"))
                  + f" | {alt[d]['cpu_hours_with_the_proposed_counts']:.1f} | {alt[d]['largest_st4_count_under_40_cpu_hours_other_strata_as_proposed']} |")
    md += ["", "### A3. Development sample of opening 1: orbits with at least half of the neighbours regular, by distance (label with the departure bound off)", "",
           "| stratum | n | " + " | ".join(f"{r:g}" for r in LADDER) + " | Y = 1 (share at 1e-4 at least 0.9) |", "|---|---|" + "---|" * 10]
    for s, v in bal["departure_off"].items():
        md.append(f"| {s} | {v['n']} | " + " | ".join(str(x) for x in v["orbits_with_at_least_half_regular_by_rung"]) + f" | {v['orbits_with_Y_1']} |")
    e = exp["departure_off"]
    md += ["", f"Expected in the proposed sample of {n_st} linearly stable orbits (development rates times the proposed counts):", "",
           "| | " + " | ".join(f"{r:g}" for r in LADDER) + " |", "|---|" + "---|" * 9,
           "| yes (at least half regular) | " + " | ".join(str(x) for x in e["expected_yes_by_rung"]) + " |",
           "| no | " + " | ".join(str(x) for x in e["expected_no_by_rung"]) + " |", "",
           f"Y at 1e-4 (share at least 0.9): expected {e['expected_Y1_at_1e-4']} with Y = 1 and {e['expected_Y0_at_1e-4']} with Y = 0.", "",
           "### D. liliao_large/roadmap_case1: the 48 orbits of R3 with the pilot rungs", ""]
    da = res["D_all_48"]
    md += [f"- rho_50 inside the extended ladder: {da['rho50_inside_extended_ladder']} of 48; range {da['rho50_quantiles']['q00']:.3f} to {da['rho50_quantiles']['q100']:.3f}, median {da['rho50_quantiles']['q50']:.3f}.",
           f"- rho_50 / rho_S2: q05 {da['rho50_over_rho_S2_quantiles']['q05']:.2f}, median {da['rho50_over_rho_S2_quantiles']['q50']:.2f}, q95 {da['rho50_over_rho_S2_quantiles']['q95']:.2f}.",
           f"- Rank correlation with rho_50: rho_S2 {da['spearman_rho_S2_with_rho50']:.2f}, S2 {da['spearman_S2_with_rho50']:.2f}, linear margin {da['spearman_S0_margin_with_rho50']:.2f}.", "",
           "| rule constant | distance | predicted yes | measured yes | agree |", "|---|---|---|---|---|"]
    for c, v in rule.items():
        for rho, w in v.items():
            md.append(f"| {c} | {rho} | {w['predicted_yes']} | {w['measured_yes']} | {w['agree']} of {w['of']} |")
    md += ["", "### Cost table of the recommended plan", "", "| set | item | CPU hours |", "|---|---|---|"]
    md += [f"| {a} | {b} | {c} |" for a, b, c in table]
    md += [f"| all | total | {total:.1f} (without the re-checks {res['cost_table']['total_cpu_hours_without_rechecks']:.1f}) |", "",
           f"Wall time on 8 workers at {EFFICIENCY} CPU hours per worker hour: {res['cost_table']['wall_hours_on_8_workers']:.1f} hours "
           f"({res['cost_table']['wall_hours_on_8_workers_without_rechecks']:.1f} hours without the re-checks), on a machine that is otherwise idle."]
    (L.OUT / "tables.md").write_text("\n".join(md) + "\n")
    print("\n".join(md))
    for k in ("A_probability_both_classes_at_least_20", "class_size_and_exact_lower_bounds", "A_neighbouring_grid_points_dev", "opening_1_other_costs", "D_proposed", "D_candidates", "E_equal_mass_with_stored_twist",
              "A_expected_class_counts_linearly_stable_proposed_sample"):
        print(k, json.dumps(res[k], indent=1))
    print("unstable dev balance", json.dumps({s: bal["departure_off"][s] for s in ("un1", "un2", "un3", "un4", "un5")}))
    print("primary", json.dumps({s: bal["primary"][s] for s in ("st1", "st2", "st3", "st4")}))


if __name__ == "__main__":
    main()
