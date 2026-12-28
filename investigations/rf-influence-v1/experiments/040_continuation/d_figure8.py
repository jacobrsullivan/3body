"""(3) The figure-eight continued in the masses: ends of the linearly stable interval.

Usage:  .env/bin/python experiments/040_continuation/d_figure8.py [sym] [anti] [nomp]

Part "sym": m1 = m2 = 1, m3 varied, period held at T = 6.32591398 (the benchmark convention),
symmetric parametrisation (EightSymmetricProblem). Pseudo-arclength continuation in both
directions; the two ends of the stable interval are located by root finding on the margin in
double precision and again with the corrector and the monodromy matrix in multiprecision
(113 and 200 bits). The upper end is a fold of the family, located independently as the zero
of the m3-component of the tangent.
Part "anti": masses (1 + d, 1 - d, 1), no symmetry assumed (FullStateProblem), two variants:
"theta0" (period held, periodic in the inertial frame, theta = 0) and "L0" (period held, zero
angular momentum, theta free). Root of the margin in double precision and at 113 bits.
Outputs: results/040_continuation/figure8_sym_branch.jsonl, figure8_anti_<variant>_branch.jsonl,
figure8_summary.json.
"""
import json
import math
import sys
import time

import mpmath as mp
import numpy as np

import common
from rfi import catalog
from rfi import continuation as co
from rfi import dynamics as dyn

T8 = 6.32591398

# literature values, with the evidence tags of data/benchmarks/PROVENANCE.md
LIT = {
    "simo_dnu_minus": {"value": -2.32e-5, "tag": "[FT preprint]",
                       "source": "Simo, 'Dynamical properties of the figure eight solution of the "
                                 "three-body problem', preprint of 2 May 2001, section 5 (lower vertex, pitchfork)"},
    "simo_dnu_plus": {"value": 0.77e-5, "tag": "[FT preprint]", "source": "same (fold)"},
    "simo_mass_range": {"value": [0.33330654, 0.33334673], "tag": "[FT preprint]",
                        "source": "same: masses inside the stable region, total mass 1"},
    "benchmark_lower_m3": {"value": 0.999879110, "tag": "[NUM] data/benchmarks/validate.py F",
                           "source": "computed by the benchmark agent, double precision"},
    "benchmark_upper_m3": {"value": 1.000040301, "tag": "[NUM] data/benchmarks/validate.py F",
                           "source": "computed by the benchmark agent (step halving and square-root fit)"},
    "galan_et_al": {"value": None, "tag": "[ABS]",
                    "source": "Galan et al., Phys. Rev. Lett. 88 (2002) 241101: 'stable only in a narrow "
                              "mass interval'; no numbers obtained"},
    "li_li_liao": {"value": 1e-5, "tag": "[FT] of the citing sentence",
                   "source": "Li, Li & Liao, arXiv:2007.10184: 'very narrow (only 10^-5)'"},
}


def dnu_from_ratio(r):
    """Simo's coordinate on the line m1 = m2 (total mass 1): m3 = 1/3 + 2 dnu / sqrt(3)."""
    return (math.sqrt(3.0) / 2.0) * (r / (2.0 + r) - 1.0 / 3.0)


def ratio_from_dnu(dnu):
    m3 = 1.0 / 3.0 + 2.0 * dnu / math.sqrt(3.0)
    return m3 / ((1.0 - m3) / 2.0)


def start_state():
    rec = {r["id"]: r for r in catalog.load("benchmarks")}["bench-figure8-refined"]
    z = dyn.flatten(rec["q0"], rec["v0"])
    zr = dyn.rotation_matrix(-math.atan2(z[1], z[0]), 2) @ z      # q1 on the positive x axis
    return zr, float(rec["period"])


def margin_double(sol):
    return co.stability(sol["state"], sol["masses"], sol["T"], sol["theta"])["margin"]


def make_margin_mp(log):
    def g(sol):
        s = co.stability_mp(sol["state"], sol["masses"], sol["T"], sol["theta"], sol["prec"])
        log.append({"lam": mp.nstr(sol["lam"], 22), "margin": s["margin"], "a": s["a"], "b": s["b"],
                    "closure": s["closure"], "residual": sol["residual"]})
        return s["margin"]
    return g


def branch_dump(points, name):
    with (common.OUT / name).open("w") as fh:
        for p in points:
            fh.write(json.dumps(common.strip_point(p)) + "\n")


def bracket(points, kind="margin"):
    """Index pairs (i, i+1) where the margin changes sign."""
    return [i for i in range(len(points) - 1)
            if (points[i]["stab"]["margin"] > 0) != (points[i + 1]["stab"]["margin"] > 0)]


def root_report(problem, path, a, b, precs, t0):
    out = {}
    r = co.locate_root(problem, path, a, b, margin_double)
    st = co.stability(r["sol"]["state"], r["masses"], r["sol"]["T"], r["sol"]["theta"])
    out["double"] = {"lam": r["lam"], "masses": r["masses"], "y": r["y"], "margin_at_root": r["g"],
                     "n_evals": r["n_evals"], "bracket_lam": r["bracket_lam"],
                     "rho": st["rho"], "a": st["a"], "b": st["b"],
                     "T": r["sol"]["T"], "theta": r["sol"]["theta"]}
    print("   double: lam = %.15g  margin %.2e  rho = %s  (%d evaluations, %.0f s)" % (
        r["lam"], r["g"], st["rho"], r["n_evals"], time.time() - t0), flush=True)
    for prec in precs:
        log = []
        rm = co.locate_root(problem, path, a, b, make_margin_mp(log), prec=prec, xtol=1e-15)
        out[f"mp{prec}"] = {"lam": rm["lam"], "lam_str": rm["lam_str"], "masses": rm["masses"],
                            "margin_at_root": rm["g"], "n_evals": rm["n_evals"],
                            "bracket_lam": rm["bracket_lam"], "evaluations": log}
        print("   %d bits: lam = %s  margin %.2e  (%d evaluations, %.0f s)" % (
            prec, rm["lam_str"], rm["g"], rm["n_evals"], time.time() - t0), flush=True)
    return out


def part_sym(precs):
    t0 = time.time()
    zr, T = start_state()
    pb = co.EightSymmetricProblem(T)
    path = co.MassPath([1.0, 1.0, 1.0], [0.0, 0.0, 1.0])
    y0 = [zr[0], zr[6], zr[7]]
    res = {"T": T, "start_y": None}
    r0 = co.refine(pb, y0, [1.0, 1.0, 1.0])
    y0 = [float(v) for v in r0["y"]]
    res["start_y"] = y0
    res["start_stability"] = co.stability(pb.state(y0, [1, 1, 1]), [1, 1, 1], T, 0.0)
    # downwards: natural end at m3 = 1 - 3e-4
    down = co.continue_path(pb, path, y0, 0.0, -3.0e-4, ds=2e-5, ds_max=1.5e-4, max_steps=400)
    # upwards: through the fold, stop when m3 has come back below 1 - 5e-5
    seen_fold = {"v": False}

    def stop(pt):
        if pt["t_lam"] < 0:
            seen_fold["v"] = True
        return "returned" if seen_fold["v"] and pt["lam"] < -5e-5 else None
    up = co.continue_path(pb, path, y0, 0.0, 1.0, ds=2e-5, ds_max=1.5e-4, max_steps=400, stop=stop)
    branch = list(reversed(down["points"])) + up["points"][1:]
    branch_dump(branch, "figure8_sym_branch.jsonl")
    res["down"] = {"status": down["status"], "points": len(down["points"]), "events": down["events"],
                   "rejections": down["rejections"]}
    res["up"] = {"status": up["status"], "points": len(up["points"]), "events": up["events"],
                 "rejections": up["rejections"]}
    res["fingerprints"] = sorted({p["fp"]["key"] for p in branch})
    print("sym: down", res["down"], "up", res["up"], "%.0f s" % (time.time() - t0), flush=True)

    # lower end
    i = bracket(down["points"])[0]
    a, b = down["points"][i], down["points"][i + 1]
    print(" lower end between m3 = %.9f and %.9f" % (a["masses"][2], b["masses"][2]), flush=True)
    lo = root_report(pb, path, a, b, precs, t0)
    lo["t_lam_at_bracket"] = [a["t_lam"], b["t_lam"]]
    lo["types"] = [a["stab"]["types"], b["stab"]["types"]]
    lo["rho_bracket"] = [a["stab"]["rho"], b["stab"]["rho"]]
    # symmetry-breaking test: smallest singular value of the unrestricted (full-state) Jacobian
    # along the symmetric branch near the lower end
    sb = []
    m3_lo = 1.0 + lo["double"]["lam"]
    for dl in (-4e-5, -2e-5, -1e-5, -5e-6, 5e-6, 1e-5, 2e-5, 4e-5):
        lam = lo["double"]["lam"] + dl
        rr = co.solve(pb, path, list(lo["double"]["y"]) + [lam])
        m = path.masses(lam)
        z = pb.state(rr["x"][:3], m)
        fs = co.FullStateProblem((("T", T), ("theta", 0.0)), z, m)
        F, Jy, _ = fs.eval(list(z) + [T, 0.0], m)
        sv = np.linalg.svd(Jy, compute_uv=False)
        Fs, Jys, _ = pb.eval(rr["x"][:3], m)
        svs = np.linalg.svd(Jys, compute_uv=False)
        sb.append({"m3_minus_root": dl, "full_sigma_min": float(sv[-1]), "full_sigma_next": float(sv[-2]),
                   "full_residual": float(np.max(np.abs(F))), "symmetric_sigma_min": float(svs[-1])})
    lo["symmetry_breaking_test"] = sb
    res["lower_end"] = lo

    # upper end: margin root across the fold, and the fold itself
    i = bracket(up["points"])[0]
    a, b = up["points"][i], up["points"][i + 1]
    print(" upper end between m3 = %.12f and %.12f (t_lam %.3f, %.3f)" % (
        a["masses"][2], b["masses"][2], a["t_lam"], b["t_lam"]), flush=True)
    hi = root_report(pb, path, a, b, precs, t0)
    hi["t_lam_at_bracket"] = [a["t_lam"], b["t_lam"]]
    hi["types"] = [a["stab"]["types"], b["stab"]["types"]]
    hi["rho_bracket"] = [a["stab"]["rho"], b["stab"]["rho"]]
    jf = [k for k in range(len(up["points"]) - 1) if up["points"][k]["t_lam"] * up["points"][k + 1]["t_lam"] < 0][0]
    fa, fb = up["points"][jf], up["points"][jf + 1]
    sec = np.array(fb["y"] + [fb["lam"]]) - np.array(fa["y"] + [fa["lam"]])

    def g_fold(sol):
        t = co.tangent(pb, path, np.asarray(sol["x"], float), np.ones(4))[0]
        return (t if t @ sec > 0 else -t)[3]
    rf = co.locate_root(pb, path, fa, fb, g_fold)
    stf = co.stability(rf["sol"]["state"], rf["masses"], T, 0.0)
    hi["fold_by_tangent"] = {"lam": rf["lam"], "masses": rf["masses"], "t_lam": rf["g"], "y": rf["y"],
                             "margin_at_fold": stf["margin"], "rho": stf["rho"]}
    print("   fold (zero of the tangent's m3 component): lam = %.15g, margin there %.2e" % (rf["lam"], stf["margin"]), flush=True)
    res["upper_end"] = hi
    # the second orbit met at m3 = 1 on the returning branch
    back = [p for p in up["points"] if p["t_lam"] < 0]
    k = int(np.argmin([abs(p["lam"]) for p in back]))
    res["returning_branch_near_m3_1"] = common.strip_point(back[k])

    # comparison table
    cmp_ = {}
    for name, end, lit_dnu, bench in (("lower", lo, LIT["simo_dnu_minus"], LIT["benchmark_lower_m3"]),
                                      ("upper", hi, LIT["simo_dnu_plus"], LIT["benchmark_upper_m3"])):
        m3d = 1.0 + end["double"]["lam"]
        row = {"m3_double": m3d, "dnu_double": dnu_from_ratio(m3d),
               "simo_dnu": lit_dnu["value"], "simo_m3_converted": ratio_from_dnu(lit_dnu["value"]),
               "simo_tag": lit_dnu["tag"], "benchmark_m3": bench["value"], "benchmark_tag": bench["tag"],
               "diff_dnu_vs_simo": dnu_from_ratio(m3d) - lit_dnu["value"],
               "diff_m3_vs_benchmark": m3d - bench["value"]}
        for prec in precs:
            with mp.workprec(prec):
                lam_mp = mp.mpf(end[f"mp{prec}"]["lam_str"])
                row[f"m3_mp{prec}"] = mp.nstr(1 + lam_mp, 20)
                row[f"mp{prec}_minus_double"] = float(lam_mp - mp.mpf(end["double"]["lam"]))
        cmp_[name] = row
    res["comparison"] = cmp_
    res["seconds"] = time.time() - t0
    return res


def part_anti(precs, variants=("theta0", "L0")):
    t0 = time.time()
    zr, T = start_state()
    out = {}
    for variant in variants:
        cons = (("T", T), ("theta", 0.0)) if variant == "theta0" else (("T", T), ("L", 0.0))
        m0 = [1.0, 1.0, 1.0]
        fs = co.FullStateProblem(cons, zr, m0)
        y0 = [float(v) for v in co.refine(fs, list(zr) + [T, 0.0], m0)["y"]]
        res = {"constraints": [list(c) for c in cons]}
        for sign in (+1, -1):
            fs = co.FullStateProblem(cons, y0[:12], m0)
            path = co.MassPath(m0, [sign * 1.0, -sign * 1.0, 0.0])
            seen = {"fold": False}

            def stop(pt, seen=seen):
                if pt["t_lam"] < 0:
                    seen["fold"] = True
                if seen["fold"] and pt["lam"] < 0.5 * max(q for q in lam_hist):
                    return "returned"
                return "margin_negative" if pt["stab"]["margin"] < -3e-3 else None
            lam_hist = [0.0]

            def stop2(pt, stop=stop, lam_hist=lam_hist):
                lam_hist.append(pt["lam"])
                return stop(pt)
            br = co.continue_path(fs, path, y0, 0.0, 1.0, ds=2e-5, ds_max=1.5e-4, max_steps=400, stop=stop2)
            tag = "plus" if sign > 0 else "minus"
            branch_dump(br["points"], f"figure8_anti_{variant}_{tag}_branch.jsonl")
            pts = br["points"]
            r = {"status": br["status"], "points": len(pts), "events": br["events"],
                 "rejections": br["rejections"], "fingerprints": sorted({p["fp"]["key"] for p in pts}),
                 "theta_range": [min(p["theta"] for p in pts), max(p["theta"] for p in pts)],
                 "L_range": [min(co.scale_invariants(p["state"], p["masses"], p["T"])["L"] for p in pts),
                             max(co.scale_invariants(p["state"], p["masses"], p["T"])["L"] for p in pts)],
                 "max_lam": max(p["lam"] for p in pts)}
            print("anti", variant, tag, {k: r[k] for k in ("status", "points", "events", "max_lam")},
                  "%.0f s" % (time.time() - t0), flush=True)
            idx = bracket(pts)
            if idx:
                a, b = pts[idx[0]], pts[idx[0] + 1]
                # re-anchor the gauge rows at the first bracket point, as the continuation did
                fs.reanchor(np.array(a["y"]), a["masses"])
                rr = root_report(fs, path, a, b, precs if sign > 0 else (), t0)
                rr["t_lam_at_bracket"] = [a["t_lam"], b["t_lam"]]
                rr["types"] = [a["stab"]["types"], b["stab"]["types"]]
                rr["rho_bracket"] = [a["stab"]["rho"], b["stab"]["rho"]]
                d = rr["double"]["lam"]
                rr["delta"] = d
                rr["masses_total_1"] = [(1 + sign * d) / 3, (1 - sign * d) / 3, 1 / 3]
                rr["theta_at_root"] = rr["double"]["theta"]
                rr["L_at_root"] = co.scale_invariants(np.array(rr["double"]["y"][:12]), rr["double"]["masses"], T)["L"]
                r["margin_root"] = rr
            res[tag] = r
        out[variant] = res
    out["seconds"] = time.time() - t0
    return out


if __name__ == "__main__":
    args = sys.argv[1:]
    precs = () if "nomp" in args else (113, 200)
    parts = [a for a in args if a in ("sym", "anti")] or ["sym", "anti"]
    summary_path = common.OUT / "figure8_summary.json"
    summary = json.loads(summary_path.read_text()) if summary_path.exists() else {}
    summary["literature"] = LIT
    if "sym" in parts:
        summary["sym"] = part_sym(precs)
        common.dump(summary, "figure8_summary.json")
    if "anti" in parts:
        summary["anti"] = part_anti((113,) if precs else ())
        common.dump(summary, "figure8_summary.json")
    print(json.dumps(summary.get("sym", {}).get("comparison"), indent=1))
