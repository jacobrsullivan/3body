"""Step 1a: check that the closed-form Lagrange data used in the sanity test of P2 are what the
campaign's labeller computes. For a few circular Lagrange orbits (m3 = 1) the reduced
characteristic coefficients (a, b) from
    s^4 + w^2 s^2 + (beta/4) w^4 = 0,  rho = 2 cosh(2 pi s / w),  a = rho1 + rho2, b = rho1 rho2 + 2
are compared with rfi.labels.analyse_double (variational equations, trace-based indices).

Output: results/031_boundary_symbolic/lagrange_check.csv
"""
from common import *  # noqa: F401,F403
from rfi import dynamics as dyn
from rfi import labels
import p2_procedure as P


def lagrange_state(m):
    m = np.asarray(m, float)
    M = m.sum()
    q = np.array([[1.0, 0.0], [-0.5, np.sqrt(3) / 2], [-0.5, -np.sqrt(3) / 2]]) / np.sqrt(3)   # side 1
    q = q - (m[:, None] * q).sum(0) / M
    w = np.sqrt(M)                                                                              # w^2 = M / side^3
    v = w * np.column_stack([-q[:, 1], q[:, 0]])
    return dyn.flatten(q, v), 2 * np.pi / w


def exact_ab(m1, m2):
    beta = 27 * (m1 * m2 + m1 + m2) / (m1 + m2 + 1) ** 2
    root = np.sqrt(complex(1 - beta))
    r1 = 2 * np.cosh(2 * np.pi * np.sqrt((-1 + root) / 2))
    r2 = 2 * np.cosh(2 * np.pi * np.sqrt((-1 - root) / 2))
    return (r1 + r2).real, (r1 * r2).real + 2, beta


def main():
    rows = []
    for m1, m2 in ((30.0, 0.1), (60.0, 1.0), (80.0, 0.5), (27.0, 0.1), (40.0, 1.0), (20.0, 2.0), (70.0, 2.0), (76.0, 2.0)):
        s0, T = lagrange_state([m1, m2, 1.0])
        r = labels.analyse_double(s0, np.array([m1, m2, 1.0]), T, 2)
        a, b, beta = exact_ab(m1, m2)
        an, bn = r["coeffs"]
        rows.append(dict(m1=m1, m2=m2, beta=beta, a_exact=a, a_labeller=an, b_exact=b, b_labeller=bn,
                         rel_err_a=abs(an - a) / max(1, abs(a)), rel_err_b=abs(bn - b) / max(1, abs(b)),
                         margin_exact=float(P.true_margin(np.array([a]), np.array([b]))[0]), margin_labeller=r["margin"]))
    t = pd.DataFrame(rows)
    t.to_csv(RES / "lagrange_check.csv", index=False)
    pd.set_option("display.width", 220)
    print(t.to_string(float_format=lambda x: f"{x:.6g}"))


if __name__ == "__main__":
    main()
