"""Round 4 design, scout "rule", step 3f: what ends regularity just above the measured radius?

DESIGN PHASE of round 4; development data (the six round-3 sets, read-only); nothing is integrated.

For every in-scope orbit with a radius inside its ladder, the neighbours of the rungs that lie
above rho_50 and within half a decade of it are counted by their fate, as the frozen tables of
round 3 store them (share_curves.csv): regular (label v2); "strays": conditions 1 to 3 of the
label hold and condition 4 fails (more than 3 times the linear excursion); chaotic (MEGNO above
3); escape; close approach; other (energy, step limit, failure). Also: the radius read WITHOUT
condition 4 (column rho50_off_final of the orbit tables) against the radius with it, and the
median level shift of the draws at the rung nearest rho_50.

Writes results/130_round4_design/rule/fates_tables.md and fates.json.
"""
import json

import numpy as np
import pandas as pd

import r4_data as D

BANDS = {"U": [3, 4, 5.5, 7, 9], "H": [1, 1.5, 2.5, 4, 5.5, 9]}


def main():
    rows = []
    for s in D.R3_SETS:
        t = pd.read_csv(D.RUN / s / "orbit_table.csv")
        t = t[(t["in_scope"] == 1) & (t["rho50_code_v2_final"] == 0)].reset_index(drop=True)
        c = pd.read_csv(D.RUN / s / "share_curves.csv")
        c = c[c["which"] == "final"]
        for _, r in t.iterrows():
            g = c[c["orbit_id"] == r["orbit_id"]].sort_values("rho")
            r50 = float(r["rho50_v2_final"])
            ab = g[(g["rho"] > r50) & (g["rho"] <= r50 * 10 ** 0.5)]
            if not len(ab):
                continue
            j = int(np.argmin(np.abs(np.log(g["rho"].to_numpy(float) / r50))))
            grp = s
            if s in BANDS:
                e = BANDS[s]
                for lo, hi in zip(e[:-1], e[1:]):
                    if lo <= r["X"] < hi or (hi == e[-1] and r["X"] == hi):
                        grp = f"{s}, X {lo:g} to {hi:g}"
            rows.append({"group": grp, "n": int(ab["n"].sum()), "regular": int(ab["n_regular_v2"].sum()), "strays": int(ab["n_regular_not_near"].sum()),
                         "chaotic": int(ab["n_chaotic"].sum()), "escape": int(ab["n_escape"].sum()), "close": int(ab["n_close"].sum()),
                         "other": int(ab[["n_unreliable", "n_steplimit", "n_fail"]].sum().sum()), "level_shift": float(g["level_shift_median"].iloc[j]),
                         "rho50": r50, "same_without_condition_4": int(r["rho50_code_off_final"] == 0 and abs(np.log10(r["rho50_off_final"] / r50)) < 1e-9),
                         "log_ratio_off": float(np.log10(r["rho50_off_final"] / r50)) if r["rho50_code_off_final"] == 0 else np.nan})
    df = pd.DataFrame(rows)
    out = {}
    md = ["# What ends regularity just above the measured radius: tables\n",
          "Built by `experiments/130_round4_design/rule/r4_fates.py` from the frozen tables of the six round-3 sets (development data now). "
          "Neighbours of the rungs above rho_50 and within half a decade of it, by fate, as shares of those neighbours.\n",
          "| Orbits | number | neighbours | regular | strays more than 3 times its linear excursion (only condition 4 fails) | chaotic (MEGNO above 3) | escape | close approach | other | median level shift at the rung nearest rho_50 | median rho_50 | orbits whose rho_50 is the same without condition 4 | largest abs log10 change without it |\n|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    order = ["A", "D", "C2", "L"] + [g for g in sorted(df["group"].unique()) if g.startswith("H")] + [g for g in sorted(df["group"].unique()) if g.startswith("U")]
    for gname in order:
        g = df[df["group"] == gname]
        n = g["n"].sum()
        rec = {"orbits": int(len(g)), "neighbours": int(n), **{k: float(g[k].sum() / n) for k in ("regular", "strays", "chaotic", "escape", "close", "other")},
               "level_shift_median": float(g["level_shift"].median()), "rho50_median": float(g["rho50"].median()),
               "same_without_condition_4": int(g["same_without_condition_4"].sum()), "largest_change": float(np.nanmax(np.abs(g["log_ratio_off"])))}
        out[gname] = rec
        md.append(f"| {gname} | {rec['orbits']} | {rec['neighbours']} | {rec['regular']:.3f} | {rec['strays']:.4f} | {rec['chaotic']:.3f} | {rec['escape']:.3f} | {rec['close']:.3f} | {rec['other']:.4f} | "
                  f"{rec['level_shift_median']:.3g} | {rec['rho50_median']:.3g} | {rec['same_without_condition_4']} of {rec['orbits']} | {rec['largest_change']:.3f} |")
    tot = df[["n", "strays"]].sum()
    out["all"] = {"neighbours": int(tot["n"]), "strays": int(tot["strays"]), "orbits": int(len(df)), "same_without_condition_4": int(df["same_without_condition_4"].sum())}
    md.append(f"\nOver the six sets: {int(tot['strays'])} of {int(tot['n'])} such neighbours fail condition 4 alone; the radius read without condition 4 equals the radius with it on "
              f"{int(df['same_without_condition_4'].sum())} of {len(df)} orbits.\n")
    (D.OUT / "fates_tables.md").write_text("\n".join(md) + "\n")
    (D.OUT / "fates.json").write_text(json.dumps(out, indent=1) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
