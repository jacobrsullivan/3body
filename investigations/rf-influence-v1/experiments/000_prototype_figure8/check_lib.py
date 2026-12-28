"""Check the library modules on the figure-eight and on circular Lagrange orbits (Routh)."""
import sys, pathlib, numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "src"))
from rfi import dynamics as dyn, stability as stab, hill

X1, Y1 = 0.97000436, -0.24308753
VX, VY, T = -0.9324073681390715, -0.8647314618349597, 6.325914009782121
s0 = np.array([X1, Y1, -X1, -Y1, 0, 0, -VX/2, -VY/2, -VX/2, -VY/2, VX, VY])
m = [1.0, 1.0, 1.0]
A = stab.analyse(s0, m, T, 2)
print("figure-eight O1:", A["verdict"], A["type"], "angles", A["angles_turns"], "sympl", f"{A['symplectic_defect']:.1e}")
table, _ = hill.tidal_table(s0, m, T, 2, 1024)
for h in (10, 20, 30, 40):
    H = hill.analyse(s0, m, T, 2, h, table=table)
    print(f"   C1 h={h}: {H['verdict']} {H['type']} rho={[round(r[0], 10) for r in H['rho']]} "
          f"err={max(abs(a[0]-b[0]) for a, b in zip(sorted(H['rho']), sorted(A['rho']))):.1e}")

def lagrange(masses, e=0.0):
    m1, m2, m3 = masses; Mt = sum(masses)
    q = np.array([[1, 0], [-0.5, np.sqrt(3)/2], [-0.5, -np.sqrt(3)/2]], float)   # side sqrt(3)
    q -= (np.array(masses)[:, None]*q).sum(0)/Mt
    side = np.sqrt(3.0)
    w = np.sqrt(Mt/side**3)*np.sqrt(1+e) if e else np.sqrt(Mt/side**3)   # start at pericentre if e > 0
    v = w*np.stack([-q[:, 1], q[:, 0]], axis=1)
    a = side/(1-e) if e else side
    return np.concatenate([q.ravel(), v.ravel()]), 2*np.pi*np.sqrt(a**3/Mt)

print("\ncircular Lagrange: beta = 27 (m1m2+m2m3+m3m1)/(m1+m2+m3)^2, stable iff beta < 1 (Routh)")
for m3 in (0.02, 0.03, 0.035, 0.038, 0.0385, 0.039, 0.04, 0.05, 0.5):
    ms = [1.0, m3, m3*0.5]
    beta = 27*(ms[0]*ms[1]+ms[1]*ms[2]+ms[0]*ms[2])/sum(ms)**2
    s, P = lagrange(ms)
    A = stab.analyse(s, ms, P, 2)
    tb, _ = hill.tidal_table(s, ms, P, 2, 256)
    H = hill.analyse(s, ms, P, 2, 6, table=tb)
    print(f"   m=(1,{m3},{m3/2}) beta={beta:.4f}  O1 {A['verdict']:9s} {A['type']}  C1(h=6) {H['verdict']:9s} {H['type']}  closure {A['closure']:.1e}")
