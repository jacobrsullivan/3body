"""Collect the summaries of experiments/040_continuation into markdown tables.

Usage:  .env/bin/python experiments/040_continuation/f_report.py
Reads results/040_continuation/*.json(l); writes results/040_continuation/tables.md (the tables
pasted into README.md). No computation beyond reading and formatting.
"""
import json

import numpy as np

import common

OUT = common.OUT
L = []


def J(name):
    p = OUT / name
    return json.loads(p.read_text()) if p.exists() else None


def e(x, d=1):
    return ("%." + str(d) + "e") % x


def table(head, rows):
    L.append("| " + " | ".join(head) + " |")
    L.append("|" + "---|" * len(head))
    for r in rows:
        L.append("| " + " | ".join(str(c) for c in r) + " |")
    L.append("")


if __name__ == "__main__":
    # ---- 2a
    L.append("### 2a. Refinement of catalogue orbits\n")
    rows = []
    for tag, name in (("500 random (seed 20261224)", "refine500_summary.json"),
                      ("300 with smallest abs(margin)", "refine_near300_summary.json")):
        s = J(name)
        if not s:
            continue
        rows.append([tag, s["n"], s["newton_not_converged"],
                     e(s["closure_catalogue"]["median"]) + " / " + e(s["closure_catalogue"]["max"]),
                     e(s["closure_refined"]["median"]) + " / " + e(s["closure_refined"]["max"]),
                     e(s["state_change_max_component"]["median"]) + " / " + e(s["state_change_max_component"]["max"]),
                     e(s["margin_change_abs"]["median"]) + " / " + e(s["margin_change_abs"]["max"]),
                     e(s["smallest_abs_margin_refined"]), e(s["largest_ratio_change_to_margin"]),
                     len(s["verdict_changed_ids"]), len(s["margin_sign_changed_ids"])])
    table(["sample", "orbits", "Newton failures", "closure before (median / max)", "closure after (median / max)",
           "change of (x1, v1, v2, T) (median / max)", "abs. change of margin (median / max)",
           "smallest abs(margin) after", "largest change / abs(margin)", "verdicts changed", "margin signs changed"], rows)
    for tag, name in (("500 random", "refine500_summary.json"), ("300 near boundary", "refine_near300_summary.json")):
        s = J(name)
        if s:
            L.append(f"- {tag}: verdicts before {s['verdicts_catalogue']}, after {s['verdicts_refined']}; "
                     f"Newton iterations {s['newton_iters']}; half-period and full-period equations agree to "
                     f"{e(s['full_vs_half_max'])}; tolerance sensitivity of the margin (1e-15 vs 1e-18) median / max: "
                     f"catalogue state {e(s['margin_err_catalogue']['median'])} / {e(s['margin_err_catalogue']['max'])}, "
                     f"refined {e(s['margin_err_refined']['median'])} / {e(s['margin_err_refined']['max'])}.")
    L.append("")

    # ---- 2b
    s = J("targets200_summary.json")
    if s:
        L.append("### 2b. Continuation from one orbit to 200 catalogue mass points\n")
        table(["quantity", "value"], [
            ["seed", s["seed"]],
            ["targets reached", f"{s['status'].get('reached', 0)} of {s['n_targets']} (routes: {s['route']})"],
            ["target masses", f"m1 {s['target_mass_range']['m1']}, m2 {s['target_mass_range']['m2']}"],
            ["same orbit as the refined catalogue row (max diff < %g)" % s["same_tol"], f"{s['same_orbit']} of {s['n_targets']}"],
            ["max abs diff of (x1, v1, v2, T) vs refined catalogue row: median / p95 / max",
             " / ".join(e(s["diff_vs_refined_catalogue"][k]) for k in ("median", "p95", "max"))],
            ["... vs catalogue row as printed: min / median / max",
             " / ".join(e(s["diff_vs_catalogue_as_printed"][k]) for k in ("min", "median", "max"))],
            ["closure of continued orbits: median / max", e(s["closure_continued"]["median"]) + " / " + e(s["closure_continued"]["max"])],
            ["closure of catalogue rows: median / max", e(s["closure_catalogue_state"]["median"]) + " / " + e(s["closure_catalogue_state"]["max"])],
            ["abs diff of margin, continued vs catalogue state: median / max",
             e(s["margin_diff_vs_catalogue_state"]["median"]) + " / " + e(s["margin_diff_vs_catalogue_state"]["max"])],
            ["targets where the sign of the margin differs", len(s["margin_sign_differs"])],
            ["accepted orbits per path: median / max", "%d / %d" % (s["points_per_path"]["median"], s["points_per_path"]["max"])],
            ["rejected steps (all paths)", s["rejections_total"]],
            ["fingerprints seen on all paths", s["fingerprints_seen"]],
            ["paths that cross a stability boundary / pass a fold", f"{s['paths_with_stability_change']} / {s['paths_with_fold']}"],
        ])

    # ---- 2c
    s = J("extend_summary.json")
    if s:
        L.append("### 2c. Beyond the catalogue's mass range\n")
        rows = []
        for r in s:
            end = r["end"]
            hp = end.get("halving_point") or {}
            how = end["status"]
            if hp.get("masses"):
                ho = end.get("half_period_orbit") or {}
                how = ("period-halving point at (m1, m2) = (%.5f, %.5f); mismatch %s, rho1 - 2 = %s; orbit of period "
                       "T/2 = %.5f, rotation theta/2 + pi: closure %s, indices (%.6f, %.6f)") % (
                    hp["masses"][0], hp["masses"][1], e(hp["mismatch"]), e(hp["stab"]["rho"][0] - 2),
                    hp["half_period"], e(ho.get("closure", float("nan"))), *(ho.get("rho") or [float("nan")] * 2))
            elif end["status"].startswith("failed"):
                cp = end.get("closest_pair_at_last") or {}
                how = "corrector fails at (%.5f, %.5f); smallest distance %.4f between %s, T = %.3f (approach to collision)" % (
                    end["last"]["masses"][0], end["last"]["masses"][1], cp.get("distance_on_grid", end["last"]["dmin"]),
                    cp.get("pair", "?"), end["last"]["T"])
            elif end["status"] == "reached":
                how = "mass target reached at (%.6g, %.6g): family continues to the limit of a massless body" % (
                    end["last"]["masses"][0], end["last"]["masses"][1])
            elif end["status"] == "max_steps":
                how = "step budget used up at (%.5f, %.5f): not resolved" % (end["last"]["masses"][0], end["last"]["masses"][1])
            ev = []
            for x in r["events"]:
                if "masses" not in x:
                    continue
                if x["type"] == "fold":
                    ev.append("fold at (%.5f, %.5f), rho = (%.5f, %.3f)" % (x["masses"][0], x["masses"][1], *x["stab"]["rho"]))
                else:
                    ev.append("%s->%s (%s) at (%.6f, %.6f)" % (x["types"][0], x["types"][1], x.get("crossing"), x["masses"][0], x["masses"][1]))
            rows.append([r["id"], r["seed"].replace("_", ", "), end["points"], how, "; ".join(ev) or "none",
                         "%.4f .. %.4f" % tuple(r["margin_range"]), ", ".join(r["fingerprints"])])
        table(["direction", "seed row (m1, m2)", "orbits", "how the run ends", "folds and changes of type on the way",
               "margin range", "fingerprints"], rows)
        c = J("second_representation_check.json")
        if c:
            L.append(f"Second representation check ({c['n']} catalogue orbits): residual of the constructed second "
                     f"starting state before any Newton step at most {e(c['max_second_initial_residual'])}; "
                     f"relative difference of T abs(E)^(3/2) at most {e(c['max_d_T_E32_rel'])}; difference of the "
                     f"coefficients a, b at most {e(c['max_da'])}, {e(c['max_db'])}; scale ratio between the two "
                     f"collinear instants {c['ratio_range'][0]:.3f} .. {c['ratio_range'][1]:.3f}.\n")

    # ---- 3
    s = J("figure8_summary.json")
    if s and "sym" in s:
        L.append("### 3. Figure-eight: ends of the linearly stable interval\n")
        c = s["sym"]["comparison"]
        rows = []
        for name in ("lower", "upper"):
            r = c[name]
            end = s["sym"][name + "_end"]
            rows.append([name, "%.13f" % r["m3_double"], r.get("m3_mp113", "-"), r.get("m3_mp200", "-"),
                         e(r.get("mp113_minus_double", float("nan"))), "%.4e" % r["dnu_double"],
                         "%.2e %s" % (r["simo_dnu"], r["simo_tag"]), "%.9f" % r["simo_m3_converted"],
                         "%.9f %s" % (r["benchmark_m3"], r["benchmark_tag"]),
                         e(r["diff_dnu_vs_simo"]), e(r["diff_m3_vs_benchmark"]),
                         "%s -> %s; rho = (%.9f, %.6f) -> (%.9f, %.6f)" % (
                             end["types"][0], end["types"][1], *end["rho_bracket"][0], *end["rho_bracket"][1])])
        table(["end", "m3 (double)", "m3 (113 bits)", "m3 (200 bits)", "113 bits - double", "dnu (computed here)",
               "dnu, Simo", "Simo converted to m3", "benchmark m3", "dnu - Simo", "m3 - benchmark",
               "types and indices at the bracketing orbits"], rows)
        hi, lo = s["sym"]["upper_end"], s["sym"]["lower_end"]
        L.append("- Upper end: fold located as the zero of the tangent's m3 component at m3 = %.15f; margin root at "
                 "m3 = %.15f (difference %s); tangent m3-component at the bracketing orbits %s." % (
                     1 + hi["fold_by_tangent"]["lam"], 1 + hi["double"]["lam"],
                     e(hi["fold_by_tangent"]["lam"] - hi["double"]["lam"]), [round(v, 6) for v in hi["t_lam_at_bracket"]]))
        L.append("- Lower end: tangent m3-component at the bracketing orbits %s (no fold). Smallest singular value "
                 "of the unrestricted (full-state) Jacobian at m3 - root = %s: %s; of the symmetric Jacobian: %s." % (
                     [round(v, 6) for v in lo["t_lam_at_bracket"]],
                     [x["m3_minus_root"] for x in lo["symmetry_breaking_test"]],
                     [e(x["full_sigma_min"]) for x in lo["symmetry_breaking_test"]],
                     [e(x["symmetric_sigma_min"]) for x in lo["symmetry_breaking_test"]]))
        rb = s["sym"].get("returning_branch_near_m3_1")
        if rb:
            L.append("- Returning branch (beyond the fold) nearest to m3 = 1: m3 = %.9f, (a, c, d) = %s, rho = (%.6f, %.6f), %s." % (
                rb["masses"][2], [round(v, 6) for v in rb["y"]], *rb["stab"]["rho"], rb["stab"]["types"]))
        L.append("- Fingerprints on the whole symmetric branch: %s.\n" % s["sym"]["fingerprints"])
    if s and "anti" in s:
        f = J("figure8_anti_folds.json") or {}
        rows = []
        for variant in ("theta0", "L0"):
            for tag in ("plus", "minus"):
                r = s["anti"].get(variant, {}).get(tag)
                if not r:
                    continue
                mr = r.get("margin_root") or {}
                fo = f.get(f"{variant}_{tag}", {})
                rows.append([variant, tag, r["points"], "%.13e" % mr["double"]["lam"] if mr else "-",
                             mr.get("mp113", {}).get("lam_str", "-"),
                             "%.13e" % fo["fold_delta"] if fo.get("fold_delta") else "-",
                             e(fo["fold_minus_margin_root"]) if fo.get("fold_minus_margin_root") is not None else "-",
                             "%s -> %s" % tuple(mr["types"]) if mr else "-",
                             "%s .. %s" % (e(r["theta_range"][0]), e(r["theta_range"][1])),
                             "%s .. %s" % (e(r["L_range"][0]), e(r["L_range"][1]))])
        L.append("Second direction, masses (1 + d, 1 - d, 1) (\"plus\") and (1 - d, 1 + d, 1) (\"minus\"):\n")
        table(["variant", "sign", "orbits", "d at the margin root (double)", "d (113 bits)", "d at the fold",
               "fold - margin root", "types", "theta along the branch", "L along the branch"], rows)

    # ---- 4
    m = J("postfreeze_test_case2/MANIFEST.json")
    if m:
        L.append("### 4. Post-freeze generator, test on roadmap_case2\n")
        L.append(f"Seed {m['seed_id']}; {m['n_targets_requested']} targets requested: {m['status_counts']}; verdicts "
                 f"{m['verdict_counts']}; coverage radius {m['coverage_radius']:.2f}; runtime {m['runtime_seconds']:.0f} s.\n")
        rows = []
        for t in m["targets"]:
            if t["status"] == "generated":
                rows.append(["%g, %g" % tuple(t["target"][:2]), "generated", t["verdict"], "%.4e" % t["margin"],
                             e(t["margin_err"]), e(t["closure"]), "%.2f" % t["nearest_catalogue_row_distance"]])
            else:
                rows.append(["%g, %g" % tuple(t["target"][:2]), t["status"] + " (" + ", ".join(
                    a["status"] for a in t["attempts"]) + ")", "-", "-", "-", "-", "%.2f" % t["nearest_catalogue_row_distance"]])
        for t in m["refused"]:
            rows.append(["%g, %g" % tuple(t["target"][:2]), t["status"], "-", "-", "-", "-", "%.2f" % t["nearest_catalogue_row_distance"]])
        table(["target (m1, m2)", "status", "verdict (in-plane, linear)", "margin", "margin error", "closure",
               "distance to nearest catalogue row"], rows)
    (OUT / "tables.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))
