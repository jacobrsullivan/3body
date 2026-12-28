"""Experiment 116, step 4: do the radii still move with the horizon? The same neighbours of 8
development orbits, spread over the nominal period ratio X, followed for 8,000 periods.

DEVELOPMENT PHASE. Orbits: the 48 in-scope draws of this experiment sorted by X; the 8 at the
positions round(i x 47 / 7), i = 0 .. 7 (a rule on X alone, written before the runs were read).
Rungs: around the fall of each orbit's share curve at 2,000 periods, from one rung below the last
rung with a share of at least 0.9 to one rung above the nearest later rung with a share of at
most 0.1 (if there is no such fall: the rungs within half a decade of rho_50). The same rung
indices and neighbour numbers as the 2,000-period runs, so every neighbour starts from the same
state; n_periods = 8,000, labels at 2,000, 4,000 and 8,000 periods (label v2, frozen worker).

Run from the campaign folder after h03_neighbours.py (resumable; about 15 minutes wall with 8
worker processes):
    nice -n 5 .env/bin/python -B experiments/116_hier_dev/h04_horizon.py --workers 8
Writes results/116_hier_dev/dev_horizon_neighbours.jsonl and dev_horizon.json.
"""
from __future__ import annotations

import argparse
import collections
import json
import math
import time

import h_lib as H
from h_lib import L, np


def chosen_orbits(prep):
    ins = sorted((p for p in prep.values() if p["dev"]["origin"] == "main" and p["dev"]["group"] == "in_scope"),
                 key=lambda p: p["dev"]["X"])
    idx = sorted({int(round(i * (len(ins) - 1) / (H.N_HORIZON_ORBITS - 1))) for i in range(H.N_HORIZON_ORBITS)})
    return [ins[i] for i in idx]


def rungs_around_fall(curve, r50):
    fall = H.fall_of(curve)
    if fall is None:
        return [j for j, r in enumerate(H.LADDER) if abs(math.log10(r / r50)) <= 0.5 + 1e-12]
    return list(range(max(fall[0] - 1, 0), min(fall[1] + 1, len(H.LADDER) - 1) + 1))


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--workers", type=int, default=8)
    a = ap.parse_args()
    w = H.workers(a.workers)
    print(H.BANNER, flush=True)
    rec = (H.OUT / "dev_predictions.sha256").read_text().split()
    if H.sha256_file(H.OUT / "dev_predictions.json") != rec[0]:
        raise SystemExit("REFUSED: dev_predictions.json does not have the recorded SHA-256")
    cfg, sha = L.frozen_config()
    run_cfg = H.run_config(cfg, H.HORIZONS_LONG)
    prep = H.all_prep()
    mu = json.loads((H.OUT / "dev_mu.json").read_text())
    short = collections.defaultdict(list)
    for r in H.all_rows():
        short[r["orbit"]].append(r)
    chosen = chosen_orbits(prep)
    todo, plan = [], {}
    for p in chosen:
        oid = p["id"]
        H.guard(oid, (p["dev"]["q_in"], p["dev"]["q_out"], p["dev"]["X"]))
        cur = H.share_curve(short[oid], H.HORIZON, mu[oid])
        if any(c["n"] != H.N_NEIGHBOURS for c in cur):
            raise SystemExit(f"{oid}: the 2,000-period runs are not complete")
        r50, code = H.rho50_of(cur)
        rungs = rungs_around_fall(cur, r50)
        plan[oid] = {"X": p["dev"]["X"], "rho50_2000_period_runs": r50, "code": code, "rungs": rungs,
                     "rung_distances": [H.LADDER[j] for j in rungs]}
        todo += [H.make_job(p["orb"], mu[oid], j, k, run_cfg, tag=H.TAG_LONG) for j in rungs for k in range(H.N_NEIGHBOURS)]
    out = H.OUT / "dev_horizon_neighbours.jsonl"
    L.pl.drop_error_lines(out)
    t0 = time.time()
    print(f"{len(chosen)} orbits (X = {', '.join('%.2f' % p['dev']['X'] for p in chosen)}), {len(todo)} jobs, {w} workers", flush=True)
    info = H.jobs.run(H.neighbour, todo, out, workers=w, log_every=500)
    ids = {j["id"] for j in todo}
    rows = [r for r in H.read_jsonl(out) if r["id"] in ids]
    by = collections.defaultdict(list)
    for r in rows:
        by[r["orbit"]].append(r)
    import label_v2 as V2
    orbits, same, n_cmp = [], 0, 0
    for p in chosen:
        oid, rs = p["id"], by[p["id"]]
        s_by = {(int(r["rho_index"]), int(r["k"])): r for r in short[oid]}
        om = p["twist"]["omega"]
        o = {"id": oid, **plan[oid], "turns_of_slower_angle_in_2000_periods": 2000.0 * min(om),
             "beats_of_the_two_angles_in_2000_periods": 2000.0 * abs(om[1] - om[0])}
        sub = [H.LADDER[j] for j in plan[oid]["rungs"]]
        for hz in H.HORIZONS_LONG:
            sh = []
            for j in plan[oid]["rungs"]:
                labs = [V2.label(r, hz, {"mu": mu[oid]}) for r in rs if int(r["rho_index"]) == j]
                sh.append(sum(x == "regular_near" for x in labs) / len(labs) if labs else None)
            o[f"share_{hz}"] = sh
            if all(s is not None for s in sh):
                r50, code = L.rho50_of([{"rho": a_, "share": s_} for a_, s_ in zip(sub, sh)])
                o[f"rho50_{hz}"], o[f"code_{hz}"] = r50, code
            else:
                o[f"rho50_{hz}"], o[f"code_{hz}"] = None, None
        for r in rs:
            s = s_by[(int(r["rho_index"]), int(r["k"]))]
            n_cmp += 1
            same += V2.label(r, 2000, {"mu": mu[oid]}) == H.label_of(s, 2000, mu[oid])
        for hz in (4000, 8000):
            ok = o.get(f"code_{hz}") == 0 and o.get("code_2000") == 0
            o[f"log10_rho50_{hz}_over_2000"] = math.log10(o[f"rho50_{hz}"] / o["rho50_2000"]) if ok else None
        l2 = {r["id"]: V2.label(r, 2000, {"mu": mu[oid]}) for r in rs}
        l8 = {r["id"]: V2.label(r, 8000, {"mu": mu[oid]}) for r in rs}
        o["neighbours_regular_near_at_2000"] = int(sum(v == "regular_near" for v in l2.values()))
        o["neighbours_regular_near_at_2000_lost_by_8000"] = int(sum(l2[k] == "regular_near" and l8[k] != "regular_near" for k in l2))
        o["neighbours_not_regular_near_at_2000_regular_near_at_8000"] = int(
            sum(l2[k] != "regular_near" and l8[k] == "regular_near" for k in l2))
        o["labels_at_8000_of_those_lost_between_2000_and_8000"] = dict(collections.Counter(
            l8[k] for k in l2 if l2[k] == "regular_near" and l8[k] != "regular_near"))
        orbits.append(o)
    d8 = [o["log10_rho50_8000_over_2000"] for o in orbits if o["log10_rho50_8000_over_2000"] is not None]
    cpu = sum(r.get("cpu_integrate", 0.0) + r.get("cpu_indicators", 0.0) for r in rows)
    res = {"status": H.BANNER, "rule": " ".join(__doc__.split("\n\n")[1].split()), "horizons": H.HORIZONS_LONG,
           "n_neighbours": H.N_NEIGHBOURS, "jobs": len(todo), "results": len(rows), "frozen_config_sha256": sha,
           "status_counts": dict(collections.Counter(r.get("status") for r in rows)),
           "linear_errors": sum("linear_error" in r for r in rows),
           "labels_at_2000_equal_to_the_2000_period_runs": [int(same), int(n_cmp)],
           "log10_rho50_8000_over_2000": {"values": d8, "median": float(np.median(d8)) if d8 else None,
                                          "most_negative": float(min(d8)) if d8 else None,
                                          "most_positive": float(max(d8)) if d8 else None},
           "orbits": orbits, "cpu_hours": cpu / 3600,
           "cpu_hours_label_linear_part": sum(r.get("cpu_linear", 0.0) for r in rows) / 3600,
           "wall_seconds_this_start": time.time() - t0, "ran_this_start": info["ran"], "workers": w}
    H.write_json(H.OUT / "dev_horizon.json", res)
    print("labels at 2,000 periods equal to the 2,000-period runs: %d of %d" % (same, n_cmp))
    for o in orbits:
        print("%-13s X %.2f  rho_50 at 2,000 / 4,000 / 8,000 periods: %.4g / %.4g / %.4g   log10(8000/2000) %s   lost between 2,000 and 8,000: %d of %d" % (
            o["id"], o["X"], o["rho50_2000"], o["rho50_4000"], o["rho50_8000"],
            "-" if o["log10_rho50_8000_over_2000"] is None else "%+.3f" % o["log10_rho50_8000_over_2000"],
            o["neighbours_regular_near_at_2000_lost_by_8000"], o["neighbours_regular_near_at_2000"]))
    print("CPU hours %.2f, wall %.0f s" % (cpu / 3600, time.time() - t0))
    if info["failed_ids"]:
        raise SystemExit("some jobs failed; start the same command again")


if __name__ == "__main__":
    main()
