"""Step 9b: on the Lagrange split S8 the searches (300 and 900 iterations) kept (mu1 - c) K at 5
nodes and never K (c - sigma2). Is Routh's form the better 5-node expression for the search loss
on that training sample (then the search missed it), or is it not (then the loss does not single
it out)? Fits both two-constant forms to the saved search sample by direct minimisation.

Output: results/031_boundary_symbolic/routh_form_loss.csv
"""
from common import *  # noqa: F401,F403
from scipy.optimize import minimize


def main():
    rows = []
    for scale in ("edge", "q50"):
        d = np.load(RES / "p2" / f"lagrange__S8__y_D__{scale}.npz", allow_pickle=True)
        X = pd.DataFrame(d["X"], columns=[str(c) for c in d["names"]])
        y = d["y"]
        for name, col, c0, sgn in (("K (c - sigma2)", "sigma2", 1 / 27, -1.0), ("K (mu1 - c)", "mu1", 0.9618, 1.0)):
            def loss(p):
                return float(np.mean((np.tanh(p[0] * sgn * (X[col].values - p[1])) - y) ** 2))
            best = None
            for K0 in (10.0, 100.0, 1000.0, 3000.0, 10000.0):
                r = minimize(loss, [K0, c0], method="Nelder-Mead", options=dict(xatol=1e-10, fatol=1e-14, maxiter=4000))
                if best is None or r.fun < best.fun:
                    best = r
            f = best.x[0] * sgn * (X[col].values - best.x[1])
            rows.append(dict(search_scale=scale, form=name, K=best.x[0], c=best.x[1], train_loss=best.fun,
                             wrong_sign_share=float(np.mean((f > 0) != (y > 0)))))
    t = pd.DataFrame(rows)
    t.to_csv(RES / "routh_form_loss.csv", index=False)
    print(t.to_string(float_format=lambda v: f"{v:.8g}"))


if __name__ == "__main__":
    main()
