"""Explicit reduction of the 8 x 8 monodromy matrix to the 4 x 4 symplectic map, and indices.

Setting (planar, Jacobi coordinates, see jacobi.py).  The orbit satisfies z(T) = R(theta) z(0),
where R(theta) rotates each of the four 2-vectors of z.  Monodromy matrix

    M8 = R(-theta) Phi(T),        Phi(T) = d z(T) / d z(0).

M8 is symplectic.  It fixes the two vectors
    u1 = X_H(z0)  (shift along the orbit),      u2 = X_L(z0)  (rotation of the whole system),
and preserves the two covectors dH(z0), dL(z0), i.e. the 6-dimensional subspace
    W = ker dH  intersect  ker dL  =  { x : w(u1, x) = 0, w(u2, x) = 0 }   (it contains u1, u2).
The reduced map is the map induced by M8 on the 4-dimensional symplectic quotient W / span(u1, u2).

Generic branch ("flag").  With the Euclidean product of R^8 and J orthogonal, w(u1, u2) = 0 means
u2 is orthogonal to J u1.  Orthonormalise (u1, u2) -> (a1, a2); then {a1, a2, J a1, J a2} is an
orthonormal basis of a J-invariant 4-space S.  Its orthogonal complement C is J-invariant too and
equals the w-orthogonal complement of S.  Choose n1, n2 in C with {n1, n2, J n1, J n2} orthonormal
and set G = [n1, n2, -J n1, -J n2].  Then G^T J G = J4, W = span(a1, a2) + span(G), and the reduced
map is  M4 = -J4 G^T J M8 G  (the G-coordinates of M8 g; the parts along a1, a2 are quotiented).

Relative equilibria ("homographic" branch).  When u1 and u2 are parallel (circular Lagrange and
Euler orbits) W is 7-dimensional and the construction above is undefined.  Then the starting
state is a central configuration in rigid rotation, and the 4-space
    Hs = span{ (Q, 0), (jQ, 0), (0, P), (0, jP) }     (j = rotation by a quarter turn)
of homographic motions is invariant under the linearised flow and symplectic; M8 leaves its
w-orthogonal complement invariant, and M4 is M8 restricted to it (the four multipliers that are
not forced by symmetry or by the Kepler motion of the configuration).  This branch is exact for
every homographic orbit (also elliptic ones), which gives a cross-check of the generic branch.

Indices.  The characteristic polynomial of a 4 x 4 symplectic matrix is reciprocal,
    x^4 - A x^3 + B x^2 - A x + 1,     A = tr M4,   B = (A^2 - tr M4^2) / 2,
and the stability indices rho = lambda + 1/lambda are the roots of rho^2 - A rho + (B - 2) = 0,
with discriminant D = A^2 - 4 B + 8 = (rho1 - rho2)^2.

Signed margin (labeller B's reading of PROTOCOL.md section 2):
    margin = min( 2 - |rho1|,  2 - |rho2|,  D / 4 )
|rho| is the modulus (rho is complex when D < 0).  2 - |rho_j| > 0 exactly when pair j is on the
unit circle (given real rho_j); D / 4 < 0 exactly when the pairs form a complex quadruplet.

The code is generic in the number type: Python floats or mpmath.mpf.
"""
from __future__ import annotations

import math


# ---------------------------------------------------------------- small linear algebra on lists
def dot(x, y):
    s = x[0] * y[0]
    for i in range(1, len(x)):
        s = s + x[i] * y[i]
    return s


def Jv(x):
    """J x for J = [[0, I], [-I, 0]] on R^8."""
    return [x[4], x[5], x[6], x[7], -x[0], -x[1], -x[2], -x[3]]


def omega(x, y):
    return dot(x, Jv(y))


def matvec(M, x):
    return [dot(row, x) for row in M]


def matmul(A, B):
    n, m, p = len(A), len(B), len(B[0])
    return [[sum((A[i][k] * B[k][j] for k in range(1, m)), A[i][0] * B[0][j]) for j in range(p)] for i in range(n)]


def transpose(A):
    return [list(r) for r in zip(*A)]


def _sub_proj(x, basis):
    """x minus its components along the orthonormal vectors in basis (done twice)."""
    for _ in range(2):
        for b in basis:
            c = dot(x, b)
            x = [xi - c * bi for xi, bi in zip(x, b)]
    return x


def _unit(x, sqrt):
    n = sqrt(dot(x, x))
    return [xi / n for xi in x], n


def _complete(basis, count, sqrt, one):
    """Extend an orthonormal J-invariant basis by `count` vectors n with {n, J n} orthonormal to
    everything before; the largest projected coordinate vector is taken each time."""
    out = []
    basis = list(basis)
    for _ in range(count):
        best, bestn = None, None
        for i in range(8):
            e = [one * 0] * 8
            e[i] = one
            p = _sub_proj(e, basis)
            nn = dot(p, p)
            if bestn is None or nn > bestn:
                best, bestn = p, nn
        n, _ = _unit(best, sqrt)
        n, _ = _unit(_sub_proj(n, basis), sqrt)
        out.append(n)
        basis += [n, Jv(n)]
    return out


def flag_frame(u1, u2, sqrt=math.sqrt):
    """Generic branch.  Returns (G as list of 4 column vectors, a1, a2, sin_angle)."""
    one = u1[0] * 0 + 1
    a1, _ = _unit(u1, sqrt)
    n2 = sqrt(dot(u2, u2))
    r = _sub_proj(u2, [a1, Jv(a1)])
    a2, nr = _unit(r, sqrt)
    sin_angle = nr / n2
    n1, nn2 = _complete([a1, Jv(a1), a2, Jv(a2)], 2, sqrt, one)
    G = [n1, nn2, [-v for v in Jv(n1)], [-v for v in Jv(nn2)]]
    return G, a1, a2, sin_angle


def homographic_frame(z, sqrt=math.sqrt):
    """Symplectic basis G of the w-orthogonal complement of the homographic 4-space at z."""
    one = z[0] * 0 + 1
    zero = one * 0
    Q, P = list(z[:4]), list(z[4:])
    jQ = [-Q[1], Q[0], -Q[3], Q[2]]
    jP = [-P[1], P[0], -P[3], P[2]]
    hs = [Q + [zero] * 4, jQ + [zero] * 4, [zero] * 4 + P, [zero] * 4 + jP]
    # complement = Euclidean complement of span{J h}
    basis = []
    for h in hs:
        v, _ = _unit(_sub_proj(Jv(h), basis), sqrt)
        basis.append(v)
    N = []
    allb = list(basis)
    for _ in range(4):
        best, bestn = None, None
        for i in range(8):
            e = [zero] * 8
            e[i] = one
            p = _sub_proj(e, allb)
            nn = dot(p, p)
            if bestn is None or nn > bestn:
                best, bestn = p, nn
        v, _ = _unit(_sub_proj(best, allb), sqrt)
        N.append(v)
        allb.append(v)
    # symplectic Gram-Schmidt on N
    vs, ws = [], []
    rest = N
    while rest:
        v = rest[0]
        cand = rest[1:]
        j = max(range(len(cand)), key=lambda i: abs(omega(v, cand[i])))
        w = cand[j]
        s = omega(v, w)
        w = [wi / s for wi in w]
        new = []
        for i, x in enumerate(cand):
            if i == j:
                continue
            cv, cw = omega(v, x), omega(w, x)
            new.append([xi - cv * wi + cw * vi for xi, wi, vi in zip(x, w, v)])
        vs.append(v)
        ws.append(w)
        rest = new
    return vs + ws, hs


def reduced_map(M8, G):
    """M4 = -J4 G^T J M8 G for a symplectic basis G (list of 4 vectors) of the reduced space."""
    cols = []
    for g in G:
        y = Jv(matvec(M8, g))
        c = [dot(gi, y) for gi in G]            # G^T J M8 g
        cols.append([-c[2], -c[3], c[0], c[1]])  # -J4 c
    return transpose(cols)


def sympl_residual4(M4):
    """max |M4^T J4 M4 - J4|."""
    n = 4
    J4 = [[0, 0, 1, 0], [0, 0, 0, 1], [-1, 0, 0, 0], [0, -1, 0, 0]]
    JM = [[sum(J4[i][k] * M4[k][j] for k in range(n)) for j in range(n)] for i in range(n)]
    R = matmul(transpose(M4), JM)
    return max(abs(R[i][j] - J4[i][j]) for i in range(n) for j in range(n))


def sympl_residual8(M8):
    JM = [Jv_col for Jv_col in transpose([Jv(col) for col in transpose(M8)])]
    R = matmul(transpose(M8), JM)
    out = 0
    for i in range(8):
        for j in range(8):
            ref = 1 if j == i + 4 else (-1 if i == j + 4 else 0)
            out = max(out, abs(R[i][j] - ref))
    return out


def charpoly4(M):
    """Coefficients (c1, c2, c3, c4) of x^4 + c1 x^3 + c2 x^2 + c3 x + c4 (Faddeev-LeVerrier)."""
    n = 4
    one = M[0][0] * 0 + 1
    I = [[one if i == j else one * 0 for j in range(n)] for i in range(n)]
    Mk = [row[:] for row in I]
    cs = []
    for k in range(1, n + 1):
        AM = matmul(M, Mk)
        c = -sum(AM[i][i] for i in range(n)) / k
        cs.append(c)
        Mk = [[AM[i][j] + c * I[i][j] for j in range(n)] for i in range(n)]
    return cs


def margin_from_AB(A, B, sqrt=math.sqrt):
    """Indices and signed margin from the two coefficients.  Returns a dict of plain numbers
    (rho as (re, im) pairs, ordered by decreasing real part)."""
    D = A * A - 4 * B + 8
    zero = A * 0
    if D >= 0:
        s = sqrt(D)
        big = (A + s) / 2 if A >= 0 else (A - s) / 2      # no cancellation
        small = (B - 2) / big if big != 0 else zero
        r1, r2 = (big, small) if big >= small else (small, big)
        rho = [(r1, zero), (r2, zero)]
        s1, s2 = 2 - abs(r1), 2 - abs(r2)
    else:
        im = sqrt(-D) / 2
        mod = sqrt(A * A / 4 + im * im)
        rho = [(A / 2, im), (A / 2, -im)]
        s1 = s2 = 2 - mod
    sD = D / 4
    margin = min(s1, s2, sD)
    term = "rho1" if margin == s1 else ("rho2" if margin == s2 else "disc")
    if D < 0 and margin != sD:
        term = "rho_complex"
    return {"A": A, "B": B, "D": D, "rho": rho, "s1": s1, "s2": s2, "sD": sD, "margin": margin, "active_term": term}


def spectral_radius(rho, sqrt=math.sqrt):
    """Largest multiplier modulus implied by the indices (floats are enough for this)."""
    import cmath
    out = 1.0
    for re, im in rho:
        r = complex(float(re), float(im))
        lam = (r + cmath.sqrt(r * r - 4)) / 2
        out = max(out, abs(lam), 1 / abs(lam) if abs(lam) > 0 else 1.0)
    return out


def det_inv(M):
    """Determinant and inverse by Gaussian elimination with partial pivoting (any number type)."""
    n = len(M)
    one = M[0][0] * 0 + 1
    A = [list(M[i]) + [one if i == j else one * 0 for j in range(n)] for i in range(n)]
    det = one
    for k in range(n):
        piv = max(range(k, n), key=lambda i: abs(A[i][k]))
        if A[piv][k] == 0:
            return one * 0, None
        if piv != k:
            A[k], A[piv] = A[piv], A[k]
            det = -det
        det = det * A[k][k]
        inv = 1 / A[k][k]
        A[k] = [x * inv for x in A[k]]
        for i in range(n):
            if i != k and A[i][k] != 0:
                f = A[i][k]
                A[i] = [x - f * y for x, y in zip(A[i], A[k])]
    return det, [row[n:] for row in A]


def homographic_residual(z, u1, sqrt=math.sqrt):
    """Relative distance of the vector field u1 = X_H(z) from the homographic 4-space at z.
    Zero exactly when z is a central configuration moving homographically."""
    one = z[0] * 0 + 1
    zero = one * 0
    Q, P = list(z[:4]), list(z[4:])
    if dot(Q, Q) == 0 or dot(P, P) == 0:
        return one
    hs = [Q + [zero] * 4, [-Q[1], Q[0], -Q[3], Q[2]] + [zero] * 4,
          [zero] * 4 + P, [zero] * 4 + [-P[1], P[0], -P[3], P[2]]]
    hb = []
    for h in hs:
        v, _ = _unit(_sub_proj(h, hb), sqrt)
        hb.append(v)
    r = _sub_proj(list(u1), hb)
    return sqrt(dot(r, r)) / sqrt(dot(u1, u1))


def indices(M4, sqrt=math.sqrt, eps=2.0 ** -52):
    """Stability indices, margin and invariant checks of a reduced 4 x 4 map."""
    A = M4[0][0] + M4[1][1] + M4[2][2] + M4[3][3]
    M2 = matmul(M4, M4)
    B = (A * A - (M2[0][0] + M2[1][1] + M2[2][2] + M2[3][3])) / 2
    d = margin_from_AB(A, B, sqrt)
    d["sympl4"] = sympl_residual4(M4)
    d["M4_norm"] = max(abs(x) for row in M4 for x in row)
    # characteristic polynomial x^4 + c1 x^3 + c2 x^2 + c3 x + c4 with c1 = -A, c2 = B and
    # c4 = det M4, c3 = -det M4 * tr(M4^-1) (elimination; stable where power sums are not).
    det, inv = det_inv(M4)
    c1, c2 = -A, B
    if inv is None:
        c3, c4 = None, det
        d["recip_c3"] = d["recip_det"] = d["recip_margin_spread"] = None
    else:
        c4 = det
        c3 = -det * (inv[0][0] + inv[1][1] + inv[2][2] + inv[3][3])
        scale = max(1, abs(A))
        d["recip_c3"] = abs(c3 - c1) / scale          # reciprocity: c3 = c1
        d["recip_det"] = abs(c4 - 1)                  # reciprocity: c4 = 1
        d2 = margin_from_AB(-c3, B, sqrt)             # indices if c3 is taken instead of c1
        d["recip_margin_spread"] = abs(d2["margin"] - d["margin"])
        d["recip_rho_spread"] = max(abs(d2["rho"][i][k] - d["rho"][i][k]) for i in range(2) for k in range(2))
    d["charpoly"] = [c1, c2, c3, c4]
    d["roundoff_floor"] = 16 * eps * max(1, d["M4_norm"]) ** 2 if abs(A) > 4 else 16 * eps * max(1, d["M4_norm"])
    return d


def analyse(c, z0, zT, Phi, cs, sn, sqrt=math.sqrt, eps=2.0 ** -52, degenerate_sin=1e-6, homographic_tol=1e-9):
    """Full reduction for one integration.

    c       constants from jacobi.constants (same number type as the state)
    z0, zT  starting and final state (lists of 8)
    Phi     8 x 8 variational matrix d zT / d z0 (list of lists)
    cs, sn  cosine and sine of the rotation angle theta of the orbit
    Returns a dict of numbers in the working type (the caller converts them)."""
    from . import jacobi as jac
    # rotate back: M8 = R(-theta) Phi,  closure = R(-theta) zT - z0
    M8 = transpose([jac.rotate(col, cs, -sn) for col in transpose(Phi)])
    zb = jac.rotate(zT, cs, -sn)
    dz = [a - b for a, b in zip(zb, z0)]
    u1 = jac.X_H(c, z0, sqrt)
    u2 = jac.X_L(z0)
    G, a1, a2, sin_angle = flag_frame(u1, u2, sqrt)
    out = {"sin_angle_time_rotation": sin_angle, "closure_jacobi": max(abs(x) for x in dz)}
    q0, v0 = jac.from_jacobi(c["m"], z0)
    qb, vb = jac.from_jacobi(c["m"], zb)
    out["closure_cart"] = max(max(abs(qb[i][k] - q0[i][k]), abs(vb[i][k] - v0[i][k]))
                              for i in range(3) for k in range(2))
    E0 = jac.energy(c, z0, sqrt)
    out["dE_rel"] = abs(jac.energy(c, zT, sqrt) - E0) / abs(E0)
    out["dL"] = abs(jac.angular_momentum(zT) - jac.angular_momentum(z0))
    out["sympl8"] = sympl_residual8(M8)
    out["M8_norm"] = max(abs(x) for row in M8 for x in row)
    # residuals of the two fixed vectors (zero for an exactly closed orbit)
    n1 = sqrt(dot(u1, u1))
    n2 = sqrt(dot(u2, u2))
    r1 = matvec(M8, u1)
    r2 = matvec(M8, u2)
    out["fix_time"] = sqrt(sum((a - b) * (a - b) for a, b in zip(r1, u1))) / n1
    out["fix_rot"] = sqrt(sum((a - b) * (a - b) for a, b in zip(r2, u2))) / n2
    homog = homographic_residual(z0, u1, sqrt)
    out["homographic_residual"] = homog
    # Diagnostic only (never used for the label): the indices obtained WITHOUT reduction, by
    # subtracting four unit multipliers from the power sums of M8:  A = tr M8 - 4,
    # B = (A^2 - (tr M8^2 - 4)) / 2.  For an exactly closed orbit this equals the reduced result.
    p1 = sum(M8[i][i] for i in range(8))
    M8sq = matmul(M8, M8)
    p2 = sum(M8sq[i][i] for i in range(8))
    A_ts = p1 - 4
    ts = margin_from_AB(A_ts, (A_ts * A_ts - (p2 - 4)) / 2, sqrt)
    out["trace_sub_margin"] = ts["margin"]
    out["trace_sub_rho"] = ts["rho"]
    res = {}
    if sin_angle >= degenerate_sin:
        M4 = reduced_map(M8, G)
        res["flag"] = indices(M4, sqrt, eps)
        leak = 0   # components of M8 g conjugate to u1, u2: zero when W is invariant
        for g in G:
            y = matvec(M8, g)
            for a in (a1, a2):
                leak = max(leak, abs(dot(Jv(a), y)))
        res["flag"]["leak"] = leak
    if homog < homographic_tol:
        Gh, _ = homographic_frame(z0, sqrt)
        res["homographic"] = indices(reduced_map(M8, Gh), sqrt, eps)
    if "flag" in res:
        branch = "flag"
    elif "homographic" in res:
        branch = "homographic"
    else:
        raise ValueError("time shift and rotation are parallel but the state is not a relative "
                         "equilibrium of a central configuration; no reduction available")
    out["branch"] = branch
    out.update(res[branch])
    other = "homographic" if branch == "flag" else "flag"
    if other in res:
        out["xcheck_branch"] = other
        out["xcheck_rho"] = res[other]["rho"]
        out["xcheck_margin"] = res[other]["margin"]
    return out
