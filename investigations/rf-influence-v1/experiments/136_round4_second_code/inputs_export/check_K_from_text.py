"""Round 4, second code, inputs export: K of every exported row formed by the check that the
rule text gives (RULE_TEXT_ROUND4.md, section 2.1, last sentence of the paragraph on K and m).

Written 27 December 2026 by an AI research agent (label "inputs-export"). DEVELOPMENT DATA ONLY.
Only the reference orbit of each row is integrated (the equations of motion from the row's own
starting state, to half a period). No neighbour, no variational equation, no library, no campaign
module: numpy and scipy only. No orbit of a round-4 test family is read.

The text: "K is the largest whole number from 2 to 6 for which the state at T / K, rotated back
by the best-fitting angle, equals the starting state to 1e-4 in the scaled units (positions
divided by ell, velocities by u), and 1 if there is none."

The text does not say which norm "equals to 1e-4" uses, nor how the best-fitting angle is found.
This script uses the least-squares angle of the scaled 12-vector (closed form) and reports two
sizes of the remaining difference: the largest absolute entry of the scaled 12-vector, and its
Euclidean length. It writes K_check.json beside itself (inputs only: no radius, level or
excursion).

Run:  PYTHONDONTWRITEBYTECODE=1 ../../../.env/bin/python -B check_K_from_text.py --workers 2
"""
from __future__ import annotations

import argparse
import json
import multiprocessing as mp
import os
import pathlib
import sys

os.environ.setdefault("PYTHONDONTWRITEBYTECODE", "1")
sys.dont_write_bytecode = True
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_k, "1")

import numpy as np  # noqa: E402
from scipy.integrate import solve_ivp  # noqa: E402

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[2]
INPUTS = ROOT / "results" / "136_round4_second_code" / "inputs" / "dev_prep.jsonl"
LIMIT = 1e-4


def rhs(t, x, m):
    q = x[:6].reshape(3, 2)
    a = np.zeros((3, 2))
    for b in range(3):
        for c in range(3):
            if c != b:
                d = q[c] - q[b]
                a[b] += m[c] * d / (d @ d) ** 1.5
    return np.concatenate([x[6:], a.ravel()])


def work(row):
    o = row["orb"]
    m = np.asarray(o["masses"])
    x0 = np.asarray(o["state0"])
    T = o["period"]
    scale = np.concatenate([np.full(6, 1.0 / o["ell"]), np.full(6, 1.0 / o["u"])])
    ts = sorted(T / K for K in range(2, 7))
    sol = solve_ivp(rhs, (0.0, ts[-1]), x0, method="DOP853", t_eval=ts, rtol=1e-12, atol=1e-15, args=(m,))
    if not sol.success or sol.y.shape[1] != 5:
        return {"id": row["id"], "run": "error", "error": str(sol.message)[:200]}
    a0 = (x0 * scale).reshape(6, 2)
    res = {}
    for t, y in zip(ts, sol.y.T):
        K = int(round(T / t))
        b = (y * scale).reshape(6, 2)
        # angle alpha that minimises |R(alpha) a0 - b|: the state at T / K is the start turned by alpha
        alpha = np.arctan2(np.sum(a0[:, 0] * b[:, 1] - a0[:, 1] * b[:, 0]), np.sum(a0 * b))
        c, s = np.cos(alpha), np.sin(alpha)
        back = np.column_stack([b[:, 0] * c + b[:, 1] * s, -b[:, 0] * s + b[:, 1] * c])   # b turned back by alpha
        d = back - a0
        res[K] = (float(np.abs(d).max()), float(np.sqrt((d * d).sum())))
    k_max = max([K for K, v in res.items() if v[0] <= LIMIT] or [1])
    k_euc = max([K for K, v in res.items() if v[1] <= LIMIT] or [1])
    return {"id": row["id"], "run": "ok", "K_stored": row["K"], "K_from_text_largest_entry": k_max, "K_from_text_euclidean": k_euc,
            "difference_largest_entry_by_K": {str(K): res[K][0] for K in sorted(res)},
            "difference_euclidean_by_K": {str(K): res[K][1] for K in sorted(res)}}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--workers", type=int, default=2)
    a = ap.parse_args()
    assert 1 <= a.workers <= 2
    rows = [json.loads(line) for line in INPUTS.read_text().splitlines()]
    with mp.get_context("spawn").Pool(a.workers) as pool:
        res = pool.map(work, rows, chunksize=8)
    ok = [r for r in res if r["run"] == "ok"]
    passing = [r["difference_largest_entry_by_K"][str(r["K_stored"])] for r in ok if r["K_stored"] > 1]
    passing_e = [r["difference_euclidean_by_K"][str(r["K_stored"])] for r in ok if r["K_stored"] > 1]
    failing = [v for r in ok for K, v in r["difference_largest_entry_by_K"].items() if int(K) != r["K_stored"] and not (r["K_stored"] % int(K) == 0)]
    summary = {
        "rows": len(res), "rows_with_an_error": len(res) - len(ok), "errors": [r for r in res if r["run"] != "ok"],
        "rows_where_K_from_the_text_equals_the_stored_K_largest_entry": sum(r["K_from_text_largest_entry"] == r["K_stored"] for r in ok),
        "rows_where_K_from_the_text_equals_the_stored_K_euclidean": sum(r["K_from_text_euclidean"] == r["K_stored"] for r in ok),
        "rows_that_differ": [r["id"] for r in ok if r["K_from_text_largest_entry"] != r["K_stored"] or r["K_from_text_euclidean"] != r["K_stored"]],
        "at_the_stored_K_above_1": {"rows": len(passing), "largest_difference_largest_entry": max(passing, default=None),
                                    "largest_difference_euclidean": max(passing_e, default=None)},
        "at_every_other_K_that_does_not_divide_the_stored_K": {"values": len(failing), "smallest_difference_largest_entry": min(failing, default=None)},
        "limit": LIMIT, "integrator": "scipy DOP853, rtol 1e-12, atol 1e-15",
        "per_orbit": res,
    }
    (HERE / "K_check.json").write_text(json.dumps(summary, indent=1) + "\n")
    print(json.dumps({k: v for k, v in summary.items() if k != "per_orbit"}, indent=1))


if __name__ == "__main__":
    main()
