"""Round 4: the fixed sentences of the test, as templates, and the filling of their slots.

STATUS: written in the DEVELOPMENT PHASE of round 4 (27 December 2026) by an AI research agent
(task label `analysis`); run on made-up tables and development orbits only. Read, in whole or
in part, by three adversarial reviews, by the check of their repair and by the comparison of
the lock with the pipeline (27 December 2026; LOGBOOK.md entries 32 and 33); not reviewed by a
mathematician or a statistician.

The templates in LOCK are copied letter for letter from PREPILOT_LOCK_ROUND4.md (sections 4.3,
5, 6, 7, 10, 11; first compared with the lock as built after LOGBOOK.md entry 27, see
README_analysis.md section 6, and since the repair with the registered lock, SHA-256 beginning
dfea75e3eefc, LOGBOOK.md entry 29), with the slots written as the lock writes them; `fill`
replaces a slot by its value and nothing else. test_r4_analysis.py checks that every template
in LOCK stands in the lock file as written here. The texts in OWN are not fixed letter for
letter by the lock (the lock names the clause and not its words); they are listed in
README_analysis.md so that the protocol can fix them. This module opens no file.

Brought by the task `rehearsal` to the lock as repaired after the check of the lock of 16:55 GMT
(27 December 2026; README.md section 7): the fragment of a set whose T3 words are withdrawn is
now a text of the lock (PL-62; it was a text of this module before); the words on the half
width are left out of the fragment for want of radii with fewer than 2 radii (PL-64); a median
that the bounds limit on neither side is printed with the words of reading (vi) (PL-61).

Repaired by the task `pipeline-repair` after three adversarial reviews (27 December 2026;
README.md section 7), against the registered lock (SHA-256 beginning dfea75e3eefc, LOGBOOK.md
entry 29): the slot {d3} of a T3 that is not decided is the difference of evaluation 1, as the
lock says; a bar statistic is printed with as many digits as show on which side of its bar it
lies (`num_side`); {h} of the cut sentence has one decimal; the text "Every set: ..." of lock
section 4.3 is a sentence that is printed; texts were added to OWN for a family left out of
the horizon part, for the H2 reading under cut 3 and for a figure that the rule of simulation
S5 withholds; the slot {criterion} is checked against the forms of the lock; in a rehearsal
every sentence carries a mark in square brackets before it.

Version 1.3 (task `sentence-fix`, 27 December 2026; LOGBOOK.md entry 33, decision 2; finding D1
of notes/21_round4_lock_vs_pipeline.md). One change: the T2 fragment of an order bar that is
"not decided" now carries the clause of simulation S1 and the standard deviation of S1, as the
fragments "met" and "did not meet" did before. Why: lock section 11, row S1, asks it of every
T2 sentence of the first form of the bar ("The T2 sentence carries 'within 0.03 of the bar;
...'", read on evaluation 1; "Every T2 sentence of the first form carries the standard
deviation of the difference in simulation S1 at the size of the set"), and up to version 1.2
both texts were parts of the order text, which the fragment "not decided" does not use. The
condition (the window of evaluation 1, key "within_0.03_of_the_bar" of r4_stats), the two
clause texts of the lock, the text of the standard deviation and the number formats are those
of the other two fragments; they are now formed in one place (`s1_texts`). No template of LOCK
or OWN changed, and the fragments "met", "did not meet" and "could not be tested" read as
before, letter for letter. CHOICE (the lock does not say where the two texts stand in the
fragment "not decided"): they follow the values of the slot {values}, inside its brackets,
joined with "; ", as they follow the order text inside the brackets of the other two fragments.
When this version was written no second agent had read its change.
"""
from __future__ import annotations

import math

VERSION = "r4_sentences 1.3 (27 December 2026)"

# ---------------------------------------------------------------------------------------------
# status clauses (lock section 4.3) and names
# ---------------------------------------------------------------------------------------------
STATUS_CLAUSE = {
    "N1": "co-orbital horseshoe orbits of one heavy and two light bodies in the 1:1 resonance, a family that is not a branch or a slice of a construction measured before, as far as the campaign could establish without a literature review; like the Lagrange family it has two light bodies sharing one orbit around a heavy body; the family met the criteria of a gate on pilot outcomes that concern the label and the numerics",
    "N2": "co-orbital orbits of the quasi-satellite type of one heavy and two light bodies in the 1:1 resonance; members in which the two light bodies stay nearer to each other than the heavy body is to their centre of mass were left out of the deciding orbits by a geometric rule fixed in advance, because the design counted that end of the family with the construction of set H at other masses; in a part of the members left out the two light bodies swing about each other and do not revolve",
    "N3": "resonant orbits of one heavy and two light bodies; an extrapolation within the construction of set U: for two of its three resonances the recipe is, as far as the campaign knows without a literature review, the recipe of set U at much smaller masses and smaller period ratios; set U took no part in fixing form R; the sign rule of form V was found on set U; the outcomes of set U were known when this test was designed",
    "K": "elliptic Lagrange solutions, a seen family on which the cap constant was tuned; a control of the pipeline, not a statement about transfer",
    "U4": "fresh orbits of the prograde hierarchical family, development data since round 3 and the family on which the sign rule of form V was found; an in-family reading of the change of form, not a statement about transfer",
}
EVERY_SET = "one body holds at least 0.9 of the mass; one solver, one pipeline, one kind of agent; regions chosen with linear stability data in view. A result reaches systems of one heavy and two light bodies and no further."
# Lock section 4.3 is headed "Status clauses (fixed text in every sentence of the set)" and lists
# the text above under "Every set:". The set sentence of lock section 6 has one slot, {status
# clause}, and the text holds two sentences, so it is not put into that slot. CHOICE (the lock
# does not say where the text stands): it is printed as a sentence of its own, with the words
# "Every set: " of the lock before it, after the set sentence, the C sentence or the K sentence
# of every set, and once in the conclusion. The protocol fixes the place.
EVERY_SET_SENTENCE = "Every set: " + EVERY_SET
# CHOICE: the slot {family} of the sentence "Set {S} is uninformative ..." is not fixed by the
# lock. It is the entry "Family" of the table of lock section 4.2.
FAMILY = {
    "N1": "co-orbital horseshoe orbits of one heavy and two light bodies",
    "N2": "co-orbital orbits of the quasi-satellite type of one heavy and two light bodies",
    "N3": "planetary-type prograde resonant orbits 2:1, 3:1, 3:2 of one heavy and two light bodies",
    "K": "elliptic Lagrange solutions",
    "U4": "prograde hierarchical orbits (the family of set U of round 3)",
}
BOTH = "both sets of co-orbital orbits (1:1 resonance) of one heavy and two light bodies that played no part in building the rule (N1, horseshoe; N2, quasi-satellite type)"
PATTERN_NAMES = {"A": "order on both", "B": "size on both, order missed", "C": "size on both, order not settled",
                 "D": "no transfer", "E": "mixed", "F": "one set", "G": "nothing decided"}

# ---------------------------------------------------------------------------------------------
# templates copied from the lock (a test compares each with the lock file)
# ---------------------------------------------------------------------------------------------
LOCK = {
    # set sentence (section 6)
    "set": "Set {S} ({status clause}): on {n} in-scope orbits measured after the freeze, over 2,000 periods. Form R, the round-3 form on the text-fixed cloud, {fragments}. Form V, the form changed in hindsight on the outcomes of round 3, {fragments}.",
    "set_N3_end": "This set is an extrapolation within the construction of set U; it enters no statement about families that played no part in building the rule.",
    "size_met": "had the registered size (median x {m}; bar: abs at most 0.25)",
    "size_not_met": "did not have the registered size: median x {m}; at the median the predicted radius was too {strict / generous} by a factor {f} (bar: at most 1.78)",
    "size_not_decided": "has no decided size bar ({values}); no level is given",
    "size_between": "between {m_low} and {m_high}",
    "size_five_percent": "counts as not having the registered size: the form gave no radius for {k} of {n} deciding orbits",
    "order_met": "and met the order bar ({order text})",
    "order_missed": "and did not meet the order bar ({order text})",
    "order_narrow": "; the radii span {s} decades, fewer than 0.5, and no order bar is registered for such a set: order could not be tested, which is not a miss of the order bar",
    "order_few": "; {k} of the measured radii lie inside the ladder, with a half width of {w} decades: order could not be tested, which is not a miss of the order bar",
    "order_few_half_width": ", with a half width of {w} decades",
    "order_not_decided": "; the order bar was not decided within the recomputation tolerance ({values}), and the level stops here",
    "order_text": "difference to the best single radius in the share of near pairs right {d2}; bar: at least +0.03",
    "labels_ahead": "; it was right on more near pairs than a fit of the measured radii of the set on its parameters, made without the scored orbit (difference {d3}; bar: at least +{band}): it met its three registered bars",
    "labels_otherwise": "; against a fit of the measured radii of the set on its parameters, made without the scored orbit, it was {level / behind / not decided within the recomputation tolerance} (difference {d3}). It is not shown that this form adds to what the parameters of this family tell. The form had none of those measured radii; the fit had all but one",
    "labels_no_fit": "; a fit of the measured radii of the set on its parameters could not be made ({k} radii inside the ladder)",
    "labels_withdrawn": "; against a fit of the measured radii of the set on its parameters, made without the scored orbit, the difference in the share of near pairs right was {d3}; the words 'ahead', 'level' and 'behind' are not read on this set, because no registered band met the rule of simulation S3. It is not shown that this form adds to what the parameters of this family tell. The form had none of those measured radii; the fit had all but one",
    "uninformative": "Set {S} is uninformative{ for form X} ({why}); no statement about {family} is made.",
    "uninformative_form": "gave no reading: with the radii outside the ladder entered as bounds its median x lay between {m_low} and {m_high}, which does not decide the size bar; the set is uninformative for this form",
    "why_1": "fewer than {40 / 30 / 20} deciding orbits were scored: {k}",
    "why_2": "more than 10 % of the deciding orbits were technical failures: {k} of {n}",
    "why_3": "its size bar was split between the low and the high median",
    "values_T1": "median x {m} in evaluation 1; the five evaluations read {o1}, {o2}, {o3}, {o4}, {o5}",
    "values_other": "{v} in evaluation 1; {lo} to {hi} over the five evaluations",
    "S1_window": "within 0.03 of the bar; in simulation S1, sets of this size drawn from stand-in families whose own difference lay between 0.00 and +0.06 met the bar in {p_lo} to {p_hi} of the samples",
    "S1_window_none": "within 0.03 of the bar; no stand-in family of simulation S1 had a difference this close to the bar",
    "S5_words": "registered before the test; it says nothing about the cause of the miss observed",
    "cap_clause": "On more than half of the deciding orbits the predicted radius was the cap, whose constant 1.41 was tuned on 24 elliptic Lagrange orbits; the size bar on this set therefore tests that constant on this family.",
    "K_not_as_expected": "the control set of the same run did not reproduce, for this form, the size found on development data, so that a fault of the round-4 pipeline cannot be excluded",
    "K_no_reading": "the control set of the same run gave no decided reading for this form",
    "scope_words": "the rule makes no statement about them",
    # W, C, K (section 6)
    "W": "Set {S}, linearly unstable orbits: of {n} (orbit, rung) pairs of {k} linearly unstable orbits measured over 2,000 periods, {j} had at least half of the neighbours regular (share {p}; bar: at most 0.10): bar W {met / not met}. Their multipliers ran from {a} to {b}; weakly linearly unstable orbits can have regular neighbours over 2,000 periods.",
    "W_not_testable": "bar W not testable: {k} linearly unstable orbits measured, fewer than 8.",
    "W_N2": "Set N2, linearly unstable orbits: bar W not testable: every linearly unstable orbit met in the list is a hierarchical member, and hierarchical members enter no verdict. Of {n} (orbit, rung) pairs of the {k} linearly unstable hierarchical orbits measured over 2,000 periods, {j} had at least half of the neighbours regular; this count enters no verdict.",
    "C": "Control U4 ({status clause}): on {n} fresh in-scope orbits, over 2,000 periods, the share of near pairs on which form V was right, minus that of form R, was {d} (bar: at least +0.03): bar C {met / not met / not decided within the recomputation tolerance}.",
    "K": "Control K ({status clause}): on {n} in-scope orbits, over 2,000 periods, the median x was {m_R} for form R and {m_V} for form V (bar: abs at most 0.20): control {as expected / not as expected / not decided within the recomputation tolerance} for form R, {as expected / not as expected / not decided within the recomputation tolerance} for form V.",
    # patterns (section 6)
    "A": "On {both}, form {X} had the registered size and met the registered order bar, on fresh in-scope orbits measured after the freeze over 2,000 periods. Against a fit of each family's own measured radii on its parameters it was {word per set}. Regions and ladders were set with linear stability data and blind pilot orbits in view.",
    "A_words": "{t} on set N1 and {t} on set N2",
    "B": "On {both} the predicted radius of form {X} had the registered size at the median. On {sets} the order bar was tested and not met",
    "C_pattern": "On {both} the predicted radius of form {X} had the registered size at the median. The order bar was met on ",
    "C_end": "This is not a miss of the order bar.",
    "D": "On neither of {both} did the predicted radius of form {X} have the registered size. Form {X} did not transfer as a radius to these families.",
    "E": "For form {X} the outcomes differ between the two families and no summary is given: {word per set}.",
    "E_words": "set N1: {w}; set N2: {w}",
    "F": "Only one set of a family that played no part gave a level for form {X}: {S}, where it {word}. Set {other} ",
    "F_end": "; nothing is said about its family. A statement about one family is not a statement about families in general.",
    "F_word": "was given the word '{w}'",
    "G": "For form {X} nothing is decided about families that played no part: {list with reasons}.",
    "G_list": "set N1 {reason}; set N2 {reason}",
    "reason_gate": "was not run because the criteria of the horseshoe gate were not met ({criterion})",
    "reason_uninformative": "was uninformative ({why})",
    "reason_size": "had no decided size bar",
    "pattern_slot": "pattern {letter}, {name}",
    # combinations (section 6)
    "both": "Both registered forms reached the registered mark for transfer on {sets}. By the rule fixed before the test the campaign names form V as its rule: it also repairs the development misfit on set U and has a stated reason. Form R is the only one of the two that was fixed before set U was measured.",
    "V only": "Form V reached the registered mark for transfer on {sets}; form R did not ({pattern of R}). By the rule fixed before the test the campaign names form V as its rule. Form V was chosen in hindsight on the outcomes of round 3; this is its first prospective result.",
    "R only": "Form R reached the registered mark for transfer on {sets}; form V did not ({pattern of V}). By the rule fixed before the test the campaign names form R as its rule. The two changes of form chosen in hindsight did not reach the mark on these families.",
    "neither": "Neither registered form reached the registered mark for transfer ({pattern of R}; {pattern of V}). The campaign names no rule.",
    "two_forms": "Two forms were read against the same bars on the same orbits; this raises the chance that at least one of them reaches a word by sampling alone, at most to twice the chance of one form, and not at all where the two forms give the same radius; no correction was made.",
    "one_family": "on {S}, on one family only",
    # horizon (section 7)
    "H_none": "Horizon: no family met the registered conditions ({reasons}); no horizon statistic is given.",
    "H_reason": "set {S}: condition {letters}",
    "H_always": "Nothing was measured beyond 32,000 periods. No measurement of this campaign bears on all time.",
    "H2_shrinking": "Horizon, trend: the net number of regular neighbours lost between 8,000 and 32,000 periods was [N2], against [N1] between 2,000 and 8,000 (ratio [q], 95 % interval [lo, hi]) (each step is a fourfold increase of the horizon; a loss that is constant per period would give a ratio of 4): the losses shrank over the horizons measured. They did not stop.",
    "H2_shrinking_none_lost": "None was lost in the last step.",
    "H2_not_shrinking": "Horizon, trend: the net number of regular neighbours lost between 8,000 and 32,000 periods was [N2], against [N1] between 2,000 and 8,000 (ratio [q], 95 % interval [lo, hi]) (each step is a fourfold increase of the horizon; a loss that is constant per period would give a ratio of 4): the losses did not shrink over the horizons measured. The measurements give no ground for a statement about horizons longer than 32,000 periods.",
    "H2_not_decided": "Horizon, trend: the net number of regular neighbours lost between 8,000 and 32,000 periods was [N2], against [N1] between 2,000 and 8,000 (ratio [q], 95 % interval [lo, hi]) (each step is a fourfold increase of the horizon; a loss that is constant per period would give a ratio of 4): the interval holds 1, and whether the losses shrink was not decided.",
    "H2_not_read": "Horizon, trend: the net number of regular neighbours lost between 2,000 and 8,000 periods was [N1], fewer than the 30 that the registered reading needs; no trend was read.",
    "H3": "Horizon, inner region: of [n] neighbours at no more than half of the measured radius that were regular at 2,000 periods, [k] were not regular at 32,000 periods.",
    "H1_per_set": "{S} {M_S} dex ({n_S} orbits)",
    "H1_per_band": "20 to 40 turns {M} dex ({n} orbits), more than 40 turns {M} dex ({n} orbits)",
    "H1_no_orbit": "no scored orbit",
    # cuts (section 10)
    "cut": "{Part} was not run: cut {i} of the registered order of cuts was applied {before the freeze / after the main runs}, at a projected cost of {h} CPU hours against the ceiling of 240.",
}

# ---------------------------------------------------------------------------------------------
# texts that the lock names without fixing their words (to be fixed by the protocol)
# ---------------------------------------------------------------------------------------------
OWN = {
    "scope": "Of the {w} linearly stable candidates examined, {k} were out of scope; the rule makes no statement about them.",
    "censored": "Of the {n} deciding radii, {c} lay outside the ladder ({b} below, {a} above).",
    "flags": "Flags, which leave the orbit in every statistic: tail {tail}; re-crossing {recrossing}; large displacement {ld_R} (form R) and {ld_V} (form V); ill-conditioned {ill_R} (form R) and {ill_V} (form V); second code beyond T_text {beyond}; seed-2 cloud without a value {cloud2}.",
    "large_displacement": "Qualification, registered in advance: for {k} of the {n} orbits the predicted radius of form {X} lies where the median level shift of a draw exceeds 0.05, so that the neighbours are not small displacements of the orbit; there the measurement describes the cloud as sampled. On the other {m} orbits the median x of form {X} is {x_small}; on the {k} it is {x_large}.",
    "not_closed_N1": "Of the built candidates that the walk covered, {k} were not closed after the frozen preparation and were not measured: {c1} with c below 0.30, {c2} from 0.30 to 0.45 and {c3} above 0.45; {p1} with a period below 250 time units, {p2} from 250 to 450 and {p3} above 450.",
    "hierarchical_N2": "The {k} in-scope hierarchical members measured enter no verdict: the median x of form R on them was {m_R} and that of form V {m_V} ({i} radii inside the ladder).",
    "text_not_fixed": "the text did not fix the prediction within the registered tolerance",
    "t2_sd": "standard deviation of the difference in simulation S1 at this size {sd}",
    "same_radius": "On set {S} the two forms gave the same radius on every deciding orbit, so that their two words on this set are one reading.",
    "abstentions": "Form {X} gave no radius for {k} of the {n} deciding scored orbits in evaluation 1; such an orbit has no x and counts as wrong on each of its near pairs.",
    "W_prefix": "Set {S}, linearly unstable orbits: ",
    "W_bins": "By largest multiplier modulus (orbits; pairs; pairs at 1/2 or more), deciding nothing: below 1.01: {b0}; 1.01 to 1.1: {b1}; 1.1 to 2: {b2}; above 2: {b3}. Development figures of simulation S9 (rounds 1 to 3): below 1.01: 16 orbits, 125 pairs, 10; 1.01 to 1.1: 144, 1,327, 58; 1.1 or more: 286, 2,981, 0.",
    "W_left_out": "{k} linearly unstable orbits had a planned neighbour without a result and were left out.",
    "not_run_gate": "Set N1 was not run because the criteria of the horseshoe gate were not met ({criterion}).",
    # lock section 7: "A family is left out of H1 to H4, and named, when one of four conditions holds". The lock fixes a
    # sentence only for the case that no family enters; this one names a family that is left out while the other
    # enters. {reasons} is built from the lock's fragment "set {S}: condition {letters}".
    "H_left_out": "Horizon: left out of H1 to H4 by the registered conditions: {reasons}.",
    # lock section 10, "When": "With cut 3 the H2 sentence says in advance that 'not decided' is the likely word." The
    # lock fixes no words; this sentence follows the H2 sentence when cut 3 was applied.
    "H2_cut_3": "Stated in advance: with cut 3 of the registered order of cuts, which was applied, 'not decided' was the likely word of this reading.",
    # lock section 11, row S5: the sentence carries the figure only if the chance of a miss by sampling exceeds 0.10
    # (K) or bar C is met in fewer than 0.80 of the draws; otherwise it carries none.
    "S5_no_figure": "By the rule of simulation S5 this sentence carries no figure ({what} {v}; the figure is carried {when}).",
}
S5_WHAT = {"K": ("the chance in simulation S5 that the control check is missed by sampling alone was", "when that chance is above 0.10"),
           "C": ("the share of the draws of simulation S5 in which bar C was met at its development difference was", "when that share is below 0.80")}
# CHOICE: the slot {Part} of the cut sentence (lock section 10) is not fixed by the lock.
CUT_PARTS = {
    1: "The horizon list of N1",
    2: "Control U4",
    3: "The part of the horizon lists of N2 and of N3 after the earliest 16 orbits of each",
    4: "The part of the quota of N1 from 48 to 64 deciding orbits",
    5: "The part of the quota of N3 from 48 to 64 deciding orbits",
}
FORM_HEAD = {"R": "Form R, the round-3 form on the text-fixed cloud, ",
             "V": "Form V, the form changed in hindsight on the outcomes of round 3, "}


# ---------------------------------------------------------------------------------------------
# number formats (INTERFACE.md 9.2: those of round 3)
# ---------------------------------------------------------------------------------------------
def num(v, nd=3, sign=False):
    """Three decimals; a sign on medians of x, differences and changes; infinities in words;
    "no value" for a missing number."""
    if v is None or (isinstance(v, float) and math.isnan(v)):
        return "no value"
    if isinstance(v, float) and math.isinf(v):
        return "plus infinity" if v > 0 else "minus infinity"
    return f"{v:+.{nd}f}" if sign else f"{v:.{nd}f}"


#: the bars against which a printed figure must show its side (compared with r4_stats by a test)
BAR = {"T1": 0.25, "T2": 0.03, "C": 0.03, "K": 0.20, "W": 0.10, "H1": -0.05, "spread": 0.5}


def num_side(v, bars, nd=3, sign=False, max_nd=17):
    """A bar statistic as text: `nd` decimals, and as many more as are needed so that the printed
    figure lies on the same side of every bar in `bars` as the statistic does in double
    precision (below, on, or above). The lock decides every bar in double precision (section 5);
    a figure rounded to three decimals can equal the bar while the word lies on the other side
    ("was +0.030 (bar: at least +0.03): not met"). In every other case the text is that of
    `num`."""
    if v is None or (isinstance(v, float) and (math.isnan(v) or math.isinf(v))):
        return num(v, nd, sign)

    def side(x, b):
        return (x > b) - (x < b)
    txt = num(v, nd, sign)
    for d in range(nd, max_nd + 1):
        txt = f"{v:+.{d}f}" if sign else f"{v:.{d}f}"
        if all(side(float(txt), float(b)) == side(float(v), float(b)) for b in bars):
            break
    return txt


def multiplier(v):
    """A largest multiplier modulus: four decimals below 1.1, three significant digits from 1.1."""
    if v is None:
        return "no value"
    return f"{v:.4f}" if v < 1.1 else f"{v:.3g}"


def fill(template, slots):
    """Replace every slot token (written with its braces or brackets, as in the lock) by its
    value. A token that does not stand in the template is an error, so that a renamed slot is
    found by the tests. A token that stands several times takes a list of values, in order."""
    out = template
    for token, value in slots.items():
        if token not in out:
            raise KeyError(f"the template has no slot {token}: {template[:60]}...")
        if isinstance(value, (list, tuple)):
            for v in value:
                out = out.replace(token, str(v), 1)
        else:
            out = out.replace(token, str(value))
    return out


# ---------------------------------------------------------------------------------------------
# fragments of a form in a set sentence
# ---------------------------------------------------------------------------------------------
def slot_m(T1):
    """Lock section 6 (ST-5; PL-30): "{m} is the median of x of evaluation 1 when no deciding
    radius is censored, and otherwise 'between {m_low} and {m_high}', the low and the high median
    of 4.2."""
    e = T1["evaluations"][0]
    bars = (-BAR["T1"], BAR["T1"])
    if T1["censored_deciding_radii"] == 0:
        return num_side(e["m_low"], bars, sign=True)
    return fill(LOCK["size_between"], {"{m_low}": num_side(e["m_low"], bars, sign=True), "{m_high}": num_side(e["m_high"], bars, sign=True)})


def values_T1(T1):
    return fill(LOCK["values_T1"], {"{m}": slot_m(T1), **{f"{{o{i + 1}}}": e["outcome"] for i, e in enumerate(T1["evaluations"])}})


def values_other(block, bars=()):
    return fill(LOCK["values_other"], {"{v}": num_side(block["evaluations"][0]["difference"], bars, sign=True),
                                       "{lo}": num_side(block["lowest"], bars, sign=True), "{hi}": num_side(block["highest"], bars, sign=True)})


def size_fragment(T1):
    """The fragment "Size" of lock section 6."""
    e = T1["evaluations"][0]
    w = T1["word"]
    if w == "uninformative":
        bars = (-BAR["T1"], BAR["T1"])
        return fill(LOCK["uninformative_form"], {"{m_low}": num_side(e["m_low"], bars, sign=True), "{m_high}": num_side(e["m_high"], bars, sign=True)})
    if w == "met":
        return fill(LOCK["size_met"], {"{m}": slot_m(T1)})
    if w == "not met":
        if e["five_percent_rule"]:
            return fill(LOCK["size_five_percent"], {"{k}": e["without_a_finite_radius"], "{n}": e["five_percent_denominator"]})
        f = num(T1["factor"], nd=2)
        if T1["factor_is_a_lower_limit"]:
            f = "at least " + f
        return fill(LOCK["size_not_met"], {"{m}": slot_m(T1), "{strict / generous}": T1["side"], "{f}": f})
    if w == "not decided":
        return fill(LOCK["size_not_decided"], {"{values}": values_T1(T1)})
    raise ValueError(w)


def s1_texts(T2, s1=None):
    """The texts of simulation S1 that a T2 sentence of the first form carries (lock section 11,
    row S1), each with "; " before it, or "" when the config holds no figure of S1: the clause
    "within 0.03 of the bar; ..." when the window of evaluation 1 holds ("read on evaluation 1;
    ends included, on whole numbers"; r4_stats.t2_clause_window), in its second text when S1
    holds no stand-in family in the window (p_lo null); then the standard deviation of the
    difference in S1 at the size of the set ("Every T2 sentence of the first form carries" it)."""
    txt = ""
    if s1:
        if T2["within_0.03_of_the_bar"]:
            if s1.get("p_lo") is None:
                txt += "; " + LOCK["S1_window_none"]
            else:
                txt += "; " + fill(LOCK["S1_window"], {"{p_lo}": num(s1["p_lo"], nd=2), "{p_hi}": num(s1["p_hi"], nd=2)})
        if s1.get("sd") is not None:
            txt += "; " + fill(OWN["t2_sd"], {"{sd}": num(s1["sd"])})
    return txt


def order_text(T2, s1=None):
    """{order text} of the first form (lock section 6), with the clause of simulation S1 (lock
    section 11, row S1) when the config holds its figures. CHOICE: the clause and the standard
    deviation are joined to the order text with "; "."""
    return fill(LOCK["order_text"], {"{d2}": num_side(T2["evaluations"][0]["difference"], (BAR["T2"],), sign=True)}) + s1_texts(T2, s1)


def order_fragment(T2, s1=None):
    """The fragment "Order" of lock section 6."""
    w = T2["word"]
    if w == "met":
        return " " + fill(LOCK["order_met"], {"{order text}": order_text(T2, s1)})
    if w == "not met":
        return " " + fill(LOCK["order_missed"], {"{order text}": order_text(T2, s1)})
    if w == "not decided":
        # lock section 11, row S1 (LOGBOOK.md entry 33, decision 2): a T2 that is not decided is a T2 sentence of
        # the first form too. CHOICE: the texts of S1 follow the values inside the brackets, joined with "; ".
        return fill(LOCK["order_not_decided"], {"{values}": values_other(T2, (BAR["T2"],)) + s1_texts(T2, s1)})
    if w == "could not be tested":
        if T2["reason"] == "narrow":
            return fill(LOCK["order_narrow"], {"{s}": num_side(T2["spread"], (BAR["spread"],), nd=2)})
        i = T2["evaluation_of_the_reason"] or 0
        hw = T2["evaluations"][i]["half_width_log10_rho50_over_x"] if T2["evaluations"] else None
        if T2["n_inside"] < 2:
            # lock section 6 (PL-64): "With {k} below 2 the words ', with a half width of {w}
            # decades' are left out."
            assert LOCK["order_few_half_width"] in LOCK["order_few"]
            return fill(LOCK["order_few"].replace(LOCK["order_few_half_width"], ""), {"{k}": T2["n_inside"]})
        if hw is None or (isinstance(hw, float) and math.isnan(hw)):
            hw = 0.0                                   # no radius enters x: no spread
        return fill(LOCK["order_few"], {"{k}": T2["n_inside"], "{w}": num(hw, nd=2)})
    raise ValueError(w)


def labels_fragment(T3, opponent):
    """The fragment "Labels" of lock section 6."""
    w = T3["word"]
    if w == "could not be tested":
        return fill(LOCK["labels_no_fit"], {"{k}": opponent["radii_inside_the_ladder"]})
    # lock section 6: "{d3} is the difference of evaluation 1", whatever the T3 word; the five
    # differences of a T3 that is not decided stand in the table of the report of the set
    band = T3.get("band")
    d3 = num_side(T3["evaluations"][0]["difference"], () if band is None else (-float(band), float(band)), sign=True)
    if w == "ahead":
        return fill(LOCK["labels_ahead"], {"{d3}": d3, "{band}": f"{T3['band']:.2f}"})
    if w == "not read":
        # lock section 6 (PL-62): "Words withdrawn ..., when a fit could be made"; "{d3} is the
        # difference of evaluation 1."
        return fill(LOCK["labels_withdrawn"], {"{d3}": d3})
    if w == "not decided":
        word = "not decided within the recomputation tolerance"
    else:
        word = w
    return fill(LOCK["labels_otherwise"], {"{level / behind / not decided within the recomputation tolerance}": word, "{d3}": d3})


def form_fragments(form_block, opponent, s1=None, s2_clause=None):
    """{fragments} of one form: "The fragments follow the bars and stop where the level stops"."""
    T1, T2, T3 = form_block["T1"], form_block["T2"], form_block["T3"]
    out = size_fragment(T1)
    if T1["word"] != "met":
        return out
    out += order_fragment(T2, s1)
    if T2["word"] != "met" or T3 is None:
        return out
    out += labels_fragment(T3, opponent)
    if s2_clause and form_block["word"] == "size and order":
        out += ". " + s2_clause.rstrip(".")
    return out


def why_text(unin, form):
    """{why}: "the first of the conditions of 4.8 that holds, in the order 1, 2, 3"."""
    k = unin["first"][form]
    n = unin["numbers"]
    if k == 1:
        return fill(LOCK["why_1"], {"{40 / 30 / 20}": n["limit"], "{k}": n["deciding_scored"]})
    if k == 2:
        return fill(LOCK["why_2"], {"{k}": n["technical_failures"], "{n}": n["deciding"]})
    if k == 3:
        return LOCK["why_3"]
    return None


def uninformative_sentence(S, plays, why, form=None):
    return fill(LOCK["uninformative"], {"{S}": S, "{ for form X}": f" for form {form}" if form else "", "{why}": why,
                                        "{family}": FAMILY[plays]})


def set_sentence_parts(S, plays, n, frag_R, frag_V):
    """The set sentence in parts, so that r4_conclude.py can add the clause of the control check
    to the fragments of a form (lock section 5, 4.5: "every set sentence of that form carries")."""
    head = fill(LOCK["set"].split(" Form R,")[0], {"{S}": S, "{status clause}": STATUS_CLAUSE[plays], "{n}": n})
    return {"head": head, "R": frag_R, "V": frag_V, "tail": LOCK["set_N3_end"] if plays == "N3" else None}


def join_set_sentence(parts, k_clause=None, cap=None):
    """Assemble the set sentence. k_clause, cap: {form: text or None}. CHOICE: the clause of the
    control check is joined to the fragments of its form with "; "; the cap clause, a sentence of
    its own in the lock, follows the fragments of its form."""
    out = parts["head"]
    for f in ("R", "V"):
        s = FORM_HEAD[f] + parts[f]
        if k_clause and k_clause.get(f):
            s += "; " + k_clause[f]
        s += "."
        if cap and cap.get(f):
            s += " " + cap[f]
        out += " " + s
    if parts.get("tail"):
        out += " " + parts["tail"]
    return out


# ---------------------------------------------------------------------------------------------
# W, C, K
# ---------------------------------------------------------------------------------------------
def w_sentence(S, plays, W):
    """The sentences of bar W (lock section 6)."""
    if plays == "N2" and W["measured_orbits"] == 0:
        h = W["hierarchical"]
        return fill(LOCK["W_N2"], {"{n}": h["pairs"], "{k}": h["measured_orbits"], "{j}": h["pairs_at_half_or_more"]})
    if W["word"] == "not testable":
        # CHOICE: the lock gives this alternative without its beginning; the beginning is that of
        # the general sentence
        return fill(OWN["W_prefix"], {"{S}": S}) + fill(LOCK["W_not_testable"], {"{k}": W["measured_orbits"]})
    return fill(LOCK["W"], {"{S}": S, "{n}": W["pairs"], "{k}": W["measured_orbits"], "{j}": W["pairs_at_half_or_more"],
                            "{p}": num_side(W["share"], (BAR["W"],)), "{met / not met}": W["word"],
                            "{a}": multiplier(W["multiplier_min"]), "{b}": multiplier(W["multiplier_max"])})


def w_bins_sentence(W):
    """Lock section 6: "With the W sentence of every set the script prints, deciding nothing, the
    number of linearly unstable orbits, of pairs and of pairs at 1/2 or more in each of the four
    bins of the largest multiplier modulus". For N2 with no measured linearly unstable orbit that
    is not hierarchical, the bins are those of the hierarchical orbits of its sentence."""
    b = W["bins"]
    if W["measured_orbits"] == 0 and W.get("hierarchical"):
        b = W["hierarchical"]["bins"]
    return fill(OWN["W_bins"], {f"{{b{i}}}": f"{b[i]['orbits']}; {b[i]['pairs']}; {b[i]['pairs_at_half_or_more']}" for i in range(4)})


def c_sentence(n, C):
    word = {"met": "met", "not met": "not met", "not decided": "not decided within the recomputation tolerance"}[C["word"]]
    return fill(LOCK["C"], {"{status clause}": STATUS_CLAUSE["U4"], "{n}": n,
                            "{d}": num_side(C["evaluations"][0]["difference"], (BAR["C"],), sign=True),
                            "{met / not met / not decided within the recomputation tolerance}": word})


K_WORDS = {"met": "as expected", "not met": "not as expected", "not decided": "not decided within the recomputation tolerance"}


def k_sentence(n, control):
    return fill(LOCK["K"], {"{status clause}": STATUS_CLAUSE["K"], "{n}": n,
                            "{m_R}": num_side(control["R"]["evaluations"][0]["median_x"], (-BAR["K"], BAR["K"]), sign=True),
                            "{m_V}": num_side(control["V"]["evaluations"][0]["median_x"], (-BAR["K"], BAR["K"]), sign=True),
                            "{as expected / not as expected / not decided within the recomputation tolerance}":
                                [K_WORDS[control["R"]["word"]], K_WORDS[control["V"]["word"]]]})


def k_clause(control_word):
    """Lock section 5 (4.5): which clause every set sentence of a form carries. control_word:
    "met", "not met", "not decided", or "uninformative" (set K uninformative or not analysed)."""
    if control_word == "met":
        return None
    if control_word == "not met":
        return LOCK["K_not_as_expected"]
    return LOCK["K_no_reading"]


# ---------------------------------------------------------------------------------------------
# patterns and combinations
# ---------------------------------------------------------------------------------------------
def slot_t(t3):
    """{t} (PL-44): "ahead", "level", "behind", "not decided" or "not tested". Lock section 6
    (PL-62): "For a set whose T3 words are withdrawn (section 7, S3) and for which a fit could
    be made, {t} is 'not read'"."""
    return {"ahead": "ahead", "level": "level", "behind": "behind", "not decided": "not decided",
            "could not be tested": "not tested", "not read": "not read"}[t3]


def slot_w(word, t3):
    """{w} (PL-44): "the entry of the column 'Word' of the word table without its quotation
    marks; for 'size and order' it is followed by ', ' and {t}"."""
    return f"{word}, {slot_t(t3)}" if word == "size and order" else word


GATE_LIMITS = {"a": (768, 1), "b": (768, 16), "c": (768, 8), "d": (768, 8), "e": (192, 2)}     # lock section 8.3: (of, fails from)
GATE_B16 = (6144, 123)
GATE_RUNS_DID_NOT_END = "the gate runs did not end within the registered number of starts"


def criterion_text_problem(text):
    """None when `text` has one of the three forms that lock section 6 fixes for the slot
    {criterion} ("filled as follows and by nothing else"); otherwise what is wrong with it:
    "for each gate criterion that failed, in the order a, b, c, d, e, 'criterion {letter}:
    {count} of {768 or 192}, fails from {limit}', joined by '; '; for the second part of the
    gate 'criterion b on the 16 in-scope pilot orbits: {count} of 6,144, fails from 123'; for
    gate runs that did not end (3.3) 'the gate runs did not end within the registered number of
    starts'". Totals and limits are those of the gate table of lock section 8.3; a criterion
    that failed has a count from its limit to its total. (The run stages hold the same check,
    r4_lib.gate_criterion_text_problem; the two halves import nothing from each other.)"""
    import re
    if not isinstance(text, str) or not text:
        return "it is not entered"
    if text == GATE_RUNS_DID_NOT_END:
        return None
    m = re.fullmatch(r"criterion b on the 16 in-scope pilot orbits: (\d{1,3}(?:,\d{3})*) of 6,144, fails from 123", text)
    if m:
        k = int(m.group(1).replace(",", ""))
        return None if GATE_B16[1] <= k <= GATE_B16[0] else f"the count {k} is not from {GATE_B16[1]} to {GATE_B16[0]}"
    last = ""
    for part in text.split("; "):
        m = re.fullmatch(r"criterion ([a-e]): (\d+) of (\d+), fails from (\d+)", part)
        if not m:
            return f"the part {part[:60]!r} does not have the form 'criterion {{letter}}: {{count}} of {{768 or 192}}, fails from {{limit}}'"
        letter, k, of, lim = m.group(1), int(m.group(2)), int(m.group(3)), int(m.group(4))
        if letter <= last:
            return "the criteria do not stand in the order a, b, c, d, e, each once"
        last = letter
        if (of, lim) != GATE_LIMITS[letter]:
            return f"criterion {letter} is read on {GATE_LIMITS[letter][0]} and fails from {GATE_LIMITS[letter][1]} (lock section 8.3)"
        if not lim <= k <= of:
            return f"the count {k} of criterion {letter} is not from {lim} to {of}: a criterion that failed has at least its limit"
    return None


def reason_text(info):
    """The alternative of pattern F that holds for a set without a level. info: {"why_out":
    "gate" / "uninformative" / "size", "criterion", "why"}."""
    if info["why_out"] == "gate":
        return fill(LOCK["reason_gate"], {"{criterion}": info["criterion"]})
    if info["why_out"] == "uninformative":
        return fill(LOCK["reason_uninformative"], {"{why}": info["why"]})
    if info["why_out"] == "size":
        return LOCK["reason_size"]
    raise ValueError(info)


def pattern_sentence(letter, X, sets):
    """The sentence of a pattern of lock section 6 for form X. sets: {"N1": info, "N2": info}
    with info = {"class", "word", "t3" (the T3 word or None), "t2" (the T2 word or None),
    "why_out", "criterion", "why"}."""
    order = ("N1", "N2")
    if letter == "A":
        words = fill(LOCK["A_words"], {"{t}": [slot_t(sets[s]["t3"]) if sets[s]["word"] != "met in full" else "ahead" for s in order]})
        return fill(LOCK["A"], {"{both}": BOTH, "{X}": X, "{word per set}": words})
    if letter == "B":
        missed = [s for s in order if sets[s]["class"] == "O-"]
        out = fill(LOCK["B"], {"{both}": BOTH, "{X}": X, "{sets}": " and ".join(missed)})
        for s in order:
            if s in missed:
                continue
            c = sets[s]["class"]
            if c == "O+":
                out += f"; on {s} it was met"
            elif sets[s]["t2"] == "could not be tested":
                out += f"; on {s} it could not be tested"
            else:
                out += f"; on {s} it was not decided"
        return out + "."
    if letter == "C":
        met = [s for s in order if sets[s]["class"] == "O+"]
        out = fill(LOCK["C_pattern"], {"{both}": BOTH, "{X}": X}) + (met[0] if met else "neither set")
        for s in order:
            if sets[s]["class"] == "O?":
                out += f"; on {s} order " + ("could not be tested" if sets[s]["t2"] == "could not be tested"
                                              else "was not decided within the recomputation tolerance")
        return out + ". " + LOCK["C_end"]
    if letter == "D":
        return fill(LOCK["D"], {"{both}": BOTH, "{X}": X})
    if letter == "E":
        words = fill(LOCK["E_words"], {"{w}": [slot_w(sets[s]["word"], sets[s]["t3"]) for s in order]})
        return fill(LOCK["E"], {"{X}": X, "{word per set}": words})
    if letter == "F":
        S = next(s for s in order if sets[s]["class"] != "out")
        other = "N2" if S == "N1" else "N1"
        word = fill(LOCK["F_word"], {"{w}": slot_w(sets[S]["word"], sets[S]["t3"])})
        return fill(LOCK["F"], {"{X}": X, "{S}": S, "{word}": word, "{other}": other}) + reason_text(sets[other]) + LOCK["F_end"]
    if letter == "G":
        lst = fill(LOCK["G_list"], {"{reason}": [reason_text(sets[s]) for s in order]})
        return fill(LOCK["G"], {"{X}": X, "{list with reasons}": lst})
    raise ValueError(letter)


def pattern_slot(letter):
    return fill(LOCK["pattern_slot"], {"{letter}": letter, "{name}": PATTERN_NAMES[letter]})


def combination_sentence(case, mark_sets, one_family_only, pattern_R, pattern_V):
    """The four combinations of lock section 6. "In pattern F the words 'on {sets}' of the
    combination sentence read 'on {S}, on one family only' (ST-11; PL-36)."""
    on = "on " + " and ".join(mark_sets)
    if one_family_only:
        on = fill(LOCK["one_family"], {"{S}": mark_sets[0]})
    if case == "both":
        return LOCK["both"].replace("on {sets}", on)
    if case == "V only":
        return fill(LOCK["V only"].replace("on {sets}", on), {"{pattern of R}": pattern_slot(pattern_R)})
    if case == "R only":
        return fill(LOCK["R only"].replace("on {sets}", on), {"{pattern of V}": pattern_slot(pattern_V)})
    if case == "neither":
        return fill(LOCK["neither"], {"{pattern of R}": pattern_slot(pattern_R), "{pattern of V}": pattern_slot(pattern_V)})
    raise ValueError(case)


# ---------------------------------------------------------------------------------------------
# horizon and cuts
# ---------------------------------------------------------------------------------------------
def h2_sentence(H2):
    w = H2["word"]
    if w == "not read":
        return fill(LOCK["H2_not_read"], {"[N1]": H2["N1"]})
    key = {"shrinking": "H2_shrinking", "not shrinking": "H2_not_shrinking", "not decided": "H2_not_decided"}[w]
    out = fill(LOCK[key], {"[N2]": H2["N2"], "[N1]": H2["N1"], "[q]": num(H2["q"], nd=2),
                           "[lo, hi]": f"[{num(H2['interval'][0], nd=2)}, {num(H2['interval'][1], nd=2)}]"})
    if w == "shrinking" and H2["N2"] == 0:
        out = out.replace("They did not stop.", LOCK["H2_shrinking_none_lost"])
    return out


def h3_sentence(n, k):
    return fill(LOCK["H3"], {"[n]": n, "[k]": k})


def h_none_sentence(reasons):
    """reasons: {"N2": letters, "N3": letters}."""
    txt = "; ".join(fill(LOCK["H_reason"], {"{S}": s, "{letters}": ", ".join(reasons[s])}) for s in ("N2", "N3"))
    return fill(LOCK["H_none"], {"{reasons}": txt})


CUT_CEILING_IN_THE_TEMPLATE = 240


def cut_sentence(i, when, hours, ceiling=CUT_CEILING_IN_THE_TEMPLATE):
    """The sentence of a part that was cut (lock section 10). The sentence names the ceiling:
    "The number in the sentence is the ceiling: 240 since E28-1" (LOGBOOK.md entry 28, decision
    1; the lock as rebuilt after that entry, PL-66). The caller hands in the ceiling that the
    cuts were decided against (cost_rule.ceiling_cpu_hours of the config); another ceiling than
    that of the fixed sentence is refused, so that the sentence is never printed with a number
    it was not registered with."""
    if not LOCK["cut"].endswith(f"against the ceiling of {CUT_CEILING_IN_THE_TEMPLATE}."):
        raise ValueError("the cut sentence does not end with its ceiling")
    if float(ceiling) != float(CUT_CEILING_IN_THE_TEMPLATE):
        raise ValueError(f"the ceiling {ceiling!r} is not the ceiling of the fixed cut sentence, {CUT_CEILING_IN_THE_TEMPLATE} CPU hours")
    # {h}: one decimal, and more where one decimal would print a projection above the ceiling as
    # the ceiling (a cut is applied only when the projection is above the ceiling; lock section 10)
    return fill(LOCK["cut"], {"{Part}": CUT_PARTS[int(i)], "{i}": int(i),
                              "{before the freeze / after the main runs}": when,
                              "{h}": num_side(float(hours), (float(ceiling),), nd=1)})


# ---------------------------------------------------------------------------------------------
# H1 and the N1 reading (lock section 7 with LOGBOOK.md entry 27, decision 4)
# ---------------------------------------------------------------------------------------------
# LOGBOOK.md entry 27, decision 4, enters an orbit that left its planned rungs with a bound and
# says "the sentence gives their number". The sentences are those of lock section 7 as built
# after entry 27 (PL-52); they stand in LOCK and are compared with the lock file by the tests.
LOCK.update({
    "H1": "Horizon, size: for {n} in-scope orbits of {sets}, followed with the same neighbours for 32,000 periods (16 times the registered horizon), the measured radius at 32,000 periods was smaller than at 2,000 periods for {a}, equal for {b} and larger for {c}; in these counts {u} orbits whose radius left the planned rungs at 8,000 or at 32,000 periods entered as bounds: {u_low} below the lowest planned rung, counted as smaller, each with the change to that rung, which is the least that such an orbit lost; {u_high} above the top planned rung, counted as larger, each with the change to that rung. The median change was {M} dex (a factor {F}), {inside the registered limit of 0.05 dex / beyond the registered limit of 0.05 dex: the radius read at 2,000 periods does not carry to 32,000 periods at the registered level}. {p} of the orbits changed by more than 0.10 dex, the orbits entered as bounds among them. Median per set: {...}; per band of turns of the slower rhythm: {...}. Label v2 becomes stricter as the horizon grows, because its chaos indicator has more time to cross its limit; a smaller radius at a longer horizon mixes a change of the motion with a change of what the indicator can detect.",
    "H1_none_left": "; no orbit left its planned rungs",
    "H1_neither_side": ", which the orbits entered as bounds limit on neither side",
    "H1_among": ", the orbits entered as bounds among them",
    "H_N1": "Horizon, set N1, to 8,000 periods only: of {n} orbits the measured radius at 8,000 periods was smaller than at 2,000 for {a}, equal for {b} and larger for {c}; {u} of them left their planned rungs and entered as bounds ({u_low} below, counted as smaller; {u_high} above, counted as larger); median change {m} dex.",
    "H_N1_none_left": "no orbit left its planned rungs",
    "H1_p": "{k} of {n}",
})
H1_SOURCE = "PREPILOT_LOCK_ROUND4.md section 7 as built after LOGBOOK.md entry 27 (PL-52), with reading (vi) as widened by PL-61"
H1_INSIDE = "inside the registered limit of 0.05 dex"
H1_BEYOND = "beyond the registered limit of 0.05 dex: the radius read at 2,000 periods does not carry to 32,000 periods at the registered level"
H1_LIMIT_SLOT = "{" + H1_INSIDE + " / " + H1_BEYOND + "}"
assert H1_LIMIT_SLOT in LOCK["H1"]


def with_words(v, words, nd=3, sign=True, bars=()):
    """A median printed by reading (vi) of lock section 7 (PL-52, PL-61): with "at most" or "at
    least" before it; "When both hold, the median is bounded on neither side: it is printed as
    it is". bars: the limit against which the printed figure must show its side (`num_side`)."""
    return (words + " " if words in ("at most", "at least") else "") + num_side(v, bars, nd, sign)


def after_dex(words):
    """Reading (vi) (PL-61): for a median bounded on neither side "the word 'dex' after it is
    followed by ', which the orbits entered as bounds limit on neither side'"."""
    return LOCK["H1_neither_side"] if words == "neither side" else ""


def h1_group(M, n, words=None):
    return LOCK["H1_no_orbit"] if not n else f"{with_words(M, words)} dex{after_dex(words)} ({n} orbits)"


def h1_sentence(H, sets, per_set, per_band):
    """The H1 sentence. H: the dict of r4_stats.h1; sets: the families that enter; per_set:
    {set: (M, n, words)}; per_band: {"20 to 40": (M, n, words), "more than 40": (M, n, words)}.
    "With {u} = 0 the part from '; in these counts' to the full stop reads '; no orbit left its
    planned rungs', and the words ', the orbits entered as bounds among them' are left out."""
    tpl = LOCK["H1"]
    u_low, u_high = H["entered_with_a_bound_below"], H["entered_with_a_bound_above"]
    a = tpl.index("; in these counts")
    b = tpl.index(". The median change was")
    slots = {}
    if u_low + u_high == 0:
        tpl = tpl[:a] + LOCK["H1_none_left"] + tpl[b:]
        tpl = tpl.replace(LOCK["H1_among"], "")
    else:
        slots = {"{u}": u_low + u_high, "{u_low}": u_low, "{u_high}": u_high}
    tpl = tpl.replace("Median per set: {...}; per band of turns of the slower rhythm: {...}.",
                      "Median per set: {per set}; per band of turns of the slower rhythm: {per band}.")
    assert tpl.count("{M} dex (a factor {F})") == 1
    tpl = tpl.replace("{M} dex (a factor {F})", "{M} dex" + after_dex(H["M_words"]) + " (a factor {F})")
    slots.update({"{n}": H["n"], "{sets}": " and ".join(sets), "{a}": H["smaller"], "{b}": H["equal"], "{c}": H["larger"],
                  "{M}": with_words(H["M"], H["M_words"], bars=(BAR["H1"],)), "{F}": with_words(H["factor"], H["M_words"], nd=2, sign=False),
                  H1_LIMIT_SLOT: H1_INSIDE if H["met"] else H1_BEYOND,
                  "{p}": fill(LOCK["H1_p"], {"{k}": H["changed_by_more_than_0.10_dex"], "{n}": H["n"]}),
                  "{per set}": ", ".join(f"{s} {h1_group(*per_set[s])}" for s in sets),
                  "{per band}": ", ".join(f"{b} turns {h1_group(*per_band[b])}" for b in ("20 to 40", "more than 40"))})
    order = ["{sets}", "{a}", "{b}", "{c}", "{u_low}", "{u_high}", "{u}", "{M}", "{F}", H1_LIMIT_SLOT, "{per set}", "{per band}", "{p}", "{n}"]
    return fill(tpl, {k: slots[k] for k in order if k in slots})


def h_n1_sentence(H):
    """The sentence of the N1 reading, to 8,000 periods only; "with {u} = 0 the part between the
    two semicolons reads 'no orbit left its planned rungs'"."""
    tpl = LOCK["H_N1"]
    u_low, u_high = H["entered_with_a_bound_below"], H["entered_with_a_bound_above"]
    slots = {"{n}": H["n"], "{a}": H["smaller"], "{b}": H["equal"], "{c}": H["larger"], "{m}": with_words(H["M"], H["M_words"])}
    if u_low + u_high == 0:
        a = tpl.index("; ") + 2
        b = tpl.index("; median change")
        tpl = tpl[:a] + LOCK["H_N1_none_left"] + tpl[b:]
    else:
        slots.update({"{u_low}": u_low, "{u_high}": u_high, "{u}": u_low + u_high})
    assert tpl.endswith("median change {m} dex.")
    tpl = tpl[:-1] + after_dex(H["M_words"]) + "."
    return fill(tpl, slots)


# ---------------------------------------------------------------------------------------------
# the mark of a rehearsal
# ---------------------------------------------------------------------------------------------
REHEARSAL_WORDS = "rehearsal on development orbits"
MEASURED_AFTER_THE_FREEZE = "measured after the freeze"
OF_THE_ROUND3_RECORD = "of the round-3 record"


def rehearsal_mark(stand_ins):
    """The text put before every sentence that a rehearsal prints. stand_ins: [(name of the
    stand-in, the set that it plays, the round-3 set that it comes from), ...]. One stand-in:
    "[rehearsal on development orbits; stand-in for N1: round-3 set D]"."""
    if len(stand_ins) == 1:
        _, plays, r3 = stand_ins[0]
        return f"[{REHEARSAL_WORDS}; stand-in for {plays}: round-3 set {r3}]"
    return f"[{REHEARSAL_WORDS}; stand-ins: " + ", ".join(f"{name} for {plays} (round-3 set {r3})" for name, plays, r3 in stand_ins) + "]"


def marked(sentence, mark):
    """A sentence of a rehearsal: the mark before it, and the words "measured after the freeze",
    which are untrue of a stand-in set, replaced by "of the round-3 record". A sentence that
    carries a mark already, and one that is not a text, are returned as they are. No sentence of
    a test run passes through here."""
    if not mark or not isinstance(sentence, str) or sentence.startswith("[" + REHEARSAL_WORDS):
        return sentence
    return mark + " " + sentence.replace(MEASURED_AFTER_THE_FREEZE, OF_THE_ROUND3_RECORD)
