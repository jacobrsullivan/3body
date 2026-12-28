"""Round 4, round 3 of the comparison (agent label compare-3, 27 December 2026): writes
results/136_round4_second_code/compare/REPORT_round3.md from the result files of round 3
(summary_round3.json, per_orbit_round3.csv, altered_inputs_round3.json,
case6_and_scales_round3.json), then SHA256_round3.txt. It computes nothing on an orbit; of the
two input files it reads the scales ell and u of the 879 rows, for their smallest and largest value.

    python -B report_round3.py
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

S = json.loads((OUT / "summary_round3.json").read_text())
ALT = json.loads((OUT / "altered_inputs_round3.json").read_text())
C6 = json.loads((OUT / "case6_and_scales_round3.json").read_text())
with (OUT / "per_orbit_round3.csv").open(newline="") as fh:
    ROWS = {r["id"]: r for r in csv.DictReader(fh)}
D = S["distributions"]
TOL = S["tolerances"]

DEV_SETS = ["A", "D", "C2", "L", "H", "U", "devA", "devD", "devC2", "devC2p", "devR2b", "devL", "devH"]
GROUPS = DEV_SETS + ["all 855 development", "stand-ins, light", "stand-ins, medium", "all 24 stand-ins"]
BOLD = ("all 855 development", "all 24 stand-ins")


def sha(p):
    return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()


def e(x):
    return "0" if x == 0 else "%.1e" % x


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


def orbit_table(name, fmt, default_words):
    out = ["| Set | orbits | median | 99 %% point | largest (orbit) | beyond %s |" % default_words, "|---|---|---|---|---|---|"]
    for g in GROUPS:
        lab, n = gname(g)
        d = D[name]["per orbit"][g]
        out.append("| %s | %d | %s | %s | %s (%s) | %d |" % (lab, n, fmt(d["median"]), fmt(d["p99"]), fmt(d["largest"]), short(d["orbit_of_largest"]), d["beyond_default"]))
    return "\n".join(out)


def overall(cname, q, g, fmt):
    d = D[cname][q][g]
    return "%s; %s; %s (%s)" % (fmt(d["median"]), fmt(d["p99"]), fmt(d["largest"]), short(d["orbit_of_largest"]))


L = []
A = L.append
chk = S["second_code_SHA256_txt"]
sh = S["sha256"]
v21 = S["second_code_1.2_against_1.1"]
lr = S["library_round3_run_against_round2_run"]
ls = S["library_round3_run_against_stored_tables"]
s2c = S["second_cloud_columns_of_the_second_code_1.2"]
t1 = D["text, seed 1 against seed 1"]
t2 = D["text, seed 2 against seed 2"]
ow = D["own directions against library seed 1"]
dev, sta = "all 855 development", "all 24 stand-ins"
h39 = ROWS["H#039"]
items = S["items_library_against_second_registered_cloud"]
own_items = S["items_second_own_cloud_against_library_registered_cloud"]
sc = S["status_and_case"]
rows_alt = ALT["rows"]
n_alt = ALT["rows_total"]
same_alt = ALT["same_status_and_case"]
not_same = [r for r in rows_alt if not r["same_status_and_case"]]
rot = {r["row"]: r for r in C6["rotation_rows"]}
sca = C6["scale_rows"]
sca_bad = [r for r in sca if not r["same_status_and_case"]]
changed = ALT["rows_whose_outcome_changed_since_round_2"]
T_own = TOL["T_own"]
m_own = TOL["largest measured difference, own directions"]
m_text = TOL["largest measured difference, text's directions"]

# ---- guards for the sentences below
assert all(c["equal"] for c in chk.values()) and len(chk) == 9
assert v21["kinds"]["filled in both and different"] == 0 and v21["kinds"]["empty in 1.1, filled in 1.2"] == 0 and v21["kinds"]["filled in 1.1, empty in 1.2, another column"] == 0
assert lr["cells_that_differ"] == 0 and ls["development"]["cells_that_differ"] == 0 and ls["stand-ins"]["cells_that_differ"] == 0
assert S["radius"]["both codes give a radius"] == 879 and not TOL["orbits on which only one code gives a radius"]
assert sc["status equal"] == 879 and sc["second: rows with a case"] == 0 and sc["library: rows with a reason of an abstention"] == 0
assert [k for k, v in items.items() if v["orbits_that_differ"]] == ["count of hull vertices (enters no radius)"]
assert TOL["T_text"] == 1e-4 and TOL["T_own as text"] == "0.0111" and TOL["own: forms"]["orbit"] == "H#039" and TOL["text: forms, both seeds"]["orbit"] == "A#025"
assert S["orbits_beyond_stated_tolerances"] == {"T_text": [], "T_own": []}
assert S["cross_check_with_per_orbit_round2"]["cells_that_differ"] == 0
assert [r["n"] for r in not_same] == [127, 128, 137, 138] and n_alt == 144 and same_alt == 140
assert sorted(c["n"] for c in changed) == [10, 11, 15, 23, 24, 25]
assert ALT["lines_of_step_R4_7"]["lists_differ"] == 0 and ALT["lines_of_step_R4_7"]["classes_differ"] == 0 and ALT["lines_of_step_R4_7"]["on_a_line_differ"] == 0
assert all(r["library: eigenvalue miss formed before any vector is scaled"] > 1e-4 and r["second: eigenvalue miss formed before any vector is scaled"] > 1e-4 for r in rot.values())
assert len(sca) == 19 and len(sca_bad) == 5
ELL, UU = [], []
for _f in ("dev_prep.jsonl", "standin_prep.jsonl"):
    for _l in (ROOT / "results" / "136_round4_second_code" / "inputs" / _f).read_text().splitlines():
        if _l.strip():
            _d = json.loads(_l)
            assert "#" in _d["id"] or _d["id"].startswith("r4standin-")          # development rows and stand-ins only
            ELL.append(float(_d["orb"]["ell"]))
            UU.append(float(_d["orb"]["u"]))
assert len(ELL) == 879
sca_rad = [r for r in sca if r["lib_status"] == "radius" and r["sec_status"] == "radius"]
assert all(r["same_status_and_case"] for r in sca_rad) and all(1e-150 <= r["factor_ell"] <= 1e150 and 1e-150 <= r["factor_u"] <= 1e150 for r in sca_rad)
assert all(not (1e-150 <= r["factor_ell"] <= 1e150 and 1e-150 <= r["factor_u"] <= 1e150) for r in sca if r not in sca_rad)
sca_worst = max(r["largest_relative_difference"] for r in sca_rad)
assert all(r["lib_status"] == "error raised" and r["sec_status"] == "abstain" and r["sec_case"] == "8" for r in sca_bad)
TWO = [("1 and 2", [104], "1"), ("1 and 3", [105], "1"), ("1 and 4", [108], "1"), ("2 and 3", [106], "2"), ("2 and 4", [107], "2"), ("3 and 4", [29, 109, 110], "4"),
       ("4 and 8 (the made-up relative equilibrium with an angle moved)", [143], "4"), ("8 and 3", [142], "8"), ("3 and 10", [117, 118], "3"),
       ("4 and 10 (rows of round 2)", [48, 49, 50], "4"), ("1 and 24", [111], "1"), ("2 and 24", [112], "2"),
       ("24 and 3 (an error before case 3 is decided)", [113], "prediction failed"), ("3 and 23", [114, 115], "3, rho_S2 without a value")]
N_TWO = sum(len(ns) for _n, ns, _w in TWO)


def rel(a, b):
    return 0.0 if a == b else abs(b / a - 1.0)


def rows_in(spec):
    out = []
    for a_, b_ in spec:
        out += list(range(a_, b_ + 1))
    return [rows_alt[n] for n in out]


def all_case(rr, case, outcome="abstain"):
    return all(r["lib_outcome"] == outcome and r["sec_outcome"] == outcome and r["lib_case"] == case and r["sec_case"] == case for r in rr)


NOT_NUMBERS = rows_in([(10, 11), (51, 69), (71, 74), (81, 84)])
KREIN = rows_in([(12, 13), (15, 15), (76, 80)])
KM = rows_in([(18, 20), (22, 26), (85, 89), (91, 102)])
assert all_case(NOT_NUMBERS, "1") and all_case(KREIN, "2") and all_case(KM, "3") and all_case(rows_in([(2, 2), (52, 54)]), "1")
KM_worst = max(max(rel(r["lib_rho_S2"], r["sec_rho_S2"]), rel(r["lib_kappa_exact"], r["sec_kappa_exact"])) for r in KM)
assert KM_worst < 1.1e-14
RAD_SAME = rows_in([(14, 14), (21, 21), (43, 43), (32, 32), (121, 124), (33, 33), (44, 47), (70, 70), (75, 75), (103, 103), (120, 120), (30, 31)])
assert all(r["lib_outcome"] == "radius" and r["sec_outcome"] == "radius" and r["same_status_and_case"] for r in RAD_SAME)
A13_worst = max(r["largest_relative_difference"] for r in rows_in([(32, 32), (121, 124)]))
assert all(r["sec_columns_that_differ_from_the_unaltered_row"] == 0 and r["sec_columns_compared_with_the_unaltered_row"] == 149 for r in rows_in([(33, 33), (44, 47), (70, 70), (75, 75)]))
assert all_case(rows_in([(116, 116), (119, 119)]), "10") and all(r["lib_rho_S2"] == 0.0 and r["sec_rho_S2"] == 0.0 for r in rows_in([(116, 116), (119, 119)]))
assert rows_alt[120]["lib_sigma_equals_stored"] == 0 and rows_alt[120]["sec_sigma_equals_stored"] == 0
assert all_case(rows_in([(141, 142)]), "8") and all(r["rho_S2_in_library"] == r["rho_S2_in_second"] == r["kappa_exact_in_library"] == r["kappa_exact_in_second"] == 0 for r in rows_in([(141, 142)]))
assert all_case(rows_in([(90, 90)]), "24", "error raised") is False and rows_alt[90]["lib_outcome"] == "error raised" and rows_alt[90]["sec_outcome"] == "failed" and rows_alt[90]["lib_case"] == rows_alt[90]["sec_case"] == "24"
assert all(r["same_status_and_case"] for r in rows_alt[:51])


def klass(words):
    return words.split(" (")[0]


for r_ in rot.values():
    a_ = next(x for x in rows_alt if x["base_row"] == r_["row"] and x["alteration"] == "orb.relative_rotation = 0 in place of the stored rotation")
    own_lib = "failed, case %s" % a_["lib_case"] if a_["lib_outcome"] == "error raised" else "abstain, case %s" % a_["lib_case"]
    own_sec = "%s, case %s" % (a_["sec_outcome"], a_["sec_case"])
    assert klass(r_["selection of the library on the matrix of the library"]) == own_lib and klass(r_["selection of the second code on the matrix of the second code"]) == own_sec
    assert klass(r_["selection of the library on the matrix of the second code"]) == own_sec and klass(r_["selection of the second code on the matrix of the library"]) == own_lib
MISS_GAP = max(abs(r_["library: eigenvalue miss formed before any vector is scaled"] - r_["second: eigenvalue miss formed before any vector is scaled"]) for r_ in rot.values())
MISS_LO = min(min(r_["library: eigenvalue miss formed before any vector is scaled"], r_["second: eigenvalue miss formed before any vector is scaled"]) for r_ in rot.values())
MISS_HI = max(max(r_["library: eigenvalue miss formed before any vector is scaled"], r_["second: eigenvalue miss formed before any vector is scaled"]) for r_ in rot.values())
assert MISS_GAP < 2e-7

A("# Round 4: the second code against the library, round 3 of the comparison (after rule amendment 1)")
A("")
A("*27 December 2026. Written by an AI research agent (label \"compare-3\") for the coordinator. Not reviewed by a mathematician or a statistician. "
  "Nothing here is a test result: every orbit is a development orbit of rounds 1 to 3 or a Lagrange stand-in of experiment 132, and one row is made up. No orbit of a round-4 test family "
  "was read or computed on, no neighbour was integrated, no sealed file was opened, no frozen file was edited and no git command was run. No claim of novelty is made. "
  "Paths are relative to the campaign folder `investigations/rf-influence-v1/`. Rounds 1 and 2 of the comparison are `REPORT_round1.md` and `REPORT_round2.md` in the same folder; they are not changed.*")
A("")
A("## 1. Outcome in brief")
A("")
A("- **What changed since round 2.** Rule amendment 1 (decision 7 of `LOGBOOK.md` entry 27): the rule text has 31 marked sentences, the library is `r4_rule 1.1`, and the second code was brought to the amended text as `r4second 1.2` "
  "and wrote both tables again. This round checks the new tables from the start, runs library 1.1 again on all 879 input rows, and runs both codes on %d altered or made-up rows (51 in round 2)." % n_alt)
A("- **The stored checksums hold.** The 9 lines of `second/SHA256.txt` equal the SHA-256 of the files they name (the two new tables, the tables of rounds 1 and 2, `r4second.py`, the two input files). This was checked before any cell of a table was read.")
A("- **Second code 1.2 against 1.1.** %d of %d cells differ (every column but the %d CPU columns, as text). Each of them is a cell that was filled and is now empty, in one of the 19 columns of step R4-12 for the second cloud, "
  "which sentence A1.18 says are not formed. No cell that is filled in both versions differs." % (v21["cells_that_differ"], v21["cells_compared_development"] + v21["cells_compared_standins"], v21["cpu_columns_left_out"]))
A("- **Library 1.1.** SHA-256 `%s`, the same before and after the run of this round. On all 879 rows, seed 1 and seed 2: %d of %d cells differ from the run of round 2 with library 1.0 (as text), "
  "and %d of %d from the stored tables `dev_per_orbit.csv` and `standin_per_orbit.csv` (numbers as doubles, other cells as text)."
  % (sh["library r4_rule.py (version 1.1)"], lr["cells_that_differ"], lr["cells_compared"], ls["development"]["cells_that_differ"] + ls["stand-ins"]["cells_that_differ"],
     ls["development"]["cells_compared"] + ls["stand-ins"]["cells_compared"]))
A("- **The text's directions.** Both codes give a radius on 879 of 879 orbits. The difference of an orbit (|P of the second code / P of the library - 1|, the larger of the two forms): largest %s with seed 1 and %s with seed 2, both on A#025. "
  "No orbit is beyond 1e-4. **T_text = 1e-4, the default**; the largest measured difference is a factor %.1f below it."
  % (e(TOL["text: forms, seed 1"]["value"]), e(TOL["text: forms, seed 2"]["value"]), TOL["margin of T_text over the largest form difference"]))
A("- **Own directions.** Median %s (P_R) and %s (P_V) on the development orbits; largest **%s on H#039, both forms**, the one orbit beyond 1 %%. **T_own = 1.11 %% (0.0111)**: the largest measured difference, %r, rounded up to the next 0.01 %%. "
  "With these two values every orbit is within tolerance." % (pc(ow["P_R"][dev]["median"]), pc(ow["P_V"][dev]["median"]), pc(m_own, 4), m_own))
A("- **Both tolerances are the values of round 2.** Every number of both codes that entered them is the number of round 2 (%d of %d cells of the per-orbit comparison differ from `per_orbit_round2.csv`)."
  % (S["cross_check_with_per_orbit_round2"]["cells_that_differ"], S["cross_check_with_per_orbit_round2"]["cells_compared"]))
A("- **Flags, status and case on the 879 orbits.** Status \"radius\" in both codes on 879 of 879; no case number, no reason of an abstention and no error on any row. Every flag, carrying line, count of lines, Krein sign and count of turning points is equal on 879 of 879. "
  "The count of hull vertices differs on %d orbits; it enters no radius (sentence A1.30 says a second code need not find it)." % items["count of hull vertices (enters no radius)"]["orbits_that_differ"])
A("- **Altered rows: the same status and case on %d of %d.** The six rows on which library 1.0 departed from the text (10, 11, 15, 23, 24, 25) now give the same case in both codes. "
  "Every alteration that amendment 1 touched gives the same status and case in both: entries, Krein signs, K and m given as texts, truth values, null or lists; m not a pair; the shapes of `twist.tau`; a missing rotation; `twist.status` not \"ok\"; "
  "and %d rows to which two cases apply. Case 10 and case 8, which round 2 did not reach, were reached through the whole prediction in both codes." % (same_alt, n_alt, N_TWO))
A("- **Four rows differ (127, 128, 137, 138), all of one kind.** With the stored rotation replaced by 0, one code reports \"prediction failed\" under case 6 and the other abstains under case 4, on C2#000 one way round and on devC2p#000 the other way round. "
  "The diagnosis (section 7.2): the eigenvalue miss is above 1e-4 in both codes (0.084 and 0.097), and the eigenvalue nearest to the wrong target is one of the four eigenvalues of M_T near 1, which the eigenvalue routine returns as real numbers or as complex pairs depending on the last digits of the matrix. "
  "With the two matrices exchanged the two outcomes exchange. Neither code is at fault; the text decides case 6 before case 4 and so leaves the status of such a row to rounding.")
A("- **Exploratory rows on the scales (section 7.3).** With `orb.ell` and `orb.u` multiplied by 1e-150 to 1e150 (%d rows) both codes give radii that agree to %s. From a factor of 1e153 upward and of 1e-160 downward (%d rows) a product or a square leaves the range of double precision; "
  "on 5 of these the status differs (an error in the library, case 8 in the second code). The cases 9 and 16 were not reached this way." % (len(sca_rad), e(sca_worst), len(sca) - len(sca_rad)))
A("- **agreement_reached: false, by the stated definition.** Every orbit is within the stated tolerances, and no difference was found that is a fault of either code. The second condition does not hold: status and case do not agree on every row run "
  "(4 of %d altered rows and 5 of 19 exploratory rows, all made up). What would close the 4 rows is a decision of the coordinator on one sentence of the text (section 8, point b1)." % n_alt)
A("")
A("## 2. What was compared, and how")
A("")
A("| Item | File | SHA-256 |")
A("|---|---|---|")
for label, name, key in (("second code 1.2, table; equal to the line of `second/SHA256.txt`", "dev_second.csv", "dev_second.csv"),
                         ("second code 1.2, table; equal to the line of `second/SHA256.txt`", "standin_second.csv", "standin_second.csv"),
                         ("second code 1.1, table of round 2; equal to the line of `second/SHA256.txt`", "dev_second_round2.csv", "dev_second_round2.csv"),
                         ("second code 1.1, table of round 2; equal to the line of `second/SHA256.txt`", "standin_second_round2.csv", "standin_second_round2.csv"),
                         ("second code 1.2; equal to the line of `second/SHA256.txt`", "r4second.py", "../../../experiments/136_round4_second_code/code/r4second.py"),
                         ("input rows; equal to the line of `second/SHA256.txt`", "dev_prep.jsonl", "../inputs/dev_prep.jsonl"),
                         ("input rows; equal to the line of `second/SHA256.txt`", "standin_prep.jsonl", "../inputs/standin_prep.jsonl")):
    A("| %s | `%s` | `%s` |" % (label, name, chk[key]["file"]))
A("| library 1.1 (read, not changed) | `experiments/132_round4_rule/r4_rule.py` | `%s` |" % sh["library r4_rule.py (version 1.1)"])
A("| rule text after amendment 1 (read, not changed) | `experiments/132_round4_rule/RULE_TEXT_ROUND4.md` | `%s` |" % sh["RULE_TEXT_ROUND4.md (amended)"])
A("| library 1.1, fresh run of round 3, development | `compare/lib_dev_round3.csv` | `%s` |" % sh["lib_dev_round3.csv"])
A("| library 1.1, fresh run of round 3, stand-ins | `compare/lib_standin_round3.csv` | `%s` |" % sh["lib_standin_round3.csv"])
A("")
A("- **Order of the steps.** (1) `shasum` on the files of `second/SHA256.txt`: all 9 equal. `second/WRITTEN_AT.txt` reads \"%s\"; the file times are 16:45 (`dev_second.csv`) and 16:46 (`standin_second.csv`, `SHA256.txt`) on 27 December. "
  "(2) The library run of this round, 16:53 to 17:13 GMT. (3) The tables side by side. (4) The altered rows. That the second code's tables were written before any comparison of round 3 rests on those file times and on the author's report; "
  "this comparison shows only that the files are the ones whose checksums were stored." % S["second_code_WRITTEN_AT_txt"].replace("\n", "; "))
A("- **Library run.** `lib_run.py` of round 1 (not changed) calls `r4_rule.predict(orb, twist, K, m)` with K and m of the input line and every other argument at its default, on each of the 855 + 24 lines, three workers. "
  "All 879 calls returned without an error, status \"radius\", version text \"%s\". CPU per orbit: median %.2f s, largest %.2f s (development); median %.2f s (stand-ins). `r4_rule.py` had the same SHA-256 before and after the run."
  % (S["library_run"]["version"][0], S["library_run"]["cpu_total_median_development"], S["library_run"]["cpu_total_largest_development"], S["library_run"]["cpu_total_median_standins"]))
A("- **The difference behind the tolerances** (the definition now fixed): the difference of an orbit is |P of the second code / P of the library - 1|, the larger of the two forms, over the orbits on which both codes give a radius; "
  "orbits on which only one code gives a radius are listed. Here both codes give a radius on %d of 879 orbits and the list is empty." % TOL["orbits on which both codes give a radius"])
A("- **Scripts.** `compare_round3.py` reads the tables. Its per-orbit numbers were set beside `per_orbit_round2.csv`, which another script wrote from the tables of round 2: %d of %d cells differ (60 columns: both values and the relative difference of the six cloud quantities in each comparison, rho_S2 and kappa_exact)."
  % (S["cross_check_with_per_orbit_round2"]["cells_that_differ"], S["cross_check_with_per_orbit_round2"]["cells_compared"]))
A("- **Other relative differences:** |second code / library - 1|. The 99 % point is `numpy.percentile` with linear interpolation; for a set of fewer than 100 orbits it lies between the two largest values.")
A("- **Stand-ins.** All 24 are elliptic Lagrange orbits with one heavy body (class \"light\": 12 with light masses of 3e-5 to 3e-4, out of scope; class \"medium\": 12 with 0.005 to 0.05, in scope). Their ids begin with `r4standin-`; they are development orbits of experiment 132 and not orbits of a round-4 test family.")
A("- **K and m** on the 879 rows: K = 1, m = (0, 0) on %d; K = 3, m = (2, 1) on %d. The second code's own check on K returns the K of the row on %d of 879."
  % (S["K_m_values"]["K=1, m=(0,0)"], S["K_m_values"]["K=3, m=(2,1)"], S["K_text_check_of_second_code_equals_K"]))
A("")
A("## 3. What amendment 1 changed in the two tables")
A("")
A("**Second code, version 1.2 against version 1.1** (`dev_second.csv` against `dev_second_round2.csv`, `standin_second.csv` against `standin_second_round2.csv`; %d of %d columns, the %d CPU columns apart; cells compared as text):"
  % (v21["columns_compared"], v21["columns"], v21["cpu_columns_left_out"]))
A("")
A("| | development | stand-ins | all |")
A("|---|---|---|---|")
A("| cells compared | %d | %d | %d |" % (v21["cells_compared_development"], v21["cells_compared_standins"], v21["cells_compared_development"] + v21["cells_compared_standins"]))
A("| cells that differ | %d | %d | %d |" % (v21["cells_that_differ_development"], v21["cells_that_differ_standins"], v21["cells_that_differ"]))
for k, n in v21["kinds"].items():
    A("| of these: %s | | | %d |" % (k, n))
A("")
A("- The 19 columns (ending `_s2`): %s. 19 x 879 = %d." % (", ".join("`%s`" % c[:-3] for c in v21["columns_that_differ"]), 19 * 879))
A("- **What the second code still writes for its second cloud.** The seven values that sentence A1.18 names for the library (rho_geo, rho_res, E_perp, P_R, P_V and the two flags \"the cap is the smaller radius\") and %d further columns: %s. "
  "The sentence ends \"and nothing else\"; these are parts of the returned values or diagnostics, none is a flag or a carrier of step R4-12, and none enters a status. Whether they are emptied is the coordinator's choice."
  % (len(s2c["written beyond those seven"]), ", ".join("`%s`" % c for c in s2c["written beyond those seven"])))
A("")
A("**Library, version 1.1 against version 1.0.**")
A("")
A("| Comparison | orbits | columns | cells compared | cells that differ |")
A("|---|---|---|---|---|")
A("| fresh run of round 3 (1.1) against the fresh run of round 2 (1.0), as text; the 5 CPU columns and the version text apart | 879 | %d of %d | %d | %d |" % (lr["columns_compared"], lr["columns"], lr["cells_compared"], lr["cells_that_differ"]))
for name, lab in (("development", "`results/132_round4_rule/dev_per_orbit.csv`"), ("stand-ins", "`results/132_round4_rule/standin_per_orbit.csv`")):
    f = ls[name]
    A("| fresh run of round 3 against the stored table %s; numbers as doubles (%d cells), other cells as text (%d) | %d | %d (those that the result of `predict` and the stored table share, CPU columns apart) | %d | %d |"
      % (lab, f["cells_compared_as_doubles"], f["cells_compared_as_text"], f["orbits"], f["columns_compared"], f["cells_compared"], f["cells_that_differ"]))
A("")
A("- The stored tables hold further columns (111 and 147 in all) that `predict` with its defaults does not return (columns of the loaders, the cloud of 256 directions, the three bases and, for the stand-ins, the further comparisons of experiment 132); the author of the amendment reports 0 of 89,775 and 0 of 3,384 cells for the full tables with the scripts of experiment 132. That run was not repeated here.")
A("")
A("## 4. The text's directions: second code against library")
A("")
A("### 4.1 Seed 1 against seed 1 (the registered cloud)")
A("")
A(two_form_table("text, seed 1 against seed 1", e, "1e-4"))
A("")
A("### 4.2 Seed 2 against seed 2 (the second cloud)")
A("")
A(two_form_table("text, seed 2 against seed 2", e, "1e-4"))
A("")
A("### 4.3 The difference of an orbit (the larger of the two forms), both seeds")
A("")
A(orbit_table("difference of the orbit, text's directions, both seeds", e, "1e-4"))
A("")
A("- **Orbits whose difference (forms, both seeds) exceeds:** " + "; ".join("%s, %d%s" % (k if k != "0.0001" else "1e-4", v, " of 879" if i == 0 else "") for i, (k, v) in enumerate(S["text_orbits_above_forms"].items())) + ".")
A("- **Every other quantity** (median; 99 % point; largest), 855 development orbits, seed 1: rho_geo " + overall("text, seed 1 against seed 1", "rho_geo", dev, e) + "; rho_res " + overall("text, seed 1 against seed 1", "rho_res", dev, e)
  + "; E_perp " + overall("text, seed 1 against seed 1", "E_perp", dev, e) + "; the cap " + overall("text, seed 1 against seed 1", "cap", dev, e)
  + "; rho_S2 " + overall("no cloud, and further numbers of the registered cloud", "rho_S2", dev, e) + "; kappa_exact " + overall("no cloud, and further numbers of the registered cloud", "kappa_exact", dev, e)
  + ". The largest of any cloud quantity of either seed is %s (%s, %s); of every number compared %s (%s). None is beyond 1e-4. The tables per set and quantity are in `summary_round3.json`; they hold the numbers of the appendix of `REPORT_round2.md`."
  % (e(TOL["text: every cloud quantity, both seeds"]["value"]), TOL["text: every cloud quantity, both seeds"]["column"].split(" ")[0], TOL["text: every cloud quantity, both seeds"]["orbit"],
     e(TOL["text: every number compared"]["value"]), TOL["text: every number compared"]["column"].replace(" text", "") + " of " + TOL["text: every number compared"]["orbit"]))
A("- Everything above 1e-9 belongs to sets A, devA and devR2b (the opened catalogue family and the equal-mass set), as in rounds 1 and 2. kappa_exact, which uses no ray, differs by the same amount on A#025, so these differences arise before the cloud.")
A("")
A("## 5. Own directions: the second code's own cloud against the library's registered cloud")
A("")
A("The second code's third cloud replaces points 1 and 2 of step R4-6 by its own normal numbers (numpy PCG64, seed 136004). The differences of this section are differences between two clouds.")
A("")
A(two_form_table("own directions against library seed 1", pc, "1 %"))
A("")
ob = S["own_by_flag"]
A("- **Orbits whose difference (the larger of the two forms) exceeds:** " + "; ".join("%s, %d%s" % (pc(float(k), 2 if float(k) != 0.0075 else 2), v, " of 879" if i == 0 else "") for i, (k, v) in enumerate(S["own_orbits_above"].items())) + ".")
A("- **Above 0.5 %:** " + "; ".join("%s (P_R %s, P_V %s; flagged ill-conditioned for form %s)" % (x[0], pc(x[1]), pc(x[2]), " and ".join(f for f, on in (("R", x[3]), ("V", x[4])) if on == "1")) for x in S["own_orbits_above_half_percent"]) + ".")
A("- **By flag.** The %d orbits that carry a flag ill-conditioned for a form: median %s, largest %s. The %d orbits without: median %s, 99 %% point %s, largest %s (%s)."
  % (ob["orbits with an ill-conditioned flag"]["orbits"], pc(ob["orbits with an ill-conditioned flag"]["median"]), pc(ob["orbits with an ill-conditioned flag"]["largest"]),
     ob["orbits without"]["orbits"], pc(ob["orbits without"]["median"]), pc(ob["orbits without"]["p99"]), pc(ob["orbits without"]["largest"]), ob["orbits without"]["orbit_of_largest"]))
A("- **H#039.** P_R: library %s, second code with the text's directions %s (relative difference %s), second code with own directions %s (%s). P_V: library %s, own directions %s (%s). "
  "Both codes flag the orbit ill-conditioned for both forms. Round 2 examined it with 17 own seeds and 18 seeds of the text's generator (`REPORT_round2.md`, section 4.2): two clouds of the text's own generator differ there by up to 1.25 %%. "
  "Those further seeds were not run again in this round; the own-directions values of the second code are the text of round 2 in every cell."
  % (h39["P_R library seed 1"], h39["P_R second seed 1"], e(float(h39["P_R text seed 1"])), h39["P_R second own"], pc(float(h39["P_R own"]), 4), h39["P_V library seed 1"], h39["P_V second own"], pc(float(h39["P_V own"]), 4)))
A("- **Flags of the own cloud against the registered cloud** (two clouds): the five flags are equal on 879 of 879; the carrying line differs on %d orbit for rho_geo (%s) and on %d for rho_res (%s)."
  % (own_items["carrier of rho_geo: the line"]["orbits_that_differ"], "; ".join("%s: %s against %s" % tuple(x) for x in own_items["carrier of rho_geo: the line"]["list (id, library seed 1, second own)"]),
     own_items["carrier of rho_res: the line"]["orbits_that_differ"], "; ".join("%s: %s against %s" % tuple(x) for x in own_items["carrier of rho_res: the line"]["list (id, library seed 1, second own)"])))
A("")
A("## 6. Flags, counts, status and case on the 879 orbits")
A("")
A("| Item (registered cloud unless said otherwise) | orbits on which library and second code differ |")
A("|---|---|")
for name, v in items.items():
    A("| %s | %d |" % (name, v["orbits_that_differ"]))
A("")
fl = S["flag_counts_library"]
A("- **Status and case.** Library: status \"radius\" on %d of 879, no reason of an abstention, no error raised. Second code: status \"radius\" on %d of 879; the column `case` and the three columns `cloud_case` are empty on every row."
  % (S["library_run"]["status"]["radius"], S["second_code_run"]["status"]["radius"]))
A("- **Counts** (library and second code alike): the cap is the smaller radius on %d (form R) and %d (form V) of the 855 development orbits and on %d and %d of the 24 stand-ins; ill-conditioned on %d and %d development orbits and on no stand-in; "
  "a sign-definite line carries the level of rho_geo on %d and %d."
  % (fl["the cap is the smaller radius, form R"]["development"], fl["the cap is the smaller radius, form V"]["development"], fl["the cap is the smaller radius, form R"]["stand-ins"],
     fl["the cap is the smaller radius, form V"]["stand-ins"], fl["ill-conditioned, form R"]["development"], fl["ill-conditioned, form V"]["development"],
     fl["a sign-definite line carries the level of rho_geo"]["development"], fl["a sign-definite line carries the level of rho_geo"]["stand-ins"]))
A("- Ill-conditioned, form R: %s. Form V: %s." % (", ".join(fl["ill-conditioned, form R"]["ids"]), ", ".join(fl["ill-conditioned, form V"]["ids"])))
A("- **The second cloud.** The two flags \"the cap is the smaller radius\" of the second cloud are equal on 879 of 879. The flags and carriers of step R4-12 are formed for the second cloud by neither code now (the library never formed them; the second code's 19 columns are empty on every row), so the item \"not comparable\" of round 2 is closed.")
A("- Largest eigenvalue miss: %s (library), %s (second code); the limit of case 4 is 1e-4. Cases 7, 12 and 17: on no orbit in either code."
  % (e(S["eigenvalue_miss_largest"]["library"]), e(S["eigenvalue_miss_largest"]["second"])))
A("- **Hull vertices.** The library's count is larger on %d orbits, equal on %d, smaller on %d. Sentence A1.30 says that the count is that of the library's working list, that the text does not define it and that a second code need not find it. It enters no radius: every E_perp agrees to 6.9e-06 or closer."
  % (S["hull_vertices"]["library_larger"], S["hull_vertices"]["equal"], S["hull_vertices"]["library_smaller"]))
A("")
A("## 7. Altered rows: the cases of section 4.2 of the amended text")
A("")
A("No abstention occurs on the 879 orbits, so `altered_inputs_round3.py` hands both codes %d rows: rows 0 to 43 are the alterations of round 1 and rows 44 to 50 those of round 2, unchanged; rows 51 to 140 are altered copies of development rows that are new in this round; rows 141 to 143 are a made-up row. "
  "None of their numbers is a prediction for an orbit. The library is called as `predict(orb, twist, K, m)` with the entries of the line (a missing entry as \"no value\"); the second code as its command line calls it for one line (`predict(row)`: three clouds, its check on K). "
  "\"Same\" means: both give radii with every number within 1e-4 and every flag, K and m equal; or both abstain under the same case; or both end as \"prediction failed\" (the library raises an error, the second code reports `failed`) under the same case, 6 or 24." % n_alt)
A("")
A("### 7.1 Every row")
A("")
A("| No. | Base row | Alteration | Case aimed at | Library 1.1 | Second code 1.2 | Same status and case |")
A("|---|---|---|---|---|---|---|")


def lib_cell(r):
    if r["lib_outcome"] == "radius":
        return "radius"
    if r["lib_outcome"] == "abstain":
        return "abstain, case %s" % r["lib_case"]
    return "error raised (prediction failed), case %s" % r["lib_case"]


def sec_cell(r):
    if r["sec_outcome"] == "radius":
        return "radius"
    return "%s, case %s" % (r["sec_outcome"], r["sec_case"])


for r in rows_alt:
    if r["same_status_and_case"]:
        same = "yes" + (" (numbers to %s)" % e(r["largest_relative_difference"]) if r["lib_outcome"] == "radius" else "")
    else:
        same = "**no**"
    A("| %d | %s | %s | %s | %s | %s | %s |" % (r["n"], r["base_row"], r["alteration"], r["case_aimed_at"], lib_cell(r), sec_cell(r), same))
A("")
by = {}
for r in rows_alt:
    if r["same_status_and_case"]:
        key = "both give radii" if r["lib_outcome"] == "radius" else ("both abstain, case %s" % r["sec_case"] if r["lib_outcome"] == "abstain" else "prediction failed in both, case %s" % r["sec_case"])
        by[key] = by.get(key, 0) + 1
A("- **The same status and case on %d of %d rows** (round 2: 45 of 51). By outcome: %s; different: %d." % (same_alt, n_alt, "; ".join("%s: %d" % kv for kv in sorted(by.items())), len(not_same)))
A("- **Rows whose outcome changed since round 2:** %s. On each the library now abstains under the case that the second code counted (rows 10 and 11: case 1; row 15: case 2; rows 23, 24, 25: case 3, with rho_S2 and kappa_exact returned). No other of the 51 rows of round 2 changed in status or case in either code."
  % ", ".join(str(c["n"]) for c in changed))
A("- **Entries that are not numbers (sentence A1.22; rows 10, 11, 51 to 69, 71 to 74, 81 to 84).** A text that reads as a number, a truth value, null, a list in the place of a number, a text in the place of a list, a whole number too large for a double, and a removed field: case 1 in both codes on every row; nothing is integrated.")
A("- **Krein signs (rows 12, 13, 15, 76 to 80).** A sign that is 0, 2, 1.5, a text, null, NaN, +infinity or the truth value true: case 2 in both.")
A("- **K and m (rows 18 to 20, 22 to 26, 85 to 89, 91 to 102).** K as a text, a truth value, a list, 0, -1, 2.5, NaN, +infinity, null; m as null, a list of one or three, a text, a number, a list of lists, with a truth value, a text, NaN or 0.5 as an entry; the entries K and m removed from the line: case 3 in both, "
  "with rho_S2 and kappa_exact returned by both (relative difference %s at most). Whole numbers given as doubles (rows 14, 21, 43) give radii in both." % e(KM_worst))
A("- **Not fixed by the text (rows 90 and 103).** K = 10^400, a whole number too large for a double: both codes end as \"prediction failed\" (case 24; the quotient (y - r) / K of step R4-7 cannot be formed). m_1 = 10^400: both give radii, equal to those of the unaltered row. The same outcome in both codes; the text names neither.")
A("- **The shapes of `twist.tau` (sentence A1.4; rows 70 to 75).** One list of the four numbers gives, in both codes, the radii of the unaltered row (second code: 0 of 149 columns differ from its unaltered row, on devH#008 and on D#000). Four rows of one, one row of four, three numbers, and a second row of one number: case 1 in both.")
A("- **A missing rotation (rows 2, 52 to 54)** and **`twist.status` (rows 33, 44 to 47):** case 1 in both for a rotation that is missing, null, a text or a truth value; radii equal to those of the unaltered row in both for a status that is \"failed\", null, a number or removed.")
A("- **Two cases at once (sentences A1.19 and A1.20).**")
A("")
A("| Cases that apply | Rows | Library | Second code | The order of sentence A1.19 gives |")
A("|---|---|---|---|---|")
for name, ns, want in TWO:
    rr = [rows_alt[n] for n in ns]
    assert all(r["case_aimed_at"].startswith(name.split(" (")[0]) or name.startswith("4 and 10") for r in rr), name
    assert len({lib_cell(r) for r in rr}) == 1 and len({sec_cell(r) for r in rr}) == 1 and all(r["same_status_and_case"] for r in rr)
    A("| %s | %s | %s | %s | %s |" % (name, ", ".join(str(n) for n in ns), lib_cell(rr[0]), sec_cell(rr[0]), want))
A("")
r114 = rows_alt[114]
assert r114["rho_S2_in_library"] == 0 and r114["rho_S2_in_second"] == 0 and r114["kappa_exact_in_library"] == 1 and r114["kappa_exact_in_second"] == 1
A("- In every pair both codes count the row under the case that the order 1, 2, 4, 8, 3, 9, 10, 15, 16 names. Pairs with case 9, 15 or 16 could not be formed (below). Rows 114 and 115: both return kappa_exact and no rho_S2.")
r116, r119, r120 = rows_alt[116], rows_alt[119], rows_alt[120]
A("- **Case 10 through the whole prediction (rows 116 and 119).** omega_1 is replaced by n - omega_2, so that k . omega = n exactly for k = (1, 1); the new angle is that of the complex conjugate of the eigenvalue of mode 2, so the eigenvalue miss stays small (%s and %s in the library). "
  "Both codes abstain under case 10, on devH#008 (K = 1, n = 1) and on D#000 (K = 3, n = 3), and both return rho_S2 = 0 (sentence A1.16) and kappa_exact. On D#000 with n = 1, which is not admitted for K = 3 and m = (2, 1), both give radii (row 120, numbers to %s) and both report that the signs of the return map differ from the stored ones (case 7)."
  % (e(r116["lib_eig_miss"]), e(r119["lib_eig_miss"]), e(r120["largest_relative_difference"])))
r141 = rows_alt[141]
A("- **Case 8 through the whole prediction (rows 141 and 142).** A made-up circular Lagrange solution (masses 0.97, 0.02, 0.01; the angles of Routh's linear analysis as stored angles; eigenvalue miss %s in the library): both codes abstain under case 8 and return neither rho_S2 nor kappa_exact (sentence A1.21); with K = null as well, case 8 in both."
  % e(r141["lib_eig_miss"]))
A("- **The angles as stored (sentence A1.3; rows 32, 121 to 123)** and the action unit (row 124): an angle raised by one turn, read as 1 minus itself or with its sign reversed, the two angles exchanged with their signs and the twist matrix, and the action unit multiplied by 1000: radii in both, numbers to %s, flags equal." % e(A13_worst))
A("- **Cases 12, 19, 23 (row 30), 7 (row 31), 24 (row 34):** as in round 2, the same in both.")
A("- **The list of lines of step R4-7** of both codes for 4315 made-up pairs of angles with K from 1 to 7 and m from -9 to 9 (`altered_inputs.lines_part` of round 1, run again with both new versions): lists equal in %d, classes equal in %d, the test \"sits on a line\" equal in %d."
  % (ALT["lines_of_step_R4_7"]["lists_equal"], ALT["lines_of_step_R4_7"]["classes_equal"], ALT["lines_of_step_R4_7"]["on_a_line_equal"]))
A("- **What an abstaining row holds.** In case 10 (row 116) the library returns, beside the forms without a value, the base radii, E_perp, the cap, the flags and the carriers of both clouds; the second code returns no value in any column of a cloud. Both return K, m, the counts of lines and turning points, kappa and rho_S2. "
  "The text says only that both forms abstain and that rho_S2 and kappa_exact are returned (A1.21). A pipeline has to read the status before any radius column of the library.")
A("- **Not reached in either code:** the cases 5, 9, 13, 15, 16, 17, 21 and 22 and the abstention of sentence A1.23. Case 15 needs a relative equilibrium, which case 8 takes first. For the cases 9 and 16 see section 7.3.")
A("")
A("### 7.2 The four rows that differ: case 6 against case 4")
A("")
A("The stored rotation was replaced by 0 on the first row of each development set whose stored rotation is not 0 (8 rows: %s), alone and together with K = null (rows 125 to 140). M_T is then not the return map of the record, and the stored angles are not its eigenvalue angles." % ", ".join(ALT["rows_with_the_rotation_replaced"]))
A("")
A("| Base row | Library 1.1 | Second code 1.2 | eigenvalue miss formed before any vector is scaled: library; second code | a chosen eigenvalue is a real number: library; second code | library's selection on the second code's matrix | second code's selection on the library's matrix |")
A("|---|---|---|---|---|---|---|")
for rid in ALT["rows_with_the_rotation_replaced"]:
    r = rot[rid]
    a = next(x for x in rows_alt if x["base_row"] == rid and x["alteration"] == "orb.relative_rotation = 0 in place of the stored rotation")
    A("| %s | %s | %s | %.6f; %.6f | %s; %s | %s | %s |" % (
        rid, lib_cell(a), sec_cell(a), r["library: eigenvalue miss formed before any vector is scaled"], r["second: eigenvalue miss formed before any vector is scaled"],
        "yes" if r["library: a chosen eigenvalue is real"] else "no", "yes" if r["second: a chosen eigenvalue is real"] else "no",
        r["selection of the library on the matrix of the second code"].split(" (")[0], r["selection of the second code on the matrix of the library"].split(" (")[0]))
A("")
c2, cp = rot["C2#000"], rot["devC2p#000"]
A("- **Same on 6 of the 8 base rows, different on 2** (C2#000: rows 127 and 128; devC2p#000: rows 137 and 138). K = null changes nothing on any of the 8 (an error or case 4 comes before case 3 is decided).")
A("- **What happens.** Both codes take, for each mode, the eigenvalue of M_T nearest to exp(2 pi i omega_j) and scale its eigenvector by Omega(Re v, Im v); a real eigenvalue has a real eigenvector, Omega is then 0 exactly, and both codes raise the error of case 6 at that point, before the eigenvalue miss is tested (case 4). "
  "On C2#000 and devC2p#000 the target of mode 1 (omega_1 = %.4f and %.4f turns) lies nearest to the group of four eigenvalues of M_T at 1. That group belongs to a defective eigenvalue; the eigenvalue routine returns it spread over about 1e-7 around 1, as real numbers or as complex pairs. "
  "Library, C2#000: %s (differences from 1); second code: %s. The two matrices differ by a relative %s."
  % (c2["omega"][0], cp["omega"][0], ", ".join("%.2g%+.2gi" % (z[0] - 1.0, z[1]) for z in c2["library: eigenvalues within 1e-5 of 1"]),
     ", ".join("%.2g%+.2gi" % (z[0] - 1.0, z[1]) for z in c2["second: eigenvalues within 1e-5 of 1"]), e(c2["largest |M_T of the library - M_T of the second code| over largest |M_T|"])))
A("- **Neither code is at fault.** With the matrices exchanged the outcomes exchange (last two columns): the library's selection on the second code's matrix gives the second code's outcome, and the second code's selection on the library's matrix gives the library's, on 8 of 8 rows. Both codes do what the text says; which outcome an orbit gets is decided by the last digits of M_T.")
A("- **The eigenvalue miss is above 1e-4 on all 8 rows in both codes** (%.3f to %.3f; the two codes differ in it by %s at most). If the miss were tested before a vector is scaled, both codes would abstain under case 4 on 8 of 8 rows." % (MISS_LO, MISS_HI, e(MISS_GAP)))
A("- **Why it matters beyond made-up rows.** The design (`notes/19_round4_design.md`, section 4.8) treats the two outcomes differently: an orbit on which the forms abstain stays in its set; a candidate whose prediction fails leaves it and the walk takes the next one. "
  "In both codes the error of case 6 is raised only when Omega(Re v, Im v) is 0 exactly; on these rows that is a real eigenvalue. For an orbit in scope each stored angle lies at least 0.003 turns from 0 and from 1/2 (case 5 of the text), so a real eigenvalue lies at least 0.018 from each target: "
  "on such an orbit a real eigenvalue can be chosen only when the eigenvalue miss is above 1e-4, that is, on a row that would otherwise abstain under case 4. On the 879 orbits the largest miss is %s. Whether a row of a test family has a miss above 1e-4 is not known here."
  % e(max(S["eigenvalue_miss_largest"]["library"], S["eigenvalue_miss_largest"]["second"])))
A("")
A("### 7.3 Exploratory rows: the scales `orb.ell` and `orb.u` multiplied by powers of ten")
A("")
A("Run to see whether case 9 (a mode square that is not finite) or case 16 (E_perp not a positive finite number) can be reached by altering an input row (`case6_and_scales_round3.py`, base row devH#008). Every scale is a positive finite number, so case 1 does not apply.")
A("")
A("| ell multiplied by | u multiplied by | Library 1.1 | Second code 1.2 | Same status and case |")
A("|---|---|---|---|---|")
for r in sca:
    lib = "radius" if r["lib_status"] == "radius" else ("abstain, case %s" % r["lib_case"] if r["lib_status"] == "abstain" else "error raised (%s), case %s" % (r["lib_reason"].split(":")[0], r["lib_case"]))
    sec_ = "radius" if r["sec_status"] == "radius" else "%s, case %s%s" % (r["sec_status"], r["sec_case"], " (%s)" % r["sec_note"].split(":")[0] if r["sec_status"] == "failed" else "")
    same = ("yes" + (" (numbers to %s)" % e(r["largest_relative_difference"]) if "largest_relative_difference" in r else "")) if r["same_status_and_case"] else "**no**"
    A("| %g | %g | %s | %s | %s |" % (r["factor_ell"], r["factor_u"], lib, sec_, same))
A("")
A("- **The same on %d of 19; different on 5.** With factors from 1e-150 to 1e150 (%d rows) both codes give radii that agree to %s. On the %d other rows a product or a square leaves the range of double precision, and each code ends in an error or under case 8, depending on where its arithmetic first leaves the range. "
  "Read from the tracebacks of three rows (a scratch run): at the factor 1e153 a level of step R4-8 overflows to +infinity, a base radius is then 0, and both codes raise a division error at the quotient P_0.55 / P_0.45 of step R4-12; "
  "at 1e155 the library raises an overflow error where it squares a scale, and the second code finds rank below 8 in step R4-5; at 1e-160 the singular-value routine of the library does not converge, and the second code finds rank below 8. "
  "On 5 rows the library raises an error where the second code abstains under case 8." % (C6["scale_rows_same_status_and_case"], len(sca_rad), e(sca_worst), len(sca) - len(sca_rad)))
A("- **The cases 9 and 16 were not reached** on any of the 19 rows: where the scales are large enough for a mode square to overflow, an earlier step has already left the range of double precision. No alteration of an input row was found that reaches them; in both codes they are run only by their authors' checks with a function replaced.")
A("- The text gives no range for `orb.ell` and `orb.u`. On the 879 input rows ell lies between %.3g and %.3g and u between %.3g and %.3g; the rows of this section say nothing about a row that the preparation can write." % (min(ELL), max(ELL), min(UU), max(UU)))
A("")
A("## 8. Diagnosis by kind")
A("")
A("**On the 879 orbits no orbit is beyond a stated tolerance, and no flag, status or case differs.** What remains is on made-up rows.")
A("")
A("**Kind (a), a fault of the second code: none found.**")
A("")
A("**Kind (c), the library departs from the text: none found.** The six departures of round 2 (rows 10, 11, 15, 23, 24, 25) are closed by library 1.1: both codes give the case that the text names.")
A("")
A("**Kind (b), the text is silent or leaves the outcome to rounding.**")
A("")
A("- (b1) **Case 6 against case 4 (rows 127, 128, 137, 138; section 7.2).** Sentence A1.20 has the error of case 6 raised before case 4 is decided. For an orbit whose stored angle has no eigenvalue of M_T within 1e-4 and whose nearest eigenvalue belongs to the group of four at 1, "
  "the status (\"prediction failed\" or abstention under case 4) then depends on the last digits of M_T. A sentence that would make the status independent of rounding on every row with a miss above 1e-4, proposed for section 4.2 after A1.20: "
  "*\"The eigenvalue miss is formed from the two chosen eigenvalues before an eigenvector is scaled; if it is above 1e-4, case 4 applies and case 6 is not examined.\"* "
  "It needs a change of a few lines in both codes (the miss is tested before the scaling). On the 879 orbits no value should change, since the miss is the same number and is %s at most; by the misses of the table of section 7.2 both codes would then abstain under case 4 on its 8 rows. Neither statement was run: no code was changed. "
  "The other choice is to leave the text and to record that, for an orbit with a miss above 1e-4, the two codes can differ between \"prediction failed\" and \"abstain, case 4\". This is the coordinator's decision; I changed neither code nor text."
  % e(max(S["eigenvalue_miss_largest"]["library"], S["eigenvalue_miss_largest"]["second"])))
A("- (b2) **Scales outside the range in which their squares are doubles (section 7.3).** The text states no range. A sentence would be: *\"The text assumes scales ell and u for which the squares of the scaled coordinates are finite and not zero in double precision; outside that range the outcome is not fixed.\"*")
A("- (b3) **What an abstaining row holds** besides rho_S2 and kappa_exact (section 7.1): the library keeps base radii, E_perp and flags in case 10; the second code holds no cloud value. No status depends on it.")
A("- (b4) **The second cloud, \"and nothing else\" (A1.18):** the second code writes %d further columns for its second cloud (section 3)." % len(s2c["written beyond those seven"]))
A("- (b5) **K or m_j too large for a double (rows 90, 103):** the same outcome in both codes; the text names neither.")
A("- Points of the second-code author's list that this round did not run: the abstention of sentence A1.23 (no case number; not reached by any input tried), how much of the second cloud is formed before the cases 10, 15 and 16 are decided, the orders of arithmetic of A1.8 and A1.13 (the second code kept its own; its tables are the text of round 2 in every cell that both versions fill), the JSON tokens NaN and Infinity in a file.")
A("")
A("**Of no kind: H#039 with own directions.** The sampling error of an orbit that both codes flag ill-conditioned for both forms; the rule of decision 8 covers it by T_own.")
A("")
A("## 9. The tolerances by the rule of `LOGBOOK.md` entry 27, decision 8")
A("")
A("| | default | largest measured difference of an orbit | orbit | value by the rule |")
A("|---|---|---|---|---|")
A("| **T_text** (a code that follows the text) | 1e-4 | %s (seed 2, P_R; %s with seed 1, the registered cloud, P_R) | A#025 | **1e-4** (the default; the largest measured difference is smaller) |"
  % (e(TOL["text: forms, seed 2"]["value"]), e(TOL["text: forms, seed 1"]["value"])))
A("| **T_own** (a code with its own directions) | 1 %% | %s (%r), P_R and P_V | H#039 | **1.11 %% (0.0111)**: the largest measured difference rounded up to the next 0.01 %%, which is larger than 1 %% |" % (pc(m_own, 4), m_own))
A("")
A("- **Unrounded values.** Text's directions: %r (seed 2) and %r (seed 1), both P_R of A#025. Own directions: %r, P_R of H#039 (P_V of H#039: %r)."
  % (TOL["text: forms, seed 2"]["value"], TOL["text: forms, seed 1"]["value"], m_own, float(h39["P_V own"])))
A("- **Orbits on which only one code gives a radius: none** (both give a radius on 879 of 879).")
A("- **Orbits beyond the defaults:** %d of 879 beyond 1e-4 (text's directions, the two forms, both seeds; also 0 for every cloud quantity and rho_S2); %d of 879 beyond 1 %% (own directions: H#039). **Orbits beyond the stated tolerances** (T_text = 1e-4, T_own = 1.11 %%): 0 and 0."
  % (len(S["orbits_beyond_default_text_forms"]), len(S["orbits_beyond_default_own"])))
A("- **Both values are those that decision 8 stated before amendment 1.** The measured differences are the numbers of round 2 to the last digit.")
A("- **Evaluations 3 and 4** use the factors 1 - T_own = 0.9889 and 1 + T_own = 1.0111; they shift a median x by %.4f dex and %.4f dex." % (TOL["dex shift of evaluation 3 (1 - T_own)"], TOL["dex shift of evaluation 4 (1 + T_own)"]))
A("- **Margins.** T_text is a factor %.1f above the largest form difference and a factor %.1f above the largest difference of any cloud quantity (%s, the cap of A#025). T_own is set by one orbit with one stored seed; on every other orbit the difference is %s at most (devH#008)."
  % (TOL["margin of T_text over the largest form difference"], TOL["margin of T_text over the largest cloud quantity"], e(TOL["text: every cloud quantity, both seeds"]["value"]), pc(S["own_orbits_above_half_percent"][1][1])))
A("- **Limits, unchanged from round 2.** Both codes integrate with the same Taylor integrator package (heyoka) at the tolerance 1e-18, with separately written equations. Another integrator was tried by the second-code author on 12 orbits in round 2 (1.2e-06 at most) and was not run again with version 1.2 by its author or here. "
  "T_own is the sampling error of an ill-conditioned orbit and is not a bound on what another seed or another ill-conditioned orbit can show (two clouds of the text's own generator differ by up to 1.25 % on H#039). Neither tolerance was measured on an orbit of a round-4 test family.")
A("")
A("## 10. agreement_reached")
A("")
A("The definition: true when every orbit is within the stated tolerances, statuses and case numbers agree on every row run, and no difference remains that is a fault of either code.")
A("")
A("| Condition | Finding |")
A("|---|---|")
A("| every orbit within the stated tolerances | holds: 0 of 879 beyond T_text = 1e-4, 0 of 879 beyond T_own = 1.11 % |")
A("| statuses and case numbers agree on every row run | does not hold: equal on 879 of 879 orbits and on %d of %d altered rows; different on rows 127, 128, 137, 138 (section 7.2) and on 5 of 19 exploratory rows with extreme scales (section 7.3) |" % (same_alt, n_alt))
A("| no difference remains that is a fault of either code | holds as far as examined: the 4 rows exchange their outcomes when the matrices are exchanged; the 5 exploratory rows lie outside the range of double precision |")
A("")
A("**agreement_reached: false.** The reason is the second condition alone. Whether the 4 rows are closed by the sentence of point (b1), with a change in both codes and one more comparison of the altered rows, or are accepted as a stated limit, is for the coordinator.")
A("")
A("## 11. Files")
A("")
A("Code of round 3, `experiments/136_round4_second_code/compare/` (no file of rounds 1 and 2 is changed; `lib_run.py`, `altered_inputs.py` and `altered_inputs_round2.py` are used again):")
A("")
A("| File | What it does |")
A("|---|---|")
A("| `compare_round3.py` | checks the stored checksums; second code 1.2 against 1.1; the fresh library run against the run of round 2 and the stored tables; the two codes side by side; the tolerances; cross-check with `per_orbit_round2.csv` |")
A("| `altered_inputs_round3.py` | both codes on %d altered or made-up rows (section 7.1); the lists of lines |" % n_alt)
A("| `case6_and_scales_round3.py` | the eigenvalues, the miss and the exchange of matrices on the 8 rows with the rotation replaced (section 7.2); the 19 rows with scaled `ell` and `u` (section 7.3) |")
A("| `report_round3.py` | writes this report and `SHA256_round3.txt` from the files below |")
A("")
A("Results of round 3, `results/136_round4_second_code/compare/`: `REPORT_round3.md` (this file); `per_orbit_round3.csv` (879 rows: both values and the relative difference of every quantity in every comparison, the difference of the orbit by the fixed definition, status, case, the flags and counts of both codes, the items that differ); "
  "`summary_round3.json` (every distribution per set, the lists behind the counts, the tolerances); `lib_dev_round3.csv`, `lib_standin_round3.csv` and their logs (the fresh run of library 1.1); `altered_inputs_round3.csv`, `altered_inputs_round3.json` and the log; `case6_and_scales_round3.json` and the log; `SHA256_round3.txt`.")
A("")
A("To repeat (about 25 minutes of wall time with three workers):")
A("")
A("```")
A("cd <campaign folder>/experiments/136_round4_second_code/compare; export PYTHONDONTWRITEBYTECODE=1")
A("PY=../../../.env/bin/python; R=../../../results/136_round4_second_code")
A("$PY -B lib_run.py --input $R/inputs/standin_prep.jsonl --output $R/compare/lib_standin_round3.csv --workers 3")
A("$PY -B lib_run.py --input $R/inputs/dev_prep.jsonl --output $R/compare/lib_dev_round3.csv --workers 3")
A("$PY -B compare_round3.py; $PY -B altered_inputs_round3.py --workers 3; $PY -B case6_and_scales_round3.py --workers 3; $PY -B report_round3.py")
A("```")
A("")
A("## 12. What was not checked, and what a reader should know")
A("")
A("- **Independence of the integration.** One integrator package in both codes. Nothing was run here with another integrator.")
A("- **The second code was not reviewed line by line.** Read in this round, in version 1.2: `predict`, `read_inputs`, `read_K_m`, `geometry`, `mode_vectors`, `mode_squares`, `cloud_values` and the command line. In the library: `check_inputs`, `check_km`, `record_modes`, `phase_data` and `predict`.")
A("- **The second code's command line was not used.** Its function `predict` was called for each altered row as the command line calls it. No altered row passed through a JSON file, so the reading of the tokens NaN and Infinity and the exit codes were not run here.")
A("- **Cases not reached in either code:** 5, 9, 13, 15, 16, 17, 21, 22 and the abstention of sentence A1.23. The order of case 9 against the cases 10, 15 and 16 (A1.19), which the second code changed for amendment 1, rests on reading both sources (`predict` of each: the test on the rays of the registered cloud stands before the tests for 10, 15 and 16) and on the authors' checks with a function replaced.")
A("- **Further seeds** (section 4.2 of `REPORT_round2.md`) were not run again; the second code's own-directions columns are the text of round 2 in every cell.")
A("- **The worked numbers of section 7 of the text** and the second code's own case tests were not run by me; the second-code author reports them.")
A("- **The full stored tables of experiment 132** (the cloud of 256 directions, the three bases) were not recomputed here; only the 63 columns that `predict` returns were compared.")
A("- **K and m** on the 879 rows are only (1, (0, 0)) and (3, (2, 1)); other values were compared on made-up rows only.")
A("- **Nothing on an orbit of a round-4 test family.** Periods, masses and conditioning there may differ from the development orbits; neither tolerance was measured there.")
A("- **That the tables were written before the comparison** rests on file times and the author's report.")
A("- **Processes.** The library run, the altered rows and the diagnosis each used three workers and one parent, one after the other; the table-reading scripts ran alone. During the library run only short shell commands of this task ran beside it (reading and listing files, `shasum`, a waiting loop). "
  "Three scratch scripts ran one after the other, with three workers at most: two that preceded `case6_and_scales_round3.py` with the same two diagnoses (their printed outcomes are those of the stored file), and one that printed the tracebacks of three rows of section 7.3. "
  "They lie in `/private/tmp/claude-501/s/728465154207/scratchpad/r4build1c/compare-3/`, which a restart of the machine can clear; the statements on tracebacks in section 7.3 rest on that scratch run alone.")
A("- **Files of rounds 1 and 2.** `shasum -c` on the lines of `compare/SHA256.txt` and `compare/SHA256_round2.txt`, from the campaign folder: every file of the two compare folders has its stored checksum. The lines that no longer hold name files that other agents changed for amendment 1 "
  "(`r4_rule.py`, `RULE_TEXT_ROUND4.md`, `r4second.py`, `second/dev_second.csv`, `second/standin_second.csv`, `second/SHA256.txt`, `notes/19_round4_design.md`).")
A("- One machine, one set of library versions.")
A("")

(OUT / "REPORT_round3.md").write_text("\n".join(L))

# ---- checksums
written = ["experiments/136_round4_second_code/compare/compare_round3.py", "experiments/136_round4_second_code/compare/altered_inputs_round3.py",
           "experiments/136_round4_second_code/compare/case6_and_scales_round3.py", "experiments/136_round4_second_code/compare/report_round3.py",
           "results/136_round4_second_code/compare/REPORT_round3.md", "results/136_round4_second_code/compare/per_orbit_round3.csv",
           "results/136_round4_second_code/compare/summary_round3.json", "results/136_round4_second_code/compare/lib_dev_round3.csv",
           "results/136_round4_second_code/compare/lib_dev_round3.log", "results/136_round4_second_code/compare/lib_standin_round3.csv",
           "results/136_round4_second_code/compare/lib_standin_round3.log", "results/136_round4_second_code/compare/altered_inputs_round3.csv",
           "results/136_round4_second_code/compare/altered_inputs_round3.json", "results/136_round4_second_code/compare/altered_inputs_round3.log",
           "results/136_round4_second_code/compare/case6_and_scales_round3.json", "results/136_round4_second_code/compare/case6_and_scales_round3.log"]
read = ["experiments/136_round4_second_code/compare/lib_run.py", "experiments/136_round4_second_code/compare/altered_inputs.py",
        "experiments/136_round4_second_code/compare/altered_inputs_round2.py",
        "experiments/132_round4_rule/r4_rule.py", "experiments/132_round4_rule/RULE_TEXT_ROUND4.md", "experiments/136_round4_second_code/code/r4second.py",
        "results/136_round4_second_code/second/dev_second.csv", "results/136_round4_second_code/second/standin_second.csv",
        "results/136_round4_second_code/second/dev_second_round2.csv", "results/136_round4_second_code/second/standin_second_round2.csv",
        "results/136_round4_second_code/second/SHA256.txt", "results/136_round4_second_code/second/WRITTEN_AT.txt",
        "results/136_round4_second_code/inputs/dev_prep.jsonl", "results/136_round4_second_code/inputs/standin_prep.jsonl",
        "results/132_round4_rule/dev_per_orbit.csv", "results/132_round4_rule/standin_per_orbit.csv",
        "results/136_round4_second_code/compare/lib_dev_round2.csv", "results/136_round4_second_code/compare/lib_standin_round2.csv",
        "results/136_round4_second_code/compare/per_orbit_round2.csv", "results/136_round4_second_code/compare/altered_inputs_round2.json",
        "LOGBOOK.md", "notes/19_round4_design.md"]
lines = ["# SHA-256 of the files of the comparison, round 3 (agent compare-3), written 27 December 2026. Paths relative to the campaign folder.",
         "# This file is not in its own list. REPORT_round3.md is written by report_round3.py from the other result files. The files of rounds 1 and 2 are listed in SHA256.txt and SHA256_round2.txt.",
         "# written in round 3:"]
lines += ["%s  %s" % (sha(ROOT / p), p) for p in written]
lines += ["# read, not written:"]
lines += ["%s  %s" % (sha(ROOT / p), p) for p in read]
(OUT / "SHA256_round3.txt").write_text("\n".join(lines) + "\n")
print("REPORT_round3.md: %d lines; SHA256_round3.txt: %d files" % (len(L), len(written) + len(read)))
