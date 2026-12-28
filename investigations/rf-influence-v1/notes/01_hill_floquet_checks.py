"""Numerical checks backing notes/01_hill_floquet_effective_field.md.

Run:  .env/bin/python notes/01_hill_floquet_checks.py [1 2 3 4 5 6]   (all six checks: about 5 minutes; give numbers to run a subset)
Needs numpy + scipy only.  Units G = 1.  Fourier convention  A(t) = sum_k A_k exp(i k W t),  W = 2 pi / T.
Every block prints the quantity that the note quotes; nothing is written to disk.
"""
import numpy as np
import scipy.linalg as la
from scipy.integrate import solve_ivp

np.set_printoptions(precision=12, linewidth=160, suppress=False)
RT, AT = 1e-12, 1e-13


# ---------------------------------------------------------------- generic tools
def monodromy(Afun, n, T, cplx=False):
    """Phi(T) for z' = A(t) z by direct integration (the reference answer)."""
    dt = complex if cplx else float
    def rhs(t, y):
        return (Afun(t) @ y.reshape(n, n)).ravel()
    s = solve_ivp(rhs, (0.0, T), np.eye(n, dtype=dt).ravel(), method="DOP853", rtol=RT, atol=AT)
    return s.y[:, -1].reshape(n, n)


def hill_matrix(Ak, W, N):
    """First-order Hill matrix. Ak: dict k -> n x n complex Fourier coefficient. Block (k,m) = A_{k-m} - i k W delta_km."""
    n = Ak[0].shape[0]
    H = np.zeros(((2 * N + 1) * n, (2 * N + 1) * n), complex)
    for k in range(-N, N + 1):
        for m in range(-N, N + 1):
            if (k - m) in Ak:
                H[(k + N) * n:(k + N + 1) * n, (m + N) * n:(m + N + 1) * n] = Ak[k - m]
        H[(k + N) * n:(k + N + 1) * n, (k + N) * n:(k + N + 1) * n] -= 1j * k * W * np.eye(n)
    return H


def central_exponents(H, n, N, W, how="centroid"):
    """Pick n Floquet exponents out of the n(2N+1) eigenvalues of the truncated Hill matrix.
    how='strip'    : the n eigenvalues with smallest |Im|   (eigenvalue criterion)
    how='centroid' : the n eigenvectors whose harmonic centroid is closest to 0 (Lazarus-Thomas criterion)"""
    w, V = la.eig(H)
    if how == "strip":
        idx = np.argsort(np.abs(w.imag))[:n]
    else:
        ks = np.repeat(np.arange(-N, N + 1), n)
        wt = np.abs(V) ** 2
        cen = (ks[:, None] * wt).sum(0) / wt.sum(0)
        idx = np.argsort(np.abs(cen))[:n]
    return w[idx]


def fourier_coeffs(samples):
    """samples[j] = F(t_j), t_j = j T / Ns.  Returns function k -> F_k (complex), aliasing-free for |k| << Ns/2."""
    Ns = samples.shape[0]
    F = np.fft.fft(samples, axis=0) / Ns
    return lambda k: F[k % Ns]


def mult_dist(mu_set, M, T):
    """max over eigenvalues of M of the distance to the nearest exp(mu T)."""
    rho = np.exp(np.asarray(mu_set) * T)
    return max(np.min(np.abs(rho - x)) for x in la.eigvals(M))


# ---------------------------------------------------------------- CHECK 1: Hill matrix vs monodromy, generic system
def check1():
    print("\n=== CHECK 1: truncated Hill matrix vs monodromy, generic non-Hamiltonian 4x4 system, harmonics |k|<=3 ===")
    rng = np.random.default_rng(1)
    n, T = 4, 2.0
    W = 2 * np.pi / T
    Ak = {0: 0.6 * rng.standard_normal((n, n)).astype(complex)}
    for k in (1, 2, 3):
        C = 0.5 * (rng.standard_normal((n, n)) + 1j * rng.standard_normal((n, n))) / k
        Ak[k], Ak[-k] = C, C.conj()
    Afun = lambda t: sum((Ak[k] * np.exp(1j * k * W * t)) for k in Ak).real
    M = monodromy(Afun, n, T)
    print("  N   err(strip)   err(centroid)     [err = max_j min_l |rho_j(M) - exp(mu_l T)|]")
    for N in (2, 4, 6, 8, 12, 16, 24, 32):
        H = hill_matrix(Ak, W, N)
        print(f" {N:3d}  {mult_dist(central_exponents(H, n, N, W, 'strip'), M, T):.2e}     "
              f"{mult_dist(central_exponents(H, n, N, W, 'centroid'), M, T):.2e}")
    # the edge eigenvalues are NOT approximations of anything
    N = 16
    w = la.eigvals(hill_matrix(Ak, W, N))
    mu = central_exponents(hill_matrix(Ak, W, 32), n, 32, W)
    d = np.array([np.min(np.abs((x - mu + 0.5j * W).imag % W - 0.5 * W + 1j * 0) + np.abs((x - mu).real)) for x in w])
    order = np.argsort(np.abs(w.imag))
    print(f"  N=16: distance of each Hill eigenvalue to the exact lattice mu_j + i k W, by |Im| rank: "
          f"first 8 max {d[order[:8]].max():.1e}, middle (rank 60-68) max {d[order[60:68]].max():.1e}, last 8 max {d[order[-8:]].max():.1e}")
    # sorting-free projection (Bayer & Leine 2023, eqs 35-37):  M ~ [exp(H_N T)]_(row block k=0) . (I; I; ...; I)
    print("  sorting-free projection  M ~ C exp(H_N T) W  (Bayer-Leine):  N, max|M_proj - M|")
    for N in (4, 8, 16, 32):
        E = la.expm(hill_matrix(Ak, W, N) * T)
        Mp = sum(E[N * n:(N + 1) * n, k * n:(k + 1) * n] for k in range(2 * N + 1))
        print(f"   N={N:3d}  {np.max(np.abs(Mp - M)):.2e}")
    # Hamiltonian structure of the truncation: for A = J S(t), S real symmetric, calJ H_N is Hermitian
    Jn = np.block([[np.zeros((2, 2)), np.eye(2)], [-np.eye(2), np.zeros((2, 2))]])
    Sk = {0: (lambda X: X + X.T)(rng.standard_normal((4, 4))).astype(complex)}
    for k in (1, 2):
        C = (lambda X: X + X.T)(rng.standard_normal((4, 4)) + 1j * rng.standard_normal((4, 4)))
        Sk[k], Sk[-k] = C, C.conj()
    HH = hill_matrix({k: Jn @ Sk[k] for k in Sk}, W, 6)
    G = np.kron(np.eye(13), Jn) @ HH
    wH = la.eigvals(HH)
    print(f"  Hamiltonian truncation: |calJ H_N - (calJ H_N)^dagger| = {la.norm(G - G.conj().T):.1e};"
          f"  spectrum symmetric under mu -> -conj(mu): max mismatch = {max(np.min(np.abs(wH + np.conj(x))) for x in wH):.1e}")
    # determinant identity (Hu & Wang 2016, Thm 1.1 with S = I):
    #   lim_N det(nu - H_N) / prod_{k=1..N} (k W)^(2n)  =  (-1)^n T^-n exp(-n nu T/2) exp(-1/2 int tr A) det(M - exp(nu T))
    nu = 0.37 + 0.21j
    rhs = (-1) ** n * T ** (-n) * np.exp(-n * nu * T / 2) * np.exp(-0.5 * T * np.trace(Ak[0])) * la.det(M - np.exp(nu * T) * np.eye(n))
    print("  determinant identity for first-order systems (Hu-Wang Thm 1.1, S=I): relative error of truncated LHS")
    prev = None
    for N in (8, 16, 32, 64, 128):
        H = hill_matrix(Ak, W, N)
        sgn, logdet = np.linalg.slogdet(nu * np.eye(H.shape[0]) - H)
        lhs = sgn * np.exp(logdet - 2 * n * np.sum(np.log(np.arange(1, N + 1) * W)))
        err = abs(lhs / rhs - 1)
        print(f"   N={N:4d}  rel.err = {err:.3e}" + ("" if prev is None else f"   ratio to previous = {prev / err:.2f}  (2.00 means O(1/N))"))
        prev = err


# ---------------------------------------------------------------- CHECK 2: Whittaker-Watson and second-order determinant
def check2():
    print("\n=== CHECK 2: scalar Hill equation u'' + (th0 + 2 th1 cos 2z + 2 th2 cos 4z) u = 0, period pi ===")
    th = {0: 1.7, 1: 0.45, 2: -0.2}
    T = np.pi
    Afun = lambda z: np.array([[0.0, 1.0], [-(th[0] + 2 * th[1] * np.cos(2 * z) + 2 * th[2] * np.cos(4 * z)), 0.0]])
    M = monodromy(Afun, 2, T)
    tr = np.trace(M)                      # = 2 cosh(mu pi)
    lhs_exact = (1 - tr / 2) / 2          # sin^2(pi i mu / 2) = (1 - cosh(pi mu))/2
    for N in (5, 10, 20, 40, 80):
        idx = np.arange(-N, N + 1)
        D = np.eye(2 * N + 1)
        for a, m in enumerate(idx):
            for b, nn in enumerate(idx):
                if m != nn and abs(m - nn) in th:
                    D[a, b] = -th[abs(m - nn)] / (4 * m * m - th[0])
        val = la.det(D) * np.sin(np.pi * np.sqrt(th[0]) / 2) ** 2
        print(f"   N={N:3d}  Delta(0) sin^2(pi sqrt(th0)/2) = {val:.12f}   sin^2(i pi mu/2) from monodromy = {lhs_exact:.12f}   diff = {abs(val - lhs_exact):.2e}")

    print("\n=== CHECK 2b: second-order SYSTEM q'' + K(t) q = 0 (d = 3, K symmetric, harmonics |k|<=2): ratio form of the Hill determinant ===")
    rng = np.random.default_rng(5)
    d, T = 3, 1.3
    W = 2 * np.pi / T
    sym = lambda X: (X + X.T) / 2
    Kk = {0: sym(rng.standard_normal((d, d))) + 6 * np.eye(d)}
    for k in (1, 2):
        C = sym(rng.standard_normal((d, d))) + 1j * sym(rng.standard_normal((d, d)))
        Kk[k], Kk[-k] = 2.0 * C / k, 2.0 * C.conj() / k
    Kfun = lambda t: sum(Kk[k] * np.exp(1j * k * W * t) for k in Kk).real
    Afun = lambda t: np.block([[np.zeros((d, d)), np.eye(d)], [-Kfun(t), np.zeros((d, d))]])
    M = monodromy(Afun, 2 * d, T)
    kap = la.eigvalsh(Kk[0].real)
    for nu in (0.3 + 0.4j, 0.0, 1j * 0.9):
        rho = np.exp(nu * T)
        exact = rho ** (-d) * la.det(M - rho * np.eye(2 * d))
        ref = np.prod(rho + 1 / rho - 2 * np.cos(np.sqrt(kap.astype(complex)) * T))
        out = []
        for N in (4, 8, 16, 32, 64):
            Q = np.zeros(((2 * N + 1) * d, (2 * N + 1) * d), complex)
            for k in range(-N, N + 1):
                Dk = la.inv((nu + 1j * k * W) ** 2 * np.eye(d) + Kk[0])
                for m in range(-N, N + 1):
                    if k == m:
                        Q[(k + N) * d:(k + N + 1) * d, (m + N) * d:(m + N + 1) * d] = np.eye(d)
                    elif (k - m) in Kk:
                        Q[(k + N) * d:(k + N + 1) * d, (m + N) * d:(m + N + 1) * d] = Dk @ Kk[k - m]
            out.append(abs(la.det(Q) * ref / exact - 1))
        print(f"   nu={nu}:  rel.err of  prod_j(rho+1/rho-2cos(sqrt(kappa_j)T)) * det(I + D^-1 Ktilde)_N  vs  rho^-d det(M-rho):")
        print("      N=4,8,16,32,64 :", "  ".join(f"{e:.2e}" for e in out),
              "   successive ratios:", "  ".join(f"{out[i] / out[i + 1]:.1f}" for i in range(len(out) - 1)), "(8 means O(N^-3))")


# ---------------------------------------------------------------- CHECK 3: tongue width (combination resonance)
def check3():
    print("\n=== CHECK 3: first-order tongue of the sum resonance W = w1 + w2,  q'' + (K0 + eps C cos W t) q = 0 ===")
    w1, w2, c = 1.0, 1.7, 0.8
    K0 = np.diag([w1 ** 2, w2 ** 2])
    C = np.array([[0.3, c], [c, -0.5]])
    def growth(eps, W):
        T = 2 * np.pi / W
        Afun = lambda t: np.block([[np.zeros((2, 2)), np.eye(2)], [-(K0 + eps * C * np.cos(W * t)), np.zeros((2, 2))]])
        return np.log(np.max(np.abs(la.eigvals(monodromy(Afun, 4, T))))) / T
    for eps in (0.02, 0.01, 0.005):
        half_pred = eps * abs(c) / (2 * np.sqrt(w1 * w2))      # eps |K^(1)_12| / sqrt(w1 w2), K^(1) = C/2
        s_pred = eps * abs(c) / (4 * np.sqrt(w1 * w2))
        # locate the tongue edges by bisection on the growth rate
        Wc = w1 + w2
        def edge(sign):
            a, b = Wc, Wc + sign * 3 * half_pred
            for _ in range(40):
                m = 0.5 * (a + b)
                if growth(eps, m) > 1e-7: a = m
                else: b = m
            return 0.5 * (a + b)
        lo, hi = edge(-1), edge(+1)
        s_num = max(growth(eps, x) for x in np.linspace(lo, hi, 21))
        print(f"   eps={eps}: half-width numeric {(hi - lo) / 2:.6e}  predicted {half_pred:.6e}  (ratio {(hi - lo) / 2 / half_pred:.4f});"
              f"  max growth numeric {s_num:.6e}  predicted {s_pred:.6e}  (ratio {s_num / s_pred:.4f});  centre shift {(hi + lo) / 2 - Wc:+.2e}")
    eps = 0.02
    Wd = w2 - w1
    print(f"   difference resonance W = w2 - w1 = {Wd}: max growth rate over |dW| <= 0.03 at eps=0.02: "
          f"{max(growth(eps, x) for x in np.linspace(Wd - 0.03, Wd + 0.03, 25)):.2e}  (expected 0: same Krein signature)")


# ---------------------------------------------------------------- CHECK 4: high-frequency (van Vleck) expansion in Fourier coefficients
def hfe_terms(Ak, W):
    """F1, F2, F3 of the t0-independent (van Vleck) effective generator for z' = A(t) z, in terms of A_k."""
    ks = [k for k in Ak if k != 0]
    com = lambda X, Y: X @ Y - Y @ X
    Z = np.zeros_like(Ak[0])
    F1 = Ak[0].copy()
    F2 = Z.copy()
    for m in ks:
        if m > 0 and -m in Ak:
            F2 = F2 + (1j / (m * W)) * com(Ak[m], Ak[-m])
    F3 = Z.copy()
    for m in ks:
        if -m in Ak:
            F3 = F3 - com(Ak[-m], com(Ak[0], Ak[m])) / (2 * m * m * W * W)
        for mp in ks:
            if mp != m and (mp - m) in Ak and -mp in Ak:
                F3 = F3 - com(Ak[-mp], com(Ak[mp - m], Ak[m])) / (3 * m * mp * W * W)
    return F1, F2, F3


def check4():
    print("\n=== CHECK 4: van Vleck / high-frequency expansion written with A_k: error of exp(T mu) spectrum vs order ===")
    rng = np.random.default_rng(3)
    n = 4
    A0 = 0.7 * rng.standard_normal((n, n))
    C1 = 0.6 * (rng.standard_normal((n, n)) + 1j * rng.standard_normal((n, n)))
    C2 = 0.4 * (rng.standard_normal((n, n)) + 1j * rng.standard_normal((n, n)))
    Ak = {0: A0.astype(complex), 1: C1, -1: C1.conj(), 2: C2, -2: C2.conj()}
    print("    W      int||A||dt   err(F1)     err(F1+F2)   err(F1+F2+F3)   [err = max_j min_l |mu_j(exact) - eig_l|, exact from log(M)/T]")
    prev = None
    for W in (20.0, 40.0, 80.0, 160.0):
        T = 2 * np.pi / W
        Afun = lambda t: sum(Ak[k] * np.exp(1j * k * W * t) for k in Ak).real
        M = monodromy(Afun, n, T)
        mu = np.log(la.eigvals(M).astype(complex)) / T          # |mu| << W/2 here, principal log is right
        F1, F2, F3 = hfe_terms(Ak, W)
        errs = []
        for F in (F1, F1 + F2, F1 + F2 + F3):
            e = la.eigvals(F)
            errs.append(max(np.min(np.abs(e - x)) for x in mu))
        nrm = np.mean([la.norm(Afun(t), 2) for t in np.linspace(0, T, 400, endpoint=False)]) * T
        line = f"   {W:6.1f}  {nrm:8.4f}   " + "   ".join(f"{e:.3e}" for e in errs)
        if prev is not None:
            line += "    ratios " + " ".join(f"{p / e:5.1f}" for p, e in zip(prev, errs)) + "  (expect 2, 4, 8)"
        print(line)
        prev = errs
    # matrix pseudo-potential: for A = [[0, I], [-K(t), 0]] the series gives F2 = 0 and
    #   F1+F2+F3 = [[0, I], [-K_eff, 0]],  K_eff = K_0 + (2/W^2) sum_{m>=1} ((Re K_m)^2 + (Im K_m)^2) / m^2
    d, W = 3, 5.0
    sym = lambda X: (X + X.T) / 2
    Kk = {0: sym(rng.standard_normal((d, d))).astype(complex)}
    for k in (1, 2, 3):
        Kk[k] = sym(rng.standard_normal((d, d))) + 1j * sym(rng.standard_normal((d, d)))
        Kk[-k] = Kk[k].conj()
    Z, I = np.zeros((d, d)), np.eye(d)
    AkK = {k: np.block([[Z, I if k == 0 else Z], [-Kk[k], Z]]).astype(complex) for k in Kk}
    F1, F2, F3 = hfe_terms(AkK, W)
    Keff = Kk[0] + (2 / W ** 2) * sum((Kk[m].real @ Kk[m].real + Kk[m].imag @ Kk[m].imag) / m ** 2 for m in (1, 2, 3))
    target = np.block([[Z, I], [-Keff, Z]])
    print(f"   matrix pseudo-potential identity: |F2| = {la.norm(F2):.1e},  |F1+F2+F3 - [[0,I],[-K_eff,0]]| = {la.norm(F1 + F2 + F3 - target):.1e}")
    # Kapitza / Paul trap: x'' + (a - 2 q cos 2 tau) x = 0
    a, q, W = 0.03, 0.2, 2.0
    A0 = np.array([[0, 1], [-a, 0]], complex)
    B = np.array([[0, 0], [q, 0]], complex)
    F1, F2, F3 = hfe_terms({0: A0, 1: B, -1: B}, W)
    F = F1 + F2 + F3
    M = monodromy(lambda t: np.array([[0.0, 1.0], [-(a - 2 * q * np.cos(2 * t)), 0.0]]), 2, np.pi)
    beta_exact = np.arccos(np.trace(M) / 2) / np.pi * 1.0     # mu = i beta (tau units), cos(pi beta)=tr/2
    print(f"   Mathieu a={a}, q={q}:  F1+F2+F3 = {F.real.tolist()}  -> beta^2 = {(-F[1, 0]).real:.6f}  (a + q^2/2 = {a + q * q / 2:.6f});"
          f"  beta from F {np.sqrt((-F[1, 0]).real):.6f}, exact {beta_exact:.6f}")


# ---------------------------------------------------------------- CHECK 5: planar three-body, figure-eight
def three_body_rhs(m):
    m = np.asarray(m, float)
    def acc(q):            # q: (3, dim)
        a = np.zeros_like(q)
        for i in range(3):
            for j in range(3):
                if i != j:
                    r = q[i] - q[j]
                    a[i] -= m[j] * r / np.dot(r, r) ** 1.5
        return a
    return acc


def tidal_K(q, m):
    """Mass-weighted tidal matrix K (3*dim x 3*dim, symmetric):  xi'' = -K xi,  xi_i = sqrt(m_i) dq_i."""
    dim = q.shape[1]
    K = np.zeros((3 * dim, 3 * dim))
    for i in range(3):
        for j in range(3):
            if i == j:
                continue
            r = q[i] - q[j]
            d = np.sqrt(np.dot(r, r))
            Tij = (np.eye(dim) - 3 * np.outer(r, r) / d ** 2) / d ** 3
            K[i * dim:(i + 1) * dim, i * dim:(i + 1) * dim] += m[j] * Tij
            K[i * dim:(i + 1) * dim, j * dim:(j + 1) * dim] -= np.sqrt(m[i] * m[j]) * Tij
    return K


def integrate_orbit(y0, m, T, t_eval=None, with_var=False):
    dim = 2
    acc = three_body_rhs(m)
    n = 12
    def rhs(t, y):
        q = y[:6].reshape(3, dim)
        out = np.concatenate([y[6:12], acc(q).ravel()])
        if with_var:
            Phi = y[12:].reshape(n, n)
            K = tidal_K(q, m)
            A = np.block([[np.zeros((6, 6)), np.eye(6)], [-K, np.zeros((6, 6))]])   # m=1: xi = dq
            out = np.concatenate([out, (A @ Phi).ravel()])
        return out
    yy = np.concatenate([y0, np.eye(n).ravel()]) if with_var else y0
    return solve_ivp(rhs, (0.0, T), yy, method="DOP853", rtol=RT, atol=AT, t_eval=t_eval)


def figure_eight():
    """Refine Simo's figure-eight initial condition (equal masses 1) by Gauss-Newton on (v3x, v3y, T)."""
    m = np.ones(3)
    x1 = np.array([0.97000436, -0.24308753])
    p = np.array([-0.93240737, -0.86473146, 6.32591398])
    def y0_of(p):
        v3 = p[:2]
        return np.concatenate([x1, -x1, [0, 0], -v3 / 2, -v3 / 2, v3])
    for it in range(8):
        y0 = y0_of(p)
        s = integrate_orbit(y0, m, p[2], with_var=True)
        yT = s.y[:12, -1]
        Phi = s.y[12:, -1].reshape(12, 12)
        res = yT - y0
        acc = three_body_rhs(m)
        fT = np.concatenate([yT[6:12], acc(yT[:6].reshape(3, 2)).ravel()])
        dy0 = np.zeros((12, 2))
        dy0[6:8, :] = -0.5 * np.eye(2); dy0[8:10, :] = -0.5 * np.eye(2); dy0[10:12, :] = np.eye(2)
        Jac = np.column_stack([(Phi - np.eye(12)) @ dy0, fT])
        dp = la.lstsq(Jac, -res)[0]
        p = p + dp
        if la.norm(dp) < 1e-13:
            break
    y0 = y0_of(p)
    s = integrate_orbit(y0, m, p[2], with_var=True)
    return m, y0, p[2], la.norm(s.y[:12, -1] - y0), s.y[12:, -1].reshape(12, 12), p


def check5():
    print("\n=== CHECK 5: figure-eight (m = 1,1,1), planar, inertial frame, 12 x 12 first-order system ===")
    m, y0, T, clos, M, p = figure_eight()
    W = 2 * np.pi / T
    print(f"   refined v3 = ({p[0]:.12f}, {p[1]:.12f}),  T = {T:.12f},  closure |z(T)-z(0)| = {clos:.1e}")
    ev = la.eigvals(M)
    ang = np.sort(np.abs(np.angle(ev)) / (2 * np.pi))
    print("   monodromy by integration: |rho| =", np.round(np.sort(np.abs(ev)), 6))
    print("   |arg rho| / 2 pi (sorted):", np.round(ang, 8))
    print("   literature (Dmitrasinovic et al. 2018, Table II, 'Moore 8'): nu1 = 0.298093, nu2 = 0.00842275")
    # explicit trivial vectors
    q0, v0 = y0[:6], y0[6:]
    acc = three_body_rhs(m)
    zdot = np.concatenate([v0, acc(q0.reshape(3, 2)).ravel()])
    Jr = np.array([[0.0, -1.0], [1.0, 0.0]])
    rot = np.concatenate([(q0.reshape(3, 2) @ Jr.T).ravel(), (v0.reshape(3, 2) @ Jr.T).ravel()])
    wsc = np.concatenate([q0, -0.5 * v0])
    ex = np.concatenate([np.tile([1.0, 0.0], 3), np.zeros(6)])
    bx = np.concatenate([np.zeros(6), np.tile([1.0, 0.0], 3)])
    print(f"   |M zdot - zdot| = {la.norm(M @ zdot - zdot):.1e};  |M rot - rot| = {la.norm(M @ rot - rot):.1e};  |M e_x - e_x| = {la.norm(M @ ex - ex):.1e}")
    print(f"   scaling vector w=(q,-p/2): |M w - (w - 1.5 T zdot)| = {la.norm(M @ wsc - (wsc - 1.5 * T * zdot)):.1e};"
          f"  boost: |M b_x - (b_x + T e_x)| = {la.norm(M @ bx - (bx + T * ex)):.1e}")
    # Fourier coefficients of K(t)
    Ns = 2048
    ts = np.arange(Ns) * T / Ns
    s = integrate_orbit(y0, m, T, t_eval=ts)
    Ks = np.array([tidal_K(s.y[:6, j].reshape(3, 2), m) for j in range(Ns)])
    Kc = fourier_coeffs(Ks)
    nk = [la.norm(Kc(k), 2) for k in range(0, 121)]
    print("   ||K_k||_2 for k = 0,1,2,3,4,6,12,24,48,96:", " ".join(f"{nk[k]:.2e}" for k in (0, 1, 2, 3, 4, 6, 12, 24, 48, 96)))
    nz = [k for k in range(1, 40) if nk[k] > 1e-9 * nk[0]]
    print("   harmonics k<40 with ||K_k|| > 1e-9 ||K_0||:", nz)
    fit = np.polyfit(np.arange(12, 73, 6), np.log([nk[k] for k in range(12, 73, 6)]), 1)
    print(f"   decay fit over k=12..72 (multiples of 6):  ||K_k|| ~ exp({fit[0]:.4f} k)  -> strip half-width sigma = {-fit[0] / W:.4f} time units = {-fit[0] / (2 * np.pi):.4f} T")
    print("   eigenvalues of K_0 (time-averaged tidal matrix):", np.round(la.eigvalsh(Kc(0).real), 6), "  trace:", round(np.trace(Kc(0)).real, 6))
    nA = lambda sc: np.mean([max(sc, la.norm(Ks[j], 2) / sc) for j in range(0, Ns, 4)]) * T
    print(f"   Magnus sufficient condition: int_0^T ||A||_2 dt = {np.mean([max(1.0, la.norm(Ks[j], 2)) for j in range(0, Ns, 4)]) * T:.3f} (unscaled),"
          f" best constant p-scaling: {min(nA(sc) for sc in np.linspace(0.5, 3, 126)):.3f},  lower bound int sqrt||K|| dt = "
          f"{np.mean([np.sqrt(la.norm(Ks[j], 2)) for j in range(0, Ns, 4)]) * T:.3f};  pi = {np.pi:.3f}")
    # Hill matrix
    zero = np.zeros((6, 6))
    def Ak_of(N):
        d = {}
        for k in range(-2 * N, 2 * N + 1):
            Kk = Kc(k)
            d[k] = np.block([[zero, np.eye(6) if k == 0 else zero], [-Kk, zero]]).astype(complex)
        return d
    print("   Hill matrix (first-order, 12(2N+1) square): non-trivial stability angles nu = |Im mu| T / 2 pi from centroid-sorted exponents")
    fold = lambda x: np.minimum(x % 1.0, 1.0 - x % 1.0)
    for N in (6, 12, 18, 24, 36, 48, 72):
        H = hill_matrix(Ak_of(N), W, N)
        res = []
        for how in ("centroid", "strip"):
            mu = central_exponents(H, 12, N, W, how)
            nu = np.sort(fold(np.abs(mu.imag) * T / (2 * np.pi)))
            res.append((nu, np.max(np.abs(mu.real)) * T))
        (nu, re_c), (nus, re_s) = res
        print(f"    N={N:3d}: centroid: 8 smallest nu <= {nu[7]:.1e}; nu2 = {nu[8]:.10f} {nu[9]:.10f}; nu1 = {nu[10]:.10f} {nu[11]:.10f}; max|Re mu|T = {re_c:.1e}"
              f"   | strip: nu2 = {nus[8]:.10f}, nu1 = {nus[10]:.10f}")
    print(f"    reference from direct integration: nu2 = {ang[8]:.10f}, nu1 = {ang[10]:.10f}")
    # Krein signatures of the non-trivial multipliers (z = (q, p), J = [[0, I], [-I, 0]], <v,v> = v^dagger (-i J) v)
    Jm = np.block([[np.zeros((6, 6)), np.eye(6)], [-np.eye(6), np.zeros((6, 6))]])
    wM, VM = la.eig(M)
    for j in np.argsort(-np.abs(np.angle(wM)))[:4]:
        v = VM[:, j]
        print(f"    multiplier exp(2 pi i {np.angle(wM[j]) / (2 * np.pi):+.8f}):  Krein form v^dagger(-iJ)v / |v|^2 = {(v.conj() @ (-1j * Jm) @ v).real / (v.conj() @ v).real:+.4f}")
    # trace identity  tr K(t) = - sum_{i<j} (m_i + m_j) / r_ij^3  (planar block)
    q = s.y[:6, 100].reshape(3, 2)
    print(f"    trace identity at one time: tr K = {np.trace(Ks[100]):.10f},  -sum (m_i+m_j)/r^3 = "
          f"{-sum((m[i] + m[j]) / la.norm(q[i] - q[j]) ** 3 for i in range(3) for j in range(i + 1, 3)):.10f}")
    # determinant route: reduced characteristic polynomial from the 2nd-order Hill determinant, immune to the Jordan blocks
    print("   determinant route (2nd-order form, ratio to the K_0 reference, then divide out the trivial factor (rho+1/rho-2)^4):")
    kap = la.eigvalsh(Kc(0).real)
    def Delta(nu, N):
        d = 6
        Q = np.zeros(((2 * N + 1) * d, (2 * N + 1) * d), complex)
        for k in range(-N, N + 1):
            Dk = la.inv((nu + 1j * k * W) ** 2 * np.eye(d) + Kc(0))
            for mm in range(-N, N + 1):
                Q[(k + N) * d:(k + N + 1) * d, (mm + N) * d:(mm + N + 1) * d] = np.eye(d) if k == mm else Dk @ Kc(k - mm)
        rho = np.exp(nu * T)
        return la.det(Q) * np.prod(rho + 1 / rho - 2 * np.cos(np.sqrt(kap.astype(complex)) * T)), rho
    th = 2 * np.pi * np.array([0.298093, 0.00842275])
    for N in (24, 48, 96):
        rows, rhsv = [], []
        for nu in (0.35j * W, 0.2j * W, 0.12 * W):          # three probe points off the spectrum
            val, rho = Delta(nu, N)
            x = rho + 1 / rho
            red = val / (x - 2) ** 4                   # = (x - b1)(x - b2) = x^2 - (b1+b2) x + b1 b2
            rows.append([-x, 1.0]); rhsv.append(red - x * x)
        sol = la.lstsq(np.array(rows), np.array(rhsv))[0]
        b = np.roots([1.0, -sol[0], sol[1]])
        nus = np.sort(np.arccos(np.clip(b.real / 2, -1, 1)) / (2 * np.pi))[::-1]
        print(f"    N={N:3d}: b1+b2 = {sol[0].real:.9f} (imag {sol[0].imag:.1e}), b1*b2 = {sol[1].real:.9f};  nu = {nus[0]:.8f}, {nus[1]:.8f}"
              f"   [from literature nu: b1+b2 = {np.sum(2 * np.cos(th)):.6f}, b1*b2 = {np.prod(2 * np.cos(th)):.6f}]")
    # van Vleck effective generator on the full period
    N = 60
    Ak = {k: v for k, v in Ak_of(N // 2).items()}
    F1, F2, F3 = hfe_terms(Ak, W)
    for name, F in (("F1", F1), ("F1+F2", F1 + F2), ("F1+F2+F3", F1 + F2 + F3)):
        e = la.eigvals(F) * T
        print(f"   van Vleck {name:9s}: eig(F) T, sorted by real part: {np.round(np.sort_complex(e), 3)}")
    print("   (exact: all 12 exponents have zero real part; the truncated high-frequency series does not reproduce that - see note section C)")
    # vertical (out-of-plane) variational equation: zeta_i'' = -sum_j m_j (zeta_i - zeta_j)/r_ij^3
    def Kz(q):
        K = np.zeros((3, 3))
        for i in range(3):
            for j in range(3):
                if i != j:
                    d3 = la.norm(q[i] - q[j]) ** 3
                    K[i, i] += m[j] / d3; K[i, j] -= np.sqrt(m[i] * m[j]) / d3
        return K
    Kzs = np.array([Kz(s.y[:6, j].reshape(3, 2)) for j in range(Ns)])
    from scipy.interpolate import CubicSpline
    def rhsv(t, y):
        q = orb(t).reshape(3, 2)
        Phi = y.reshape(6, 6)
        return (np.block([[np.zeros((3, 3)), np.eye(3)], [-Kz(q), np.zeros((3, 3))]]) @ Phi).ravel()
    dense = solve_ivp(lambda t, y: np.concatenate([y[6:12], acc(y[:6].reshape(3, 2)).ravel()]), (0, T), y0, method="DOP853", rtol=RT, atol=AT, dense_output=True)
    orb = lambda t: dense.sol(t)[:6]
    Mz = solve_ivp(rhsv, (0, T), np.eye(6).ravel(), method="DOP853", rtol=1e-11, atol=1e-12).y[:, -1].reshape(6, 6)
    print("   vertical 6x6 monodromy eigenvalues (figure-eight, L = 0):", np.round(la.eigvals(Mz), 5))
    print("   -> |rho - 1| max =", f"{np.max(np.abs(la.eigvals(Mz) - 1)):.1e}", " (all six vertical multipliers are trivial when L = 0; Jordan blocks make this ~sqrt(eps))")
    print("   charpoly check: trace(Mz) =", round(np.trace(Mz), 8), " (6 if all multipliers are +1)")


def check6():
    print("\n=== CHECK 6: circular Lagrange triangle, general masses: Hill matrix (harmonics 0, +-2 only) vs Routh's closed form ===")
    Rm = lambda a: np.array([[np.cos(a), -np.sin(a)], [np.sin(a), np.cos(a)]])
    for m in (np.array([0.97, 0.02, 0.01]), np.array([1.0, 1.0, 1.0]), np.array([0.9, 0.07, 0.03])):
        Mt = m.sum()
        a = 1.0
        nrot = np.sqrt(Mt / a ** 3)
        T = 2 * np.pi / nrot
        q0 = np.array([[0.0, 0.0], [a, 0.0], [a / 2, a * np.sqrt(3) / 2]])
        q0 = q0 - (m[:, None] * q0).sum(0) / Mt
        Ns = 64
        Ks = np.array([tidal_K(q0 @ Rm(nrot * t).T, m) for t in np.arange(Ns) * T / Ns])
        Kc = fourier_coeffs(Ks)
        big = [k for k in range(0, 9) if la.norm(Kc(k)) > 1e-12]
        zero = np.zeros((6, 6))
        N = 12
        Ak = {k: np.block([[zero, np.eye(6) if k == 0 else zero], [-Kc(k), zero]]).astype(complex) for k in range(-2 * N, 2 * N + 1)}
        mu = central_exponents(hill_matrix(Ak, nrot, N), 12, N, nrot, "centroid")
        gam = (m[0] * m[1] + m[1] * m[2] + m[2] * m[0]) / Mt ** 2
        lam2 = nrot ** 2 * (-1 + np.array([1, -1]) * np.sqrt(complex(1 - 27 * gam))) / 2
        lam = np.concatenate([np.sqrt(lam2), -np.sqrt(lam2)])
        rho_pred = np.exp(lam * T)
        rho = np.exp(mu * T)
        err = max(np.min(np.abs(rho - x)) for x in rho_pred)
        nontriv = rho[np.argsort(-np.abs(rho - 1))[:4]]
        # rotating-frame generator  A_rot = [[-w calJ, I], [-Ktilde, -w calJ]]  (constant for a relative equilibrium)
        cJ = np.kron(np.eye(3), np.array([[0.0, -1.0], [1.0, 0.0]]))
        Arot = np.block([[-nrot * cJ, np.eye(6)], [-Ks[0], -nrot * cJ]])
        er = la.eigvals(Arot)
        err_rot = max(np.min(np.abs(er - x)) for x in lam)
        n_zero = int(np.sum(np.abs(er) < 1e-5 * nrot)); n_com = int(np.sum(np.abs(np.abs(er.imag) - nrot) + np.abs(er.real) < 1e-5 * nrot))
        print(f"   rotating frame: max_j min_l |lam_j(Routh) - eig_l(A_rot)| = {err_rot:.1e};  eigenvalues of A_rot at 0: {n_zero}, at +-i n (centre of mass): {n_com}")
        print(f"   m={m}: 27*gamma = {27 * gam:.4f} ({'stable' if 27 * gam < 1 else 'unstable'} by Routh); nonzero harmonics of K: {big};"
              f" max |Re mu| T = {np.max(np.abs(mu.real)) * T:.4f}; predicted max Re(lam) T = {np.max(lam.real) * T:.4f}; "
              f"max_j min_l |rho_pred_j - rho_l| = {err:.1e}")


if __name__ == "__main__":
    import sys
    todo = sys.argv[1:] or ["1", "2", "3", "4", "5", "6"]
    for c in todo:
        {"1": check1, "2": check2, "3": check3, "4": check4, "5": check5, "6": check6}[c]()
