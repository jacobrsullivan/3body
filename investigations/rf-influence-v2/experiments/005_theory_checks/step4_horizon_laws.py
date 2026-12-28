"""Step 4. What the stored long runs allow one to say about a limit as the horizon grows.
DEVELOPMENT data; "regular over N periods" throughout; nothing here bears on all time.

For the two runs of campaign 1 that follow the same neighbours to 32,000 periods (round-4 horizon
part: 48 orbits of N2 and N3; experiment 130: 16 orbits of round-3 sets), n(N) is the number of
neighbours regular over N periods on the planned distances, summed over the orbits of the run.
Four laws are fitted by least squares to n at N = 2,000, 4,000, 8,000, 16,000, 32,000:

  no limit       n = a - b log2 N                      (the same loss at every doubling)
  inverse log    n = n_inf + b / ln N                  (a Nekhoroshev-type time law, exponent 1)
  inverse log^2  n = n_inf + b / (ln N)^2
  power          n = n_inf + b N^(-p)                  (three numbers)

Reported: the root mean square residual in neighbours; n_inf / n(2,000), the share of the
neighbours regular over 2,000 periods that the law leaves regular in the limit; the same from
a fit to the first three horizons only with its error at 16,000 and 32,000; and a 95 % interval
of n_inf / n(2,000) from 1,000 resamples of orbits (seed 3).
"""
from __future__ import annotations

import numpy as np
import pandas as pd
from scipy.optimize import least_squares

import theory_lib as T

HS = np.array([2000, 4000, 8000, 16000, 32000], dtype=float)
RUNS = {"round-4 test, horizon part": "round4_horizon_part_48_orbits",
        "development, experiment 130 (round-4 design)": "experiment_130_16_orbits"}


def fit_lin(basis, n, H):
    X = np.column_stack([np.ones(len(H)), basis(H)])
    b = np.linalg.lstsq(X, n, rcond=None)[0]
    return b, lambda h: b[0] + b[1] * basis(np.asarray(h, dtype=float))


def fit_power(n, H):
    def res(p):
        return p[0] + p[1] * (H / 2000.0) ** (-p[2]) - n
    best = None
    for p0 in (0.2, 0.5, 1.0):
        r = least_squares(res, [n[-1] - (n[0] - n[-1]), 2 * (n[0] - n[-1]), p0],
                          bounds=([-np.inf, 0, 1e-3], [np.inf, np.inf, 5]))
        if best is None or r.cost < best.cost:
            best = r
    p = best.x
    return p, lambda h: p[0] + p[1] * (np.asarray(h, dtype=float) / 2000.0) ** (-p[2])


LAWS = {"no limit": lambda n, H: fit_lin(lambda h: -np.log2(h), n, H),
        "inverse log": lambda n, H: fit_lin(lambda h: 1 / np.log(h), n, H),
        "inverse log^2": lambda n, H: fit_lin(lambda h: 1 / np.log(h) ** 2, n, H),
        "power": fit_power}


def limit_share(law, par, n2000):
    if law == "no limit":
        return float("nan")
    return float(par[0] / n2000)


def main():
    h = pd.read_csv(T.HORIZON)
    rng = np.random.default_rng(3)
    rows, counts = [], []
    for run, tag in RUNS.items():
        s = h[h.run == run]
        C = s[[f"n_regular_{int(x)}" for x in HS]].values.astype(float)
        n = C.sum(axis=0)
        counts.append({"run": tag, "orbits": len(s), "neighbours": int(s.n_total.sum()),
                       **{f"n_regular_{int(x)}": int(v) for x, v in zip(HS, n)}})
        for law, f in LAWS.items():
            par, fn = f(n, HS)
            rms = float(np.sqrt(np.mean((fn(HS) - n) ** 2)))
            o = {"run": tag, "law": law, "rms_residual_neighbours": rms,
                 "limit_share_of_n2000": limit_share(law, par, n[0]),
                 "exponent_p": float(par[2]) if law == "power" else float("nan"),
                 "predicted_n_at_128000": float(fn(128000.0)), "predicted_n_at_512000": float(fn(512000.0))}
            if law != "power":
                par3, fn3 = f(n[:3], HS[:3])
                o["from_first_three_error_at_16000"] = float(fn3(16000.0) - n[3])
                o["from_first_three_error_at_32000"] = float(fn3(32000.0) - n[4])
                o["from_first_three_limit_share"] = limit_share(law, par3, n[0])
            if law != "no limit":
                bs = []
                for _ in range(1000):
                    i = rng.integers(0, len(C), len(C))
                    nb = C[i].sum(axis=0)
                    try:
                        pb, _ = f(nb, HS)
                        bs.append(pb[0] / nb[0])
                    except Exception:
                        pass
                o["limit_share_ci95_low"] = float(np.percentile(bs, 2.5))
                o["limit_share_ci95_high"] = float(np.percentile(bs, 97.5))
            rows.append(o)
    pd.DataFrame(counts).to_csv(T.OUT / "horizon_counts.csv", index=False)
    R = pd.DataFrame(rows)
    R.to_csv(T.OUT / "horizon_laws.csv", index=False, float_format="%.4f")
    pd.set_option("display.width", 250, "display.max_columns", 30)
    print(pd.DataFrame(counts).to_string(index=False))
    print(R.round(3).to_string(index=False))


if __name__ == "__main__":
    main()
