"""Experiment 117, step 2: is h3_max (and so N3) a property of the orbit? Direct recomputations.

DEVELOPMENT PHASE, exploratory. Three groups of tasks, each one orbit; no neighbour is run.

six    Six orbits (the Lagrange development draws with the smallest and the largest eccentricity;
       the orbit with the lowest id of the opened family, R4, R3 and R2b) from 5 starting phases each
       (0, 0.2, 0.4, 0.6, 0.8 of the period after the record's starting state), with integrator
       tolerances 1e-18 and 1e-15, in the default chart of rfi.normal_form and in the chart of the
       neighbour draw. At phase 0 also: other normalisations of the mode vectors.
chart  The numbering of the bodies (two cyclic renumberings), the unit of length (x 4) and the unit
       of mass (x 9) at the record's starting state: all 55 Lagrange orbits, the 12 orbits with the lowest
       id of the opened family, R4, pilot2 and R3, and the 4 orbits of R2b with the fewest steps.
prim   Multiple covers: for the 48 records of R3 and the 31 of pilot1 (three circuits of a shorter
       orbit; K and the rotation angle of one circuit from results/105_refine_geometry/primitive.csv)
       the same coefficients from the record and from one circuit.

Run from the campaign folder (about 6 minutes on 3 workers):
    nice -n 5 .env/bin/python -B experiments/117_validity_cap/c02_checks.py --workers 3
Writes results/117_validity_cap/checks_raw.json.
"""
from __future__ import annotations

import argparse
import math
import multiprocessing as mp
import time

import c_lib as CL
from c_lib import V, np

PHASES = (0.0, 0.2, 0.4, 0.6, 0.8)
CHARTS = ("default", "norm")
PERMS = ((2, 0, 1), (1, 2, 0))
LENGTH, MASS = 4.0, 9.0


def _brief(co):
    j = int(np.argmax(co["cub_h"]))
    i = int(np.argmax(co["quad_h"]))
    return {"h2": float(co["h2_max"]), "h3": float(co["h3_max"]), "k3": list(CL.K_CUB[j]), "div3": float(co["cub_div"][j]),
            "k2": list(CL.K_QUAD[i]), "div2": float(co["quad_div"][i]), "tau": np.asarray(co["tau"]).tolist(), "omega": list(co["omega"]),
            "cub_h": co["cub_h"].tolist(), "cub_div": co["cub_div"].tolist()}


def _both(work, orb, shift=0.0, tol=1e-18):
    jets = CL.jets_at(work, orb, shift=shift, tol=tol, charts=CHARTS)
    return {ch: _brief(CL.coefficients(jets[ch])) for ch in CHARTS}, jets


def work(task):
    import validity_cap as VC
    t0 = time.process_time()
    kind, it = task["kind"], task["item"]
    wk, orb = it["work"], it["orb"]
    out = {"kind": kind, "set": it["set"], "id": it["id"]}
    if kind == "six":
        rows = []
        for ph in PHASES:
            for tol in (1e-18, 1e-15):
                b, jets = _both(wk, orb, ph, tol)
                rows.append({"phase": ph, "tol": tol, **{ch: b[ch] for ch in CHARTS}})
                if ph == 0.0 and tol == 1e-18:
                    rng = np.random.default_rng([CL.SEED, 2])
                    norm = {}
                    for ch in CHARTS:
                        j = jets[ch]
                        base = VC.normalising_map(j["P1"], j["P2"], j["P3"], j["JS"])
                        ph_ = VC.normalising_map(j["P1"], j["P2"], j["P3"], j["JS"], mode_phase=tuple(rng.uniform(0, 2 * math.pi, 2)))
                        sc = VC.normalising_map(j["P1"], j["P2"], j["P3"], j["JS"], mode_scale=(3.0, 3.0))
                        un = VC.normalising_map(j["P1"], j["P2"], j["P3"], j["JS"], mode_scale=(2.0, 0.5))
                        norm[ch] = {"h3 with random mode phases / h3": ph_["h3_max"] / base["h3_max"],
                                    "h2 with random mode phases / h2": ph_["h2_max"] / base["h2_max"],
                                    "h3 with both mode vectors x 3 / (9 h3)": sc["h3_max"] / (9.0 * base["h3_max"]),
                                    "h2 with both mode vectors x 3 / (3 h2)": sc["h2_max"] / (3.0 * base["h2_max"]),
                                    "h3 with mode vectors x (2, 1/2) / h3": un["h3_max"] / base["h3_max"]}
                    out["normalisation"] = norm
        out["rows"] = rows
    elif kind == "chart":
        q0, v0 = np.array(wk["q0"], float), np.array(wk["v0"], float)
        m, T = [float(x) for x in wk["masses"]], float(wk["period"])
        base, _ = _both(wk, orb)
        out["base"] = base
        res = {}
        for perm in PERMS:
            w2 = dict(wk, q0=q0[list(perm)].tolist(), v0=v0[list(perm)].tolist(), masses=[m[i] for i in perm])
            b, _ = _both(w2, orb)
            res["bodies renumbered %s" % (perm,)] = {ch: {"h2 ratio": b[ch]["h2"] / base[ch]["h2"], "h3 ratio": b[ch]["h3"] / base[ch]["h3"]} for ch in CHARTS}
        w3 = dict(wk, q0=(LENGTH * q0).tolist(), v0=(v0 / math.sqrt(LENGTH)).tolist(), period=T * LENGTH ** 1.5)
        o3 = dict(orb, ell=float(orb["ell"]) * LENGTH, u=float(orb["u"]) / math.sqrt(LENGTH))
        b, _ = _both(w3, o3)
        # under q -> s q the actions scale as s^(1/2): h2 as s^(-1/4), h3 as s^(-1/2)
        res["unit of length x 4"] = {ch: {"h2 ratio": b[ch]["h2"] * LENGTH ** 0.25 / base[ch]["h2"], "h3 ratio": b[ch]["h3"] * LENGTH ** 0.5 / base[ch]["h3"]} for ch in CHARTS}
        w4 = dict(wk, v0=(v0 * math.sqrt(MASS)).tolist(), masses=[x * MASS for x in m], period=T / math.sqrt(MASS))
        o4 = dict(orb, u=float(orb["u"]) * math.sqrt(MASS))
        b, _ = _both(w4, o4)
        # under m -> mu m the actions scale as mu^(3/2): h2 as mu^(-3/4), h3 as mu^(-3/2)
        res["unit of mass x 9"] = {ch: {"h2 ratio": b[ch]["h2"] * MASS ** 0.75 / base[ch]["h2"], "h3 ratio": b[ch]["h3"] * MASS ** 1.5 / base[ch]["h3"]} for ch in CHARTS}
        out["changes"] = res
    elif kind == "prim":
        K, a = int(task["K"]), float(task["prim_rotation"])
        rec, _ = _both(wk, orb)
        w2 = dict(wk, period=float(wk["period"]) / K, relative_rotation=a)
        pri, _ = _both(w2, orb)
        out.update({"K": K, "record": rec, "primitive": pri})
    out["cpu"] = time.process_time() - t0
    return out


def tasks():
    import pandas as pd
    its = CL.items()
    by = {s: [it for it in its if it["set"] == s] for s in CL.ALL_SETS}
    out = []
    lag_dev = [it for it in by["lagrange"] if it["id"].startswith("lag113")]
    six = [min(lag_dev, key=lambda it: it["given"]["e"]), max(lag_dev, key=lambda it: it["given"]["e"])]
    six += [sorted(by[s], key=lambda it: it["id"])[0] for s in ("opened", "R4", "R3", "R2b")]
    out += [{"kind": "six", "item": it} for it in six]
    for it in by["lagrange"]:
        out.append({"kind": "chart", "item": it})
    for s in ("opened", "R4", "pilot2", "R3"):
        out += [{"kind": "chart", "item": it} for it in sorted(by[s], key=lambda it: it["id"])[:12]]
    out += [{"kind": "chart", "item": it} for it in sorted(by["R2b"], key=lambda it: it["orb"]["steps_per_period"])[:4]]
    prim = pd.read_csv(CL.ROOT / "results/105_refine_geometry/primitive.csv").set_index(["set", "orbit_id"])
    for it in by["R3"]:
        r = prim.loc[("R3", it["id"])]
        assert int(r.prim_mult) == it["K"] == 3
        out.append({"kind": "prim", "item": it, "K": 3, "prim_rotation": float(r.prim_rotation)})
    # pilot1: the other development set of roadmap_case1 (not one of the six scored sets)
    master = pd.read_parquet(V.R104 / "dev_orbits.parquet")
    ids = list(master[master["set"] == "pilot1"].orbit_id)
    V.assert_not_reserved(set(ids))
    pr = {r["id"]: r for r in V.read_jsonl(CL.ROOT / "results/070_regular_pilot/liliao_large__roadmap_case1/prep.jsonl") if r.get("status") == "ok"}
    for oid in ids:
        r = prim.loc[("pilot1", oid)]
        if int(r.prim_mult) <= 1 or oid not in pr or pr[oid]["twist"].get("status") != "ok":
            continue
        out.append({"kind": "prim", "item": {"set": "pilot1", "id": oid, "work": pr[oid]["work"], "orb": pr[oid]["orb"]},
                    "K": int(r.prim_mult), "prim_rotation": float(r.prim_rotation)})
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--workers", type=int, default=3)
    a = ap.parse_args()
    nw = CL.workers(a.workers)
    print(CL.BANNER, flush=True)
    ts = tasks()
    ts.sort(key=lambda t: -t["item"]["orb"]["steps_per_period"] * (10 if t["kind"] == "six" else 5 if t["kind"] == "chart" else 2))
    print(len(ts), "tasks:", {k: sum(1 for t in ts if t["kind"] == k) for k in ("six", "chart", "prim")}, flush=True)
    t0, rows = time.time(), []
    with mp.get_context("spawn").Pool(nw) as pool:
        for i, r in enumerate(pool.imap_unordered(work, ts, chunksize=1)):
            rows.append(r)
            if (i + 1) % 40 == 0 or i + 1 == len(ts):
                print(i + 1, "of", len(ts), round(time.time() - t0), "s", flush=True)
    rows.sort(key=lambda r: (r["kind"], r["set"], r["id"]))
    CL.write_json(CL.OUT / "checks_raw.json", {"banner": CL.BANNER, "phases": PHASES, "wall_s": time.time() - t0,
                                               "cpu_s": sum(r["cpu"] for r in rows), "rows": rows})
    print("wall", round(time.time() - t0), "s; cpu", round(sum(r["cpu"] for r in rows)), "s")


if __name__ == "__main__":
    main()
