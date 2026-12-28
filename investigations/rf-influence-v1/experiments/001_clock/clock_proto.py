"""Experiment 001 (coordinator prototype): does a regularised clock shorten the tidal table?

Clock: dt = g dtau with g = (sum over pairs of 1/r_ij)^(-p). Neighbours obey, in tau,
  d xi/d tau = g eta,  d eta/d tau = g K xi.
Hill's matrix is built from the Fourier tables (in tau) of g and of g K. The multipliers over one
full period are unchanged by the change of clock. Compare the harmonics needed for p = 0 (plain
time) and p = 1.5 on the figure-eight.
"""
import sys, pathlib, numpy as np, heyoka as hy
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "src"))
from rfi import stability as stab, hill

def clock_tables(s0, masses, T, p, ns):
    q = hy.make_vars(*[f"q{i}" for i in range(6)]); v = hy.make_vars(*[f"v{i}" for i in range(6)])
    t = hy.make_vars("tphys")
    def g_expr():
        u = hy.expression(0.0)
        for i, j in ((0, 1), (0, 2), (1, 2)):
            dx, dy = q[2*j]-q[2*i], q[2*j+1]-q[2*i+1]
            u = u + (dx*dx+dy*dy)**-0.5
        return u**(-p)
    g = g_expr()
    sys_ = [(q[i], g*v[i]) for i in range(6)]
    for i in range(3):
        ax = ay = hy.expression(0.0)
        for j in range(3):
            if j != i:
                dx, dy = q[2*j]-q[2*i], q[2*j+1]-q[2*i+1]
                r3 = (dx*dx+dy*dy)**-1.5
                ax, ay = ax + masses[j]*dx*r3, ay + masses[j]*dy*r3
        sys_ += [(v[2*i], g*ax), (v[2*i+1], g*ay)]
    sys_ += [(t, g)]
    ta = hy.taylor_adaptive(sys_, list(s0)+[0.0], tol=1e-18)
    # find tau period: integrate until t = T using an event-free bisection on tau
    lo, hi = 0.0, 1.0
    def t_at(tau):
        ta.time = 0.0; ta.state[:] = list(s0)+[0.0]; ta.propagate_until(tau); return ta.state[12]
    while t_at(hi) < T: hi *= 2
    for _ in range(200):
        mid = 0.5*(lo+hi)
        if t_at(mid) < T: lo = mid
        else: hi = mid
        if hi-lo < 1e-15*hi: break
    Ttau = 0.5*(lo+hi)
    ta.time = 0.0; ta.state[:] = list(s0)+[0.0]
    traj = np.asarray(ta.propagate_grid(np.arange(ns+1)*Ttau/ns)[-1])[:ns]
    def gval(qv):
        u = sum(1/np.hypot(*(qv[2*j:2*j+2]-qv[2*i:2*i+2])) for i, j in ((0, 1), (0, 2), (1, 2)))
        return u**(-p)
    gs = np.array([gval(s[:6]) for s in traj])
    Ks = np.array([hill.tidal_matrix(s[:6], masses, 2) for s in traj])
    return np.fft.fft(gs)/ns, np.fft.fft(gs[:, None, None]*Ks, axis=0)/ns, Ttau

def hill_clock(gk, gKk, Ttau, h):
    ns, n = len(gk), gKk.shape[1]
    W = 2*np.pi/Ttau; ks = np.arange(-h, h+1); nb = len(ks)
    L = np.zeros((2*n*nb, 2*n*nb), dtype=complex)
    for a, k in enumerate(ks):
        o = 2*n*a
        L[o:o+2*n, o:o+2*n] -= 1j*k*W*np.eye(2*n)
        for b, kk in enumerate(ks):
            d = (k-kk) % ns
            L[o:o+n, 2*n*b+n:2*n*b+2*n] += gk[d]*np.eye(n)
            L[o+n:o+2*n, 2*n*b:2*n*b+n] += gKk[d]
    mu, vec = np.linalg.eig(L)
    wts = np.abs(vec.reshape(nb, 2*n, -1))**2
    spread = (wts*np.abs(ks)[:, None, None]).sum(axis=(0, 1))/wts.sum(axis=(0, 1))
    idx = np.where(np.abs(mu.imag) <= W/2*(1+1e-9))[0]
    if len(idx) > 2*n: idx = idx[np.argsort(spread[idx])[:2*n]]
    lam = np.exp(mu[idx]*Ttau)
    p = [complex(np.sum(lam**k)-8) for k in (1, 2)]
    return stab.stability_indices_from_power_sums(p, 2)[0]

if __name__ == "__main__":
    X1, Y1 = 0.97000436, -0.24308753
    VX, VY, T = -0.9324073681390715, -0.8647314618349597, 6.325914009782121
    s0 = np.array([X1, Y1, -X1, -Y1, 0, 0, -VX/2, -VY/2, -VX/2, -VY/2, VX, VY]); m = [1.0, 1.0, 1.0]
    ref = np.sort(np.real(stab.stability_indices(stab.monodromy(s0, m, T, 2)[0], 8)[0]))
    print("reference rho", ref)
    for p in (0.0, 1.0, 1.5, 2.0):
        gk, gKk, Ttau = clock_tables(s0, m, T, p, 1024)
        row = []
        for h in (6, 10, 14, 20, 30):
            rho = np.sort(np.real(hill_clock(gk, gKk, Ttau, h)))
            row.append(f"h={h}: {np.max(np.abs(rho-ref)):.1e}")
        print(f"p={p}: ", "  ".join(row))
