"""Validation: order-3 jet of the Poincare map of the figure-eight (Kapela-Simo reduced Hamiltonian, M=0)
-> Birkhoff resonant coefficients -> twist matrix. Compare with Kapela & Simo arXiv:1105.3235 Sect. 5.2."""
import itertools, math, os, sys, time
import numpy as np, heyoka as hy

NV = 7  # xi1..xi6, tau
# ---------- truncated polynomial algebra: dict {exponent tuple: coeff}, total degree <= DEG ----------
DEG = 3
def padd(a, b, s=1.0):
    r = dict(a)
    for k, v in b.items(): r[k] = r.get(k, 0) + s*v
    return r
def pmul(a, b):
    r = {}
    for ka, va in a.items():
        da = sum(ka)
        for kb, vb in b.items():
            if da + sum(kb) > DEG: continue
            k = tuple(x+y for x, y in zip(ka, kb)); r[k] = r.get(k, 0) + va*vb
    return r
def pscale(a, s): return {k: v*s for k, v in a.items()}
def pconst(c, n): return {(0,)*n: c}
def pvar(i, n): return {tuple(1 if j == i else 0 for j in range(n)): 1.0}
def pcompose(outer, inner, n_in):
    """outer: poly in len(inner) variables; inner: list of polys in n_in variables."""
    r = {}
    cache = {}
    def powr(i, e):
        if (i, e) not in cache:
            cache[(i, e)] = pconst(1.0, n_in) if e == 0 else pmul(powr(i, e-1), inner[i])
        return cache[(i, e)]
    for k, c in outer.items():
        t = pconst(c, n_in)
        for i, e in enumerate(k):
            if e: t = pmul(t, powr(i, e))
        r = padd(r, t)
    return r
def ptrunc0(a):  # drop constant term
    return {k: v for k, v in a.items() if sum(k) > 0}

# ---------- reduced planar 3-body Hamiltonian, equal unit masses, G=1 (Kapela-Simo eq. (2)) ----------
q1, q2, q3, p1, p2, p3 = hy.make_vars("q1", "q2", "q3", "p1", "p2", "p3")
M = float(os.environ.get('EIGHT_M', '0.0'))
L = q2*p3 - q3*p2 - M
Hex = (p1*p1 + p2*p2 + p3*p3 + p1*p2 - (p3/q1)*L + L*L/(q1*q1)
       - 1.0/q1 - (q2*q2 + q3*q3)**(-0.5) - ((q1-q2)*(q1-q2) + q3*q3)**(-0.5))
qs, ps = [q1, q2, q3], [p1, p2, p3]
Tpar = hy.par[0]
rhs = [(q, Tpar*hy.diff(Hex, p)) for q, p in zip(qs, ps)] + [(p, -Tpar*hy.diff(Hex, q)) for q, p in zip(qs, ps)]
Hfun = hy.cfunc([Hex], vars=qs+ps)
def Hnum(x): return Hfun(np.array(x, dtype=float))[0]

h = -1.2929708570
def full_state(y):
    """y=(q1,q2,p1,p2) on section q3=0 -> full 6-state with p3>0 from H=h."""
    a, b, c, d = y
    # H is quadratic in p3: solve numerically by Newton
    w = 1.0678596267584018
    for _ in range(50):
        x = [a, b, 0.0, c, d, w]
        f = Hnum(x) - h
        e = 1e-7; fp = (Hnum([a, b, 0.0, c, d, w+e]) - Hnum([a, b, 0.0, c, d, w-e]))/(2*e)
        w -= f/fp
        if abs(f) < 1e-15: break
    return np.array([a, b, 0.0, c, d, w])

ta1 = hy.taylor_adaptive(hy.var_ode_sys(rhs, qs+ps+[Tpar], order=1), [1.]*6, pars=[1.0], tol=1e-18, compact_mode=True)
def flow1(x0, T):
    ta1.time = 0.0; ta1.pars[0] = T
    st = ta1.state; st[:] = 0.0; st[:6] = x0
    # identity initial conditions for d/dx0, zero for d/dT
    for i in range(6, len(st)):
        mi = ta1.get_mindex(i)
        if mi[1:].index(1) == mi[0]: st[i] = 1.0
    ta1.propagate_until(1.0)
    X = ta1.state[:6].copy(); D = np.zeros((6, 7))
    for i in range(6, len(ta1.state)):
        mi = ta1.get_mindex(i); D[mi[0], mi[1:].index(1)] = ta1.state[i]
    return X, D

def poinc(y, Tguess):
    """Return map on q3=0: returns (P(y), T, DP 4x4 numerically via chain rule)."""
    x0 = full_state(y); T = Tguess
    for _ in range(30):
        X, D = flow1(x0, T)
        dT = -X[2]/D[2, 6]; T += dT
        if abs(dT) < 1e-15: break
    X, D = flow1(x0, T)
    return X[[0, 1, 3, 4]], T, x0, X, D

y0 = np.array([float(v) for v in os.environ.get('EIGHT_Y0', '1.99098376991780532,0.99549188495890276,-0.3479019649631020,0.6958039299262040').split(',')])
print('M =', M, ' h =', h, ' y0 =', y0)
T0 = 2*math.pi
Py, T0, x0, X, D = poinc(y0, T0)
print("return time T =", repr(T0), " |P(y0)-y0| =", np.abs(Py-y0).max(), " H-h =", Hnum(x0)-h)
# Newton refinement of the fixed point with finite-difference-free Jacobian (chain rule done below at order 1 numerically)
def DP_fd(y, T):
    Jm = np.zeros((4, 4)); e = 1e-6
    for k in range(4):
        dy = np.zeros(4); dy[k] = e
        Jm[:, k] = (poinc(y+dy, T)[0] - poinc(y-dy, T)[0])/(2*e)
    return Jm
for it in range(4):
    Py, T0, x0, X, D = poinc(y0, T0)
    r = Py - y0
    print("  newton it", it, "residual", np.abs(r).max())
    if np.abs(r).max() < 3e-15: break
    y0 = y0 - np.linalg.solve(DP_fd(y0, T0) - np.eye(4), r)
Py, T0, x0, X, D = poinc(y0, T0)
print("fixed point y0 =", [repr(float(v)) for v in y0], " T =", repr(T0), " resid", np.abs(Py-y0).max())

# ---------- order-3 jet of the flow in (x0, T) ----------
t_start = time.time()
vs = hy.var_ode_sys(rhs, qs+ps+[Tpar], order=3)
ta = hy.taylor_adaptive(vs, [1.]*6, pars=[T0], tol=1e-18, compact_mode=True)
st = ta.state; st[:] = 0.0; st[:6] = x0
nst = len(st)
mind = [ta.get_mindex(i) for i in range(nst)]
for i in range(6, nst):
    mi = mind[i]
    if sum(mi[1:]) == 1 and mi[1:].index(1) == mi[0]: st[i] = 1.0
ta.time = 0.0
ta.propagate_until(1.0)
print("order-3 variational system: %d states, integrated in %.1f s" % (nst, time.time()-t_start))
Phi = [dict() for _ in range(6)]
for i in range(nst):
    comp, al = mind[i][0], tuple(mind[i][1:])
    fact = 1.0
    for a in al: fact *= math.factorial(a)
    Phi[comp][al] = ta.state[i]/fact
print("closure of flow at s=1:", np.abs(np.array([Phi[c][(0,)*7] for c in range(6)]) - x0).max())

# ---------- Taylor expansion of H at x0 to order 3 (via heyoka cfunc of symbolic derivatives) ----------
allv = qs+ps
Hpoly = {}
def dexp(al):
    e = Hex
    for v, a in zip(allv, al):
        for _ in range(a): e = hy.diff(e, v)
    return e
monos6 = [al for al in itertools.product(range(4), repeat=6) if sum(al) <= 3]
cf = hy.cfunc([dexp(al) for al in monos6], vars=allv)
vals = cf(np.array(x0))
for al, v in zip(monos6, vals):
    fact = 1.0
    for a in al: fact *= math.factorial(a)
    Hpoly[al] = v/fact
Hpoly[(0,)*6] -= h

# ---------- section parametrisation: y (4 vars) -> xi (6 comps) on H=h, q3=0 ----------
n = 4
Y = [pvar(i, n) for i in range(n)]
w = {}  # delta p3 (y)
Hp3 = Hpoly[(0, 0, 0, 0, 0, 1)]
for _ in range(5):
    xi = [Y[0], Y[1], {}, Y[2], Y[3], w]
    g = pcompose(Hpoly, xi, n)
    w = padd(w, g, -1.0/Hp3)
xi = [Y[0], Y[1], {}, Y[2], Y[3], w]
print("energy constraint residual (max coeff):", max(abs(v) for v in pcompose(Hpoly, xi, n).values()))
tau = {}
dq3dT = Phi[2][(0, 0, 0, 0, 0, 0, 1)]
for _ in range(5):
    g = pcompose(Phi[2], xi+[tau], n)
    tau = padd(tau, g, -1.0/dq3dT)
print("section residual (max coeff):", max(abs(v) for v in pcompose(Phi[2], xi+[tau], n).values()))
P = [ptrunc0(padd(pcompose(Phi[c], xi+[tau], n), pconst(-x0[c], n))) for c in (0, 1, 3, 4)]
res0 = [abs(pcompose(Phi[c], xi+[tau], n).get((0,)*n, 0) - x0[c]) for c in (0, 1, 3, 4)]
print("fixed-point residual of jet:", max(res0))

A = np.array([[P[i].get(tuple(1 if j == k else 0 for j in range(n)), 0.0) for k in range(n)] for i in range(n)])
Jm = np.block([[np.zeros((2, 2)), np.eye(2)], [-np.eye(2), np.zeros((2, 2))]])
print("symplecticity |A^T J A - J| =", np.abs(A.T@Jm@A - Jm).max(), "  |A - DP_fd| =", np.abs(A-DP_fd(y0, T0)).max())
ev, EV = np.linalg.eig(A)
print("eigenvalues:", ev, " |ev|-1:", np.abs(ev)-1)

# ---------- normal form ----------
def omega(a, b): return a@Jm@b
def pick(target_sign_im):
    """indices of eigenvalues, one per conjugate pair, sorted by |arg|"""
    pairs = []
    for i, e in enumerate(ev):
        if e.imag > 0: pairs.append(i)
    pairs.sort(key=lambda i: abs(np.angle(ev[i])))
    return pairs
def normal_form(choice):
    """choice: list of (eigenvalue, eigenvector) one per pair. Returns mu, s (sign of Omega(a,b)), D (2x2 complex)."""
    mus, vecs, sg = [], [], []
    for mu, v in choice:
        a, b = v.real, v.imag
        om = omega(a, b)
        v = v/math.sqrt(2*abs(om)); mus.append(mu); vecs.append(v); sg.append(int(np.sign(om)))
    V = np.column_stack([vecs[0], vecs[0].conj(), vecs[1], vecs[1].conj()])
    Vi = np.linalg.inv(V)
    Lam = np.array([mus[0], np.conj(mus[0]), mus[1], np.conj(mus[1])])
    U = [pvar(i, n) for i in range(n)]
    inner = [dict() for _ in range(n)]
    for i in range(n):
        for k in range(n): inner[i] = padd(inner[i], U[k], V[i, k])
    PV = [pcompose(P[i], inner, n) for i in range(n)]
    G = [dict() for _ in range(n)]
    for i in range(n):
        for k in range(n): G[i] = padd(G[i], PV[k], Vi[i, k])
    lin_err = max(abs(G[i].get(tuple(1 if j == k else 0 for j in range(n)), 0) - (Lam[i] if i == k else 0)) for i in range(n) for k in range(n))
    B = [{k: v for k, v in G[i].items() if sum(k) == 2} for i in range(n)]
    C = [{k: v for k, v in G[i].items() if sum(k) == 3} for i in range(n)]
    H2 = [dict() for _ in range(n)]
    mindiv = 1e9
    for j in range(n):
        for al, c in B[j].items():
            den = np.prod(Lam**np.array(al)) - Lam[j]; mindiv = min(mindiv, abs(den))
            H2[j][al] = c/den
    Dm = np.zeros((2, 2), dtype=complex)
    for jj, j in enumerate((0, 2)):
        # (DB.H2)_j
        tot = dict(C[j])
        for al, c in B[j].items():
            for k in range(n):
                if al[k] == 0: continue
                dal = list(al); dal[k] -= 1
                tot = padd(tot, pmul({tuple(dal): c*al[k]}, H2[k]))
        for ll, l in enumerate((0, 2)):
            mono = [0]*n; mono[j] += 1; mono[l] += 1; mono[l+1] += 1
            Dm[jj, ll] = tot.get(tuple(mono), 0)/Lam[j]
    return np.array(mus), sg, Dm, lin_err, mindiv

up = pick(1)
# (i) Chen et al. convention: eigenvalues in upper half-plane
mus, sg, Dm, le, md = normal_form([(ev[i], EV[:, i]) for i in up])
om = np.angle(mus)/(2*math.pi)
print('omega full precision:', repr(float(om[0])), repr(float(om[1])))
print("\n[Chen convention] omega (turns) =", om, " Krein signs sigma =", sg, " lin_err", le, " min order-2 divisor", md)
print(" d_jl =\n", Dm)
tau_chen = np.array([[sg[l]*Dm[j, l].imag/(4*math.pi**2) for l in range(2)] for j in range(2)])
print(" twist matrix tau (turns per unit signed action I=2 pi sigma |z|^2):\n", tau_chen, "\n det tau =", np.linalg.det(tau_chen), " asym =", tau_chen[0, 1]-tau_chen[1, 0])
# resonance margin to order 4
best = min(((abs(k1*om[0]+k2*om[1] - round(k1*om[0]+k2*om[1])), (k1, k2)) for k1 in range(-4, 5) for k2 in range(-4, 5) if 0 < abs(k1)+abs(k2) <= 4))
print(" Delta_4 = min dist(k.omega, Z), 0<|k|_1<=4:", best)
# (ii) Kapela-Simo convention: from each pair the eigenvector with Omega(a,b) = -1/2
ch = []
for i in up:
    mu, v = ev[i], EV[:, i]
    if omega(v.real, v.imag) > 0: mu, v = np.conj(mu), v.conj()
    ch.append((mu, v))
mus, sg, Dm, le, md = normal_form(ch)
dKS = Dm.imag/(2*math.pi)
print("\n[Kapela-Simo convention] lambda_1, lambda_2 =", mus, " signs", sg)
print(" c_jk = lambda_j * D_jk / i  (their eq. 8 coefficients):\n", (mus[:, None]*Dm/1j))
print(" d_jk = Im(D_jk)/(2 pi):\n", dKS, "\n det d =", np.linalg.det(dKS), "  max |Re D| =", np.abs(Dm.real).max())
print(" published (arXiv:1105.3235 v1): d11 in -37.6[09,10], d12=d21 in 3.51[0,1], d22 in 0.08[1,2], det in -15.37[2,3]")
