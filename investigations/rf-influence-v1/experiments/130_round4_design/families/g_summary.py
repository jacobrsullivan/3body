"""Round 4 design, scout "families": tables of the feasibility probes.
Reads results/130_round4_design/families/probe_<construction>.jsonl and probe_log.jsonl; writes
probe_tables.md, probe_summary.json and probe_orbits.csv there. Computes nothing on an orbit.

    PYTHONDONTWRITEBYTECODE=1 .env/bin/python -B experiments/130_round4_design/families/g_summary.py
"""
from __future__ import annotations

import csv
import json
import math

import numpy as np

import f_lib as F

NAMES = {"pmr": "planetary-type prograde mean-motion resonant orbits",
         "coq": "co-orbital orbits of the quasi-satellite type",
         "chs": "co-orbital horseshoe orbits",
         "ehp": "eccentric hierarchical prograde orbits, comparable masses",
         "dsr": "direct search from random symmetric starting states"}
ORDER = ["pmr", "coq", "chs", "ehp", "dsr"]
NEIGHBOUR_CPU_PER_STEP = 0.56 / 25.0     # CPU s per (integration step per period) of one 2,000-period neighbour run:
#                                          hier114 measured 0.56 s at 15 to 36 steps per period (experiments/114, README 6)


def spearman(a, b):
    a, b = np.asarray(a, float), np.asarray(b, float)
    if len(a) < 4:
        return None
    ra, rb = np.argsort(np.argsort(a)), np.argsort(np.argsort(b))
    return float(np.corrcoef(ra, rb)[0, 1])


def kind_of(r):
    """Words for what the orbit is, from f_lib.describe (winding numbers and distances)."""
    d = r["describe"]
    circ = d["hierarchical"] and d["inner_separation_max_over_min"] < 1.2 and d["outer_distance_max_over_min"] < 1.2
    return {"close_pair": d["close_pair"], "hierarchical": d["hierarchical"], "prograde": d["prograde"],
            "inner_turns": d["inner_turns"], "outer_turns": d["outer_turns"],
            "inner_sep_ratio": d["inner_separation_max_over_min"], "outer_dist_ratio": d["outer_distance_max_over_min"],
            "nearly_circular_hierarchy": bool(circ)}


def why_out(sc):
    if not sc.get("linearly_stable"):
        return "linearly unstable" if sc.get("verdict") == "unstable" else str(sc.get("verdict"))
    if sc.get("in_scope"):
        return ""
    why = []
    if not sc.get("twist_ok"):
        why.append("twist status " + str(sc.get("twist_status")))
    if sc.get("on_a_line"):
        why.append("on a line")
    if sc.get("away_from_0_and_half") is False:
        why.append("angle within 0.003 of 0 or 1/2")
    if sc.get("enough_turns") is False:
        why.append("fewer than 20 turns")
    return "; ".join(why)


def param_text(name, d):
    if name in ("pmr", "coq"):
        s = "%d:%d, m_in %.5f, m_out %.5f, eps_in %+.4f, side %+d" % (d["p"], d["q"], d["m_in"], d["m_out"], d["eps_in"], d["side"])
        return s + (", sign_out %+d" % d["sign_out"] if "sign_out" in d else "")
    if name == "ehp":
        return "%d:%d, q_in %.4f, q_out %.4f, eps_in %+.4f, side %+d, sign_out %+d" % (
            d["p"], d["q"], d["q_in"], d["q_out"], d["eps_in"], d["side"], d["sign_out"])
    if name == "chs":
        return "mu_in %.3e, mu_out %.3e, c %.4f (delta %.5f)" % (d["mu_in"], d["mu_out"], d["c"], d["delta"])
    return "draw %d, masses (%.4f, %.4f, %.4f), r_out %.4f, eps_in %+.3f, eps_out %+.3f, side %+d, sense %+d" % (
        d["draw"], *d["masses"], d["r_out"], d["eps_in"], d["eps_out"], d["side"], d["sense"])


def main():
    md, summ, csv_rows = [], {}, []
    for name in ORDER:
        rows = F.read_jsonl(F.OUT / ("probe_%s.jsonl" % name))
        if not rows:
            continue
        built = [r for r in rows if r.get("built")]
        closed = [r for r in built if r.get("closed")]
        blind = [r for r in closed if (r.get("blind") or {}).get("status") == "ok"]
        blind_err = [r for r in closed if r.get("blind") and r["blind"].get("status") != "ok"]
        st = [r for r in blind if r["blind"]["verdict"] == "stable"]
        un = [r for r in blind if r["blind"]["verdict"] == "unstable"]
        und = [r for r in blind if r["blind"]["verdict"] not in ("stable", "unstable")]
        ins = [r for r in st if r["blind"]["scope"]["in_scope"]]
        n = len(rows)
        s = {"construction": NAMES[name], "draws": n, "built": len(built), "not_built": n - len(built),
             "built_with_closure_above_1e-12": len(built) - len(closed), "closed": len(closed),
             "failure_rate_of_generation": (n - len(closed)) / n,
             "blind_rows": len(blind), "blind_errors": len(blind_err),
             "linearly_stable": len(st), "linearly_unstable": len(un), "undecided": len(und),
             "in_scope": len(ins), "stable_out_of_scope": len(st) - len(ins),
             "share_linearly_stable_of_closed": len(st) / max(1, len(blind)),
             "share_in_scope_of_closed": len(ins) / max(1, len(blind)),
             "share_in_scope_of_draws": len(ins) / n,
             "out_of_scope_reasons": {}, "twist_status_of_stable": {}}
        for r in st:
            w = why_out(r["blind"]["scope"])
            if w:
                s["out_of_scope_reasons"][w] = s["out_of_scope_reasons"].get(w, 0) + 1
            k = str(r["blind"]["twist_status"])
            s["twist_status_of_stable"][k] = s["twist_status_of_stable"].get(k, 0) + 1
        cb = [r.get("cpu_build", 0.0) for r in rows]
        cbl = [r["blind"]["cpu_blind"] for r in blind]
        s["cpu_build_per_draw_s"] = {"median": float(np.median(cb)), "max": float(np.max(cb)), "sum": float(np.sum(cb))}
        if cbl:
            s["cpu_blind_per_orbit_s"] = {"median": float(np.median(cbl)), "max": float(np.max(cbl)), "sum": float(np.sum(cbl))}
        s["closure_of_closed"] = {"median": float(np.median([r["closure"] for r in closed])),
                                  "max": float(np.max([r["closure"] for r in closed]))} if closed else None
        if ins:
            om1 = [min(r["blind"]["omega"]) for r in ins]
            om2 = [max(r["blind"]["omega"]) for r in ins]
            spp = [r["blind"]["steps_per_period"] for r in ins]
            s["in_scope_orbits"] = {
                "slow_angle_range": [float(min(om1)), float(max(om1))], "fast_angle_range": [float(min(om2)), float(max(om2))],
                "slow_angle_median": float(np.median(om1)),
                "turns_of_slow_angle_in_2000_periods_range": [2000 * float(min(om1)), 2000 * float(max(om1))],
                "krein_signs": {str(k): int(sum(1 for r in ins if tuple(r["blind"]["sigma"]) == k))
                                for k in sorted({tuple(r["blind"]["sigma"]) for r in ins})},
                "K": {str(k): int(sum(1 for r in ins if r["blind"].get("K") == k)) for k in sorted({r["blind"].get("K") for r in ins})},
                "steps_per_period_range": [float(min(spp)), float(max(spp))], "steps_per_period_median": float(np.median(spp)),
                "d_min_over_r_max_range": [float(min(r["blind"]["d_min_over_r_max"] for r in ins)),
                                           float(max(r["blind"]["d_min_over_r_max"] for r in ins))],
                "nearly_circular_hierarchy_or_K_above_1": int(sum(1 for r in ins if kind_of(r)["nearly_circular_hierarchy"]
                                                                   or (r["blind"].get("K") or 1) > 1)),
                "estimated_cpu_s_of_one_neighbour_run_of_2000_periods_median": float(np.median(spp)) * NEIGHBOUR_CPU_PER_STEP,
            }
            # does one known parameter govern the linear quantities? (rank correlations; linear quantities only)
            par = {}
            for key in ("m_in", "m_out", "eps_in", "q_in", "q_out", "mu_in", "mu_out", "c"):
                vals = [r["draw"].get(key) for r in ins]
                if all(v is not None for v in vals) and len(set(vals)) > 3:
                    par[key] = {"rank_corr_with_slow_angle": spearman(vals, om1), "rank_corr_with_fast_angle": spearman(vals, om2)}
            if name in ("pmr", "coq", "chs"):
                key = ("m_in", "m_out") if name != "chs" else ("mu_in", "mu_out")
                vals = [r["draw"][key[0]] + r["draw"][key[1]] for r in ins]
                par["sum of the two light masses"] = {"rank_corr_with_slow_angle": spearman(vals, om1),
                                                      "rank_corr_with_fast_angle": spearman(vals, om2)}
            if name in ("pmr", "coq", "ehp"):
                vals = [abs(r["draw"]["eps_in"]) for r in ins]
                par["abs(eps_in)"] = {"rank_corr_with_slow_angle": spearman(vals, om1), "rank_corr_with_fast_angle": spearman(vals, om2)}
            s["rank_correlations_in_scope"] = par
        if st and name in ("pmr", "coq", "ehp"):
            s["rank_corr_abs_eps_in_with_slow_angle_all_linearly_stable"] = spearman(
                [abs(r["draw"]["eps_in"]) for r in st], [min(r["blind"]["omega"]) for r in st])
            s["rank_corr_mass_sum_with_slow_angle_all_linearly_stable"] = spearman(
                [r["draw"]["m_in"] + r["draw"]["m_out"] for r in st], [min(r["blind"]["omega"]) for r in st])
        if name in ("pmr", "ehp"):
            by = {}
            for r in rows:
                k = "%d:%d" % (r["draw"]["p"], r["draw"]["q"])
                c = by.setdefault(k, {"draws": 0, "built": 0, "closed": 0, "linearly_stable": 0, "in_scope": 0})
                c["draws"] += 1
                c["built"] += int(bool(r.get("built")))
                c["closed"] += int(bool(r.get("closed")))
                bl = r.get("blind") or {}
                c["linearly_stable"] += int(bl.get("verdict") == "stable")
                c["in_scope"] += int(bool((bl.get("scope") or {}).get("in_scope")))
            s["by_resonance"] = by
        if name == "coq":
            s["in_scope_with_a_retrograde_hierarchy_of_the_two_light_bodies"] = int(sum(
                1 for r in ins if r["describe"]["close_pair"] == "12" and r["describe"]["hierarchical"]))
            s["in_scope_whose_close_pair_is_the_two_light_bodies"] = int(sum(1 for r in ins if r["describe"]["close_pair"] == "12"))
        if name == "chs" and ins:
            rev = [abs(r["describe"]["winding"]["pair23"]["inner_turns"]) for r in ins]
            s["in_scope_orbits"]["revolutions_per_period_range"] = [float(min(rev)), float(max(rev))]
            s["in_scope_orbits"]["revolutions_per_period_median"] = float(np.median(rev))
        summ[name] = s

        md.append("### Probe table: %s (`%s`)\n" % (NAMES[name], name))
        md.append("| Probe | Parameters of the draw | Built | Closure | Period (and turns of the close pair, of the third body) | Close pair; kind | Verdict (margin) | Stability angles; Krein signs | Twist status | K | In scope (reason if not) | CPU s: build, blind |")
        md.append("|---|---|---|---|---|---|---|---|---|---|---|---|")
        for r in rows:
            pid = r["id"].replace("r4probe-", "")
            pt = param_text(name, r["draw"])
            if not r.get("built"):
                err = ((r.get("build_info") or {}).get("error") or r.get("error") or "")
                err = "no member found" if err.startswith("no member") else err
                md.append("| %s | %s | no (%s) | | | | | | | | | %.1f, - |" % (pid, pt, err[:70], r.get("cpu_build", 0.0)))
                csv_rows.append({"id": r["id"], "construction": name, "parameters": pt, "built": 0})
                continue
            k = kind_of(r)
            kind = "pair %s; %s, %s%s" % (k["close_pair"], "hierarchical" if k["hierarchical"] else "not hierarchical",
                                          "same sense" if k["prograde"] else "opposite senses",
                                          "; nearly circular" if k["nearly_circular_hierarchy"] else "")
            per = "%.3f (%.2f, %.2f)" % (r["y"][3], k["inner_turns"], k["outer_turns"])
            b = r.get("blind")
            base = {"id": r["id"], "construction": name, "parameters": pt, "built": 1, "closure": r["closure"],
                    "masses": json.dumps(r["masses"]), "x1": r["y"][0], "v1": r["y"][1], "v2": r["y"][2], "period": r["y"][3],
                    "theta": r["y"][4], "eps_in_found": r["eps_in_found"], "eps_out_found": r["eps_out_found"]}
            if not b or b.get("status") != "ok":
                md.append("| %s | %s | yes | %.1e | %s | %s | not labelled (closure above 1e-12%s) | | | | | %.1f, - |" % (
                    pid, pt, r["closure"], per, kind, "" if not b else "; error", r.get("cpu_build", 0.0)))
                csv_rows.append(base)
                continue
            sc = b["scope"]
            om = b.get("omega")
            md.append("| %s | %s | yes | %.1e | %s | %s | %s (%.3g) | %s | %s | %s | %s | %.1f, %.1f |" % (
                pid, pt, r["closure"], per, kind, "linearly " + b["verdict"] if b["verdict"] in ("stable", "unstable") else b["verdict"],
                b["margin"], ("%.4f, %.4f; %s" % (om[0], om[1], "(%+d, %+d)" % tuple(b["sigma"]))) if om else "-",
                b["twist_status"].replace("not_attempted_linearly_unstable", "not attempted"), b.get("K") or "-",
                "yes" if sc["in_scope"] else "no (%s)" % why_out(sc), r.get("cpu_build", 0.0), b["cpu_blind"]))
            base.update({"verdict": b["verdict"], "margin": b["margin"], "omega_1": om[0] if om else None,
                         "omega_2": om[1] if om else None, "sigma": json.dumps(b.get("sigma")), "twist_status": b["twist_status"],
                         "K": b.get("K"), "in_scope": int(sc["in_scope"]), "mu": b.get("mu"),
                         "steps_per_period": b.get("steps_per_period"), "d_min_over_r_max": b.get("d_min_over_r_max")})
            csv_rows.append(base)
        md.append("")

    # exploration rows (orbits on which a stability quantity was computed outside the seeded probes)
    log = F.read_jsonl(F.PROBE_LOG)
    ex = {}
    for r in log:
        if str(r.get("tag", "")).startswith("explore"):
            ex[r["id"]] = r
    md.append("### Exploration orbits (computed before the seeded probes; also excluded from any test set)\n")
    md.append("| Orbit (label of the exploration) | Masses (m1, m2, m3) | Period | Verdict (margin) | Stability angles; Krein signs | Twist status | In scope |")
    md.append("|---|---|---|---|---|---|---|")
    for rid, r in ex.items():
        if r.get("status") != "ok":
            md.append("| %s | %s | %.4f | error | | | |" % (rid, r.get("masses"), r.get("period", float("nan"))))
            continue
        om = r.get("omega")
        md.append("| %s | (%.4g, %.4g, %.4g) | %.4f | %s (%.3g) | %s | %s | %s |" % (
            rid, *r["masses"], r["period"], "linearly " + r["verdict"] if r["verdict"] in ("stable", "unstable") else r["verdict"], r["margin"],
            ("%.4f, %.4f; (%+d, %+d)" % (om[0], om[1], *r["sigma"])) if om else "-",
            r["twist_status"].replace("not_attempted_linearly_unstable", "not attempted"),
            "yes" if r["scope"]["in_scope"] else "no"))
    md.append("")
    exs = [r for r in ex.values() if r.get("status") == "ok"]
    summ["exploration"] = {"orbits": len(ex), "linearly_stable": sum(1 for r in exs if r["verdict"] == "stable"),
                           "in_scope": sum(1 for r in exs if r["scope"]["in_scope"])}
    (F.OUT / "probe_tables.md").write_text("\n".join(md) + "\n")
    F.write_json(F.OUT / "probe_summary.json", summ)
    keys = []
    for r in csv_rows:
        for k in r:
            if k not in keys:
                keys.append(k)
    with open(F.OUT / "probe_orbits.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=keys)
        w.writeheader()
        w.writerows(csv_rows)
    print(json.dumps(summ, indent=1, default=F._js))


if __name__ == "__main__":
    main()
