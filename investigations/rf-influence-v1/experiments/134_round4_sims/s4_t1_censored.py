"""Round 4, simulation S4: the size bar T1 with censored radii entered as bounds, on made-up tables.

STATUS: DEVELOPMENT PHASE of round 4 (27 December 2026); written by an AI research agent (task
label `simulations`). MADE-UP TABLES ONLY: no orbit was measured, no file of a development set
or of a round-4 family is read.

PREPILOT_LOCK_ROUND4.md, section 11, row S4: "T1 with censored radii as bounds on made-up tables
with 10, 30, 50 % censored | T1 | that 4.2 gives its three outcomes | a fault of the code is
repaired; no value".  Section 5 (4.2): in one evaluation the outcome is "met" when the low and
the high median both lie within 0.25 of zero, "not met" when both lie outside on one side, and
"split" otherwise; over the five evaluations T1 of a form is met, not met, uninformative
(evaluation 1 split) or not decided.

What is run. A made-up set has 64 or 48 orbits on a ladder of 13 rungs, four to a decade, from
1e-4 to 1e-1. A stated share of the orbits (10, 30, 50 %) has its radius outside the ladder:
all of them above, all below, or half and half. The predicted radius of an orbit is its true
radius divided by 10^(offset + noise), noise normal with standard deviation 0.20 dex; the offset
runs from -0.60 to +0.60 dex. The share at a rung falls linearly in log10 from 1 to 0 over half
a decade around the true radius. The five evaluations are: the radius; the radius times
(1 + 3e-6 u), u normal (a second code); times 1 - T_own and 1 + T_own; times (1 + 0.003 u) (a
second cloud).

The pipeline's functions (r4_stats.Curves, x_and_bounds, t1_medians, t1_outcome, form_bars) give
the outcome. A second route, written here without those functions (numpy.median on arrays in
which a bound is replaced by a far value), gives the two medians and the outcome again, and
random completions of the censored radii check what the three outcomes mean:
  met       every completion has a median within 0.25 of zero
  not met   every completion has a median outside 0.25, on one side
  split     the lowest completion (orbits censored below far down, orbits censored above at
            their bound) and the highest completion (orbits censored below at their bound,
            orbits censored above far up) do not read alike
A completion gives each orbit censored above an x at or above its bound and each orbit censored
below an x at or below its bound.

Run (about 1 minute, one process):
  PYTHONDONTWRITEBYTECODE=1 .env/bin/python -B experiments/134_round4_sims/s4_t1_censored.py
"""
import argparse
import json
import sys
import time
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import sims_common as C  # noqa: E402

SEED = [20270104, 134, 4]
N_TABLES = 400
SHARES = (0.10, 0.30, 0.50)
SIDES = ("above", "below", "both")
OFFSETS = (-0.60, -0.40, -0.30, -0.25, -0.20, -0.10, 0.0, 0.10, 0.20, 0.25, 0.30, 0.40, 0.60)
SIZES = (64, 48)
RUNGS = 10.0 ** (np.arange(13) / 4.0 - 4.0)
BAR = 0.25
FAR = 1e6
N_COMPLETIONS = 40


def made_up_set(rng, n, share, side, offset):
    """True radii (n_cens of them outside the ladder), share curves and the predicted radii."""
    n_cens = int(round(share * n))
    lo, hi = np.log10(RUNGS[0]), np.log10(RUNGS[-1])
    lr = rng.uniform(lo + 0.05, hi - 0.05, n)
    which = rng.permutation(n)[:n_cens]
    if side == "above":
        up = which
    elif side == "below":
        up = which[:0]
    else:
        up = which[: n_cens // 2]
    down = np.setdiff1d(which, up)
    lr[up] = hi + rng.uniform(0.3, 1.0, len(up))
    lr[down] = lo - rng.uniform(0.3, 1.0, len(down))
    share_curve = np.clip(0.5 - 2.0 * (np.log10(RUNGS)[None, :] - lr[:, None]), 0.0, 1.0)
    p = 10.0 ** (lr - offset - rng.normal(0.0, 0.20, n))
    u = rng.normal(0.0, 1.0, (2, n))
    radii5 = [p, p * (1 + 3e-6 * u[0]), p * (1 - C.T_OWN), p * (1 + C.T_OWN), p * (1 + 0.003 * u[1])]
    return share_curve, radii5, n_cens


def reference(rho50, code, p, rng):
    """The second route: medians, outcome and completions without the pipeline's functions."""
    inside, above, below = code == 0, code == 1, code == -1
    x = np.where(inside, np.log10(rho50 / p), 0.0)
    b_up = np.log10(RUNGS[-1] / p)        # x of an orbit censored above is at least this
    b_dn = np.log10(RUNGS[0] / p)         # x of an orbit censored below is at most this
    low = np.where(inside, x, np.where(above, b_up, -FAR))
    high = np.where(inside, x, np.where(above, FAR, b_dn))
    m_low, m_high = float(np.median(low)), float(np.median(high))
    if abs(m_low) <= BAR and abs(m_high) <= BAR:
        outcome = "met"
    elif (m_low > BAR and m_high > BAR) or (m_low < -BAR and m_high < -BAR):
        outcome = "not met"
    else:
        outcome = "split"

    def reading(m):
        return "inside" if abs(m) <= BAR else ("above" if m > 0 else "below")

    at_bound = float(np.median(np.where(inside, x, np.where(above, b_up, b_dn))))
    comp = []
    for _ in range(N_COMPLETIONS):
        e = rng.exponential(0.5, len(x))
        comp.append(float(np.median(np.where(inside, x, np.where(above, b_up + e, b_dn - e)))))
    comp = np.array(comp + [at_bound])
    between = bool(np.all(comp >= m_low - 1e-12) and np.all(comp <= m_high + 1e-12))
    if outcome == "met":
        means = bool(np.all(np.abs(comp) <= BAR))
    elif outcome == "not met":
        means = bool(np.all(comp > BAR) or np.all(comp < -BAR))
    else:
        # the low and the high median are the lowest and the highest completion; "split" says they do not read alike
        means = reading(m_low) != reading(m_high)
    return m_low, m_high, outcome, between, means


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(C.OUT / "S4"))
    ap.add_argument("--tables", type=int, default=N_TABLES)
    a = ap.parse_args()
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    st = C.stats()
    t0 = time.time()
    cells, faults = [], []
    totals = {"tables": 0, "outcome_equal": 0, "medians_equal": 0, "completions_between_the_medians": 0, "outcome_means_what_4.2_says": 0,
              "censored_count_as_made": 0}
    for n in SIZES:
        for si, share in enumerate(SHARES):
            for di, side in enumerate(SIDES):
                for oi, offset in enumerate(OFFSETS):
                    rng = np.random.default_rng(SEED + [n, si, di, oi])
                    c1 = {"met": 0, "not met": 0, "split": 0}
                    c5 = {"met": 0, "not met": 0, "uninformative": 0, "not decided": 0}
                    for t in range(a.tables):
                        share_curve, radii5, n_cens = made_up_set(rng, n, share, side, offset)
                        cv = st.Curves(RUNGS, share_curve)
                        xb = st.x_and_bounds(cv.rho50, cv.code, radii5[0], float(RUNGS[0]), float(RUNGS[-1]))
                        m_low, m_high = st.t1_medians(xb)
                        o1 = st.t1_outcome(m_low, m_high)
                        fb = st.form_bars(cv, radii5)
                        r_low, r_high, r_out, between, means = reference(cv.rho50, cv.code, radii5[0], rng)
                        # a median of the second route that holds a far value (1e6, or the mean of 1e6 and a
                        # value of an orbit) stands for an infinite median: "The median of an even count is the
                        # mean of the two middle values and is infinite when one of them is" (lock section 5, 4.1)
                        same_med = ((np.isinf(m_low) and r_low <= -FAR / 4) or abs(m_low - r_low) < 1e-12) and \
                                   ((np.isinf(m_high) and r_high >= FAR / 4) or abs(m_high - r_high) < 1e-12)
                        ok = {"outcome_equal": o1 == r_out and fb["T1"]["evaluations"][0]["outcome"] == r_out,
                              "medians_equal": bool(same_med), "completions_between_the_medians": between,
                              "outcome_means_what_4.2_says": means, "censored_count_as_made": int((cv.code != 0).sum()) == n_cens}
                        totals["tables"] += 1
                        for k, v in ok.items():
                            totals[k] += bool(v)
                        if not all(ok.values()) and len(faults) < 20:
                            faults.append({"orbits": n, "share": share, "side": side, "offset": offset, "table": t, "checks": {k: bool(v) for k, v in ok.items()},
                                           "pipeline": [m_low, m_high, o1], "second_route": [r_low, r_high, r_out]})
                        c1[o1] += 1
                        c5[fb["T1"]["word"]] += 1
                    cells.append({"orbits": n, "share_censored": share, "side": side, "offset": offset, "tables": a.tables,
                                  "evaluation_1": c1, "five_evaluations": c5})
    wall = time.time() - t0
    seen = {w: sum(c["evaluation_1"][w] for c in cells) for w in ("met", "not met", "split")}
    seen5 = {w: sum(c["five_evaluations"][w] for c in cells) for w in ("met", "not met", "uninformative", "not decided")}
    by_share = {str(s): {w: sum(c["evaluation_1"][w] for c in cells if c["share_censored"] == s) for w in ("met", "not met", "split")} for s in SHARES}
    all_ok = all(totals[k] == totals["tables"] for k in totals if k != "tables")
    three = all(all(v > 0 for v in by_share[str(s)].values()) for s in SHARES)
    js = {"simulation": "S4", "made_up_tables": True, "no_orbit_was_measured": True, "tables_per_cell": a.tables, "checks": totals,
          "every_check_held_on_every_table": all_ok, "each_outcome_seen_at_each_share_censored": three,
          "outcomes_evaluation_1": seen, "outcomes_five_evaluations": seen5, "outcomes_evaluation_1_by_share_censored": by_share,
          "first_faults": faults, "cells": cells, "consequence": "a fault of the code is repaired; no value (lock section 11, row S4)",
          "fault_found": not (all_ok and three)}
    (out / "s4_summary.json").write_text(json.dumps(js, indent=1) + "\n")

    def cell(n, share, side, offset):
        c = next(c for c in cells if c["orbits"] == n and c["share_censored"] == share and c["side"] == side and c["offset"] == offset)
        return "/".join(str(c["evaluation_1"][w]) for w in ("met", "not met", "split"))

    md = ["# Simulation S4: T1 with censored radii as bounds, on made-up tables", "",
          "Written by `experiments/134_round4_sims/s4_t1_censored.py`. **Made-up tables; no orbit was measured.**", "",
          f"{totals['tables']:,} made-up sets ({a.tables} per cell; 64 and 48 orbits; 10, 30 and 50 % of the radii outside the ladder, above, below, or half and half; "
          "13 offsets of the predicted radius from -0.60 to +0.60 dex).", "",
          "## Checks of the pipeline's functions against a second route", "",
          C.table(["Check", "Held on", "of"],
                  [["the outcome of evaluation 1 (t1_outcome, and form_bars) equals that of the second route", totals["outcome_equal"], totals["tables"]],
                   ["the low and the high median equal those of the second route (1e-12; infinite where the second route is far)", totals["medians_equal"], totals["tables"]],
                   ["the median of every completion of the censored radii lies between the low and the high median", totals["completions_between_the_medians"], totals["tables"]],
                   ["the outcome means what section 5 (4.2) says of it (see the script)", totals["outcome_means_what_4.2_says"], totals["tables"]],
                   ["the number of censored radii formed from the shares is the number made", totals["censored_count_as_made"], totals["tables"]]]), "",
          f"Every check held on every table: **{'yes' if all_ok else 'NO'}**. Each of the three outcomes was seen at each share of censored radii: **{'yes' if three else 'NO'}**.", "",
          "## Outcomes of evaluation 1, by share of censored radii (all sizes, sides and offsets)", "",
          C.table(["Share censored", "met", "not met", "split"], [[f"{s:.0%}"] + [by_share[str(s)][w] for w in ("met", "not met", "split")] for s in SHARES]), "",
          "T1 of the form over the five evaluations, all tables: " + ", ".join(f"{w} {v:,}" for w, v in seen5.items()) + ".", ""]
    for n in SIZES:
        md += [f"## {n} orbits: met / not met / split in evaluation 1, of {a.tables} tables per cell", "",
               C.table(["Offset (dex)"] + [f"{s:.0%} {side}" for s in SHARES for side in SIDES],
                       [[f"{o:+.2f}"] + [cell(n, s, side, o) for s in SHARES for side in SIDES] for o in OFFSETS]), ""]
    if faults:
        md += ["## First tables on which a check did not hold", "", "```", json.dumps(faults, indent=1), "```", ""]
    (out / "s4_tables.md").write_text("\n".join(md))
    sums = C.write_sums(out, ["s4_summary.json", "s4_tables.md"])
    (out / "s4_run_log.json").write_text(json.dumps({"wall_seconds": round(wall, 1), "ended_utc": time.strftime("%Y-%m-%d %H:%M:%S", time.gmtime()),
                                                       "r4_stats_version": st.VERSION, "sha256_r4_stats_when_loaded": C.stats_sha_when_loaded(),
                                                       "sha256_script": C.sha(__file__), "numpy": np.__version__, "sha256_outputs": sums}, indent=1) + "\n")
    print("\n".join(md[:30]))
    print(json.dumps(sums, indent=1))


if __name__ == "__main__":
    main()
