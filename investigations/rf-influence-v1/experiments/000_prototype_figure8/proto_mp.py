"""Prototype: masses as runtime parameters, and a multiprecision monodromy, to see cost and gain."""
import time, numpy as np, heyoka as hy
q = hy.make_vars(*[f"q{i}" for i in range(6)]); v = hy.make_vars(*[f"v{i}" for i in range(6)])
def build(fp=float, prec=0):
    sys = [(q[i], v[i]) for i in range(6)]
    for i in range(3):
        ax = ay = hy.expression(0.0)
        for j in range(3):
            if j != i:
                dx, dy = q[2*j]-q[2*i], q[2*j+1]-q[2*i+1]
                r3 = (dx*dx+dy*dy)**-1.5
                ax, ay = ax + hy.par[j]*dx*r3, ay + hy.par[j]*dy*r3
        sys += [(v[2*i], ax), (v[2*i+1], ay)]
    vs = hy.var_ode_sys(sys, hy.var_args.vars, order=1)
    kw = dict(compact_mode=True)
    if fp is float:
        return hy.taylor_adaptive(vs, [0.0]*12, pars=[1.0]*3, tol=1e-18, **kw)
    return hy.taylor_adaptive(vs, [hy.real(0, prec)]*12, pars=[hy.real(1, prec)]*3, fp_type=hy.real, prec=prec, **kw)
X1, Y1 = "0.97000436", "-0.24308753"
VX, VY, T = "-0.9324073681390715", "-0.8647314618349597", "6.325914009782121"
t0 = time.time(); ta = build(); print("build double", round(time.time()-t0, 2), "s")
s0 = np.array([float(X1), float(Y1), -float(X1), -float(Y1), 0, 0, -float(VX)/2, -float(VY)/2, -float(VX)/2, -float(VY)/2, float(VX), float(VY)])
t0 = time.time()
for _ in range(20):
    ta.time = 0.0; ta.state[:12] = s0; ta.state[12:] = np.eye(12).ravel(); ta.propagate_until(float(T))
print("double: one period with variational eqs", round((time.time()-t0)/20*1000, 2), "ms")
M = ta.state[12:].reshape(12, 12)
a = np.trace(M)-8; b = (a*a-(np.trace(M@M)-8))/2
disc = a*a-4*(b-2); r1, r2 = (a+np.sqrt(complex(disc)))/2, (a-np.sqrt(complex(disc)))/2
print("a, b =", a, b, " stability indices rho =", r1, r2, " angles/2pi =", np.arccos(r1.real/2)/(2*np.pi), np.arccos(r2.real/2)/(2*np.pi))
for prec in (113, 200):
    t0 = time.time(); tm = build(hy.real, prec); tb = time.time()-t0
    R = lambda s: hy.real(s, prec)
    st = [R(X1), R(Y1), -R(X1), -R(Y1), R("0"), R("0")]
    hx, hy_ = R(VX)/R("2"), R(VY)/R("2")
    st += [-hx, -hy_, -hx, -hy_, R(VX), R(VY)]
    full = st + [R("1") if i//12 == i % 12 else R("0") for i in range(144)]
    t0 = time.time(); tm.time = R("0"); tm.state[:] = np.array(full, dtype=object) if False else full
    tm.propagate_until(R(T)); tr = time.time()-t0
    Mm = np.array([float(x) for x in tm.state[12:]]).reshape(12, 12)
    print(f"prec {prec}: build {tb:.1f}s, run {tr:.2f}s, max |M_mp - M_double| = {np.max(np.abs(Mm-M)):.2e}")
