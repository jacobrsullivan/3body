"""Experiment 060: print the part-3 tables of the README as Markdown.

Run from the investigation root after summarise.py, shift_check.py and degenerate_scan.py:
    .env/bin/python experiments/060_twist_dev/make_tables.py > results/060_twist_dev/part3_tables.md
Reads only results/060_twist_dev/summary.json, shift_check_summary.json, degenerate_scan.json.
"""
import json
import pathlib

OUT = pathlib.Path(__file__).resolve().parents[2] / "results" / "060_twist_dev"
S = json.loads((OUT / "summary.json").read_text())
NAMES = [n for n in ("roadmap_case2", "fig8sat821", "chor462") if n in S]
PCT = ("p0", "p5", "p25", "p50", "p75", "p95", "p100")


def row(d, f):
    return " | ".join(f % d[p] for p in PCT) if d else " | ".join("-" * 1 for _ in PCT)


print("### Accounting: which orbits could be done\n")
print("| Subset | tried | label stable | label undecided | label other | twist ok | of which only in the second pass | near_resonance | ill_conditioned | not_elliptic or failed |")
print("|---|---|---|---|---|---|---|---|---|---|")
for n in NAMES:
    s = S[n]
    lv, ts = s["label_verdicts"], s["twist_status"]
    other = sum(v for k, v in lv.items() if k not in ("stable", "undecided"))
    print(f"| {n} | {s['n_tried']} | {lv.get('stable', 0)} | {lv.get('undecided', 0)} | {other} | {ts.get('ok', 0)} | "
          f"{s.get('n_second_pass_ok', 0)} | {ts.get('near_resonance', 0)} | {ts.get('ill_conditioned', 0)} | {ts.get('not_elliptic', 0) + ts.get('failed', 0)} |")

print("\n### Orbits not done, with the reason\n")
for n in NAMES:
    nd = S[n]["not_done"]
    if not nd:
        print(f"**{n}**: none.\n")
        continue
    und = [d for d in nd if d["label"] != "stable"]
    oth = [d for d in nd if d["label"] == "stable"]
    print(f"**{n}**: {len(nd)} not done.\n")
    if und:
        pa = [d["published_angles"][0] for d in und if d["published_angles"]]
        print(f"- {len(und)} with `rfi.labels` verdict not 'stable' in double precision (twist not attempted). "
              f"Published slow angle of these rows: {min(pa):.2e} to {max(pa):.2e} turns. Rows: "
              + ", ".join(d["id"].split("-")[-1] for d in und) + ".")
    for d in oth:
        pa = d["published_angles"]
        print(f"- row {d['id'].split('-')[-1]} (T = {d['period']:.1f}, published angles "
              + (f"{pa[0]:.2e}, {pa[1]:.4f}" if pa else "-") + f"): {d['reason']}.")
    print()

print("### Distributions over orbits with status ok (percentiles: min, 5, 25, 50, 75, 95, max)\n")
for key, title, f in (("abs_det_tau_hat", "|det tau_hat| (scale-free)", "%.3g"), ("abs_det_tau_raw", "|det tau| (catalogue units)", "%.3g"),
                      ("tau_cond_inv", "|smaller / larger eigenvalue of tau|", "%.1e"), ("omega1", "omega_1 (turns)", "%.4f"),
                      ("omega2", "omega_2 (turns)", "%.4f"), ("delta4", "distance to nearest resonance of order <= 4", "%.4f"),
                      ("delta_up_to_order8", "distance to nearest resonance of order <= 8", "%.5f"),
                      ("tau_err_rel", "internal relative error estimate of tau", "%.1e"),
                      ("sympl_defect_rel_max", "largest relative symplecticity defect of the jet", "%.1e"),
                      ("S0_margin", "S0 margin", "%.2e"), ("S1_resdist", "S1", "%.2e"), ("S2_twist_reach", "S2", "%.2e"),
                      ("S3_nf_radius", "S3", "%.2e"), ("S4_combined", "S4", "%.2e")):
    print(f"**{title}**\n")
    print("| Subset | n | min | 5 | 25 | 50 | 75 | 95 | max |")
    print("|---|---|---|---|---|---|---|---|---|")
    for n in NAMES:
        d = S[n][key]
        print(f"| {n} | {d['n'] if d else 0} | {row(d, f)} |")
    print()

print("**Smallest resonance distance by order (median over orbits with status ok; in brackets the minimum)**\n")
print("| Subset | " + " | ".join(f"order {q}" for q in range(1, 9)) + " |")
print("|---|" + "---|" * 8)
for n in NAMES:
    d = S[n]["delta_by_order"]
    print(f"| {n} | " + " | ".join(f"{d[str(q)]['p50']:.4f} [{d[str(q)]['p0']:.1e}]" for q in range(1, 9)) + " |")

print("\n### Signs and nearest resonances (orbits with status ok)\n")
print("| Subset | det tau > 0 | det tau < 0 | inertia of tau | Krein signs (sigma_1, sigma_2) | nearest relation of order <= 4 (count) | order of the nearest relation up to order 8 |")
print("|---|---|---|---|---|---|---|")
for n in NAMES:
    s = S[n]
    print(f"| {n} | {s['det_sign'].get('positive', 0)} | {s['det_sign'].get('negative', 0)} | "
          + "; ".join(f"{k}: {v}" for k, v in s["inertia"].items()) + " | "
          + "; ".join(f"{k}: {v}" for k, v in s["krein_signs"].items()) + " | "
          + "; ".join(f"{k}: {v}" for k, v in list(s["nearest_low_order_vector"].items())[:5]) + " | "
          + "; ".join(f"{k}: {v}" for k, v in s["nearest_vector_up_to_8"].items()) + " |")

print("\n### Near-degenerate twist\n")
print("| Subset | status ok | cond_inv < 1e-3 | |det tau| within 10 x its error estimate | smallest cond_inv |")
print("|---|---|---|---|---|")
for n in NAMES:
    s = S[n]
    print(f"| {n} | {s['n_ok']} | {s['n_near_degenerate']} | {s['n_det_within_error_of_zero']} | {s['tau_cond_inv']['p0']:.1e} |")

for n in NAMES:
    for d in S[n].get("det_within_error_of_zero", []):
        print(f"\n{n} row {d['id'].split('-')[-1]}: det tau = {d['det_tau']:.3e} with error estimate {d['det_err_est']:.1e} "
              f"(cond_inv {d['tau_cond_inv']:.1e}, relative error of tau {d['tau_err_rel']:.1e}): the sign of the determinant "
              "is not well established at this precision.")
print("\n### Accuracy checks\n")
print("| Subset | check | n | Krein signs equal | relative difference of tau_hat: median | max | true / internal estimate: median | max |")
print("|---|---|---|---|---|---|---|---|")
for n in NAMES:
    for key, lab in (("twin_rows_raw", "two catalogue rows of one orbit, thresholds off"), ("twin_rows", "the same, both rows status ok")):
        t = S[n][key]
        if t["n_pairs"]:
            print(f"| {n} | {lab} | {t['n_pairs']} | {t['sigma_equal']} | {t['tau_hat_rel_diff']['p50']:.1e} | {t['tau_hat_rel_diff']['p100']:.1e} | "
                  f"{t['ratio_true_over_estimate']['p50']:.1f} | {t['ratio_true_over_estimate']['p100']:.1f} |")
sc = json.loads((OUT / "shift_check_summary.json").read_text()) if (OUT / "shift_check_summary.json").exists() else {}
for n, t in sc.items():
    print(f"| {n} | starting point moved by 0.37 T (status ok) | {t['n_ok']} | {t['sigma_equal']} | {t['tau_rel_diff']['p50']:.1e} | "
          f"{t['tau_rel_diff']['p100']:.1e} | {t['true_over_estimate']['p50']:.1f} | {t['true_over_estimate']['p100']:.1f} |")
for n in NAMES:
    d = S[n].get("omega_minus_published_ok")
    if d:
        print(f"\n{n}: |omega - published angle| over {d['n']} orbits with status ok: median {d['p50']:.1e}, max {d['p100']:.1e}.")

print("\n**Raw internal error estimate of tau against the distance to the nearest resonance of order <= 4 (thresholds off)**\n")
print("| Subset | distance range | n | periods | median estimate | max estimate |")
print("|---|---|---|---|---|---|")
for n in NAMES:
    for b in S[n]["raw_error_estimate_by_distance"]:
        if b["n"]:
            print(f"| {n} | {b['delta4_range'][0]:g} to {b['delta4_range'][1]:g} | {b['n']} | {b['period']['p0']:.0f} to {b['period']['p100']:.0f} | "
                  f"{b['tau_err_rel']['p50']:.1e} | {b['tau_err_rel']['p100']:.1e} |")

if (OUT / "degenerate_scan.json").exists():
    print("\n### det tau along two lines of the roadmap_case2 mass grid\n")
    for line in json.loads((OUT / "degenerate_scan.json").read_text()):
        print(f"**{line['line']}**\n")
        print("| m1 | m2 | verdict | omega_1 | omega_2 | det tau_hat | smaller eigenvalue of tau_hat | larger eigenvalue | cond_inv | distance to resonance of order <= 3 |")
        print("|---|---|---|---|---|---|---|---|---|---|")
        for r in line["rows"]:
            if r.get("status") == "ok":
                e = sorted(r["tau_eig_hat"], key=abs)
                print(f"| {r['masses'][0]:.1f} | {r['masses'][1]:.1f} | {r['verdict']} | {r['omega'][0]:.5f} | {r['omega'][1]:.5f} | {r['det_tau_hat']:+.4e} | "
                      f"{e[0]:+.4f} | {e[1]:+.1f} | {r['tau_cond_inv']:.1e} | {r['delta_order_le3']:.4f} |")
            else:
                print(f"| {r['masses'][0]:.1f} | {r['masses'][1]:.1f} | {r['verdict']} | - | - | - | - | - | - | - |")
        for c in line["sign_changes"]:
            print(f"\nSign change between {c['between'][0].split(':')[-1]} and {c['between'][1].split(':')[-1]}; "
                  f"linear interpolation puts det tau = 0 at {c['interpolated_zero_at']:.3f}.")
        print()
