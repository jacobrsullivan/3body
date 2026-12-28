#!/usr/bin/env python3
"""Rhythm tables (Fourier series) for the figure-eight three-body orbit.

Equal masses m = 1, G = 1, planar. Starts from Simo's 8-digit starting values,
refines the velocity and period until the orbit closes, then writes each metric
as  constant + sum of amplitude * cos(k * w * t)  with w = 2*pi/T.

Two independent integrators are used: heyoka (Taylor series) for the tables and
SciPy DOP853 (Runge-Kutta) as a cross-check. The tables are then tested against
a direct 100-period simulation at random times.

Run:  python figure_eight_tables.py   (writes figure_eight_tables.json beside it)
"""
import json
import pathlib

import heyoka as hy
import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import least_squares

HERE = pathlib.Path(__file__).resolve().parent
N = 4096  # samples per period for the Fourier analysis

# ---------------------------------------------------------------- dynamics
names = ["x1", "y1", "x2", "y2", "x3", "y3", "u1", "w1", "u2", "w2", "u3", "w3"]
V = hy.make_vars(*names)
x1, y1, x2, y2, x3, y3, u1, w1, u2, w2, u3, w3 = V


def _acc(xa, ya, xb, yb, xc, yc):
    rb = ((xb - xa) ** 2 + (yb - ya) ** 2) ** -1.5
    rc = ((xc - xa) ** 2 + (yc - ya) ** 2) ** -1.5
    return (xb - xa) * rb + (xc - xa) * rc, (yb - ya) * rb + (yc - ya) * rc


a1 = _acc(x1, y1, x2, y2, x3, y3)
a2 = _acc(x2, y2, x1, y1, x3, y3)
a3 = _acc(x3, y3, x1, y1, x2, y2)
SYS = [(x1, u1), (y1, w1), (x2, u2), (y2, w2), (x3, u3), (y3, w3),
       (u1, a1[0]), (w1, a1[1]), (u2, a2[0]), (w2, a2[1]), (u3, a3[0]), (w3, a3[1])]
TA = hy.taylor_adaptive(SYS, [1.0, 0.0, -1.0, 0.0, 0.0, 0.5] + [0.0] * 6, tol=1e-18)


def flow_grid(s0, times):
    """State at each time (times increasing, starting at 0), heyoka."""
    TA.time = 0.0
    TA.state[:] = s0
    return np.asarray(TA.propagate_grid(np.asarray(times, dtype=float))[-1])


def flow_to(s0, t):
    TA.time = 0.0
    TA.state[:] = s0
    TA.propagate_until(float(t))
    return TA.state.copy()


def rhs_numpy(_t, s):
    q = s[:6].reshape(3, 2)
    acc = np.zeros((3, 2))
    for i in range(3):
        for j in range(3):
            if i != j:
                d = q[j] - q[i]
                acc[i] += d / np.dot(d, d) ** 1.5
    return np.concatenate([s[6:], acc.ravel()])


def energy(s):
    q, v = s[:6].reshape(3, 2), s[6:].reshape(3, 2)
    pot = -sum(1.0 / np.linalg.norm(q[i] - q[j]) for i, j in ((0, 1), (0, 2), (1, 2)))
    return 0.5 * np.sum(v * v) + pot


def ang_mom(s):
    q, v = s[:6].reshape(3, 2), s[6:].reshape(3, 2)
    return float(np.sum(q[:, 0] * v[:, 1] - q[:, 1] * v[:, 0]))


# ------------------------------------------------- starting state, refined
X1, Y1 = 0.97000436, -0.24308753          # Simo's position of body 1 (kept fixed)
GUESS = np.array([-0.93240737, -0.86473146, 6.32591398])  # v3x, v3y, period


def state0(u):
    vx, vy = u[0], u[1]
    return np.array([X1, Y1, -X1, -Y1, 0.0, 0.0,
                     -vx / 2, -vy / 2, -vx / 2, -vy / 2, vx, vy])


def closure(u):
    s0 = state0(u)
    return flow_to(s0, u[2]) - s0


sol = least_squares(closure, GUESS, method="lm", xtol=1e-15, ftol=1e-15, gtol=1e-15,
                    diff_step=1e-7)
U = sol.x
S0, T = state0(U), float(U[2])
W = 2 * np.pi / T
closure_err = float(np.max(np.abs(closure(U))))

# independent integrator over one period
rk = solve_ivp(rhs_numpy, (0, T), S0, method="DOP853", rtol=3e-14, atol=1e-15)
cross_check = float(np.max(np.abs(rk.y[:, -1] - flow_to(S0, T))))

# ---------------------------------------------------------------- metrics


def metrics(states):
    s = np.atleast_2d(states)
    q = s[:, :6].reshape(-1, 3, 2)
    v = s[:, 6:].reshape(-1, 3, 2)
    return {
        "separation_12": np.linalg.norm(q[:, 0] - q[:, 1], axis=1),
        "speed_3": np.linalg.norm(v[:, 2], axis=1),
        "size": np.sqrt(np.sum(q * q, axis=(1, 2)) / 3.0),
        "kinetic": 0.5 * np.sum(v * v, axis=(1, 2)),
        "path_x": q[:, 2, 0],
        "path_y": q[:, 2, 1],
    }


grid = np.arange(N) * T / N
ST = flow_grid(S0, np.append(grid, T))
energy_drift = float(np.max(np.abs([energy(s) - energy(S0) for s in ST])))

# Simo's 8-digit position leaves the eight turned by a tiny angle. Find the angle
# that puts the long axis on x (it removes the base rhythm from y) and turn the
# frame. Separations, speeds, size and energy are unchanged by this.
_q3 = ST[:N, 4:6]
_c = np.fft.rfft(_q3, axis=0)[1]
TILT = float(np.arctan2(_c[1].imag, _c[0].imag))


def turn(states):
    s = np.atleast_2d(states).copy()
    c, sn = np.cos(-TILT), np.sin(-TILT)
    for i in range(0, 12, 2):
        xx, yy = s[:, i].copy(), s[:, i + 1].copy()
        s[:, i], s[:, i + 1] = c * xx - sn * yy, sn * xx + c * yy
    return s


_metrics_raw = metrics


def metrics(states):  # noqa: F811  (frame-aligned version)
    return _metrics_raw(turn(states))


M = metrics(ST[:N])

# choreography check: the other pairs and bodies follow the same curves, shifted
# by a third of the period
_third = N // 3 if N % 3 == 0 else None
_q = ST[:N, :6].reshape(-1, 3, 2)
_v = ST[:N, 6:].reshape(-1, 3, 2)
_d = {(i, j): np.linalg.norm(_q[:, i] - _q[:, j], axis=1) for i, j in ((0, 1), (0, 2), (1, 2))}
_sp = [np.linalg.norm(_v[:, i], axis=1) for i in range(3)]


def fourier(f):
    c = np.fft.rfft(f) / len(f)
    a = 2 * c.real
    b = -2 * c.imag
    a[0] = c[0].real
    b[0] = 0.0
    return a, b


def series(a, b, t, keep):
    out = np.zeros_like(t)
    for k in keep:
        out += a[k] * np.cos(k * W * t) + b[k] * np.sin(k * W * t)
    return out


# test set: random times over 100 periods, direct simulation
rng = np.random.default_rng(20261224)
t_test = np.sort(rng.uniform(0, 100 * T, 4000))
ST_test = flow_grid(S0, np.concatenate([[0.0], t_test]))[1:]
M_test = metrics(ST_test)
# the same test with the independent integrator over 10 periods
t_rk = np.sort(rng.uniform(0, 10 * T, 500))
rk10 = solve_ivp(rhs_numpy, (0, 10 * T), S0, method="DOP853", rtol=3e-14, atol=1e-15,
                 t_eval=t_rk)
M_rk = metrics(rk10.y.T)

out = {
    "units": "G = 1, each mass = 1",
    "start": {"body1": [X1, Y1], "body2": [-X1, -Y1], "body3": [0.0, 0.0],
              "v1": [S0[6], S0[7]], "v2": [S0[8], S0[9]], "v3": [S0[10], S0[11]]},
    "period": T, "base_rhythm": W,
    "energy": float(energy(S0)), "angular_momentum": ang_mom(S0),
    "checks": {"closure_error": closure_err, "integrator_cross_check_one_period": cross_check,
               "energy_drift_one_period": energy_drift,
               "refinement_shift_from_simo": (U - GUESS).tolist()},
    "metrics": {},
}

fine = np.linspace(0, T, 200001)
for name, f in M.items():
    a, b = fourier(f)
    amp = np.hypot(a, b)
    order = [int(k) for k in np.argsort(-amp) if amp[k] > 1e-13]
    full = series(a, b, fine, order)
    rows = [{"k": k, "cos": float(a[k]), "sin": float(b[k])} for k in sorted(order)
            if amp[k] > 1e-10]
    acc = []
    for thr in (1e-2, 1e-4, 1e-6, 1e-8, 1e-10):
        keep = [k for k in order if k == 0 or amp[k] > thr]
        e100 = float(np.max(np.abs(series(a, b, t_test, keep) - M_test[name])))
        e_rk = float(np.max(np.abs(series(a, b, t_rk, keep) - M_rk[name])))
        acc.append({"smallest_amplitude_kept": thr, "terms": len(keep),
                    "max_error_100_periods": e100,
                    "max_error_10_periods_independent_integrator": e_rk})
    out["metrics"][name] = {
        "min": float(full.min()), "max": float(full.max()), "average": float(a[0]),
        "largest_sine_amplitude": float(np.max(np.abs(b))),
        "terms": rows, "accuracy": acc,
    }

# time shifts between bodies and pairs, checked with the series themselves
def _shifted(name, shift):
    a, b = fourier(M[name])
    keep = [k for k in range(len(a)) if np.hypot(a[k], b[k]) > 1e-13]
    return series(a, b, grid + shift, keep)


shift_checks = {}
for label, target, name in (("separation_23", _d[(1, 2)], "separation_12"),
                            ("separation_13", _d[(0, 2)], "separation_12"),
                            ("speed_1", _sp[0], "speed_3"),
                            ("speed_2", _sp[1], "speed_3")):
    errs = {sg: float(np.max(np.abs(_shifted(name, sg * T / 3) - target))) for sg in (1, -1)}
    best = min(errs, key=errs.get)
    shift_checks[label] = {"shift_in_periods": best / 3.0, "max_error": errs[best]}
_qt = turn(ST[:N])[:, :6].reshape(-1, 3, 2)
for body in (0, 1):
    errs = {}
    for sg in (1, -1):
        ex = np.max(np.abs(_shifted("path_x", sg * T / 3) - _qt[:, body, 0]))
        ey = np.max(np.abs(_shifted("path_y", sg * T / 3) - _qt[:, body, 1]))
        errs[sg] = float(max(ex, ey))
    best = min(errs, key=errs.get)
    shift_checks[f"position_{body + 1}"] = {"shift_in_periods": best / 3.0,
                                           "max_error": errs[best]}
out["checks"]["time_shift_checks"] = shift_checks
out["checks"]["frame_turn_radians"] = TILT
out["checks"]["largest_cosine_amplitude_in_path"] = float(max(
    np.max(np.abs(fourier(M["path_x"])[0])), np.max(np.abs(fourier(M["path_y"])[0]))))

(HERE / "figure_eight_tables.json").write_text(json.dumps(out, indent=1))
print(json.dumps({k: out[k] for k in ("period", "base_rhythm", "energy", "angular_momentum",
                                      "start", "checks")}, indent=1))
for name, m in out["metrics"].items():
    print(name, "min", m["min"], "max", m["max"], "avg", m["average"],
          "max sine", m["largest_sine_amplitude"])
    print("   k:", [r["k"] for r in m["terms"]][:24])
    for r in m["accuracy"]:
        print("  ", r)
