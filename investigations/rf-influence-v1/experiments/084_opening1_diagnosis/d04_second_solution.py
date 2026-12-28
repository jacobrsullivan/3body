"""EXPLORATORY (post hoc). Question 2, second part: is there a second periodic solution next to a
weakly linearly unstable orbit whose stability index is just below -2?

For an orbit with a multiplier just below -1 the reading "weakly unstable member inside a regular
region" predicts a period-doubled companion: a periodic orbit of about twice the period, at the
same masses, energy and angular momentum, a short distance away, and linearly stable. It is
searched as a fixed point of P o P that is not a fixed point of P, P being the exact reduced
return map of rfi.normal_form (ReducedMap: energy, angular momentum, time shift and rotation
removed; 4 dimensions). Starts: on the plane of the two eigenvectors of DP(0) of the pair near -1,
at ten radii (1e-5.5 to 1e-1 in section coordinates) and eight directions; scipy.optimize.root
(hybr). A root is kept only if its residual is below 1e-7 of its distance from the orbit: near the
orbit P o P - id is nearly singular along the weakly unstable direction, so the root finder can
stop at a point that is the orbit itself to within its tolerance (a first run of this script kept
such points, at distances of 1e-7 and with 4 times the orbit's own margin; they are rejected now
and counted). Stability of a solution: the
4 x 4 derivative of P o P there by central differences (two step sizes) and
rfi.normal_form.linear_data (the frozen margin formula).

Orbits: seeded choice (seed 20261226) among sampled linearly unstable orbits with an index below
-2 in strata un1, un2, un3: with Y = 1 when the departure bound is off, and with Y = 0, for
contrast. Workers: 2. `--tables-only` rebuilds the table from the stored results. Writes results/084_opening1_diagnosis/q2_second_solution.json and .md.
"""
import json
import math
import multiprocessing as mp
import sys
import time

import numpy as np
from scipy import optimize

import diag_lib as dl
from rfi import neighbourhood as nb
from rfi import normal_form as nf

RADII = np.logspace(-5.5, -1.0, 10)
ANGLES = np.arange(8) * math.pi / 8


def jac_fd(f, s, h):
    J = np.zeros((4, 4))
    for i in range(4):
        e = np.zeros(4)
        e[i] = h
        J[:, i] = (f(s + e) - f(s - e)) / (2 * h)
    return J


def work(p):
    orb = p["orb"]
    t0 = time.process_time()
    out = {"id": orb["id"], "margin": p["margin"], "Y_off": p["Y_off"], "stratum": p["stratum"]}
    try:
        masses = np.asarray(orb["masses"], float)
        x0 = nf.to_reduced(np.asarray(orb["state0"], float), masses)
        fr = nf.Frame(x0, masses)
        P = nf.ReducedMap(fr, orb["period"], orb["relative_rotation"])
        g = nb.metric_diagonal(masses, 2, orb["ell"], orb["u"])
        base = nf.from_reduced(x0, masses)

        def P2(s):
            return P(P(s))

        def o3(s):
            return nb.norm(nf.from_reduced(fr.slice_point(s), masses) - base, g)
        out["closure_P0"] = float(np.abs(P(np.zeros(4))).max())
        J1 = jac_fd(P, np.zeros(4), 1e-6)
        ld = nf.linear_data(J1)
        out["DP0"] = {"rho": ld["rho"], "margin": ld["margin"], "margin_of_labeller_A": p["margin"]}
        ev, vec = np.linalg.eig(J1)
        neg = [i for i in range(4) if abs(ev[i].imag) < 1e-6 and ev[i].real < 0]
        if len(neg) != 2:
            out["status"] = "no real negative pair"
            return out
        e1, e2 = (np.real(vec[:, i]) for i in neg)
        e1, e2 = e1 / np.linalg.norm(e1), e2 / np.linalg.norm(e2)
        # scale of s against the O3 norm, for reporting
        out["o3_per_unit_s"] = [float(o3(1e-6 * e) / 1e-6) for e in (e1, e2)]
        sols = []
        n_try = n_conv = n_spurious = 0
        for r in RADII:
            for a in ANGLES:
                s0 = r * (math.cos(a) * e1 + math.sin(a) * e2)
                n_try += 1
                try:
                    res = optimize.root(lambda s: P2(s) - s, s0, method="hybr", options={"xtol": 1e-13, "maxfev": 200})
                except Exception:  # noqa: BLE001
                    continue
                s = res.x
                f = float(np.abs(P2(s) - s).max())
                if f > 1e-10:
                    continue
                n_conv += 1
                d1 = float(np.abs(P(s) - s).max())
                if np.linalg.norm(s) < 1e-8 or d1 < 1e-7:
                    continue                      # the orbit itself, or another fixed point of P
                if f > 1e-7 * np.linalg.norm(s):
                    n_spurious += 1               # the orbit itself to within the solver's tolerance
                    continue
                # one representative per period-2 orbit: s and P(s) are the same orbit
                ps = P(s)
                if any(min(np.linalg.norm(s - q["s"]), np.linalg.norm(ps - q["s"])) < 1e-7 * (1 + np.linalg.norm(s)) for q in sols):
                    continue
                sols.append({"s": s, "residual": f, "P_minus_s": d1})
        out["starts"], out["converged_to_a_fixed_point_of_PP"] = n_try, n_conv
        out["rejected_as_the_orbit_itself"] = n_spurious
        found = []
        for q in sols:
            s = q["s"]
            hs = 1e-6
            Ja, Jb = jac_fd(P2, s, hs), jac_fd(P2, s, 3 * hs)
            la, lb = nf.linear_data(Ja), nf.linear_data(Jb)
            _, t1, _ = nf.land(fr, fr.slice_point(s), orb["period"], orb["relative_rotation"])
            _, t2, _ = nf.land(fr, fr.slice_point(P(s)), orb["period"], orb["relative_rotation"])
            found.append({"s": s.tolist(), "residual": q["residual"], "distance_o3": float(o3(s)),
                          "distance_o3_other_point": float(o3(P(s))), "P_minus_s": q["P_minus_s"],
                          "period": float(t1 + t2), "period_over_2T": float((t1 + t2) / (2 * orb["period"])),
                          "margin": la["margin"], "margin_step_x3": lb["margin"], "rho": la["rho"],
                          "linearly_stable_by_margin_sign": bool(la["margin"] > 0 and lb["margin"] > 0),
                          "det_minus_1": float(np.linalg.det(Ja) - 1.0)})
        out["period_doubled_solutions"] = found
        out["status"] = "ok"
    except Exception as exc:  # noqa: BLE001
        out["status"] = "error"
        out["error"] = repr(exc)[:300]
    out["cpu_seconds"] = time.process_time() - t0
    return out


def tables(res, by):
    """Markdown table and summary counts from the stored results. A root whose return time is not
    within 5 % of 2T is not a period-doubled companion (one such root was met: a far point where
    the landing iteration ran back to the start) and is listed as invalid."""
    rows = []
    summ = {"Y1": {"n": 0, "stable_companion": 0, "companion_any": 0}, "Y0": {"n": 0, "stable_companion": 0, "companion_any": 0}}
    for r in res:
        o = by[r["id"]]
        sols = r.get("period_doubled_solutions", [])
        valid = [q for q in sols if abs(q["period_over_2T"] - 1.0) < 0.05]
        key = "Y1" if r["Y_off"] == 1 else "Y0"
        summ[key]["n"] += 1
        summ[key]["companion_any"] += bool(valid)
        summ[key]["stable_companion"] += any(q["linearly_stable_by_margin_sign"] for q in valid)
        base = [dl.short(r["id"]), r["stratum"], dl.fmt(r["margin"], 3), r["Y_off"],
                " ".join("%.2f" % x for x in o["o3"]["departure_off"]["share"][:6]),
                dl.fmt((r.get("DP0") or {}).get("margin"), 3),
                f"{r.get('converged_to_a_fixed_point_of_PP', 0)} of {r.get('starts', 0)}",
                r.get("rejected_as_the_orbit_itself", 0)]
        if not sols:
            rows.append(base + ["none found", "-", "-", "-", "-"])
        for q in sols:
            ok = q in valid
            rows.append(base + [dl.fmt(q["distance_o3"], 3) + " / " + dl.fmt(q["distance_o3_other_point"], 3),
                                "%.6f" % q["period_over_2T"] + ("" if ok else " (INVALID: not a companion)"),
                                dl.fmt(q["margin"], 3) + " / " + dl.fmt(q["margin_step_x3"], 3),
                                ("yes" if q["linearly_stable_by_margin_sign"] else "no") if ok else "-", dl.fmt(q["residual"], 2)])
    md = ["# Question 2, period-doubled companions (EXPLORATORY, post hoc; written by d04_second_solution.py)\n",
          dl.md_table(["orbit", "stratum", "margin (labeller A)", "Y, bound off", "share, bound off, rho = 1e-5 ... 3e-3",
                       "margin of DP(0) by finite differences (check)", "starts that reached a fixed point of P o P",
                       "roots rejected as the orbit itself",
                       "O3 distance of the companion's two section points from the orbit", "its period / 2T",
                       "its margin (two step sizes)", "linearly stable by the sign of the margin", "residual"], rows),
          "\nSummary: " + json.dumps(summ) + "\n"]
    # companion distance against the size at which the neighbours' excursion saturates (d03)
    q2 = dl.OUT / "q2_summary.json"
    if q2.exists():
        sat = {r["id"]: r["saturation_as_rho"] for r in json.loads(q2.read_text())["orbits"]}
        pairs = []
        for r in res:
            valid = [q for q in r.get("period_doubled_solutions", []) if abs(q["period_over_2T"] - 1.0) < 0.05]
            if valid and sat.get(r["id"]):
                pairs.append((dl.short(r["id"]), valid[0]["distance_o3"], sat[r["id"]]))
        if len(pairs) >= 4:
            from scipy import stats
            a = np.array([[p[1], p[2]] for p in pairs])
            summ["saturation_against_companion_distance"] = {
                "n": len(pairs), "spearman": float(stats.spearmanr(a[:, 0], a[:, 1]).statistic),
                "ratio_saturation_over_distance_median_min_max": [float(np.median(a[:, 1] / a[:, 0])), float((a[:, 1] / a[:, 0]).min()),
                                                                  float((a[:, 1] / a[:, 0]).max())]}
            md.append("\nSaturation size of the neighbours' excursion (as an O3 distance, d03) against the companion's distance:\n")
            md.append(dl.md_table(["orbit", "companion distance (O3)", "saturation size (O3)", "ratio"],
                                  [[p[0], dl.fmt(p[1], 3), dl.fmt(p[2], 3), "%.2f" % (p[2] / p[1])] for p in pairs]))
            md.append("\n" + json.dumps(summ["saturation_against_companion_distance"]) + "\n")
    return "\n".join(md), summ


def main():
    T = dl.load_table()
    by = {o["id"]: o for o in T}
    if sys.argv[1:] == ["--tables-only"]:
        stored = json.loads((dl.OUT / "q2_second_solution.json").read_text())
        md, summ = tables(stored["orbits"], by)
        stored["summary"] = summ
        dl.write_json(dl.OUT / "q2_second_solution.json", stored)
        (dl.OUT / "q2_second_solution.md").write_text(md)
        print(md)
        return
    prep = {r["id"]: r for r in dl.read_jsonl(dl.RUN / "prep.jsonl")}
    rng = np.random.default_rng(dl.SEED)
    chosen = []
    for s, n1, n0 in (("un1", 4, 3), ("un2", 5, 5), ("un3", 3, 3)):
        for yv, n in ((1, n1), (0, n0)):
            pool = sorted(o["id"] for o in T if o["stratum"] == s and o["o3"]["departure_off"]["Y"] == yv
                          and min(r[0] for r in o["stab_index"]) < -2 and max(r[0] for r in o["stab_index"]) <= 2
                          and all(abs(r[1]) < 1e-12 for r in o["stab_index"]))
            pick = list(rng.choice(pool, size=min(n, len(pool)), replace=False))
            chosen += pick
    items = [{"orb": prep[i]["orb"], "margin": by[i]["margin"], "Y_off": by[i]["o3"]["departure_off"]["Y"],
              "stratum": by[i]["stratum"]} for i in chosen]
    t0 = time.time()
    with mp.Pool(2) as pool:
        res = []
        for r in pool.imap(work, items, chunksize=1):
            res.append(r)
            print(dl.short(r["id"]), r["stratum"], "Y_off", r["Y_off"], r["status"], "solutions",
                  len(r.get("period_doubled_solutions", [])), round(r.get("cpu_seconds", 0)), "s", flush=True)
    md, summ = tables(res, by)
    dl.write_json(dl.OUT / "q2_second_solution.json", {"seed": dl.SEED, "wall_seconds": time.time() - t0, "summary": summ,
                                                      "orbits": res})
    (dl.OUT / "q2_second_solution.md").write_text(md)
    print(md)


if __name__ == "__main__":
    main()
