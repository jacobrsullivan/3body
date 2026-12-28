"""Experiment 090: second computation of the headline numbers, written without the campaign's
analysis helpers (no lockbox_lib, no analyse_lockbox, no rfi.neighbourhood.classify).

For each complete set it reads set.json and neighbours.jsonl directly, labels every neighbour
with the primary rule of PROTOCOL.md section 2 re-typed here (alive at the final horizon, MEGNO
at most 3.0 and finite, energy error at most 1e-9, excursion at most 10 times that of the first
period), forms the regular share per rung, rho_50 by log-linear interpolation at the first fall
through 1/2 (smallest rho / 3 when the first rung is already below 1/2, 3 x largest rho when the
share never falls through), and the Spearman correlations with scipy. It then compares with
results/090_replication/analysis/summary.json. Point values only (no bootstrap).

    nice -n 10 .env/bin/python experiments/090_replication/check_headline_numbers.py

Writes results/090_replication/analysis/check_headline.json; exit code 1 on a difference.
"""
import collections
import json
import math
import pathlib
import sys

from scipy import stats

ROOT = pathlib.Path(__file__).resolve().parents[2]
OUT = ROOT / "results" / "090_replication"
MEGNO, ENERGY, DEPART = 3.0, 1e-9, 10.0     # PROTOCOL.md section 2, primary label


def regular(r, n):
    h = r.get("horizons", {}).get(str(n))
    if r.get("status") == "error" or not h or not h.get("alive"):
        return False
    if h["energy_err"] > ENERGY or not math.isfinite(h["megno"]) or h["megno"] > MEGNO:
        return False
    return h["excursion"] / max(r["excursion_first_period"], 1e-300) <= DEPART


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


def main():
    summ = json.loads((OUT / "analysis" / "summary.json").read_text())
    res, ok = {}, True
    for name, s in summ["sets"].items():
        if s.get("state") != "complete":
            continue
        sset = json.loads((OUT / name / "set.json").read_text())
        by = collections.defaultdict(lambda: collections.defaultdict(list))
        ladder = {}
        for line in (OUT / name / "neighbours.jsonl").read_text().splitlines():
            r = json.loads(line)
            by[r["orbit"]][r["rho_index"]].append(r)
            ladder[r["rho_index"]] = r["rho"]
        lad = [ladder[j] for j in sorted(ladder)]
        y, cen, sc = [], [], collections.defaultdict(list)
        for o in sset["selected"]:
            rungs = by[o["id"]]
            assert sorted(rungs) == list(range(9)) and all(len(v) == 16 for v in rungs.values()), o["id"]
            shares = [sum(regular(r, o["n_periods"]) for r in rungs[j]) / 16.0 for j in range(9)]
            v, c = rho50(shares, lad)
            y.append(v)
            cen.append(c)
            for k, v in o["scores"].items():
                sc[k].append(v)
        sp = {k: float(stats.spearmanr(sc[k], y).statistic) for k in ("S0_margin", "S2_twist_reach", "S3_nf_radius", "S4_combined")}
        g = s["graded"]["primary@final"]
        ref = {"S0_margin": g["spearman"]["S0"]["rho"], "S2_twist_reach": g["spearman"]["S2"]["rho"],
               "S3_nf_radius": g["spearman"]["S3"]["rho"], "S4_combined": g["spearman"]["S4"]["rho"]}
        d = max(abs(sp[k] - ref[k]) for k in sp)
        cens = sum(cen) / len(y)
        dd = abs((sp["S4_combined"] - sp["S0_margin"]) - g["difference"]["S4-S0"]["value"])
        good = d < 1e-12 and dd < 1e-12 and abs(cens - g["censored_share"]) < 1e-12 and len(y) == g["n"]
        ok = ok and good
        res[name] = {"n": len(y), "censored_share": cens, "spearman": sp, "S4_minus_S0": sp["S4_combined"] - sp["S0_margin"],
                     "largest_difference_from_summary": max(d, dd), "equal_to_summary": bool(good)}
        print(name, "n", len(y), "censored", round(cens, 4), {k: round(v, 4) for k, v in sp.items()},
              "S4-S0", round(sp["S4_combined"] - sp["S0_margin"], 4), "| equal to summary.json:", good)
    (OUT / "analysis" / "check_headline.json").write_text(json.dumps(res, indent=1) + "\n")
    sys.exit(0 if ok and res else 1)


if __name__ == "__main__":
    main()
