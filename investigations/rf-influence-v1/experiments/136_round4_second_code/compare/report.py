"""Round 4, comparison (agent label compare-1): writes REPORT_round1.md from the files that
compare.py, own_seeds.py, text_seeds.py and altered_inputs.py wrote. Computes nothing on an orbit.

    python -B report.py
"""
from __future__ import annotations

import csv
import hashlib
import json
import pathlib

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[2]
OUT = ROOT / "results" / "136_round4_second_code" / "compare"
SETS = ["A", "D", "C2", "L", "H", "U", "devA", "devD", "devC2", "devC2p", "devR2b", "devL", "devH"]
GROUPS = SETS + ["all 855 development", "standin-light", "standin-medium", "all 24 stand-ins"]
GNAME = {"standin-light": "stand-ins, light class (12)", "standin-medium": "stand-ins, medium class (12)",
         "all 855 development": "**all 855 development**", "all 24 stand-ins": "**all 24 stand-ins**"}
QN = {"P_R": "P_R (form R)", "P_V": "P_V (form V)", "rho_geo": "rho_geo", "rho_res": "rho_res", "E_perp": "E_perp", "cap": "cap 1.41 / E_perp"}


def sha(p):
    return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()


def e(x):
    return "0" if x == 0 else "%.1e" % x


def pc(x):
    return "%.3f %%" % (100 * x)


def table(D, comp, quantities, fmt, default_text):
    L = ["| Set | orbits | " + " | ".join("%s: median | 99 %% point | largest (orbit) | beyond %s" % (q, default_text) for q in quantities) + " |",
         "|---|---|" + "---|---|---|---|" * len(quantities)]
    for g in GROUPS:
        row = ["%s" % GNAME.get(g, g), "%d" % D[comp][quantities[0]][g]["n"]]
        for q in quantities:
            d = D[comp][q][g]
            row += [fmt(d["median"]), fmt(d["p99"]), "%s (%s)" % (fmt(d["max"]), d["argmax"].replace("r4standin-", "")), "%d" % d["beyond_default"]]
        L.append("| " + " | ".join(row) + " |")
    return "\n".join(L)


def main():
    S = json.loads((OUT / "summary_round1.json").read_text())
    D, T = S["distributions"], S["tolerances"]
    alt = json.loads((OUT / "altered_inputs_round1.json").read_text())
    with (OUT / "per_orbit_round1.csv").open(newline="") as fh:
        per = list(csv.DictReader(fh))
    with (OUT / "own_seeds_per_orbit.csv").open(newline="") as fh:
        own = list(csv.DictReader(fh))
    with (OUT / "text_seeds_per_orbit.csv").open(newline="") as fh:
        txt = list(csv.DictReader(fh))
    lib = {}
    with (OUT / "lib_dev.csv").open(newline="") as fh:
        for r in csv.DictReader(fh):
            lib[r["id"]] = r
    per_id = {r["id"]: r for r in per}

    # ---- numbers used in the prose
    fvs = S["fresh_library_run_against_stored_tables"]
    ex = S["exact_items_library_against_second_seed1"]
    exo = S["flags_second_own_cloud_against_library_seed1"]
    n_exact_equal = [k for k, v in ex.items() if v["orbits_that_differ"] == 0]
    forms_text = max(T["text_forms_seed1"]["value"], T["text_forms_seed2"]["value"])
    allq = T["text_all_quantities_both_seeds"]
    v_all = np.array([float(r["text_max_rel_all_s1_s2"]) for r in per])
    counts_above = {t: int((v_all > t).sum()) for t in (1e-12, 1e-9, 1e-7, 1e-6, 1e-5, 1e-4)}
    ill_ids = sorted(set(S["ill_conditioned_ids_library"]["ill_conditioned_R"]) | set(S["ill_conditioned_ids_library"]["ill_conditioned_V"]))
    f_own = lambda r: max(float(r["P_R_rel_own"]), float(r["P_V_rel_own"]))
    non_ill = [r for r in per if r["id"] not in ill_ids]
    top_non_ill = max(non_ill, key=f_own)
    above_half = [(r["id"], float(r["P_R_rel_own"]), float(r["P_V_rel_own"])) for r in per if f_own(r) > 0.005]

    # further seeds
    def signed(rows, q, i):
        return np.array([float(r[q]) / float(lib[i][q]) - 1.0 for r in rows if r["id"] == i])

    seed_rows = []
    for i in ill_ids:
        for q in ("P_R", "P_V"):
            ow = signed(own, q, i)
            tx = np.array([float(r["signed_rel_" + q]) for r in txt if r["id"] == i and r["text_seed"] != "1"])
            tx = np.concatenate([[0.0, float(lib[i][q + "_cloud2"]) / float(lib[i][q]) - 1.0], tx])
            vals = (1.0 + tx)
            pair_tt = max(abs(a / b - 1.0) for a in vals for b in vals)
            seed_rows.append((i, q, lib[i]["ill_conditioned_" + q[-1]], float(lib[i]["conditioning_factor_" + q[-1]]), len(tx), tx.mean(), tx.std(ddof=1),
                              len(ow), ow.mean(), ow.std(ddof=1), float(np.abs(ow).max()), int((np.abs(ow) > 0.01).sum()), pair_tt))
    samp = np.array([max(float(r["rel_P_R"]), float(r["rel_P_V"])) for r in own if r["group"] == "every 14th"])
    n_samp_orb = len({r["id"] for r in own if r["group"] == "every 14th"})
    ill_further = np.array([max(float(r["rel_P_R"]), float(r["rel_P_V"])) for r in own if r["group"] == "ill-conditioned" and r["own_seed"] != "136004"])
    stored_repro = sum(1 for r in own if r["stored_seed_reproduced"] == "1"), sum(1 for r in own if r["own_seed"] == "136004")
    seed1_repro = sum(1 for r in txt if r["seed_1_reproduced"] == "1"), sum(1 for r in txt if r["text_seed"] == "1")
    h_own = signed(own, "P_R", "H#039")
    h_txt = np.array([float(r["signed_rel_P_R"]) for r in txt if r["id"] == "H#039" and r["text_seed"] != "1"])
    h_txt = np.concatenate([[0.0, float(lib["H#039"]["P_R_cloud2"]) / float(lib["H#039"]["P_R"]) - 1.0], h_txt])
    hv = 1.0 + h_txt
    h_pairs = [abs(a / b - 1.0) for k, a in enumerate(hv) for b in hv[:k]]
    H = per_id["H#039"]

    # sign of the cloud error within a set
    sign_rows = []
    for g in SETS:
        rs = [r for r in per if r["group"] == g]
        a = np.array([float(r["P_R_lib_s2"]) / float(r["P_R_lib_s1"]) - 1.0 for r in rs])
        b = np.array([float(r["P_R_sec_own"]) / float(r["P_R_lib_s1"]) - 1.0 for r in rs])
        sign_rows.append((g, len(rs), a.mean(), float((a < 0).mean()), b.mean(), float((b < 0).mean())))

    L = []
    w = L.append
    w("# Round 4: the second code against the library, round 1 of the comparison")
    w("")
    w("*27 December 2026. Written by an AI research agent (label \"compare-1\") for the coordinator. Not reviewed by a mathematician or a statistician. "
      "Nothing here is a test result: every orbit is a development orbit of rounds 1 to 3 or a Lagrange stand-in of experiment 132. No orbit of a round-4 test family was read or computed on, "
      "no neighbour was integrated, no sealed file was opened, no frozen file was edited and no git command was run. No claim of novelty is made. Paths are relative to the campaign folder `investigations/rf-influence-v1/`.*")
    w("")
    w("## 1. Outcome in brief")
    w("")
    w("- **The stored checksums hold.** `results/136_round4_second_code/second/SHA256.txt` equals the SHA-256 of `dev_second.csv`, `standin_second.csv`, `r4second.py` and the two input files, checked before any cell of the second code's tables was read here.")
    w("- **Library.** `experiments/132_round4_rule/r4_rule.py`, SHA-256 `%s` (the file after the change of 12:27 GMT; it had this checksum before the first run of this comparison and after the last). It was run again here on all 879 input rows of `results/136_round4_second_code/inputs/`, seed 1 and seed 2. The fresh run equals the stored tables `dev_per_orbit.csv` and `standin_per_orbit.csv` in every one of the %d + %d cells compared (%d columns that are not CPU times, as doubles)."
      % (S["library_r4_rule_py_sha256"], fvs["development"]["cells_compared"], fvs["stand-ins"]["cells_compared"], fvs["development"]["columns_compared"]))
    w("- **The text's directions (T_text).** Second code against library, seed 1 against seed 1 and seed 2 against seed 2, on 855 development orbits and 24 stand-ins: the largest relative difference of a form (P_R or P_V) is %s (%s); the largest of any of the six cloud quantities is %s (%s of %s); of rho_S2 %s. **No orbit is beyond the default 1e-4.** By the rule of the design T_text = 1e-4. The margin is a factor %.0f."
      % (e(forms_text), T["text_forms_seed2"]["orbit"], e(allq["value"]), allq["quantity"], allq["orbit"], e(T["text_rho_S2"]["value"]), 1e-4 / allq["value"]))
    w("- **Own directions (T_own).** The second code's own-directions cloud against the library's registered cloud: median %s (P_R) and %s (P_V) on the development orbits, largest **%s on H#039, both forms**. This is the one orbit beyond the default 1 %%. By the rule of the design **T_own = %.6f (1.101 %%)**, and evaluations 3 and 4 of section 4.8 use the factors %.6f and %.6f. If the value is rounded for the protocol it has to be rounded up (1.11 %%): at 1.10 %% the orbit that sets it lies outside."
      % (pc(D["own_vs_library_seed1"]["P_R"]["all 855 development"]["median"]), pc(D["own_vs_library_seed1"]["P_V"]["all 855 development"]["median"]),
         pc(T["own_forms"]["value"]), T["T_own"], 1 - T["T_own"], 1 + T["T_own"]))
    w("- **Flags and abstentions.** On all 879 orbits both codes return a radius for both forms; neither meets a case of an abstention. Every flag of the registered cloud is equal on every orbit (the cap is the smaller radius, per form; ill-conditioned, per form; a sign-definite line carries the level of rho_geo), and so are the carrying lines of both forms, the two cap flags of the second cloud, the counts of lines, the Krein signs of the return map and the counts of turning points. The one item that differs is the count of hull vertices (%d of 879 orbits), which enters no radius."
      % ex["hull vertices (enters no radius)"]["orbits_that_differ"])
    w("- **Diagnosis.** H#039 is not a fault of the second code and not a departure of the library: with the text's directions the two codes agree on it to %s, and two clouds of the text's own generator differ by more than 1 %% on that orbit for %d of %d pairs of seeds (section 4.3). It is the sampling error of an orbit that both codes flag ill-conditioned for both forms."
      % (e(max(float(H["P_R_rel_s1"]), float(H["P_V_rel_s1"]), float(H["P_R_rel_s2"]), float(H["P_V_rel_s2"]))), sum(1 for x in h_pairs if x > 0.01), len(h_pairs)))
    w("- **Altered rows (section 6).** Handed %d altered copies of two development rows, the codes give the same outcome on %d and a different one on %d: one where the second code reads an entry that the text lists as not read (`twist.status`; kind (a), no effect on any of the 879 orbits), and six where the library departs from cases 1 to 3 of the text for entries that are not numbers (kind (c), all six known from section 7 of the library's README)."
      % (len(alt["rows"]), sum(1 for r in alt["rows"] if r["judgement"].startswith("same")), sum(1 for r in alt["rows"] if not r["judgement"].startswith("same"))))
    w("- **Is the rule's result usable?** T_text: yes, at the default, with the limit that both codes use the same Taylor integrator package at the same tolerance (section 8). T_own: the number follows from the rule, and it is an extreme of one seed on one ill-conditioned orbit; section 4.3 gives what further seeds do.")
    w("")
    w("## 2. What was compared, and how")
    w("")
    w("| Item | File | SHA-256 |")
    w("|---|---|---|")
    for k, v in S["checksums_equal_to_second_code_SHA256_txt"].items():
        w("| second code or input, equal to the second code's `SHA256.txt` | `%s` | `%s` |" % (k, v))
    w("| library | `experiments/132_round4_rule/r4_rule.py` | `%s` |" % S["library_r4_rule_py_sha256"])
    w("| rule text (read, not changed) | `experiments/132_round4_rule/RULE_TEXT_ROUND4.md` | `%s` |" % sha(ROOT / "experiments" / "132_round4_rule" / "RULE_TEXT_ROUND4.md"))
    w("| fresh library run, development | `results/136_round4_second_code/compare/lib_dev.csv` | `%s` |" % S["lib_dev_csv_sha256"])
    w("| fresh library run, stand-ins | `results/136_round4_second_code/compare/lib_standin.csv` | `%s` |" % S["lib_standin_csv_sha256"])
    w("")
    w("- **Order of the steps.** The checksums of the second code's two tables were compared with its `SHA256.txt` first (file times: tables 13:26:42 and 13:27:42, `SHA256.txt` 13:27:42 on 27 December). Then the library was run, then the tables were set side by side. That the second code's tables were written before any comparison rests on those file times and on the second-code author's report; this comparison cannot show more than that the files are the ones whose checksums were stored.")
    w("- **Library run.** `lib_run.py` calls `r4_rule.predict(orb, twist, K, m)` with every default (registered cloud seed 1, second cloud seed 2) on each line of `dev_prep.jsonl` (855) and `standin_prep.jsonl` (24), three worker processes. All 879 calls returned without an error. CPU per orbit: median %.2f s (development), as in the library's own tables." % float(np.median([float(r["cpu_total"]) for r in lib.values()])))
    w("- **Relative difference:** |second code / library - 1|; for \"library seed 2 against seed 1\", |seed 2 / seed 1 - 1|. The 99 % point is `numpy.percentile` with linear interpolation; for a set of fewer than 100 orbits it lies between the two largest values.")
    w("- **Quantities.** Per cloud: P_R, P_V, rho_geo, rho_res, E_perp, the cap 1.41 / E_perp (for the library's second cloud the cap is formed here from E_perp). Without a cloud: rho_S2. Also compared and listed in `summary_round1.json`: kappa_1, kappa_2, kappa_exact, the radii and E_perp read at the shares 0.45 and 0.55, the two conditioning factors, the weight share of each carrier, the weight of the rays with a positive level, the smallest ratio of singular values.")
    w("- **Stand-ins.** The design names \"the stand-in orbits with light masses\"; all 24 stand-ins are such orbits (12 with light masses of 3e-5 to 3e-4, class \"light\", out of scope; 12 with 0.005 to 0.05, class \"medium\", in scope). Both classes are in every maximum below.")
    w("- Files of this comparison: section 9.")
    w("")
    w("## 3. The text's directions: second code against library")
    w("")
    w("### 3.1 Seed 1 against seed 1 (the registered cloud)")
    w("")
    w(table(D, "text_seed1", ["P_R", "P_V"], e, "1e-4"))
    w("")
    w("### 3.2 Seed 2 against seed 2 (the second cloud)")
    w("")
    w(table(D, "text_seed2", ["P_R", "P_V"], e, "1e-4"))
    w("")
    w("### 3.3 The other quantities, and where the differences sit")
    w("")
    w("| Quantity | 855 development: median | 99 % point | largest (orbit) | 24 stand-ins: largest (orbit) | orbits beyond 1e-4 (of 879) |")
    w("|---|---|---|---|---|---|")
    for comp, tag in (("text_seed1", "seed 1"), ("text_seed2", "seed 2")):
        for q in ("rho_geo", "rho_res", "E_perp", "cap"):
            d, s = D[comp][q]["all 855 development"], D[comp][q]["all 24 stand-ins"]
            w("| %s, %s | %s | %s | %s (%s) | %s (%s) | %d |" % (QN[q], tag, e(d["median"]), e(d["p99"]), e(d["max"]), d["argmax"], e(s["max"]), s["argmax"].replace("r4standin-", ""), d["beyond_default"] + s["beyond_default"]))
    for q in ("rho_S2", "kappa_exact", "P_R_share_045", "P_R_share_055", "P_V_share_045", "P_V_share_055", "conditioning_factor_R", "conditioning_factor_V"):
        d, s = D["no_cloud_and_other_seed1"][q]["all 855 development"], D["no_cloud_and_other_seed1"][q]["all 24 stand-ins"]
        w("| %s | %s | %s | %s (%s) | %s (%s) | %d |" % (q + (" (no cloud)" if q in ("rho_S2", "kappa_exact") else ", seed 1"), e(d["median"]), e(d["p99"]), e(d["max"]), d["argmax"], e(s["max"]), s["argmax"].replace("r4standin-", ""), d["beyond_default"] + s["beyond_default"]))
    w("")
    w("- Largest difference of any cloud quantity, either seed, per orbit: above 1e-12 on %d of 879 orbits, above 1e-9 on %d, above 1e-7 on %d, above 1e-6 on %d, above 1e-5 on %d, above 1e-4 on %d."
      % tuple(counts_above[t] for t in (1e-12, 1e-9, 1e-7, 1e-6, 1e-5, 1e-4)))
    w("- **The differences above 1e-9 belong to three sets: A and devA (the opened catalogue family) and devR2b (the equal-mass set).** Every other development set stays below 6e-10 and the stand-ins below 1.4e-11. These are the sets for which the library's own tables (`results/132_round4_rule/dev_tolerance_per_orbit.csv`) show the largest change when the integrator tolerance is 1e-15 or the starting state is changed by a relative 1e-13 (largest 2.1e-05 for E_perp). Orbit by orbit, over the 855 development orbits, the rank correlation (Spearman) between the difference of the two codes in E_perp and the library's own change of E_perp is 0.93 (integrator tolerance) and 0.88 (starting state). On each of the twelve orbits with the largest difference, the difference of the two codes in E_perp is at most 0.6 times the larger of those two changes of the library; on A#025, the largest, the two codes differ by 6.9e-06, and the library by itself by 5.1e-06 (tolerance) and 1.2e-05 (starting state). Of the 127 development orbits on which the two codes differ by more than 1e-9 in E_perp, 11 differ by more than the library's larger change, by a factor 2.2 at most.")
    w("- kappa_exact, which uses no ray and no line, differs by 6.9e-06 on A#025 as well. The differences therefore arise before the cloud, in the states, the flow matrices or the mode vectors, and not in step R4-6 or in the level rule. Which of those three it is was not separated.")
    w("- Reading: the differences are of the size that the text announces for another way of integrating (section 6 of the text), on the orbits for which it announces them. This is not a difference of kind (a), (b) or (c): no orbit is beyond the tolerance.")
    w("")
    w("## 4. Own directions: the second code's own cloud against the library's registered cloud")
    w("")
    w("The second code's variant: numpy `Generator(PCG64(136004))`, four standard normal numbers per ray in an orthonormal basis of the reduced normal space, 2,048 phases x 1,024 directions. The library's cloud is that of the text, seed 1.")
    w("")
    w("### 4.1 Distribution")
    w("")
    w(table(D, "own_vs_library_seed1", ["P_R", "P_V"], pc, "1 %"))
    w("")
    w("| Quantity | 855 development: median | 99 % point | largest (orbit) | 24 stand-ins: median | largest (orbit) | orbits beyond 1 % (of 879) |")
    w("|---|---|---|---|---|---|---|")
    for q in ("rho_geo", "rho_res", "E_perp", "cap"):
        d, s = D["own_vs_library_seed1"][q]["all 855 development"], D["own_vs_library_seed1"][q]["all 24 stand-ins"]
        w("| %s | %s | %s | %s (%s) | %s | %s (%s) | %d |" % (QN[q], pc(d["median"]), pc(d["p99"]), pc(d["max"]), d["argmax"], pc(s["median"]), pc(s["max"]), s["argmax"].replace("r4standin-", ""), d["beyond_default"] + s["beyond_default"]))
    w("")
    w("- Orbits above 0.5 %: " + "; ".join("%s (P_R %s, P_V %s)" % (i, pc(a), pc(b)) for i, a, b in above_half) + ". Each carries the flag \"ill-conditioned\" for the form that is above 0.5 %.")
    w("- Largest difference on an orbit without that flag for either form (%d orbits): %s (%s)." % (len(non_ill), pc(f_own(top_non_ill)), top_non_ill["id"]))
    w("- With the difference taken the other way round, |library / own - 1|, the largest is %s (H#039)." % pc(T["own_forms_symmetric"]["value"]))
    w("- **Flags of the own cloud against the library's registered cloud:** the two cap flags, the two ill-conditioned flags and the sign-definite carrier flag are equal on all 879 orbits. The carrying line differs on two orbits, with the same class: " +
      "; ".join("%s, %s: library %s, own cloud %s" % (v["list_library_second"][0][0], k, v["list_library_second"][0][1], v["list_library_second"][0][2]) for k, v in exo.items() if v["orbits_that_differ"]) + ".")
    w("")
    w("### 4.2 H#039, the one orbit beyond 1 %")
    w("")
    w("| | library | second code |")
    w("|---|---|---|")
    w("| P_R, seed 1 | %s | %s (relative difference %s) |" % (H["P_R_lib_s1"], H["P_R_sec_s1"], e(float(H["P_R_rel_s1"]))))
    w("| P_R, seed 2 | %s | %s (%s) |" % (H["P_R_lib_s2"], H["P_R_sec_s2"], e(float(H["P_R_rel_s2"]))))
    w("| P_V, seed 1 | %s | %s (%s) |" % (H["P_V_lib_s1"], H["P_V_sec_s1"], e(float(H["P_V_rel_s1"]))))
    w("| P_R, own directions | | %s (%s against the library's seed 1) |" % (H["P_R_sec_own"], pc(float(H["P_R_rel_own"]))))
    w("| P_V, own directions | | %s (%s) |" % (H["P_V_sec_own"], pc(float(H["P_V_rel_own"]))))
    w("| P_R read at the shares 0.45 and 0.55; factor | %s, %s; %.3f | factor %.3f |" % (H["P_R_share_045_lib"], H["P_R_share_055_lib"], float(H["conditioning_factor_R_lib"]), float(H["conditioning_factor_R_sec"])))
    w("| P_V read at the shares 0.45 and 0.55; factor | %s, %s; %.3f | factor %.3f |" % (H["P_V_share_045_lib"], H["P_V_share_055_lib"], float(H["conditioning_factor_V_lib"]), float(H["conditioning_factor_V_sec"])))
    w("| library seed 2 against seed 1 | %s (the largest of the 855) | |" % pc(float(H["P_R_rel_lib_s2_s1"])))
    w("")
    w("- With the text's directions the codes agree on H#039 to the 13th digit, so the second code computes this orbit as the library does. The 1.10 % is a difference between two clouds.")
    w("- The orbit is flagged ill-conditioned for both forms by both codes: P_R changes by a factor %.2f and P_V by a factor %.2f between the shares 0.45 and 0.55, so that a shift of the share by about 0.002 is enough to move the radius by 1 %%. The cap is not the smaller radius; P_V = P_R / 2 on this orbit (one single-mode line of order 4 carries both levels), which is why both forms show the same relative difference."
      % (float(H["conditioning_factor_R_lib"]), float(H["conditioning_factor_V_lib"])))
    w("")
    w("### 4.3 Further seeds (supplementary; not part of the rule for T_own)")
    w("")
    w("The second-code author tried one seed of the own generator. To see whether 1.10 % is usual for H#039, two runs were made here on development orbits, without editing either code:")
    w("")
    w("- `own_seeds.py`: the second code's own-directions cloud (its function `predict` with other seeds of numpy PCG64) with the stored seed 136004 and 16 further seeds (136005 to 136020) on the %d development orbits that carry an ill-conditioned flag, and with the stored seed and 4 further seeds on every 14th other development orbit (%d orbits). The stored seed gave the stored table's value again on %d of %d orbits."
      % (len(ill_ids), n_samp_orb, stored_repro[0], stored_repro[1]))
    w("- `text_seeds.py`: the library's cloud with the text's generator and the seeds 1 and 3 to 18 on the same %d flagged orbits (seed 2 is in the main run). Seed 1 gave the stored value again on %d of %d." % (len(ill_ids), seed1_repro[0], seed1_repro[1]))
    w("")
    w("Signed difference to the library's registered cloud (seed 1), value / seed 1 - 1, per flagged orbit and form:")
    w("")
    w("| Orbit | form | flag of the form | factor 0.55 / 0.45 | text's generator, 18 seeds: mean | standard deviation | own generator, 17 seeds: mean | standard deviation | largest abs | seeds beyond 1 % | largest difference between two text seeds |")
    w("|---|---|---|---|---|---|---|---|---|---|---|")
    for i, q, fl, fac, ntx, mtx, stx, now, mow, sow, mx, nb, ptt in seed_rows:
        w("| %s | %s | %s | %.2f | %+.3f %% | %.3f %% | %+.3f %% | %.3f %% | %.3f %% | %d of %d | %.3f %% |" % (i, q[-1], fl, fac, 100 * mtx, 100 * stx, 100 * mow, 100 * sow, 100 * mx, nb, now, 100 * ptt))
    w("")
    w("(The 18 text seeds include seed 1 itself, whose difference is 0.)")
    w("")
    w("- **H#039.** Over 17 seeds of the own generator the difference to the library's seed 1 has the mean %+.2f %% and the standard deviation %.2f %%; over 18 seeds of the text's generator, %+.2f %% and %.2f %%. The two generators give the same distribution within what 17 and 18 seeds can show (difference of the means %.2f %%, about %.1f standard errors). **The library's registered cloud of H#039 is a high draw of the text's own generator** (%.1f standard deviations above the mean of the 18), and seed 2 is higher still. The stored own seed is the lowest of the 17 own seeds. Between two seeds of the text's generator the radius of H#039 differs by more than 1 %% for %d of %d pairs, 1.25 %% at most."
      % (100 * h_own.mean(), 100 * h_own.std(ddof=1), 100 * h_txt.mean(), 100 * h_txt.std(ddof=1), 100 * abs(h_txt.mean() - h_own.mean()),
         abs(h_txt.mean() - h_own.mean()) / np.sqrt(h_txt.var(ddof=1) / len(h_txt) + h_own.var(ddof=1) / len(h_own)), -h_txt.mean() / h_txt.std(ddof=1),
         sum(1 for x in h_pairs if x > 0.01), len(h_pairs)))
    w("- **The 16 further own seeds on the %d flagged orbits (%d values, the larger of the two forms, H#039 among them):** none beyond 1 %%, largest %.2f %% (H#039). So of %d values (%d flagged orbits x 17 own seeds) one is beyond 1 %%: H#039 with the stored seed."
      % (len(ill_ids), len(ill_further), 100 * ill_further.max(), 17 * len(ill_ids), len(ill_ids)))
    w("- **Every 14th other orbit, 5 own seeds (%d values):** median %.3f %%, 99 %% point %.3f %%, largest %.3f %%; none above 0.5 %%." % (len(samp), 100 * np.median(samp), 100 * np.percentile(samp, 99), 100 * samp.max()))
    big_pairs = ["%s form %s (%.2f %%)" % (r_[0], r_[1][-1], 100 * r_[12]) for r_ in seed_rows if r_[12] > 0.01 and not (r_[0] == "H#039" and r_[1] == "P_V")]
    sds = [100 * r_[6] for r_ in seed_rows if r_[2] == "1"]
    w("- Reading: on the orbits measured, a code with its own directions stays within 1 %% of the registered cloud except on an orbit that carries the flag ill-conditioned. For a flagged form one cloud of 2,048 x 1,024 rays has a standard deviation of %.2f %% to %.2f %% (text's generator, 18 seeds), and two clouds of the text's own generator differ by more than 1 %% for at least one pair of the 18 seeds on: %s. The largest difference that the rule reads depends on the seed that happened to be stored. This was measured on 11 flagged development orbits; how many orbits of a test family carry the flag is not known here."
      % (min(sds), max(sds), "; ".join(big_pairs)))
    w("")
    w("## 5. Library seed 2 against library seed 1 (reference)")
    w("")
    w(table(D, "library_seed2_vs_seed1", ["P_R", "P_V"], pc, "1 %"))
    w("")
    w("- These are the numbers of section 6 of the text (0.061 %, 0.23 %, 0.48 % for P_R; 0.064 %, 0.25 %, 0.48 % for P_V), found again with the fresh run. The second code's seed 2 against its seed 1 gives the same distribution (the two differ by 2.1e-07 at most in this difference).")
    w("- **The error of a cloud has the same sign on most orbits of a set.** The text's cloud uses the same normal numbers for every orbit, and so does the second code's own generator. Mean signed difference of P_R and the share of orbits with a negative difference, per development set:")
    w("")
    w("| Set | orbits | library seed 2 / seed 1 - 1: mean | share negative | own cloud / library seed 1 - 1: mean | share negative |")
    w("|---|---|---|---|---|---|")
    for g, n, am, an, bm, bn in sign_rows:
        w("| %s | %d | %+.3f %% | %.2f | %+.3f %% | %.2f |" % (g, n, 100 * am, an, 100 * bm, bn))
    w("")
    w("  A set statistic such as a median therefore does not average the cloud error away: it moves by the set's mean, here up to about 0.13 %. This is small against the 1 % of evaluations 3 and 4, and it is covered by evaluation 5 only as far as one further seed shows it.")
    w("")
    w("## 6. Flags, counts and abstentions")
    w("")
    w("### 6.1 On the 879 orbits")
    w("")
    w("| Item (registered cloud unless said otherwise) | orbits on which library and second code differ |")
    w("|---|---|")
    for k, v in ex.items():
        w("| %s | %d |" % (k, v["orbits_that_differ"]))
    w("")
    fd, fs = S["flag_counts_library_development"], S["flag_counts_library_standins"]
    w("- Counts of the library, equal to those of the second code: the cap is the smaller radius on %d (form R) and %d (form V) of the 855 development orbits and on %d and %d of the 24 stand-ins; ill-conditioned on %d and %d development orbits and on no stand-in; a sign-definite line carries the level of rho_geo on %d and %d."
      % (fd["cap_binds_R"], fd["cap_binds_V"], fs["cap_binds_R"], fs["cap_binds_V"], fd["ill_conditioned_R"], fd["ill_conditioned_V"], fd["definite_carrier_R"], fs["definite_carrier_R"]))
    w("- Ill-conditioned, form R: %s. Form V: %s. The same orbits in both codes." % (", ".join(S["ill_conditioned_ids_library"]["ill_conditioned_R"]), ", ".join(S["ill_conditioned_ids_library"]["ill_conditioned_V"])))
    w("- Status: \"radius\" on 879 of 879 in both codes; no abstention, no error, no cloud without a value. The flags that the library does not compute for its second cloud (ill-conditioned, carriers) could not be compared for seed 2.")
    w("- **Hull vertices.** The library's count is larger on %d orbits, equal on %d, smaller on %d. The library counts the vertices of the upper hull, from the smallest to the largest h_1, of the points left after the points of each phase are reduced to those that no other point of the same phase exceeds in both coordinates; the second code counts the chain from the point of largest h_1 to the point of largest h_2 over all points. Every E_perp agrees (section 3), so both lists hold every vertex at which a ray attains its largest value. The text prints the library's count in section 7 (856 and 331) and does not define it."
      % (S["hull_vertices"]["library_larger_on"], S["hull_vertices"]["equal_on"], S["hull_vertices"]["second_larger_on"]))
    w("")
    w("### 6.2 On altered rows: the cases of section 4.2 of the text")
    w("")
    w("No case of an abstention occurs on the 879 orbits, so `altered_inputs.py` hands both codes %d altered copies of the rows devH#008 (orbit B of the text) and D#000 (K = 3). The altered rows are made up; none of their numbers is a prediction for an orbit." % len(alt["rows"]))
    w("")
    w("| No. | Base row | Alteration | Case aimed at | Library | Second code | Same outcome |")
    w("|---|---|---|---|---|---|---|")
    for r in alt["rows"]:
        lo = r["lib_outcome"] + ((", case %s" % r["lib_case"]) if r["lib_outcome"] == "abstain" else "") + ((": " + r["lib_reason"].split(":")[0]) if r["lib_outcome"] == "error raised" else "")
        so = r["sec_outcome"] + ((", case %s" % r["sec_case"]) if r["sec_outcome"] in ("abstain", "failed") else "")
        same = "yes" if r["judgement"].startswith("same") else "**no**"
        if r["judgement"].startswith("same: both give"):
            same = "yes (numbers to %s)" % e(r["largest_relative_difference"])
        w("| %d | %s | %s | %s | %s | %s | %s |" % (r["n"], r["base_row"], r["alteration"], r["case_aimed_at"], lo, so, same))
    w("")
    lp = alt["lines_of_step_R4_7"]
    w("- **Same outcome on %d of %d rows.** Where both give radii (rows with made-up K and m from 1 to 7, a reversed stored sign, a twist matrix of 0, an angle read as 1 minus itself, whole numbers given as doubles) the numbers agree to 2e-12 and every flag is equal; with a twist matrix of 0 both give the cap for both forms, the cap flags 1 and no value for rho_S2; with the stored sign reversed both use the stored sign and report the difference. In case 3 both still return rho_S2 and it agrees to 8e-16."
      % (sum(1 for r in alt["rows"] if r["judgement"].startswith("same")), len(alt["rows"])))
    w("- **The list of lines of step R4-7** of both codes, for %d made-up pairs of angles with K from 1 to 7 and m from -9 to 9 (%d of them with k . omega equal to an admitted whole number exactly): the lists (k_1, k_2, n, d in order), the classes and the test \"on a line\" are equal in every trial."
      % (lp["trials"], lp["trials_on_a_line_library"]))
    w("- The seven rows with different outcomes are diagnosed in section 7. Not run, in either code: the cases 5, 6, 8, 9, 10 (through the whole prediction), 13, 15, 16, 17, 21 and 22.")
    w("")
    w("## 7. Diagnosis by kind")
    w("")
    w("**No orbit is beyond the default tolerance for the text's directions, and no flag and no abstention differs on the 879 orbits.** The items below are the one orbit beyond 1 % for own directions, the count of hull vertices, and the altered rows.")
    w("")
    w("**Kind (a), a fault of the second code: one item, on a made-up row.**")
    w("")
    w("- (a1) Row 33 (devH#008 with `twist.status` set to \"failed\"): the library returns radii (P_R 0.02797...), the second code returns the status \"not_asked\" and no number. Section 2.1 of the text says that the prediction reads the listed entries of `orb` and `twist` \"and no others\", and lists `status` under \"Entries that are present and are not read\". The second code reads it. Its author reported this as a reading (text point 4). It changes no number of the 879 orbits (every row has the status \"ok\"), and the pipeline hands over no other row. It can be settled by a change of the second code or by the clarifying sentence (b3) below with the difference accepted; that is the coordinator's choice.")
    w("")
    w("**Kind (b), the text can be read two ways or is silent; proposed sentences that leave every value of the library unchanged.**")
    w("")
    w("- (b1) **Hull vertices (step R4-9, section 7).** Text: \"The largest value is attained at a vertex of the upper convex hull of the points; a code may use that\", and section 7 prints \"856\" and \"331\" vertices. The library counts its own working list (section 6.1); the second code took the chain from largest h_1 to largest h_2 (854 and 278). No radius depends on it. Proposed, in section 7 where the counts are printed: *\"The count of hull vertices is that of the library's working list (the upper hull, from the smallest to the largest h_1, of the points that are left when the points of each phase are reduced to those that no other point of the same phase exceeds in both coordinates). This text does not define the count; it enters no radius, and a second code need not find it.\"*")
    w("- (b2) **Tolerance (b) of section 6 of the text** (\"1 %\" for a code with its own normal numbers). It does not hold on H#039. Proposed, as a further bullet of section 6: *\"The independent second code with its own directions (experiment 136) differed from the registered cloud by 1.10 % on one development orbit (H#039, flagged ill-conditioned for both forms, factors 1.84 and 3.32), by 0.64 % at most on every other orbit, and by 0.37 % at most on the orbits without the flag. On H#039 two clouds of this text's generator differ by up to 1.25 % among the seeds 1 to 18. The 1 % of (b) is therefore not a bound for an orbit that carries the flag ill-conditioned.\"*")
    w("- (b3) **`twist.status` (section 2.1).** See (a1). Proposed, after the sentence on the entries not read: *\"The prediction does not read `twist.status`: handed a row whose status is not \\\"ok\\\", it computes as for any other row. Leaving such rows out is the task of the pipeline.\"*")
    w("- (b4) **The level rule, \"total weight\" (step R4-8).** The text does not say how the total is formed. Both codes took the last cumulated weight in the sorted order and the product (s x total) x (1 - 1e-12); no difference was seen. Proposed: *\"The total weight is the last cumulated weight in that order, and the threshold is formed as (s x total weight) x (1 - 1e-12), in this order.\"*")
    w("- (b5) **Order of the cases (section 4.2).** The text gives no order for an orbit to which two cases apply. The codes agree where it was run (row 29: K missing and the angles off, both count case 4). They would count differently an orbit to which case 9 and case 10 or 15 both apply (the library counts case 9 first, the second code case 10 or 15 first); both abstain in either reading. Not run. Proposed, below the table: *\"An orbit to which more than one case of an abstention applies is counted under the first of them in this order: 1, 2, 4, 8, 3, 9, 10, 15, 16.\"*")
    w("- (b6) **Step R4-6, point 1, \"exact in double precision and lies strictly between 0 and 1\"** (text point 13 of the second-code author). The sum floor(z / 2^11) + 1/2 is not a double when the floor is 2^52 or more, and for the floor 2^53 - 1 the rounded result is 1; both codes round alike and every u_a agrees (the expression of the text in numpy doubles gives exactly 1 for the floor 2^53 - 1, tried here). Proposed in place of that sentence: *\"The sum and the division are formed in double precision as written (when floor(z / 2^11) is 2^52 or more the sum is rounded to the nearest double, an exact half to the even neighbour; the division is exact). u_a lies above 0 and is at most 1.\"*")
    w("- (b7) **When rho_S2 is still computed (section 4.2).** The text says so for case 3. Both codes also return rho_S2 and kappa_exact in the abstentions that are decided after the projectors exist (cases 9, 10, 15, 16). Proposed, in case 3 or below the table: *\"rho_S2 and kappa_exact are returned whenever the projectors of step R4-5 exist, also when the forms abstain by case 3, 9, 10, 15 or 16.\"* (Read from both codes; run for case 3 only.)")
    w("")
    w("**Kind (c), the library departs from the text: on rows whose entries are not numbers. All were found before by the agent \"rule-strict\" (section 7 of the library's README); here they are run side by side with the second code.**")
    w("")
    w("- (c1) Row 23, K given as a text that is not a number (\"one\"): the library raises `ValueError`; case 3 of the text says that both forms abstain and that rho_S2 is still computed. The second code abstains under case 3.")
    w("- (c2) Row 25, m given as a list of one entry: the library raises `IndexError`; case 3 says abstain. The second code abstains under case 3.")
    w("- (c3) Row 24, K given as the truth value true: the library reads K = 1 and returns radii. The second code abstains under case 3.")
    w("- (c4) Rows 10, 11 and 15, a mass given as a text that reads as its number, `orb.u` given as the truth value true, the Krein signs given as texts: the library reads them as numbers and returns radii; cases 1 and 2 of the text say \"not a finite number\" and \"not +1 or -1\". The second code abstains under case 1 or 2.")
    w("- A preparation row written by the pipeline holds JSON numbers in every one of these entries, and K and m come from the pipeline's calculations, so none of these rows can occur unless the pipeline has a fault. If the library is not changed, a sentence in section 4.2 would close the gap: *\"The entries of section 2.1, K and m are JSON numbers. What a code does with an entry of another type (a text, a truth value, a list of another length) is not fixed by this text; the library raises an error for a K or an m that cannot be read as numbers, and such an orbit is counted as 'prediction failed'.\"* Whether the library or the text is changed is the coordinator's choice.")
    w("")
    w("**Not of any kind: H#039 with own directions.** Section 4.2 and 4.3: sampling error of an ill-conditioned orbit; the second code is not at fault and the library does not depart from the text. The rule of the design covers it by raising T_own.")
    w("")
    w("## 8. The tolerances by the rule of the design (notes/19_round4_design.md, section 4.8)")
    w("")
    w("| | default | largest measured difference | where | value by the rule |")
    w("|---|---|---|---|---|")
    w("| **T_text** (a code that follows the text) | 1e-4 | %s for a form (P_R, seed 2; %s with seed 1); %s for any cloud quantity (%s); %s for rho_S2 | %s | **1e-4** |"
      % (e(T["text_forms_seed2"]["value"]), e(T["text_forms_seed1"]["value"]), e(allq["value"]), allq["quantity"], e(T["text_rho_S2"]["value"]), allq["orbit"]))
    w("| **T_own** (a code with its own directions) | 1 %% | %.4f %% for P_R and P_V; no other quantity is larger | %s | **%.6f (1.101 %%)** |" % (100 * T["own_forms"]["value"], T["own_forms"]["orbit"], T["T_own"]))
    w("")
    w("- **Orbits beyond the defaults:** 0 of 879 beyond 1e-4 (text's directions, both seeds, every cloud quantity and rho_S2); 1 of 879 beyond 1 % (own directions: H#039). No set has more than 5 % of its orbits beyond a tolerance; the largest share is 1 of 64 in set H for own directions at the default.")
    w("- **T_text = 1e-4 is usable.** The largest measured difference is a factor %.0f below it (a factor %.0f for the two forms). The text fixes the number on these 879 orbits to that precision." % (1e-4 / allq["value"], 1e-4 / forms_text))
    w("- **Limit of that statement.** Both codes integrate with the same Taylor integrator package (heyoka) at the same tolerance 1e-18, with separately written equations and separately written code for every later step. The agreement therefore says little about what another integration method adds. Two measurements bear on it and both lie below 1e-4: the second-code author's run with scipy DOP853 on 10 development orbits and 2 stand-ins (1.2e-06 at most), and the library's own changes of tolerance and starting state on all 855 (2.1e-05 at most, E_perp). The margin against the larger of these is a factor 5, as section 6 of the text says.")
    w("- **T_own = 1.101 %% follows from the rule.** Evaluations 3 and 4 then use the library radii times %.6f and times %.6f. The value is set by one orbit with one seed; section 4.3 shows that it is a draw from a distribution whose largest value over 11 flagged orbits and 17 own seeds is this same 1.10 %%, and that two seeds of the text's own generator can differ by 1.25 %% on that orbit. The rule's result is usable as the registered band; it is not a bound on what another seed or another ill-conditioned orbit can show." % (1 - T["T_own"], 1 + T["T_own"]))
    import math as _m
    w("- The design (section 4.8, in the file as it stood at 14:00 GMT on 27 December; the sentence on the tolerances reads as it did at the start of this comparison) says that evaluations 3 and 4 shift a median x by 0.0044 dex. With T_own = 1.101 %% the shifts are %.4f dex (factor %.6f) and %.4f dex (factor %.6f)."
      % (_m.log10(1 + T["T_own"]), 1 + T["T_own"], abs(_m.log10(1 - T["T_own"])), 1 - T["T_own"]))
    w("- The design's T_own reads the difference as |second code / library - 1|. Read the other way round the same orbit gives 1.113 %. If the protocol states T_own with three digits it should say which ratio is meant and round up.")
    w("")
    w("## 9. Files")
    w("")
    w("Code, `experiments/136_round4_second_code/compare/`:")
    w("")
    w("| File | What it does |")
    w("|---|---|")
    w("| `lib_run.py` | the library on the input rows of the second code, both seeds |")
    w("| `compare.py` | checks the stored checksums, compares the fresh library run with the library's stored tables, sets the two codes side by side, forms the tolerances |")
    w("| `own_seeds.py` | further seeds of the second code's own generator (section 4.3) |")
    w("| `text_seeds.py` | further seeds of the text's generator through the library (section 4.3) |")
    w("| `altered_inputs.py` | both codes on altered rows; the lists of lines of both codes (section 6.2) |")
    w("| `report.py` | writes this report from the files below |")
    w("")
    w("Results, `results/136_round4_second_code/compare/`: `REPORT_round1.md` (this file); `per_orbit_round1.csv` (879 rows: both values and the relative difference of every quantity, the flags of both codes, the items that differ); `summary_round1.json` (every distribution per set, the lists behind the counts); `lib_dev.csv`, `lib_standin.csv` and their logs (the fresh library run); `own_seeds_per_orbit.csv`, `text_seeds_per_orbit.csv` and their logs; `altered_inputs_round1.csv`, `altered_inputs_round1.json` and the log; `SHA256.txt`.")
    w("")
    w("To repeat (about 25 minutes of wall time with three workers):")
    w("")
    w("```")
    w("cd <campaign folder>/experiments/136_round4_second_code/compare; export PYTHONDONTWRITEBYTECODE=1")
    w("PY=../../../.env/bin/python; R=../../../results/136_round4_second_code")
    w("$PY -B lib_run.py --input $R/inputs/standin_prep.jsonl --output $R/compare/lib_standin.csv --workers 3")
    w("$PY -B lib_run.py --input $R/inputs/dev_prep.jsonl --output $R/compare/lib_dev.csv --workers 3")
    w("$PY -B compare.py; $PY -B own_seeds.py --workers 3; $PY -B text_seeds.py --workers 3; $PY -B altered_inputs.py --workers 3; $PY -B report.py")
    w("```")
    w("")
    w("## 10. What was not checked, and what a reader should know")
    w("")
    w("- **Independence of the integration.** See section 8: one integrator package in both codes. Nothing was run here with another integrator.")
    w("- **Which step carries the 1e-6 differences** of sets A, devA and devR2b (states, flow matrices or mode vectors) was not separated; the evidence is the agreement of kappa_exact with the size of the differences and the rank correlation with the library's own sensitivity.")
    w("- **The second code was not read line by line.** Its functions for the inputs, the lines, the cloud and the level rule were read to map columns and to call it with other seeds. No review of its independence from the library was made beyond its author's statement.")
    w("- **The cases 5, 6, 8, 9, 10, 13, 15, 16, 17, 21 and 22** were not run through either code here. Proposal (b5) rests on reading the two codes, not on a run.")
    w("- **Flags of the second cloud** other than the two cap flags, and the carriers of the second cloud, are not computed by the library and were not compared.")
    w("- **Further seeds** were run on 11 flagged orbits and 61 others, not on all 855, and not on a stand-in.")
    w("- **K and m** on the 879 rows are only (1, (0, 0)) and (3, (2, 1)); other values were compared on made-up rows only (section 6.2).")
    w("- **Nothing on an orbit of a round-4 test family.** Periods, masses and conditioning there may differ from the development orbits; neither tolerance was measured there.")
    w("- **Processes.** Each run used three workers and one parent, and the runs followed one another. On three occasions a Python script that only reads tables (a few seconds each) was started while a run was still going, so that five processes of this task existed for a few seconds; short shell commands (listing and reading files) also ran beside the runs. The limit of four processes was exceeded in that sense and in no other.")
    w("- One machine, one set of library versions (Python 3.12, numpy 2.5.5, heyoka 7.15.0 by the second-code author's record).")
    w("")
    w("## Appendix: every cloud quantity per set")
    w("")
    for comp, title, fmt, dt in (("text_seed1", "Text's directions, seed 1 against seed 1", e, "1e-4"), ("text_seed2", "Text's directions, seed 2 against seed 2", e, "1e-4"),
                                 ("own_vs_library_seed1", "Second code's own directions against library seed 1", pc, "1 %"),
                                 ("library_seed2_vs_seed1", "Library seed 2 against library seed 1", pc, "1 %")):
        w("### %s" % title)
        w("")
        w(table(D, comp, ["rho_geo", "rho_res"], fmt, dt))
        w("")
        w(table(D, comp, ["E_perp", "cap"], fmt, dt))
        w("")
    w("### rho_S2 (no cloud), second code against library")
    w("")
    w("| Set | orbits | median | 99 % point | largest (orbit) | beyond 1e-4 |")
    w("|---|---|---|---|---|---|")
    for g in GROUPS:
        rs = [r for r in per if (g == "all 855 development" and not r["group"].startswith("standin")) or (g == "all 24 stand-ins" and r["group"].startswith("standin")) or r["group"] == g]
        v = np.array([float(r["rho_S2_rel"]) for r in rs])
        i = int(v.argmax())
        w("| %s | %d | %s | %s | %s (%s) | %d |" % (GNAME.get(g, g), len(rs), e(float(np.median(v))), e(float(np.percentile(v, 99))), e(float(v[i])), rs[i]["id"].replace("r4standin-", ""), int((v > 1e-4).sum())))
    w("")
    (OUT / "REPORT_round1.md").write_text("\n".join(L) + "\n")
    print("written", OUT / "REPORT_round1.md", len(L), "lines")


if __name__ == "__main__":
    main()
