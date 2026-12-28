"""Experiment 110: cost table of the round-3 design, from measured per-neighbour costs.

DEVELOPMENT PHASE planning script (rewritten 26 December 2026 for the six sets A, D, C2, L, H, U).
Not part of the test pipeline and not on the list of files of the round-3 freeze. It reads stored
timings of DEVELOPMENT runs only and integrates nothing. No file of a test set is opened, and no
file under results/114_unseen_family/prograde/ (the blind family): the numbers of set U are those
printed in experiments/114_unseen_family/README.md.

Where each number comes from
    set A    results/102_round3_sets/A_cost_basis.json (mean CPU seconds per neighbour by stratum
             and rung, measured on the 417 orbits of opening 1); the share of linearly stable
             orbits that are in scope per stratum from dev_checks/predict_check.csv
    set D    results/102_round3_sets/design.json, key D_proposed (R3 and its extended-ladder pilot)
    set C2   results/090_replication/R4/neighbours.jsonl (CPU seconds stored per neighbour)
    set L    results/113_lagrange_dev/dev_neighbours.jsonl (CPU seconds stored per neighbour, 48
             linearly stable and 8 linearly unstable development draws)
    set H    results/116_hier_dev/dev_neighbours.jsonl (the same, 48 + 6 development draws)
    set U    README of experiment 114, sections 13 and 14 (pilot means of the family, as printed)
    stage 1 (labels, preparation, predictions with E_perp and the strata), the factor of an
    8,000-period run, the factor of a re-check run:
             the rehearsal of this experiment (folder `out_root` of config_rehearsal.json)
Writes results/110_round3_test/cost/cost_table.json and cost_table.md.

    .env/bin/python experiments/110_round3_test/r3_cost.py
"""
from __future__ import annotations

import collections
import json
import sys

sys.dont_write_bytecode = True
import r3_lib as RL  # noqa: E402
from r3_lib import ROOT, HERE  # noqa: E402

OUT = RL.RESULTS / "cost"
EFFICIENCY = 0.98          # CPU hours per worker hour (opening 1 on 10 workers, R2b on 8; experiment 102)
WORKERS = (8, 12)
#: set U, as printed in experiments/114_unseen_family/README.md (the result files of the blind family are not opened)
U_README = {"cpu_hours_64_plus_16_orbits_pilot_means": 11.4, "cpu_hours_if_every_run_reaches_2000_periods": 14.5,
            "cpu_seconds_per_in_scope_orbit": 596.0, "cpu_seconds_per_neighbour_reaching_2000_periods": 0.74,
            "source": "experiments/114_unseen_family/README.md, section 13 (cost) and section 14, item 5"}
H_README = {"cpu_seconds_per_neighbour_reaching_2000_periods": 0.63, "source": "experiments/114_unseen_family/README.md, section 8"}


def per_nb(rows):
    n = len(rows)
    return {"n": n,
            "run": sum((r.get("cpu_integrate") or 0) + (r.get("cpu_indicators") or 0) for r in rows) / max(n, 1),
            "linear": sum(r.get("cpu_linear") or 0 for r in rows) / max(n, 1)}


def by_orbit_cost(path, tag, keep):
    """{orbit: CPU seconds of its neighbour runs with the linear excursions} and {orbit: runs}."""
    cost, n = collections.Counter(), collections.Counter()
    for r in RL.read_jsonl(path):
        if r["id"].split("|")[1] != tag or not keep(r):
            continue
        cost[r["orbit"]] += (r.get("cpu_integrate") or 0) + (r.get("cpu_indicators") or 0) + (r.get("cpu_linear") or 0)
        n[r["orbit"]] += 1
    return cost, n


def main():
    RL.require_sealed()
    cfg = json.loads((HERE / "config_round3.json").read_text())
    reh_cfg = json.loads((HERE / "config_rehearsal.json").read_text())
    reh = ROOT / reh_cfg["out_root"]
    S = cfg["sets"]
    k_step = int(cfg["recheck_tol"]["k_step"])
    res = {"status": "DEVELOPMENT PHASE: planning numbers from stored timings of development runs; nothing here is a test result",
           "efficiency_cpu_hours_per_worker_hour": EFFICIENCY, "workers": list(WORKERS), "sets": {}}

    # ---- measured in the rehearsal (development orbits; small numbers)
    m = {}
    for name in reh_cfg["sets"]:
        d = reh / name
        main_rows = RL.read_jsonl(d / "neighbours.jsonl")
        rc = RL.read_jsonl(d / "recheck_tol.jsonl")
        twins = {(r["orbit"], r["rho_index"], r["k"]) for r in rc}
        same = [r for r in main_rows if (r["orbit"], r["rho_index"], r["k"]) in twins]
        lab, prep, pred = (RL.read_jsonl(d / f) for f in ("labels.jsonl", "prep.jsonl", "predict.jsonl"))
        m[name] = {"main": per_nb(main_rows), "recheck": per_nb(rc), "long": per_nb(RL.read_jsonl(d / "neighbours_long.jsonl")),
                   "cpu_label_per_orbit": sum(r.get("cpu_seconds") or 0 for r in lab) / max(1, len(lab)),
                   "cpu_prep_per_orbit": sum(r.get("cpu_prep", 0) for r in prep) / max(1, len(prep)),
                   "cpu_predict_per_orbit": sum(r.get("cpu_predict", 0) for r in pred) / max(1, len(pred)),
                   "orbits_prepared": len(prep), "orbits_predicted": len(pred),
                   "recheck_over_main_per_neighbour": (per_nb(rc)["run"] + per_nb(rc)["linear"]) / max(per_nb(same)["run"] + per_nb(same)["linear"], 1e-12)}
    long_orbit = {r["orbit"] for r in RL.read_jsonl(reh / "dev_R3" / "neighbours_long.jsonl")}
    same = [r for r in RL.read_jsonl(reh / "dev_R3" / "neighbours.jsonl") if r["orbit"] in long_orbit]
    factor_long = m["dev_R3"]["long"]["run"] / per_nb(same)["run"]
    f_recheck = sum(v["recheck_over_main_per_neighbour"] * v["recheck"]["n"] for v in m.values()) / sum(v["recheck"]["n"] for v in m.values())
    res["measured_in_the_rehearsal"] = dict(m, cpu_factor_of_an_8000_period_run_over_a_2000_period_run_all_neighbours_alive=factor_long,
                                            cpu_of_a_recheck_run_over_the_main_run_of_the_same_neighbour=f_recheck)

    def stage1(n_walked, key, share_twist=1.0):
        """Labels for every walked candidate; the twist of the preparation and the predictions cost
        only for linearly stable candidates (share_twist of the walked ones)."""
        x = m[key]
        return n_walked * (x["cpu_label_per_orbit"] + share_twist * (x["cpu_prep_per_orbit"] + x["cpu_predict_per_orbit"])
                           + (1 - share_twist) * 0.05) / 3600.0

    def recheck(cpu_main_hours):
        return cpu_main_hours / k_step * f_recheck

    # ---- set A (decision U5: orbits in scope and linearly unstable orbits are measured)
    import pandas as pd
    basis = json.loads((ROOT / "results/102_round3_sets/A_cost_basis.json").read_text())["by_stratum"]
    a = S["A"]
    n_nb, n_rungs = a["n_neighbours"], len(a["rho_ladder"])
    pc = pd.read_csv(RL.RESULTS / "dev_checks" / "predict_check.csv")
    pc = pc[pc["set"] == "opened"]
    sample = {s["id"]: s["stratum"] for s in json.loads((ROOT / "results/080_lockbox/liliao_large__nonhier135445/sample.json").read_text())["sample"]}
    pc = pc.assign(stratum=[sample[i] for i in pc["orbit_id"]])
    share_in = {s: float((g["in_scope"] == 1).mean()) for s, g in pc.groupby("stratum")}
    measured = {s: n * (share_in.get(s, 1.0) if s.startswith("st") else 1.0) for s, n in a["orbits_per_stratum"].items()}
    per_orbit = {s: n_nb * sum(basis[s]["mean_cpu_seconds_per_neighbour_by_rung"]) for s in a["orbits_per_stratum"]}
    runs_h = sum(per_orbit[s] * measured[s] for s in measured) / 3600.0
    n_runs = sum(measured.values()) * n_nb * n_rungs
    lin_h = n_runs * m["dev_opened"]["main"]["linear"] / 3600.0
    res["sets"]["A"] = {"orbits_listed": sum(a["orbits_per_stratum"].values()), "orbits_measured_expected": sum(measured.values()),
                        "in_scope_share_of_the_linearly_stable_development_orbits_by_stratum": share_in,
                        "neighbour_runs": n_runs, "cpu_seconds_per_orbit_by_stratum": per_orbit,
                        "cpu_hours": {"stage 1 (labels, preparation, predictions), 223 orbits": stage1(223, "dev_opened", 143 / 223),
                                      "neighbour runs with linear excursions": runs_h + lin_h,
                                      "re-check, every 8th neighbour": recheck(runs_h + lin_h)},
                        "basis": "experiment 102 (A_cost_basis.json: the 417 orbits of opening 1, by stratum and rung)"}

    # ---- set D
    dp = json.loads((ROOT / "results/102_round3_sets/design.json").read_text())["D_proposed"]
    d = S["D"]
    nb_d = d["n_neighbours"]
    by_rho = {float(k): float(v) for k, v in dp["cpu_seconds_per_neighbour_by_rung_used"].items()}
    per_rung = [by_rho[float(r)] for r in d["rho_ladder"]]
    per_orbit_d = nb_d * sum(per_rung)
    n_in, n_short = d["quota"]["in_scope"], d["quota"]["short_horizon"]
    n_runs_d = (n_in + n_short) * nb_d * len(d["rho_ladder"])
    early = sum(per_rung[5:7])
    lo = n_short * nb_d * (factor_long * (sum(per_rung) - early) + early) / 3600.0
    hi = n_short * nb_d * factor_long * sum(per_rung) / 3600.0
    lin_d = n_runs_d * m["dev_R3"]["main"]["linear"] / 3600.0
    main_d = (n_in + n_short) * per_orbit_d / 3600.0
    res["sets"]["D"] = {"orbits": n_in + n_short, "neighbour_runs": n_runs_d, "second_measurement_runs": n_short * nb_d * len(d["rho_ladder"]),
                        "cpu_seconds_per_orbit": per_orbit_d, "candidates_walked_expected": 177,
                        "cpu_hours": {"stage 1 (labels, preparation, predictions), about 177 walked candidates": stage1(177, "dev_R3"),
                                      "neighbour runs with linear excursions": main_d + lin_d,
                                      "second measurement at 8,000 periods, 32 orbits (low)": lo,
                                      "second measurement at 8,000 periods, 32 orbits (high)": hi,
                                      "re-check, every 8th neighbour": recheck(main_d + lin_d)},
                        "basis": "experiment 102 (design.json, D_proposed: R3 and its extended-ladder pilot); the 8,000-period factor from "
                                 "the rehearsal; low: the rungs 0.178 and 0.3 cost what they cost at 2,000 periods; high: they cost the factor too"}

    # ---- set C2 (decision U5: nine half-decade rungs, 32 neighbours; every candidate labelled afresh)
    c2 = S["C2"]
    r4 = RL.read_jsonl(ROOT / "results/090_replication/R4/neighbours.jsonl")
    by_rung = collections.defaultdict(list)
    for r in r4:
        by_rung[r["rho_index"]].append((r.get("cpu_integrate") or 0) + (r.get("cpu_indicators") or 0))
    mean_rung = [sum(by_rung[j]) / len(by_rung[j]) for j in sorted(by_rung)]
    n96 = c2["quota"]["in_scope"]
    runs_c2 = n96 * c2["n_neighbours"] * len(c2["rho_ladder"])
    main_c2 = n96 * c2["n_neighbours"] * sum(mean_rung) / 3600.0 + runs_c2 * m["dev_R4"]["main"]["linear"] / 3600.0
    res["sets"]["C2"] = {"orbits": n96, "neighbour_runs": runs_c2, "candidates_walked_expected": 235,
                         "mean_cpu_seconds_per_neighbour_by_rung_R4": mean_rung,
                         "cpu_hours": {"stage 1 (labels, preparation, predictions), about 235 walked candidates": stage1(235, "dev_R4", 16739 / 35895),
                                       "neighbour runs with linear excursions": main_c2,
                                       "re-check, every 8th neighbour": recheck(main_c2)},
                         "basis": "stored timings of R4 (results/090_replication/R4/neighbours.jsonl: 48 orbits, 16 neighbours per rung); "
                                  "16,739 of the 35,895 records of the family are linearly stable (LOGBOOK.md entries 3 and 5)"}

    # ---- set L (17 quarter-decade rungs; stored timings of experiment 113 on its 13 rungs from 1e-4)
    L = S["L"]
    prep113 = {r["id"]: r for r in RL.read_jsonl(ROOT / "results/113_lagrange_dev/dev_prep.jsonl")}
    stable113 = {i for i, r in prep113.items() if (r.get("label") or {}).get("verdict") == "stable"}
    rung_cost = {True: collections.defaultdict(list), False: collections.defaultdict(list)}
    for r in RL.read_jsonl(ROOT / "results/113_lagrange_dev/dev_neighbours.jsonl"):
        if r["orbit"] in prep113 and r["id"].split("|")[1] == "iso":
            rung_cost[r["orbit"] in stable113][round(float(r["rho"]), 12)].append(
                (r.get("cpu_integrate") or 0) + (r.get("cpu_indicators") or 0) + (r.get("cpu_linear") or 0))
    mean113 = {st: {rho: sum(v) / len(v) for rho, v in d_.items()} for st, d_ in rung_cost.items()}

    def cost_L(stable):
        tot = 0.0
        for rho in L["rho_ladder"]:
            key = round(float(rho), 12)
            if stable and key < 1e-4:
                # a rung below 1e-4 was run for two linearly stable orbits only: it is costed like the rung 1e-4
                tot += mean113[True][1e-4]
            else:
                tot += mean113[stable].get(key, mean113[stable][1e-4])
        return L["n_neighbours"] * tot
    n_in, n_un = L["quota"]["in_scope"], L["quota"]["linearly_unstable"]
    main_L = (n_in * cost_L(True) + n_un * cost_L(False)) / 3600.0
    res["sets"]["L"] = {"orbits": n_in + n_un, "neighbour_runs": (n_in + n_un) * L["n_neighbours"] * len(L["rho_ladder"]),
                        "candidates_walked_expected": 290, "cpu_seconds_per_in_scope_orbit": cost_L(True),
                        "cpu_seconds_per_linearly_unstable_orbit": cost_L(False),
                        "cpu_hours": {"stage 1 (labels, preparation, predictions), about 290 walked candidates": stage1(290, "dev_L", 0.22),
                                      "neighbour runs with linear excursions": main_L,
                                      "re-check, every 8th neighbour": recheck(main_L)},
                        "basis": "stored timings of experiment 113 (48 linearly stable and 8 linearly unstable development draws, 13 rungs "
                                 "from 1e-4 to 0.1); each of the four rungs below 1e-4 is costed like the rung 1e-4 for a linearly stable orbit"}

    # ---- set H (22 rungs; stored timings of experiment 116 on the same ladder)
    H = S["H"]
    prep116 = {r["id"]: r for r in RL.read_jsonl(ROOT / "results/116_hier_dev/dev_prep.jsonl")}
    cost, n = by_orbit_cost(ROOT / "results/116_hier_dev/dev_neighbours.jsonl", "d116", lambda r: r["orbit"].startswith("hier116-"))
    ins = [cost[o] for o in cost if prep116[o]["label"]["verdict"] == "stable" and n[o] == 22 * 32]
    uns = [cost[o] for o in cost if prep116[o]["label"]["verdict"] == "unstable" and n[o] == 22 * 32]
    per_in, per_un = sum(ins) / len(ins), sum(uns) / len(uns)
    n_in = H["quota"]["in_scope"]
    main_H = (n_in * per_in + 1 * per_un) / 3600.0
    res["sets"]["H"] = {"orbits": f"{n_in} in scope and about 1 linearly unstable", "neighbour_runs": (n_in + 1) * 22 * 32,
                        "candidates_walked_expected": 66, "cpu_seconds_per_in_scope_orbit": per_in,
                        "cpu_seconds_per_linearly_unstable_orbit": per_un, "development_orbits_behind_the_means": [len(ins), len(uns)],
                        "cpu_hours": {"stage 1 (labels, preparation, predictions, level shift), about 66 walked candidates": stage1(66, "dev_H"),
                                      "neighbour runs with linear excursions": main_H,
                                      "re-check, every 8th neighbour": recheck(main_H)},
                        "basis": "stored timings of experiment 116 (48 in-scope and 6 linearly unstable development draws on the same 22 rungs)"}

    # ---- set U (25 rungs; the numbers printed by experiment 114; second measurement from experiment 116 and the rehearsal)
    U = S["U"]
    sm = U["second_measurement"]
    plans = [len(o["rungs"]) for o in json.loads((ROOT / "results/116_hier_dev/dev_horizon.json").read_text())["orbits"]]
    rungs_mean = sum(plans) / len(plans)
    hz = RL.read_jsonl(ROOT / "results/116_hier_dev/dev_horizon_neighbours.jsonl")
    per_long = sum((r.get("cpu_integrate") or 0) + (r.get("cpu_indicators") or 0) + (r.get("cpu_linear") or 0) for r in hz) / len(hz)
    scale = U_README["cpu_seconds_per_neighbour_reaching_2000_periods"] / H_README["cpu_seconds_per_neighbour_reaching_2000_periods"]
    runs_long = sm["first_n"] * rungs_mean * U["n_neighbours"]
    long_U = runs_long * per_long * scale / 3600.0
    res["sets"]["U"] = {"orbits": 80, "neighbour_runs": 80 * 25 * 32, "candidates_walked_at_most": U["search_limits"]["linearly_unstable"],
                        "second_measurement_runs_expected": runs_long, "rungs_around_the_fall_mean_of_the_8_orbits_of_experiment_116": rungs_mean,
                        "cpu_seconds_per_8000_period_run_experiment_116": per_long, "scale_to_the_family_of_U": scale,
                        "cpu_hours": {"stage 1 (labels, preparation, predictions, level shift), at most 208 walked candidates": stage1(208, "dev_U"),
                                      "neighbour runs with linear excursions (low)": U_README["cpu_hours_64_plus_16_orbits_pilot_means"],
                                      "neighbour runs with linear excursions (high)": U_README["cpu_hours_if_every_run_reaches_2000_periods"],
                                      "second measurement at 8,000 periods, 12 orbits, rungs around the fall": long_U,
                                      "re-check, every 8th neighbour (low)": recheck(U_README["cpu_hours_64_plus_16_orbits_pilot_means"]),
                                      "re-check, every 8th neighbour (high)": recheck(U_README["cpu_hours_if_every_run_reaches_2000_periods"])},
                        "basis": U_README["source"] + " (the result files of the blind family were not opened); the second measurement: "
                                 "mean number of rungs around the fall and CPU seconds per 8,000-period run of experiment 116 (hier114), "
                                 "scaled by the ratio of the two families' costs per neighbour that reaches 2,000 periods (0.74 / 0.63)"}

    # ---- totals
    def total(which):
        t = 0.0
        for v in res["sets"].values():
            for k, h in v["cpu_hours"].items():
                if ("(low)" in k and which == "high") or ("(high)" in k and which == "low"):
                    continue
                t += h
        return t
    for name, v in res["sets"].items():
        lo_ = sum(h for k, h in v["cpu_hours"].items() if "(high)" not in k)
        hi_ = sum(h for k, h in v["cpu_hours"].items() if "(low)" not in k)
        v["cpu_hours_total"] = [lo_, hi_]
        v["wall_hours"] = {str(w): [lo_ / (w * EFFICIENCY), hi_ / (w * EFFICIENCY)] for w in WORKERS}
    res["total_cpu_hours"] = [total("low"), total("high")]
    res["total_wall_hours"] = {str(w): [total("low") / (w * EFFICIENCY), total("high") / (w * EFFICIENCY)] for w in WORKERS}
    res["note_on_12_workers"] = ("the machine has 10 performance cores and 4 efficiency cores (sysctl hw.perflevel0.physicalcpu, "
                                 "hw.perflevel1.physicalcpu). The efficiency 0.98 was measured with 8 and 10 workers; with 12 workers two "
                                 "run on efficiency cores, so the wall times for 12 workers are lower bounds. Not measured.")
    OUT.mkdir(parents=True, exist_ok=True)
    RL.write_json(OUT / "cost_table.json", res)

    def rng(pair, fmt="%.1f"):
        return fmt % pair[0] if abs(pair[0] - pair[1]) < 0.05 else (fmt % pair[0] + " to " + fmt % pair[1])
    md = ["# Cost of the round-3 test (development-phase planning numbers)", "",
          "DEVELOPMENT PHASE. Written by `experiments/110_round3_test/r3_cost.py` from stored timings of development runs "
          "(sources in `cost_table.json`, key `basis` of each set). Nothing here is a test result. CPU hours are hours of one core. "
          f"Wall time = CPU hours / (workers x {EFFICIENCY}), on a machine that is otherwise idle.", "",
          "| Set | Item | CPU hours |", "|---|---|---|"]
    for name, v in res["sets"].items():
        for k, h in v["cpu_hours"].items():
            md.append(f"| {name} | {k} | {h:.2f} |")
    md += ["", "| Set | Orbits measured | Neighbour runs at 2,000 periods | CPU hours | Wall hours, 8 workers | Wall hours, 12 workers |", "|---|---|---|---|---|---|"]
    for name, v in res["sets"].items():
        orb = v.get("orbits_measured_expected", v.get("orbits"))
        orb = ("about %.0f of %d listed" % (orb, v["orbits_listed"])) if name == "A" else str(orb)
        md.append(f"| {name} | {orb} | {v['neighbour_runs']:,.0f} | {rng(v['cpu_hours_total'])} | {rng(v['wall_hours']['8'])} | {rng(v['wall_hours']['12'])} |")
    md.append(f"| all six | | | {rng(res['total_cpu_hours'])} | {rng(res['total_wall_hours']['8'])} | {rng(res['total_wall_hours']['12'])} |")
    md += ["", "Ranges: set D, the rungs 0.178 and 0.3 of the 8,000-period measurement cost between what they cost at 2,000 periods and "
               f"{factor_long:.2f} times that; set U, between the pilot means of experiment 114 and the case that every neighbour reaches 2,000 periods.", "",
           "Twelve workers: " + res["note_on_12_workers"], "",
           f"Measured in the rehearsal: an 8,000-period run costs {factor_long:.2f} times a 2,000-period run of the same neighbours (36 "
           f"neighbours of one orbit); a re-check run at tolerance 1e-15 costs {f_recheck:.2f} times the main run of the same neighbour "
           f"({sum(v['recheck']['n'] for v in m.values())} neighbours). Stage 1 per linearly stable orbit (preparation with the twist, then "
           "predictions with E_perp, both clouds and, for H and U, the level shift), CPU seconds: "
           + ", ".join(f"{k} {v['cpu_prep_per_orbit']:.1f} + {v['cpu_predict_per_orbit']:.1f}" for k, v in m.items()) + ".", ""]
    (OUT / "cost_table.md").write_text("\n".join(md))
    print("DEVELOPMENT PHASE: planning numbers from stored timings of development runs")
    print("\n".join(md))


if __name__ == "__main__":
    main()
