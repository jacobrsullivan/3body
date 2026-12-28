"""Experiment 117, step 6: write results/117_validity_cap/cap_study.md from the JSON files of
steps 2 to 5.

DEVELOPMENT PHASE, exploratory. Integrates nothing; reads definition.json, scores.json,
table_checks.json, orbit_table.csv, checks_raw.json and sections_run.json. The sentences of the
report were written for the results as they came out; the script checks the statements they rest
on (function `claims`) and refuses to write the report if one of them no longer holds.

Run from the campaign folder (2 seconds):
    .env/bin/python -B experiments/117_validity_cap/c06_report.py
"""
from __future__ import annotations

import json
import math

import c_lib as CL
import validity_cap as VC
from c_lib import np

SETS = CL.ALL_SETS
NAMES = {"lagrange": "Lagrange (55)", "opened": "opened (141)", "R4": "R4 (48)", "pilot2": "pilot2 (32)", "R3": "R3 (48)", "R2b": "R2b, 20 turns or more (38)"}
FORMS = ("N3", "N2", "N23", "N3c", "N3_worst", "N3_typ")
POST = ("N3x_worst", "N3x_typ")                      # added after the scores of FORMS were seen
ALLF = FORMS + POST
SHORT = {"N3x_worst": "added later: N3x_worst (nearest line left out)", "N3x_typ": "added later: N3x_typ (nearest line left out)",
         "N3": "N3 (stored)", "N2": "N2 (stored)", "N23": "min(N2, N3) (stored)", "N3c": "N3 cloud (stored chart)", "N3_worst": "N3_worst (orbit level)",
         "N3_typ": "N3_typ (orbit level)", "N3_norm_start": "diagnostic: N3 at the record's start, chart of the neighbour draw"}
A16 = "log10(largest N3 / smallest N3) over 16 sections: median, 84 %, largest"


def f2(x, s=False):
    return CL.fmt(x, 2, s)


def f3(x, s=False):
    return CL.fmt(x, 3, s)


def fac(lg):
    """A factor from its log10, 2 or 3 significant digits."""
    v = 10 ** lg
    return "%.3g" % v if v < 100 else "%.0f" % v


def table(head, rows):
    out = ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)]
    out += ["| " + " | ".join(str(c) for c in r) + " |" for r in rows]
    return "\n".join(out)


def cell(st, binds=True):
    s = "%s / %s / %d of %d (%.3f) / %d of %d" % (f2(st["median_x"], True), f2(st["half_width"]), st["near_right"], st["near_pairs"], st["near_acc"],
                                                 st["within_factor_2"], st["scored"])
    return s + (" [%d]" % st["cap_binds"] if binds and "cap_binds" in st else "")


def claims(D, S, T):
    """The statements the fixed sentences of the report rest on."""
    A = D["a_starting_phase"]["all orbits, 16 sections"]
    assert A["lagrange"]["default"][A16][0] > 1.0 and A["lagrange"]["norm"][A16][0] < 0.6
    per = D["c_normalisation"]["numbering of the bodies and units, by set"]
    worst_norm = max(per[s][chg]["norm"]["|log10| of the factor on N3: median, 84 %, largest"][2] for s in SETS for chg in per[s] if chg != "orbits")
    assert worst_norm < math.log10(1.1), worst_norm
    assert max(D["d_covers"][s][ch]["h3_max of the record / of one circuit - 1: median, 84 %, largest"][2] for s in D["d_covers"] for ch in ("default", "norm")) < 1e-6
    F = S["forms"]
    for k in ("N3", "N2", "N23", "N3c"):
        assert not F[k]["set aside on a catalogue set"], k
    for k in ("N3_worst", "N3_typ"):
        assert F[k]["set aside on a catalogue set"], k
    assert S["PE"]["six sets"]["mean of six shares"] >= max(F[k]["six sets"]["mean of six shares"] for k in FORMS)
    assert all(T["undefined N (NaN) by form"][k] == 0 for k in ("N3", "N2", "N23", "N3c"))
    for k in POST:                                   # the sentences about the added form say "still set aside"
        assert F[k]["set aside on a catalogue set"], k
    for k in ALLF:                                   # every interval of "mean of six minus PE" contains 0 or lies below it
        assert S["head to head"][k]["minus PE"]["mean of six shares: 95 % interval (orbits resampled inside each set)"][0] <= 0, k


def main():
    import pandas as pd
    print(CL.BANNER, flush=True)
    D = json.loads((CL.OUT / "definition.json").read_text())
    S = json.loads((CL.OUT / "scores.json").read_text())
    T = json.loads((CL.OUT / "table_checks.json").read_text())
    raw = json.loads((CL.OUT / "checks_raw.json").read_text())
    runs = json.loads((CL.OUT / "sections_run.json").read_text())
    tab = pd.read_csv(CL.OUT / "orbit_table.csv")
    claims(D, S, T)
    F, H, LAW = S["forms"], S["head to head"], S["as a law"]
    A = D["a_starting_phase"]
    A_all, A_n = A["all orbits, 16 sections"], A["number of sections"]
    per = D["c_normalisation"]["numbering of the bodies and units, by set"]
    Ee = D["e_divisors"]
    lagE = Ee["Lagrange set"]
    c = {k: F[k]["c_N"] for k in list(ALLF) + ["N3_norm_start"]}
    lagT = tab[tab["set"] == "lagrange"]
    und = T["undefined N (NaN) by form"]["N3_worst"]
    n_peri = int(lagT.worst_section_norm.isin([0, 1, CL.P_SECTIONS - 1]).sum())
    n_n2 = int((lagT.N23 == lagT.N2).sum())
    L = []
    w = L.append

    w("# The normal-form cap: what it is, whether it is a property of the orbit, and how it compares with the excursion cap\n")
    w("**" + CL.BANNER + "** Written by `experiments/117_validity_cap/c06_report.py` from the files of `results/117_validity_cap/` named in "
      "each section. Every analysis choice was made with development outcomes in view, with one exception: the list of forms to be scored and the "
      "order of the criteria for a recommendation were written down before any score was computed "
      "(`experiments/117_validity_cap/criteria_before_scores.txt`). Paths are relative to the campaign folder `investigations/rf-influence-v1`. "
      "Units: G = 1. No file of the families hier114 and hpro114 was opened and nothing was computed on them. One disclosure: at 05:58 GMT, "
      "after every number, table and sentence of this report was final, the row of experiment 116 (the hier114 development set) in "
      "`results/registry.csv` was displayed by accident while the format of that file was being read; nothing was changed afterwards except "
      "this sentence (README section 4).\n")

    # ------------------------------------------------------------------ 0
    lg = lambda s, key: D["a_starting_phase"]["all orbits, 16 sections"][s][key]                       # noqa: E731
    k_st = "log10(N3 stored / N3 at the record's start in the chart of the neighbour draw): 16 %, median, 84 %"
    sc, pil = "scoring half", "pilot"
    w("## 0. Answer in brief\n")
    w("Round 3 will test a rule \"the neighbours of a repeating planar three-body orbit at distance rho are regular over the horizon exactly when the "
      "orbit is linearly stable and rho <= rho_pred\". Two caps on the resonance radius rho_geo compete as a stated limit of validity: the excursion "
      "cap PE = min(rho_geo, 1.41 / E_perp) of experiment 115 and a normal-form cap PN = min(rho_geo, c_N x N3). This experiment was asked to turn "
      "N3 into a defined, tested quantity and to compare the two on the six existing development sets. Terms are defined in section 1.\n")
    w("1. **What N3 is.** N3 = 1 / sqrt(h3_max x kappa_exact). h3_max is the largest coefficient of the cubic part of the change of variables that "
      "brings the return map of the orbit to its Birkhoff normal form; kappa_exact converts distance to mode amplitude. Only the 8 terms that are "
      "resonant for every orbit are kept out; a term with a small divisor is not left out, whatever the divisor (section 2). The smaller of N3 and "
      "its quadratic analogue N2 is the campaign's score S3 with the conversion of rho_S2.")
    w("2. **As stored, N3 is a property of the record, not of the orbit.** h3_max is computed at the starting state of the record, in coordinates "
      "that put the origin at body 3. Along a Lagrange development orbit the stored quantity changes by a factor %s (median over 55 orbits; largest "
      "%s) between 16 starting phases, and by a factor of up to %s when the three bodies are numbered in another order. On the five catalogue sets "
      "these changes are small for most orbits (median factor %s to %s along the orbit). The integrator tolerance, the normalisation of the mode "
      "vectors and records of several circuits are harmless (section 3)."
      % (fac(A_all["lagrange"]["default"][A16][0]), fac(A_all["lagrange"]["default"][A16][2]),
         fac(max(per["lagrange"][chg]["default"]["|log10| of the factor on N3: median, 84 %, largest"][2] for chg in per["lagrange"] if chg.startswith("bodies"))),
         fac(min(A_all[s]["default"][A16][0] for s in CL.SET_ORDER)), fac(max(A_all[s]["default"][A16][0] for s in CL.SET_ORDER))))
    w("3. **A form that is a property of the orbit can be built, and it describes the Lagrange set better.** With the section taken as the space in "
      "which the campaign draws its neighbours (orthogonal to the flow in the scale-free norm), h3_max no longer depends on the numbering of the "
      "bodies or on the units, and it varies smoothly along the orbit. Taking the largest value over 16 sections (N3_worst) or the value at the "
      "typical section (N3_typ) gives a number for the orbit. On the 55 Lagrange orbits the rank correlation with the measured radius is %s for the "
      "stored N3, %s for N3_worst and %s for N3_typ (rho_geo: %s; 1 / E_perp: %s). The constant that centres the capped radius on the tuning half "
      "is %s for N3_worst and %s for N3_typ, against %s for the stored N3: close to the value 1 that the argument \"cubic part equal to linear "
      "part\" gives. On the scoring half the share of near pairs right is %s (N3_typ), %s (N3_worst), %s (stored N3), against %s for the excursion "
      "cap and %s for rho_geo alone (section 5)."
      % (f2(lagE["N3"]["rank correlation with rho_50"], True), f2(lagE["N3_worst"]["rank correlation with rho_50"], True),
         f2(lagE["N3_typ"]["rank correlation with rho_50"], True), f2(lagE["rho_geo"]["rank correlation with rho_50"], True),
         f2(lagE["inv_E_perp"]["rank correlation with rho_50"], True), f2(c["N3_worst"]), f2(c["N3_typ"]), f2(c["N3"]),
         f3(F["N3_typ"]["tuned"][sc]["near_acc"]), f3(F["N3_worst"]["tuned"][sc]["near_acc"]), f3(F["N3"]["tuned"][sc]["near_acc"]),
         f3(S["PE"][sc]["near_acc"]), f3(S["rho_geo"][sc]["near_acc"])))
    nh = lambda k, s: F[k]["no harm"][s]                                                                # noqa: E731
    w("4. **But the orbit-level forms are set aside by the coordinator's rule.** Applied unchanged to the catalogue sets, min(rho_geo, %s x N3_worst) "
      "binds on %d of 307 orbits and lowers the share of near pairs right on pilot2 by %s; min(rho_geo, %s x N3_typ) binds on %d of 307 and lowers "
      "it by %s on the opened family and %s on pilot2. The rule sets a cap aside at a loss above 0.02 on any catalogue set (section 6). The "
      "measured radius is %s to %s times N3_typ in the medians of the six sets: one constant cannot serve the Lagrange set and pilot2."
      % (f2(c["N3_worst"]), F["N3_worst"]["no harm"]["pooled"]["cap binds"], f3(-nh("N3_worst", "pilot2")["change of the share of near pairs right"]),
         f2(c["N3_typ"]), F["N3_typ"]["no harm"]["pooled"]["cap binds"], f3(-nh("N3_typ", "opened")["change of the share of near pairs right"]),
         f3(-nh("N3_typ", "pilot2")["change of the share of near pairs right"]),
         "%.2f" % 10 ** S["uncapped distances on the six sets"]["N3_typ"]["range of the set medians"][0],
         "%.2f" % 10 ** S["uncapped distances on the six sets"]["N3_typ"]["range of the set medians"][1]))
    w("   Section 3e shows one reason: on the opened family, R4 and pilot2 the coefficient is set by one small divisor of a line that rho_geo "
      "already counts. A form with that line left out was therefore added after these scores had been seen (N3x, section 4). It binds on fewer "
      "catalogue orbits (%d and %d of 307) and is still set aside: pilot2 loses %s (worst section) and %s (typical section)."
      % (F["N3x_worst"]["no harm"]["pooled"]["cap binds"], F["N3x_typ"]["no harm"]["pooled"]["cap binds"],
         f3(-nh("N3x_worst", "pilot2")["change of the share of near pairs right"]), f3(-nh("N3x_typ", "pilot2")["change of the share of near pairs right"])))
    w("5. **Why the stored N3 passes the same rule.** With c_N = %s the stored form binds on %d of 307 catalogue orbits and changes no catalogue score. "
      "It can do so because its chart makes N3 smaller on the Lagrange orbits and not elsewhere: the stored N3 is %s times the value of the "
      "neighbour chart at the same starting state on the Lagrange set (median), and %s to %s times on the five catalogue sets. The factor comes "
      "from the coordinates (origin at the smallest body, section at pericentre), not from the orbit."
      % (f2(c["N3"]), F["N3"]["no harm"]["pooled"]["cap binds"], "%.2f" % 10 ** A_all["lagrange"][k_st][1],
         "%.2f" % min(10 ** A_all[s][k_st][1] for s in CL.SET_ORDER), "%.2f" % max(10 ** A_all[s][k_st][1] for s in CL.SET_ORDER)))
    d6 = lambda k: H[k]["minus PE"]                                                                     # noqa: E731
    k6, i6, kl, il = ("mean of six shares: difference", "mean of six shares: 95 % interval (orbits resampled inside each set)",
                      "Lagrange scoring half: difference of the share of near pairs right", "Lagrange scoring half: 95 % interval (orbits resampled, 2,000 times)")
    w("6. **Head to head with the excursion cap.** Mean share of near pairs right over the six sets (Lagrange: scoring half): rho_geo %s, PE %s, "
      "PN with the stored N3 %s, with N3_worst %s, with N3_typ %s. Stored N3 minus PE: %s [%s, %s] over the six sets and %s [%s, %s] on the Lagrange "
      "scoring half; both intervals contain 0 (section 7). On the Lagrange set alone the form N3_typ is ahead of the excursion cap (%s [%s, %s] on the "
      "scoring half; ahead in %.0f %% of 500 other splits); on the six sets it is behind (%s [%s, %s]) because of the catalogue sets. No form of "
      "the normal-form cap is ahead of the excursion cap on the six sets."
      % (f3(S["rho_geo"]["six sets"]["mean of six shares"]), f3(S["PE"]["six sets"]["mean of six shares"]), f3(F["N3"]["six sets"]["mean of six shares"]),
         f3(F["N3_worst"]["six sets"]["mean of six shares"]), f3(F["N3_typ"]["six sets"]["mean of six shares"]),
         f3(d6("N3")[k6], True), f3(d6("N3")[i6][0], True), f3(d6("N3")[i6][1], True), f3(d6("N3")[kl], True), f3(d6("N3")[il][0], True), f3(d6("N3")[il][1], True),
         f3(d6("N3_typ")[kl], True), f3(d6("N3_typ")[il][0], True), f3(d6("N3_typ")[il][1], True), 100 * F["N3_typ"]["500 other splits"]["share of splits better than the excursion cap"],
         f3(d6("N3_typ")[k6], True), f3(d6("N3_typ")[i6][0], True), f3(d6("N3_typ")[i6][1], True)))
    w("7. **Recommendation.** The normal-form cap is NOT better defined than the excursion cap: as stored it depends on the record, while "
      "E_perp changed by 2.5 %% over five starting phases on the pilot orbit where experiment 115 tried it "
      "(`results/115_lagrange_verify/verdict.md`) and uses no numbering of the bodies. Made into a property of the orbit, it is NOT better than the "
      "excursion cap as a cap: it is set aside by the rule of LOGBOOK entry 16, decision 3(a). No form is recommended as the primary. If the "
      "coordinator still enters PN in the comparison on hier114 as decision 3 says, the only form that the catalogue rule does not set aside is the "
      "stored one, **c_N = %s** with N3 = 1 / sqrt(h3_max x kappa_exact) from the stored fields; it must then be called a quantity of the record "
      "(starting state and numbering of the bodies as the generator of each family writes them), and its value on a family with another "
      "convention is not predictable from this study. The orbit-level constants are %s (N3_worst) and %s (N3_typ). What deserves a second look "
      "outside the cap question: in the chart of the neighbour draw the distance alone, with no rho_geo, ranks the Lagrange radii better than "
      "every other quantity tried and keeps nearly the same level on all six sets (sections 7.4 and 7.5).\n"
      % ("%.2f" % c["N3"], "%.2f" % c["N3_worst"], "%.2f" % c["N3_typ"]))

    # ------------------------------------------------------------------ 1
    w("## 1. Terms\n")
    w("- **Repeating orbit, neighbour, rho, rung, ladder.** A neighbour is a motion started at distance rho from the orbit in the scale-free norm of "
      "`src/rfi/neighbourhood.py` (positions in units of the orbit's size, velocities in units of its mean speed, mass-weighted); a rung is one "
      "measured distance, the ladder the list of rungs.\n"
      "- **Linearly stable.** Verdict \"stable\" of labeller A (`src/rfi/labels.py`) for displacements in the plane.\n"
      "- **Regular (label v2), rho_50.** `experiments/100_label_repair/README.md` section 6: the neighbour reaches the horizon (2,000 periods on the "
      "Lagrange set), its energy error is at most 1e-9, its MEGNO is at most 3 and its excursion is at most 3 times that of the linearised motion. "
      "rho_50 is the distance at which the share of regular neighbours falls through 1/2, interpolated in log rho between two rungs.\n"
      "- **x, half width, near pair, share of near pairs right.** x = log10(measured rho_50 / predicted radius); x < 0: the prediction is too "
      "generous. Half width: half of the 16 % to 84 % range of x. Near pair: an (orbit, rung) pair with the rung within half a decade of the "
      "measured rho_50; the rule is right for it when [rung <= predicted radius] equals [share of regular neighbours at the rung >= 1/2] "
      "(`results/106_refine_judge/frozen_candidates.md` section 1).\n"
      "- **rho_geo.** The primary candidate radius of `frozen_candidates.md` section 2 (a resonance reach from the twist matrix and the lines of "
      "order up to 4).\n"
      "- **Stability angles omega_1 <= omega_2, Krein signs, twist matrix tau, mode amplitudes z_1, z_2, kappa_exact.** As in `frozen_candidates.md` "
      "section 1. kappa_exact is the mean of |z_1|^2 + |z_2|^2 of a displacement of unit distance.\n"
      "- **Return map, section, chart.** The return map follows a displaced motion once round the orbit and records where it comes back on a "
      "4-dimensional surface through a point of the orbit (the section). A chart is a choice of coordinates on the section.\n"
      "- **Default chart.** The chart of `rfi.normal_form.Frame`: positions relative to body 3, the section orthogonal to the flow and rotation "
      "directions in the plain Euclidean metric of those coordinates.\n"
      "- **Chart of the neighbour draw.** The same construction with orthogonality taken in the scale-free norm: the section is then the space in "
      "which the campaign draws its neighbours (`c_lib.make_norm_frame`).\n"
      "- **Normalising change of variables, h2_max, h3_max, resonance vector, divisor.** Section 2.\n"
      "- **E_perp, PE.** E_perp is the linear-order excursion of the shape per unit displacement (experiment 115, `capped_radius.py`); "
      "PE = min(rho_geo, 1.41 / E_perp).\n"
      "- **Tuning half, scoring half, pilot.** The 48 linearly stable Lagrange draws of experiment 113 split by its seeded permutation into 24 and "
      "24; the 7 linearly stable pilot orbits of experiment 111.\n"
      "- **Catalogue development sets.** opened (141), R4 (48), pilot2 (32), R3 (48, merged ladder), R2b with at least 20 turns of the slower "
      "stability angle within the horizon (38): 307 orbits of the master table of experiment 104.\n"
      "- **A cap binds** on an orbit when it is smaller than rho_geo there.\n")

    # ------------------------------------------------------------------ 2
    w("## 2. What N3 is\n")
    w("Source: `src/rfi/normal_form.py` (function `birkhoff`), written out again in `experiments/117_validity_cap/validity_cap.py` "
      "(`normalising_map`); the two give the same h2_max, h3_max and twist (test 1; recomputed h3_max against stored on %d orbits: largest "
      "relative difference %s, `table_checks.json`).\n" % (T["orbits"], CL.sig(T["h3_max recomputed at the record's start (default chart) / stored: largest relative difference"], 2)))
    w("1. The return map of the orbit is expanded to third order in the section coordinates and written in the complex mode amplitudes z_1, z_2 "
      "and their conjugates (mode vectors scaled so that the signed action of mode j is 2 pi sigma_j |z_j|^2).\n"
      "2. A change of variables z = w + (quadratic part) + (cubic part) is built so that the map in w is a pure twist up to third order.\n"
      "3. **Quadratic part.** Every one of the 40 quadratic monomials is removed. The coefficient of a monomial is (coefficient in the map) / "
      "(divisor); the divisor has modulus 2 |sin(pi k . omega)|, with k the resonance vector of the monomial, of order |k_1| + |k_2| = 1 or 3. "
      "h2_max is the largest modulus among the 40.\n"
      "4. **Cubic part.** After the quadratic step the map has 80 cubic monomials. The 8 with k = (0, 0) are kept: they are the twist matrix. The "
      "other 72 are removed, with coefficient (coefficient after the quadratic step) / (divisor); k has order 2 (44 monomials) or 4 (28). h3_max "
      "is the largest modulus among the 72.\n"
      "5. **What is left out as resonant, and by what threshold.** Only the 8 monomials with k exactly (0, 0). There is no threshold on the "
      "divisor. Near a line k . omega = n of order up to 4 the divisor is small and h2_max or h3_max is large. The pipeline protects itself "
      "elsewhere: the twist status is \"near_resonance\" (abstain) when a line of order up to 4 is closer than 1e-4 turns.\n"
      "6. **N3 = 1 / sqrt(h3_max x kappa_exact)**: the distance at which the largest cubic coefficient times the mean squared mode amplitude "
      "kappa_exact rho^2 equals 1. **N2 = 1 / (h2_max sqrt(kappa_exact))** is the same for the quadratic part.\n"
      "7. **Relation to score S3.** S3_nf_radius = 2 pi min(1 / h2_max^2, 1 / h3_max) / U is an action; with the conversion of rho_S2 it is the "
      "distance sqrt(S3 U / (2 pi kappa_exact)) = min(N2, N3) (test 8). On the Lagrange set this is N2 for %d of 55 orbits.\n" % n_n2)
    w("What the definition does not fix: the coefficients of a change of variables depend on the coordinates in which the map is written. A "
      "linear change of the section coordinates that keeps the symplectic form leaves h2_max and h3_max unchanged (test 5); a curved one does not "
      "(test 7), and neither does another section. The twist matrix has no such freedom. Section 3 measures what this does.\n")

    # ------------------------------------------------------------------ 3
    w("## 3. Is N3 a property of the orbit?\n")
    w("Sources: `checks_raw.json` (direct recomputations, `c02_checks.py`), `sections/` (16 sections per orbit, `c01_sections.py`), "
      "`orbit_table.csv`, `definition.json`. \"Factor on N3\" is the square root of the factor on h3_max.\n")
    w("### 3a. Starting phase of the record\n")
    rows = []
    for e in A["six orbits, five starting phases"]:
        for ch, lab in (("default", "default"), ("norm", "neighbour draw")):
            v = e[ch]
            rows.append([e["set"], "`%s`" % e["id"], lab] + [CL.sig(x, 3) for x in v["N3"]] + ["%.2f" % v["largest N3 / smallest N3"], "%.2f" % v["largest N2 / smallest N2"],
                                                                                              CL.sig(v["tolerance 1e-15 against 1e-18, largest relative difference of h3_max"], 1)])
    w("Six orbits recomputed from five starting phases (fraction of the period after the record's starting state). The Lagrange orbits are the "
      "development draws with the smallest and the largest eccentricity; the catalogue orbits are those with the lowest id of their set.\n")
    w(table(["set", "orbit", "chart", "N3 at 0", "0.2", "0.4", "0.6", "0.8", "largest / smallest N3", "largest / smallest N2", "tolerance (3b)"], rows) + "\n")
    rows = []
    for s in SETS:
        e = A_all[s]
        d, n = e["default"], e["norm"]
        rows.append([NAMES[s], " / ".join(fac(x) for x in d[A16]), d["orbits where N3 changes by more than a factor 2 along the orbit"],
                     " / ".join(fac(x) for x in n[A16]), n["orbits where N3 changes by more than a factor 2 along the orbit"],
                     " / ".join("%.2f" % 10 ** x for x in e[k_st]),
                     " / ".join("%.2f" % 10 ** x for x in e["log10(N3 stored / N3_worst): 16 %, median, 84 %"]),
                     " / ".join("%.2f" % 10 ** x for x in e["log10(N3 stored / N3_typ): 16 %, median, 84 %"])])
    w("All 362 orbits, 16 sections equally spaced in the stretched time of experiment 101 (sections whose twist matrix differs from the stored one "
      "by more than 1e-3 are left out, see below). Columns 2 to 5: largest N3 over smallest N3 along the orbit, median / 84 % point / largest over "
      "the orbits of the set, and the number of orbits where it exceeds 2. Columns 6 to 8: the stored N3 divided by three values in the chart of "
      "the neighbour draw (16 % / median / 84 %).\n")
    w(table(["set", "default chart: factor along the orbit", "orbits above 2", "neighbour chart: factor along the orbit", "orbits above 2",
             "stored N3 / N3 at the same start, neighbour chart", "stored N3 / N3_worst", "stored N3 / N3_typ"], rows) + "\n")
    w("Reading. In the default chart the value on a Lagrange orbit depends on where the record starts by more than a decade (median factor %s), "
      "and it changes irregularly from one section to the next. In the chart of the neighbour draw it varies smoothly by a median factor %s, and "
      "h3_max is largest at pericentre or at a section next to it for %d of 55 orbits. On the catalogue sets the two charts agree within a few "
      "per cent at the record's starting state (column 6) and the variation along the orbit is small for most orbits. Every Lagrange record of "
      "the campaign starts at pericentre (`experiments/111_lagrange_rehearsal/lagrange_family.py`), so the stored numbers of that family are "
      "mutually consistent; they are comparable with those of another family only if that family's generator happens to use an equivalent "
      "convention.\n" % (fac(A_all["lagrange"]["default"][A16][0]), fac(A_all["lagrange"]["norm"][A16][0]), n_peri))
    rel = T["reliable sections (twist within 1e-3 of the stored twist, angles within 1e-6 turns), chart of the neighbour draw, by set: smallest, median, orbits with all 16, orbits below 8"]
    w("**Sections that cannot be used.** The twist matrix does not depend on the section. Over the reliable sections it is reproduced to 1e-3 "
      "by construction of the rule; where the computed twist is off by more, the third-order expansion was computed badly (double precision, a "
      "section close to a close approach of two bodies) and the section is left out. Reliable sections of 16, chart of the neighbour draw "
      "(smallest / median / orbits with all 16 / orbits with fewer than 8): "
      + "; ".join("%s %d / %g / %d / %d" % (s, *rel[s]) for s in SETS) + ". %d orbits (opened family) have 4 to 7 reliable sections and are "
      "reported apart; %d orbit of R2b has fewer than 4, and the orbit-level forms are undefined there (`table_checks.json`).\n"
      % (T["orbits reported apart (4 to 7 reliable sections)"], und))
    rows = []
    for s in SETS:
        e = A_n[s]
        r = [NAMES[s], fac(e["N3_worst, 8 sections / 16 sections, log10: median, 84 %, largest"][2]),
             fac(e["N3_typ, 8 / 16, |log10|: median, 84 %, largest"][2]), e["orbits with 64 sections"]]
        if e["orbits with 64 sections"]:
            r += [fac(e["N3_worst, 16 sections / 64 sections, log10: median, 84 %, largest"][2]),
                  e["N3_worst differs by more than 10 % between 16 and 64 sections (orbits)"],
                  fac(e["N3_typ, 16 / 64, |log10|: median, 84 %, largest"][2]),
                  e["N3_typ differs by more than 10 % between 16 and 64 sections (orbits)"],
                  fac(e["N3_worst over the four interleaved 16-section grids, log10(largest / smallest): median, 84 %, largest"][2]),
                  e["N3_worst changes by more than 10 % with the position of the grid (orbits)"],
                  fac(e["N3_typ over the four interleaved grids, log10(largest / smallest): median, 84 %, largest"][2]),
                  e["N3_typ changes by more than 10 % with the position of the grid (orbits)"]]
        else:
            r += ["-"] * 8
        rows.append(r)
    w("**Number of sections, and the starting phase of the orbit-level forms.** 8 against 16 sections for every orbit; 64 sections for the 55 "
      "Lagrange orbits and the 6 orbits with the lowest ids of four catalogue sets (`sections64/`). The 64 sections contain four interleaved grids of 16: "
      "the registered grid moved along the orbit, which is what another starting phase of the record does to N3_worst and N3_typ. Entries are the "
      "largest factor over the orbits, and the number of orbits above 1.1.\n")
    w(table(["set", "N3_worst: 8 sections over 16, largest", "N3_typ: 8 against 16, largest", "orbits with 64", "N3_worst: 16 over 64, largest", "above 1.1",
             "N3_typ: 16 against 64, largest", "above 1.1", "N3_worst over grid positions, largest", "above 1.1", "N3_typ over grid positions, largest", "above 1.1"], rows) + "\n")

    w("### 3b. Integrator tolerance\n")
    rows = []
    for s in SETS:
        e = D["b_tolerance"][s]
        k3_, k2_ = "h3_max, relative difference between tolerances 1e-15 and 1e-18: median, 84 %, largest", "h2_max: median, 84 %, largest"
        rows.append([NAMES[s]] + [CL.sig(e[ch][k3_][i], 2) for ch in ("default", "norm") for i in (0, 2)] + [e["default"]["orbits above 1 % (h3_max)"], e["norm"]["orbits above 1 % (h3_max)"]])
    w("h3_max at the record's starting state with tolerance 1e-15 against 1e-18 (relative difference; the factor on N3 is half of it).\n")
    w(table(["set", "default chart: median", "largest", "neighbour chart: median", "largest", "orbits above 1 %, default", "orbits above 1 %, neighbour"], rows) + "\n")

    w("### 3c. Normalisation of the mode vectors, numbering of the bodies, units\n")
    nm = D["c_normalisation"]["mode vectors (six orbits)"]
    dev = lambda key: max(abs(e[ch][key] - 1.0) for e in nm for ch in ("default", "norm"))              # noqa: E731
    w("**Mode vectors** (six orbits, both charts). Their phase is free: with random phases h3_max changes by at most %s (relative). Their length "
      "is fixed by the symplectic normalisation; with both vectors 3 times longer h3_max is 9 times larger to %s and kappa_exact 9 times smaller, "
      "so N3 does not change. Lengthening one vector and shortening the other (x 2, x 1/2) changes h3_max by a factor %s to %s: the normalisation "
      "that makes 2 pi |z_j|^2 an action is part of the definition.\n"
      % (CL.sig(dev("h3 with random mode phases / h3"), 1), CL.sig(dev("h3 with both mode vectors x 3 / (9 h3)"), 1),
         CL.sig(min(e[ch]["h3 with mode vectors x (2, 1/2) / h3"] for e in nm for ch in ("default", "norm")), 2),
         CL.sig(max(e[ch]["h3 with mode vectors x (2, 1/2) / h3"] for e in nm for ch in ("default", "norm")), 2)))
    rows = []
    kk = "|log10| of the factor on N3: median, 84 %, largest"
    for s in SETS:
        e = per[s]
        body = [chg for chg in e if chg.startswith("bodies")]
        r = [NAMES[s].split(" (")[0], e["orbits"]]
        for ch in ("default", "norm"):
            r.append(fac(max(e[chg][ch][kk][0] for chg in body)) + " / " + fac(max(e[chg][ch][kk][2] for chg in body)))
        for chg in ("unit of length x 4", "unit of mass x 9"):
            for ch in ("default", "norm"):
                r.append(fac(e[chg][ch][kk][2]))
        rows.append(r)
    w("**Numbering of the bodies and units** at the record's starting state (`c02_checks.py`, group \"chart\": all 55 Lagrange orbits, the 12 "
      "orbits with the lowest ids of four catalogue sets, the 4 orbits of R2b with the fewest steps). Factor on N3 when the bodies are numbered in another cyclic "
      "order (median / largest over the orbits, the larger of the two orders), when the unit of length is 4 times larger and when the unit of "
      "mass is 9 times larger (largest over the orbits; after the scaling that N3 should have).\n")
    w(table(["set", "orbits", "renumbering, default chart", "renumbering, neighbour chart", "length, default", "length, neighbour", "mass, default", "mass, neighbour"], rows) + "\n")
    w("Reading. In the default chart the origin of the coordinates is body 3 and the section is orthogonal in the plain Euclidean metric of "
      "heliocentric positions and barycentric momenta; both choices enter h3_max. The Lagrange generator numbers the bodies by decreasing mass, so "
      "the origin is the smallest body. In the chart of the neighbour draw neither the numbering nor the units matter (largest factor %s over "
      "all rows above).\n" % fac(max(per[s][chg]["norm"][kk][2] for s in SETS for chg in per[s] if chg != "orbits")))

    w("### 3d. Records of several circuits\n")
    rows = []
    for s, e in D["d_covers"].items():
        for ch, lab in (("default", "default"), ("norm", "neighbour draw")):
            v = e[ch]
            rows.append([s, e["orbits"], lab, CL.sig(v["h3_max of the record / of one circuit - 1: median, 84 %, largest"][2], 1),
                         CL.sig(v["h2_max: median, 84 %, largest"][2], 1), "%d of %d" % (v["same resonance vector gives h3_max"], e["orbits"]),
                         " / ".join(CL.sig(x, 2) for x in v["smallest cubic divisor, record: smallest, median"]),
                         " / ".join(CL.sig(x, 2) for x in v["smallest cubic divisor, one circuit: smallest, median"])])
    w("Every record of R3 and of pilot1 is three circuits of a shorter orbit (K = 3). The normalising change of variables of the map applied K "
      "times is that of the map itself: a change of variables that turns the map into a twist turns its K-th power into a twist, and the "
      "solution is unique once the 8 resonant terms are fixed. The record has other divisors (2 |sin(pi K k . omega')|), and its coefficients in "
      "the map are smaller by the same factors. So **N3 need not be computed on the shorter orbit**; h3_max of the record and of one circuit "
      "agree to rounding. What must be taken from the shorter orbit is the bookkeeping of section 3e: which divisor is small. (The slow mode of "
      "these records is the complex conjugate of the circuit's slow mode; resonance vectors were matched accordingly.)\n")
    w(table(["set", "orbits", "chart", "h3_max: largest relative difference", "h2_max", "same vector gives h3_max", "smallest cubic divisor, record: smallest / median",
             "one circuit: smallest / median"], rows) + "\n")
    w("Twist matrix of the record against K times that of one circuit: largest relative difference %s (R3). Test 6 shows the same on a "
      "synthetic map. One caution: the pipeline's status \"near_resonance\" is decided on the record's own angles, so a record of several "
      "circuits can abstain where one circuit would not.\n"
      % CL.sig(D["d_covers"]["R3"]["twist matrix, record against K x one circuit (modes matched): largest relative difference"], 1))

    w("### 3e. Small divisors\n")
    for title, blk in Ee.items():
        if not title.startswith(("stored", "N3_worst")):
            continue
        rows = []
        for s in SETS:
            e = blk[s]
            vc = sorted(e["resonance vector that gives h3_max (count)"].items(), key=lambda kv: -kv[1])
            rows.append([NAMES[s], ", ".join("(%s): %d" % (k, v) for k, v in vc[:4]) + (" ..." if len(vc) > 4 else ""), "%d / %d" % tuple(e["order 2 / order 4"]),
                         e["it is the vector with the smallest divisor"], " / ".join("%.2f" % x for x in e["divisor of that term: 16 %, median, 84 %"]),
                         e["divisor below 0.5 (within 0.08 turns of the line)"], e["below 0.1 (within 0.016 turns)"],
                         e["that vector exceeds every other vector by more than a factor 2"], e["set by one small divisor (divisor below 0.5 and factor above 2)"]])
        w("**%s.** Which resonance vector gives h3_max, and how small its divisor is (a divisor is at most 2; 0.5 means that k . omega is within "
          "0.08 turns of a whole number). \"One vector alone\": its largest coefficient exceeds that of every other vector by more than a factor 2. "
          "For R3 the vector and its divisor are those of one circuit.\n" % title)
        w(table(["set", "vector (k1,k2): orbits", "order 2 / 4", "it has the smallest divisor", "its divisor: 16 % / median / 84 %", "divisor below 0.5", "below 0.1",
                 "one vector alone", "one small divisor (below 0.5 and alone)"], rows) + "\n")
    st, wo = Ee["stored N3 (default chart, record's start)"], Ee["N3_worst (chart of the neighbour draw, worst section)"]
    one = "set by one small divisor (divisor below 0.5 and factor above 2)"
    top = lambda s_: max(st[s_]["resonance vector that gives h3_max (count)"].items(), key=lambda kv: kv[1])                # noqa: E731
    w("Reading. The answer differs between the sets. On the Lagrange set the stored h3_max is set by one small divisor on %d of 55 orbits (median "
      "divisor %.2f): there N3 measures the size of the cubic terms, not the nearness of a line. On the opened family, R4 and pilot2 it is set "
      "by one small divisor on %d of 141, %d of 48 and %d of 32 orbits; in R4 and pilot2 the vector is (%s) for %d and %d orbits, a line in the "
      "slow angle alone. On R3 the divisor is not small (median %.2f on one circuit). In all, %d of 362 orbits.\n"
      % (st["lagrange"][one], st["lagrange"]["divisor of that term: 16 %, median, 84 %"][1], st["opened"][one], st["R4"][one], st["pilot2"][one],
         top("R4")[0], top("R4")[1], st["pilot2"]["resonance vector that gives h3_max (count)"].get(top("R4")[0], 0),
         st["R3"]["divisor of that term: 16 %, median, 84 %"][1], sum(st[s_][one] for s_ in SETS)))
    rows = []
    for f in ("N3", "N2", "N3c", "N3_norm_start", "N3_worst", "N3_typ", "inv_E_perp", "rho_geo"):
        e = lagE[f]
        g = lambda key: f2(e.get(key), True)                                                            # noqa: E731
        iv = e.get("the same, 95 % interval over 1,000 resamples: omega_1, m2 and m3")
        rows.append([{"inv_E_perp": "1 / E_perp", "rho_geo": "rho_geo"}.get(f, SHORT.get(f, f)), g("rank correlation with rho_50"), g("rank correlation with omega_1"),
                     g("rank correlation with rho_50 after removing omega_1"), g("rank correlation with rho_50 after removing omega_1 and omega_2"),
                     g("rank correlation with rho_50 after removing omega_1, m2 and m3") + (" [%s, %s]" % (f2(iv[0], True), f2(iv[1], True)) if iv else ""),
                     g("rank correlation with rho_50 after removing beta, q and e"), g("rank correlation with rho_50 after removing rho_geo"),
                     "%.2f" % e["share of the variance of log10 N explained by log10 omega_1"],
                     "%.2f" % e["share of the variance of log10 N explained by log10 omega_1, log10 m2, log10 m3"]])
    w("**Lagrange set: is N3 a restatement of \"the slow angle is small\"?** On this family omega_1 (the angle of the mode whose rhythm is "
      "close to one turn per period) runs from %s to %s turns, median %s; where it is small the divisors of the vectors (1, 0) and (2, 0) are "
      "small with it. Rank correlations over the 55 orbits; \"after removing\" is the correlation of the residuals of the ranks.\n"
      % (CL.sig(lagT.omega_1.min(), 2), CL.sig(lagT.omega_1.max(), 2), CL.sig(lagT.omega_1.median(), 2)))
    w(table(["quantity", "with rho_50", "with omega_1", "with rho_50 after removing omega_1", "omega_1, omega_2", "omega_1, m2, m3 [95 % interval]", "beta, q, e", "rho_geo",
             "variance of log N explained by log omega_1", "by log omega_1, log m2, log m3"], rows) + "\n")
    pr = lagE["stored N3: parts"]
    w("Reading. No. The stored N3 has a rank correlation of %s with omega_1; log omega_1 explains %.0f %% of the variance of log N3 and the "
      "angle with the two smaller masses %.0f %%. After omega_1 and the two masses are removed the stored N3 keeps a rank correlation of %s with "
      "the measured radius, and N3_typ %s. The divisors play no part on this family: without any divisor (largest numerator alone) the rank "
      "correlation of the stored form with rho_50 is %s, and that of the divisor of its term %s.\n"
      % (f2(lagE["N3"]["rank correlation with omega_1"], True), 100 * lagE["N3"]["share of the variance of log10 N explained by log10 omega_1"],
         100 * lagE["N3"]["share of the variance of log10 N explained by log10 omega_1, log10 m2, log10 m3"],
         f2(lagE["N3"]["rank correlation with rho_50 after removing omega_1, m2 and m3"], True), f2(lagE["N3_typ"]["rank correlation with rho_50 after removing omega_1, m2 and m3"], True),
         f2(pr["rank correlation of rho_50 with N computed without the divisors (largest numerator)"], True), f2(pr["rank correlation of rho_50 with that divisor"], True)))
    dc = Ee["lines counted by rho_geo"]
    rows = []
    for s in SETS:
        e = dc[s]
        rows.append([NAMES[s], f2(e["rank correlation of stored N3 with rho_geo"], True), f2(e["rank correlation of N3_typ with rho_geo"], True),
                     f2(e.get("rank correlation of rho_50 with rho_geo (radius inside the ladder)"), True),
                     f2(e.get("rank correlation of rho_50 with N3 (radius inside the ladder)"), True), f2(e.get("rank correlation of rho_50 with N3 after removing rho_geo"), True),
                     f2(e.get("rank correlation of rho_50 with N3_typ (radius inside the ladder)"), True), f2(e.get("rank correlation of rho_50 with N3_typ after removing rho_geo"), True)])
    w("**Are the lines that rho_geo counts counted twice?** The divisors of the cubic terms belong to the vectors of order 2 and 4, those of the "
      "quadratic terms to orders 1 and 3. These are the lines of order up to 4 that rho_geo uses (for a record of several circuits rho_geo keeps "
      "only the lines of one circuit, and so do the coefficients, section 3d). So yes: both quantities shrink when the orbit approaches a line of "
      "order up to 4. They do not measure the same thing. rho_geo asks how far in action the twist has to carry a neighbour to reach the line; N3 "
      "asks how strongly the line already deforms the coordinates at the orbit, and it contains the strength of the term, which rho_geo ignores. "
      "On the Lagrange set the vector of h3_max is the vector of the main line of rho_geo for %d of 55 orbits. On R4 and pilot2, where one "
      "small divisor sets h3_max, the cap and rho_geo respond to the same line, and that is where the orbit-level cap does harm (section 6).\n"
      % dc["lagrange"]["orbits where the vector of h3_max (reduced) is the vector of the main line of rho_geo"])
    w(table(["set", "N3 (stored) with rho_geo", "N3_typ with rho_geo", "rho_50 with rho_geo", "rho_50 with N3 (stored)", "after removing rho_geo", "rho_50 with N3_typ",
             "after removing rho_geo"], rows) + "\n")

    px = Ee["nearest line left out (form added after the scores)"]
    rows = []
    for s in SETS:
        e = px[s]
        rows.append([NAMES[s], e["orbits where N3_worst changes"], e["orbits where it grows by more than a factor 2"],
                     " / ".join("%.2f" % x for x in e["N3x_worst / N3_worst: median, 84 %, largest"]), e["orbits where N3_typ changes"],
                     " / ".join("%.2f" % x for x in e["N3x_typ / N3_typ: median, 84 %, largest"]),
                     " / ".join("%.2f" % x for x in e["divisor of the nearest line: 16 %, median, 84 %"])])
    w("**The nearest line left out** (the form N3x, added after the scores, section 4): the vector with the smallest divisor and every vector "
      "on the same line are left out of the largest coefficient, at every section. What this changes:\n")
    w(table(["set", "orbits where N3_worst changes", "by more than a factor 2", "N3x_worst / N3_worst: median / 84 % / largest", "orbits where N3_typ changes",
             "N3x_typ / N3_typ: median / 84 % / largest", "divisor of the nearest line: 16 % / median / 84 %"], rows) + "\n")

    # ------------------------------------------------------------------ 4
    n64 = sum(A_n[s_]["orbits with 64 sections"] for s_ in SETS)
    gw = sum(A_n[s_].get("N3_worst changes by more than 10 % with the position of the grid (orbits)", 0) for s_ in SETS)
    gt = sum(A_n[s_].get("N3_typ changes by more than 10 % with the position of the grid (orbits)", 0) for s_ in SETS)
    w("## 4. The forms that were scored\n")
    w("Exact definitions: module text of `experiments/117_validity_cap/validity_cap.py`. The six forms above the last row of the table were "
      "fixed before any score (`criteria_before_scores.txt`).\n")
    w(table(["name", "definition", "section and chart", "property of the orbit?"], [
        ["N3", "1 / sqrt(h3_max kappa_exact)", "record's starting state, default chart (the stored h3_max)", "no (3a, 3c)"],
        ["N2", "1 / (h2_max sqrt(kappa_exact))", "the same", "no"],
        ["N23", "min(N2, N3) = sqrt(S3 U / (2 pi kappa_exact))", "the same", "no"],
        ["N3c", "cloud form: for each ray of the fixed cloud of rho_geo, the largest cubic term with the ray's own mode amplitudes a_1, a_2 over the size "
                "sqrt(a_1^2 + a_2^2) of the linear part; the level that rays of weight 1/2 reach", "the same", "no"],
        ["N3_worst", "1 / sqrt(largest h3_max over the reliable sections x kappa_exact)", "16 sections, chart of the neighbour draw",
         "numbering, units, tolerance, circuits: yes. Starting phase: within 10 %% on %d of %d orbits checked (3a)" % (n64 - gw, n64)],
        ["N3_typ", "1 / sqrt(h3_max at the typical section x kappa_exact): the value that reliable sections of time weight 1/2 reach or exceed", "16 sections, chart of the neighbour draw",
         "numbering, units, tolerance, circuits: yes. Starting phase: within 10 %% on %d of %d orbits checked (3a)" % (n64 - gt, n64)],
        ["N3x_worst, N3x_typ (added after the scores)", "as the two rows above, with the nearest resonance line left out of h3_max at every section: the cubic vector with the smallest "
         "divisor 2 |sin(pi k . omega)| (angles of one circuit) and every vector on the same line (k1, k2, n) / gcd", "16 sections, chart of the neighbour draw", "as the two rows above (not checked apart)"]]) + "\n")
    w("N3_worst and N3_typ were added because checks 3a and 3c forced them, before any score. N3x was added after the scores of the six forms "
      "above had been seen, because section 3e showed that on three catalogue sets the coefficient responds to a line that rho_geo already "
      "counts; it has no tuned number, and it is one of several ways such a line could have been left out. One diagnostic row appears in some "
      "tables: N3 at the record's starting state in the chart of the neighbour draw (it separates the effect of the chart from that of the "
      "section). Undefined values: 0 of 362 for the four record-level forms; %d of 362 for the orbit-level forms (fewer than 4 reliable "
      "sections; in R2b), where the rule abstains and the scores below use rho_geo alone.\n" % und)

    # ------------------------------------------------------------------ 5
    w("## 5. The constant\n")
    w("Source: `scores.json` (`c05_scores.py`). Rule: c such that the median of x of min(rho_geo, c x N) is 0 on the 24 orbits of the tuning half. "
      "Cells: median x / half width / near pairs right (share) / orbits within a factor 2 [orbits where the cap binds].\n")
    rows = [["rho_geo", "-", "-", cell(S["rho_geo"]["tuning half"]), cell(S["rho_geo"][sc]), cell(S["rho_geo"][pil]), cell(S["rho_geo"]["all 55"])],
            ["PE = min(rho_geo, 1.41 / E_perp)", "1.41 (tuned again here: %.3f)" % S["PE"]["c_E tuned again here on the tuning half"], "-", cell(S["PE"]["tuning half"]),
             cell(S["PE"][sc]), cell(S["PE"][pil]), cell(S["PE"]["all 55"])]]
    for k in list(ALLF) + ["N3_norm_start"]:
        e = F[k]
        rows.append([SHORT[k], "%.3g" % e["c_N"], f2(math.log10(e["c_N"]), True), cell(e["tuned"]["tuning half"]), cell(e["tuned"][sc]), cell(e["tuned"][pil]), cell(e["tuned"]["all 55"])])
    w(table(["radius", "c", "log10 c", "tuning half (24)", "scoring half (24)", "pilot (7)", "all 55 (not out of sample)"], rows) + "\n")
    rows = []
    sp_pe = S["PE"]["500 other splits"]
    rows.append(["PE", " / ".join("%.3g" % x for x in sp_pe["tuned c_E: 2.5 %, 50 %, 97.5 %"]), "%.2f" % (sp_pe["tuned c_E: 2.5 %, 50 %, 97.5 %"][2] / sp_pe["tuned c_E: 2.5 %, 50 %, 97.5 %"][0]),
                 "%s [%s, %s]" % (f3(sp_pe["gain over rho_geo: mean"], True), f3(sp_pe["gain: 2.5 %, 50 %, 97.5 %"][0], True), f3(sp_pe["gain: 2.5 %, 50 %, 97.5 %"][2], True)),
                 "%.0f %%" % (100 * sp_pe["share of splits with a gain"]), "-", "-"])
    for k in list(ALLF) + ["N3_norm_start"]:
        e = F[k]["500 other splits"]
        rows.append([SHORT[k], " / ".join("%.3g" % x for x in e["tuned c: 2.5 %, 50 %, 97.5 %"]), "%.2f" % e["ratio of the 97.5 % to the 2.5 % point"],
                     "%s [%s, %s]" % (f3(e["gain over rho_geo: mean"], True), f3(e["gain: 2.5 %, 50 %, 97.5 %"][0], True), f3(e["gain: 2.5 %, 50 %, 97.5 %"][2], True)),
                     "%.0f %%" % (100 * e["share of splits with a gain"]),
                     "%s [%s, %s]" % (f3(e["share of near pairs right minus that of the excursion cap tuned on the same half: mean"], True), f3(e["the same: 2.5 %, 50 %, 97.5 %"][0], True),
                                      f3(e["the same: 2.5 %, 50 %, 97.5 %"][2], True)),
                     "%.0f %% / %.0f %%" % (100 * e["share of splits better than the excursion cap"], 100 * e["share of splits worse"])])
    w("**Stability of the constant over 500 other splits** of the 48 draws into 24 and 24 (seed [20270117, 1]); the excursion cap is tuned again on "
      "the same half of each split. Gain: share of near pairs right on the scoring half minus that of rho_geo.\n")
    w(table(["cap", "tuned c: 2.5 % / median / 97.5 %", "97.5 % over 2.5 %", "gain over rho_geo: mean [95 % of splits]", "splits with a gain",
             "minus excursion cap: mean [95 % of splits]", "splits better / worse than the excursion cap"], rows) + "\n")
    rows = []
    for k in list(ALLF) + ["N3_norm_start"]:
        e = F[k]["at c = 1 (cubic part equal to linear part, no tuning)"]
        rows.append([SHORT[k], "%.3g" % F[k]["c_N"], f2(math.log10(F[k]["c_N"]), True), cell(e[sc]), cell(e["all 55"])])
    w("**The principled value.** \"Cubic part equal to linear part\" is c = 1. The table gives the tuned value, its distance from 1 in decades, "
      "and the scores at c = 1 with nothing tuned.\n")
    w(table(["cap", "tuned c", "log10 (tuned c / 1)", "c = 1: scoring half", "c = 1: all 55"], rows) + "\n")
    w("Reading. The stored N3 needs a constant %.1f times the principled value, N2 one of %.0f. In the chart of the neighbour draw the tuned "
      "constants are %.2f (worst section) and %.2f (typical section): within a factor %.1f of 1. The stored form's large constant is the chart "
      "factor of section 3a; it is not a property of the orbits.\n" % (c["N3"], c["N2"], c["N3_worst"], c["N3_typ"], max(c["N3_worst"], 1 / c["N3_typ"])))
    bands = [b["beta"] for b in F["N3"]["by band of beta"]]
    rows = []
    for i, b in enumerate(bands):
        e0 = F["N3"]["by band of beta"][i]
        rows.append(["%.2f to %.2f" % tuple(b), e0["orbits"], f2(e0["median x, rho_geo"], True), "%s [%d]" % (f2(e0["median x, excursion cap"], True), e0["excursion cap binds"])]
                    + ["%s [%d]" % (f2(F[k]["by band of beta"][i]["median x, this cap"], True), F[k]["by band of beta"][i]["cap binds"]) for k in ALLF])
    w("**By band of the mass parameter beta** (all 55 orbits, so half of the draws were used for tuning; median x of the capped radius [orbits "
      "where the cap binds]). Experiment 113 found the excursion cap too strict for beta from 0.08 to 0.12.\n")
    w(table(["beta", "orbits", "rho_geo", "PE"] + [SHORT[k].replace("added later: ", "") for k in ALLF], rows) + "\n")
    b0 = lambda k: F[k]["by band of beta"][0]["median x, this cap"]                                     # noqa: E731
    w("Reading. No development orbit has beta between 0.62 and 0.90 (no linearly stable draw there). In the band 0.08 to 0.12 every cap is too "
      "strict; the excursion cap by %s decades, the stored N3 by %s, N3_worst by %s and N3_typ by %s. The normal-form caps leave %.1f (stored N3) "
      "to %.1f (N3_typ) of the defect of the excursion cap there; none removes it.\n"
      % (f2(F["N3"]["by band of beta"][0]["median x, excursion cap"], True), f2(b0("N3"), True), f2(b0("N3_worst"), True), f2(b0("N3_typ"), True),
         b0("N3") / F["N3"]["by band of beta"][0]["median x, excursion cap"], b0("N3_typ") / F["N3"]["by band of beta"][0]["median x, excursion cap"]))

    # ------------------------------------------------------------------ 6
    w("## 6. No harm on the catalogue development sets\n")
    w("Source: `scores.json`, key `no harm`. Each cap is applied unchanged, with the constant of section 5. Cells: orbits where the cap binds; "
      "median x before -> after; half width before -> after; share of near pairs right before -> after (change). The coordinator's rule "
      "(LOGBOOK entry 16, decision 3a) sets a cap aside if it lowers the share of near pairs right on any catalogue set by more than 0.02. "
      "The excursion cap binds on 0 of 307 catalogue orbits (experiment 115). Where an orbit-level form is undefined (%d of the 38 orbits of R2b: "
      "fewer than 4 reliable sections) the orbit is scored with rho_geo alone.\n" % und)
    rows = []
    for k in list(ALLF) + ["N3_norm_start"]:
        e = F[k]["no harm"]
        r = [SHORT[k] + " (c = %.3g)" % F[k]["c_N"]]
        for s in CL.SET_ORDER:
            v = e[s]
            r.append("%d of %d; %s -> %s; %s -> %s; %.3f -> %.3f (%s)" % (v["cap binds"], v["orbits"], f2(v["before"]["median_x"], True), f2(v["after"]["median_x"], True),
                                                                        f2(v["before"]["half_width"]), f2(v["after"]["half_width"]), v["before"]["near_acc"], v["after"]["near_acc"],
                                                                        f3(v["change of the share of near pairs right"], True)))
        p = e["pooled"]
        r += ["%d of 307; %.3f -> %.3f (%s)" % (p["cap binds"], p["before"], p["after"], f3(p["change"], True)),
              ", ".join(F[k]["set aside on a catalogue set"]) or "no",
              "%.3g (x %.2f)" % (F[k]["largest constant on a grid at which some catalogue set loses more than 0.02"], 1 / F[k]["tuned constant / that constant"])
              if F[k]["largest constant on a grid at which some catalogue set loses more than 0.02"] else "-"]
        rows.append(r)
    w(table(["cap", "opened", "R4", "pilot2", "R3", "R2b", "pooled", "set aside on", "largest c that still harms a set (relative to the tuned c)"], rows) + "\n")
    U = S["uncapped distances on the six sets"]
    rows = []
    for k in ["N3", "N2", "N3c", "N3_norm_start", "N3_worst", "N3_typ", "N3x_worst", "N3x_typ", "rho_geo", "inv_E_perp"]:
        e = U[k]
        rows.append([{"inv_E_perp": "1 / E_perp", "rho_geo": "rho_geo"}.get(k, SHORT.get(k, k))] + ["%s / %s" % (f2(e[s]["median"], True), f2(e[s]["half width"])) for s in ["lagrange (all 55)"] + list(CL.SET_ORDER)]
                    + [f2(e["sd of the set medians"]), "%s to %s" % (f2(e["range of the set medians"][0], True), f2(e["range of the set medians"][1], True))])
    w("**Why the orbit-level forms fail here: the uncapped distances on the six sets.** log10(rho_50 / N) with no constant and no rho_geo, orbits "
      "with the radius inside the ladder: median / half width per set, and the spread of the six medians. A cap c x N that is to leave a set "
      "alone needs log10 c above that set's values; a cap that is to repair the Lagrange set needs log10 c near the Lagrange median.\n")
    w(table(["distance", "Lagrange", "opened", "R4", "pilot2", "R3", "R2b", "sd of the six medians", "range of the medians"], rows) + "\n")
    u3 = U["N3_typ"]
    w("Reading. For N3_typ the six medians lie between %s and %s: on every set the median of the measured radius is within a factor %.1f of the distance "
      "at which the cubic part of the change of variables equals its linear part, while N3_typ itself spans %.1f decades over the 362 orbits. That "
      "is the reason the cap was proposed. It is also the reason it cannot be a cap beside rho_geo: the Lagrange median (%s) is below the "
      "medians of opened (%s), R4 (%s) and pilot2 (%s), so a constant that centres the Lagrange set cuts into those sets, where rho_geo is "
      "already right. The stored form avoids this only through the factor %.2f of section 3a on the Lagrange set.\n"
      % (f2(u3["range of the set medians"][0], True), f2(u3["range of the set medians"][1], True), 10 ** max(abs(x) for x in u3["range of the set medians"]),
         math.log10(tab.N3_typ.max() / tab.N3_typ.min()), f2(u3["lagrange (all 55)"]["median"], True), f2(u3["opened"]["median"], True), f2(u3["R4"]["median"], True),
         f2(u3["pilot2"]["median"], True), 10 ** A_all["lagrange"][k_st][1]))

    # ------------------------------------------------------------------ 7
    w("## 7. Head to head with the excursion cap\n")
    w("Source: `scores.json`, keys `head to head`, `as a law`; `disagreements.csv`. PE = min(rho_geo, 1.41 / E_perp) with E_perp of "
      "`results/115_lagrange_verify/frames.csv`; its scores here equal those of `results/115_lagrange_verify/primary.md`.\n")
    w("### 7.1 Share of near pairs right\n")
    rows = [["rho_geo"] + ["%.3f" % x for x in S["rho_geo"]["six sets"]["shares"]] + ["%.3f" % S["rho_geo"]["six sets"]["mean of six shares"], "%.3f" % S["rho_geo"]["six sets"]["sd of six medians of x"], "-", "-"],
            ["PE"] + ["%.3f" % x for x in S["PE"]["six sets"]["shares"]] + ["%.3f" % S["PE"]["six sets"]["mean of six shares"], "%.3f" % S["PE"]["six sets"]["sd of six medians of x"], "-", "-"]]
    for k in list(ALLF) + ["N3_norm_start"]:
        e, h = F[k]["six sets"], H[k]["minus PE"]
        rows.append([SHORT[k]] + ["%.3f" % x for x in e["shares"]] + ["%.3f" % e["mean of six shares"], "%.3f" % e["sd of six medians of x"],
                                                                    "%s [%s, %s]" % (f3(h[k6], True), f3(h[i6][0], True), f3(h[i6][1], True)),
                                                                    "%s [%s, %s]" % (f3(h[kl], True), f3(h[il][0], True), f3(h[il][1], True))])
    w("Six sets: the five catalogue sets and the Lagrange scoring half. Differences are this cap minus PE; intervals are 95 % intervals of a "
      "paired resampling of the orbits inside each set (2,000 resamples, seed [20270117, 2]). They treat the orbits as independent.\n")
    w(table(["radius", "opened", "R4", "pilot2", "R3", "R2b", "Lagrange scoring half", "mean of six", "sd of six medians of x", "mean of six minus PE [95 %]",
             "Lagrange scoring half minus PE [95 %]"], rows) + "\n")
    w("### 7.2 Orbit by orbit\n")
    rows = []
    kd = "Lagrange orbits where the two capped radii differ by more than a factor 2"
    for k in ALLF:
        e = H[k][kd]
        a3 = H[k]["all 55 orbits: this cap nearer / excursion cap nearer / equal"]
        cb = H[k]["catalogue orbits where the cap binds"]
        rows.append([SHORT[k], e["all 55"], e["this cap nearer to the measured radius"], e["excursion cap nearer"], e["of them, this cap the stricter one"],
                     "%d / %d" % (e["scoring half and pilot only"], e["this cap nearer (scoring half and pilot)"]), "%d / %d / %d" % tuple(a3),
                     "%d (%d by more than a factor 2)" % (sum(x["binds"] for x in cb), sum(x["binds by more than a factor 2"] for x in cb))])
    w("Lagrange orbits on which the two capped radii differ by more than a factor 2, and which of the two is nearer to the measured rho_50 "
      "(`disagreements.csv` lists them with beta, q, e and both radii).\n")
    w(table(["cap", "orbits apart by more than 2 (of 55)", "this cap nearer", "excursion cap nearer", "this cap the stricter one", "in the scoring half and pilot: apart / this cap nearer",
             "all 55: this cap nearer / excursion cap nearer / equal", "catalogue orbits where this cap binds"], rows) + "\n")
    w("### 7.3 Both caps together\n")
    rows = []
    for k in ALLF:
        e = H[k]["both caps, constants unchanged"]
        rows.append([SHORT[k], cell(e[sc]), cell(e[pil]), "%.3f" % e["mean of six shares"],
                     "%s [%s, %s]" % (f3(e["minus PE"][k6], True), f3(e["minus PE"][i6][0], True), f3(e["minus PE"][i6][1], True)),
                     "%s [%s, %s]" % (f3(e["minus this cap alone"][k6], True), f3(e["minus this cap alone"][i6][0], True), f3(e["minus this cap alone"][i6][1], True))])
    w("min(rho_geo, c_N x N, 1.41 / E_perp) with both constants as tuned separately (so the median of x is above 0 by construction).\n")
    w(table(["normal-form cap", "scoring half", "pilot", "mean of six shares", "minus PE alone [95 %]", "minus the normal-form cap alone [95 %]"], rows) + "\n")
    w("### 7.4 As a law instead of a cap\n")
    rows = [["log10 rho_50 itself", "%.2f" % LAW["log10 rho_50"]["sd, rho_geo not binding"], "%.2f" % LAW["log10 rho_50"]["all 55"], "-", "-"],
            ["rho_geo", "%.2f" % LAW["rho_geo"]["sd of x, rho_geo not binding"], "%.2f" % LAW["rho_geo"]["all 55"], f2(LAW["rho_geo"]["rank correlation with rho_50, all 55"], True), "-"],
            ["1 / E_perp", "%.2f" % LAW["1 / E_perp"]["sd of log10(rho_50 x E_perp), rho_geo not binding"], "%.2f" % LAW["1 / E_perp"]["the same, all 55"],
             f2(LAW["1 / E_perp"]["rank correlation with rho_50, all 55"], True), f2(LAW["1 / E_perp"]["rho_geo not binding"], True)]]
    for k in list(ALLF) + ["N3_norm_start"]:
        e = LAW[k]
        rows.append([SHORT[k], "%.2f" % e["sd of log10(rho_50 / N), rho_geo not binding"], "%.2f" % e["the same, all 55"], f2(e["rank correlation with rho_50, all 55"], True),
                     f2(e["rho_geo not binding"], True)])
    w("Spread of log10(rho_50 / N) on the Lagrange orbits where rho_geo does not bind (x of rho_geo below -0.15, the definition of experiment "
      "113: %d of 55 orbits), and on all 55.\n" % LAW["orbits where rho_geo does not bind (x(rho_geo) below -0.15)"])
    w(table(["quantity", "sd of log10(rho_50 / N), rho_geo not binding", "all 55", "rank correlation with rho_50, all 55", "rho_geo not binding"], rows) + "\n")

    AL = S["each distance alone, one constant"]
    rows = []
    cols = list(CL.SET_ORDER) + ["Lagrange scoring half"]
    for k in ["rho_geo", "inv_E_perp"] + list(ALLF) + ["N3_norm_start"]:
        e = AL[k]
        nm_ = {"inv_E_perp": "c / E_perp", "rho_geo": "rho_geo (no constant)"}
        rows.append([nm_[k] if k in nm_ else "c x " + SHORT[k].replace("added later: ", ""), "%.3g" % e["c"]]
                    + ["%.3f (%s)" % (e[s_]["near_acc"], f2(e[s_]["median_x"], True)) for s_ in cols]
                    + ["%.3f" % e["mean of six shares"], "%.3f" % e["smallest share"], "%.2f" % e["sd of six medians of x"]])
    w("### 7.5 Each distance as a radius on its own, on the six sets\n")
    w("c x N with no rho_geo: one constant per distance, median x = 0 on the 24 orbits of the Lagrange tuning half, applied unchanged to the "
      "five catalogue sets. Cells: share of near pairs right (median x). This is outside the cap question and is reported because the "
      "level of the orbit-level distances turned out to transfer between families.\n")
    w(table(["radius", "c"] + cols + ["mean of six shares", "smallest share", "sd of six medians of x"], rows) + "\n")
    w("Reading. The stored forms and c / E_perp do not transfer as radii of their own (medians of x from %s to %s for the stored N3). The "
      "orbit-level forms do, to within the spread shown; with the nearest line left out, the typical-section form has six medians of x within "
      "%s of each other and a mean share of %s, against %s for rho_geo with its three fractions tuned on the opened family and %s for the "
      "excursion cap. N3x was defined after scores had been seen, so this is a hypothesis for the next development set, not a result.\n"
      % (f2(min(AL["N3"][s_]["median_x"] for s_ in cols), True), f2(max(AL["N3"][s_]["median_x"] for s_ in cols), True),
         f2(max(AL["N3x_typ"][s_]["median_x"] for s_ in cols) - min(AL["N3x_typ"][s_]["median_x"] for s_ in cols)),
         f3(AL["N3x_typ"]["mean of six shares"]), f3(S["rho_geo"]["six sets"]["mean of six shares"]), f3(S["PE"]["six sets"]["mean of six shares"])))

    # ------------------------------------------------------------------ 8
    w("## 8. Recommendation, and what it rests on\n")
    w("By the criteria written before the scores (`criteria_before_scores.txt`):\n")
    conv_w = sum(A_n[s_].get("N3_worst differs by more than 10 % between 16 and 64 sections (orbits)", 0) for s_ in SETS)
    conv_t = sum(A_n[s_].get("N3_typ differs by more than 10 % between 16 and 64 sections (orbits)", 0) for s_ in SETS)
    assert conv_w <= n64 // 10 and conv_t <= n64 // 10
    w("1. *Property of the orbit.* N3, N2, min(N2, N3) and the cloud form fail: they are computed at the record's starting state in the default "
      "chart (sections 3a, 3c). N3_worst and N3_typ pass for the numbering of the bodies, the units, the tolerance and records of several "
      "circuits. For the starting phase they stay within 10 %% on %d and %d of the %d orbits checked with 64 sections; the exceptions are orbits "
      "of the opened family, where sections near close approaches cannot be computed. R2b was not checked with 64 sections.\n"
      "2. *Worst or typical section.* Between 16 and 64 sections N3_worst changes by more than 10 %% on %d of %d orbits checked and N3_typ on %d. "
      "The stated bar was 9 of 10 orbits within 10 %%: both meet it, so N3_worst, the principled one, is the form these criteria select. On the "
      "opened family and R2b its largest value is taken over the sections that could be computed, which is partly a numerical accident "
      "(section 3a).\n"
      "3. *Coordinator's rule.* N3_worst is set aside (section 6), and so is N3_typ.\n"
      "4. *Scores.* Not reached: no form passes criteria 1 and 3 together.\n"
      % (n64 - gw, n64 - gt, n64, conv_w, n64, conv_t))
    w("So: **no form of the normal-form cap is recommended as the primary.** Plainly:\n")
    w("- The normal-form cap is **not better defined** than the excursion cap. The quantity the coordinator's check used (stored h3_max) "
      "changes with the starting phase of the record and with the numbering of the bodies; E_perp changed by 2.5 %% over five starting phases "
      "on the one pilot orbit tried in experiment 115 and uses no numbering.\n"
      "- Made into a property of the orbit it is **not better as a cap**: it lowers the share of near pairs right on pilot2 by %s (N3_worst) or "
      "%s (N3_typ), against the bar of 0.02; with the nearest resonance line left out, a change made after these scores, it is still set "
      "aside (section 6).\n"
      "- The stored form with **c_N = %.2f** is not set aside by the catalogue rule and scores between rho_geo and the excursion cap on the "
      "Lagrange scoring half (%s against %s and %s; mean of six shares %s against %s and %s). If decision 3 of LOGBOOK entry 16 is carried out "
      "as written, this is the constant to use, and the protocol should then (i) call N3 a quantity of the record, (ii) fix the starting state "
      "and the numbering of the bodies of every family in words, and (iii) say that the constant was tuned where the chart makes N3 %.1f times "
      "smaller than the neighbour chart does.\n"
      "- On hier114 the comparison of PE with the stored PN will depend on how that family's generator numbers the bodies and where its records "
      "start. This study cannot say how much: nothing of that family was read. A check that costs one normal form per orbit: compute h3_max "
      "there with the bodies renumbered; if N3 moves by more than 10 %%, the stored PN is not a usable candidate on that family.\n"
      % (f3(-nh("N3_worst", "pilot2")["change of the share of near pairs right"]), f3(-nh("N3_typ", "pilot2")["change of the share of near pairs right"]), c["N3"],
         f3(F["N3"]["tuned"][sc]["near_acc"]), f3(S["rho_geo"][sc]["near_acc"]), f3(S["PE"][sc]["near_acc"]), f3(F["N3"]["six sets"]["mean of six shares"]),
         f3(S["rho_geo"]["six sets"]["mean of six shares"]), f3(S["PE"]["six sets"]["mean of six shares"]), 1 / 10 ** A_all["lagrange"][k_st][1]))
    w("**What may be worth keeping, outside the cap question (a hypothesis from development data, not a result).** In the chart of the "
      "neighbour draw the distance N3 has nearly the same level on all six sets: the medians of log10(rho_50 / N3_typ) span %s to %s with no "
      "tuned number, and %s to %s with the nearest line left out (section 6). As a radius of its own, %.2f x N3x_typ gets a mean share of near "
      "pairs right of %s over the six sets and %s on its worst set, against %s and %s for rho_geo (section 7.5). N3_typ has a rank correlation "
      "of %s with the measured radius on the Lagrange set and of %s to %s on the catalogue sets. These are candidates for a reported comparator "
      "of rho_geo, or for a second look at how the two should be combined; they are not a cap on it.\n"
      % (f2(u3["range of the set medians"][0], True), f2(u3["range of the set medians"][1], True),
         f2(U["N3x_typ"]["range of the set medians"][0], True), f2(U["N3x_typ"]["range of the set medians"][1], True), AL["N3x_typ"]["c"],
         f3(AL["N3x_typ"]["mean of six shares"]), f3(AL["N3x_typ"]["smallest share"]), f3(AL["rho_geo"]["mean of six shares"]), f3(AL["rho_geo"]["smallest share"]),
         f2(lagE["N3_typ"]["rank correlation with rho_50"], True),
         f2(min(dc[s_]["rank correlation of rho_50 with N3_typ (radius inside the ladder)"] for s_ in CL.SET_ORDER), True),
         f2(max(dc[s_]["rank correlation of rho_50 with N3_typ (radius inside the ladder)"] for s_ in CL.SET_ORDER), True)))
    w("### Limits and weakest points\n")
    w("- **The chart of the neighbour draw is one covariant choice, not the only one.** It removes the dependence on numbering and units and ties "
      "the section to the norm in which rho is defined, but another covariant chart would give other coefficients (section 2). The orbit-level "
      "numbers are properties of the orbit *given that chart*.\n"
      "- **Sections near close approaches cannot be computed in double precision** (opened family, R2b). N3_typ uses the sections that can; "
      "%d orbits rest on 4 to 7 sections. The largest value over the orbit is not known for those sets.\n"
      "- **One family.** Every constant comes from 24 Lagrange orbits and every Lagrange score from 24 more and 7 pilot orbits of the same smooth "
      "three-parameter family; the intervals treat orbits as independent.\n"
      "- **The stored form's scores are real but its meaning is not.** Its constant absorbs a coordinate factor that differs between families.\n"
      "- **Eight forms were scored on 24 orbits** (six listed before the scores, two added after). Differences of 0.02 to 0.06 in the share of near pairs right between forms are inside the "
      "resampling intervals.\n"
      "- **The cloud form** uses the largest single term, not the sum of the terms; no other cloud form was tried.\n"
      "- **N3x was defined after the scores of the other forms were seen.** It is reported to show that the verdict on the orbit-level cap does "
      "not hang on the double counting of one line; it is not a registered form.\n"
      "- **The quadratic step is inside h3_max.** The cubic coefficients are taken after the quadratic terms have been removed, so the divisors of "
      "the lines of order 1 and 3 enter h3_max too; leaving out the nearest cubic line does not remove them.\n"
      "- Not recomputed here: rho_geo, E_perp, kappa_exact and the measured radii (taken from experiments 104, 113 and 115).\n"
      % T["orbits reported apart (4 to 7 reliable sections)"])

    # ------------------------------------------------------------------ 9
    cpu1 = sum(x["cpu_s"] for x in runs["calls"])
    w("## 9. Files\n")
    w(table(["file (`results/117_validity_cap/`)", "content"], [
        ["`cap_study.md`", "this report"],
        ["`sections/<set>__<id>.npz`", "per orbit: 16 sections, both charts: h2_max, h3_max, per-vector tables, twist, angles; complex coefficient tensors at the record's start; tolerance 1e-15 at the start"],
        ["`sections64/`", "64 sections for 79 orbits (number of sections, position of the grid)"],
        ["`sections_run.json`", "run log of step 1 (%.0f CPU seconds for the 16 sections of the 362 orbits, summed over the section files)" % T["CPU seconds of step 1"]],
        ["`checks_raw.json`", "six orbits from five phases, two tolerances, mode normalisations; numbering and units on 107 orbits; record against one circuit on 79 orbits"],
        ["`orbit_table.csv`, `table_checks.json`", "one row per orbit with every form; equality checks against stored values"],
        ["`definition.json`", "the tables of section 3"],
        ["`scores.json`, `disagreements.csv`", "sections 5 to 7"]]) + "\n")
    w("Code: `experiments/117_validity_cap/` (README there). Deliverable: `validity_cap.py` with `test_validity_cap.py`.\n")
    (CL.OUT / "cap_study.md").write_text("\n".join(L))
    print("written", CL.OUT / "cap_study.md", len("\n".join(L).splitlines()), "lines")


if __name__ == "__main__":
    main()
