"""Experiment 090, Amendment 3: second computation of the headline numbers of R2b and R4, written
without the campaign's analysis helpers (no lockbox_lib, no analyse_lockbox, no
rfi.neighbourhood.classify, no replication_lib).

For each analysed set it reads set.json and neighbours.jsonl directly, labels every neighbour
with the primary rule of PROTOCOL.md section 2 re-typed here (alive at the final horizon, MEGNO
at most 3.0 and finite, energy error at most 1e-9, excursion at most 10 times that of the first
period) and, separately, with the departure bound off (the same without the excursion test),
forms the regular share per rung, rho_50 by log-linear interpolation at the first fall through
1/2 (smallest rho / 3 when the first rung is already below 1/2, 3 x largest rho when the share
never falls through), and the Spearman correlations of S0, S2, S4 with scipy. It compares the
point values with results/090_replication/analysis_amendment3/summary.json.

It also repeats the bootstrap with ANOTHER random stream (numpy.random.default_rng(20261224)
used directly, 2,000 replicates, percentile interval) and reports whether conditions (a) and
(b) of the specification read the same as in summary.json. The interval ends of two streams
differ in the second or third digit; a condition whose reading changes with the stream is
reported as such.

    nice -n 5 .env/bin/python experiments/090_replication/check_headline_amendment3.py

Writes results/090_replication/analysis_amendment3/check_headline.json; exit code 1 when a
point value differs from summary.json.
"""
import collections
import json
import math
import pathlib
import sys

import numpy as np
from scipy import stats

ROOT = pathlib.Path(__file__).resolve().parents[2]
OUT = ROOT / "results" / "090_replication"
AN = OUT / "analysis_amendment3"
MEGNO, ENERGY, DEPART = 3.0, 1e-9, 10.0     # PROTOCOL.md section 2, primary label
KEYS = {"S0": "S0_margin", "S2": "S2_twist_reach", "S4": "S4_combined"}


def regular(r, n, depart):
    h = r.get("horizons", {}).get(str(n))
    if r.get("status") == "error" or not h or not h.get("alive"):
        return False
    if h["energy_err"] > ENERGY or not math.isfinite(h["megno"]) or h["megno"] > MEGNO:
        return False
    return (not depart) or h["excursion"] / max(r["excursion_first_period"], 1e-300) <= DEPART


def rho50(shares, ladder):
    """(value, censored?)"""
    if shares[0] < 0.5:
        return ladder[0] / 3.0, True
    for j in range(len(ladder) - 1):
        a, b = shares[j], shares[j + 1]
        if a >= 0.5 > b:
            w = (a - 0.5) / (a - b)
            return math.exp(math.log(ladder[j]) + w * (math.log(ladder[j + 1]) - math.log(ladder[j]))), False
    return ladder[-1] * 3.0, True


def spear(x, y):
    if len(x) < 3 or np.ptp(x) == 0 or np.ptp(y) == 0:
        return float("nan")
    return float(stats.spearmanr(x, y).statistic)


def main():
    summ = json.loads((AN / "summary.json").read_text())
    res, ok = {}, True
    for name in ("R2b", "R4"):
        s = summ["sets"].get(name) or {}
        if "graded" not in s:
            continue
        sset = json.loads((OUT / name / "set.json").read_text())
        by = collections.defaultdict(lambda: collections.defaultdict(list))
        ladder = {}
        for line in (OUT / name / "neighbours.jsonl").read_text().splitlines():
            r = json.loads(line)
            by[r["orbit"]][r["rho_index"]].append(r)
            ladder[r["rho_index"]] = r["rho"]
        lad = [ladder[j] for j in sorted(ladder)]
        res[name] = {}
        for lab, depart in (("primary@final", True), ("departure_off@final", False)):
            y, cen, sc, ids = [], [], collections.defaultdict(list), []
            for o in sset["selected"]:
                rungs = by.get(o["id"])
                if not rungs:
                    continue                    # an orbit that a budget-limited run did not reach
                assert sorted(rungs) == list(range(9)) and all(len(v) == 16 for v in rungs.values()), o["id"]
                shares = [sum(regular(r, o["n_periods"], depart) for r in rungs[j]) / 16.0 for j in range(9)]
                v, c = rho50(shares, lad)
                y.append(v)
                cen.append(c)
                ids.append(o["id"])
                for k in KEYS.values():
                    sc[k].append(o["scores"][k])
            y = np.array(y)
            S = {k: np.array(sc[v]) for k, v in KEYS.items()}
            sp = {k: spear(S[k], y) for k in KEYS}
            g = s["graded"][lab]
            d = max(abs(sp[k] - g["spearman"][k]["rho"]) for k in KEYS)
            dd = max(abs((sp[k] - sp["S0"]) - g["difference"][f"{k}-S0"]["value"]) for k in ("S2", "S4"))
            cens = float(sum(cen)) / len(y)
            good = bool(d < 1e-12 and dd < 1e-12 and abs(cens - g["censored_share"]) < 1e-12 and len(y) == g["n"])
            ok = ok and good
            # the bootstrap again, with another random stream
            rng = np.random.default_rng(20261224)
            n = len(y)
            reps = []
            for _ in range(2000):
                ix = rng.integers(0, n, n)
                a = {k: spear(S[k][ix], y[ix]) for k in KEYS}
                reps.append([a["S2"], a["S4"], a["S2"] - a["S0"], a["S4"] - a["S0"]])
            reps = np.array(reps)
            lo = [float(np.quantile(reps[np.isfinite(reps[:, j]), j], 0.025)) for j in range(4)]
            hi = [float(np.quantile(reps[np.isfinite(reps[:, j]), j], 0.975)) for j in range(4)]
            cond = {}
            for j, k in enumerate(("S2", "S4")):
                a_here = bool(sp[k] - sp["S0"] >= 0.10 and lo[2 + j] > 0.0)
                b_here = bool(lo[j] > 0.0)
                v = g["verdicts"][k]
                cond[k] = {"spearman_interval_other_stream": [lo[j], hi[j]], "spearman_interval_summary": v["b_interval"],
                           "difference_interval_other_stream": [lo[2 + j], hi[2 + j]], "difference_interval_summary": v["a_interval"],
                           "a_other_stream": a_here, "a_summary": v["a_holds_numerically"],
                           "b_other_stream": b_here, "b_summary": v["b_holds_numerically"],
                           "same_reading": bool(a_here == v["a_holds_numerically"] and b_here == v["b_holds_numerically"])}
            res[name][lab] = {"n": n, "censored_share": cens, "spearman": sp,
                              "S2_minus_S0": sp["S2"] - sp["S0"], "S4_minus_S0": sp["S4"] - sp["S0"],
                              "largest_difference_from_summary": max(d, dd), "equal_to_summary": good,
                              "conditions_with_another_bootstrap_stream": cond}
            print(name, lab, "n", n, "censored", round(cens, 4), {k: round(v, 4) for k, v in sp.items()},
                  "| point values equal to summary.json:", good, "| (a),(b) read the same with another bootstrap stream:",
                  {k: c["same_reading"] for k, c in cond.items()})
    (AN / "check_headline.json").write_text(json.dumps(res, indent=1) + "\n")
    sys.exit(0 if ok and res else 1)


if __name__ == "__main__":
    main()
