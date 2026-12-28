#!/usr/bin/env python
"""v_check, part 7: prints the tables of the report from the JSON and CSV files written by parts 2 to 6.
Reads only; prints Markdown to stdout.   .env/bin/python -B v7_tables.py --root ROOT --out <v_check folder>"""
import argparse
import csv
import json
import os

SETS = ["A", "D", "C2", "L", "H", "U"]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    T = os.path.join(os.path.abspath(a.root), "results", "110_round3_test", "test_run")
    R = os.path.join(os.path.abspath(a.root), "results", "110_round3_test", "recompute")
    print("### spot checks\n")
    print("| Set | Orbit | x - median x | Rungs a, b | Regular of 32 at a, b (own labels) | Not regular at a, b by condition 1 / 2 / 3 / 4 | rho_50 own | rho_50 b1 | rho_50 b2 | rho_50 script table | Largest relative difference |")
    print("|---|---|---|---|---|---|---|---|---|---|---|")
    n = 0
    worst = 0.0
    for s in SETS:
        sp = json.load(open(os.path.join(a.out, "own", "spot_%s.json" % s)))
        tab = {r["orbit_id"]: r for r in csv.DictReader(open(os.path.join(T, s, "orbit_table.csv"), newline=""))}
        b1 = {r["orbit_id"]: r for r in csv.DictReader(open(os.path.join(R, "b1_radii_bars", "first_pass", "radii_%s.csv" % s), newline=""))}
        b2 = {r["orbit_id"]: r for r in csv.DictReader(open(os.path.join(R, "b2_radii_bars", "first_pass", "radii_%s.csv" % s), newline=""))}
        for o in sp["orbits"]:
            i = o["rung_a_index"]
            t = tab[o["orbit"]]
            sa = round(float(t["share_v2_final_r%02d" % i]) * 32)
            sb = round(float(t["share_v2_final_r%02d" % (i + 1)]) * 32)
            assert (sa, sb) == (o["regular_a"], o["regular_b"]), (s, o["orbit"])
            vals = [o["rho50"], float(b1[o["orbit"]]["rho50"]), float(b2[o["orbit"]]["rho50"]), float(t["rho50_v2_final"])]
            d = (max(vals) - min(vals)) / max(vals)
            worst = max(worst, d)
            n += 1
            cnt = lambda z: " / ".join(str(z.count(c)) for c in "1234")
            print("| %s | `%s` | %+.4f | %g, %g | %d, %d | %s ; %s | %.15g | %.15g | %.15g | %.15g | %.1e |" % (
                s, o["orbit"], o["x_minus_median"], o["rung_a"], o["rung_b"], o["regular_a"], o["regular_b"],
                cnt(o["labels_a_k0_to_k31"]), cnt(o["labels_b_k0_to_k31"]), vals[0], vals[1], vals[2], vals[3], d))
    print("\n%d orbits; regular counts at the two rungs equal to the script's share columns on all of them; largest relative difference of rho_50 among the four sources %.2e\n" % (n, worst))

    ob = json.load(open(os.path.join(a.out, "own", "own_bars.json")))
    print("### hand-level statistics\n")
    for s in SETS:
        r = ob[s]
        print("- %s: in-scope scored %d; near pairs %d; right of P %d; right of C0 %d (cut %.6g); difference %s = %.12g; median x %.12g (n %d); half width x %.12g; half width log10 rho_50 %.12g; ratio %s; spread %.6g; ba %s; verdict %s%s; shift: %s" % (
            s, r["in_scope_scored"], r["near_pairs"], r["near_right_P"], r["near_right_C0"], r["C0_cut"], r["diff_exact"],
            (r["near_right_P"] - r["near_right_C0"]) / r["near_pairs"], r["median_x"], r["n_x"], r["half_width_x"],
            r["half_width_log10_rho50_same_orbits"], r["ratio"], r["spread"], r["ba_ref"], r["verdict"],
            ("; orbit-level " + r["verdict_orbit_level"]) if s == "A" else "",
            json.dumps(r["common_shift_of_log10_P_at_which_a_bar_changes_side"])))
        if s in ("A",):
            print("  orbit level:", json.dumps(r["orbit_level"]))
        if s == "U":
            print("  top rung:", json.dumps(r["top_rung"]), "; second:", json.dumps(r["second_measurement"]))
    p6 = os.path.join(a.out, "v6_other_basis.json")
    if os.path.exists(p6):
        v6 = json.load(open(p6))
        print("\n### other basis (exploratory)\n")
        print("| Set | In-scope orbits | P used | P against the script: median log10 ratio / largest relative difference / orbits outside 5 % / outside 1e-9 / cap flag differs | Bar statistics | Bars met | Verdict by the bars |")
        print("|---|---|---|---|---|---|---|")
        for s in SETS:
            b = v6["sets"][s]
            for k, name in (("registered_P", "registered (predictions.csv)"), ("P_of_variant_own", "own basis, text only"),
                            ("P_of_variant_frozen", "frozen basis function, phase times from the text")):
                x = b[k]
                pa = x.get("P_against_script")
                print("| %s | %d | %s | %s | %s | %s | %s%s |" % (
                    s, b["in_scope_orbits"], name,
                    "-" if not pa else "%+.4f / %.3g / %d / %d / %d" % (pa["median_log10_ratio"], pa["largest_relative_difference"],
                                                                      pa["orbits_outside_5_percent"], pa["orbits_outside_1e-9"], pa["cap_binds_flag_differs"]),
                    "; ".join("%s %.4f" % (q, v) for q, v in x["bars"].items()),
                    "; ".join("%s %s" % (q, "yes" if v else "no") for q, v in x["met"].items()),
                    x["verdict"], ("; orbit-level " + x["verdict_orbit_level"]) if x.get("verdict_orbit_level") else ""))


if __name__ == "__main__":
    main()
