"""Measured costs and double-precision yields of the earlier runs, as functions of T*.

DEVELOPMENT-PHASE design work. Reads stored outputs of open-tier runs and of opening 1, and
makes ONE new measurement on development-tier catalogues: one period of plain integration
(rfi.neighbourhood.prepare_orbit; no variational equation, no stability quantity) for seeded
samples of 60 records of hristov/sym4860_free and of liliao_planar/freefall316, to count
integrator steps per period of free-fall orbits. No record of a still-sealed subset is
integrated; for (B) and (C) only masses, period and starting state are read (through
rfi.catalog.load) to place them on the T* axis.

T* = T |E|^(3/2) / mbar^(5/2), mbar = (m1 + m2 + m3)/3 (see s02_profiles.py).

Parts
  a. integrator steps per period against T* (tolerance 1e-18), by catalogue;
  b. labelling at rung 0 (three double-precision runs of the first-order variational equations):
     CPU seconds per step and steps per unit T*;
  c. twist calculation: CPU seconds per step of its own integration;
  d. neighbour runs: CPU seconds per step and per stored sample, steps of a neighbour over
     steps of the reference orbit, fraction of the horizon integrated;
  e. yields in double precision by band of T*: verdict decided at rung 0; twist status ok;
  f. predicted costs for (B) and (C).

Run from the investigation root (about 2 minutes, 6 workers for the new measurement):
    nice -n 5 .env/bin/python experiments/102_round3_sets/s03_cost_models.py
Writes results/102_round3_sets/steps_free_fall_dev.jsonl, cost_models.json, cost_models.md.
"""
from __future__ import annotations

import collections
import csv
import json
import math
import time

import numpy as np

import r3lib as L

from rfi import catalog, jobs, normal_form as nf  # noqa: E402
from rfi import neighbourhood as nb  # noqa: E402
from s02_profiles import tstar_of  # noqa: E402

C52 = 3.0 ** 2.5
BANDS = [0, 20, 40, 80, 160, 320, 640, 1e12]
SEED_STEPS = 20261227
N_STEPS_SAMPLE = 60


def band(t):
    for a, b in zip(BANDS[:-1], BANDS[1:]):
        if a <= t < b:
            return f"[{a:g}, {b:g})" if b < 1e11 else f">= {a:g}"
    return "none"


BAND_NAMES = [band(0.5 * (a + min(b, 2 * a + 1))) for a, b in zip(BANDS[:-1], BANDS[1:])]


def steps_work(item):
    try:
        o = nb.prepare_orbit(item["rec"], n_grid=4096)
        return {"id": item["id"], "subset": item["subset"], "tstar": item["tstar"], "masses": item["rec"]["masses"],
                "steps_per_period": o["steps_per_period"], "samples_per_period": o["samples_per_period"],
                "closure": o["closure"], "d_min_over_r_max": o["d_min"] / o["r_max"], "status": "ok"}
    except Exception as exc:  # noqa: BLE001
        return {"id": item["id"], "subset": item["subset"], "tstar": item["tstar"], "status": "error", "error": repr(exc)[:200]}


def qd(x):
    return L.quantiles(x, (0.05, 0.25, 0.5, 0.75, 0.95))


def main():
    L.require_sealed()
    t0 = time.time()
    res = {"status": "development-phase design work", "tstar_definition": "T |E|^(3/2) / mbar^(5/2)"}

    # ---------------- a. steps per period against T*
    pts = collections.defaultdict(list)          # subset -> (tstar, steps_per_period)
    cm = json.loads((L.ROOT / "results/050_o3_dev/cost_model.json").read_text())
    for name, v in cm["catalogue_samples"].items():
        for r in v["rows"]:
            if "error" not in r:
                pts[name + " (050 sample)"].append((r["scale_free_period"] * C52, r["steps_per_period"]))
    for r in L.read_jsonl(L.RUN080 / "prep.jsonl"):
        if r.get("orb"):
            pts["liliao_large/nonhier135445 (417 of opening 1)"].append((r["orb"]["scale_free_period"] * C52, r["orb"]["steps_per_period"]))
    for s in ("R2b", "R3", "R4"):
        for r in L.read_jsonl(L.ROOT / f"results/090_replication/{s}/prep.jsonl"):
            if r.get("orb"):
                pts[f"{s} of experiment 090"].append((r["orb"]["scale_free_period"] * C52, r["orb"]["steps_per_period"]))
    items = []
    for src, sub in (("hristov", "sym4860_free"), ("liliao_planar", "freefall316")):
        if catalog.tier(src, sub) != "dev":
            raise SystemExit("steps sample: development tier only")
        recs = catalog.load(src, sub)
        rng = L.stable_rng(SEED_STEPS, f"{src}/{sub}:steps")
        pick = sorted(rng.choice(len(recs), min(N_STEPS_SAMPLE, len(recs)), replace=False))
        for i in pick:
            r = recs[i]
            items.append({"id": f"{sub}|{r['id']}", "subset": f"{src}/{sub}", "tstar": tstar_of(r)[0],
                          "rec": {k: r[k] for k in ("id", "dim", "masses", "q0", "v0", "period", "relative_rotation")}})
        if sub == "sym4860_free":       # second sample, inside the T* range of candidate (C): T* below 80
            low = [i for i, r in enumerate(recs) if tstar_of(r)[0] < 80.0]
            rng2 = L.stable_rng(SEED_STEPS, f"{src}/{sub}:steps:tstar<80")
            for i in sorted(rng2.choice(low, min(N_STEPS_SAMPLE, len(low)), replace=False)):
                r = recs[i]
                items.append({"id": f"{sub}_below80|{r['id']}", "subset": f"{src}/{sub}, T* below 80", "tstar": tstar_of(r)[0],
                              "rec": {k: r[k] for k in ("id", "dim", "masses", "q0", "v0", "period", "relative_rotation")}})
            n_low = len(low)
    info = jobs.run(steps_work, items, L.OUT / "steps_free_fall_dev.jsonl", workers=6, chunksize=2, log_every=40)
    new_rows = L.read_jsonl(L.OUT / "steps_free_fall_dev.jsonl")
    closure_new = collections.defaultdict(list)
    for r in new_rows:
        if r.get("status") == "ok":
            pts[r["subset"] + " (new sample of 60, this experiment)"].append((r["tstar"], r["steps_per_period"]))
            closure_new[r["subset"]].append(r["closure"])
    res["a_steps_per_period"] = {"new_measurement": {"job": info, "seed": SEED_STEPS, "n_per_subset": N_STEPS_SAMPLE,
                                                     "errors": int(sum(r.get("status") != "ok" for r in new_rows)),
                                                     "sym4860_free_records_with_tstar_below_80": n_low,
                                                     "closure_after_one_period_in_double_precision": {
                                                         k: {"n": len(v), "quantiles": qd(v),
                                                             "at_most_1e-9": int(sum(c <= 1e-9 for c in v)),
                                                             "at_most_1e-6": int(sum(c <= 1e-6 for c in v)),
                                                             "above_1e-3": int(sum(c > 1e-3 for c in v))}
                                                         for k, v in closure_new.items()}},
                                 "by_set": {}}
    for name, v in pts.items():
        a = np.array(v, dtype=float)
        res["a_steps_per_period"]["by_set"][name] = {
            "n": len(a), "tstar": qd(a[:, 0]), "steps_per_period": qd(a[:, 1]), "steps_per_unit_tstar": qd(a[:, 1] / a[:, 0])}

    # ---------------- b. labelling at rung 0
    lab = {}
    k_lab, spt = collections.defaultdict(list), collections.defaultdict(list)
    cpu_tot = 0.0
    n080 = 0
    with open(L.RUN080 / "labels.jsonl") as f:
        for line in f:
            r = json.loads(line)
            if r.get("nsteps") and r.get("cpu_seconds"):
                k_lab["liliao_large/nonhier135445 (all 135,445)"].append(r["cpu_seconds"] / r["nsteps"])
                cpu_tot += r["cpu_seconds"]; n080 += 1
    audit = list(csv.DictReader(open(L.ROOT / "results/010_label_audit/audit_records.csv")))
    r0 = {}
    for p in sorted((L.ROOT / "results/010_label_audit/runs").glob("*.rung0.jsonl")):
        for r in L.read_jsonl(p):
            r0[r["id"]] = r

    def fl(x):
        try:
            return float(x)
        except (TypeError, ValueError):
            return float("nan")
    yields = collections.defaultdict(lambda: collections.defaultdict(collections.Counter))
    for r in audit:
        ns, t = fl(r["nsteps_double"]), fl(r["tstar"])
        name = "hristov/" + r["subset"] + " (label audit 010)"
        if r["id"] in r0 and ns > 0 and r0[r["id"]].get("cpu_seconds"):
            k_lab[name].append(r0[r["id"]]["cpu_seconds"] / ns)
        if ns > 0 and t > 0:
            spt[name].append(ns / t)
        yields[name][band(t)][r["verdict_rung0"]] += 1
    eq = {r["id"]: r for r in catalog.load("liliao_planar", "equal695")}
    for r in L.read_jsonl(L.ROOT / "results/071_regular_pilot_verify/portability/equal695/labels.jsonl"):
        t = tstar_of(eq[r["id"]])[0]
        name = "liliao_planar/equal695 (portability run of 071)"
        if r.get("nsteps") and r.get("cpu_seconds"):
            k_lab[name].append(r["cpu_seconds"] / r["nsteps"]); spt[name].append(r["nsteps"] / t)
        yields[name][band(t)][r["verdict"]] += 1
    res["b_label_rung0"] = {
        "cpu_seconds_per_label_step": {k: qd(v) for k, v in k_lab.items()},
        "label_steps_per_unit_tstar": {k: qd(v) for k, v in spt.items()},
        "opening_1_total": {"orbits": n080, "cpu_seconds": cpu_tot, "cpu_seconds_per_orbit": cpu_tot / n080}}

    # ---------------- c. twist
    k_tw = collections.defaultdict(list)
    tw_cpu = collections.defaultdict(list)
    for name, path in (("liliao_large/nonhier135445 (orbits of opening 1 with a twist calculation)", L.RUN080 / "prep.jsonl"),
                       ("R3 liliao_large/roadmap_case1", L.ROOT / "results/090_replication/R3/prep.jsonl"),
                       ("R4 liliao_large/roadmap_case2", L.ROOT / "results/090_replication/R4/prep.jsonl"),
                       ("liliao_planar/equal695 (portability run of 071; 18 orbits, none usable)",
                        L.ROOT / "results/071_regular_pilot_verify/portability/equal695/prep.jsonl")):
        for r in L.read_jsonl(path):
            tw = r.get("twist") or {}
            if r.get("cpu_twist") and tw.get("nsteps"):
                k_tw[name].append(r["cpu_twist"] / tw["nsteps"]); tw_cpu[name].append(r["cpu_twist"])
    st = {r["id"]: r for r in catalog.load("hristov", "stab971")}
    y61 = collections.defaultdict(collections.Counter)
    tw_steps_per_t = []
    for r in L.read_jsonl(L.ROOT / "results/061_twist_stab971/stab971.jsonl"):
        t = float(st[r["id"]]["given"]["T_star"])
        tw = r.get("twist")
        y61[band(t)]["records"] += 1
        y61[band(t)]["verdict_" + r["label"]["verdict"]] += 1
        if tw:
            status = nf.apply_thresholds(tw).get("status")
            y61[band(t)]["twist_" + str(status)] += 1
            if r.get("seconds_twist") and tw.get("nsteps"):
                k_tw["hristov/stab971 (061; wall seconds of one worker)"].append(r["seconds_twist"] / tw["nsteps"])
                tw_cpu["hristov/stab971 (061; wall seconds of one worker)"].append(r["seconds_twist"])
                tw_steps_per_t.append(tw["nsteps"] / t)
    res["c_twist"] = {"seconds_per_twist_step": {k: qd(v) for k, v in k_tw.items()},
                      "seconds_per_orbit": {k: qd(v) for k, v in tw_cpu.items()},
                      "twist_steps_per_unit_tstar_stab971": qd(tw_steps_per_t)}

    # ---------------- d. neighbours
    nbr = {}
    for name, path, n_per in (("liliao_large/nonhier135445 (opening 1)", L.RUN080 / "neighbours.jsonl", 2000),
                              ("R2b hristov/stab971", L.ROOT / "results/090_replication/R2b/neighbours.jsonl", None),
                              ("R3 liliao_large/roadmap_case1", L.ROOT / "results/090_replication/R3/neighbours.jsonl", 2000),
                              ("R4 liliao_large/roadmap_case2", L.ROOT / "results/090_replication/R4/neighbours.jsonl", 2000)):
        prep = {r["id"]: r for r in L.read_jsonl(path.parent / "prep.jsonl")}
        steps = ci = cd = samp = 0.0
        ratio, n, frac = [], 0, []
        with open(path) as f:
            for line in f:
                r = json.loads(line)
                if "steps" not in r:
                    continue
                n += 1
                steps += r["steps"]; ci += r["cpu_integrate"]; cd += r["cpu_indicators"]
                alive_h = [int(h) for h, v in r["horizons"].items() if v.get("alive")]
                samp += r["samples_per_period"] * sum(alive_h)
                hmax = max(int(h) for h in r["horizons"])
                frac.append(min(r["t_end"], hmax) / hmax)
                p = prep.get(r["orbit"])
                if r["status"] == "completed" and p and p.get("orb"):
                    ratio.append(r["steps"] / (hmax * p["orb"]["steps_per_period"]))
        nbr[name] = {"runs": n, "cpu_hours": (ci + cd) / 3600, "k_step_microseconds": 1e6 * ci / steps,
                     "k_sample_microseconds": 1e6 * cd / max(samp, 1), "mean_fraction_of_horizon_integrated": float(np.mean(frac)),
                     "neighbour_steps_over_reference_steps_completed_runs": qd(ratio)}
    b = json.loads((L.ROOT / "results/090_replication/R2b/budget.json").read_text())
    nbr["R2b hristov/stab971"]["estimate_all_alive_cpu_hours"] = b["estimate_cpu_hours_all_orbits"]
    nbr["R2b hristov/stab971"]["spent_cpu_hours"] = b["cpu_hours_spent"]
    for s in ("R3", "R4", "R2"):
        ce = json.loads((L.ROOT / f"results/090_replication/{s}/cost_estimate.json").read_text())
        nbr.setdefault(f"{s} estimate", {})["estimate_all_alive_cpu_hours"] = ce["cpu_hours_total"]
    res["d_neighbours"] = nbr

    # ---------------- e. yields
    tw60 = json.loads((L.ROOT / "results/060_twist_dev/summary.json").read_text())
    res["e_yields"] = {
        "rung0_verdicts_by_set_and_tstar_band": {k: {bn: dict(v[bn]) for bn in BAND_NAMES if bn in v} for k, v in yields.items()},
        "stab971_experiment_061_by_tstar_band": {bn: dict(y61[bn]) for bn in BAND_NAMES if bn in y61},
        "twist_dev_060": {k: {"n_tried": v.get("n_tried"), "label_verdicts": v.get("label_verdicts"), "twist_status": v.get("twist_status")}
                          for k, v in tw60.items() if isinstance(v, dict) and "n_tried" in v},
        "equal695_portability_071": {"labels": "2 linearly stable, 134 linearly unstable, 559 undecided of 695 at rung 0",
                                     "prep_of_18_sampled": dict(collections.Counter(
                                         (r.get("twist") or {}).get("status") for r in L.read_jsonl(
                                             L.ROOT / "results/071_regular_pilot_verify/portability/equal695/prep.jsonl"))),
                                     "source": "results/071_regular_pilot_verify/log_05_equal695.txt, portability/equal695/prep.jsonl"}}

    # ---------------- f. predictions for (B) and (C)
    K_STEP, K_SAMPLE, RATIO = 6.0e-6, 4.9e-6, 1.15       # planning constants of experiment 090 (050 README section 10)
    # ratios of the label's and the twist's own step counts to the plain steps per period (opening 1)
    lab080 = {}
    with open(L.RUN080 / "labels.jsonl") as f:
        want = {r["id"] for r in L.read_jsonl(L.RUN080 / "prep.jsonl")}
        for line in f:
            r = json.loads(line)
            if r["id"] in want:
                lab080[r["id"]] = r["nsteps"]
    r_lab, r_tw = [], []
    for r in L.read_jsonl(L.RUN080 / "prep.jsonl"):
        if r.get("orb"):
            r_lab.append(lab080[r["id"]] / r["orb"]["steps_per_period"])
            if (r.get("twist") or {}).get("nsteps"):
                r_tw.append(r["twist"]["nsteps"] / r["orb"]["steps_per_period"])
    r_lab, r_tw = float(np.median(r_lab)), float(np.median(r_tw))

    def per_neighbour(spp, n_per, mid, s):
        return n_per * spp * RATIO * K_STEP + s * (n_per + mid) * K_SAMPLE

    def s_of(spp):
        return int(min(512, max(32, 2 ** math.ceil(math.log2(max(spp, 1) / 4.0)))))

    HORIZONS = (("N = 2000 periods", lambda x: 2000),
                ("N = max(300, round(9238 / T*)) periods (rule of R2b)", lambda x: max(300, int(round(9238 / x)))),
                ("N = max(100, round(9238 / T*)) periods (rule of R2)", lambda x: max(100, int(round(9238 / x)))))

    def predict(src, sub, label_k, label_steps_per_t, scenarios):
        recs = catalog.load(src, sub)
        if not all(r.get("sealed") for r in recs):
            raise SystemExit("lock-box records arrived unsealed")
        t = np.array([tstar_of(r)[0] for r in recs])
        lab_cpu = label_k * label_steps_per_t * t
        outp = {"records": len(recs), "tstar": qd(t),
                "label_rung0_all_records": {"assumed_label_steps_per_unit_tstar": label_steps_per_t,
                                            "assumed_cpu_seconds_per_label_step": label_k,
                                            "cpu_seconds_per_record": qd(lab_cpu), "cpu_hours_all_records": float(lab_cpu.sum() / 3600)},
                "per_linearly_stable_orbit": {}}
        order = np.argsort(t)
        for sname, steps_per_t in scenarios.items():
            spp = steps_per_t * t
            tw1 = ktw * r_tw * spp
            sc = {"assumed_steps_per_unit_tstar": steps_per_t,
                  "twist_single_pass": {"cpu_seconds_per_orbit": qd(tw1),
                                        "cpu_hours_per_100_orbits_drawn_at_random": float(100 * tw1.mean() / 3600)},
                  "neighbours_all_alive": {}}
            for hname, hrule in HORIZONS:
                c = np.array([per_neighbour(s_, hrule(t_), hrule(t_) // 2, s_of(s_)) for t_, s_ in zip(t, spp)])
                sc["neighbours_all_alive"][hname] = {
                    "cpu_seconds_per_neighbour": qd(c), "cpu_hours_per_orbit_144_neighbours": qd(144 * c / 3600),
                    "cpu_hours_100_orbits_drawn_at_random_144_neighbours": float(100 * 144 * c.mean() / 3600),
                    "cpu_hours_100_orbits_of_smallest_tstar_144_neighbours": float(144 * c[order[:100]].sum() / 3600),
                    "tstar_of_the_100th_smallest": float(t[order[99]])}
            outp["per_linearly_stable_orbit"][sname] = sc
        return outp
    sa = res["a_steps_per_period"]["by_set"]
    kl = res["b_label_rung0"]["cpu_seconds_per_label_step"]
    lst = res["b_label_rung0"]["label_steps_per_unit_tstar"]
    ktw = res["c_twist"]["seconds_per_twist_step"]["liliao_large/nonhier135445 (orbits of opening 1 with a twist calculation)"]["q50"]
    s_r2b = sa["R2b of experiment 090"]["steps_per_unit_tstar"]["q50"]
    s_eq = sa["liliao_planar/equal695 (050 sample)"]["steps_per_unit_tstar"]["q50"]
    scen = {"low: steps per unit T* of the linearly stable Sofia orbits of R2b": s_r2b,
            "high: steps per unit T* of the liliao_planar/equal695 sample of experiment 050": s_eq}
    res["f_predictions"] = {
        "constants": {"k_step_seconds": K_STEP, "k_sample_seconds": K_SAMPLE, "neighbour_steps_over_reference_steps": RATIO,
                      "samples_per_period_rule": "min(512, max(32, 2^ceil(log2(steps_per_period / 4))))",
                      "neighbours_per_orbit": 144, "cpu_seconds_per_twist_step": ktw,
                      "label_steps_over_plain_steps_opening_1_median": r_lab, "twist_steps_over_plain_steps_opening_1_median": r_tw},
        "B liliao_planar/unequal1349": predict("liliao_planar", "unequal1349",
                                               kl["liliao_planar/equal695 (portability run of 071)"]["q50"],
                                               lst["liliao_planar/equal695 (portability run of 071)"]["q50"], scen),
        "C hristov/free24582": predict("hristov", "free24582", kl["hristov/euler12431 (label audit 010)"]["q50"],
                                       lst["hristov/euler12431 (label audit 010)"]["q50"], scen),
        "analogues": {"B label": "liliao_planar/equal695, all 695 records at rung 0 (results/071_regular_pilot_verify/portability/equal695/labels.jsonl): "
                                 "same source, same 10-digit starting states, masses 1,1,1",
                      "C label": "hristov/euler12431, the 408 records of the label audit (results/010_label_audit): same group, equal masses, T* 9 to 74",
                      "twist and neighbours": "two scenarios for the steps per unit T* of a linearly stable orbit; twist steps = plain steps times the "
                                              "median ratio seen in opening 1; neighbour cost by the planning formula of experiment 090"}}
    res["seconds"] = time.time() - t0
    L.write_json(L.OUT / "cost_models.json", res)

    md = ["Development-phase design work (experiment 102), written by experiments/102_round3_sets/s03_cost_models.py.", "",
          "### a. Integrator steps per period against T* (tolerance 1e-18)", "",
          "| set | n | T* q05 / q50 / q95 | steps per period q05 / q50 / q95 | steps per unit T* q05 / q50 / q95 |", "|---|---|---|---|---|"]
    for k, v in sa.items():
        md.append(f"| {k} | {v['n']} | " + " | ".join(" / ".join(L.g3(v[a][q]) for q in ("q05", "q50", "q95"))
                                                         for a in ("tstar", "steps_per_period", "steps_per_unit_tstar")) + " |")
    md += ["", "### a2. Closure after one period in double precision, new samples of development-tier free-fall orbits", "",
           "| sample | n | closure q05 / q50 / q95 | at most 1e-9 | at most 1e-6 | above 1e-3 |", "|---|---|---|---|---|---|"]
    for k, v in res["a_steps_per_period"]["new_measurement"]["closure_after_one_period_in_double_precision"].items():
        md.append(f"| {k} | {v['n']} | " + " / ".join(L.g3(v["quantiles"][q]) for q in ("q05", "q50", "q95"))
                  + f" | {v['at_most_1e-9']} | {v['at_most_1e-6']} | {v['above_1e-3']} |")
    md += ["", "### b. Label at rung 0", "", "| set | CPU microseconds per label step q05 / q50 / q95 | label steps per unit T* q05 / q50 / q95 |", "|---|---|---|"]
    for k, v in kl.items():
        s2 = res["b_label_rung0"]["label_steps_per_unit_tstar"].get(k)
        md.append(f"| {k} | " + " / ".join(L.g3(1e6 * v[q]) for q in ("q05", "q50", "q95")) + " | "
                  + (" / ".join(L.g3(s2[q]) for q in ("q05", "q50", "q95")) if s2 else "-") + " |")
    md += ["", "### c. Twist", "", "| set | n | seconds per twist step q05 / q50 / q95 | seconds per orbit q05 / q50 / q95 |", "|---|---|---|---|"]
    for k, v in res["c_twist"]["seconds_per_twist_step"].items():
        w = res["c_twist"]["seconds_per_orbit"][k]
        md.append(f"| {k} | {v['n']} | " + " / ".join(L.g3(v[q]) for q in ("q05", "q50", "q95")) + " | "
                  + " / ".join(L.g3(w[q]) for q in ("q05", "q50", "q95")) + " |")
    md += ["", "### d. Neighbour runs", "", "| set | runs | CPU hours | microseconds per step | microseconds per stored sample | mean fraction of the horizon integrated | neighbour steps over reference steps (median, completed runs) |", "|---|---|---|---|---|---|---|"]
    for k, v in nbr.items():
        if "runs" in v:
            md.append(f"| {k} | {v['runs']:,} | {v['cpu_hours']:.2f} | {v['k_step_microseconds']:.2f} | {v['k_sample_microseconds']:.2f} | "
                      f"{v['mean_fraction_of_horizon_integrated']:.3f} | {L.g3(v['neighbour_steps_over_reference_steps_completed_runs']['q50'])} |")
    md += ["", "### e. Verdicts at rung 0 (double precision) by set and band of T*", "", "| set | T* band | records | linearly stable | linearly unstable | undecided | share decided |", "|---|---|---|---|---|---|---|"]
    for k, v in res["e_yields"]["rung0_verdicts_by_set_and_tstar_band"].items():
        for bn, c in v.items():
            n = sum(c.values())
            md.append(f"| {k} | {bn} | {n} | {c.get('stable', 0)} | {c.get('unstable', 0)} | {c.get('undecided', 0)} | {(n - c.get('undecided', 0)) / n:.2f} |")
    md += ["", "### e2. hristov/stab971 in experiment 061 (all 971 are published as linearly stable)", "",
           "| T* band | records | verdict linearly stable at rung 0 | twist status ok | twist ill-conditioned | share of records with a twist |", "|---|---|---|---|---|---|"]
    for bn, c in res["e_yields"]["stab971_experiment_061_by_tstar_band"].items():
        md.append(f"| {bn} | {c['records']} | {c.get('verdict_stable', 0)} | {c.get('twist_ok', 0)} | {c.get('twist_ill_conditioned', 0)} | {c.get('twist_ok', 0) / c['records']:.2f} |")
    (L.OUT / "cost_models.md").write_text("\n".join(md) + "\n")
    print("\n".join(md))
    md2 = ["", "### f. Predicted costs for (B) and (C)", "",
           "| set | quantity | scenario | value |", "|---|---|---|---|"]
    for name in ("B liliao_planar/unequal1349", "C hristov/free24582"):
        pr = res["f_predictions"][name]
        lb = pr["label_rung0_all_records"]
        md2.append(f"| {name} | label at rung 0, all {pr['records']:,} records | {lb['assumed_label_steps_per_unit_tstar']:.1f} label steps per unit T* | "
                   f"{lb['cpu_hours_all_records']:.2f} CPU hours ({L.g3(lb['cpu_seconds_per_record']['q50'])} s per record at the median) |")
        for sn, sc in pr["per_linearly_stable_orbit"].items():
            md2.append(f"| {name} | twist, single pass, per 100 orbits drawn at random | {sn} ({sc['assumed_steps_per_unit_tstar']:.1f}) | "
                       f"{sc['twist_single_pass']['cpu_hours_per_100_orbits_drawn_at_random']:.2f} CPU hours ({L.g3(sc['twist_single_pass']['cpu_seconds_per_orbit']['q50'])} s per orbit at the median) |")
            for hn, h in sc["neighbours_all_alive"].items():
                md2.append(f"| {name} | neighbours, 144 per orbit, all alive, {hn} | {sn} | per orbit {L.g3(h['cpu_hours_per_orbit_144_neighbours']['q05'])} / "
                           f"{L.g3(h['cpu_hours_per_orbit_144_neighbours']['q50'])} / {L.g3(h['cpu_hours_per_orbit_144_neighbours']['q95'])} CPU hours (q05 / q50 / q95); "
                           f"100 orbits at random {h['cpu_hours_100_orbits_drawn_at_random_144_neighbours']:.1f} CPU hours; the 100 of smallest T* "
                           f"(up to T* = {h['tstar_of_the_100th_smallest']:.1f}) {h['cpu_hours_100_orbits_of_smallest_tstar_144_neighbours']:.1f} CPU hours |")
    with open(L.OUT / "cost_models.md", "a") as f:
        f.write("\n".join(md2) + "\n")
    print("\n".join(md2))
    print(json.dumps(res["f_predictions"]["constants"], indent=1))
    print("seconds", round(time.time() - t0, 1))


if __name__ == "__main__":
    main()
