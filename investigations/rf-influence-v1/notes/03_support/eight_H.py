"""Locate Simo's hyperbolic-elliptic companions H of the figure-eight on the same (h, M=0) level and
compare their distance from E, in normal-form linear coordinates, with the first-order prediction
I1* = -omega1/tau11 (frequency of the slow mode driven to zero by the twist)."""
import io, contextlib, math, numpy as np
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
I1 = -om[0]/tau[0, 0]; r_pred = math.sqrt(abs(I1)/(2*math.pi))
print("omega1 =", om[0], "tau11 =", tau[0, 0], " predicted I1* =", I1, " -> |z1|* =", r_pred, " (sign of I1* must equal sigma1 =", sg[0], ")")
found = []
for r in (0.5*r_pred, r_pred, 1.5*r_pred, 2*r_pred):
    for ph in np.linspace(0, 2*math.pi, 12, endpoint=False):
        z1 = r*np.exp(1j*ph)
        y = E.y0 + 2*(vecs[0]*z1).real
        T = E.T0; ok = False
        try:
            for it in range(12):
                Py, T, x0, X, D = E.poinc(y, T)
                res = Py - y
                if np.abs(res).max() < 1e-13: ok = True; break
                y = y - np.linalg.solve(E.DP_fd(y, T) - np.eye(4), res)
        except Exception as ex:
            continue
        if ok and np.abs(y - E.y0).max() > 1e-6:
            if not any(np.abs(y - f[0]).max() < 1e-8 for f in found): found.append((y.copy(), T))
print("distinct fixed points found (other than E):", len(found))
for y, T in found:
    u = Vi@(y - E.y0)
    A = E.DP_fd(y, T); ev = np.linalg.eigvals(A)
    tr = sorted([(e + 1/e).real for e in ev])
    print(" y =", y, " T =", repr(T), " T/T_E - 1 =", T/E.T0 - 1)
    print("   normal-form linear coords: |z1| =", abs(u[0]), " arg z1 (deg) =", math.degrees(np.angle(u[0])), " |z2| =", abs(u[2]), " ratio |z1|/pred =", abs(u[0])/r_pred)
    print("   multipliers:", np.sort_complex(ev), " traces lambda+1/lambda:", tr[0], tr[-1])
