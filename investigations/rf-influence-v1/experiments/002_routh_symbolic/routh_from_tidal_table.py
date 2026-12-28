"""Experiment 002: derive Routh's criterion symbolically from the tidal table of the circular
Lagrange orbit (candidate C1 in closed form for the simplest case).

For a uniformly rotating configuration the tidal matrix is K(t) = R(wt) K(0) R(-wt): its table
holds only harmonics 0 and +-2. Writing xi = R(wt) u turns xi'' = K(t) xi into the
constant-coefficient system  u'' + 2 w J u' - w^2 u = K(0) u.  Its characteristic polynomial in
s gives the Floquet exponents exactly.
"""
import sympy as sp

m1, m2, m3, s = sp.symbols("m1 m2 m3 s", positive=True)
M = m1 + m2 + m3
a = sp.Integer(1)                      # side of the triangle
w2 = M / a**3                          # angular velocity squared
q = [sp.Matrix([0, 0]), sp.Matrix([a, 0]), sp.Matrix([a / 2, sp.sqrt(3) * a / 2])]
ms = [m1, m2, m3]
K = sp.zeros(6, 6)
for i in range(3):
    for j in range(3):
        if i == j:
            continue
        d = q[j] - q[i]
        r = sp.sqrt(d.dot(d))
        B = sp.eye(2) / r**3 - 3 * d * d.T / r**5
        K[2*i:2*i+2, 2*j:2*j+2] += ms[j] * B
        K[2*i:2*i+2, 2*i:2*i+2] -= ms[j] * B
J = sp.kronecker_product(sp.eye(3), sp.Matrix([[0, -1], [1, 0]]))
w = sp.sqrt(w2)
P = (s**2 * sp.eye(6) + 2 * w * s * J - w2 * sp.eye(6) - K)
char = sp.factor(sp.simplify(P.det()))
print("characteristic polynomial, factored:\n ", char)
beta = 27 * (m1*m2 + m2*m3 + m3*m1) / M**2
quartic = s**4 + w2 * s**2 + sp.Rational(27, 4) * (m1*m2 + m2*m3 + m3*m1) * w2**2 / M**2
print("\nremainder after dividing by s^4 + w^2 s^2 + (beta/4) w^4:", sp.simplify(sp.rem(sp.expand(char), sp.expand(quartic), s)))
print("quotient:", sp.factor(sp.quo(sp.expand(char), sp.expand(quartic), s)))
print("\nnon-trivial exponents: s^2 = w^2 (-1 +- sqrt(1 - beta)) / 2, beta =", beta)
print("=> all four exponents imaginary iff beta < 1 (Routh's criterion)")
print("time-averaged table entry K_0 eigenvalues / w^2:", [sp.simplify(e / w2) for e in ((K + J * K * J.T) / 2).eigenvals().keys()])
