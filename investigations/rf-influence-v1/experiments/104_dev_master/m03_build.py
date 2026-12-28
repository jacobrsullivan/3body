"""DEVELOPMENT, exploratory. Step 3: the development master tables (deterministic; nothing is
integrated here).

Reads (read-only): the stage files of the seven measured sets (sample.json / set.json,
prep.jsonl, neighbours.jsonl, config_used.json, conversion.jsonl), the extended-ladder pilot of
experiment 102, the 8,000-period runs and the re-measurement of experiment 071, the stored linear
excursions of experiment 100, the stored per-orbit quantities of experiments 084 and 101 (for
checks only), the stored twist file of experiment 061 (fields that the prep files of R2 and R2b
do not carry), and the part files of steps 1 and 2 of this experiment.

Writes, in results/104_dev_master/:
  dev_orbits.parquet, dev_orbits.csv   one row per (set, linearly stable orbit)
  dev_neighbours.parquet               one row per stored neighbour run of those orbits
  dev_share_curves.parquet             one row per (set, orbit, rung): n and the shares
  dev_resonances.parquet               one row per (set, orbit, resonance k of order <= 4)
  dev_nf_terms.parquet                 one row per (set, orbit, monomial of the normal form)
  jets/<set>.npz                       jets and normal-form tensors, stacked over the set's orbits
  checks.json                          the checks listed in the README

Run:  .env/bin/python experiments/104_dev_master/m03_build.py
"""
import collections
import csv
import itertools
import json
import math
import time

import numpy as np
import pandas as pd

import m_lib as M
import label_v2 as V2                      # experiment 100, imported read-only
from rfi import neighbourhood as nb        # frozen, imported read-only

THR_OFF = {"megno": 3.0, "energy": 1e-9, "drift": math.inf, "amplification": None}
THR_PRIMARY = {"megno": 3.0, "energy": 1e-9, "drift": math.inf, "amplification": 10.0}
LABELS = ("v2", "off", "primary")
NAME_100 = {"opened": "open"}


def relmax(a, b):
    a, b = np.asarray(a, dtype=float), np.asarray(b, dtype=float)
    den = np.maximum(np.abs(b), 1e-300)
    return float(np.max(np.abs(a - b) / den)) if a.size else 0.0


def main():
    t_start = time.time()
    checks = {"status": "development-phase, exploratory; nothing here is a result of a frozen test"}
    banned = M.test_orbit_ids()
    checks["test_orbit_ids_listed_in_experiment_102"] = len(banned)

    # ------------------------------------------------------------------ inputs per set
    cfg = {n: M.set_cfg(n) for n in M.SET_ORDER}
    prep = {n: M.prep_by_id(n) for n in M.SET_ORDER}
    olist = {n: M.orbit_list(n) for n in M.SET_ORDER}
    stable = {n: {o["id"]: o for o in olist[n]} for n in M.SET_ORDER}
    for n in M.SET_ORDER:
        assert not (set(stable[n]) & banned), n
    checks["development_orbits_that_are_test_candidates"] = 0
    tw061 = {}
    want061 = set(stable["R2"]) | set(stable["R2b"])
    with open(M.ROOT / "results/061_twist_stab971/stab971.jsonl") as fh:
        for line in fh:
            r = json.loads(line)
            if r["id"] in want061:
                tw061[r["id"]] = r["twist"]
    # per-orbit part files of steps 1 and 2
    jet, lin_js, lin_np = {}, {}, {}
    for n in M.SET_ORDER:
        for oid in stable[n]:
            if oid not in jet:
                jet[oid] = dict(np.load(M.PARTS / "twist" / (M.safe_name(oid) + ".npz")))
                assert str(jet[oid]["status"]) == "ok", oid
            stem = M.PARTS / "linear" / f"{n}__{M.safe_name(oid)}"
            lin_js[(n, oid)] = json.loads((stem.parent / (stem.name + ".json")).read_text())
            d = dict(np.load(stem.parent / (stem.name + ".npz")))
            d["key"] = {(int(a), int(b), int(c)): i for i, (a, b, c) in
                        enumerate(zip(d["base_seed"], d["rho_index"], d["k"]))}
            d["linmap"] = {(int(a), int(s)): float(v) for a, s, v in zip(d["lin_draw"], d["lin_span"], d["lin_L"])}
            lin_np[(n, oid)] = d

    # ------------------------------------------------------------------ stored linear excursions (experiment 100)
    o100 = json.loads((M.ROOT / "results/100_label_repair/orbits.json").read_text())
    n100 = dict(np.load(M.ROOT / "results/100_label_repair/neighbours_all.npz"))
    obs = np.load(M.ROOT / "results/100_label_repair/linear_obs_all.npz")
    pg100, L100, mu100 = obs["pgrid"], obs["L"], obs["mu"]
    idx100 = {(o["set"], o["id"]): o["index"] for o in o100}

    # ------------------------------------------------------------------ neighbour rows
    rows = []
    lin_check = []            # (here, experiment 100) for the two check neighbours per orbit
    counts = collections.Counter()
    mism = collections.Counter()

    def add_row(name, o, r, source, tag, seed, n_final, n_half, lin100, in_curve, calc=True):
        oid = o["id"]
        d = lin_np[(name, oid)]
        js = lin_js[(name, oid)]
        tw = prep[name][oid]["twist"]
        unit, sig = float(tw["action_unit"]), tw["sigma"]
        a = d["key"].get((seed, int(r["rho_index"]), int(r["k"]))) if calc else None
        row = {"set": name, "orbit_id": oid, "run_source": source, "stream_tag": tag,
               "base_seed": seed, "in_share_curve": bool(in_curve),
               "reference_state": "prep" if calc else "catalogue (not recomputed here)",
               "neighbour_id": r["id"], "rho": float(r["rho"]), "rho_index_own": int(r["rho_index"]),
               "rung": M.rung_index(float(r["rho"])), "k": int(r["k"]), "phase": float(r["phase"]),
               "norm": r.get("norm"), "level_shift": r.get("level_shift"), "status": r.get("status"),
               "t_end": r.get("t_end"), "n_final": n_final, "n_half": n_half,
               "excursion_first_period": r.get("excursion_first_period"),
               "r_min_over_dmin": r.get("r_min_over_dmin"), "r_max_over_rmax": r.get("r_max_over_rmax")}
        if a is not None:
            if not bool(d["phase_ok"][a]) or float(d["phase"][a]) != float(r["phase"]):
                mism["phase_not_reproduced"] += 1
            if r.get("level_shift") is not None and float(d["level_shift"][a]) != float(r["level_shift"]):
                mism["level_shift_differs_from_stored"] += 1
            if r.get("norm") is not None and float(d["norm"][a]) != float(r["norm"]):
                mism["norm_differs_from_stored"] += 1
            for j in (0, 1):
                row[f"I{j + 1}_hat"] = 2.0 * math.pi * sig[j] * float(d["z_lin"][a, j]) / unit
                row[f"I{j + 1}_hat_full"] = 2.0 * math.pi * sig[j] * float(d["z_full"][a, j]) / unit
        else:
            for j in (1, 2):
                row[f"I{j}_hat"] = row[f"I{j}_hat_full"] = math.nan
        rec = dict(r)
        rec["linear"] = {}
        for which, nper in (("final", n_final), ("half", n_half)):
            h = (r.get("horizons") or {}).get(str(nper)) or {}
            alive = bool(h.get("alive"))
            row[f"alive_{which}"] = alive
            for key in ("megno", "excursion", "energy_err", "drift"):
                row[f"{key}_{which}"] = float(h[key]) if alive and h.get(key) is not None else math.nan
            Lh, src = math.nan, None
            if lin100 is not None and nper in lin100 and np.isfinite(lin100[nper]):
                Lh, src = float(lin100[nper]), "experiment 100"
                if a is not None and (a, nper) in d["linmap"]:
                    lin_check.append((d["linmap"][(a, nper)], Lh))
            elif a is not None and (a, nper) in d["linmap"]:
                Lh, src = d["linmap"][(a, nper)], "experiment 104"
            row[f"lin_excursion_{which}"] = Lh
            if which == "final":
                row["lin_excursion_source"] = src
            if src is not None:
                rec["linear"][str(nper)] = {"span": V2.span_periods(js["mu"], nper), "excursion": Lh}
                assert rec["linear"][str(nper)]["span"] == nper
            base = V2.base_label(r, nper)
            row[f"base_label_{which}"] = base
            if base == "regular" and src is None:
                lab = None                                   # no linear excursion: label v2 not available
                mism["regular_without_linear_excursion"] += 1
            else:
                lab = V2.label(rec, nper, {"mu": js["mu"]})
            row[f"label_v2_{which}"] = lab
            row[f"regnear_v2_{which}"] = (lab == "regular_near") if lab is not None else None
            row[f"regular_off_{which}"] = nb.classify(r, nper, THR_OFF) == "regular"
            row[f"regular_primary_{which}"] = nb.classify(r, nper, THR_PRIMARY) == "regular"
            assert row[f"regular_off_{which}"] == (base == "regular")
        rows.append(row)
        counts[(name, source)] += 1

    i100 = -1
    for name in M.ORDER_100:
        seed_run = int(cfg[name]["o3"]["run"]["base_seed"])
        seed_extra = int((cfg[name]["o3"].get("extra") or {}).get("base_seed") or 0)
        with open(M.SETS[name]["folder"] / "neighbours.jsonl") as fh:
            for line in fh:
                r = json.loads(line)
                i100 += 1
                o = stable[name].get(r["orbit"])
                if o is None:
                    continue
                io = idx100[(NAME_100.get(name, name), o["id"])]
                assert n100["orbit"][i100] == io and n100["rho_index"][i100] == r["rho_index"] \
                    and n100["k"][i100] == r["k"] and n100["phase"][i100] == r["phase"], (name, r["id"])
                lin = {}
                for nper in (o["n_final"], o["n_half"]):
                    j = int(np.searchsorted(pg100, nper))
                    assert pg100[j] == nper
                    lin[nper] = L100[i100, j]
                tag = r["id"].split("|")[1]
                add_row(name, o, r, "main", tag, {"iso": seed_run, "isox": seed_extra}[tag],
                        o["n_final"], o["n_half"], lin, True)
    assert i100 + 1 == len(n100["orbit"])
    seed0 = int(cfg["R3"]["o3"]["run"]["base_seed"])
    for r in M.read_jsonl(M.D_PILOT):
        o = stable["R3"][r["orbit"]]
        add_row("R3", o, r, "R3_extended_ladder", r["id"].split("|")[1], seed0, 2000, 1000, None, True)
    for f, src in (("long_neighbours.jsonl", "071_long"), ("long_y1_neighbours.jsonl", "071_long_y1")):
        for r in M.read_jsonl(M.V071 / f):
            name = "pilot1" if ":roadmap_case1:" in r["orbit"] else "pilot2"
            o = stable[name].get(r["orbit"])
            if o is None:
                counts[("not linearly stable, left out", src)] += 1
                continue
            add_row(name, o, r, src, r["id"].split("|")[1], int(cfg[name]["o3"]["run"]["base_seed"]),
                    8000, 4000, None, False)
    for r in M.read_jsonl(M.V071 / "recompute_neighbours.jsonl"):
        name = "pilot1" if ":roadmap_case1:" in r["orbit"] else "pilot2"
        o = stable[name].get(r["orbit"])
        if o is None:
            counts[("not linearly stable, left out", "071_recompute")] += 1
            continue
        tag = r["id"].split("|")[1]
        seed = {"R": 71000001, "C": 71000001, "P": int(cfg[name]["o3"]["run"]["base_seed"])}[tag]
        lin = None
        if tag == "P":        # the pilot's own draw: the linear excursion of the main row is copied below
            lin = {}
        add_row(name, o, r, "071_recompute", tag, seed, 2000, 1000, lin, False, calc=(tag != "C"))
    nbr = pd.DataFrame(rows)
    # the "P" rows of experiment 071 repeat draws of the pilot: copy the linear excursion of the main row
    main_lin = {(r.set, r.orbit_id, r.base_seed, r.rho_index_own, r.k): (r.lin_excursion_final, r.lin_excursion_half)
                for r in nbr[nbr.run_source == "main"].itertuples()}
    fix = nbr.index[(nbr.run_source == "071_recompute") & (nbr.stream_tag == "P")]
    for i in fix:
        r = nbr.loc[i]
        lf, lh = main_lin[(r.set, r.orbit_id, r.base_seed, r.rho_index_own, r.k)]
        for which, Lh in (("final", lf), ("half", lh)):
            if np.isfinite(Lh):
                nbr.at[i, f"lin_excursion_{which}"] = Lh
                if r[f"base_label_{which}"] == "regular":
                    near = bool(r[f"excursion_{which}"] <= V2.C_LINEAR * Lh)
                    nbr.at[i, f"label_v2_{which}"] = "regular_near" if near else "regular_not_near"
                    nbr.at[i, f"regnear_v2_{which}"] = near
        nbr.at[i, "lin_excursion_source"] = "experiment 100 (main row of the same draw)"
    checks["neighbour_rows_by_set_and_source"] = {f"{k[0]}|{k[1]}": v for k, v in sorted(counts.items())}
    checks["neighbour_reproduction"] = {
        "rows_with_recomputed_draw": int(nbr.I1_hat.notna().sum()), "rows_total": int(len(nbr)),
        "phase_not_reproduced": mism["phase_not_reproduced"],
        "level_shift_differs_from_stored": mism["level_shift_differs_from_stored"],
        "norm_differs_from_stored": mism["norm_differs_from_stored"],
        "regular_neighbours_without_linear_excursion_before_P_rows_were_filled": mism["regular_without_linear_excursion"],
        "rows_whose_label_v2_is_missing": {"final": int(nbr.label_v2_final.isna().sum()),
                                           "half": int(nbr.label_v2_half.isna().sum())}}
    a = np.array(lin_check)
    checks["linear_excursion_here_vs_experiment_100"] = {
        "values_compared": int(len(a)), "largest_relative_difference": relmax(a[:, 0], a[:, 1]) if len(a) else None}

    # ------------------------------------------------------------------ share curves and rho_50
    curve_rows, curves = [], {}
    cur = nbr[nbr.in_share_curve]
    for (name, oid), g in cur.groupby(["set", "orbit_id"], sort=False):
        own = [float(x) for x in cfg[name]["o3"]["rho_ladder"]]
        per = {}
        for rung, gg in g.groupby("rung"):
            e = {"n": int(len(gg)), "rho": M.RUNGS[rung]}
            for lab, col in (("v2", "regnear_v2"), ("off", "regular_off"), ("primary", "regular_primary")):
                for which in ("final", "half"):
                    e[f"share_{lab}_{which}"] = float(gg[f"{col}_{which}"].astype(float).mean())
            per[int(rung)] = e
            curve_rows.append({"set": name, "orbit_id": oid, "rung": int(rung), "on_own_ladder": M.RUNGS[rung] in own, **e})
        curves[(name, oid)] = per

    # ------------------------------------------------------------------ orbit rows
    q101 = {(r["set"], r["id"]): r for r in
            json.loads((M.ROOT / "results/101_predictor_dev/orbit_quantities.json").read_text())["orbits"]}
    q084 = {r["id"]: r for r in
            json.loads((M.ROOT / "results/084_opening1_diagnosis/linear_departure.json").read_text())["orbits"]}
    conv = {}
    for name in M.SET_ORDER:
        p = M.SETS[name]["folder"] / "conversion.jsonl"
        if name == "R3":
            p = M.ROOT / "results/102_round3_sets/D_conversion.jsonl"
        if p.exists():
            conv[name] = {r["id"]: r for r in M.read_jsonl(p) if r.get("status") == "ok"}
    samp_w = {}
    for name in ("opened", "pilot1", "pilot2"):
        s = json.loads((M.SETS[name]["folder"] / "sample.json").read_text())
        key = "stratum_sampling" if "stratum_sampling" in s["sample"][0] else "stratum"
        n_in = collections.Counter(x[key] for x in s["sample"])
        samp_w[name] = {x["id"]: (x[key], s["population"][x[key]] / n_in[x[key]]) for x in s["sample"]}
    id_sets = collections.defaultdict(list)
    for name in M.SET_ORDER:
        for oid in stable[name]:
            id_sets[oid].append(name)

    orows, res_rows, term_rows = [], [], []
    chk = collections.defaultdict(list)
    for name in M.SET_ORDER:
        own = [float(x) for x in cfg[name]["o3"]["rho_ladder"]]
        for o in olist[name]:
            oid, e = o["id"], o["entry"]
            p = prep[name][oid]
            orb, lab, tw, sc = p["orb"], p["label"], p["twist"], p["scores"]
            full = tw061.get(oid, tw) if name in ("R2", "R2b") else tw
            jt, js = jet[oid], lin_js[(name, oid)]
            omega, sigma, tau, unit = tw["omega"], [int(s) for s in tw["sigma"]], np.array(tw["tau"], float), float(tw["action_unit"])
            margin = e.get("margin", lab.get("margin"))
            row = {"set": name, "orbit_id": oid, "source": M.SETS[name]["source"], "subset": M.SETS[name]["subset"],
                   "index_in_set": o["index"], "orbit_id_index": e.get("orbit_id_index"),
                   "also_in_sets": ",".join(s for s in id_sets[oid] if s != name),
                   "m1": p["masses"][0], "m2": p["masses"][1], "m3": p["masses"][2],
                   "T": orb["period"], "relative_rotation": orb["relative_rotation"], "H": orb["energy"], "U": unit,
                   "Tstar_scale_free": orb["scale_free_period"], "Tstar_catalogue_convention": orb["scale_free_period"] * 3.0 ** 2.5,
                   "ell": orb["ell"], "u": orb["u"], "d_min_over_r_max": orb["d_min"] / orb["r_max"],
                   "steps_per_period": orb["steps_per_period"], "samples_per_period": orb["samples_per_period"],
                   "closure_used": p["refine"].get("closure_used"), "refine_accepted": bool(p["refine"].get("accepted")),
                   "n_final": o["n_final"], "n_half": o["n_half"],
                   "verdict": "linearly stable", "verdict_code": e.get("verdict") or e.get("verdict_family"),
                   "verdict_prep_state": lab["verdict"], "margin": margin, "margin_prep_state": lab.get("margin"),
                   "margin_err": e.get("margin_err", lab.get("margin_err")),
                   "stratum": ("st1" if margin <= 1e-4 else "st2" if margin <= 1e-3 else "st3" if margin <= 1e-2 else "st4"),
                   "stratum_sampling": samp_w.get(name, {}).get(oid, (None, None))[0],
                   "sampling_weight": samp_w.get(name, {}).get(oid, (None, None))[1],
                   "omega_1": omega[0], "omega_2": omega[1], "sigma_1": sigma[0], "sigma_2": sigma[1],
                   "tau_11": tau[0, 0], "tau_12": tau[0, 1], "tau_21": tau[1, 0], "tau_22": tau[1, 1],
                   "tau_hat_11": tau[0, 0] * unit, "tau_hat_12": tau[0, 1] * unit, "tau_hat_22": tau[1, 1] * unit,
                   "det_tau": full.get("det_tau"), "det_tau_hat": tw.get("det_tau_hat"),
                   "tau_eig_ratio_S5": tw.get("tau_cond_inv"),
                   "tau_err_abs": full.get("tau_err_abs"), "tau_err_rel": tw.get("tau_err_rel"),
                   "det_err_est": full.get("det_err_est"), "tau_tol_diff": full.get("tau_tol_diff"),
                   "tau_asym": full.get("tau_asym"), "re_d_max": full.get("re_d_max"),
                   "sympl_defect_rel_max": max(tw["sympl_defect_rel"]),
                   "cond_V": full.get("cond_V"), "twist_status": tw["status"],
                   "twist_first_pass_status": tw.get("first_pass_status"),
                   "twist_fields_from": "results/061_twist_stab971/stab971.jsonl" if name in ("R2", "R2b") else "prep.jsonl",
                   "h2_max": tw["h2_max"], "h3_max": tw["h3_max"], "delta4": tw["delta4"],
                   "margin_reduced_map": tw.get("margin"),
                   "S0": sc["S0_margin"], "S1": sc["S1_resdist"], "S2": sc["S2_twist_reach"], "S3": sc["S3_nf_radius"],
                   "S4": sc["S4_combined"], "S5": sc["S5_twist_cond"]}
            assert tw["status"] == "ok"
            for key in ("min_divisor_quadratic", "min_divisor_cubic"):
                md = full.get(key) or {}
                row[f"{key}_k1"], row[f"{key}_k2"] = (md.get("k") or [None, None])
                row[f"{key}_value"], row[f"{key}_max_h"] = md.get("min_divisor"), md.get("max_h")
            row["S3_recomputed"] = 2 * math.pi * min(1.0 / tw["h2_max"] ** 2, 1.0 / tw["h3_max"]) / unit
            row["S3_limited_by"] = "h2" if 1.0 / tw["h2_max"] ** 2 < 1.0 / tw["h3_max"] else "h3"
            chk["U_vs_T_absH"].append(abs(unit / (orb["period"] * abs(orb["energy"])) - 1.0))
            # resonances
            rr = M.admissible_actions(omega, sigma, tau, unit)
            for r in rr:
                t = M.ktag((r["k1"], r["k2"]))
                row[f"res_{t}_k0"], row[f"res_{t}_d"] = r["k0"], r["d"]
                for j in (1, 2):
                    row[f"res_{t}_I{j}hat"], row[f"res_{t}_adm{j}"] = r[f"I{j}_hat"], r[f"adm{j}"]
                res_rows.append({"set": name, "orbit_id": oid, **r})
            ranked = M.ranked_pairs(rr)
            s2 = min(q["abs_I_hat"] for q in ranked) if ranked else math.nan      # the plain minimum
            row["S2_recomputed"] = s2
            chk["S2"].append(abs(s2 / sc["S2_twist_reach"] - 1.0))
            row["n_admissible_pairs"] = len(ranked)
            row["S2_n_tied"] = sum(1 for q in ranked if abs(q["abs_I_hat"] / s2 - 1.0) < 1e-9)
            lines = []
            for q in ranked:
                if q["line"] not in [x["line"] for x in lines]:
                    lines.append(q)
            for lab_, lst in (("adm", ranked), ("line", lines)):
                for rk in (1, 2, 3):
                    q = lst[rk - 1] if len(lst) >= rk else None
                    pre = f"{lab_}{rk}"
                    row[f"{pre}_action_hat"] = q["abs_I_hat"] if q else math.nan
                    for key in ("k1", "k2", "k0", "mode", "order"):
                        row[f"{pre}_{key}"] = q[key] if q else None
                    row[f"{pre}_d"] = q["d"] if q else math.nan
            sd = tw.get("s2_detail") or {}
            row["S2_stored_k1"], row["S2_stored_k2"] = (sd.get("k") or [None, None])
            row["S2_stored_k0"] = sd.get("k0")
            row["S2_stored_order"] = sd.get("order")
            row["S2_stored_mode"] = (sd["mode"] + 1) if sd.get("mode") is not None else None
            if sd:
                chk["S2_pair_equals_stored"].append(
                    (ranked[0]["k1"], ranked[0]["k2"], ranked[0]["k0"], ranked[0]["mode"]) ==
                    (sd["k"][0], sd["k"][1], sd["k0"], sd["mode"] + 1))
            # kappa and L
            kp, ln = js["kappa"], js["lin"]
            row.update({"kappa_exact": kp["kappa_exact"], "kappa_1": kp["kappa_1"], "kappa_2": kp["kappa_2"]})
            for key in ("kappa_1", "kappa_2", "kappa_tot"):
                for qn, v in zip(("q10", "q50", "q90"), kp[f"{key}_q10_q50_q90"]):
                    row[f"{key}_{qn}"] = v
            row["kappa_exact_half_grid_rel_diff"] = abs((kp["kappa_1_half_grid"] + kp["kappa_2_half_grid"]) / kp["kappa_exact"] - 1.0)
            row["rho_S2"] = math.sqrt(sc["S2_twist_reach"] * unit / (2 * math.pi * kp["kappa_exact"]))
            row["kappa_tot_084_draw"] = (conv.get(name, {}).get(oid) or {}).get("kappa_tot")
            row["mu"] = js["mu"]
            row["L"] = ln["L_final"]
            row["L_half_horizon"] = ln["L_half"]
            row["L_share_above_10"] = ln["share_above_10_final"]
            for qn, v in zip(("q05", "q25", "q50", "q75", "q95"), ln["L_final_q5_25_50_75_95"]):
                row[f"L_{qn}"] = v
            row["sigma_from_monodromy_equals_stored"] = js["sigma_equals_stored"]
            s101 = "pilot1" if name == "pilot1" else name
            if (s101, oid) in q101:
                q = q101[(s101, oid)]
                chk["kappa_exact_vs_101"].append(abs(kp["kappa_exact"] / q["exact"]["kappa_tot"] - 1.0))
                chk["kappa_1_vs_101"].append(abs(kp["kappa_1"] / q["exact"]["kappa_1"] - 1.0))
                chk["kappa_q50_vs_101"].append(abs(kp["kappa_tot_q10_q50_q90"][1] / q["exact"]["kappa_q50"] - 1.0))
                chk["L_vs_101"].append(abs(ln["L_final"] / q["lin"]["amp_median"] - 1.0))
            if name == "opened" and oid in q084:
                chk["L_vs_084"].append(abs(ln["L_final"] / q084[oid]["fresh"]["amp_lin_2000_quantiles_5_25_50_75_95"][2] - 1.0))
                chk["L_share_above_10_vs_084"].append(abs(ln["share_above_10_final"] - q084[oid]["fresh"]["share_above_10"]))
            io = idx100[(NAME_100.get(name, name), oid)]
            chk["mu_vs_100"].append(abs(js["mu"] - mu100[io]))
            # twist recomputation against the stored record
            chk["tau_recomputed"].append(float(np.abs(jt["tau"] - tau).max() / np.abs(tau).max()))
            chk["omega_recomputed"].append(float(np.abs(jt["omega"] - np.array(omega)).max()))
            chk["sigma_recomputed"].append(bool(list(jt["sigma"]) == sigma))
            chk["d_from_R_vs_code"].append(float(np.abs(jt["d"] - jt["d_code"]).max()))
            chk["h2_recomputed"].append(abs(float(jt["h2_max"]) / tw["h2_max"] - 1.0))
            chk["h3_recomputed"].append(abs(float(jt["h3_max"]) / tw["h3_max"] - 1.0))
            row["jet_tau_rel_diff_from_stored"] = chk["tau_recomputed"][-1]
            # share curves and rho_50
            per = curves[(name, oid)]
            rungs = sorted(per)
            rungs_own = [g for g in rungs if M.RUNGS[g] in own]
            row["ladder_min"], row["ladder_max"], row["n_rungs"] = M.RUNGS[rungs[0]], M.RUNGS[rungs[-1]], len(rungs)
            row["ladder_max_own"] = M.RUNGS[rungs_own[-1]]
            for g in range(len(M.RUNGS)):
                row[f"n_r{g:02d}"] = per[g]["n"] if g in per else 0
            for lab_, which in (("v2", "final"), ("v2", "half"), ("off", "final"), ("primary", "final")):
                for g in range(len(M.RUNGS)):
                    row[f"share_{lab_}_{which}_r{g:02d}"] = per[g][f"share_{lab_}_{which}"] if g in per else math.nan
            for lab_ in LABELS:
                for which in ("final", "half"):
                    v, c = M.rho50_coded([M.RUNGS[g] for g in rungs], [per[g][f"share_{lab_}_{which}"] for g in rungs])
                    row[f"rho50_{lab_}_{which}"], row[f"rho50_code_{lab_}_{which}"] = v, c
                v, c = M.rho50_coded([M.RUNGS[g] for g in rungs_own], [per[g][f"share_{lab_}_final"] for g in rungs_own])
                row[f"rho50_{lab_}_final_own_ladder"], row[f"rho50_code_{lab_}_final_own_ladder"] = v, c
                gy = M.rung_index(1e-4)
                row[f"y_share_{lab_}"] = per[gy][f"share_{lab_}_final"]
                row[f"Y_{lab_}"] = int(per[gy][f"share_{lab_}_final"] >= 0.9)
            v, c = M.rho50_coded([M.RUNGS[g] for g in rungs_own], [per[g]["share_primary_half"] for g in rungs_own])
            row["rho50_primary_half_own_ladder"], row["rho50_code_primary_half_own_ladder"] = v, c
            row["ratio_rho50_v2_over_rho_S2"] = row["rho50_v2_final"] / row["rho_S2"] if row["rho50_code_v2_final"] == 0 else math.nan
            row["turns_slow_angle"] = omega[0] * o["n_final"]
            row["turns_fast_angle"] = omega[1] * o["n_final"]
            orows.append(row)
            # normal-form monomials
            lam, B, R, H2, C = jt["lam"], jt["B"], jt["R"], jt["H2"], jt["C"]
            hmax = {2: 0.0, 3: 0.0}
            for comp in range(4):
                for deg in (2, 3):
                    for idx in itertools.combinations_with_replacement(range(4), deg):
                        kv = [0, 0]
                        for i in idx:
                            kv[i // 2] += 1 if i % 2 == 0 else -1
                        kv[comp // 2] -= 1 if comp % 2 == 0 else -1
                        flip = kv[0] < 0 or (kv[0] == 0 and kv[1] < 0)
                        kc = (-kv[0], -kv[1]) if flip else (kv[0], kv[1])
                        mult = float(len(set(itertools.permutations(idx))))
                        div = np.prod(lam[list(idx)]) - lam[comp]
                        if deg == 2:
                            coef, h, raw = mult * B[(comp,) + idx], mult * H2[(comp,) + idx], mult * B[(comp,) + idx]
                        else:
                            coef = mult * R[(comp,) + idx]
                            raw = mult * C[(comp,) + idx]
                            h = coef / div if kc != (0, 0) else complex(math.nan, math.nan)
                        if kc != (0, 0):
                            hmax[deg] = max(hmax[deg], abs(h))
                        term_rows.append({
                            "set": name, "orbit_id": oid, "degree": deg, "component": comp,
                            "i1": idx[0], "i2": idx[1], "i3": idx[2] if deg == 3 else -1,
                            "k1_raw": kv[0], "k2_raw": kv[1], "k1": kc[0], "k2": kc[1], "k_sign_flipped": flip,
                            "order": abs(kc[0]) + abs(kc[1]), "multiplicity": mult,
                            "coef_re": coef.real, "coef_im": coef.imag, "coef_abs": abs(coef),
                            "coef_map_re": raw.real, "coef_map_im": raw.imag,
                            "divisor_re": div.real, "divisor_im": div.imag, "divisor_abs": abs(div),
                            "h_re": h.real, "h_im": h.imag, "h_abs": abs(h)})
            chk["h2_from_terms"].append(abs(hmax[2] / tw["h2_max"] - 1.0))
            chk["h3_from_terms"].append(abs(hmax[3] / tw["h3_max"] - 1.0))
    orb_df = pd.DataFrame(orows)
    # kappa of the draw (first stream, rungs up to 1e-3) from the neighbour table
    first = nbr[(nbr.run_source == "main") & (nbr.stream_tag == "iso")].copy()
    first = first.merge(orb_df[["set", "orbit_id", "U"]], on=["set", "orbit_id"])
    first["kd"] = (first.I1_hat_full.abs() + first.I2_hat_full.abs()) * first.U / (2 * math.pi * first.rho ** 2)
    first["kl"] = (first.I1_hat.abs() + first.I2_hat.abs()) * first.U / (2 * math.pi * first.rho ** 2)
    orb_df = orb_df.merge(first.groupby(["set", "orbit_id"]).kd.mean().rename("kappa_draw_full_all_rungs").reset_index(),
                          on=["set", "orbit_id"], how="left")
    orb_df = orb_df.merge(first[first.rho <= 1.0000001e-3].groupby(["set", "orbit_id"]).kl.mean()
                          .rename("kappa_draw_first_order_rho_le_1e-3").reset_index(), on=["set", "orbit_id"], how="left")

    # ------------------------------------------------------------------ checks
    def mx(key):
        return float(np.max(chk[key])) if chk[key] else None
    checks["counts_per_set"] = {n: {"orbits": int((orb_df.set == n).sum()),
                                    "neighbour_rows": int((nbr.set == n).sum()),
                                    "neighbour_rows_in_share_curves": int(((nbr.set == n) & nbr.in_share_curve).sum()),
                                    "horizons": {str(k): int(v) for k, v in orb_df[orb_df.set == n].n_final.value_counts().items()}}
                                for n in M.SET_ORDER}
    checks["orbits_total"] = int(len(orb_df))
    checks["distinct_orbit_ids"] = int(orb_df.orbit_id.nunique())
    checks["S2_recomputed_vs_stored"] = {"orbits": len(chk["S2"]), "largest_relative_difference": mx("S2"),
                                         "orbits_exactly_equal": int(sum(1 for v in chk["S2"] if v == 0.0)),
                                         "pair_k_mode_equal_to_stored_s2_detail": [int(sum(chk["S2_pair_equals_stored"])), len(chk["S2_pair_equals_stored"])]}
    checks["S2_ties"] = {
        "orbits_with_more_than_one_pair_within_1e-9_of_S2": int((orb_df.S2_n_tied > 1).sum()),
        "orbits_by_number_of_tied_pairs": {str(k): int(v) for k, v in orb_df.S2_n_tied.value_counts().sort_index().items()},
        "orbits_whose_stored_s2_detail_order_exceeds_the_lowest_tied_order": int((orb_df.S2_stored_order > orb_df.adm1_order).sum()),
        "orbits_by_adm1_order": {n: {str(k): int(v) for k, v in orb_df[orb_df.set == n].adm1_order.value_counts().sort_index().items()}
                                 for n in M.SET_ORDER}}
    checks["S3_recomputed_vs_stored_largest_relative_difference"] = float((orb_df.S3_recomputed / orb_df.S3 - 1).abs().max())
    checks["S4_equals_min_S2_S3"] = bool((orb_df.S4 == orb_df[["S2", "S3"]].min(axis=1)).all())
    checks["U_vs_T_times_abs_H_largest_relative_difference"] = mx("U_vs_T_absH")
    checks["twist_recomputed_in_step_1_vs_stored"] = {
        "orbits": len(chk["tau_recomputed"]), "tau_largest_relative_difference": mx("tau_recomputed"),
        "omega_largest_difference": mx("omega_recomputed"), "sigma_equal": [int(sum(chk["sigma_recomputed"])), len(chk["sigma_recomputed"])],
        "h2_max_largest_relative_difference": mx("h2_recomputed"), "h3_max_largest_relative_difference": mx("h3_recomputed"),
        "d_from_stored_R_tensor_vs_d_of_the_code_largest_difference": mx("d_from_R_vs_code"),
        "h2_max_from_dev_nf_terms_vs_stored_largest_relative_difference": mx("h2_from_terms"),
        "h3_max_from_dev_nf_terms_vs_stored_largest_relative_difference": mx("h3_from_terms")}
    checks["kappa_and_L_vs_experiment_101"] = {
        "orbits": len(chk["kappa_exact_vs_101"]), "kappa_exact_largest_relative_difference": mx("kappa_exact_vs_101"),
        "kappa_1_largest_relative_difference": mx("kappa_1_vs_101"),
        "kappa_q50_largest_relative_difference": mx("kappa_q50_vs_101"), "L_largest_relative_difference": mx("L_vs_101")}
    checks["L_vs_experiment_084"] = {"orbits": len(chk["L_vs_084"]), "L_largest_relative_difference": mx("L_vs_084"),
                                     "share_above_10_largest_difference": mx("L_share_above_10_vs_084")}
    checks["mu_vs_experiment_100_largest_difference"] = mx("mu_vs_100")
    checks["mu_minus_1_largest"] = float((orb_df.mu - 1).max())
    checks["sigma_from_monodromy_equals_stored"] = [int(orb_df.sigma_from_monodromy_equals_stored.sum()), int(len(orb_df))]
    checks["kappa_exact_half_grid_largest_relative_difference_by_set"] = {
        n: float(orb_df[orb_df.set == n].kappa_exact_half_grid_rel_diff.max()) for n in M.SET_ORDER}

    # rho_50 against the frozen tables
    froz = {}
    with open(M.SETS["opened"]["folder"] / "analysis/orbit_table.csv") as fh:
        t = {r["id"]: r for r in csv.DictReader(fh)}
    d, cd, n = [], 0, 0
    for r in orb_df[orb_df.set == "opened"].itertuples():
        f = t[r.orbit_id]
        d.append(abs(r.rho50_primary_final_own_ladder / float(f["rho50_primary"]) - 1.0))
        cd += int(r.rho50_code_primary_final_own_ladder != int(f["rho50_code_primary"]))
        d.append(max(abs(getattr(r, f"share_primary_final_r{g:02d}") - float(f[f"share_primary_rho{g}"])) for g in range(9)))
        n += 1
    froz["opened"] = {"table": "results/080_lockbox/liliao_large__nonhier135445/analysis/orbit_table.csv", "orbits": n,
                      "rho50_primary_largest_relative_difference": float(max(d[0::2])), "codes_that_differ": cd,
                      "share_primary_largest_difference": float(max(d[1::2]))}
    for name in ("R2", "R2b", "R3", "R4"):
        with open(M.ROOT / f"results/090_replication/analysis_amendment3/orbit_table_{name}.csv") as fh:
            t = {r["id"]: r for r in csv.DictReader(fh)}
        dp, do, dm, cd, n = [], [], [], 0, 0
        for r in orb_df[orb_df.set == name].itertuples():
            f = t[r.orbit_id]
            dp.append(abs(r.rho50_primary_final_own_ladder / float(f["rho50_primary@final"]) - 1.0))
            do.append(abs(r.rho50_off_final_own_ladder / float(f["rho50_departure_off@final"]) - 1.0))
            dm.append(abs(r.rho50_primary_half_own_ladder / float(f["rho50_primary@mid"]) - 1.0))
            cd += int(r.rho50_code_primary_final_own_ladder != int(f["code_primary@final"]))
            cd += int(r.rho50_code_off_final_own_ladder != int(f["code_departure_off@final"]))
            cd += int(r.rho50_code_primary_half_own_ladder != int(f["code_primary@mid"]))
            n += 1
        froz[name] = {"table": f"results/090_replication/analysis_amendment3/orbit_table_{name}.csv", "orbits": n,
                      "rho50_primary_final_largest_relative_difference": float(max(dp)),
                      "rho50_departure_off_final_largest_relative_difference": float(max(do)),
                      "rho50_primary_half_largest_relative_difference": float(max(dm)), "codes_that_differ": cd}
    checks["rho50_vs_frozen_tables_own_ladder"] = froz
    # rho_50 (primary, departure bound off) against the development table of experiment 101
    o101 = {(o["set"], o["id"]): o for o in json.loads((M.ROOT / "results/101_predictor_dev/orbits.json").read_text())}
    d101 = collections.defaultdict(list)
    for r in orb_df.itertuples():
        o = o101.get((r.set, r.orbit_id))
        if o:
            d101[r.set].append(max(abs(r.rho50_primary_final_own_ladder / o["o3"]["primary"]["rho50"] - 1.0),
                                   abs(r.rho50_off_final_own_ladder / o["o3"]["departure_off"]["rho50"] - 1.0)))
    checks["rho50_primary_and_off_vs_experiment_101"] = {k: {"orbits": len(v), "largest_relative_difference": float(max(v))}
                                                         for k, v in d101.items()}
    # label v2 against the outcome file of experiment 100
    with open(M.ROOT / "results/100_label_repair/label_v2_outcomes.csv") as fh:
        t100 = {(r["set"], r["id"]): r for r in csv.DictReader(fh)}
    ydiff, sdiff, n = 0, 0.0, 0
    for r in orb_df.itertuples():
        f = t100[(NAME_100.get(r.set, r.set), r.orbit_id)]
        ydiff += int(int(f["Y"]) != r.Y_v2)
        own = [float(x) for x in cfg[r.set]["o3"]["rho_ladder"]]
        mine = [getattr(r, f"share_v2_final_r{M.rung_index(x):02d}") for x in own]
        sdiff = max(sdiff, max(abs(a - float(b)) for a, b in zip(mine, f["share_by_rung"].split())))
        n += 1
    checks["label_v2_vs_experiment_100_outcomes"] = {"orbits": n, "Y_that_differ": ydiff,
                                                     "share_largest_difference_file_has_3_decimals": sdiff}
    checks["Y_counts_by_set"] = {n: {lab: int(orb_df[orb_df.set == n][f"Y_{lab}"].sum()) for lab in LABELS} for n in M.SET_ORDER}
    checks["rho50_code_counts_by_set_v2_final"] = {
        n: {str(k): int(v) for k, v in orb_df[orb_df.set == n].rho50_code_v2_final.value_counts().sort_index().items()}
        for n in M.SET_ORDER}
    checks["orbits_whose_rho50_v2_differs_from_departure_off"] = {
        n: int((orb_df[orb_df.set == n].rho50_v2_final != orb_df[orb_df.set == n].rho50_off_final).sum()) for n in M.SET_ORDER}
    # stored conversion (frozen stage 'conversion': z from the normal-form mode vectors) against step 2
    cc = {}
    for name, table in conv.items():
        ratios = collections.defaultdict(list)
        sub = nbr[(nbr.set == name) & (nbr.run_source == "main") & (nbr.stream_tag == "iso")]
        mine = {(r.orbit_id, r.rho_index_own, r.k): (abs(r.I1_hat_full), abs(r.I2_hat_full), abs(r.I1_hat), abs(r.I2_hat))
                for r in sub.itertuples()}
        Uo = {r.orbit_id: r.U for r in orb_df[orb_df.set == name].itertuples()}
        for oid, c in table.items():
            if oid not in Uo:
                continue
            for ri, k, ph, z1, z2, _ in c["rows"]:
                m = mine.get((oid, int(ri), int(k)))
                if m is None:
                    continue
                tot = 2 * math.pi * (z1 + z2) / Uo[oid]
                ratios[int(ri)].append(((m[0] + m[1]) / tot, (m[2] + m[3]) / tot))
        cc[name] = {str(M.set_cfg(name)["o3"]["rho_ladder"][ri]): {
            "n": len(v), "full_over_stored_median": float(np.median([x[0] for x in v])),
            "full_over_stored_max_abs_log10": float(np.max(np.abs(np.log10([x[0] for x in v])))),
            "first_order_over_stored_median": float(np.median([x[1] for x in v])),
            "first_order_over_stored_max_abs_log10": float(np.max(np.abs(np.log10([x[1] for x in v]))))}
            for ri, v in sorted(ratios.items())}
    checks["total_action_of_step_2_over_stored_conversion_by_rung"] = cc

    # ------------------------------------------------------------------ write
    M.OUT.mkdir(parents=True, exist_ok=True)
    orb_df.to_parquet(M.OUT / "dev_orbits.parquet", index=False)
    orb_df.to_csv(M.OUT / "dev_orbits.csv", index=False, float_format="%.17g")
    for c in ("regnear_v2_final", "regnear_v2_half"):
        nbr[c] = nbr[c].astype("boolean")
    nbr.to_parquet(M.OUT / "dev_neighbours.parquet", index=False)
    pd.DataFrame(curve_rows).to_parquet(M.OUT / "dev_share_curves.parquet", index=False)
    pd.DataFrame(res_rows).to_parquet(M.OUT / "dev_resonances.parquet", index=False)
    pd.DataFrame(term_rows).to_parquet(M.OUT / "dev_nf_terms.parquet", index=False)
    (M.OUT / "jets").mkdir(exist_ok=True)
    keys = ("P1", "P2", "P3", "JS", "x0", "W", "N", "V", "lam", "B", "C", "den2", "H2", "R", "den3", "d",
            "omega", "sigma", "tau", "action_unit", "period", "relative_rotation", "energy", "cond_V")
    for name in M.SET_ORDER:
        ids = [o["id"] for o in olist[name]]
        np.savez_compressed(M.OUT / "jets" / f"{name}.npz", orbit_id=np.array(ids),
                            **{k: np.stack([jet[i][k] for i in ids]) for k in keys})
    checks["rows"] = {"dev_orbits": int(len(orb_df)), "dev_orbits_columns": int(orb_df.shape[1]),
                      "dev_neighbours": int(len(nbr)), "dev_neighbours_columns": int(nbr.shape[1]),
                      "dev_share_curves": len(curve_rows), "dev_resonances": len(res_rows), "dev_nf_terms": len(term_rows)}
    checks["build_seconds"] = round(time.time() - t_start, 1)
    M.write_json(M.OUT / "checks.json", checks)
    print(json.dumps(checks, indent=1))


if __name__ == "__main__":
    main()
