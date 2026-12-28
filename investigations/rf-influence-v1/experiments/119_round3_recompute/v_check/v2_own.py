#!/usr/bin/env python
"""v_check, part 2: a third, short recomputation written from PROTOCOL_ROUND3.md
(sections 2, 3.5, 3.6, 5.2 to 5.4, 7.2, 7.3, 7.6, 7.8, Appendix A).

It imports no module of the campaign and no code of the other recomputation agents.
Inputs of the test that it reads (never writes):
    test_run/<set>/neighbours.jsonl, neighbours_long.jsonl (U), predictions.csv
It writes into --out only:
    own_radii_<set>.csv   regular count per rung, rho_50, code, near pairs, x   (every orbit)
    own_bars.json         the thirteen bar statistics, the conditions of 7.6, the verdicts
    spot_<set>.json       5 orbits per set: every neighbour at the two rungs around rho_50

The percentile is written out here (linear interpolation at q (n - 1) / 100) and not taken
from numpy; numpy is not imported at all.

  .env/bin/python -B v2_own.py --root ROOT --out <folder>
"""
import argparse
import csv
import json
import math
import os
import sys
from fractions import Fraction

# ---- Appendix A, typed in ----
LAD = {
    "A": "1e-05, 3e-05, 0.0001, 0.0003, 0.001, 0.003, 0.01, 0.03, 0.1",
    "D": "0.01, 0.018, 0.03, 0.056, 0.1, 0.178, 0.3, 0.56",
    "C2": "1e-05, 3e-05, 0.0001, 0.0003, 0.001, 0.003, 0.01, 0.03, 0.1",
    "L": "1e-05, 1.78e-05, 3.16e-05, 5.62e-05, 0.0001, 0.000178, 0.000316, 0.000562, 0.001, "
         "0.00178, 0.00316, 0.00562, 0.01, 0.0178, 0.0316, 0.0562, 0.1",
    "H": "1e-05, 3.16e-05, 0.0001, 0.000316, 0.001, 0.00178, 0.00316, 0.00562, 0.01, 0.0178, "
         "0.0316, 0.0422, 0.0562, 0.075, 0.1, 0.133, 0.178, 0.237, 0.316, 0.422, 0.562, 1",
    "U": "1e-05, 3.16e-05, 0.0001, 0.000316, 0.001, 0.00178, 0.00316, 0.00422, 0.00562, 0.0075, "
         "0.01, 0.0133, 0.0178, 0.0237, 0.0316, 0.0422, 0.0562, 0.075, 0.1, 0.133, 0.178, 0.237, "
         "0.316, 0.422, 0.562",
}
LAD = {k: [float(t) for t in v.split(",")] for k, v in LAD.items()}
N_RUNGS = {"A": 9, "D": 8, "C2": 9, "L": 17, "H": 22, "U": 25}
BARS = [  # id, set, statistic, sense, threshold (as text, for exact fractions)
    ("A1", "A", "diff", ">=", "0.1"), ("A2", "A", "absmed", "<=", "0.1"), ("A3", "A", "ba", ">=", "0.88"),
    ("D1", "D", "absmed", "<=", "0.15"), ("D2", "D", "hw", "<=", "0.14"), ("D3", "D", "ratio", "<=", "0.8"),
    ("C2-1", "C2", "absmed", "<=", "0.2"), ("C2-2", "C2", "diff", ">=", "0.03"),
    ("L1", "L", "absmed", "<=", "0.2"), ("L2", "L", "diff", ">=", "0.03"),
    ("H1", "H", "absmed", "<=", "0.25"),
    ("U1", "U", "absmed", "<=", "0.3"), ("U2", "U", "diff", ">=", "0.03"),
]
MIN_SCORED = {"A": 90, "D": 64, "C2": 64, "L": 40, "H": 40, "U": 40}
MIN_CLASS = {"A": 20, "D": 20, "C2": 20, "L": 15, "H": 15, "U": 15}
REF = {"A": 0.001, "D": 0.1, "C2": 0.003, "L": 0.00316, "H": 0.133}
SETS = ["A", "D", "C2", "L", "H", "U"]


def percentile(v, q):
    """Linear interpolation between order statistics at position q (n - 1) / 100 (section 2)."""
    s = sorted(v)
    pos = q * (len(s) - 1) / 100.0
    lo = int(math.floor(pos))
    hi = min(lo + 1, len(s) - 1)
    return s[lo] + (s[hi] - s[lo]) * (pos - lo)


def label(rec, N):
    """Section 5.2.  Returns one letter:
    R regular; 1 did not reach N periods; 2 energy error above 1e-9; 3 MEGNO not finite or above 3;
    4 excursion above 3 x linear excursion; X no usable record (error, or conditions 1 to 3 met and
    no linear excursion: 'a record without a linear excursion raises an error')."""
    h = rec["horizons"].get(str(N))
    if rec["status"] == "error" or h is None:
        return "X"
    if h["alive"] is not True:
        return "1"
    if not (h["energy_err"] <= 1e-9):
        return "2"
    m = h["megno"]
    if not (isinstance(m, float) and math.isfinite(m) and m <= 3.0):
        return "3"
    lin = rec.get("linear", {}).get(str(N))
    if lin is None or lin.get("excursion") is None:
        return "X"
    return "R" if h["excursion"] <= 3.0 * lin["excursion"] else "4"


def read_labels(path, horizons):
    """orbit -> horizon -> rung index -> list of 32 letters (index k); '-' = no record."""
    out, n, dup = {}, 0, 0
    with open(path) as f:
        for line in f:
            rec = json.loads(line)
            n += 1
            for N in horizons:
                cell = out.setdefault(rec["orbit"], {}).setdefault(N, {}).setdefault(rec["rho_index"], ["-"] * 32)
                if cell[rec["k"]] != "-":
                    dup += 1
                cell[rec["k"]] = label(rec, N)
    return out, n, dup


def radius(rungs, reg):
    """Section 5.4.  reg: regular neighbours per rung, of 32.  Whole-number comparisons with 16."""
    if reg[0] < 16:
        return rungs[0] / 3.0, -1
    for i in range(len(rungs) - 1):
        if reg[i] >= 16 and reg[i + 1] < 16:
            sa, sb = reg[i] / 32.0, reg[i + 1] / 32.0
            t = (sa - 0.5) / (sa - sb)
            return rungs[i] * (rungs[i + 1] / rungs[i]) ** t, 0
    return rungs[-1] * 3.0, 1


def near(rungs, r50):
    return [j for j, r in enumerate(rungs) if abs(math.log10(r / r50)) <= 0.5 + 1e-12]


def one_set(s, root, out, p_override=None):
    """p_override: orbit id -> another predicted radius (used by v6_other_basis.py only; then no
    file is written).  The registered analysis is the call without it."""
    T = os.path.join(root, "results", "110_round3_test", "test_run", s)
    rungs = LAD[s]
    assert len(rungs) == N_RUNGS[s]
    preds = list(csv.DictReader(open(os.path.join(T, "predictions.csv"), newline="")))
    lab, n_rec, dup = read_labels(os.path.join(T, "neighbours.jsonl"), [2000])
    res = {"records": n_rec, "duplicates": dup, "orbits": len(preds),
           "orbits_in_records_only": sorted(set(lab) - {p["orbit_id"] for p in preds})}
    orb = []
    for p in preds:
        cells = lab.get(p["orbit_id"], {}).get(2000, {})
        letters = [cells.get(j, ["-"] * 32) for j in range(len(rungs))]
        bad = sum(1 for c in letters for x in c if x in "-X")
        reg = [sum(1 for x in c if x == "R") for c in letters]
        o = {"id": p["orbit_id"], "group": p["group"], "in_scope": p["in_scope"] == "1",
             "stable": p["linearly_stable"] == "1", "P": float(p["P"]) if p["P"] not in ("", "nan") else None,
             "abstains": p["P_abstains"] == "1", "infinite": p["P_infinite"] == "1",
             "letters": letters, "reg": reg, "failed": bad > 0}
        if p_override is not None and o["id"] in p_override:
            o["P"] = p_override[o["id"]]
        o["r50"], o["code"] = (None, None) if o["failed"] else radius(rungs, reg)
        orb.append(o)
    sc_all = [o for o in orb if o["in_scope"]]
    sc = [o for o in sc_all if not o["failed"]]
    ctl = [o for o in orb if o["group"] == "linearly_unstable" and not o["failed"]]

    # (a) near pairs, P and C0
    cuts = [rungs[0] / 2.0] + [math.sqrt(rungs[i] * rungs[i + 1]) for i in range(len(rungs) - 1)] + [2.0 * rungs[-1]]
    n_near = right_P = 0
    right_cut = [0] * len(cuts)
    for o in sc:
        o["near"] = near(rungs, o["r50"])
        o["right"] = 0
        for j in o["near"]:
            yes = o["reg"][j] >= 16
            if not o["abstains"] and o["P"] is not None:
                pred = True if o["infinite"] else (rungs[j] <= o["P"])
                o["right"] += (pred == yes)
            for c, cut in enumerate(cuts):
                right_cut[c] += ((rungs[j] <= cut) == yes)
        n_near += len(o["near"])
        right_P += o["right"]
    right_C0 = max(right_cut)
    c0 = cuts[right_cut.index(right_C0)]
    diff = Fraction(right_P - right_C0, n_near)

    # (b) x
    for o in sc:
        ok = o["code"] == 0 and not o["abstains"] and not o["infinite"] and o["P"] is not None and o["P"] > 0 and math.isfinite(o["P"])
        o["x"] = math.log10(o["r50"] / o["P"]) if ok else None
    xs = [o["x"] for o in sc if o["x"] is not None]
    lr = [math.log10(o["r50"]) for o in sc if o["x"] is not None]
    med = percentile(xs, 50)
    hw = 0.5 * (percentile(xs, 84) - percentile(xs, 16))
    hwr = 0.5 * (percentile(lr, 84) - percentile(lr, 16))
    ratio = hw / hwr if (hwr > 0 and max(lr) > min(lr)) else None
    inside = [math.log10(o["r50"]) for o in sc if o["code"] == 0]
    spread = percentile(inside, 84) - percentile(inside, 16) if inside else None
    n_nofinite = sum(1 for o in sc if o["abstains"] or o["infinite"] or o["P"] is None or not math.isfinite(o["P"]))

    # (c) orbit level at the reference distance
    ba = cls = None
    if s in REF:
        jr = min(range(len(rungs)), key=lambda j: abs(math.log10(rungs[j] / REF[s])))
        tp = fn = tn = fp = 0
        yes_in = no_in = 0
        for o in sc + ctl:
            m = o["reg"][jr] >= 16
            if o["in_scope"]:
                yes_in += m
                no_in += (not m)
                if o["abstains"] or o["P"] is None:
                    p = not m
                else:
                    p = o["stable"] and (o["infinite"] or rungs[jr] <= o["P"])
            else:
                p = False
            tp += (m and p); fn += (m and not p); tn += ((not m) and (not p)); fp += ((not m) and p)
        ba = 0.5 * (tp / (tp + fn) + tn / (tn + fp)) if (tp + fn) and (tn + fp) else None
        cls = {"rung": rungs[jr], "is_a_rung": rungs[jr] == REF[s], "tp": tp, "fn": fn, "tn": tn, "fp": fp,
               "in_scope_yes": yes_in, "in_scope_no": no_in}

    stat = {"diff": (right_P - right_C0) / n_near, "absmed": abs(med), "hw": hw,
            "ratio": ratio, "ba": ba}
    res.update({"in_scope": len(sc_all), "in_scope_scored": len(sc), "negative_controls": len(ctl),
                "near_pairs": n_near, "near_right_P": right_P, "near_right_C0": right_C0, "C0_cut": c0,
                "diff_exact": "%d/%d" % (right_P - right_C0, n_near), "median_x": med, "half_width_x": hw,
                "half_width_log10_rho50_same_orbits": hwr, "ratio": ratio, "n_x": len(xs), "spread": spread,
                "ba_ref": ba, "orbit_level": cls,
                "below": sum(1 for o in sc if o["code"] == -1), "inside": len(inside),
                "above": sum(1 for o in sc if o["code"] == 1), "without_finite_P": n_nofinite})

    # 7.6
    n = len(sc)
    n_out = res["below"] + res["above"]
    why = []
    if n < MIN_SCORED[s]:
        why.append("fewer than %d in-scope orbits scored" % MIN_SCORED[s])
    if Fraction(n_out, n) > Fraction(1, 3):
        why.append("more than 1/3 of the in-scope radii outside the ladder")
    if Fraction(len(sc_all) - n, len(sc_all)) > Fraction(1, 10):
        why.append("more than 10 % technical failures")
    if s == "U":
        top = [o for o in sc if Fraction(o["reg"][-1], 32) > Fraction(1, 10)]
        res["top_rung"] = {"rung": rungs[-1], "orbits_with_share_above_0.1": len(top),
                           "regular_of_32_on_those": sorted(o["reg"][-1] for o in top),
                           "orbits_with_3_of_32": sum(1 for o in sc if o["reg"][-1] == 3),
                           "share_of_orbits": len(top) / n, "largest_count_allowed": int(Fraction(n, 10))}
        if len(inside) < 30:
            why.append("fewer than 30 radii inside the ladder")
        if Fraction(len(top), n) > Fraction(1, 10):
            why.append("share above 0.1 at the top rung on more than 10 % of the in-scope orbits")
        # second measurement (7.8): the 12 earliest in-scope orbits, both radii on the rungs of the long file
        ll, nl, dl = read_labels(os.path.join(T, "neighbours_long.jsonl"), [2000, 8000])
        ch = []
        for o in sc_all[:12]:
            idx = sorted(ll.get(o["id"], {}).get(8000, {}))
            sub = [rungs[j] for j in idx]
            r = {}
            for N in (2000, 8000):
                cells = [ll[o["id"]][N][j] for j in idx]
                if not idx or any(x in "-X" for c in cells for x in c):
                    r[N] = (None, None)
                else:
                    r[N] = radius(sub, [sum(1 for x in c if x == "R") for c in cells])
            if r[2000][1] == 0 and r[8000][1] == 0:
                ch.append(math.log10(r[8000][0] / r[2000][0]))
        medc = percentile(ch, 50) if ch else None
        passed = len(ch) >= 8 and abs(medc) <= 0.1
        res["second_measurement"] = {"long_records": nl, "scored": len(ch), "median_change": medc, "passed": passed}
        if not passed:
            why.append("second measurement not passed")
    res["uninformative_because"] = why

    bars = {}
    for b, bs, key, sense, thr in BARS:
        if bs != s:
            continue
        v = stat[key]
        if key == "diff":
            met = diff >= Fraction(thr)
        elif v is None:
            met = False
        else:
            met = (v >= float(thr)) if sense == ">=" else (v <= float(thr))
        if key in ("absmed", "hw", "ratio") and Fraction(n_nofinite, n) > Fraction(1, 20):
            met = False
        if b == "U2":
            met = met and spread is not None and spread >= 0.5
        bars[b] = {"value": v, "sense": sense, "bar": float(thr), "met": bool(met),
                   "distance_to_bar": None if v is None else abs(v - float(thr))}
    res["bars"] = bars
    setbars = [b for b in bars if b != "A3"]
    if why:
        res["verdict"] = "uninformative"
    elif s == "U":
        res["verdict"] = "met" if (bars["U1"]["met"] and bars["U2"]["met"]) else ("level only" if bars["U1"]["met"] else "not met")
    else:
        res["verdict"] = "met" if all(bars[b]["met"] for b in setbars) else "not met"
    if s == "A":
        if why or min(cls["in_scope_yes"], cls["in_scope_no"]) < MIN_CLASS[s] or not cls["is_a_rung"]:
            res["verdict_orbit_level"] = "uninformative"
        else:
            res["verdict_orbit_level"] = "met" if bars["A3"]["met"] else "not met"

    # ---- sensitivity (a check of the recomputation, no result of the test): the common factor on P,
    # in decades, at which the first bar of the set changes side (searched in steps of 0.001 decades)
    def bars_with_shift(d):
        f = 10.0 ** d
        rp = 0
        for o in sc:
            for j in o["near"]:
                rp += ((rungs[j] <= o["P"] * f) == (o["reg"][j] >= 16))
        xs2 = [x - d for x in xs]
        m2 = abs(percentile(xs2, 50))
        outb = {}
        for b, bs, key, sense, thr in BARS:
            if bs != s:
                continue
            if key == "diff":
                outb[b] = Fraction(rp - right_C0, n_near) >= Fraction(thr)
            elif key == "absmed":
                outb[b] = m2 <= float(thr)
            else:
                outb[b] = bars[b]["met"]      # half width, ratio: unchanged by a common factor; A3 not varied
        return outb
    sens = {}
    for sign in (+1, -1):
        d = 0.0
        first = None
        while d <= 0.5 and first is None:
            d += 0.001
            now = bars_with_shift(sign * d)
            ch_ = [b for b in now if now[b] != bars[b]["met"] and b not in ("A3", "U2")]
            if ch_:
                first = (round(sign * d, 3), ch_)
        sens["P_larger" if sign > 0 else "P_smaller"] = first
    res["common_shift_of_log10_P_at_which_a_bar_changes_side"] = sens

    if p_override is not None:
        return res
    with open(os.path.join(out, "own_radii_%s.csv" % s), "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["orbit_id", "group", "in_scope", "failed", "regular_per_rung", "rho50", "code", "near_pairs",
                    "near_right_P", "x"])
        for o in orb:
            w.writerow([o["id"], o["group"], int(o["in_scope"]), int(o["failed"]), " ".join(map(str, o["reg"])),
                        "" if o["r50"] is None else repr(o["r50"]), "" if o["code"] is None else o["code"],
                        len(o["near"]) if "near" in o else "", o.get("right", ""),
                        "" if o.get("x") is None else repr(o["x"])])

    # ---- spot check: the 5 in-scope orbits with a radius inside the ladder whose x is nearest the
    # median x of the set (ties by id); every neighbour of the two rungs around rho_50
    pick = sorted([o for o in sc if o["x"] is not None], key=lambda o: (abs(o["x"] - med), o["id"]))[:5]
    spots = []
    for o in pick:
        i = next(i for i in range(len(rungs) - 1) if o["reg"][i] >= 16 and o["reg"][i + 1] < 16)
        spots.append({"orbit": o["id"], "x": o["x"], "x_minus_median": o["x"] - med, "P": o["P"],
                      "rung_a_index": i, "rung_a": rungs[i], "rung_b": rungs[i + 1],
                      "labels_a_k0_to_k31": "".join(o["letters"][i]), "labels_b_k0_to_k31": "".join(o["letters"][i + 1]),
                      "regular_a": o["reg"][i], "regular_b": o["reg"][i + 1],
                      "t": (o["reg"][i] / 32.0 - 0.5) / (o["reg"][i] / 32.0 - o["reg"][i + 1] / 32.0),
                      "rho50": o["r50"]})
    with open(os.path.join(out, "spot_%s.json" % s), "w") as f:
        json.dump({"set": s, "rule": "5 in-scope orbits, radius inside the ladder, x nearest the median x of the set; ties by id",
                   "letters": "R regular; 1 not alive at 2,000 periods; 2 energy error; 3 MEGNO; 4 excursion above 3 x linear",
                   "median_x": med, "orbits": spots}, f, indent=1)
        f.write("\n")
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    if os.environ.get("RFI_UNSEAL_LOCKBOX"):
        sys.exit("RFI_UNSEAL_LOCKBOX is set; refusing")
    os.makedirs(a.out, exist_ok=True)
    allres = {}
    for s in SETS:
        allres[s] = one_set(s, os.path.abspath(a.root), a.out)
        r = allres[s]
        print(s, r["verdict"], r.get("verdict_orbit_level", ""), {b: (round(v["value"], 6), v["met"]) for b, v in r["bars"].items()},
              "near", r["near_pairs"], r["near_right_P"], r["near_right_C0"], r["uninformative_because"])
    seven = [allres["A"]["verdict"], allres["A"]["verdict_orbit_level"]] + [allres[s]["verdict"] for s in SETS[1:]]
    allres["seven_verdicts"] = seven
    with open(os.path.join(a.out, "own_bars.json"), "w") as f:
        json.dump(allres, f, indent=1)
        f.write("\n")


if __name__ == "__main__":
    main()
