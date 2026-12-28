"""Round 4 design, scout "rule", step 3e: two further hindsight tables.

DESIGN PHASE of round 4; development data; nothing is integrated; no verdict attaches to anything.

(1) The statistics behind the round-3 bars, computed again with each candidate in the place of P
    on the six round-3 sets. The registered verdicts are those of the frozen script with the
    registered P; these numbers only show how each candidate would have read on the same orbits.
    Bar A3 needs the 80 linearly unstable orbits of set A and is not computed here.
(2) On the two hierarchical families: a rule that knows only the period ratio X (a power law
    log10 rho = a + b log10 X fitted with the scored orbit left out), beside the candidates.

Writes results/130_round4_design/rule/extra_tables.md and extra_summary.json.
"""
import json
import math

import numpy as np

import r4_data as D
import r4_stats as S
from r4_forms import Data, forms

BARS = [("A", "A1", "share of near pairs right minus that of one refitted radius", ">=", 0.10), ("A", "A2", "abs(median x)", "<=", 0.10),
        ("D", "D1", "abs(median x)", "<=", 0.15), ("D", "D2", "half width of x", "<=", 0.14),
        ("D", "D3", "half width of x over half width of log10 rho_50", "<=", 0.80),
        ("C2", "C2-1", "abs(median x)", "<=", 0.20), ("C2", "C2-2", "share of near pairs right minus that of one refitted radius", ">=", 0.03),
        ("L", "L1", "abs(median x)", "<=", 0.20), ("L", "L2", "share of near pairs right minus that of one refitted radius", ">=", 0.03),
        ("H", "H1", "abs(median x)", "<=", 0.25),
        ("U", "U1", "abs(median x)", "<=", 0.30), ("U", "U2", "share of near pairs right minus that of one refitted radius", ">=", 0.03)]


def main():
    dt = Data()
    fx, _ = forms(dt)
    cands = {"registered P": fx["reg_P"][1](), "P3*": fx["P4"][1](), "PU": fx["PU"][1](), "PK": fx["PK"][1](), "rho_S2": fx["rho_S2"][1](),
             "min(rho_cov x 0.637, 1.41 / E_perp)": fx["cov_cap"][1]()}
    out = {"bars": {}, "x_rules": {}}
    md = ["# Two further hindsight tables\n", "Built by `experiments/130_round4_design/rule/r4_extra.py`. Development data; hindsight; no verdict attaches.\n",
          "## 1. The statistics behind the round-3 bars, with each candidate in the place of P\n",
          "The registered verdicts of round 3 are those of the frozen script with the registered P (column 'registered P' reproduces its statistics). "
          "Set U was uninformative in round 3 whatever the radius; its two rows carry no verdict in any column. Bar A3 is not computed here.\n",
          "| Bar | set | statistic | bar value | " + " | ".join(cands) + " |\n|---|---|---|---|" + "---|" * len(cands)]
    for s, name, what, op, val in BARS:
        m = dt.set == s
        recs = [r for r, k in zip(dt.recs, m) if k]
        cut, kc = S.best_cut(recs)
        row = {}
        for cn, p in cands.items():
            st = dt.stats(p, m)
            if what.startswith("share"):
                v = (st["near_right"] - kc) / st["near_pairs"]
            elif what == "abs(median x)":
                v = abs(st["median_x"])
            elif what == "half width of x":
                v = st["half_width"]
            else:
                x = dt.x(p)[m]
                lr = np.log10(dt.rho50[m][np.isfinite(x)])
                v = st["half_width"] / ((np.percentile(lr, 84) - np.percentile(lr, 16)) / 2)
            row[cn] = float(v)
        out["bars"][name] = {"set": s, "statistic": what, "op": op, "bar": val, **row}
        md.append(f"| {name} | {s} | {what} | {'at least' if op == '>=' else 'at most'} {val:g} | " + " | ".join(f"{row[c]:+.3f}" if what.startswith("share") else f"{row[c]:.3f}" for c in cands) + " |")
    md.append("")
    # ---- rules that know only X
    md.append("## 2. The hierarchical families: a rule that knows only the period ratio X\n")
    md.append("Power law log10 rho = a + b log10 X fitted by least squares on the measured log10 rho_50 of the other orbits of the same set (the scored orbit left out). "
              "It uses the family parameter X and nothing of the single orbit; it cannot be computed for an orbit of a family without such a parameter.\n")
    md.append("| Set | orbits | power law in X, scored orbit left out: share of near pairs right | half width of x | " + " | ".join(f"{c}: share" for c in cands) + " | PU: half width | P3*: half width | one refitted radius: share |\n|---|---|---|---|" + "---|" * (len(cands) + 3))
    X = dt.c["X"].to_numpy(float)
    for s in ("U", "H", "devH"):
        m = np.nonzero(dt.set == s)[0]
        lx, lr = np.log10(X[m]), np.log10(dt.rho50[m])
        pred = np.full(len(dt.recs), np.nan)
        for i, gi in enumerate(m):
            keep = np.arange(len(m)) != i
            b, a = np.polyfit(lx[keep], lr[keep], 1)
            pred[gi] = 10 ** (a + b * lx[i])
        mask = dt.set == s
        st = dt.stats(pred, mask)
        recs = [r for r, k in zip(dt.recs, mask) if k]
        cut, kc = S.best_cut(recs)
        b_all, a_all = np.polyfit(lx, lr, 1)
        row = {"orbits": int(len(m)), "power_law_share": st["share"], "power_law_half_width": st["half_width"], "exponent_all": float(b_all),
               "C0_share": kc / st["near_pairs"], **{c: dt.stats(p, mask)["share"] for c, p in cands.items()},
               "PU_half_width": dt.stats(cands["PU"], mask)["half_width"], "P3_half_width": dt.stats(cands["P3*"], mask)["half_width"]}
        out["x_rules"][s] = row
        md.append(f"| {s} | {row['orbits']} | {row['power_law_share']:.3f} | {row['power_law_half_width']:.3f} | " + " | ".join(f"{row[c]:.3f}" for c in cands)
                  + f" | {row['PU_half_width']:.3f} | {row['P3_half_width']:.3f} | {row['C0_share']:.3f} |")
    md.append("\nExponent b fitted on all orbits of the set: " + ", ".join(f"{s} {out['x_rules'][s]['exponent_all']:+.2f}" for s in out["x_rules"]) + ".\n")
    (D.OUT / "extra_tables.md").write_text("\n".join(md) + "\n")
    (D.OUT / "extra_summary.json").write_text(json.dumps(out, indent=1) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
