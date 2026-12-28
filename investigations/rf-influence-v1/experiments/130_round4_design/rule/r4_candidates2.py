"""Round 4 design, scout "rule", step 3c: the order limit of the resonance lines.

DESIGN PHASE of round 4; development orbits only; no neighbour is run; hindsight.

With one fraction for every order, the largest order of a line that is counted is the one
discrete choice left in rho_geo. For every in-scope development orbit and the registered cloud
(256 directions per phase, seed 1) this step computes the level that half of the rays reach when
lines up to order 2, 3, 4, 5 or 6 are counted, every fraction 1, for all lines and without the
sign-definite ones. (The twist calculation of the frozen preparation checks nearness to lines of
order at most 4 only; lines of order 5 and 6 are formed here from the stored angles.)
Writes results/130_round4_design/rule/candidates_orders_per_orbit.csv.

Run:  ../../../.env/bin/python -B r4_candidates2.py --workers 4
"""
import argparse
import multiprocessing as mp
import time

import pandas as pd

import r4_data as D
import rule4 as R

ONE = {k: 1.0 for k in range(1, 9)}


def work(rec):
    row = {"key": rec["key"], "set": rec["set"]}
    try:
        tw = rec["twist"]
        om, sg, tau, U = tw["omega"], tw["sigma"], tw["tau"], tw["action_unit"]
        pdd = D.load_phase_data(rec)
        s, wt = R.mode_squares(pdd, R.N_DIR, R.SEED, "projector")
        for cap in (2, 3, 4, 5, 6):
            pl = R.primitive_lines(om, rec["K"], rec["m"], cap)
            for name, lines in (("all", pl), ("K", [l for l in pl if R.line_class(l[0], l[1], sg) != "definite"])):
                if lines:
                    lev, _ = R.line_levels(s, om, sg, tau, U, lines, ONE)
                    lam = R.weighted_levels(lev, wt, (0.5, 0.45, 0.55))
                else:
                    lam = [float("-inf")] * 3
                row["lam_%s_o%d" % (name, cap)], row["lam_%s_o%d_hi" % (name, cap)], row["lam_%s_o%d_lo" % (name, cap)] = lam
                row["n_%s_o%d" % (name, cap)] = len(lines)
        row["status"] = "ok"
    except Exception as exc:  # noqa: BLE001
        row["status"] = "error " + repr(exc)[:300]
    return row


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--workers", type=int, default=4)
    a = ap.parse_args()
    assert 1 <= a.workers <= 4
    recs = D.all_records()
    t0 = time.time()
    with mp.Pool(a.workers) as pool:
        rows = list(pool.imap(work, recs, chunksize=4))
    df = pd.DataFrame(rows)
    df.to_csv(D.OUT / "candidates_orders_per_orbit.csv", index=False)
    print("orbits", len(df), "errors", int((df["status"] != "ok").sum()), "wall %.0f s" % (time.time() - t0))


if __name__ == "__main__":
    main()
