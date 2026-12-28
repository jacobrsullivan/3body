"""Round 4: the statistics of the test analysis, as pure functions.

STATUS: written in the DEVELOPMENT PHASE of round 4 (27 December 2026) by an AI research agent
(task label `analysis`) and run on made-up tables and on development orbits only (the round-3
test record, which is development data since LOGBOOK.md entry 24). It becomes binding when the
round-4 freeze manifest lists its checksum. Not reviewed by a mathematician or a statistician.

Which text holds: LOGBOOK.md entry 27, then PREPILOT_LOCK_ROUND4.md (sections 5, 6, 7, 11;
"lock" below), then notes/19_round4_design.md, then INTERFACE.md of this folder. Every function
quotes the sentence of the lock that it implements; the quotes were compared with the lock as
built after entry 27 (27 December 2026; README_analysis.md section 6 names the files and their
checksums; none of them stood in LOGBOOK.md then), and the functions t2_testable, t3_of_form,
word_and_class, median_with_bounds and h1 were brought by the task `rehearsal` to the lock as
repaired after the check of the lock of 16:55 GMT (PL-61, PL-62, PL-64; README.md section 7).
Where a sentence could not be implemented
without a choice, the docstring says "CHOICE" and gives the reading taken (the one under which
a claim is harder to reach); README_analysis.md lists all of them.

No function here opens a file, reads a clock or the environment, or draws a random number from
a generator that was not handed in. numpy only.

Names fixed by INTERFACE.md section 6.5: rho50_coded, near_pairs, x_and_bounds, t1_outcome,
decide_over_five, spread_s, c0_cut, t2_first_form, t3_design, rule_q_predict, rule_n_predict,
t3_word, bar_w, bar_c, control_k, five_percent_rule, uninformative, word_and_class, pattern_of,
mark_of, combination_of, horizon_scored, h1, h2, h3, horizon_conditions.
"""
from __future__ import annotations

import math

import numpy as np

VERSION = "r4_stats 1.1 (27 December 2026)"

# ---------------------------------------------------------------------------------------------
# registered numbers (lock sections 3.4, 5, 7). r4_analyse.py refuses a config that states others.
# ---------------------------------------------------------------------------------------------
LEVEL = 0.5                      # the share that defines rho_50
CENSOR_FACTOR = 3.0              # coded value of a radius outside the ladder
NEAR_HALF_WIDTH = 0.5            # a near pair lies within this many decades of rho_50
NEAR_TOLERANCE = 1e-12           # "the script allows 1e-12 on the 0.5"
T1_BAR = 0.25                    # abs(median x) at most
T2_BAR = 0.03                    # difference to C0 at least
T2_MIN_SPREAD = 0.5              # decades; below it "order could not be tested"
T3_BANDS = (0.03, 0.04, 0.05, 0.06, 0.08)   # the values that the rule of S3 can give
W_BAR_TIMES = 10                 # bar W on whole numbers: 10 x j <= n
W_MIN_ORBITS = 8
C_BAR = 0.03
K_BAR = 0.20
H1_BAR = -0.05
H2_MIN_FIRST_LOSSES = 30
RULE_N_NEIGHBOURS = 6
FORMS = ("R", "V")
EVALUATIONS = ("library_seed1", "second_code_seed1", "library_seed1_times_low",
               "library_seed1_times_high", "library_seed2")
BIG = 1e300                      # stands for infinity inside vectorised percentiles
BIG_LIMIT = 1e290

WORD_TABLE = (
    # (T1, T2, T3) -> (word, class); None = any
    (("not decided", None, None), ("size not decided", "out")),
    (("not met", None, None), ("not met", "X")),
    (("met", "not met", None), ("size only: order tested and missed", "O-")),
    (("met", "could not be tested", None), ("size only: order could not be tested", "O?")),
    (("met", "not decided", None), ("size only: order not decided", "O?")),
    (("met", "met", "behind"), ("size and order", "O+")),
    (("met", "met", "level"), ("size and order", "O+")),
    (("met", "met", "not decided"), ("size and order", "O+")),
    (("met", "met", "could not be tested"), ("size and order", "O+")),
    (("met", "met", "not read"), ("size and order", "O+")),
    (("met", "met", "ahead"), ("met in full", "O+")),
)
CLASSES = ("out", "X", "O-", "O?", "O+")
PATTERN_NAMES = {"A": "order on both", "B": "size on both, order missed", "C": "size on both, order not settled",
                 "D": "no transfer", "E": "mixed", "F": "one set", "G": "nothing decided"}
T3_SLOT_WORD = {"ahead": "ahead", "level": "level", "behind": "behind", "not decided": "not decided",
                "could not be tested": "not tested", "not read": "not read"}


# ---------------------------------------------------------------------------------------------
# percentiles and medians
# ---------------------------------------------------------------------------------------------
def percentile(values, q):
    """Lock section 5 (4.1): "Every percentile is numpy's default (linear interpolation between
    the order statistics at position (n - 1) q / 100), as in the frozen round-3 script
    (`r3_analyse.expanded_percentile`). The median of an even count is the mean of the two
    middle values and is infinite when one of them is."

    The arithmetic is that of the frozen round-3 function, v_lo + (pos - lo) x (v_hi - v_lo),
    so that the round-3 values are reproduced to the last digit (numpy.percentile writes the
    same interpolation in another order of operations and can differ in the last digit).
    Infinite order statistics: equal neighbours give that value; a position that falls exactly
    on an order statistic gives it; otherwise the result is the infinite neighbour (if the two
    neighbours are infinities of opposite sign the result is NaN, which no bar meets).
    NaN for an empty sample."""
    v = np.sort(np.asarray(values, float))
    n = len(v)
    if n == 0:
        return float("nan")
    pos = q / 100.0 * (n - 1.0)
    lo, hi = int(math.floor(pos)), int(math.ceil(pos))
    a, b = float(v[lo]), float(v[hi])
    if lo == hi or a == b:
        return a
    if math.isinf(a) or math.isinf(b):
        if math.isinf(a) and math.isinf(b):
            return float("nan")
        return a if math.isinf(a) else b
    return a + (pos - lo) * (b - a)


def median(values):
    """The median as lock section 5 (4.1) fixes it: see `percentile` (q = 50)."""
    return percentile(values, 50.0)


def half_range(values):
    """Lock section 5 (4.3): "a half width is half of such a range", the range being the 16 % to
    84 % range. NaN for an empty sample."""
    v = np.asarray(values, float)
    if len(v) == 0:
        return float("nan")
    return (percentile(v, 84.0) - percentile(v, 16.0)) / 2.0


def expanded_percentile(values_sorted, weights_sorted, q):
    """Copy of the frozen `r3_analyse.expanded_percentile` (PROTOCOL_ROUND3.md 7.5): the
    percentile of the sample in which sorted value i occurs weights_sorted[..., i] times. One
    result per row of weights; NaN for a row of total weight 0. Infinite values must be handed in
    as +-BIG; `unbig` turns the results back."""
    v = np.asarray(values_sorted, float)
    w = np.atleast_2d(np.asarray(weights_sorted, float))
    cs = np.cumsum(w, axis=1)
    m = cs[:, -1]
    pos = np.clip(q / 100.0 * (m - 1.0), 0.0, None)
    lo, hi = np.floor(pos), np.ceil(pos)
    i_lo = np.minimum((cs > lo[:, None]).argmax(axis=1), len(v) - 1)
    i_hi = np.minimum((cs > hi[:, None]).argmax(axis=1), len(v) - 1)
    out = v[i_lo] + (pos - lo) * (v[i_hi] - v[i_lo])
    out[m <= 0] = np.nan
    return out


def unbig(a):
    """Values beyond +-1e290 stand for infinities (see BIG)."""
    a = np.asarray(a, float).copy()
    a[a > BIG_LIMIT] = np.inf
    a[a < -BIG_LIMIT] = -np.inf
    return a


def percentile_interval(samples, lo=2.5, hi=97.5):
    """A percentile interval over resamples; infinite samples are kept (H2 counts a resample
    whose first step has a net loss of 0 or less as plus infinity). NaN samples are left out.
    [None, None] when nothing is left."""
    a = np.asarray(samples, float)
    a = a[~np.isnan(a)]
    if len(a) == 0:
        return [None, None]
    return [percentile(a, lo), percentile(a, hi)]


# ---------------------------------------------------------------------------------------------
# the measured radius, near pairs, right
# ---------------------------------------------------------------------------------------------
def rho50_coded(rungs, share):
    """Lock section 3.4: "going up the ladder, the lowest pair of consecutive rungs (a, b) with a
    share of at least 1/2 at a and below 1/2 at b gives rho_50 = exp(log a + t (log b - log a)),
    t = (share(a) - 1/2) / (share(a) - share(b)), code 0. A share below 1/2 at the smallest
    rung: rho_50 = smallest rung / 3, code -1 (censored below). A share that never falls through
    1/2: rho_50 = largest rung x 3, code +1 (censored above)."  Returns (value, code)."""
    rungs = np.asarray(rungs, float)
    share = np.asarray(share, float)
    if share[0] < LEVEL:
        return float(rungs[0] / CENSOR_FACTOR), -1
    for i in range(len(rungs) - 1):
        if share[i] >= LEVEL > share[i + 1]:
            t = (share[i] - LEVEL) / (share[i] - share[i + 1])
            return float(math.exp(math.log(rungs[i]) + t * (math.log(rungs[i + 1]) - math.log(rungs[i])))), 0
    return float(rungs[-1] * CENSOR_FACTOR), 1


def near_pairs(rungs, rho50):
    """Lock section 1: "A near pair is an (orbit, rung) pair with abs(log10(rung / rho_50)) at
    most 0.5 (the script allows 1e-12 on the 0.5); a censored radius enters with its coded
    value."  rungs (R,), rho50 a number or (O,): a mask (R,) or (O, R)."""
    rungs = np.asarray(rungs, float)
    r = np.asarray(rho50, float)
    if r.ndim == 0:
        return np.abs(np.log10(rungs / float(r))) <= NEAR_HALF_WIDTH + NEAR_TOLERANCE
    return np.abs(np.log10(rungs[None, :] / r[:, None])) <= NEAR_HALF_WIDTH + NEAR_TOLERANCE


def pairs_right(rungs, yes, near, radius):
    """Lock section 1: "A rule is right on a near pair when 'rung at most the predicted radius'
    and 'share at least 1/2' are both true or both false."  Section 5 (4.8): "An orbit on which
    a form abstains in an evaluation ... counts as wrong on each of its near pairs."
    yes, near (O, R) masks; radius (O,): a number, 0 (the rule says "not regular at every
    distance"), +inf (yes at every rung) or NaN (abstention). Returns (O,) counts."""
    rungs = np.asarray(rungs, float)
    p = np.asarray(radius, float)
    with np.errstate(invalid="ignore"):
        say = rungs[None, :] <= p[:, None]
    right = (say == np.asarray(yes, bool)) & np.asarray(near, bool) & ~np.isnan(p)[:, None]
    return right.sum(axis=1).astype(np.int64)


def has_radius(radius):
    """An orbit has a finite radius of a form in an evaluation when the value is a positive
    finite number (lock section 5, 4.8: "orbits without a finite radius")."""
    p = np.asarray(radius, float)
    with np.errstate(invalid="ignore"):
        return np.isfinite(p) & (p > 0)


# ---------------------------------------------------------------------------------------------
# x, T1
# ---------------------------------------------------------------------------------------------
def x_and_bounds(rho50, code, radius, lowest_rung, top_rung):
    """Lock section 5 (4.2): "Inside the ladder: x = log10(rho_50 / radius of the form). Censored
    above the top rung t: x at least log10(t / radius). Censored below the lowest rung b: x at
    most log10(b / radius)."  "Low median: orbits censored below at minus infinity, orbits
    censored above at their bound. High median: orbits censored below at their bound, orbits
    censored above at plus infinity."

    Returns {"x": x where the radius is inside the ladder and the form has a finite radius, NaN
    elsewhere (lowest_rung and top_rung may be one number or one per orbit, as in the horizon
    part, where each orbit has its own planned rungs); "low", "high": the values that enter the low and the high median, NaN for an orbit
    without a finite radius of the form (it "has no x in that evaluation, is left out of its
    medians and half widths"); "enters": the mask of the orbits that enter the two medians}."""
    r = np.asarray(rho50, float)
    c = np.asarray(code, int)
    p = np.asarray(radius, float)
    ok = has_radius(p)
    x = np.full(len(r), np.nan)
    low = np.full(len(r), np.nan)
    high = np.full(len(r), np.nan)
    with np.errstate(divide="ignore", invalid="ignore"):
        inside = ok & (c == 0)
        x[inside] = np.log10(r[inside] / p[inside])
        low[inside] = high[inside] = x[inside]
        top = np.broadcast_to(np.asarray(top_rung, float), r.shape)
        bottom = np.broadcast_to(np.asarray(lowest_rung, float), r.shape)
        above = ok & (c == 1)
        low[above] = np.log10(top[above] / p[above])
        high[above] = np.inf
        below = ok & (c == -1)
        low[below] = -np.inf
        high[below] = np.log10(bottom[below] / p[below])
    return {"x": x, "low": low, "high": high, "enters": ok}


def t1_medians(xb):
    """The low and the high median of lock section 5 (4.2) from the output of `x_and_bounds`.
    (NaN, NaN) when no orbit enters."""
    m = xb["enters"]
    return median(xb["low"][m]), median(xb["high"][m])


def t1_outcome(m_low, m_high, five_percent=False, bar=T1_BAR):
    """Lock section 5 (4.2): "In one evaluation (4.8) the outcome is 'met' when both medians lie
    within 0.25 of zero, 'not met' when both lie outside on one side, and 'split' otherwise."
    Section 5 (4.8): "The 5 % rule is read first (PL-45). In an evaluation in which the 5 % rule
    holds for a form, the outcome of T1 of 4.2 in that evaluation is 'not met', and 'split' is
    not read."  A median without a value (no orbit enters) gives "split" unless the 5 % rule
    holds; with no orbit that has a radius the 5 % rule holds."""
    if five_percent:
        return "not met"
    if m_low is None or m_high is None or math.isnan(m_low) or math.isnan(m_high):
        return "split"
    if abs(m_low) <= bar and abs(m_high) <= bar:
        return "met"
    if (m_low > bar and m_high > bar) or (m_low < -bar and m_high < -bar):
        return "not met"
    return "split"


def t1_of_form(outcomes):
    """Lock section 5 (4.2): "T1 of a form is met when all five evaluations are 'met' and not met
    when all five are 'not met'. If evaluation 1 is 'split' the set is uninformative for that
    form (4.8, condition 3). In every other case T1 is not decided (PL-10)."
    Returns "met", "not met", "uninformative" or "not decided"."""
    o = list(outcomes)
    if len(o) != 5 or any(v not in ("met", "not met", "split") for v in o):
        raise ValueError("five outcomes of 'met', 'not met', 'split' are needed")
    if o[0] == "split":
        return "uninformative"
    if all(v == "met" for v in o):
        return "met"
    if all(v == "not met" for v in o):
        return "not met"
    return "not decided"


def decide_over_five(met_flags):
    """Lock section 5 (4.8): "Met when all five meet it; not met when none does; otherwise not
    decided within the recomputation tolerance."  Returns "met", "not met" or "not decided"."""
    f = [bool(v) for v in met_flags]
    if len(f) != 5:
        raise ValueError("five evaluations are needed")
    if all(f):
        return "met"
    if not any(f):
        return "not met"
    return "not decided"


def five_percent_rule(n_scored_without_radius, n_scored, n_failed_predictions=0):
    """Lock section 5 (4.8): "The 5 % rule is read per form and per evaluation, on whole numbers:
    the bars read on x (T1, the second form of T2, the control check on K) count as not met in
    an evaluation in which 20 x (orbits without a finite radius) > (deciding scored orbits plus
    failed predictions)."  A failed prediction on a candidate that labeller A did not find
    linearly unstable "counts, for both forms, as a deciding orbit without a finite radius in
    the 5 % rule, in the numerator and in the denominator".
    Returns (holds, numerator, denominator)."""
    num = int(n_scored_without_radius) + int(n_failed_predictions)
    den = int(n_scored) + int(n_failed_predictions)
    return 20 * num > den, num, den


# ---------------------------------------------------------------------------------------------
# T2
# ---------------------------------------------------------------------------------------------
def spread_s(rho50, code):
    """Lock section 5 (4.3): "Spread s: the 16 % to 84 % range of log10 rho_50 over the deciding
    scored orbits with a radius inside the ladder, whatever a form predicts".  (4.3, PL-26:)
    "With fewer than 2 deciding scored orbits inside the ladder ... T2 reads 'order could not be
    tested'": s is then None."""
    r = np.asarray(rho50, float)
    inside = np.asarray(code, int) == 0
    n = int(inside.sum())
    if n < 2:
        return {"s": None, "p16": None, "p84": None, "n_inside": n}
    lr = np.log10(r[inside])
    p16, p84 = percentile(lr, 16.0), percentile(lr, 84.0)
    return {"s": p84 - p16, "p16": p16, "p84": p84, "n_inside": n}


def c0_cuts(rungs):
    """Lock section 5, "C0 (P3 3.6)": "With the rungs r_1 < ... < r_n the cuts are r_1 / 2, the
    geometric means of consecutive rungs, and 2 r_n"."""
    r = np.asarray(rungs, float)
    return np.concatenate([[r[0] / 2], np.sqrt(r[:-1] * r[1:]), [r[-1] * 2]])


def c0_table(rungs, yes, near):
    """(O, n_cuts) near pairs right of each orbit for each cut of `c0_cuts`."""
    rungs = np.asarray(rungs, float)
    yes, near = np.asarray(yes, bool), np.asarray(near, bool)
    return np.stack([(((rungs[None, :] <= c) == yes) & near).sum(axis=1) for c in c0_cuts(rungs)], axis=1).astype(np.int64)


def c0_cut(rungs, yes, near):
    """Lock section 5, "C0 (P3 3.6)": "one radius for every orbit of the set, refitted on the
    test sample. ... C0 is the cut with the most near pairs right over the deciding orbits, the
    smallest such cut on a tie."  Returns {"cut", "index", "right", "per_orbit"}."""
    table = c0_table(rungs, yes, near)
    tot = table.sum(axis=0)
    j = int(np.argmax(tot))                    # the first of equal counts is the smallest cut
    return {"cut": float(c0_cuts(rungs)[j]), "index": j, "right": int(tot[j]), "per_orbit": table[:, j]}


def quotient_at_least(numerator, denominator, bar):
    """Lock section 5: "The frozen analysis script decides every bar in double precision; a
    difference of two shares is one quotient of whole numbers (P3 7.3)."  Returns (quotient,
    met): the quotient numerator / denominator in double precision and whether it is at least
    the bar. With no near pair there is no quotient: (None, False)."""
    if int(denominator) <= 0:
        return None, False
    v = int(numerator) / int(denominator)
    return v, bool(v >= bar)


def t2_first_form(right_form, right_c0, n_near, bar=T2_BAR):
    """Lock section 5 (4.1): "T2, order, first form | N1, N2, N3 with spread s of at least 0.5
    decades | (near pairs right of the form minus those of C0) / near pairs | at least +0.03".
    Returns (difference, met) for one evaluation."""
    return quotient_at_least(int(right_form) - int(right_c0), n_near, bar)


def t2_clause_window(right_form, right_c0, n_near):
    """Lock section 11, row S1: "Clause (ST-9; PL-34; first form only; read on evaluation 1; ends
    included, on whole numbers: difference >= 0 and 100 x (pairs right of the form minus those
    of C0) <= 6 x near pairs)."  True when the T2 sentence carries "within 0.03 of the bar"."""
    d = int(right_form) - int(right_c0)
    return bool(int(n_near) > 0 and d >= 0 and 100 * d <= 6 * int(n_near))


def t2_testable(spread, half_widths_of_log_rho50_over_x):
    """Lock section 5 (4.3) and LOGBOOK.md entry 27, decision 2: "A set whose measured radii
    spread over less than 0.5 decades reads 'order could not be tested'" and (PL-26) "With fewer
    than 2 deciding scored orbits inside the ladder, or with a half width of log10 rho_50 of 0
    over the orbits that enter x, T2 reads 'order could not be tested'."

    Lock section 6 (PL-64), of the fragment for want of radii: "This fragment is printed when
    the condition of 4.3 on few radii holds, and the fragment of a set that spans fewer than 0.5
    decades only when it does not".  The condition on few radii is therefore read first.

    CHOICE: the text does not say in which evaluation the half width over the orbits that enter
    x is read. It is read in all five, and one evaluation with a half width of 0 (or with no
    orbit that enters x) is enough for "order could not be tested" (the level then stops at
    "size only", so that a claim is harder to reach).
    Returns (testable, reason): reason is None, "few radii" or "narrow"."""
    if spread["s"] is None:
        return False, "few radii"
    for w in half_widths_of_log_rho50_over_x:
        if w is None or math.isnan(w) or w == 0:
            return False, "few radii"
    if not spread["s"] >= T2_MIN_SPREAD:
        return False, "narrow"
    return True, None


# ---------------------------------------------------------------------------------------------
# T3: the two opponents
# ---------------------------------------------------------------------------------------------
def transform(values, how):
    """The transforms of `sets.<S>.t3` in the config: id, log10, abs, sign."""
    v = np.asarray(values, float)
    if how == "id":
        return v
    if how == "log10":
        return np.log10(v)
    if how == "abs":
        return np.abs(v)
    if how == "sign":
        return np.sign(v)
    raise ValueError(f"unknown transform {how!r}")


def standardise(L, fitted):
    """Lock section 5 (4.4, PL-46): "the labels are standardised over all fitted orbits of the set
    (the deciding orbits with a radius inside the ladder other than the scored one) ... The
    standard deviation is numpy's default (divisor n, `ddof` 0). A label whose standard deviation
    over the fitted orbits is 0 is set to 0 for every orbit."  L (O, p); fitted: index array."""
    L = np.asarray(L, float)
    mu = L[fitted].mean(axis=0)
    sd = L[fitted].std(axis=0)
    z = np.zeros_like(L)
    ok = sd > 0
    z[:, ok] = (L[:, ok] - mu[ok]) / sd[ok]
    return z


def t3_design(z, design, sign=None, classes=None, class_levels=None, signs=None):
    """Lock section 5 (4.4), "Terms": the design matrix of rule Q from the standardised labels z
    (O, 3).
      "quadratic"            N1: "all terms of degree at most 2 (10 coefficients)": 1, z_1, z_2,
                             z_3, then z_i z_j for i <= j.
      "quadratic_plus_sign"  N2: "all terms of degree at most 2 in log10 m_in, log10 m_out,
                             abs(eps_in), plus the sign of eps_in and the sign times abs(eps_in)
                             (12 coefficients)".
      "linear_class_signs"   N3: "an intercept, linear terms in log10 m_in, log10 m_out,
                             abs(eps_in), two indicators of the resonance and the three signs
                             (9 coefficients)".
    sign (O,): +1 or -1; classes (O,) with class_levels: the levels that get an indicator;
    signs (O, 3). The sign and indicator columns are not standardised; the product "sign times
    abs(eps_in)" uses the standardised abs(eps_in) (with the intercept and the sign column in the
    design this spans the same columns as the product with the raw value, so the prediction of
    the least-squares fit is the same)."""
    z = np.asarray(z, float)
    n, p = z.shape
    cols = [np.ones(n)] + [z[:, i] for i in range(p)]
    if design in ("quadratic", "quadratic_plus_sign"):
        cols += [z[:, i] * z[:, j] for i in range(p) for j in range(i, p)]
        if design == "quadratic_plus_sign":
            s = np.asarray(sign, float)
            cols += [s, s * z[:, p - 1]]
    elif design == "linear_class_signs":
        c = np.asarray(classes)
        cols += [(c == lev).astype(float) for lev in class_levels]
        sg = np.asarray(signs, float)
        cols += [sg[:, i] for i in range(sg.shape[1])]
    else:
        raise ValueError(f"unknown design {design!r}")
    return np.stack(cols, axis=1)


def rule_q_predict(A_fit, y_fit, a_target):
    """Lock section 5 (4.4): "Rule Q: least squares of log10 rho_50 on a polynomial in the
    standardised labels ... on the deciding orbits with a radius inside the ladder other than
    the scored one."  (PL-26:) "Rule Q is solved with `numpy.linalg.lstsq`. For a scored orbit
    whose fitted orbits are fewer than the coefficients plus one, or whose design matrix has a
    rank below the number of coefficients (`numpy.linalg.matrix_rank`, default tolerance), rule
    Q takes the prediction of rule N".
    Returns (log10 of the predicted radius, None), or (None, reason) when rule N is to be taken."""
    A = np.asarray(A_fit, float)
    y = np.asarray(y_fit, float)
    n_coef = A.shape[1]
    if len(y) < n_coef + 1:
        return None, "fewer fitted orbits than the coefficients plus one"
    if int(np.linalg.matrix_rank(A)) < n_coef:
        return None, "the design matrix has a rank below the number of coefficients"
    coef = np.linalg.lstsq(A, y, rcond=None)[0]
    return float(np.asarray(a_target, float) @ coef), None


def rule_n_predict(z_fit, y_fit, z_target, k=RULE_N_NEIGHBOURS, class_fit=None, class_target=None, within_class_min=7):
    """Lock section 5 (4.4): "Rule N: the mean of log10 rho_50 of the 6 nearest such orbits by
    Euclidean distance in the standardised labels; equal distances in draw order."  (PL-26:)
    "Rule N takes the mean over all fitted orbits when fewer than 6 exist; in N3 it takes the 6
    nearest among all fitted orbits when the resonance of the scored orbit has fewer than 7."
    ("N3: rule N among orbits of the same resonance when it has at least 7 fitted orbits".)
    The fitted orbits are handed in in draw order. Returns the log10 of the predicted radius, or
    None with no fitted orbit."""
    z = np.asarray(z_fit, float)
    y = np.asarray(y_fit, float)
    if len(y) == 0:
        return None
    keep = np.arange(len(y))
    if class_fit is not None:
        same = np.flatnonzero(np.asarray(class_fit) == class_target)
        if len(same) >= within_class_min:
            keep = same
    d = np.sqrt(((z[keep] - np.asarray(z_target, float)[None, :]) ** 2).sum(axis=1))
    nearest = keep[np.argsort(d, kind="stable")[:k]]
    return float(y[nearest].mean())


def t3_opponents(rho50, code, labels_q, labels_n, design, *, sign=None, classes=None, class_levels=None,
                 signs=None, n_class=None, within_class_min=7, k=RULE_N_NEIGHBOURS):
    """The predictions of rule Q and rule N for every scored orbit, each "fitted on the measured
    radii of the set itself, each time without the scored orbit" (lock section 5, 4.4).

    rho50, code (O,) of the deciding scored orbits in draw order; labels_q, labels_n (O, 3) the
    transformed labels of the two rules; n_class (O,): the class in which rule N looks (N3), or
    None. Returns {"Q": (O,) radii, NaN with no fitted orbit; "N": (O,); "q_took_n": (O,) mask of
    the orbits where rule Q took the prediction of rule N; "n_fitted": (O,)}."""
    r = np.asarray(rho50, float)
    inside = np.asarray(code, int) == 0
    with np.errstate(divide="ignore", invalid="ignore"):
        y = np.log10(r)
    n = len(r)
    out_q, out_n = np.full(n, np.nan), np.full(n, np.nan)
    took = np.zeros(n, bool)
    n_fit = np.zeros(n, int)
    Lq, Ln = np.asarray(labels_q, float), np.asarray(labels_n, float)
    for i in range(n):
        fit = np.flatnonzero(inside & (np.arange(n) != i))
        n_fit[i] = len(fit)
        if len(fit) == 0:
            took[i] = True
            continue
        zn = standardise(Ln, fit)
        pn = rule_n_predict(zn[fit], y[fit], zn[i], k=k,
                            class_fit=None if n_class is None else np.asarray(n_class)[fit],
                            class_target=None if n_class is None else np.asarray(n_class)[i],
                            within_class_min=within_class_min)
        zq = standardise(Lq, fit)
        A = t3_design(zq, design, sign=sign, classes=classes, class_levels=class_levels, signs=signs)
        pq, why = rule_q_predict(A[fit], y[fit], A[i])
        if pq is None:
            took[i] = True
            pq = pn
        out_q[i], out_n[i] = 10.0 ** pq, 10.0 ** pn
    return {"Q": out_q, "N": out_n, "q_took_n": took, "n_fitted": n_fit}


def choose_opponent(right_q, right_n):
    """Lock section 5 (4.4): "The opponent is whichever of Q and N has more near pairs right on
    the set (Q on a tie)."  Returns "Q" or "N"."""
    return "Q" if int(right_q) >= int(right_n) else "N"


def t3_word(right_form, right_opponent, n_near, band):
    """Lock section 5 (4.1): "T3 ... (near pairs right of the form minus those of the opponent) /
    near pairs | 'ahead' from +0.03; 'behind' to -0.03; 'level' strictly between", with the band
    of the set in the place of 0.03 (LOGBOOK.md entry 27, decision 1: "The band of a set is the
    smallest of 0.03, 0.04, 0.05, 0.06, 0.08 at which every null reads 'level' ...").
    Returns (difference, word) for one evaluation; with no near pair (None, "level")."""
    if int(n_near) <= 0:
        return None, "level"
    d = (int(right_form) - int(right_opponent)) / int(n_near)
    if d >= band:
        return d, "ahead"
    if d <= -band:
        return d, "behind"
    return d, "level"


def t3_of_form(words, testable=True, withdrawn=False):
    """Lock section 5 (4.8): "Each T3 word needs all five."  (4.4:) "With no fitted orbit T3
    'could not be tested'".  LOGBOOK.md entry 27, decision 1: "if there is none, the words
    'ahead' and 'behind' are withdrawn for that set" (lock section 11, row S3: "T3 is printed as
    a number with its interval and the highest word is 'size and order'").  Lock section 6
    (PL-62): "No T3 word is formed for such a set in any evaluation, 'level' included: without a
    band 'level' has no definition."  The fragment of the withdrawn words is printed "when a fit
    could be made"; with no fitted orbit the reading is "could not be tested", which is why
    `testable` is read first.
    Returns "ahead", "level", "behind", "not decided", "could not be tested" or "not read"."""
    if not testable:
        return "could not be tested"
    if withdrawn:
        return "not read"
    w = list(words)
    if len(w) != 5:
        raise ValueError("five evaluations are needed")
    return w[0] if all(v == w[0] for v in w) else "not decided"


# ---------------------------------------------------------------------------------------------
# W, C, the control check
# ---------------------------------------------------------------------------------------------
def bar_w(n_pairs, j_pairs, n_orbits_measured, min_orbits=W_MIN_ORBITS):
    """Lock section 5 (4.5): "The bar is decided on whole numbers: with n the (orbit, rung) pairs
    of the measured orbits and j those of them with at least half of the neighbours regular, it
    is met when 10 x j <= n (ST-11; PL-36). ... Words: 'met', 'not met', 'not testable' (fewer
    than 8 such orbits measured)."  Returns (word, share or None)."""
    share = (int(j_pairs) / int(n_pairs)) if int(n_pairs) > 0 else None
    if int(n_orbits_measured) < min_orbits:
        return "not testable", share
    return ("met" if W_BAR_TIMES * int(j_pairs) <= int(n_pairs) else "not met"), share


def w_bins(mu, edges=(1.01, 1.1, 2.0)):
    """Lock section 6: "the four bins of the largest multiplier modulus 'below 1.01', '1.01 to
    1.1', '1.1 to 2' and 'above 2'".  CHOICE (it decides nothing): 1.01 and 1.1 belong to the bin
    that begins with them, as in the development figures of S9 ("1.1 or more"); 2 belongs to
    "1.1 to 2". Returns the bin number 0 to 3 of each value."""
    m = np.asarray(mu, float)
    b = np.zeros(len(m), int)
    b[m >= edges[0]] = 1
    b[m >= edges[1]] = 2
    b[m > edges[2]] = 3
    return b


def bar_c(right_v, right_r, n_near, bar=C_BAR):
    """Lock section 5 (4.1): "C | U4 | share of near pairs right of form V minus that of form R |
    at least +0.03", one quotient of whole numbers. Returns (difference, met) for one evaluation."""
    return quotient_at_least(int(right_v) - int(right_r), n_near, bar)


def control_k(x, five_percent=False, bar=K_BAR):
    """Lock section 5 (4.5): "K ... The statistic is that of bar L1 of round 3: the median of x
    over the deciding orbits with a radius inside the ladder" and (4.1) "abs(median x), each
    form | at most 0.20".  The 5 % rule of 4.8 makes the check count as not met in an
    evaluation. x: the values of `x_and_bounds`["x"] (NaN left out).
    Returns (median, met) for one evaluation; without an x: (NaN, False)."""
    v = np.asarray(x, float)
    v = v[~np.isnan(v)]
    m = median(v)
    if five_percent or math.isnan(m):
        return m, False
    return m, bool(abs(m) <= bar)


# ---------------------------------------------------------------------------------------------
# uninformative
# ---------------------------------------------------------------------------------------------
def uninformative(n_scored, n_deciding, n_technical, limit, t1_evaluation_1=None):
    """Lock section 5 (4.8): "Uninformative (TF 4.5): three conditions, none on a share. For both
    forms: (1) fewer than 40 deciding orbits scored (30 with a quota of 48; K and U4: 20);
    (2) more than 10 % of the deciding orbits are technical failures (a planned neighbour
    without a result when the stage is over). (3) for one form, on N1, N2 or N3: in evaluation 1
    the outcome of 4.2 is 'split' ... Condition 3 is not read on K and U4".

    limit: 40, 30 or 20. t1_evaluation_1: {"R": outcome, "V": outcome} of evaluation 1, or None
    for K and U4. Condition 2 on whole numbers: 10 x technical failures > deciding orbits.
    Returns {"condition_1", "condition_2", "condition_3": {form: bool}, "first": {form: 0, 1, 2
    or 3}} where "first" is the first condition that holds for the form, in the order 1, 2, 3
    (lock section 6, slot {why}), and 0 when none holds."""
    c1 = int(n_scored) < int(limit)
    c2 = 10 * int(n_technical) > int(n_deciding)
    c3 = {f: bool(t1_evaluation_1 is not None and t1_evaluation_1.get(f) == "split") for f in FORMS}
    first = {f: (1 if c1 else 2 if c2 else 3 if c3[f] else 0) for f in FORMS}
    return {"condition_1": c1, "condition_2": c2, "condition_3": c3, "first": first,
            "numbers": {"deciding_scored": int(n_scored), "limit": int(limit), "deciding": int(n_deciding),
                        "technical_failures": int(n_technical)}}


# ---------------------------------------------------------------------------------------------
# words, classes, patterns, mark, combination
# ---------------------------------------------------------------------------------------------
def word_and_class(t1, t2=None, t3=None):
    """Lock section 6, "Word of a form on N1, N2, N3":

        | T1 | T2 | T3 | Word | Class |
        | not decided | | | "size not decided" | out |
        | not met | | | "not met" | X |
        | met | not met | | "size only: order tested and missed" | O- |
        | met | no order bar (s below 0.5, second form not registered), or too few radii inside
          the ladder (4.3) | | "size only: order could not be tested" | O? |
        | met | not decided | | "size only: order not decided" | O? |
        | met | met | behind, level or not decided | "size and order" with that T3 word | O+ |
        | met | met | could not be tested (no fitted orbit; 4.4) | "size and order" with the
          fragment "a fit could not be made" | O+ |
        | met | met | not read: the words of T3 are withdrawn for the set and a fit could be
          made (section 7, S3; PL-62) | "size and order" with the fragment of the withdrawn
          words | O+ |
        | met | met | ahead | "met in full" | O+ |

    "A set that is uninformative for the form or was not run (the gate) has the class 'out'":
    t1 = "uninformative" or "not run" gives (that word, "out").  A set whose words "ahead" and
    "behind" are withdrawn has t3 = "not read": "the highest word is 'size and order'".
    Returns (word, class, t3 word that goes with "size and order" or None)."""
    if t1 in ("uninformative", "not run"):
        return t1, "out", None
    if t1 == "not decided":
        return "size not decided", "out", None
    if t1 == "not met":
        return "not met", "X", None
    if t1 != "met":
        raise ValueError(f"T1 has no outcome {t1!r}")
    if t2 == "not met":
        return "size only: order tested and missed", "O-", None
    if t2 == "could not be tested":
        return "size only: order could not be tested", "O?", None
    if t2 == "not decided":
        return "size only: order not decided", "O?", None
    if t2 != "met":
        raise ValueError(f"T2 has no outcome {t2!r}")
    if t3 == "ahead":
        return "met in full", "O+", None
    if t3 in ("behind", "level", "not decided", "could not be tested", "not read"):
        return "size and order", "O+", t3
    raise ValueError(f"T3 has no outcome {t3!r}")


def has_level(cls):
    """Lock section 6 (PL-44): "A set has a level for a form when its class for that form is X,
    O-, O? or O+, that is, when it is not 'out'."""
    if cls not in CLASSES:
        raise ValueError(f"no class {cls!r}")
    return cls != "out"


def pattern_of(class_n1, class_n2):
    """Lock section 6, "Patterns of a form over the not-seen sets N1 and N2":
        A, order on both                  | both O+
        B, size on both, order missed     | T1 met on both; at least one O-
        C, size on both, order not settled| T1 met on both; no O-; at least one O?
        D, no transfer                    | both X
        E, mixed                          | both have a level; none of A to D
        F, one set                        | exactly one has a level
        G, nothing decided                | neither has a level
    T1 is met exactly in the classes O-, O? and O+. Returns the letter."""
    c = (class_n1, class_n2)
    lev = [has_level(v) for v in c]
    if not any(lev):
        return "G"
    if sum(lev) == 1:
        return "F"
    if c == ("O+", "O+"):
        return "A"
    size_both = all(v in ("O-", "O?", "O+") for v in c)
    if size_both and "O-" in c:
        return "B"
    if size_both and "O?" in c:
        return "C"
    if c == ("X", "X"):
        return "D"
    return "E"


def mark_of(classes, excused):
    """Lock section 6, "The mark for transfer": "A set is excused only when (i) it was not run
    because the horseshoe gate failed, or (ii) it is uninformative by condition 1 or 2 of 4.8.
    ... A form reaches the mark when it has class O+ on every not-seen set that is not excused,
    and at least one is not excused: pattern A, or pattern F with O+ when the other set is
    excused."
    classes, excused: {"N1": ..., "N2": ...}. Returns {"reached", "sets", "one_family_only"}."""
    counted = [s for s in ("N1", "N2") if not excused[s]]
    reached = bool(counted) and all(classes[s] == "O+" for s in counted)
    return {"reached": reached, "sets": counted if reached else [], "sets_not_excused": counted,
            "one_family_only": bool(reached and len(counted) == 1)}


def combination_of(reached_r, reached_v):
    """Lock section 2: "Which form the campaign names at the end, fixed now (E25-2): if exactly
    one form reaches the mark for transfer (section 6), that form; if both, form V; if neither,
    none."  Lock section 6, "The four combinations": both, V only, R only, neither.
    Returns (case, named rule: "V", "R" or "none")."""
    if reached_r and reached_v:
        return "both", "V"
    if reached_v:
        return "V only", "V"
    if reached_r:
        return "R only", "R"
    return "neither", "none"


# ---------------------------------------------------------------------------------------------
# the five evaluations
# ---------------------------------------------------------------------------------------------
def evaluation_radii(p_library, p_second, p_cloud2, cloud2_missing, t_own):
    """Lock section 5 (4.8): "Five evaluations (E25-5). Every bar that reads a predicted radius is
    evaluated with: (1) the sealed library radii, seed 1; (2) the sealed radii of the second
    code, which follows the text with seed 1 (MD-7); (3) library radii times 1 - T_own; (4) times
    1 + T_own" ... "(5) the sealed library radii of the seed-2 cloud." ... "If the seed-2 cloud
    gives no value for an orbit" ... "evaluation 5 uses the seed-1 radius of that orbit, and the
    orbit is flagged and counted (PL-13)."  "T_own (a code with its own directions): the larger of
    1 % and the largest such difference, rounded up to the next 0.01 %. Evaluations 3 and 4 use
    1 - T_own and 1 + T_own."  A T_own below 1 % is not a value that this rule can give and is
    refused. A missing radius is NaN: an abstention in that evaluation (INTERFACE.md 9.7 for
    evaluation 2). Returns the list of five (O,) arrays."""
    t = float(t_own)
    if not 0.01 <= t < 1.0:
        raise ValueError(f"T_own = {t!r} is not a value that the rule of the tolerances can give (at least 1 %)")
    p1 = np.asarray(p_library, float)
    p2 = np.asarray(p_second, float)
    p5 = np.asarray(p_cloud2, float).copy()
    miss = np.asarray(cloud2_missing, float) == 1
    p5[miss] = p1[miss]
    return [p1, p2, p1 * (1.0 - t), p1 * (1.0 + t), p5]


# ---------------------------------------------------------------------------------------------
# one set: T1, T2, T3 of the forms over the five evaluations
# ---------------------------------------------------------------------------------------------
class Curves:
    """The share curves of the scored orbits of one set: rungs (R,) increasing, share (O, R).
    Holds rho_50 with its code, the near pairs, the answers "share at least 1/2", and the table
    of C0. Nothing here depends on a predicted radius."""

    def __init__(self, rungs, share):
        self.rungs = np.asarray(rungs, float)
        self.share = np.asarray(share, float).reshape(-1, len(self.rungs))
        if not np.all(np.diff(self.rungs) > 0):
            raise ValueError("the rungs must increase")
        if np.isnan(self.share).any():
            raise ValueError("a scored orbit has a rung without a share")
        self.n = self.share.shape[0]
        rc = [rho50_coded(self.rungs, s) for s in self.share]
        self.rho50 = np.array([v for v, _ in rc], float)
        self.code = np.array([c for _, c in rc], int)
        self.yes = self.share >= LEVEL
        self.near = near_pairs(self.rungs, self.rho50) if self.n else np.zeros((0, len(self.rungs)), bool)
        self.n_near = self.near.sum(axis=1).astype(np.int64)
        self.c0_table = c0_table(self.rungs, self.yes, self.near) if self.n else np.zeros((0, len(self.rungs) + 1), np.int64)

    def right(self, radius):
        return pairs_right(self.rungs, self.yes, self.near, radius)

    def subset(self, mask):
        return Curves(self.rungs, self.share[np.asarray(mask, bool)])


def form_bars(curves, radii5, *, opponent=None, band=None, withdrawn=False, n_failed_predictions=0,
              read_t3=True):
    """T1, T2 and T3 of one form on the scored orbits of one set, over the five evaluations.

    curves: `Curves` of the deciding scored orbits; radii5: the five (O,) arrays of
    `evaluation_radii`; opponent: the output of `set_opponent` (or None when T3 is not read).
    Returns a dict with the blocks "T1", "T2", "T3" and "word", "class" by `word_and_class`
    (conditions 1 and 2 of 4.8 are applied by the caller: they concern both forms)."""
    lowest, top = float(curves.rungs[0]), float(curves.rungs[-1])
    n = curves.n
    n_near = int(curves.n_near.sum())
    spread = spread_s(curves.rho50, curves.code)
    c0 = c0_cut(curves.rungs, curves.yes, curves.near) if n else {"cut": None, "index": None, "right": 0}
    T1e, T2e, T3e, hw = [], [], [], []
    for p in radii5:
        ok = has_radius(p)
        five, num, den = five_percent_rule(int((~ok).sum()), n, n_failed_predictions)
        xb = x_and_bounds(curves.rho50, curves.code, p, lowest, top)
        m_low, m_high = t1_medians(xb)
        xin = xb["x"][~np.isnan(xb["x"])]
        T1e.append({"m_low": m_low, "m_high": m_high, "n_x": int(len(xin)), "median_x_inside": median(xin),
                    "half_width_x": half_range(xin),
                    "censored_below": int((ok & (curves.code == -1)).sum()), "censored_above": int((ok & (curves.code == 1)).sum()),
                    "without_a_finite_radius": num, "five_percent_denominator": den, "five_percent_rule": bool(five),
                    "outcome": t1_outcome(m_low, m_high, five)})
        rf = int(curves.right(p).sum())
        d2, met2 = t2_first_form(rf, c0["right"], n_near)
        enters = ok & (curves.code == 0)
        w = half_range(np.log10(curves.rho50[enters])) if enters.any() else float("nan")
        hw.append(w)
        T2e.append({"right_form": rf, "right_C0": int(c0["right"]), "near_pairs": n_near, "difference": d2, "met": met2,
                    "half_width_log10_rho50_over_x": w,
                    "half_width_ratio": (T1e[-1]["half_width_x"] / w) if (w == w and w > 0 and len(xin)) else None})
        if opponent is not None and read_t3:
            if withdrawn or band is None:
                d3, w3 = ((rf - opponent["right"]) / n_near if n_near else None), None
            else:
                d3, w3 = t3_word(rf, opponent["right"], n_near, band)
            T3e.append({"right_form": rf, "right_opponent": int(opponent["right"]), "near_pairs": n_near, "difference": d3, "word": w3})
    t1 = t1_of_form([e["outcome"] for e in T1e])
    testable, reason = t2_testable(spread, hw)
    if not testable:
        t2 = "could not be tested"
        first_bad = next((i for i, w in enumerate(hw) if w is None or math.isnan(w) or w == 0), 0)
    else:
        t2 = decide_over_five([e["met"] for e in T2e])
        first_bad = None
    t3 = None
    T3 = None
    if opponent is not None and read_t3:
        t3 = t3_of_form([e["word"] for e in T3e], testable=opponent["testable"], withdrawn=bool(withdrawn or band is None))
        d = [e["difference"] for e in T3e if e["difference"] is not None]
        T3 = {"evaluations": T3e, "word": t3, "band": band, "words_withdrawn": bool(withdrawn),
              "lowest": min(d) if d else None, "highest": max(d) if d else None}
    m1 = T1e[0]
    side = None
    if not m1["five_percent_rule"] and not math.isnan(m1["m_low"]) and not math.isnan(m1["m_high"]):
        side = "strict" if m1["m_low"] > 0 else "generous" if m1["m_high"] < 0 else None
    factor = None
    if side is not None:
        factor = 10.0 ** min(abs(m1["m_low"]), abs(m1["m_high"]))
    d2s = [e["difference"] for e in T2e if e["difference"] is not None]
    out = {
        "T1": {"evaluations": T1e, "word": t1, "side": side, "factor": factor,
               "factor_is_a_lower_limit": bool(side is not None and m1["m_low"] != m1["m_high"]),
               "censored_deciding_radii": int((curves.code != 0).sum())},
        "T2": {"read": "first form" if testable else "none", "evaluations": T2e, "word": t2, "reason": reason,
               "evaluation_of_the_reason": first_bad, "spread": spread["s"], "n_inside": spread["n_inside"],
               "lowest": min(d2s) if d2s else None, "highest": max(d2s) if d2s else None,
               "within_0.03_of_the_bar": bool(testable and t2_clause_window(T2e[0]["right_form"], T2e[0]["right_C0"], n_near)),
               "half_width_ratio": T2e[0]["half_width_ratio"]},
        "T3": T3,
    }
    if t1 == "uninformative":
        out["word"], out["class"], out["t3_with_the_word"] = "uninformative", "out", None
    elif t3 is None and t1 == "met" and t2 == "met":
        out["word"], out["class"], out["t3_with_the_word"] = None, None, None      # T3 is not read on this set
    else:
        out["word"], out["class"], out["t3_with_the_word"] = word_and_class(t1, t2, t3)
    return out


def set_opponent(curves, opp):
    """The opponent of T3 on a set: the predictions of `t3_opponents`, the near pairs right of
    rule Q and rule N, the choice of `choose_opponent`, and whether T3 can be tested.

    Lock section 5 (4.4): "With no fitted orbit T3 'could not be tested'".  CHOICE: T3 can be
    tested when every scored orbit has at least one fitted orbit, that is, when at least two
    deciding scored orbits have a radius inside the ladder; with one such orbit that orbit itself
    has no fitted orbit, and T3 "could not be tested" (the harder reading)."""
    kq = curves.right(opp["Q"])
    kn = curves.right(opp["N"])
    which = choose_opponent(kq.sum(), kn.sum())
    return {"chosen": which, "right_Q": int(kq.sum()), "right_N": int(kn.sum()),
            "right": int(kq.sum() if which == "Q" else kn.sum()),
            "per_orbit": kq if which == "Q" else kn, "per_orbit_Q": kq, "per_orbit_N": kn,
            "orbits_where_Q_took_N": int(opp["q_took_n"].sum()),
            "fitted_orbits_min": int(opp["n_fitted"].min()) if curves.n else 0,
            "fitted_orbits_max": int(opp["n_fitted"].max()) if curves.n else 0,
            "radii_inside_the_ladder": int((curves.code == 0).sum()),
            "testable": bool(curves.n > 0 and opp["n_fitted"].min() >= 1)}


# ---------------------------------------------------------------------------------------------
# resamples (PROTOCOL_ROUND3.md 7.5; copies of the frozen round-3 functions)
# ---------------------------------------------------------------------------------------------
def mass_cells(u, v, ids, g=4):
    """PROTOCOL_ROUND3.md 7.5: "the in-scope orbits are sorted by one coordinate (ties by id) and
    cut into 4 bands of equal count; inside a band they are sorted by a second coordinate and cut
    into 4 cells ... Bands and cells of unequal count are cut by whole-number division (orbit
    number i of n, counted from 0, goes to band (4 i) div n)."  Copy of r3_analyse.mass_cells."""
    u, v = np.asarray(u, float), np.asarray(v, float)
    ids = np.asarray([str(s) for s in ids])
    n = len(u)
    cell = np.zeros(n, int)
    o = np.lexsort((ids, u))
    band = np.empty(n, int)
    band[o] = (np.arange(n) * g) // n
    for b in range(g):
        mem = np.flatnonzero(band == b)
        oo = mem[np.lexsort((ids[mem], v[mem]))]
        cell[oo] = b * g + (np.arange(len(oo)) * g) // max(len(oo), 1)
    return cell


def weights_orbits(rng, n_members, n_boot):
    """(B, n) whole-number weights: the members resampled with replacement (the draws of
    r3_analyse.weights_orbits: one call rng.integers(0, n, size=(B, n)))."""
    W = np.zeros((n_boot, n_members))
    if n_members == 0:
        return W
    draw = rng.integers(0, n_members, size=(n_boot, n_members))
    for b in range(n_boot):
        W[b] = np.bincount(draw[b], minlength=n_members)
    return W


def weights_cells(rng, cells, n_boot):
    """(B, n) weights of the block bootstrap: "the block bootstrap draws 16 cells with
    replacement", as many as there are, and a drawn cell brings all its members."""
    cells = np.asarray(cells, int)
    labels = np.unique(cells)
    draw = rng.integers(0, len(labels), size=(n_boot, len(labels)))
    onehot = np.stack([(cells == lab).astype(float) for lab in labels], axis=0)
    W = np.zeros((n_boot, len(cells)))
    for b in range(n_boot):
        W[b] = np.bincount(draw[b], minlength=len(labels)) @ onehot
    return W


def weighted_median_low_high(xb, W):
    """The low and the high median of 4.2 in every resample (rows of W). Infinite results stand
    as +-inf."""
    out = []
    for key in ("low", "high"):
        v = np.where(xb["enters"], np.clip(np.nan_to_num(xb[key], nan=0.0, posinf=BIG, neginf=-BIG), -BIG, BIG), 0.0)
        o = np.argsort(v, kind="stable")
        w = (np.atleast_2d(W) * xb["enters"])[:, o]
        out.append(unbig(expanded_percentile(v[o], w, 50.0)))
    return out[0], out[1]


def resampled_statistics(curves, radius, W, opponent=None):
    """The statistics of one form (one evaluation) in every resample of the scored orbits: the
    share of near pairs right, the difference to C0 (the cut is refitted inside every resample,
    PROTOCOL_ROUND3.md 7.5), the difference to the opponent, the low and the high median of x.

    CHOICE (intervals decide nothing): inside a resample the predictions of rule Q and rule N
    for an orbit are those of the full set (fitted without the scored orbit); which of the two is
    the opponent is chosen again inside every resample, rule Q on a tie."""
    W = np.atleast_2d(np.asarray(W, float))
    k = curves.right(radius).astype(float)
    n = W @ curves.n_near.astype(float)
    with np.errstate(divide="ignore", invalid="ignore"):
        out = {"share_right": (W @ k) / n,
               "difference_to_C0": ((W @ k) - (W @ curves.c0_table.astype(float)).max(axis=1)) / n}
        if opponent is not None:
            opp = np.maximum(W @ opponent["per_orbit_Q"].astype(float), W @ opponent["per_orbit_N"].astype(float))
            out["difference_to_the_opponent"] = ((W @ k) - opp) / n
    xb = x_and_bounds(curves.rho50, curves.code, radius, float(curves.rungs[0]), float(curves.rungs[-1]))
    out["m_low"], out["m_high"] = weighted_median_low_high(xb, W)
    return out


# ---------------------------------------------------------------------------------------------
# the horizon part (lock section 7; LOGBOOK.md entry 27, decision 4)
# ---------------------------------------------------------------------------------------------
def horizon_scored(planned, complete_long):
    """Lock section 7, "Scored orbit (E27-4; PL-52)": "An orbit of a horizon list is scored when
    it has a plan and every planned long run has a result." ... "At 2,000 periods it lies inside
    them, because the plan holds the crossing pair."  And: "an orbit whose rho_50 at 2,000
    periods is censored gets no plan and no long run, and counts as planned and not scored in
    condition (a) below"."""
    return bool(planned) and bool(complete_long)


def horizon_change(rho_2000, later, lowest_planned, top_planned):
    """The change of one scored orbit that enters H1, by LOGBOOK.md entry 27, decision 4: "an
    orbit whose radius at 8,000 or 32,000 periods lies below its lowest planned rung enters H1
    with log10(lowest planned rung / radius at 2,000 periods), an upper bound of its change,
    counted as 'smaller'; one above its top planned rung enters with the corresponding lower
    bound, counted as 'larger'".

    Lock section 7, readings (i) and (ii) of PL-52: "(i) For N2 and N3 the two horizons read for
    this are 8,000 and 32,000 periods; for N1, whose long runs end at 8,000 periods, the one
    horizon 8,000. (ii) An orbit that lies below its lowest planned rung at one of the horizons
    read enters as a bound below, also when it lies inside or above its planned rungs at the
    other. Otherwise an orbit that lies above its top planned rung at one of them enters as a
    bound above. Every other scored orbit enters with its change log10(rho_50 at 32,000 /
    rho_50 at 2,000) (N1: at 8,000)."

    later: [(rho_50, code), ...] at the horizons read, the last horizon last; the codes are those
    of rho_50 read on the planned rungs alone (-1 below the lowest, +1 above the top).
    Returns (value, kind) with kind "value", "bound_below" or "bound_above"."""
    codes = [int(c) for _, c in later]
    if any(c == -1 for c in codes):
        return math.log10(lowest_planned / rho_2000), "bound_below"
    if any(c == 1 for c in codes):
        return math.log10(top_planned / rho_2000), "bound_above"
    return math.log10(later[-1][0] / rho_2000), "value"


def median_with_bounds(values, kinds):
    """Lock section 7, readings (iii) and (vi), the second as widened by PL-61: "(iii) In the
    median M, and in the medians per set and per band, an orbit that enters as a bound enters
    with its bound as its change." ... "(vi) Let L be the lower and U the higher of the two
    middle values of a median (L = U = the middle value of an odd count)." "an orbit that enters
    below has a bound that is not smaller than L." ... "an orbit that enters above has a bound
    that is not larger than U, so that the median is a lower bound." "When 'below' holds and
    'above' does not, the median is printed as 'at most {M}'" ... "When 'above' holds and 'below'
    does not, it is printed as 'at least {M}' and the limit is read on its value." "When both
    hold, the median is bounded on neither side".

    The comparisons are those of the text, in double precision: bound >= L for "below" and
    bound <= U for "above". A bound equal to a middle value therefore counts, as it did under
    the first wording of this reading.
    Returns (M, words) with words None, "at most", "at least" or "neither side"; (NaN, None)
    for no orbit."""
    v = np.asarray(values, float)
    k = list(kinds)
    n = len(v)
    if n == 0:
        return float("nan"), None
    srt = np.sort(v)
    lower_middle, higher_middle = float(srt[(n - 1) // 2]), float(srt[n // 2])
    below = any(kd == "bound_below" and float(x) >= lower_middle for x, kd in zip(v, k))
    above = any(kd == "bound_above" and float(x) <= higher_middle for x, kd in zip(v, k))
    words = "neither side" if (below and above) else "at most" if below else "at least" if above else None
    return median(v), words


def h1(values, kinds, bar=H1_BAR):
    """Lock section 7: "H1, size | M = median, over the scored orbits of the families that enter,
    of the change from 2,000 to 32,000 periods: log10(rho_50 at 32,000 / rho_50 at 2,000), or the
    bound of an orbit that left its planned rungs (E27-4; readings i to vi above) | bar: M at
    least -0.05 dex; chooses between two sentences; a median that rests on a bound below reads
    'beyond' (reading vi)".  ("A loss can then not leave the statistic by being large.")

    Readings (iv) to (vi) of PL-52: "(iv) In the counts of the sentence an orbit that enters as
    a bound below is 'smaller' and one that enters as a bound above is 'larger', whatever the
    size of the bound; every other orbit is counted by the sign of its change. (v) In the share
    {p} an orbit that enters as a bound counts as changed by more than 0.10 dex, whatever the
    size of its bound; every other orbit counts when the absolute value of its change is above
    0.10."  From (vi): "for M of H1 the sentence reads 'beyond the registered limit' whatever
    the value" (said of a median that is only an upper bound and of one that the bounds limit
    on neither side; PL-61) and "The limit is read in double precision: 'inside' when M >= -0.05."
    Returns the dict of the slots; M is NaN and "met" None with no scored orbit."""
    v = np.asarray(values, float)
    k = list(kinds)
    n = len(v)
    smaller = int(sum(1 for x, kd in zip(v, k) if kd == "bound_below" or (kd == "value" and x < 0)))
    larger = int(sum(1 for x, kd in zip(v, k) if kd == "bound_above" or (kd == "value" and x > 0)))
    M, words = median_with_bounds(v, k)
    changed = int(sum(1 for x, kd in zip(v, k) if kd != "value" or abs(x) > 0.10))
    met = None if n == 0 else (False if words in ("at most", "neither side") else bool(M >= bar))
    return {"n": n, "smaller": smaller, "equal": n - smaller - larger, "larger": larger,
            "M": M, "M_words": words, "factor": (10.0 ** M) if n else None, "met": met,
            "changed_by_more_than_0.10_dex": changed,
            "entered_with_a_bound_below": int(sum(1 for kd in k if kd == "bound_below")),
            "entered_with_a_bound_above": int(sum(1 for kd in k if kd == "bound_above"))}


def h2(first_step, second_step, rng=None, n_boot=10000, min_first=H2_MIN_FIRST_LOSSES):
    """Lock section 7: "H2, trend | q = net neighbours lost from 8,000 to 32,000 periods divided by
    net neighbours lost from 2,000 to 8,000, pooled over the planned rungs of the scored orbits
    of the families that enter. An orbit that enters H1 as a bound is a scored orbit, and its
    planned neighbours are counted like those of any other; what it lost below its lowest
    planned rung was not run and is in no count (PL-52). Read when the first step has at least
    30 net losses. Interval (ST-10; PL-35): 10,000 resamples, with replacement, of the scored orbits of
    the families that enter, pooled; seed fixed by the protocol; the 2.5th and 97.5th percentile
    (numpy's default); a resample whose first step has a net loss of 0 or less counts as q = plus
    infinity | 'shrinking' (upper end below 1); 'not shrinking' (lower end 1 or more); 'not
    decided'."

    first_step, second_step: per scored orbit the net number of regular neighbours lost on its
    planned rungs (regular at the earlier horizon and not at the later, minus the reverse).
    rng: the generator of the registered stream; one call rng.integers(0, n, size=(n_boot, n)).
    Returns {"N1", "N2" (the two counts), "read", "q", "interval", "word"}; word "not read" with
    fewer than 30 net losses in the first step."""
    a = np.asarray(first_step, float)
    b = np.asarray(second_step, float)
    n1, n2 = int(a.sum()), int(b.sum())
    out = {"N1": n1, "N2": n2, "orbits": int(len(a)), "read": bool(n1 >= min_first), "q": None, "interval": [None, None],
           "word": "not read", "n_boot": int(n_boot)}
    if not out["read"]:
        return out
    out["q"] = n2 / n1
    draw = rng.integers(0, len(a), size=(n_boot, len(a)))
    s1, s2 = a[draw].sum(axis=1), b[draw].sum(axis=1)
    with np.errstate(divide="ignore", invalid="ignore"):
        q = np.where(s1 > 0, s2 / np.where(s1 > 0, s1, 1.0), np.inf)
    lo, hi = percentile_interval(q)
    out["interval"] = [lo, hi]
    out["resamples_with_a_first_step_of_0_or_less"] = int((s1 <= 0).sum())
    if hi is not None and hi < 1:
        out["word"] = "shrinking"
    elif lo is not None and lo >= 1:
        out["word"] = "not shrinking"
    else:
        out["word"] = "not decided"
    return out


def h3(regular_2000, regular_final, rho, rho50_2000):
    """Lock section 7: "H3, inner region | of the neighbours on planned rungs of at most 0.5 x
    rho_50 that are regular at 2,000 periods, the number not regular at 32,000; rho_50 is the
    radius at 2,000 periods; over the scored orbits of the families that enter, those that enter
    H1 as a bound included (PL-52) | counts".  Arrays over the neighbours of
    the planned rungs of the scored orbits: the two labels, the distance of the rung and rho_50
    of the orbit at 2,000 periods. Returns (n, k)."""
    inner = np.asarray(rho, float) <= 0.5 * np.asarray(rho50_2000, float)
    r0 = np.asarray(regular_2000, float) == 1
    r1 = np.asarray(regular_final, float) == 1
    return int((inner & r0).sum()), int((inner & r0 & ~r1).sum())


def horizon_conditions(planned, scored, L, E, R, C, d):
    """Lock section 7: "A family is left out of H1 to H4, and named, when one of four conditions
    holds, each read on whole numbers: (a) 4 x scored < 3 x planned, the orbits of its horizon
    list; an orbit that leaves its planned rungs is scored (E27-4), so that the orbits which
    count against (a) are those without a plan (a radius censored at 2,000 periods) and those
    with a planned long run without a result (PL-52); (b) 20 x E > L, with L the neighbours on the planned rungs of the planned orbits of
    the family that are regular at 2,000 periods and not regular at 32,000 (N1: 8,000), and E
    those of them that miss the energy condition of label v2 at that horizon, whatever else
    they miss; with L = 0 the condition does not hold; (c) 50 x C > R, with R the long runs
    re-checked at tolerance 1e-15 and C those whose label at 32,000 periods (N1: 8,000) changes;
    (d) a neighbour of a long run has a label at 2,000 periods that differs from that of the
    main run."  Returns the letters that hold, e.g. "ac", and "" when the family enters."""
    letters = ""
    if 4 * int(scored) < 3 * int(planned):
        letters += "a"
    if int(L) > 0 and 20 * int(E) > int(L):
        letters += "b"
    if 50 * int(C) > int(R):
        letters += "c"
    if int(d) > 0:
        letters += "d"
    return letters


def spearman(a, b):
    """Rank correlation, equal values at their mean rank (no bar reads it). None when it has no
    value."""
    def rank(v):
        v = np.asarray(v, float)
        o = np.argsort(v, kind="stable")
        r = np.empty(len(v))
        r[o] = np.arange(len(v), dtype=float)
        for val in np.unique(v):
            m = v == val
            r[m] = r[m].mean()
        return r
    a, b = np.asarray(a, float), np.asarray(b, float)
    if len(a) < 3:
        return None
    ra, rb = rank(a), rank(b)
    if ra.std() == 0 or rb.std() == 0:
        return None
    return float(np.corrcoef(ra, rb)[0, 1])
