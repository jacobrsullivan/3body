"""Exact stratified one-sided bounds for a weighted sum of binomial shares.

Written for experiment 082 from the sentence of PROTOCOL.md section 7 alone:

    "Each exact bound is the extreme value of the weighted sum of stratum shares p_i for which
     the product over strata of the binomial tail probabilities of the observed counts is at
     least 0.05."

Upper bound:  max  sum_i w_i p_i   subject to  prod_i P(X_i <= k_i | n_i, p_i) >= alpha.
Lower bound:  min  sum_i w_i p_i   subject to  prod_i P(X_i >= k_i | n_i, p_i) >= alpha.

Method. g_i(p) = log P(X <= k_i | n_i, p) is concave and non-increasing in p (the binomial
distribution function in p is the survival function of a Beta(k+1, n-k) law, whose density is
log-concave). The feasible set is therefore convex and the maximum of the linear objective is
the Karush-Kuhn-Tucker point: for a multiplier mu > 0 each p_i solves w_i + mu g_i'(p_i) = 0
(or p_i = 0 when w_i + mu g_i'(0) <= 0), and mu is fixed by sum_i g_i(p_i) = log alpha.
Both equations are solved by bisection. g_i'(p) = -n_i pmf(k_i; n_i - 1, p) / cdf(k_i; n_i, p).
The lower bound is 1 minus the upper bound of the complementary counts.

No file of the frozen pipeline is imported or was read to write this.
Self-test: `python exact_bound.py` (Clopper-Pearson for one stratum; brute-force grid for two and
three strata; a general-purpose constrained optimiser for random cases).
"""
import math

import numpy as np
from scipy import optimize, special, stats


def _g(p, k, n):
    """log P(X <= k | n, p) = log I_{1-p}(n - k, k + 1) (regularised incomplete beta)."""
    if np.ndim(p) == 0:
        if k >= n:
            return 0.0
        v = special.betainc(n - k, k + 1, 1.0 - p)
        return math.log(v) if v > 0 else -math.inf
    return stats.binom.logcdf(k, n, p)


def _logpmf(k, n, p):
    if p <= 0.0:
        return 0.0 if k == 0 else -math.inf
    if p >= 1.0:
        return 0.0 if k == n else -math.inf
    return (special.gammaln(n + 1) - special.gammaln(k + 1) - special.gammaln(n - k + 1)
            + k * math.log(p) + (n - k) * math.log1p(-p))


def _gprime(p, k, n):
    if k >= n:
        return 0.0
    g = _g(p, k, n)
    if g == -math.inf:
        return -math.inf
    return -n * math.exp(_logpmf(k, n - 1, p) - g)


def _p_of_mu(mu, w, k, n):
    """argmax over p in [0, 1) of w p + mu g(p)."""
    if k >= n:
        return 1.0
    if w <= 0.0:
        return 0.0
    if w + mu * _gprime(0.0, k, n) <= 0.0:
        return 0.0
    lo, hi = 0.0, 1.0
    for _ in range(200):
        mid = 0.5 * (lo + hi)
        if w + mu * _gprime(mid, k, n) > 0.0:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


def exact_upper(k, n, w, alpha=0.05):
    """Upper bound of sum_i (w_i / sum w) p_i. Returns (bound, p_i at the optimum)."""
    k = [int(x) for x in k]
    n = [int(x) for x in n]
    w = np.asarray(w, dtype=float)
    assert len(k) == len(n) == len(w) and np.all(w >= 0) and w.sum() > 0
    assert all(0 <= a <= b and b > 0 for a, b in zip(k, n))
    w = w / w.sum()
    la = math.log(alpha)

    def ps(mu):
        return [_p_of_mu(mu, wi, ki, ni) for wi, ki, ni in zip(w, k, n)]

    def h(mu):
        return sum(_g(p, ki, ni) if ki < ni else 0.0 for p, ki, ni in zip(ps(mu), k, n)) - la

    lo, hi = 1e-14, 1e14
    if h(lo) >= 0:          # constraint not binding (every stratum has k = n)
        p = ps(lo)
        return float(np.dot(w, p)), p
    for _ in range(300):
        mid = math.sqrt(lo * hi)
        if h(mid) < 0:
            lo = mid
        else:
            hi = mid
    p = ps(hi)              # feasible side
    return float(np.dot(w, p)), p


def exact_lower(k, n, w, alpha=0.05):
    """Lower bound of sum_i (w_i / sum w) p_i. Returns (bound, p_i at the optimum)."""
    kc = [int(b) - int(a) for a, b in zip(k, n)]
    ub, q = exact_upper(kc, n, w, alpha)
    return 1.0 - ub, [1.0 - x for x in q]


def clopper_pearson_upper(k, n, alpha=0.05):
    return 1.0 if k >= n else float(stats.beta.ppf(1 - alpha, k + 1, n - k))


def clopper_pearson_lower(k, n, alpha=0.05):
    return 0.0 if k <= 0 else float(stats.beta.ppf(alpha, k, n - k + 1))


def _grid_upper(k, n, w, alpha=0.05, m=2001):
    """Brute force for two or three strata: last stratum solved exactly given the others."""
    w = np.asarray(w, float) / np.sum(w)
    la = math.log(alpha)
    best = -1.0
    grid = np.linspace(0, 1, m)
    L = len(k)

    def last(rem):          # largest p_L with g_L(p_L) >= rem
        if rem > 0:
            return None
        if k[-1] >= n[-1]:
            return 1.0
        a = math.exp(rem)   # need cdf(k; n, p) >= a  ->  p <= Clopper-Pearson-type root
        return float(stats.beta.ppf(1 - a, k[-1] + 1, n[-1] - k[-1]))

    if L == 2:
        g0 = _g(grid, k[0], n[0])
        for p0, a0 in zip(grid, g0):
            pl = last(la - a0)
            if pl is not None:
                best = max(best, w[0] * p0 + w[1] * pl)
    else:
        g0 = _g(grid, k[0], n[0]); g1 = _g(grid, k[1], n[1])
        for p0, a0 in zip(grid, g0):
            if a0 < la:
                break
            for p1, a1 in zip(grid, g1):
                if a0 + a1 < la:
                    break
                pl = last(la - a0 - a1)
                best = max(best, w[0] * p0 + w[1] * p1 + w[2] * pl)
    return best


def _slsqp_upper(k, n, w, alpha=0.05, starts=12, seed=0):
    w = np.asarray(w, float) / np.sum(w)
    la = math.log(alpha)
    rng = np.random.default_rng(seed)
    best = -1.0
    cons = {"type": "ineq", "fun": lambda p: sum(_g(min(max(pi, 0), 1 - 1e-12), ki, ni)
                                                 for pi, ki, ni in zip(p, k, n)) - la}
    for _ in range(starts):
        x0 = rng.uniform(0, 0.3, len(k)) * 0.1
        r = optimize.minimize(lambda p: -np.dot(w, p), x0, method="SLSQP", constraints=[cons],
                              bounds=[(0, 1 - 1e-9)] * len(k), options={"maxiter": 500, "ftol": 1e-13})
        if r.success and cons["fun"](r.x) > -1e-9:
            best = max(best, -r.fun)
    return best


def self_test(verbose=True):
    out = {"one_stratum": [], "grid": [], "slsqp": []}
    for k, n in [(0, 64), (0, 32), (3, 40), (34, 64), (64, 64), (1, 7), (10, 10), (0, 1)]:
        u, _ = exact_upper([k], [n], [1.0]); lo, _ = exact_lower([k], [n], [1.0])
        cu, cl = clopper_pearson_upper(k, n), clopper_pearson_lower(k, n)
        out["one_stratum"].append({"k": k, "n": n, "upper": u, "cp_upper": cu, "lower": lo, "cp_lower": cl})
        assert abs(u - cu) < 1e-9 and abs(lo - cl) < 1e-9, (k, n, u, cu, lo, cl)
    rng = np.random.default_rng(82)
    for L in (2, 2, 2, 2, 3, 3, 3):
        n = rng.integers(5, 70, L); k = [int(rng.integers(0, max(1, ni // 4))) for ni in n]
        w = rng.uniform(0.02, 1, L)
        u, p = exact_upper(k, n, w)
        gv = _grid_upper(list(k), list(n), w, m=4001 if L == 2 else 401)
        out["grid"].append({"k": list(map(int, k)), "n": list(map(int, n)), "w": list(map(float, w)), "kkt": u, "grid": gv})
        assert gv <= u + 1e-9 and u - gv < (2e-3 if L == 2 else 1.5e-2), (k, n, w, u, gv)
    for L in (4, 6, 6, 9):
        n = rng.integers(5, 70, L); k = [int(rng.integers(0, 3)) for _ in n]
        w = rng.uniform(0.001, 1, L) ** 3
        u, p = exact_upper(k, n, w)
        sv = _slsqp_upper(list(map(int, k)), list(map(int, n)), w)
        out["slsqp"].append({"k": list(map(int, k)), "n": list(map(int, n)), "w": list(map(float, w)), "kkt": u, "slsqp": sv})
        assert sv <= u + 1e-7 and u - sv < 1e-4, (k, n, w, u, sv)
    # the two numbers quoted for the bound in 080/README.md section 4 reading 5 are for
    # development weights that this script does not have; not checked here.
    if verbose:
        for key, rows in out.items():
            for r in rows:
                print(key, r)
        print("exact_bound self-test passed")
    return out


if __name__ == "__main__":
    self_test()
