"""Round 4 design, scout "rule", step 3g: which resonance line carries the level of rho_res?

DESIGN PHASE of round 4; development orbits only; no neighbour is run.

For every in-scope development orbit and the cloud of the study (256 directions per phase,
seed 1): among the rays whose level lies between the levels read at the shares 0.45 and 0.55,
the line that gives the level for the largest weight of rays, for the recommended primary (lines
that are not sign-definite, one fraction 1/4). Written per set as counts by order and class to
results/130_round4_design/rule/carrier_tables.md and carrier.json.

Run:  ../../../.env/bin/python -B r4_carrier.py --workers 4
"""
import argparse
import collections
import json
import multiprocessing as mp

import numpy as np

import r4_data as D
import rule4 as R


def work(rec):
    tw = rec["twist"]
    pdd = D.load_phase_data(rec)
    s, wt = R.mode_squares(pdd, R.N_DIR, R.SEED, "projector")
    lines = [l for l in R.primitive_lines(tw["omega"], rec["K"], rec["m"]) if R.line_class(l[0], l[1], tw["sigma"]) != "definite"]
    fr = {k: R.F_ONE for k in (1, 2, 3, 4)}
    lev, which = R.line_levels(s, tw["omega"], tw["sigma"], tw["tau"], tw["action_unit"], lines, fr)
    _, hi, lo = R.weighted_levels(lev, wt, (0.5, 0.45, 0.55))
    near = (lev >= lo) & (lev <= hi)
    cnt = np.bincount(which[near], weights=wt[near], minlength=len(lines))
    i = int(np.argmax(cnt))
    return rec["set"], "%d,%d" % lines[i][:2], int(lines[i][4]), R.line_class(lines[i][0], lines[i][1], tw["sigma"]), float(cnt[i] / cnt.sum())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--workers", type=int, default=4)
    a = ap.parse_args()
    assert 1 <= a.workers <= 4
    with mp.Pool(a.workers) as pool:
        res = list(pool.imap(work, D.all_records(), chunksize=8))
    out = {}
    md = ["# Which line carries the level of rho_res: tables\n",
          "Built by `experiments/130_round4_design/rule/r4_carrier.py`. Development data. The line that gives the level for the largest weight of the rays whose level lies between "
          "the levels read at the shares 0.45 and 0.55; the recommended primary (no sign-definite line, one fraction 1/4).\n",
          "| Set | orbits | carried by a line of order 1 | order 2 | order 3 | order 4 | single-mode | indefinite | most frequent vectors k (orbits) | median share of those rays on the carrying line |\n|---|---|---|---|---|---|---|---|---|---|"]
    for s in D.R3_SETS + D.DEV_SETS:
        rr = [r for r in res if r[0] == s]
        orders = collections.Counter(r[2] for r in rr)
        cls = collections.Counter(r[3] for r in rr)
        top = collections.Counter(r[1] for r in rr).most_common(3)
        out[s] = {"orbits": len(rr), "orders": dict(orders), "classes": dict(cls), "top": top, "median_share": float(np.median([r[4] for r in rr]))}
        md.append(f"| {s} | {len(rr)} | {orders.get(1, 0)} | {orders.get(2, 0)} | {orders.get(3, 0)} | {orders.get(4, 0)} | {cls.get('single', 0)} | {cls.get('indefinite', 0)} | "
                  + "; ".join(f"({k}): {n}" for k, n in top) + f" | {out[s]['median_share']:.2f} |")
    tot = collections.Counter(r[2] for r in res)
    out["all_orders"] = dict(tot)
    md.append(f"\nAll {len(res)} orbits: order 1 on {tot.get(1, 0)}, order 2 on {tot.get(2, 0)}, order 3 on {tot.get(3, 0)}, order 4 on {tot.get(4, 0)}.\n")
    (D.OUT / "carrier_tables.md").write_text("\n".join(md) + "\n")
    (D.OUT / "carrier.json").write_text(json.dumps(out, indent=1) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
