"""Frequency-map check of the twist matrix: iterate the exact Poincare map of the figure-eight for N returns from
small normal-mode amplitudes, measure the two rotation numbers with a Hann-windowed (NAFF-type) peak search and
compare the shifts with tau @ I, I_l = 2 pi sigma_l |z_l|^2.  Also shows the 1/N^4 convergence used for scoring."""
import io, contextlib, math, time, numpy as np
from scipy.optimize import minimize_scalar
with contextlib.redirect_stdout(io.StringIO()):
    import eight_twist as E
up = E.up
mus, sg, Dm, le, md = E.normal_form([(E.ev[i], E.EV[:, i]) for i in up])
vecs = []
for i in up:
    v = E.EV[:, i]; v = v/math.sqrt(2*abs(E.omega(v.real, v.imag))); vecs.append(v)
V = np.column_stack([vecs[0], vecs[0].conj(), vecs[1], vecs[1].conj()]); Vi = np.linalg.inv(V)
om = np.angle(mus)/(2*math.pi)
tau = np.array([[sg[l]*Dm[j, l].imag/(4*math.pi**2) for l in range(2)] for j in range(2)])

def naff1(z, f0):
    """dominant frequency (turns/iterate) of complex series z near f0, Hann window, refined maximum."""
    N = len(z); n = np.arange(N); w = 1 - np.cos(2*np.pi*(n+0.5)/N)
    amp = lambda f: -abs(np.sum(z*w*np.exp(-2j*np.pi*f*n)))
    # coarse scan around f0 then golden refinement
    fs = f0 + np.linspace(-2.0/N, 2.0/N, 81); k = np.argmin([amp(f) for f in fs])
    k = min(max(k, 1), 79)
    r = minimize_scalar(amp, bounds=(fs[k-1], fs[k+1]), method='bounded', options={'xatol': 1e-16})
    return r.x

import heyoka as hy
_rhs = [(v, hy.subs(e, {hy.par[0]: hy.expression(1.0)})) for v, e in E.rhs]
_ta = hy.taylor_adaptive(_rhs, [1.]*6, tol=1e-18)
_q3dot = hy.cfunc([_rhs[2][1]], vars=E.qs+E.ps)
def fastmap(y, T):
    """exact return map to q3=0 (p3>0) at fixed energy h; plain integration + Newton on the return time."""
    _ta.time = 0.0; _ta.state[:] = E.full_state(y)
    _ta.propagate_until(T)
    for _ in range(8):
        dt = -_ta.state[2]/_q3dot(_ta.state)[0]
        _ta.propagate_until(_ta.time + dt)
        if abs(dt) < 1e-14: break
    return _ta.state[[0, 1, 3, 4]].copy(), _ta.time
def run(a1, a2, N):
    y = E.y0 + 2*(vecs[0]*a1).real + 2*(vecs[1]*a2).real
    T = E.T0; Z = np.zeros((N, 2), dtype=complex)
    for k in range(N):
        u = Vi@(y - E.y0); Z[k] = (u[0], u[2])
        y, T = fastmap(y, T)
    return Z

_t=time.time(); run(0.002,0.0,20); print("time per return: %.4f s" % ((time.time()-_t)/20))
print("omega =", om, " sigma =", sg, "\ntau =\n", tau)
for a1, a2, N in ((0.002, 0.0, 1024), (0.004, 0.0, 1024), (0.0, 0.01, 1024), (0.0, 0.02, 1024), (0.002, 0.01, 1024)):
    Z = run(a1, a2, N)
    I = np.array([2*math.pi*sg[0]*np.mean(abs(Z[:, 0])**2), 2*math.pi*sg[1]*np.mean(abs(Z[:, 1])**2)])
    pred = tau@I
    meas = []
    for j, a in enumerate((a1, a2)):
        meas.append(naff1(Z[:, j], om[j]) - om[j] if a > 0 else float('nan'))
    print("a=(%.3g,%.3g) N=%d  <I>=(%.3e,%.3e)  measured d_omega=(%.4e,%.4e)  tau.I=(%.4e,%.4e)" % (a1, a2, N, I[0], I[1], meas[0], meas[1], pred[0], pred[1]))
# convergence of the frequency estimate with window length (regular orbit): |f(N) - f(2N)|
Z = run(0.002, 0.01, 4096)
prev = None
for N in (256, 512, 1024, 2048, 4096):
    f = [naff1(Z[:N, j], om[j]) for j in range(2)]
    if prev: print("N=%5d  |f(N)-f(N/2)| = %.2e %.2e" % (N, abs(f[0]-prev[0]), abs(f[1]-prev[1])))
    prev = f
