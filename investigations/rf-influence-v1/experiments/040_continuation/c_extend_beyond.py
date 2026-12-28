"""(2c) Continue roadmap_case2 beyond the catalogue's mass range, as far as the family exists.

Usage:  .env/bin/python experiments/040_continuation/c_extend_beyond.py [direction_id ...]

Each direction starts from a catalogue orbit on the edge of the catalogue's coverage and moves
along a straight line in the (m1, m2) plane (m3 = 1) by pseudo-arclength continuation. The run
stops when
  * the branch reaches a point where the two collinear instants of the period coincide
    ("period-halving point": the orbit is two traversals of an orbit of period T/2); beyond it
    the branch only retraces the same orbits in their second representation;
  * the smallest mutual distance falls below 1e-3 or the corrector fails (approach to collision);
  * the period exceeds T_MAX; or the mass target (a mass reaching 1e-6) is reached.
Folds, stability changes and the period-halving point are then located by root finding
(rfi.continuation.locate_root).
Outputs: results/040_continuation/extend_<id>.jsonl (every accepted orbit),
extend_summary.json (events and end points), second_representation_check.json.
"""
import json
import sys

import numpy as np

import common
from rfi import continuation as co
from rfi import jobs

T_MAX = 2000.0
S2 = 1.0 / np.sqrt(2.0)
DIRECTIONS = [
    # id, seed (m1_m2 strings of the catalogue row), direction in mass space, lam1, ds_max
    {"id": "m2_up_at_m1_10.9", "seed": "10.9000_12.8000", "dm": [0, 1, 0], "lam1": 1e4, "ds_max": 1.0},
    {"id": "m2_up_at_m1_2.5", "seed": "2.5000_37.9000", "dm": [0, 1, 0], "lam1": 1e4, "ds_max": 2.0},
    {"id": "m1_up_at_m2_3.8", "seed": "27.4000_3.8000", "dm": [1, 0, 0], "lam1": 1e4, "ds_max": 1.0},
    {"id": "diag_up_from_11_11", "seed": "11.0000_11.0000", "dm": [S2, S2, 0], "lam1": 1e4, "ds_max": 1.0},
    {"id": "m2_down_at_m1_10.9", "seed": "10.9000_0.5000", "dm": [0, -1, 0], "lam1": 0.5 - 1e-6, "ds_max": 0.05},
    {"id": "m1_down_at_m2_1.0", "seed": "0.1000_1.0000", "dm": [-1, 0, 0], "lam1": 0.1 - 1e-6, "ds_max": 0.05},
    {"id": "m2_down_at_m1_0.1", "seed": "0.1000_0.1000", "dm": [0, -1, 0], "lam1": 0.1 - 1e-6, "ds_max": 0.02,
     "max_steps": 600},
    {"id": "m1_down_at_m2_20", "seed": "0.9000_20.0000", "dm": [-1, 0, 0], "lam1": 0.9 - 1e-6, "ds_max": 0.05},
]


def _half(pt):
    h = co.half_period_test(pt["state"], pt["masses"], pt["T"], pt["theta"])
    return {"ratio": h["ratio"], "mismatch": h["mismatch"], "k": h["k"]}


def closest_pair(pt, n=4000):
    """Which two bodies come closest during one period of the orbit, and how close."""
    from rfi import dynamics as dyn
    grid = np.linspace(0.0, pt["T"], n + 1)
    S = dyn.propagate(np.array(pt["state"]), pt["masses"], pt["T"], 2, grid=grid, tol=1e-15)
    q = S[:, :6].reshape(-1, 3, 2)
    best = None
    for i, j in ((0, 1), (0, 2), (1, 2)):
        dmin = float(np.min(np.linalg.norm(q[:, i] - q[:, j], axis=1)))
        if best is None or dmin < best[1]:
            best = (f"bodies {i + 1} and {j + 1}", dmin)
    return {"pair": best[0], "distance_on_grid": best[1]}


def work(d):
    recs = {r["id"]: r for r in common.load_dev()}
    seed = recs[f"liliao_large:roadmap_case2:{d['seed']}"]
    y0, theta = co.CollinearProblem.from_record(seed)
    pb = co.CollinearProblem(theta, "half")
    path = co.MassPath(seed["masses"], d["dm"])
    state = {"prev": None}

    def stop(pt):
        pt["half"] = _half(pt)
        prev = state["prev"]
        state["prev"] = pt["half"]["ratio"]
        # the two collinear instants coincide: the scale ratio passes through 1 AND the two
        # states agree (the ratio alone can pass 1 with the bodies in different places)
        if prev is not None and (prev - 1.0) * (pt["half"]["ratio"] - 1.0) < 0 and pt["half"]["mismatch"] < 0.2:
            return "period_halving_point"
        if pt["T"] > T_MAX:
            return "period_exceeds_T_MAX"
        return None

    res = co.continue_path(pb, path, y0, 0.0, d["lam1"], ds=0.02, ds_max=d["ds_max"],
                           max_steps=d.get("max_steps", 1500), stop=stop)
    pts = res["points"]
    pts[0]["half"] = _half(pts[0])
    out_path = common.OUT / f"extend_{d['id']}.jsonl"
    with out_path.open("w") as fh:
        for p in pts:
            q = common.strip_point(p)
            q["half"] = p.get("half")
            fh.write(json.dumps(q) + "\n")

    def tl(sol):
        scales = np.ones(pb.n + 1)
        return co.tangent(pb, path, np.asarray(sol["x"], float), scales)[0][pb.n] * sign_ref[0]

    def stab_at(root):
        s = co.stability(root["sol"]["state"], root["masses"], root["sol"]["T"], theta)
        return {k: s[k] for k in ("a", "b", "rho", "margin", "types", "closure")}

    events = []
    sign_ref = [1.0]
    for e in res["events"]:
        a, b = pts[e["i"]], pts[e["i"] + 1]
        rec = {"type": e["type"], "index": e["i"], "types": e.get("types"),
               "bracket_masses": [a["masses"], b["masses"]]}
        try:
            if e["type"] == "fold":
                sign_ref[0] = 1.0
                # orient the tangent consistently along the secant a -> b
                xa = np.array(a["y"] + [a["lam"]])
                xb = np.array(b["y"] + [b["lam"]])
                ta = co.tangent(pb, path, xa, np.ones(pb.n + 1))[0]
                sec = xb - xa

                def g(sol, ta=ta, sec=sec):
                    t = co.tangent(pb, path, np.asarray(sol["x"], float), np.ones(pb.n + 1))[0]
                    if t @ sec < 0:
                        t = -t
                    return t[pb.n]
                root = co.locate_root(pb, path, a, b, g)
            else:
                name = co.which_crossing(a["stab"], b["stab"])
                rec["crossing"] = name
                if name is None or min(abs(a["stab"]["margin"]), abs(b["stab"]["margin"])) < 1e-9 \
                        and e["type"] == "stability_change" and abs(a["half"]["ratio"] - 1) < 1e-2:
                    rec["note"] = ("margin within 1e-9 of zero next to the period-halving point: the index "
                                   "touches 2 there (tangency), sign changes are round-off")
                    events.append(rec)
                    continue
                root = co.locate_root(pb, path, a, b, lambda sol, name=name: co.index_functions(
                    co.stability(sol["state"], sol["masses"], sol["T"], theta))[name])
            h = co.half_period_test(root["sol"]["state"], root["masses"], root["sol"]["T"], theta)
            rec.update({"masses": root["masses"], "y": root["y"], "g": root["g"], "stab": stab_at(root),
                        "half_ratio": h["ratio"], "half_mismatch": h["mismatch"], "n_evals": root["n_evals"],
                        "bracket_lam": root["bracket_lam"]})
        except Exception as exc:  # noqa: BLE001
            rec["error"] = repr(exc)[:300]
        events.append(rec)
    end = {"status": res["status"], "points": len(pts), "rejections": res["rejections"]}
    if res["status"] == "stopped:period_halving_point":
        a, b = pts[-2], pts[-1]
        try:
            root = co.locate_root(pb, path, a, b,
                                  lambda sol: co.half_period_test(sol["state"], sol["masses"], sol["T"], theta)["ratio"] - 1.0)
            h = co.half_period_test(root["sol"]["state"], root["masses"], root["sol"]["T"], theta)
            x = np.array(root["y"] + [root["lam"]])
            # the orbit of half the period: closure and stability indices over T/2 with rotation
            # theta/2 + k pi (a multiplier pair at -1, index -2, is expected at a period doubling)
            th_half = theta / 2 + h["k"] * np.pi
            sh = co.stability(root["sol"]["state"], root["masses"], root["y"][3] / 2, th_half)
            end["half_period_orbit"] = {"closure": sh["closure"], "rho": sh["rho"], "types": sh["types"],
                                        "rho_squared_minus_2": [r * r - 2 for r in sh["rho"]]}
            end["halving_point"] = {"masses": root["masses"], "y": root["y"], "ratio_minus_1": root["g"],
                                    "mismatch": h["mismatch"], "k": h["k"], "stab": stab_at(root),
                                    "sv_gap": co.tangent(pb, path, x, np.ones(pb.n + 1))[1],
                                    "half_period": root["y"][3] / 2,
                                    "half_rotation": theta / 2 + h["k"] * np.pi}
        except Exception as exc:  # noqa: BLE001
            end["halving_point"] = {"error": repr(exc)[:300]}
    last = pts[-1]
    end["closest_pair_at_last"] = closest_pair(last)
    end["last"] = {"masses": last["masses"], "y": last["y"], "T": last["T"],
                   "margin": last["stab"]["margin"] if last.get("stab") else None,
                   "types": last["stab"]["types"] if last.get("stab") else None,
                   "rho": last["stab"]["rho"] if last.get("stab") else None,
                   "dmin": last["fp"]["dmin"] if last.get("fp") else None,
                   "dmax": last["fp"]["dmax"] if last.get("fp") else None}
    m = np.array([p["masses"][:2] for p in pts])
    mg = np.array([p["stab"]["margin"] for p in pts if p.get("stab")])
    return {"id": d["id"], "seed": d["seed"], "dm": d["dm"], "end": end, "events": events,
            "fingerprints": sorted({p["fp"]["key"] for p in pts if p.get("fp")}),
            "mass_extent": {"m1": [float(m[:, 0].min()), float(m[:, 0].max())],
                            "m2": [float(m[:, 1].min()), float(m[:, 1].max())]},
            "margin_range": [float(mg.min()), float(mg.max())],
            "T_range": [float(min(p["T"] for p in pts)), float(max(p["T"] for p in pts))]}


def second_representation_check(n=40):
    """The same orbit started at its other collinear instant is a second solution of the
    collinear equations at the same masses. Check on n catalogue orbits: Newton residual of
    the constructed second representation, equality of (a, b) and of T |E|^(3/2)."""
    recs = common.load_dev()
    rng = np.random.default_rng(common.SEED + 2)
    rows = []
    for i in sorted(rng.choice(len(recs), n, replace=False).tolist()):
        r = recs[i]
        y0, theta = co.CollinearProblem.from_record(r)
        pb = co.CollinearProblem(theta, "half")
        m = np.asarray(r["masses"], float)
        y1 = np.asarray(co.refine(pb, y0, m)["y"], float)
        z1 = pb.state(y1, m)
        h = co.half_period_test(z1, m, y1[3], theta)
        r2 = co.refine(pb, h["second"], m)
        y2 = np.asarray(r2["y"], float)
        z2 = pb.state(y2, m)
        s1, s2 = co.stability(z1, m, y1[3], theta), co.stability(z2, m, y2[3], theta)
        i1, i2 = co.scale_invariants(z1, m, y1[3]), co.scale_invariants(z2, m, y2[3])
        rows.append({"id": r["id"], "ratio": h["ratio"], "second_initial_residual": r2["history"][0][0],
                     "second_moved_by": float(np.max(np.abs(y2 - np.asarray(h["second"])))),
                     "da": abs(s1["a"] - s2["a"]), "db": abs(s1["b"] - s2["b"]),
                     "d_T_E32_rel": abs(i1["T_E32"] - i2["T_E32"]) / abs(i1["T_E32"]),
                     "d_L_E12_rel": abs(i1["L_E12"] - i2["L_E12"]) / max(abs(i1["L_E12"]), 1e-300),
                     "y_first": y1.tolist(), "y_second": y2.tolist()})
    mx = lambda k: float(max(r[k] for r in rows))  # noqa: E731
    summ = {"n": len(rows), "max_second_initial_residual": mx("second_initial_residual"),
            "max_second_moved_by": mx("second_moved_by"), "max_da": mx("da"), "max_db": mx("db"),
            "max_d_T_E32_rel": mx("d_T_E32_rel"), "max_d_L_E12_rel": mx("d_L_E12_rel"),
            "ratio_range": [float(min(r["ratio"] for r in rows)), float(max(r["ratio"] for r in rows))],
            "rows": rows}
    common.dump(summ, "second_representation_check.json")
    return summ


if __name__ == "__main__":
    want = sys.argv[1:]
    dirs = [d for d in DIRECTIONS if not want or d["id"] in want]
    tmp = common.OUT / "extend_runs.jsonl"
    if not want and tmp.exists():
        tmp.unlink()
    print(jobs.run(work, dirs, tmp, workers=min(common.WORKERS, len(dirs)), chunksize=1))
    rows = {r["id"]: r for r in jobs.read(tmp)}
    common.dump([rows[d["id"]] for d in DIRECTIONS if d["id"] in rows], "extend_summary.json")
    for r in rows.values():
        print("==", r["id"], r["end"]["status"], "points", r["end"]["points"], r["mass_extent"], r["fingerprints"])
        for e in r["events"]:
            if "masses" in e:
                print("   %-16s %s %s at m = (%.6f, %.6f) rho = (%.6f, %.6f) half_ratio %.6f" % (
                    e["type"], e.get("types"), e.get("crossing"), e["masses"][0], e["masses"][1],
                    *e["stab"]["rho"], e["half_ratio"]))
            else:
                print("   ", e)
        print("   end:", {k: v for k, v in r["end"].items() if k not in ("rejections",)})
    if not want:
        s = second_representation_check()
        print({k: v for k, v in s.items() if k != "rows"})
