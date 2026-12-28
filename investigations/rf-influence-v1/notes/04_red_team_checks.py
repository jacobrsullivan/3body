#!/usr/bin/env python3
"""Supporting calculations for notes/04_red_team_design_review.md.

Four small, self-contained checks. None of them is a campaign result; they only put
numbers on arguments made in the red-team note. Units: G = 1.

  A. Figure-eight (three equal masses, planar): Floquet multipliers from the variational
     equations, and the same numbers from truncated Hill matrices built from the Fourier
     coefficients of the tidal tensor. Shows (i) the two are the same calculation in the
     limit, (ii) what truncation does to the eight trivial multipliers.
  B. Size of the integral that appears in the sufficient condition for convergence of the
     Magnus series, for the same orbit.
  C. Multiple comparisons: best score among many candidates that have no signal.
  D. Leakage: random split against split by family on synthetic family-structured data.

Run:  <python> notes/04_red_team_checks.py   (writes notes/04_red_team_checks_output.json)
Needs numpy and scipy only. Seeds are fixed.
"""
import json
import sys
from pathlib import Path

import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import least_squares, minimize_scalar
from scipy.stats import rankdata

HERE = Path(__file__).resolve().parent
OUT = {}

# --------------------------------------------------------------------------------------
# A. Figure-eight: monodromy against truncated Hill matrices
# --------------------------------------------------------------------------------------
# Starting state as printed in reports/Three body regularity hypothesis.md (Simo's values,
# velocity and period refined there). Refined again below because only 8-10 digits are printed.
X1 = np.array([0.97000436, -0.24308753])
V1_GUESS = np.array([0.4662036841, 0.4323657309])
T_GUESS = 6.3259140098
PAIRS = [(0, 1), (0, 2), (1, 2)]


def accel_and_hessian(q):
    """q: (3,2) positions, unit masses. Returns acceleration (6,) and A = d(acc)/dq (6,6)."""
    acc = np.zeros((3, 2))
    A = np.zeros((6, 6))
    for i, j in PAIRS:
        d = q[j] - q[i]
        r2 = d @ d
        r = np.sqrt(r2)
        acc[i] += d / r**3
        acc[j] -= d / r**3
        # block = d(acc_i)/d(q_j) = I/r^3 - 3 d d^T / r^5
        blk = np.eye(2) / r**3 - 3.0 * np.outer(d, d) / r**5
        si, sj = slice(2 * i, 2 * i + 2), slice(2 * j, 2 * j + 2)
        A[si, sj] += blk
        A[sj, si] += blk
        A[si, si] -= blk
        A[sj, sj] -= blk
    return acc.ravel(), A


def rhs(t, y):
    q = y[:6].reshape(3, 2)
    acc, _ = accel_and_hessian(q)
    return np.concatenate([y[6:12], acc])


def rhs_var(t, y):
    q = y[:6].reshape(3, 2)
    acc, A = accel_and_hessian(q)
    Phi = y[12:].reshape(12, 12)
    B = np.zeros((12, 12))
    B[:6, 6:] = np.eye(6)
    B[6:, :6] = A
    return np.concatenate([y[6:12], acc, (B @ Phi).ravel()])


def state0(v1):
    q = np.concatenate([X1, -X1, [0.0, 0.0]])
    v = np.concatenate([v1, v1, -2.0 * v1])
    return np.concatenate([q, v])


TOL = dict(method="DOP853", rtol=1e-13, atol=1e-13)


def closure(p):
    y0 = state0(p[:2])
    sol = solve_ivp(rhs, (0.0, p[2]), y0, **TOL)
    return sol.y[:, -1] - y0


fit = least_squares(closure, np.concatenate([V1_GUESS, [T_GUESS]]), xtol=1e-15, ftol=1e-15, gtol=1e-15)
v1, T = fit.x[:2], fit.x[2]
w = 2.0 * np.pi / T
y0 = state0(v1)
A_out = {"T": T, "v1": v1.tolist(), "closure_max_abs": float(np.max(np.abs(closure(fit.x))))}

# Monodromy from the variational equations
sol = solve_ivp(rhs_var, (0.0, T), np.concatenate([y0, np.eye(12).ravel()]), **TOL)
M = sol.y[12:, -1].reshape(12, 12)
J = np.block([[np.zeros((6, 6)), np.eye(6)], [-np.eye(6), np.zeros((6, 6))]])
A_out["symplectic_residual_max_abs"] = float(np.max(np.abs(M.T @ J @ M - J)))
lam = np.linalg.eigvals(M)
# split: the 4 eigenvalues farthest from +1 are the non-trivial ones
order = np.argsort(-np.abs(lam - 1.0))
nontriv, triv = lam[order[:4]], lam[order[4:]]
nu_true = np.sort(np.abs(np.angle(nontriv)) / (2 * np.pi))[::2]  # one per conjugate pair
A_out["monodromy"] = {
    "nontrivial_abs_minus_1_max": float(np.max(np.abs(np.abs(nontriv) - 1.0))),
    "stability_angles_over_2pi": nu_true.tolist(),
    "trivial_max_abs_lambda_minus_1": float(np.max(np.abs(triv - 1.0))),
    "note": "eight trivial multipliers are exactly 1 in exact arithmetic; scatter is numerical",
}

# Fourier coefficients of the first-order system matrix B(t) = [[0, I], [A(t), 0]]
NS = 2048
ts = np.linspace(0.0, T, NS, endpoint=False)
dense = solve_ivp(rhs, (0.0, T), y0, t_eval=ts, **TOL)
A_t = np.array([accel_and_hessian(dense.y[:6, k].reshape(3, 2))[1] for k in range(NS)])
A_hat = np.fft.fft(A_t, axis=0) / NS  # A_hat[j] multiplies exp(+i j w t); negative j wrap


def a_hat(j):
    return A_hat[j % NS]


A0 = a_hat(0).real
A_out["time_averaged_tidal_tensor_eigs"] = np.sort(np.linalg.eigvalsh(0.5 * (A0 + A0.T))).tolist()
harm = np.array([np.linalg.norm(a_hat(j), 2) for j in range(0, 41)])
A_out["tidal_harmonic_2norms_j0_to_40"] = harm.tolist()


def hill_exponents(N, K=None):
    """Eigenvalues mu of the Hill matrix with Bloch blocks k = -N..N, keeping tidal
    harmonics |j| <= K (default: all that fit, |j| <= 2N). Returns those in |Im mu| <= w/2."""
    n = 2 * N + 1
    H = np.zeros((12 * n, 12 * n), dtype=complex)
    for a, k in enumerate(range(-N, N + 1)):
        for b, l in enumerate(range(-N, N + 1)):
            j = k - l
            blk = np.zeros((12, 12), dtype=complex)
            if K is None or abs(j) <= K:
                blk[6:, :6] = a_hat(j)
            if j == 0:
                blk[:6, 6:] = np.eye(6)
                blk -= 1j * k * w * np.eye(12)
            H[12 * a:12 * a + 12, 12 * b:12 * b + 12] = blk
    mu = np.linalg.eigvals(H)
    return mu[np.abs(mu.imag) <= 0.5 * w]


def summarise(mu):
    """Compare strip eigenvalues with the monodromy result."""
    out = {"n_in_strip": int(mu.size)}
    if mu.size < 4:
        return out
    target = np.concatenate([nu_true, -nu_true]) * w  # Im mu of non-trivial exponents
    # non-trivial candidates: for each target take the nearest eigenvalue in the complex plane
    idx = [int(np.argmin(np.abs(mu - 1j * tg))) for tg in target]
    nt = mu[idx]
    rest = np.delete(mu, list(set(idx)))
    out["nontrivial_angle_error_max"] = float(np.max(np.abs(nt.imag / w - target / w)))
    out["nontrivial_abs_real_part_times_T_max"] = float(np.max(np.abs(nt.real)) * T)
    out["remaining_count"] = int(rest.size)
    if rest.size:
        out["remaining_abs_mu_times_T_max"] = float(np.max(np.abs(rest)) * T)
        out["remaining_abs_real_part_times_T_max"] = float(np.max(np.abs(rest.real)) * T)
    return out


A_out["hill_vs_N_all_harmonics"] = {str(N): summarise(hill_exponents(N)) for N in (2, 4, 6, 8, 12, 16, 24, 32, 48)}
A_out["hill_vs_K_at_N48"] = {str(K): summarise(hill_exponents(48, K)) for K in (0, 1, 2, 3, 4, 6, 8, 12, 16, 24, 32)}
# raw strip spectra for the low-K cases, so the reader can see what "prediction" means there
A_out["hill_strip_spectrum_times_T_low_K"] = {
    str(K): sorted([[float(z.real * T), float(z.imag / w)] for z in hill_exponents(48, K)],
                   key=lambda p: (-abs(p[0]), p[1]))[:12]
    for K in (0, 2, 4, 8)
}
# raw strip spectra at selected truncations: [real part x T, imaginary part / w], sorted by angle
def _spec(mu):
    return sorted([[float(z.real * T), float(z.imag / w)] for z in mu], key=lambda p: (p[1], p[0]))


A_out["hill_strip_spectrum_selected"] = {
    "N6": _spec(hill_exponents(6)), "N8": _spec(hill_exponents(8)), "N12": _spec(hill_exponents(12)),
    "K12_N48": _spec(hill_exponents(48, 12)), "K16_N48": _spec(hill_exponents(48, 16)),
    "K24_N48": _spec(hill_exponents(48, 24)),
}
OUT["A_figure_eight_hill_vs_monodromy"] = A_out

# --------------------------------------------------------------------------------------
# B. Magnus series: the integral in the sufficient convergence condition
# --------------------------------------------------------------------------------------
normA = np.array([np.linalg.norm(A_t[k], 2) for k in range(NS)])


def integral_for_scale(s):
    # B_s = [[0, s I], [A/s, 0]] (velocities rescaled by constant s); ||B_s||_2 = max(s, ||A||/s)
    return float(np.mean(np.maximum(s, normA / s)) * T)


best = minimize_scalar(integral_for_scale, bounds=(0.05, 20.0), method="bounded")
OUT["B_magnus_condition"] = {
    "integral_norm_B_unscaled": integral_for_scale(1.0),
    "integral_norm_B_best_constant_scaling": float(best.fun),
    "best_scale": float(best.x),
    "pi": float(np.pi),
    "tidal_norm_min_max": [float(normA.min()), float(normA.max())],
    "note": "condition integral < pi is sufficient, not necessary; exceeding it does not prove divergence",
}

# --------------------------------------------------------------------------------------
# C. Multiple comparisons with no signal
# --------------------------------------------------------------------------------------
rng = np.random.default_rng(20261224)


def auc(scores, labels):
    r = rankdata(scores)
    n1 = labels.sum()
    n0 = labels.size - n1
    return (r[labels == 1].sum() - n1 * (n1 + 1) / 2) / (n1 * n0)


def best_tuned_accuracy(scores, labels):
    """Best accuracy over all thresholds and both signs, tuned on the scored data itself."""
    o = np.argsort(scores)
    lab = labels[o]
    n = lab.size
    # predict 1 above the cut: correct = zeros below + ones above
    zeros_below = np.concatenate([[0], np.cumsum(lab == 0)])
    ones_above = lab.sum() - np.concatenate([[0], np.cumsum(lab == 1)])
    acc = (zeros_below + ones_above) / n
    return max(acc.max(), (1 - acc).max())


C_out = {}
REPS = 2000
for n_units in (20, 40, 100):
    labels = np.array([0, 1] * (n_units // 2))
    row = {}
    for n_cand in (1, 10, 50, 200):
        best_auc = np.empty(REPS)
        best_acc = np.empty(REPS)
        for rep in range(REPS):
            S = rng.standard_normal((n_cand, n_units))
            aucs = np.array([auc(s, labels) for s in S])
            best_auc[rep] = np.max(np.maximum(aucs, 1 - aucs))
            best_acc[rep] = max(best_tuned_accuracy(s, labels) for s in S) if n_cand <= 50 else np.nan
        row[str(n_cand)] = {
            "best_auc_median": float(np.median(best_auc)),
            "best_auc_95th": float(np.quantile(best_auc, 0.95)),
            "best_tuned_accuracy_median": None if n_cand > 50 else float(np.median(best_acc)),
        }
    C_out[str(n_units)] = row
OUT["C_multiple_comparisons_null"] = {
    "description": "independent balanced test units; candidates are pure noise; sign of the score "
                   "chosen after the fact; 2000 repetitions",
    "by_n_units_then_n_candidates": C_out,
}

# --------------------------------------------------------------------------------------
# D. Leakage: random split against family split, synthetic data
# --------------------------------------------------------------------------------------
# 40 families of 50 members. Each family is a tight cluster in a 4-d feature space and has ONE
# label for all members, drawn by a fair coin that is independent of the features. So there is
# nothing to learn that transfers between families: the honest score is 0.5.
def one_nn_accuracy(Xtr, ytr, Xte, yte):
    d = ((Xte[:, None, :] - Xtr[None, :, :]) ** 2).sum(-1)
    return float((ytr[d.argmin(1)] == yte).mean())


res_random, res_family = [], []
for rep in range(200):
    F, m = 40, 50
    centres = rng.standard_normal((F, 4)) * 3.0
    fam_label = rng.integers(0, 2, F)
    X = np.repeat(centres, m, axis=0) + 0.3 * rng.standard_normal((F * m, 4))
    y = np.repeat(fam_label, m)
    g = np.repeat(np.arange(F), m)
    perm = rng.permutation(F * m)
    te, tr = perm[: F * m // 20], perm[F * m // 20:]  # random 5% test share
    res_random.append(one_nn_accuracy(X[tr], y[tr], X[te], y[te]))
    held = rng.permutation(F)[: F // 5]  # hold out 8 whole families
    mte = np.isin(g, held)
    res_family.append(one_nn_accuracy(X[~mte], y[~mte], X[mte], y[mte]))
OUT["D_leakage_synthetic"] = {
    "description": "40 families x 50 members, one coin-flip label per family, 1-nearest-neighbour",
    "random_5pct_split_accuracy_mean": float(np.mean(res_random)),
    "family_held_out_accuracy_mean": float(np.mean(res_family)),
    "family_held_out_accuracy_sd_over_reps": float(np.std(res_family)),
}

OUT["environment"] = {"python": sys.version.split()[0], "numpy": np.__version__}
import scipy  # noqa: E402

OUT["environment"]["scipy"] = scipy.__version__
(HERE / "04_red_team_checks_output.json").write_text(json.dumps(OUT, indent=1))
print(json.dumps(OUT, indent=1))
