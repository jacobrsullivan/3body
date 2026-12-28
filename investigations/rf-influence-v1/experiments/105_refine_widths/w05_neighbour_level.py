"""DEVELOPMENT, exploratory. Step 5: the resonance zones against the label of single stored neighbours.

For every stored neighbour of the share curves (label v2 at the final horizon; first-order mode
actions I1_hat, I2_hat of results/104_dev_master/dev_neighbours.parquet) the position of its actions
relative to every resonance line of its orbit: passed the centre of a line of order 1 or 2; passed
the centre of a line of order 3 or 4; inside the zone |d - k.tau I| <= 2 sqrt(F |M|) of a line of
order 3 or 4.  Tables: share of regular neighbours by position; accuracy of parameter-free rules on
the neighbours within half a decade of their orbit's measured radius; regular share inside a single
zone by the number of librations that fit in the horizon (N * sqrt(F |M|)), by kind and by order.

No calculation on any orbit; reads stored runs only.  Sets: opened, R4, pilot2, R3 (merged ladder),
R2b, and R2b restricted to at least 20 turns of the slower stability angle.
Writes results/105_refine_widths/neighbour_level.json and neighbour_level.md.

Run:  nice -n 5 .env/bin/python experiments/105_refine_widths/w05_neighbour_level.py
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

import w_lib as W

SETS = ("opened", "R4", "pilot2", "R3", "R2b", "R2b_turns20")


def main():
    df, jets = W.load()
    nb = pd.read_parquet(W.MASTER / "dev_neighbours.parquet",
                         columns=["set", "orbit_id", "in_share_curve", "rho", "I1_hat", "I2_hat", "regnear_v2_final"])
    nb = nb[nb["in_share_curve"] & nb["I1_hat"].notna()]
    grp = {k: v for k, v in nb.groupby(["set", "orbit_id"])}
    parts = []
    for r in df.itertuples():
        if r.set not in ("opened", "R4", "pilot2", "R3", "R2b"):
            continue
        jet = jets[(r.set, r.orbit_id)]
        A = W.ham_coeffs(jet)
        tau, sig = jet["tau"], jet["sigma"]
        g = grp[(r.set, r.orbit_id)]
        I = np.column_stack([g.I1_hat.to_numpy(), g.I2_hat.to_numpy()]) * r.U
        n = len(g)
        nin = np.zeros(n, int)
        p12 = np.zeros(n, bool)
        p34 = np.zeros(n, bool)
        kind = np.full(n, "", dtype=object)
        order = np.zeros(n, int)
        nlib = np.zeros(n)
        for ln in W.lines(jet["omega"]):
            k = np.array(ln["k"], float)
            d = ln["d"]
            x = I @ (tau @ k)
            if ln["order"] <= 2:
                p12 |= (x / d >= 1)
                continue
            p34 |= (x / d >= 1)
            M = abs(float(k @ tau @ k))
            F = 2 * A[ln["k"]]["A"] * (np.abs(I[:, 0]) / (2 * math.pi)) ** (abs(k[0]) / 2) * (np.abs(I[:, 1]) / (2 * math.pi)) ** (abs(k[1]) / 2)
            w = 2 * np.sqrt(F * M)
            ins = np.abs(d - x) <= w
            nin += ins
            kd = "one mode" if 0 in ln["k"] else ("both modes, definite" if k[0] * sig[0] * k[1] * sig[1] < 0 else "both modes, indefinite")
            kind = np.where(ins, kd, kind)
            order = np.where(ins, ln["order"], order)
            nlib = np.where(ins, 0.5 * w * r.n_final, nlib)
        rho = g.rho.to_numpy()
        parts.append(pd.DataFrame({
            "set": r.set, "turns": r.turns_slow_angle, "reg": g.regnear_v2_final.to_numpy().astype(bool), "nin": nin,
            "p12": p12, "p34": p34, "kind": kind, "order": order, "nlib": nlib, "rho": rho,
            "near": np.abs(np.log10(rho / r.rho50_v2_final)) <= 0.5, "s2": rho <= r.rho_S2}))
    o = pd.concat(parts, ignore_index=True)

    def sub(s):
        return o[(o.set == "R2b") & (o.turns >= W.TURNS_MIN)] if s == "R2b_turns20" else o[o.set == s]
    cat = np.where(o.p12, "beyond a centre of order 1 or 2",
          np.where(o.nin >= 2, "inside two or more zones",
          np.where(o.nin == 1, np.where(o.p34, "inside one zone, beyond a centre of order 3 or 4", "inside one zone, no centre passed"),
          np.where(o.p34, "in no zone, beyond a centre of order 3 or 4", "in no zone, no centre passed"))))
    o["cat"] = cat
    cats = ["in no zone, no centre passed", "inside one zone, no centre passed", "inside one zone, beyond a centre of order 3 or 4",
            "in no zone, beyond a centre of order 3 or 4", "inside two or more zones", "beyond a centre of order 1 or 2"]
    rules = {"rho <= rho_S2 (one radius per orbit)": o.s2,
             "no centre of order 1 or 2 passed": ~o.p12,
             "no centre passed (order <= 4)": ~o.p12 & ~o.p34,
             "no centre of order 1, 2 passed and in no zone": ~o.p12 & (o.nin == 0),
             "no centre passed and in no zone": ~o.p12 & ~o.p34 & (o.nin == 0),
             "no centre of order 1, 2 passed and inside fewer than two zones (opposite idea)": ~o.p12 & (o.nin < 2)}
    for k, v in rules.items():
        o["rule:" + k] = v
    res = {"n_neighbours": int(len(o)), "by_position": {}, "rules_near": {}, "rules_all": {}, "single_zone": {}}
    md = ["# Experiment 105: resonance zones against single stored neighbours (DEVELOPMENT PHASE, EXPLORATORY)", "",
          "Written by `experiments/105_refine_widths/w05_neighbour_level.py`; numbers in `results/105_refine_widths/neighbour_level.json`. "
          "Label v2 at the final horizon; first-order mode actions of the stored draws. A position is read at the neighbour's own actions.", "",
          "## N1. Share of regular neighbours by position (neighbours, share regular)", "",
          "| position | " + " | ".join(SETS) + " |", "|---|" + "---|" * len(SETS)]
    for c in cats:
        cells = []
        for s in SETS:
            q = sub(s)
            q = q[q.cat == c]
            res["by_position"].setdefault(s, {})[c] = [int(len(q)), float(q.reg.mean()) if len(q) else None]
            cells.append(f"{len(q)}, {W.fmt(float(q.reg.mean()) if len(q) else None)}")
        md.append(f"| {c} | " + " | ".join(cells) + " |")
    md += ["", "## N2. Accuracy of rules without a fitted number on the neighbours within half a decade of the orbit's measured radius", "",
           "Cell: share of neighbours whose label (regular or not) the rule gets right. Neighbours: "
           + ", ".join(f"{s} {int(sub(s).near.sum())}" for s in SETS) + ".", "",
           "| rule: the neighbour is regular when | " + " | ".join(SETS) + " |", "|---|" + "---|" * len(SETS)]
    for k in rules:
        cells = []
        for s in SETS:
            q = sub(s)
            qn = q[q.near]
            a = float((qn.reg == qn["rule:" + k]).mean())
            res["rules_near"].setdefault(s, {})[k] = a
            res["rules_all"].setdefault(s, {})[k] = float((q.reg == q["rule:" + k]).mean())
            cells.append(W.fmt(a, 3))
        md.append(f"| {k} | " + " | ".join(cells) + " |")
    md += ["", "The same over all neighbours of the share curves:", "",
           "| rule | " + " | ".join(SETS) + " |", "|---|" + "---|" * len(SETS)]
    for k in rules:
        md.append(f"| {k} | " + " | ".join(W.fmt(res["rules_all"][s][k], 3) for s in SETS) + " |")
    q = o[(o.nin == 1) & ~o.p12]
    q = q[(q.set != "R2b") | (q.turns >= W.TURNS_MIN)]
    bins = [0, 0.3, 1, 3, 10, 1e12]
    lab = ["below 0.3", "0.3 to 1", "1 to 3", "3 to 10", "above 10"]
    q = q.assign(lb=pd.cut(q.nlib, bins, labels=lab))
    md += ["", "## N3. Neighbours inside exactly one zone and not beyond a centre of order 1 or 2 "
           "(opened, R4, pilot2, R3, R2b with at least 20 turns pooled)", "",
           "Librations in the horizon = N sqrt(F |M|), the pendulum libration frequency at the neighbour's actions times the horizon.", "",
           "| librations in the horizon | neighbours | share regular |", "|---|---|---|"]
    for l in lab:
        x = q[q.lb == l]
        res["single_zone"].setdefault("by_librations", {})[l] = [int(len(x)), float(x.reg.mean()) if len(x) else None]
        md.append(f"| {l} | {len(x)} | {W.fmt(float(x.reg.mean()) if len(x) else None)} |")
    md += ["", "| kind of the line | order | neighbours | share regular |", "|---|---|---|---|"]
    for (kd, od), x in q.groupby(["kind", "order"]):
        res["single_zone"].setdefault("by_kind_order", {})[f"{kd}|{od}"] = [int(len(x)), float(x.reg.mean())]
        md.append(f"| {kd} | {od} | {len(x)} | {W.fmt(float(x.reg.mean()))} |")
    W.dump(res, W.OUT / "neighbour_level.json")
    (W.OUT / "neighbour_level.md").write_text("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
