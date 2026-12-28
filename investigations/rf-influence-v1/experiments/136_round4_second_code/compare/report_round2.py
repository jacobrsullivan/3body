"""Round 4, round 2 of the comparison (agent label compare-2, 27 December 2026): writes
results/136_round4_second_code/compare/REPORT_round2.md from the result files of round 2
(summary_round2.json, per_orbit_round2.csv, altered_inputs_round2.json, seeds_round2.json),
then SHA256_round2.txt. It computes nothing on an orbit.

    python -B report_round2.py
"""
from __future__ import annotations

import csv
import hashlib
import json
import pathlib
import sys

sys.dont_write_bytecode = True
HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[2]
OUT = ROOT / "results" / "136_round4_second_code" / "compare"
SEC = ROOT / "results" / "136_round4_second_code" / "second"

S = json.loads((OUT / "summary_round2.json").read_text())
ALT = json.loads((OUT / "altered_inputs_round2.json").read_text())
SEEDS = json.loads((OUT / "seeds_round2.json").read_text())
with (OUT / "per_orbit_round2.csv").open(newline="") as fh:
    ROWS = {r["id"]: r for r in csv.DictReader(fh)}
D = S["distributions"]
TOL = S["tolerances"]

DEV_SETS = ["A", "D", "C2", "L", "H", "U", "devA", "devD", "devC2", "devC2p", "devR2b", "devL", "devH"]
GROUPS = DEV_SETS + ["all 855 development", "stand-ins, light", "stand-ins, medium", "all 24 stand-ins"]
BOLD = ("all 855 development", "all 24 stand-ins")


def sha(p):
    return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()


def e(x):
    if x == 0:
        return "0"
    return "%.1e" % x


def pc(x, digits=3):
    return ("%." + str(digits) + "f %%") % (100.0 * x)


def short(i):
    return i.replace("r4standin-", "")


def gname(g):
    n = D["text, seed 1 against seed 1"]["P_R"][g]["orbits"]
    lab = {"stand-ins, light": "stand-ins, light class", "stand-ins, medium": "stand-ins, medium class"}.get(g, g)
    return ("**%s**" % lab) if g in BOLD else lab, n


def two_form_table(cname, fmt, default_words):
    out = ["| Set | orbits | P_R: median | 99 %% point | largest (orbit) | beyond %s | P_V: median | 99 %% point | largest (orbit) | beyond %s |" % (default_words, default_words),
           "|---|---|---|---|---|---|---|---|---|---|"]
    for g in GROUPS:
        lab, n = gname(g)
        cells = [lab, str(n)]
        for q in ("P_R", "P_V"):
            d = D[cname][q][g]
            cells += [fmt(d["median"]), fmt(d["p99"]), "%s (%s)" % (fmt(d["largest"]), short(d["orbit_of_largest"])), str(d["beyond_default"])]
        out.append("| " + " | ".join(cells) + " |")
    return "\n".join(out)


def quantity_table(cname, quantities, fmt, default_words):
    out = ["| Set | orbits | " + " | ".join("%s: median; 99 %% point; largest (orbit); beyond %s" % (q, default_words) for q in quantities) + " |",
           "|---|---|" + "---|" * len(quantities)]
    for g in GROUPS:
        lab, n = gname(g)
        cells = [lab, str(n)]
        for q in quantities:
            d = D[cname][q][g]
            cells.append("%s; %s; %s (%s); %d" % (fmt(d["median"]), fmt(d["p99"]), fmt(d["largest"]), short(d["orbit_of_largest"]), d["beyond_default"]))
        out.append("| " + " | ".join(cells) + " |")
    return "\n".join(out)


def overall(cname, q, g, fmt):
    d = D[cname][q][g]
    return "%s; %s; %s (%s)" % (fmt(d["median"]), fmt(d["p99"]), fmt(d["largest"]), short(d["orbit_of_largest"]))


L = []
A = L.append
chk = S["second_code_SHA256_txt"]
sh = S["sha256"]
v10 = S["second_code_1.1_against_1.0"]
lr = S["library_round2_run_against_round1_run"]
ls = S["library_round2_run_against_stored_tables"]
t1 = D["text, seed 1 against seed 1"]
t2 = D["text, seed 2 against seed 2"]
ow = D["own directions against library seed 1"]
l21 = D["library seed 2 against library seed 1"]
dev, sta = "all 855 development", "all 24 stand-ins"
h39 = ROWS["H#039"]
a25 = ROWS["A#025"]
T_own = TOL["T_own"]
n_alt = ALT["rows_total"]
same_alt = ALT["same_outcome"]
not_same = [r for r in ALT["rows"] if not r["same_outcome"]]
hseed = {(p["id"], p["form"]): p for p in SEEDS["per_orbit_and_form"]}
hp = hseed[("H#039", "R")]
cm = S["cloud_mean_of_mode_square_over_kappa_minus_1 (879 orbits, second code)"]
sg = S["signed_means_per_set"]
items = S["items_library_against_second_registered_cloud"]

A("# Round 4: the second code against the library, round 2 of the comparison")
A("")
A("*27 December 2026. Written by an AI research agent (label \"compare-2\") for the coordinator. Not reviewed by a mathematician or a statistician. "
  "Nothing here is a test result: every orbit is a development orbit of rounds 1 to 3 or a Lagrange stand-in of experiment 132. No orbit of a round-4 test family "
  "was read or computed on, no neighbour was integrated, no sealed file was opened, no frozen file was edited and no git command was run. No claim of novelty is made. "
  "Paths are relative to the campaign folder `investigations/rf-influence-v1/`. Round 1 of the comparison is `REPORT_round1.md` in the same folder; it is not changed.*")
A("")
A("## 1. Outcome in brief")
A("")
A("- **What changed since round 1.** The second-code author removed the five lines that read `twist.status` (r4second 1.1) and wrote both tables again. "
  "The library `r4_rule.py` and the rule text have the checksums of round 1. This round checks the second code's tables again from the start, runs the library again, "
  "and repeats the altered rows and the further seeds with the second code as it now stands.")
A("- **The stored checksums hold.** `second/SHA256.txt` (7 lines) equals the SHA-256 of `dev_second.csv`, `standin_second.csv`, the two round-1 tables, `r4second.py` and the two input files. "
  "This was checked before any cell of the tables was read.")
A("- **The second code's numbers did not change.** Version 1.1 against version 1.0, as written text, every column but the %d CPU columns: %d of %d cells differ on the 855 development orbits and the 24 stand-ins together "
  "(%d + %d cells compared)." % (v10["cpu_columns_left_out"], v10["cells_that_differ"], v10["cells_compared_development"] + v10["cells_compared_standins"],
                                 v10["cells_compared_development"], v10["cells_compared_standins"]))
A("- **Library.** `experiments/132_round4_rule/r4_rule.py`, SHA-256 `%s`, the same before and after the run of this round. Run again here on all 879 input rows, seed 1 and seed 2: "
  "%d cells differ from the fresh run of round 1 (%d cells, as text) and %d from the stored tables `dev_per_orbit.csv` and `standin_per_orbit.csv` (%d + %d cells, as doubles)."
  % (sh["library r4_rule.py"], lr["cells_that_differ"], lr["cells_compared"], ls["development"]["cells_that_differ"] + ls["stand-ins"]["cells_that_differ"],
     ls["development"]["cells_compared"], ls["stand-ins"]["cells_compared"]))
A("- **The text's directions (T_text).** Seed 1 against seed 1 and seed 2 against seed 2, 855 development orbits and 24 stand-ins: the largest relative difference of a form is %s (%s, %s); "
  "of any of the six cloud quantities %s (%s of %s); of rho_S2 %s. **No orbit is beyond the default 1e-4.** By the rule of the design **T_text = 1e-4**; the margin is a factor %.1f (a factor %.1f for the two forms)."
  % (e(max(TOL["text: forms, seed 1"]["value"], TOL["text: forms, seed 2"]["value"])), TOL["text: forms, seed 2"]["orbit"], "P_R, seed 2",
     e(TOL["text: every cloud quantity, both seeds"]["value"]), TOL["text: every cloud quantity, both seeds"]["column"].split(" ")[0], TOL["text: every cloud quantity, both seeds"]["orbit"],
     e(TOL["text: rho_S2"]["value"]), TOL["margin of T_text over the largest cloud quantity"], TOL["margin of T_text over the largest form"]))
A("- **Own directions (T_own).** The second code's own cloud against the library's registered cloud: median %s (P_R) and %s (P_V) on the development orbits; largest **%s on H#039, both forms**, the one orbit beyond the default 1 %%. "
  "By the rule of the design **T_own = %.6f (%s; unrounded %r)**. With that value every orbit is within tolerance."
  % (pc(ow["P_R"][dev]["median"]), pc(ow["P_V"][dev]["median"]), pc(TOL["own: forms"]["value"], 4), T_own, pc(T_own), T_own))
A("- **Flags and abstentions on the 879 orbits.** Both codes return a radius for both forms on every orbit. Every flag, carrying line, count of lines, Krein sign and count of turning points is equal. "
  "The count of hull vertices differs on %d orbits; it enters no radius." % items["count of hull vertices (enters no radius)"]["orbits_that_differ"])
A("- **Altered rows.** %d made-up rows (the 44 of round 1 and %d further ones): the same outcome on %d. The row of round 1 on which the second code refused (`twist.status` = \"failed\") now gives radii in both codes, "
  "equal to those of the unaltered row. The %d rows that still differ are the six of round 1 on which the library reads a text or a truth value as a number, or raises an error where case 3 of the text says abstain (kind (c))."
  % (n_alt, n_alt - 44, same_alt, len(not_same)))
A("- **Diagnosis.** No item of kind (a) remains. H#039 with own directions is the sampling error of an orbit that both codes flag ill-conditioned for both forms (section 4.2); the rule of the design covers it by raising T_own.")
A("- **agreement_reached: true** by the stated definition (no item of kind (a); every orbit within T_text = 1e-4 and T_own = %s). The limits of that statement are in sections 8 and 10." % pc(T_own))
A("")
A("## 2. What was compared, and how")
A("")
A("| Item | File | SHA-256 |")
A("|---|---|---|")
for name, lab in (("dev_second.csv", "second code 1.1, table"), ("standin_second.csv", "second code 1.1, table"),
                  ("dev_second_round1.csv", "second code 1.0, table of round 1"), ("standin_second_round1.csv", "second code 1.0, table of round 1"),
                  ("../../../experiments/136_round4_second_code/code/r4second.py", "second code 1.1"),
                  ("../inputs/dev_prep.jsonl", "input rows"), ("../inputs/standin_prep.jsonl", "input rows")):
    A("| %s; equal to the line of `second/SHA256.txt` | `%s` | `%s` |" % (lab, name.split("/")[-1], chk[name]["file"]))
A("| library (read, not changed) | `experiments/132_round4_rule/r4_rule.py` | `%s` |" % sh["library r4_rule.py"])
A("| rule text (read, not changed) | `experiments/132_round4_rule/RULE_TEXT_ROUND4.md` | `%s` |" % sh["RULE_TEXT_ROUND4.md"])
A("| library, fresh run of round 2, development | `compare/lib_dev_round2.csv` | `%s` |" % sh["lib_dev_round2.csv"])
A("| library, fresh run of round 2, stand-ins | `compare/lib_standin_round2.csv` | `%s` |" % sh["lib_standin_round2.csv"])
A("")
A("- **Order of the steps.** (1) `shasum` on the two tables and the other files of `second/SHA256.txt`; all seven equal. `second/WRITTEN_AT.txt` reads \"%s\"; the file times are 14:42 (`dev_second.csv`) and 14:43 (`standin_second.csv`, `SHA256.txt`) on 27 December. "
  "(2) The library run of this round, 14:48 to 15:05 GMT. (3) The tables side by side. That the second code's tables were written before any comparison of round 2 rests on those file times and on the author's report; "
  "this comparison shows only that the files are the ones whose checksums were stored." % S["second_code_WRITTEN_AT_txt"])
A("- **What the second code changed.** `diff` of `second/r4second_v1.0_round1.py.txt` (SHA-256 `%s`, the checksum that round 1 recorded for the second code) against `r4second.py`: "
  "seven lines added to the opening text, the version text, and in `predict` the five lines that returned \"not_asked\" replaced by a two-line comment. No other line differs."
  % sh["r4second_v1.0_round1.py.txt"])
A("- **Library run.** `lib_run.py` of round 1 (not changed) calls `r4_rule.predict(orb, twist, K, m)` with every default on each of the 855 + 24 input lines, three workers. "
  "All 879 calls returned without an error, status \"radius\". CPU per orbit: median %.2f s, largest %.2f s (development); median %.2f s (stand-ins)."
  % (S["library_run"]["cpu_total_median_development"], S["library_run"]["cpu_total_largest_development"], S["library_run"]["cpu_total_median_standins"]))
A("- **Scripts.** `compare_round2.py` was written anew for this round and does not import `compare.py` of round 1. Its per-orbit differences were then set beside `per_orbit_round1.csv`: "
  "%d of %d cells differ (%d columns: the six cloud quantities in four comparisons, and rho_S2)."
  % (S["cross_check_with_per_orbit_round1"]["cells_that_differ"], S["cross_check_with_per_orbit_round1"]["cells_compared"], S["cross_check_with_per_orbit_round1"]["columns"]))
A("- **Relative difference:** |second code / library - 1|; for \"library seed 2 against seed 1\", |seed 2 / seed 1 - 1|. The 99 % point is `numpy.percentile` with linear interpolation; for a set of fewer than 100 orbits it lies between the two largest values.")
A("- **Quantities.** Per cloud: P_R, P_V, the base radii rho_geo and rho_res, E_perp, the cap 1.41 / E_perp (the library stores no cap of its second cloud; it is formed here from E_perp). Without a cloud: the comparator rho_S2. "
  "Also compared (`summary_round2.json`): kappa_1, kappa_2, kappa_exact, the forms and E_perp read at the shares 0.45 and 0.55, the two conditioning factors, the weight share of each carrier, the weight of the rays that reach a line.")
A("- **Stand-ins.** The design names \"the stand-in orbits with light masses\". All 24 stand-ins are such orbits (class \"light\": 12 with light masses of 3e-5 to 3e-4, out of scope; class \"medium\": 12 with 0.005 to 0.05, in scope). "
  "Both classes are in every maximum. Their ids begin with `r4standin-`; they are development orbits of experiment 132 and not orbits of a round-4 test family. In the tables \"light-13\" stands for `r4standin-light-13`.")
A("- **K and m** on the 879 rows: K = 1, m = (0, 0) on %d; K = 3, m = (2, 1) on %d. The second code's own check on K (section 2.1 of the text) returns the K of the row on %d of 879."
  % (S["K_m_values"]["K=1, m=(0,0)"], S["K_m_values"]["K=3, m=(2,1)"], S["K_text_check_of_second_code_equals_K"]))
A("")
A("## 3. The text's directions: second code against library")
A("")
A("### 3.1 Seed 1 against seed 1 (the registered cloud)")
A("")
A(two_form_table("text, seed 1 against seed 1", e, "1e-4"))
A("")
A("### 3.2 Seed 2 against seed 2 (the second cloud)")
A("")
A(two_form_table("text, seed 2 against seed 2", e, "1e-4"))
A("")
A("### 3.3 The base radii, E_perp, the cap and the comparator")
A("")
A("Median; 99 % point; largest (orbit). The tables per set are in the appendix.")
A("")
A("| Quantity | 855 development, seed 1 | 855 development, seed 2 | 24 stand-ins, seed 1 | 24 stand-ins, seed 2 | orbits beyond 1e-4 |")
A("|---|---|---|---|---|---|")
for q in ("P_R", "P_V", "rho_geo", "rho_res", "E_perp", "cap"):
    nb = sum(D[c][q]["all 879"]["beyond_default"] for c in ("text, seed 1 against seed 1", "text, seed 2 against seed 2"))
    A("| %s | %s | %s | %s | %s | %d |" % (q, overall("text, seed 1 against seed 1", q, dev, e), overall("text, seed 2 against seed 2", q, dev, e),
                                         overall("text, seed 1 against seed 1", q, sta, e), overall("text, seed 2 against seed 2", q, sta, e), nb))
nc = D["no cloud, and further numbers of the registered cloud"]
for q in ("rho_S2", "kappa_exact"):
    A("| %s (no cloud) | %s | | %s | | %d |" % (q, overall("no cloud, and further numbers of the registered cloud", q, dev, e),
                                              overall("no cloud, and further numbers of the registered cloud", q, sta, e), nc[q]["all 879"]["beyond_default"]))
A("")
ta = S["text_orbits_above"]
A("- **Orbits whose largest difference (six cloud quantities, both seeds, and rho_S2) exceeds:** 1e-12, %d of 879; 1e-10, %d; 1e-9, %d; 1e-8, %d; 1e-7, %d; 1e-6, %d; 1e-5, %d; 1e-4, %d."
  % (ta["1e-12"], ta["1e-10"], ta["1e-09"], ta["1e-08"], ta["1e-07"], ta["1e-06"], ta["1e-05"], ta["0.0001"]))
pm = D["text, largest of every cloud quantity, both seeds, and rho_S2"]["per orbit"]
A("- **Largest per set** (the same maximum): " + "; ".join("%s %s" % (g, e(pm[g]["largest"])) for g in DEV_SETS) +
  "; stand-ins, light class %s; medium class %s." % (e(pm["stand-ins, light"]["largest"]), e(pm["stand-ins, medium"]["largest"])))
assert all(pm[g]["largest"] < 1e-9 for g in DEV_SETS + ["stand-ins, light", "stand-ins, medium"] if g not in ("A", "devA", "devR2b"))
assert TOL["text: forms, seed 2"]["column"] == "P_R text seed 2" and TOL["text: forms, seed 2"]["value"] >= TOL["text: forms, seed 1"]["value"]
assert TOL["text: every cloud quantity, both seeds"]["column"] == "cap text seed 1" and l21["P_R"][dev]["orbit_of_largest"] == "H#039"
assert h39["library: carrier of rho_geo: the line"] == h39["library: carrier of rho_res: the line"] == "4,0,1" and h39["library: carrier of rho_geo: its class"] == "single"
A("- Everything above 1e-9 belongs to sets A, devA and devR2b (the opened catalogue family and the equal-mass set). kappa_exact, which uses no ray, differs by %s on A#025, the orbit with the largest difference of E_perp and the cap (%s). "
  "So the differences arise before the cloud (states, flow matrices or mode vectors), not in the rays or the level rule. Round 1 measured a rank correlation of 0.93 and 0.88 between these differences and the library's own sensitivity to integrator tolerance and starting state; "
  "that measurement was not repeated here (the tables it used did not change)."
  % (e(float(a25["kappa_exact text"])), e(float(a25["E_perp text seed 1"]))))
A("- Every other number compared for the registered cloud (the forms and E_perp read at the shares 0.45 and 0.55, the conditioning factors, the weight shares of the carriers, kappa_1, kappa_2) agrees to %s at most (%s, %s)."
  % (e(TOL["text: every number compared"]["value"]), TOL["text: every number compared"]["column"].replace(" text", ""), TOL["text: every number compared"]["orbit"]))
A("")
A("## 4. Own directions: the second code's own cloud against the library's registered cloud")
A("")
A("The second code's third cloud replaces points 1 and 2 of step R4-6 by its own normal numbers (numpy PCG64, seed 136004, four numbers per ray in an orthonormal basis of the reduced normal space). "
  "The library's registered cloud (seed 1) is below the line. The differences of this section are differences between two clouds.")
A("")
A("### 4.1 Distribution")
A("")
A(two_form_table("own directions against library seed 1", pc, "1 %"))
A("")
oa = S["own_orbits_above"]
A("- **Orbits whose larger form difference exceeds:** 0.1 %%, %d of 879; 0.2 %%, %d; 0.3 %%, %d; 0.5 %%, %d; 0.75 %%, %d; 1 %%, %d."
  % (oa["0.001"], oa["0.002"], oa["0.003"], oa["0.005"], oa["0.0075"], oa["0.01"]))
A("- **Above 0.5 %:** " + "; ".join("%s (P_R %s, P_V %s; flagged ill-conditioned for form %s)" % (i, pc(a), pc(b), " and ".join(f for f, x in (("R", fr), ("V", fv)) if x == "1"))
                                   for i, a, b, fr, fv in S["own_orbits_above_half_percent"]) + ".")
bf = S["own_by_flag"]
A("- **By flag.** The %d orbits that carry a flag ill-conditioned for a form: median %s, largest %s. The %d orbits without: median %s, 99 %% point %s, largest %s (%s)."
  % (bf["orbits with an ill-conditioned flag"]["orbits"], pc(bf["orbits with an ill-conditioned flag"]["median"]), pc(bf["orbits with an ill-conditioned flag"]["largest"]),
     bf["orbits without"]["orbits"], pc(bf["orbits without"]["median"]), pc(bf["orbits without"]["p99"]), pc(bf["orbits without"]["largest"]), bf["orbits without"]["orbit_of_largest"]))
A("- **The other cloud quantities** (median; 99 %% point; largest), 855 development orbits: rho_geo %s; rho_res %s; E_perp and the cap %s. No quantity exceeds the 1.101 %% of the forms. Tables per set: appendix."
  % (overall("own directions against library seed 1", "rho_geo", dev, pc), overall("own directions against library seed 1", "rho_res", dev, pc),
     overall("own directions against library seed 1", "E_perp", dev, pc)))
A("- **Sign.** The own cloud lies below the registered cloud on %.0f %% of the development orbits (mean of own / library - 1: %s for P_R, %s for P_V). The library's second cloud also lies below the registered cloud more often than above "
  "(%.0f %%; mean %s for P_R). The same normal numbers serve every orbit of a cloud, so the differences of one cloud are not independent from orbit to orbit."
  % (100 * sg[dev]["own against library seed 1, P_R: share negative"], pc(sg[dev]["own against library seed 1, P_R: mean"]), pc(sg[dev]["own against library seed 1, P_V: mean"]),
     100 * sg[dev]["library seed 2 against 1, P_R: share negative"], pc(sg[dev]["library seed 2 against 1, P_R: mean"])))
A("- **Do the own directions have the law of the text's rays?** One check that uses the second code's table alone: the cloud mean of each mode square against its exact mean kappa_j (step R4-11 of the text), 879 orbits. "
  "Mean and standard deviation of (cloud mean / kappa_j - 1): mode 1: seed 1 %s and %s; seed 2 %s and %s; own %s and %s. Mode 2: seed 1 %s and %s; seed 2 %s and %s; own %s and %s. "
  "The mean offsets of the own cloud (%s at most in absolute value) are of the size of those of the two clouds of the text's generator (%s at most), and the spread over the orbits is alike. "
  "Each cloud has an offset of its own that most orbits share. This is a check of one moment, not of the whole distribution."
  % (tuple(pc(cm["mode %s, %s" % (j, t)][k]) for j in ("1", "2") for t in ("text, seed 1", "text, seed 2", "own directions") for k in ("mean", "standard_deviation"))
     + (pc(max(abs(cm["mode %s, own directions" % j]["mean"]) for j in ("1", "2"))),
        pc(max(abs(cm["mode %s, text, seed %s" % (j, t)]["mean"]) for j in ("1", "2") for t in ("1", "2"))))))
A("")
A("### 4.2 H#039, the one orbit beyond 1 %")
A("")
A("| | library | second code |")
A("|---|---|---|")
A("| P_R, seed 1 | %s | %s (relative difference %s) |" % (h39["P_R library seed 1"], h39["P_R second seed 1"], e(float(h39["P_R text seed 1"]))))
A("| P_R, seed 2 | %s | %s (%s) |" % (h39["P_R library seed 2"], h39["P_R second seed 2"], e(float(h39["P_R text seed 2"]))))
A("| P_V, seed 1 | %s | %s (%s) |" % (h39["P_V library seed 1"], h39["P_V second seed 1"], e(float(h39["P_V text seed 1"]))))
A("| P_R, own directions | | %s (%s against the library's seed 1) |" % (h39["P_R second own"], pc(float(h39["P_R own"]), 4)))
A("| P_V, own directions | | %s (%s) |" % (h39["P_V second own"], pc(float(h39["P_V own"]), 4)))
A("| P_R read at the shares 0.45 and 0.55; factor | %s, %s; %.3f | factor %.3f |" % (h39["P_R at share 0.45 library"], h39["P_R at share 0.55 library"],
                                                                                 float(h39["conditioning factor R library"]), float(h39["conditioning factor R second"])))
A("| P_V read at the shares 0.45 and 0.55; factor | %s, %s; %.3f | factor %.3f |" % (h39["P_V at share 0.45 library"], h39["P_V at share 0.55 library"],
                                                                                 float(h39["conditioning factor V library"]), float(h39["conditioning factor V second"])))
A("| library seed 2 against seed 1 | %s (the largest of the 855) | |" % pc(float(h39["P_R library seed 2 against 1"])))
A("")
A("- With the text's directions the two codes agree on H#039 to the 13th digit, so the second code computes this orbit as the library does. The 1.10 % is a difference between two clouds.")
A("- Both codes flag the orbit ill-conditioned for both forms: P_R changes by a factor %.2f and P_V by a factor %.2f between the shares 0.45 and 0.55. With the mean slope of P_R between those shares, a shift of the share by about 0.002 moves the radius by 1 %%. "
  "The cap is not the smaller radius, and P_V = P_R / 2 at the share 1/2 (the carrier of both levels is the line %s, a single-mode line of order 4, whose fraction is 1 in form R and 0.25 in form V), which is why both forms show the same relative difference."
  % (float(h39["conditioning factor R library"]), float(h39["conditioning factor V library"]), h39["library: carrier of rho_geo: the line"]))
A("- **Further seeds, run again in this round with r4second 1.1** (`seeds_round2.py`; supplementary, not part of the rule for T_own): the own generator with the stored seed and 16 further seeds, and the text's generator through the library with the seeds 1 to 18, on the 11 development orbits that carry a flag. "
  "All %d + %d values equal those that round 1 stored; the stored own seed gives the stored table's value on %d of %d orbits."
  % (SEEDS["own_rows_equal_to_round_1"], SEEDS["text_rows_equal_to_round_1"], SEEDS["stored_own_seed_gives_the_stored_table_on"][0], SEEDS["stored_own_seed_gives_the_stored_table_on"][1]))
A("")
A("Signed difference to the library's registered cloud, value / seed 1 - 1, per flagged orbit and form:")
A("")
A("| Orbit | form | flag of the form | factor 0.55 / 0.45 | text's generator, 18 seeds: mean | standard deviation | own generator, 17 seeds: mean | standard deviation | stored own seed | largest abs of the 16 further own seeds | own seeds beyond 1 % | text seeds: pairs that differ by more than 1 % | largest pair |")
A("|---|---|---|---|---|---|---|---|---|---|---|---|---|")
for p in SEEDS["per_orbit_and_form"]:
    A("| %s | %s | %d | %.2f | %+.3f %% | %.3f %% | %+.3f %% | %.3f %% | %+.3f %% | %.3f %% | %d of %d | %d of %d | %.3f %% |"
      % (p["id"], p["form"], p["flag_of_the_form_library"], p["conditioning_factor"], 100 * p["text_mean"], 100 * p["text_sd"], 100 * p["own_mean"], 100 * p["own_sd"],
         100 * p["stored_own_seed_signed"], 100 * p["own_largest_abs_without_the_stored_seed"], p["own_seeds_beyond_1pct"], p["own_seeds"],
         p["text_pairs_above_1pct"], p["text_pairs"], 100 * p["text_largest_pair"]))
A("")
A("(The 18 text seeds include seed 1, whose difference is 0. \"Largest pair\": the larger of two text clouds over the smaller, minus 1.)")
A("")
ov = SEEDS["own_values (11 orbits x 17 seeds, larger of the two forms)"]
A("- **H#039.** Over 17 own seeds the difference to the registered cloud has the mean %+.2f %% and the standard deviation %.2f %%; over 18 seeds of the text's generator %+.2f %% and %.2f %%. "
  "The difference of the two means is %.1f standard errors. The stored own seed (%+.3f %%) is the lowest of the 17; the largest of the 16 others is %.2f %%. "
  "A difference between two clouds has about 1.4 times the spread of one cloud, that is %.2f %% here, so the 1.10 %% is %.1f such standard deviations. "
  "Two clouds of the text's own generator differ by more than 1 %% on this orbit for %d of %d pairs of seeds, by %.2f %% at most."
  % (100 * hp["own_mean"], 100 * hp["own_sd"], 100 * hp["text_mean"], 100 * hp["text_sd"], abs(hp["difference_of_means_in_standard_errors"]), 100 * hp["stored_own_seed_signed"],
     100 * hp["own_largest_abs_without_the_stored_seed"], 100 * hp["text_sd"] * 2 ** 0.5, hp["stored_own_seed_in_sd_of_a_difference_of_two_text_clouds"],
     hp["text_pairs_above_1pct"], hp["text_pairs"], 100 * hp["text_largest_pair"]))
flagged_forms = {}
for p_ in SEEDS["per_orbit_and_form"]:
    if p_["flag_of_the_form_library"]:
        flagged_forms.setdefault(p_["id"], p_)                 # one flagged form per orbit (form R where both carry the flag)
n_ff = len(flagged_forms)
own_below = sum(p_["stored_own_seed_signed"] < 0 for p_ in flagged_forms.values())
text_below = sum(p_["text_mean"] < 0 for p_ in flagged_forms.values())
A("- **The 11 flagged orbits, 17 own seeds (%d values, the larger of the two forms):** %d beyond 1 %% (H#039 with the stored seed). On %d of the %d the stored own cloud lies below the registered cloud for the flagged form, "
  "and so does the mean of the 18 text seeds on %d of the %d: the registered cloud is a high draw on most of these orbits, and the 11 differences are not 11 independent draws (one set of normal numbers serves all orbits)."
  % (ov["n"], ov["beyond_1pct"], own_below, n_ff, text_below, n_ff))
A("- **Not run again in this round:** the part of round 1 on every 14th other development orbit (61 orbits, 5 own seeds: median 0.067 %, largest 0.243 %, by `REPORT_round1.md`). The calculation of the second code did not change, and its stored seed gave the stored values again on the 11 orbits run here.")
A("- **Reading.** On the orbits measured, a code with its own directions stays within 1 % of the registered cloud except on an orbit that carries the flag ill-conditioned; there one cloud of 2,048 x 1,024 rays has a standard deviation of 0.14 % to 0.32 % for the flagged form, "
  "and which seed happened to be stored decides whether 1 % is exceeded. How many orbits of a round-4 test family carry the flag is not known here.")
A("")
A("## 5. Library seed 2 against library seed 1 (reference)")
A("")
A(two_form_table("library seed 2 against library seed 1", pc, "1 %"))
A("")
A("- These are the numbers of section 6 of the rule text (P_R: median 0.061 %%, 99 %% point 0.23 %%, largest 0.48 %%). E_perp: %s (median; 99 %% point; largest), 855 development orbits."
  % overall("library seed 2 against library seed 1", "E_perp", dev, pc))
A("- Mean of seed 2 / seed 1 - 1 for P_R per set, in %: " + "; ".join("%s %+.3f" % (g, 100 * sg[g]["library seed 2 against 1, P_R: mean"]) for g in DEV_SETS) +
  ". The same for the own cloud against seed 1: " + "; ".join("%s %+.3f" % (g, 100 * sg[g]["own against library seed 1, P_R: mean"]) for g in DEV_SETS) +
  ". Within a set most orbits share the sign. Evaluations 3 and 4 of the design move every radius by one factor; a change that differs from orbit to orbit but has a common sign within a set is seen by evaluations 2 and 5 only.")
A("")
A("## 6. Flags, counts and abstentions")
A("")
A("### 6.1 On the 879 orbits")
A("")
A("| Item (registered cloud unless said otherwise) | orbits on which library and second code differ |")
A("|---|---|")
for name, v in items.items():
    A("| %s | %d |" % (name, v["orbits_that_differ"]))
A("")
fl = S["flag_counts_library"]
A("- **Counts** (library and second code alike): the cap is the smaller radius on %d (form R) and %d (form V) of the 855 development orbits and on %d and %d of the 24 stand-ins; ill-conditioned on %d and %d development orbits and on no stand-in; "
  "a sign-definite line carries the level of rho_geo on %d and %d."
  % (fl["the cap is the smaller radius, form R"]["development"], fl["the cap is the smaller radius, form V"]["development"], fl["the cap is the smaller radius, form R"]["stand-ins"],
     fl["the cap is the smaller radius, form V"]["stand-ins"], fl["ill-conditioned, form R"]["development"], fl["ill-conditioned, form V"]["development"],
     fl["a sign-definite line carries the level of rho_geo"]["development"], fl["a sign-definite line carries the level of rho_geo"]["stand-ins"]))
A("- Ill-conditioned, form R: %s. Form V: %s." % (", ".join(fl["ill-conditioned, form R"]["ids"]), ", ".join(fl["ill-conditioned, form V"]["ids"])))
A("- **Abstentions.** Status \"radius\" on 879 of 879 in both codes; no case of section 4.2 that ends in an abstention, no error, no cloud without a value (the second code's case column and its three cloud-case columns are empty on every row). "
  "Largest eigenvalue miss: %s (library), %s (second code); the limit of case 4 is 1e-4. Cases 7, 12 and 17: on no orbit in either code."
  % (e(S["eigenvalue_miss_largest"]["library"]), e(S["eigenvalue_miss_largest"]["second"])))
oi = S["items_second_own_cloud_against_library_registered_cloud"]
A("- **The second code's own cloud against the library's registered cloud** (two clouds): the five flags are equal on 879 of 879; the carrying line differs on %d orbit for rho_geo (%s) and on %d for rho_res (%s), with the same class each time."
  % (oi["carrier of rho_geo: the line"]["orbits_that_differ"], "; ".join("%s: %s against %s" % tuple(x) for x in oi["carrier of rho_geo: the line"]["list (id, library seed 1, second own)"]),
     oi["carrier of rho_res: the line"]["orbits_that_differ"], "; ".join("%s: %s against %s" % tuple(x) for x in oi["carrier of rho_res: the line"]["list (id, library seed 1, second own)"])))
A("- **Not comparable:** the library computes neither the flag ill-conditioned nor the carriers for its second cloud. The second code's counts of those flags for seed 2 equal its counts for seed 1 (%d, %d and %d + %d)."
  % (S["flag_counts_second"]["flag_ill_R_s2"]["development"], S["flag_counts_second"]["flag_ill_V_s2"]["development"],
     S["flag_counts_second"]["flag_signdef_carrier_s2"]["development"], S["flag_counts_second"]["flag_signdef_carrier_s2"]["stand-ins"]))
hv = S["hull_vertices"]
A("- **Hull vertices.** The library's count is larger on %d orbits, equal on %d, smaller on %d. Read in `r4_rule.py` (`shape_hull`, `_upper_hull`): the library counts the upper hull, from the smallest to the largest h_1, of the points that are left "
  "when the points of each phase are reduced to those that no other point of the same phase exceeds in both coordinates. The second code, by its author's report, counts the chain from the largest h_1 to the largest h_2. "
  "Every E_perp agrees to 6.9e-06 or closer. The text prints the library's count in section 7 and does not define it." % (hv["library_larger"], hv["equal"], hv["library_smaller"]))
A("")
A("### 6.2 On altered rows: the cases of section 4.2 of the text")
A("")
A("No abstention occurs on the 879 orbits, so `altered_inputs_round2.py` hands both codes %d altered copies of development rows. Rows 0 to 43 are the alterations of round 1, unchanged; rows 44 and after were added in this round. "
  "The altered rows are made up; none of their numbers is a prediction for an orbit. The second code is called as its command line calls it (three clouds, its check on K); in round 1 it was called with two clouds." % n_alt)
A("")
A("| No. | Base row | Alteration | Case aimed at | Library | Second code 1.1 | Same outcome |")
A("|---|---|---|---|---|---|---|")
for r in ALT["rows"]:
    lo = r["lib_outcome"]
    if lo == "abstain":
        lo = "abstain, case %s" % r["lib_case"]
    elif lo == "error raised":
        lo = "error raised: %s" % r["lib_reason"].split(":")[0]
    so = r["sec_outcome"]
    if so in ("abstain", "failed"):
        so = "%s, case %s" % (so, r["sec_case"])
    if r["same_outcome"]:
        same = "yes" + (" (numbers to %s)" % e(r["largest_relative_difference"]) if r.get("largest_relative_difference") is not None and r["lib_outcome"] == "radius" else "")
    else:
        same = "**no**"
    A("| %d | %s | %s | %s | %s | %s | %s |" % (r["n"], r["base_row"], r["alteration"], r["case_aimed_at"], lo, so, same))
A("")
r33, r0 = ALT["rows"][33], ALT["rows"][0]
st_rows = [r for r in ALT["rows"] if "twist.status" in r["alteration"]]
A("- **Same outcome on %d of %d rows** (round 1: 37 of 44). The only row whose outcome changed since round 1 is row 33." % (same_alt, n_alt))
A("- **`twist.status` (rows 33 and 44 to 47).** With the status set to \"failed\", removed, set to null or set to the number 7 (devH#008), and set to \"failed\" on D#000 (K = 3), both codes return radii. "
  "In the second code %d of %d columns differ from its result for the unaltered row in each of the %d rows (every column but the CPU columns, all three clouds). "
  "Row 33: library P_R %r and P_V %r; second code %r and %r; the numbers of the unaltered row in both."
  % (max(r["sec_columns_that_differ_from_the_unaltered_row"] for r in st_rows), st_rows[0]["sec_columns_compared_with_the_unaltered_row"], len(st_rows),
     r33["lib_P_R"], r33["lib_P_V"], r33["sec_P_R"], r33["sec_P_V"]))
assert (r33["lib_P_R"], r33["sec_P_R"], r33["sec_P_V"]) == (r0["lib_P_R"], r0["sec_P_R"], r0["sec_P_V"])
c10 = [r for r in ALT["rows"] if r["case_aimed_at"] == "10"]
sc = ALT["case_10_scan"]["smallest_moves_of_an_angle_onto_a_line (turns, id)"]
A("- **Case 10 was aimed at and not reached (rows %d to %d).** A stored angle of the development row nearest to a line of step R4-7 was moved onto the line exactly (k . omega equal to the admitted whole number in double precision). "
  "The smallest move among the 855 rows is %.1e turns (%s); it raises the eigenvalue miss to %.1e, above the 1e-4 of case 4, so both codes abstain under case 4 before the lines are formed (eigenvalue miss of the three rows: %s in the library; the second code's agree to %s). "
  "No development row lies near enough to a line (about 1.6e-5 turns) for case 10 to be reached through the whole prediction. The three rows show the two codes agreeing on case 4 and on the size of the miss."
  % (c10[0]["n"], c10[-1]["n"], sc[0][0], sc[0][1], c10[0]["lib_eig_miss"], ", ".join("%.3e" % r["lib_eig_miss"] for r in c10),
     e(max(abs(r["sec_eig_miss"] / r["lib_eig_miss"] - 1.0) for r in c10))))
lp = ALT["lines_of_step_R4_7"]
A("- **The list of lines of step R4-7** of both codes, for %d made-up pairs of angles with K from 1 to 7 and m from -9 to 9 (%d of them with k . omega equal to an admitted whole number exactly; `altered_inputs.lines_part` of round 1, run again): "
  "lists equal in %d, classes equal in %d, the test \"sits on a line\" equal in %d." % (lp["trials"], lp["trials_on_a_line_library"], lp["lists_equal"], lp["classes_equal"], lp["on_a_line_equal"]))
A("- Where both give radii (made-up K and m from 1 to 7, a reversed stored sign, a twist matrix of 0, an angle read as 1 minus itself, whole numbers given as doubles, any `twist.status`) the numbers agree to %s and every flag compared is equal. In case 3 both still return rho_S2 (to 8e-16); in cases 1, 2 and 4 neither does."
  % e(max(r["largest_relative_difference"] for r in ALT["rows"] if r["same_outcome"] and r["lib_outcome"] == "radius")))
A("- The %d rows with different outcomes (%s) are diagnosed in section 7 under kind (c). Not run, in either code: the cases 5, 6, 8, 9, 10 (through the whole prediction), 13, 15, 16, 17, 21 and 22."
  % (len(not_same), ", ".join(str(r["n"]) for r in not_same)))
A("")
A("## 7. Diagnosis by kind")
A("")
A("**No orbit is beyond the default tolerance for the text's directions, and no flag and no abstention differs on the 879 orbits.** What remains: the one orbit beyond 1 % for own directions, the count of hull vertices, and the altered rows.")
A("")
A("**Kind (a), a fault of the second code: none.**")
A("")
A("- The item of round 1 (a1: the second code returned \"not_asked\" for a row whose `twist.status` is not \"ok\") is closed. Version 1.1 does not read the entry; rows 33 and 44 to 47 give the same outcome and the same numbers in both codes, and no number of the 879 orbits changed (section 1).")
A("")
A("**Kind (b), the text can be read two ways or is silent.** The rule text has the checksum of round 1, so the sentences proposed there are still open. Each leaves every value of the library unchanged. Sentences (b4), (b5) and (b7) were checked in this round against the library's source (`weighted_levels`, the order of the returns in `predict`).")
A("")
A("- (b1) **Hull vertices (step R4-9, section 7).** Text: \"The largest value is attained at a vertex of the upper convex hull of the points; a code may use that\"; section 7 prints 856 and 331 vertices. The library counts its working list (section 6.1), the second code another chain (854 and 278 by its author). No radius depends on the count. "
  "Proposed, in section 7 where the counts are printed: *\"The count of hull vertices is that of the library's working list (the upper hull, from the smallest to the largest h_1, of the points that are left when the points of each phase are reduced to those that no other point of the same phase exceeds in both coordinates). This text does not define the count; it enters no radius, and a second code need not find it.\"*")
A("- (b2) **Tolerance (b) of section 6 of the text** (\"1 %%\" for a code with its own normal numbers) does not hold on H#039. Proposed, as a further bullet of section 6: "
  "*\"The independent second code with its own directions (experiment 136) differed from the registered cloud by 1.10 %% on one development orbit (H#039, flagged ill-conditioned for both forms, factors 1.84 and 3.32), by %.2f %% at most on every other orbit, and by %.2f %% at most on the orbits without the flag. "
  "On H#039 two clouds of this text's generator differ by up to %.2f %% among the seeds 1 to 18. The 1 %% of (b) is therefore not a bound for an orbit that carries the flag ill-conditioned.\"*"
  % (100 * max(S["own_orbits_above_half_percent"][1][1:3]), 100 * bf["orbits without"]["largest"], 100 * hp["text_largest_pair"]))
A("- (b3) **`twist.status` (section 2.1).** Both codes now take the reading \"not read\". The text still has no sentence that says what the prediction returns when a caller hands over such a row; the words in brackets (\"the pipeline calls the prediction only when it is 'ok'\") and the sentence of section 6 (\"the prediction is not asked for such an orbit\") led version 1.0 to the other reading. "
  "Proposed, after the sentence on the entries that are not read: *\"The prediction does not read `twist.status`: handed a row whose status is not 'ok', it computes as for any other row. Leaving such rows out is the task of the pipeline.\"*")
A("- (b4) **The level rule, \"total weight\" (step R4-8).** The text does not say how the total is formed nor the order of the product. Both codes take the last cumulated weight in the sorted order and form (s x total) x (1 - 1e-12) (read in both sources). "
  "Proposed: *\"The total weight is the last cumulated weight in that order, and the threshold is formed as (s x total weight) x (1 - 1e-12), in this order.\"*")
A("- (b5) **Order of the cases (section 4.2).** The text gives no order for an orbit to which two cases apply. Run: rows 29 and 48 to 50 (both count case 4). Read, not run: the library decides in the order 1, 2, 4, 8, 3, 9, 10, 15, 16; the second code, by its author's text point 7, counts cases 10 and 15 before case 9. Both abstain in either reading; only the reason counted would differ. "
  "Proposed, below the table: *\"An orbit to which more than one case of an abstention applies is counted under the first of them in this order: 1, 2, 4, 8, 3, 9, 10, 15, 16.\"* If this sentence is adopted the second code's order of cases 9, 10 and 15 would have to follow it; no row of this comparison reaches that difference.")
A("- (b6) **Step R4-6, point 1, \"exact in double precision and lies strictly between 0 and 1\".** The sum floor(z / 2^11) + 1/2 is not a double when the floor is 2^52 or more, and for the floor 2^53 - 1 the rounded result is 1 (second-code author's text point 13). "
  "Proposed in place of that sentence: *\"The sum and the division are formed in double precision as written (when floor(z / 2^11) is 2^52 or more the sum is rounded to the nearest double, an exact half to the even neighbour; the division is exact). u_a lies above 0 and is at most 1.\"* Not run in this round; the uniform numbers of the two codes were not compared one by one here.")
A("- (b7) **When rho_S2 is still computed (section 4.2).** The text says so for case 3. The library returns rho_S2 and kappa_exact in every abstention that is decided after the projector exists (read in `predict`); the second code likewise by its author's text point 8. Run for cases 1, 2, 3 and 4 only. "
  "Proposed, in case 3 or below the table: *\"rho_S2 and kappa_exact are returned whenever the projectors of step R4-5 exist, also when the forms abstain by case 3, 9, 10, 15 or 16.\"*")
A("")
A("**Kind (c), the library departs from the text: on rows whose entries are not JSON numbers.** The library file is the one of round 1, and the six rows give the outcomes of round 1. All were found before by the agent \"rule-strict\" (section 7 of the library's README, \"found, not changed\").")
A("")
for r in not_same:
    lo = "raises `%s`" % r["lib_reason"].split(":")[0] if r["lib_outcome"] == "error raised" else "returns radii (P_R %r)" % r["lib_P_R"]
    A("- Row %d, %s: the library %s; the second code abstains under case %s (\"%s\")." % (r["n"], r["alteration"], lo, r["sec_case"], r["sec_note"]))
A("- Cases 1, 2 and 3 of the text say \"not a finite number\", \"not +1 or -1\" and \"not whole numbers with K >= 1\"; for case 3 the text says abstain, while an error raised sends the orbit to the group \"prediction failed\" (case 24), which section 4.8 of the design treats differently from an abstention (the walk takes the next candidate). "
  "A preparation row written by the pipeline holds JSON numbers in every one of these entries, so none of these rows occurs unless the pipeline has a fault. Whether the library or the text is changed is the coordinator's choice. If the library is not changed, a sentence in section 4.2 would close the gap: "
  "*\"The entries of section 2.1, K and m are JSON numbers. What a code does with an entry of another type (a text, a truth value, a list of another length) is not fixed by this text; the library raises an error for a K or an m that cannot be read as numbers, and such an orbit is counted as 'prediction failed'.\"*")
A("")
A("**Of no kind: H#039 with own directions.** Section 4.2: sampling error of an orbit flagged ill-conditioned for both forms. The second code is not at fault (it agrees with the library to the 13th digit on this orbit with the text's directions) and the library does not depart from the text. The rule of the design covers it by raising T_own.")
A("")
A("## 8. The tolerances by the rule of the design (`notes/19_round4_design.md`, section 4.8)")
A("")
A("| | default | largest measured difference | where | value by the rule |")
A("|---|---|---|---|---|")
A("| **T_text** (a code that follows the text) | 1e-4 | %s for a form (P_R, seed 2; %s with seed 1); %s for any cloud quantity (cap, seed 1); %s for rho_S2 | A#025 | **1e-4** |"
  % (e(TOL["text: forms, seed 2"]["value"]), e(TOL["text: forms, seed 1"]["value"]), e(TOL["text: every cloud quantity, both seeds"]["value"]), e(TOL["text: rho_S2"]["value"])))
A("| **T_own** (a code with its own directions) | 1 %% | %s for P_R and P_V; no other cloud quantity is larger | H#039 | **%.6f (%s)** |" % (pc(TOL["own: forms"]["value"], 4), T_own, pc(T_own)))
A("")
ls_ = S["largest_share_of_a_set_beyond_a_default"]
A("- **Orbits beyond the defaults:** %d of 879 beyond 1e-4 (text's directions, both seeds, every cloud quantity and rho_S2); %d of 879 beyond 1 %% (own directions: H#039). "
  "**Orbits beyond the stated tolerances** (T_text = 1e-4, T_own = %s): %d and %d. No set has more than 5 %% of its orbits beyond a default; the largest share is %d of %d in set %s for own directions (%.1f %%)."
  % (len(S["orbits_beyond_default_text"]), len(S["orbits_beyond_default_own"]), pc(T_own), len(S["orbits_beyond_stated_tolerances"]["T_text"]), len(S["orbits_beyond_stated_tolerances"]["T_own"]),
     1, D["own, larger of the two forms"]["per orbit"][ls_["own"][1]]["orbits"], ls_["own"][1], 100 * ls_["own"][0]))
A("- **T_text = 1e-4 is usable.** The largest measured difference is a factor %.1f below it (a factor %.1f for the two forms). On these 879 orbits the text fixes the number to that precision."
  % (TOL["margin of T_text over the largest cloud quantity"], TOL["margin of T_text over the largest form"]))
A("- **Limit of that statement.** Both codes integrate with the same Taylor integrator package (heyoka) at the same tolerance 1e-18, with separately written equations and separately written code for every later step. The agreement therefore says little about what another integration method adds. "
  "Two measurements bear on it and both lie below 1e-4: the second-code author's run with scipy DOP853 on 10 development orbits and 2 stand-ins (1.2e-06 at most; reported again for version 1.1, not repeated here), and the library's own changes of tolerance and starting state on all 855 (2.1e-05 at most, E_perp; section 6 of the rule text). The margin against the larger of these is a factor 5.")
A("- **T_own = %s follows from the rule.** Unrounded: %r. Evaluations 3 and 4 then use the library radii times %.6f and times %.6f; they shift a median x by %.4f dex and %.4f dex, where section 4.8 of the design states 0.0044 dex for 1 %%. "
  "If the protocol states T_own with three digits it has to round up (1.11 %%): at 1.10 %% the orbit that sets it lies outside. The design reads the difference as |second code / library - 1|; with the library above the line the same orbit gives %s."
  % (pc(T_own), T_own, 1 - T_own, 1 + T_own, TOL["dex shift of evaluation 3 (1 - T_own)"], TOL["dex shift of evaluation 4 (1 + T_own)"], pc(TOL["own: forms, reversed ratio"]["value"])))
A("- **What T_own is and is not.** It is set by one orbit with one stored seed, and it is the sampling error of an ill-conditioned orbit (section 4.2). It is usable as the registered band of evaluations 3 and 4. It is not a bound on what another seed or another ill-conditioned orbit can show: "
  "two seeds of the text's own generator differ by up to %.2f %% on H#039, and by more than 1 %% for at least one pair of 18 seeds on devH#008 (form R, %.2f %%) and devH#035 (form V, %.2f %%). Without the flagged orbits the largest own difference is %s."
  % (100 * hp["text_largest_pair"], 100 * hseed[("devH#008", "R")]["text_largest_pair"], 100 * hseed[("devH#035", "V")]["text_largest_pair"], pc(bf["orbits without"]["largest"])))
A("")
A("## 9. Files")
A("")
A("Code of round 2, `experiments/136_round4_second_code/compare/` (the files of round 1 there are not changed; `lib_run.py`, `altered_inputs.py`, `own_seeds.py` and `text_seeds.py` of round 1 are used again):")
A("")
A("| File | What it does |")
A("|---|---|")
A("| `compare_round2.py` | checks the stored checksums; second code 1.1 against 1.0; the fresh library run against the run of round 1 and the stored tables; the two codes side by side; the tolerances; cross-check with `per_orbit_round1.csv` |")
A("| `altered_inputs_round2.py` | both codes on %d altered rows (section 6.2); the lists of lines |" % n_alt)
A("| `seeds_round2.py` | further seeds of both generators on the 11 flagged development orbits (section 4.2) |")
A("| `report_round2.py` | writes this report and `SHA256_round2.txt` from the files below |")
A("")
A("Results of round 2, `results/136_round4_second_code/compare/`: `REPORT_round2.md` (this file); `per_orbit_round2.csv` (879 rows: both values and the relative difference of every quantity in every comparison, the flags and counts of both codes, the items that differ); "
  "`summary_round2.json` (every distribution per set, the lists behind the counts); `lib_dev_round2.csv`, `lib_standin_round2.csv` and their logs (the fresh library run); `altered_inputs_round2.csv`, `altered_inputs_round2.json` and the log; "
  "`seeds_round2_per_orbit.csv`, `seeds_round2.json` and the log; `SHA256_round2.txt`.")
A("")
A("To repeat (about 25 minutes of wall time with three workers):")
A("")
A("```")
A("cd <campaign folder>/experiments/136_round4_second_code/compare; export PYTHONDONTWRITEBYTECODE=1")
A("PY=../../../.env/bin/python; R=../../../results/136_round4_second_code")
A("$PY -B lib_run.py --input $R/inputs/standin_prep.jsonl --output $R/compare/lib_standin_round2.csv --workers 3")
A("$PY -B lib_run.py --input $R/inputs/dev_prep.jsonl --output $R/compare/lib_dev_round2.csv --workers 3")
A("$PY -B compare_round2.py; $PY -B altered_inputs_round2.py --workers 3; $PY -B seeds_round2.py --workers 3; $PY -B report_round2.py")
A("```")
A("")
A("## 10. What was not checked, and what a reader should know")
A("")
A("- **Independence of the integration.** Section 8: one integrator package in both codes. Nothing was run here with another integrator.")
A("- **Which step carries the 1e-6 differences** of sets A, devA and devR2b (states, flow matrices or mode vectors) was not separated. The evidence that they arise before the cloud is that kappa_exact differs by the same amount.")
A("- **The second code was not reviewed line by line.** In this round its two versions were compared with `diff`, and its functions `predict` and `level_rule` were read. No review of its independence from the library was made beyond its author's statement.")
A("- **The cases 5, 6, 8, 9, 10, 13, 15, 16, 17, 21 and 22** were run through neither code. Case 10 was aimed at and not reached (section 6.2). Proposals (b5) and (b7) rest on reading the library's source and on the second-code author's report.")
A("- **Flags of the second cloud** other than the two cap flags, and the carriers of the second cloud, are not computed by the library and were not compared.")
A("- **Further seeds** were run in this round on the 11 flagged development orbits only; the 61 other orbits of round 1 were not run again; no stand-in and not all 855.")
A("- **K and m** on the 879 rows are only (1, (0, 0)) and (3, (2, 1)); other values were compared on made-up rows only.")
A("- **Nothing on an orbit of a round-4 test family.** Periods, masses and conditioning there may differ from the development orbits; neither tolerance was measured there.")
A("- **Round 1 quantities taken over and not measured again:** the rank correlation with the library's own sensitivity (0.93 and 0.88), the further own seeds on every 14th other orbit, the DOP853 cross-check of the second-code author.")
A("- **Processes.** The library run, the altered rows and the further seeds each used three workers and one parent, one after the other; the table-reading scripts ran alone. Short shell commands (reading and listing files, `shasum`, `diff`, a waiting loop) ran beside the library run; no Python process of this task ran beside it.")
A("- One machine, one set of library versions.")
A("")
A("## Appendix: every cloud quantity per set")
A("")
A("Cells: median; 99 % point; largest (orbit); count of orbits beyond the default.")
for title, cname, fmt, dw in (("Text's directions, seed 1 against seed 1", "text, seed 1 against seed 1", e, "1e-4"),
                              ("Text's directions, seed 2 against seed 2", "text, seed 2 against seed 2", e, "1e-4"),
                              ("Second code's own directions against library seed 1", "own directions against library seed 1", pc, "1 %"),
                              ("Library seed 2 against library seed 1", "library seed 2 against library seed 1", pc, "1 %")):
    A("")
    A("### " + title)
    A("")
    A(quantity_table(cname, ["rho_geo", "rho_res", "E_perp", "cap"], fmt, dw))
A("")
A("### rho_S2 and kappa_exact (no cloud), second code against library")
A("")
A(quantity_table("no cloud, and further numbers of the registered cloud", ["rho_S2", "kappa_exact"], e, "1e-4"))
A("")

text = "\n".join(L)
(OUT / "REPORT_round2.md").write_text(text)

# ---- checksums of round 2
rel = lambda p: str(pathlib.Path(p).resolve().relative_to(ROOT))
written = [HERE / n for n in ("compare_round2.py", "altered_inputs_round2.py", "seeds_round2.py", "report_round2.py")] + \
          [OUT / n for n in ("REPORT_round2.md", "per_orbit_round2.csv", "summary_round2.json", "lib_dev_round2.csv", "lib_dev_round2.log", "lib_standin_round2.csv",
                             "lib_standin_round2.log", "altered_inputs_round2.csv", "altered_inputs_round2.json", "altered_inputs_round2.log",
                             "seeds_round2_per_orbit.csv", "seeds_round2.json", "seeds_round2.log")]
read = [HERE / n for n in ("lib_run.py", "altered_inputs.py", "own_seeds.py", "text_seeds.py")] + \
       [ROOT / "experiments" / "132_round4_rule" / "r4_rule.py", ROOT / "experiments" / "132_round4_rule" / "RULE_TEXT_ROUND4.md",
        ROOT / "experiments" / "136_round4_second_code" / "code" / "r4second.py", SEC / "r4second_v1.0_round1.py.txt",
        SEC / "dev_second.csv", SEC / "standin_second.csv", SEC / "dev_second_round1.csv", SEC / "standin_second_round1.csv", SEC / "SHA256.txt",
        ROOT / "results" / "136_round4_second_code" / "inputs" / "dev_prep.jsonl", ROOT / "results" / "136_round4_second_code" / "inputs" / "standin_prep.jsonl",
        ROOT / "results" / "132_round4_rule" / "dev_per_orbit.csv", ROOT / "results" / "132_round4_rule" / "standin_per_orbit.csv",
        OUT / "lib_dev.csv", OUT / "lib_standin.csv", OUT / "per_orbit_round1.csv", OUT / "altered_inputs_round1.json",
        OUT / "own_seeds_per_orbit.csv", OUT / "text_seeds_per_orbit.csv", ROOT / "notes" / "19_round4_design.md"]
lines = ["# SHA-256 of the files of the comparison, round 2 (agent compare-2), written 27 December 2026. Paths relative to the campaign folder.",
         "# This file is not in its own list. REPORT_round2.md is written by report_round2.py from the other result files. The files of round 1 are listed in SHA256.txt.",
         "# written in round 2:"]
lines += ["%s  %s" % (sha(p), rel(p)) for p in written]
lines.append("# read, not written:")
lines += ["%s  %s" % (sha(p), rel(p)) for p in read]
(OUT / "SHA256_round2.txt").write_text("\n".join(lines) + "\n")
print("REPORT_round2.md: %d lines, %d characters" % (len(L), len(text)))
