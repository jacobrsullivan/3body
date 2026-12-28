#!/usr/bin/env python3
"""Prototype (coordinator, entry 1 of the logbook): on the figure-eight, compare
(a) Floquet multipliers from the variational equations with
(b) Floquet exponents from the Hill matrix built from the Fourier table of the tidal tensor.
Planar, equal masses, G = 1."""
import json, pathlib
import numpy as np
import heyoka as hy

HERE = pathlib.Path(__file__).resolve().parent
m = np.array([1.0, 1.0, 1.0])
X1, Y1 = 0.97000436, -0.24308753
VX, VY, T = -0.9324073681390715, -0.8647314618349597, 6.325914009782121
s0 = np.array([X1, Y1, -X1, -Y1, 0, 0, -VX/2, -VY/2, -VX/2, -VY/2, VX, VY], dtype=float)
Om = 2*np.pi/T

# --- (a) variational equations ------------------------------------------------
q = hy.make_vars(*[f"q{i}" for i in range(6)])
v = hy.make_vars(*[f"v{i}" for i in range(6)])
def acc(i):
    ax = ay = 0.0
    for j in range(3):
        if j != i:
            dx, dy = q[2*j]-q[2*i], q[2*j+1]-q[2*i+1]
            r3 = (dx*dx+dy*dy)**-1.5
            ax, ay = ax + m[j]*dx*r3, ay + m[j]*dy*r3
    return ax, ay
sys = [(q[i], v[i]) for i in range(6)]
for i in range(3):
    ax, ay = acc(i); sys += [(v[2*i], ax), (v[2*i+1], ay)]
vsys = hy.var_ode_sys(sys, hy.var_args.vars, order=1)
ta = hy.taylor_adaptive(vsys, list(s0), tol=1e-18, compact_mode=True)
ta.propagate_until(T)
st = ta.state
closure = np.max(np.abs(st[:12]-s0))
M = st[12:].reshape(12, 12)
ev = np.linalg.eigvals(M)
print("closure", closure)
print("monodromy eigenvalues (sorted by |lambda-1|):")
for e in sorted(ev, key=lambda z: abs(z-1)):
    print(f"   {e.real:+.12f} {e.imag:+.12f}i   |l|={abs(e):.12f}  angle/2pi={np.angle(e)/(2*np.pi):+.10f}")

# --- (b) Hill matrix from the Fourier table of the tidal tensor --------------
N = 1024
ta2 = hy.taylor_adaptive(sys, list(s0), tol=1e-18)
grid = np.arange(N+1)*T/N
traj = np.asarray(ta2.propagate_grid(grid)[-1])[:N]

def tidal(qv):
    """K = -M^{-1} V''(q): 6x6, so that xi'' = K xi."""
    K = np.zeros((6, 6))
    for i in range(3):
        for j in range(3):
            if i == j: continue
            d = qv[2*j:2*j+2]-qv[2*i:2*i+2]
            r = np.hypot(*d)
            B = (np.eye(2)/r**3 - 3*np.outer(d, d)/r**5)   # d(acc_i)/d(q_j) / m_j
            K[2*i:2*i+2, 2*j:2*j+2] += m[j]*B
            K[2*i:2*i+2, 2*i:2*i+2] -= m[j]*B
    return K
Kt = np.array([tidal(s[:6]) for s in traj])            # (N, 6, 6)
Kk = np.fft.fft(Kt, axis=0)/N                          # coefficient k at index k (mod N)

def hill_exponents(nh):
    """Truncate at |k| <= nh. Unknowns (xi_k, eta_k). Returns all eigenvalues."""
    ks = np.arange(-nh, nh+1)
    n = len(ks); L = np.zeros((12*n, 12*n), dtype=complex)
    for a, k in enumerate(ks):
        L[12*a:12*a+6, 12*a+6:12*a+12] = np.eye(6)
        L[12*a:12*a+12, 12*a:12*a+12] -= 1j*k*Om*np.eye(12)
        for b, kk in enumerate(ks):
            d = k-kk
            if abs(d) <= N//2 - 1:
                L[12*a+6:12*a+12, 12*b:12*b+6] += Kk[d % N]
    return np.linalg.eigvals(L)

target = np.log(ev.astype(complex))/T                  # exponents in the central strip
nontriv = sorted(target, key=lambda z: -abs(z))[:4]
print("\nnon-trivial exponents from monodromy:", [f"{z.real:+.3e}{z.imag:+.10f}i" for z in nontriv])
out = {"closure": float(closure), "monodromy_eigs": [[float(e.real), float(e.imag)] for e in ev], "hill": {}}
print("\nHill matrix, error of the 4 non-trivial exponents vs harmonics kept:")
for nh in (2, 4, 6, 8, 10, 14, 20, 30, 40, 60):
    mu = hill_exponents(nh)
    cen = mu[np.abs(mu.imag) <= Om/2*(1+1e-9)]
    errs = [float(np.min(np.abs(cen - z))) for z in nontriv]
    # trivial cluster: the 8 central eigenvalues closest to 0
    cs = sorted(cen, key=abs)
    print(f"   harmonics {nh:3d}  size {12*(2*nh+1):5d}  central eigs {len(cen):3d}  max err {max(errs):.2e}  "
          f"largest |trivial| {abs(cs[min(7, len(cs)-1)]):.2e}  max Re(all central) {max(c.real for c in cen):.2e}")
    out["hill"][nh] = {"max_err": max(errs), "n_central": int(len(cen))}
# decay of the tidal table
amp = np.array([np.linalg.norm(Kk[k]) for k in range(0, 61)])
print("\n|K_k| for k = 0..24:", " ".join(f"{a:.1e}" for a in amp[:25]))
out["tidal_amp"] = amp.tolist()
(HERE/"proto_results.json").write_text(json.dumps(out, indent=1))

# --- (c) the time-averaged tidal field alone ---------------------------------
K0 = Kk[0].real
w = np.linalg.eigvals(K0)
print("\neigenvalues of the time-averaged tidal matrix K0 (xi'' = K0 xi):", np.sort(w.real))
print("trace K0 =", np.trace(K0), " (positive => at least one exponentially growing direction)")
