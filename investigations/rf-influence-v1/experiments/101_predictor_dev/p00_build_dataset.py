"""DEVELOPMENT, EXPLORATORY. Step 0: one table of orbits and one compact table of neighbour
runs per data set, from files that already exist (read-only).

Data sets (pred_lib.SETS): the 417 sampled orbits of the opened family (results/080_lockbox),
the replication sets R4 and R2b (results/090_replication) and the two pilot families
(results/070_regular_pilot). Nothing is integrated here. The catalogue loader is not used.

Writes, in results/101_predictor_dev/:
  orbits.json              one record per orbit: set, verdict of the labeller, margin, sampling
                           stratum and weight, stored twist data (omega, sigma, tau, T|H|, S2 and
                           which resonance and mode give it), the ladder and the horizon
  neighbours_<set>.npz     one row per neighbour run: orbit index, rung, the indicators at the
                           orbit's final horizon (the columns that label functions read)
  p00_check.json           checks: the vectorised labels of pred_lib against
                           rfi.neighbourhood.classify on every run; counts of Y against the
                           frozen tables of opening 1; rho_50 against the stored tables
"""
import collections
import json
import math
import time

import numpy as np

import pred_lib as pl
import lockbox_lib as fl                      # frozen, imported read-only
from rfi import neighbourhood as nb           # frozen, imported read-only

COLS = ("orbit", "rho_index", "k", "alive", "megno", "drift", "energy_err", "excursion", "excursion_first",
        "status", "t_end", "phase")


def orbit_list(name):
    """[(id, info)] in a fixed order, info holding stratum, weight and the horizon."""
    spec = pl.SETS[name]
    folder = spec["folder"]
    if spec["kind"] == "sample":
        samp = json.loads((folder / "sample.json").read_text())
        key = "stratum_sampling" if "stratum_sampling" in samp["sample"][0] else "stratum"
        n_in = collections.Counter(s[key] for s in samp["sample"])
        pop = samp["population"]
        out = []
        for s in samp["sample"]:
            # verdict and margin of the labeller as the run's sample file holds them (for the
            # opened family this is the verdict after the higher-precision rungs: 276 linearly
            # unstable, 141 linearly stable; the pilot files hold the rung-0 verdict)
            out.append((s["id"], {"stratum_sampling": s[key], "stratum": s["stratum"],
                                  "weight": pop[s[key]] / n_in[s[key]], "n_periods": 2000,
                                  "verdict": s.get("verdict") or s.get("verdict_family"),
                                  "margin": s.get("margin", s.get("margin_family")),
                                  "margin_rho": s.get("margin_rho")}))
        return out
    sel = json.loads((folder / "set.json").read_text())["selected"]
    return [(s["id"], {"stratum_sampling": name, "stratum": None, "weight": None, "n_periods": int(s["n_periods"])})
            for s in sel]


def stratum_of_margin(m):
    if m is None or not math.isfinite(m) or m == 0:
        return None
    if m > 0:
        return "st1" if m <= 1e-4 else "st2" if m <= 1e-3 else "st3" if m <= 1e-2 else "st4"
    return "un1" if m >= -1e-4 else "un2" if m >= -1e-3 else "un3" if m >= -1e-2 else "un4" if m >= -1e-1 else "un5"


def build(name, check):
    spec = pl.SETS[name]
    folder = spec["folder"]
    t0 = time.time()
    lst = orbit_list(name)
    prep = {r["id"]: r for r in pl.read_jsonl(folder / "prep.jsonl")}
    cfg_used = json.loads((folder / "config_used.json").read_text())
    cfg = cfg_used.get("effective_config_080_layout") or cfg_used["config"]
    ladder = [float(r) for r in cfg["o3"]["rho_ladder"]]
    index = {oid: i for i, (oid, _) in enumerate(lst)}
    thr = {"megno": 3.0, "energy": 1e-9, "drift": math.inf}
    thr_primary = dict(thr, amplification=10.0)
    thr_off = dict(thr, amplification=None)
    cols = collections.defaultdict(list)
    cls_primary, cls_off = [], []
    n_skipped = 0
    with open(folder / "neighbours.jsonl") as fh:
        for line in fh:
            line = line.strip()
            if not line:
                continue
            r = json.loads(line)
            io = index.get(r["orbit"])
            if io is None:
                n_skipped += 1
                continue
            hz = lst[io][1]["n_periods"]
            h = (r.get("horizons") or {}).get(str(hz))
            alive = bool(h and h.get("alive")) and r.get("status") != "error"
            cols["orbit"].append(io)
            cols["rho_index"].append(int(r["rho_index"]))
            cols["k"].append(int(r["k"]))
            cols["alive"].append(alive)
            cols["megno"].append(float(h["megno"]) if alive else np.nan)
            cols["drift"].append(float(h["drift"]) if alive else np.nan)
            cols["energy_err"].append(float(h.get("energy_err", r.get("energy_err", 0.0))) if alive else np.nan)
            cols["excursion"].append(float(h["excursion"]) if alive else np.nan)
            cols["excursion_first"].append(float(r.get("excursion_first_period", np.nan) or np.nan))
            cols["status"].append(pl.STATUS_CODES.get(r.get("status"), 9))
            cols["t_end"].append(float(r.get("t_end", np.nan)))
            cols["phase"].append(float(r.get("phase", np.nan)))
            cls_primary.append(nb.classify(r, hz, thr_primary) == "regular")
            cls_off.append(nb.classify(r, hz, thr_off) == "regular")
    arr = {k: np.asarray(cols[k]) for k in COLS}
    arr["excursion_first"] = arr["excursion_first"].astype(float)
    # check: vectorised label functions against the frozen classifier, run by run
    mism = {"primary": int((pl.label_primary(arr) != np.array(cls_primary)).sum()),
            "departure_off": int((pl.label_departure_off(arr) != np.array(cls_off)).sum())}
    np.savez_compressed(pl.OUT / f"neighbours_{name}.npz", ladder=np.array(ladder), **arr)
    n_o, n_r = len(lst), len(ladder)
    sh = {lab: pl.shares(arr, fn, n_o, n_r) for lab, fn in pl.LABELS.items()}
    jy = [j for j, r in enumerate(ladder) if abs(r - pl.Y_RHO) <= 1e-9 * pl.Y_RHO][0]
    orbits = []
    for io, (oid, info) in enumerate(lst):
        p = prep[oid]
        assert p["status"] == "ok", (oid, p.get("status"))
        lab, tw, orb = p["label"], p["twist"], p["orb"]
        margin = info.get("margin", lab.get("margin"))
        o = {"id": oid, "set": name, "index": io, "masses": p["masses"],
             "verdict": info.get("verdict") or lab["verdict"], "verdict_prep_state": lab["verdict"],
             "S_bin_stored": int(p["S_bin"]), "margin": margin,
             "margin_rho": info.get("margin_rho") or lab.get("margin_rho"),
             "stratum": info["stratum"] or stratum_of_margin(margin), "stratum_sampling": info["stratum_sampling"],
             "weight": info["weight"], "n_periods": info["n_periods"], "ladder": ladder, "y_rung": jy,
             "period": orb["period"], "Tstar": orb["scale_free_period"], "energy": orb["energy"],
             "relative_rotation": orb["relative_rotation"], "ell": orb["ell"], "u": orb["u"],
             "twist_status": tw["status"], "scores_stored": p.get("scores")}
        if tw["status"] == "ok":
            for k in ("omega", "sigma", "tau", "action_unit", "delta4", "delta4_k", "tau_cond_inv", "cond_V",
                      "det_tau_hat", "tau_err_rel", "h2_max", "h3_max", "s2_detail"):
                o[k] = tw.get(k)
            tau_hat = np.asarray(tw["tau"], dtype=float) * float(tw["action_unit"])
            o["tau_hat"] = tau_hat.tolist()
            o["tau_hat_max"] = float(np.abs(tau_hat).max())
            o["S2_stored"] = (p.get("scores") or {}).get("S2_twist_reach")
            s2, det = pl.s2_from_twist(tw["omega"], tw["sigma"], tw["tau"], tw["action_unit"])
            o["S2"] = s2
            o["S2_detail"] = det
        o["n"] = sh["primary"][1][io].tolist()
        o["o3"] = {}
        for lab_name in pl.LABELS:
            s = sh[lab_name][0][io]
            r50, code = pl.rho50_coded(s, ladder)
            o["o3"][lab_name] = {"share": s.tolist(), "Z": [int(v >= pl.Z_LEVEL) for v in s],
                                 "Y": int(s[jy] >= pl.Y_LEVEL), "y_share": float(s[jy]),
                                 "rho50": r50, "rho50_code": code}
        orbits.append(o)
    n_runs = len(arr["orbit"])
    per_orbit = collections.Counter(arr["orbit"].tolist())
    check[name] = {"orbits": n_o, "neighbour_runs": n_runs, "runs_of_orbits_not_in_the_set": n_skipped,
                   "runs_per_orbit_min_max": [min(per_orbit.values()), max(per_orbit.values())],
                   "orbits_without_runs": n_o - len(per_orbit),
                   "label_mismatches_against_rfi_classify": mism,
                   "verdicts": dict(collections.Counter(o["verdict"] for o in orbits)),
                   "twist_status": dict(collections.Counter(o["twist_status"] for o in orbits)),
                   "horizons": dict(collections.Counter(str(o["n_periods"]) for o in orbits)),
                   "ladder": ladder, "neighbours_at_y_rung": sorted(set(int(o["n"][jy]) for o in orbits)),
                   "seconds": round(time.time() - t0, 1)}
    for lab_name in pl.LABELS:
        t = collections.Counter((o["verdict"], o["o3"][lab_name]["Y"]) for o in orbits)
        check[name][f"Y_table_{lab_name}"] = {f"{v}_Y{y}": n for (v, y), n in sorted(t.items())}
    st = [o for o in orbits if o["verdict"] == "stable" and o["twist_status"] == "ok"]
    if st:
        rel = [abs(o["S2"] / o["S2_stored"] - 1.0) for o in st if o.get("S2_stored")]
        check[name]["S2_recomputed_vs_stored_max_rel_diff"] = float(max(rel)) if rel else None
        check[name]["S2_recomputed_n"] = len(rel)
    return orbits


def main():
    pl.OUT.mkdir(parents=True, exist_ok=True)
    check, allo = {}, []
    for name in pl.SET_ORDER:
        allo += build(name, check)
        print(name, json.dumps(check[name]), flush=True)
    # opened family against the frozen tables (S_bin x Y: 78/63/0/276 primary, 115/26/27/249 bound off)
    op = [o for o in allo if o["set"] == "opened"]
    froz = {"primary": [78, 63, 0, 276], "departure_off": [115, 26, 27, 249]}
    got = {}
    for lab in pl.LABELS:
        t = collections.Counter((o["verdict"] == "stable", o["o3"][lab]["Y"]) for o in op)
        got[lab] = [t[(True, 1)], t[(True, 0)], t[(False, 1)], t[(False, 0)]]
    check["opened_vs_frozen_tables"] = {"here": got, "frozen": froz, "equal": got == froz}
    # rho_50 against the table of experiment 084
    import csv
    with open(pl.ROOT / "results/084_opening1_diagnosis/q1_linearly_stable_orbits.csv") as fh:
        q1 = {r["orbit"]: r for r in csv.DictReader(fh)}
    d = []
    for o in op:
        r = q1.get(o["id"].split(":")[-1])
        if r:
            d.append(abs(o["o3"]["primary"]["rho50"] / float(r["rho50_primary"]) - 1))
            d.append(abs(o["o3"]["departure_off"]["rho50"] / float(r["rho50_departure_off"]) - 1))
            assert o["o3"]["primary"]["rho50_code"] == int(r["rho50_code_primary"])
            assert o["o3"]["departure_off"]["rho50_code"] == int(r["rho50_code_departure_off"])
    check["opened_rho50_vs_084_csv"] = {"orbits": len(d) // 2, "max_rel_diff": float(max(d))}
    pl.write_json(pl.OUT / "orbits.json", allo)
    pl.write_json(pl.OUT / "p00_check.json", check)
    print(json.dumps({k: check[k] for k in ("opened_vs_frozen_tables", "opened_rho50_vs_084_csv")}, indent=1))


if __name__ == "__main__":
    main()
