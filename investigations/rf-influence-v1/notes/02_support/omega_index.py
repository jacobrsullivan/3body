# omega-Morse index of a periodic planar three-body orbit (G = 1, unit masses, Euler half-twist start) and
# comparison with its Floquet multipliers.  Self-contained; needs numpy and scipy only.
#
#   python omega_index.py fourier <ics> <eig> <row> [K]          truncated Hill matrix in a Fourier basis (smooth orbits only)
#   python omega_index.py fe      <ics> <eig> <row> <thetas> <eta1> [eta2 ...]   P1 finite elements on an adapted mesh + block LDL inertia
#   python omega_index.py krein   <ics> <eig> <row> [row ...]    Krein signs of the elliptic multipliers
#
# <ics> = stab_ics_num.txt (rows "n) vx vy T T*"), <eig> = stab_eig.txt, as fetched by fetch_tables.sh.
# Second variation used throughout: h(xi) = int_0^T |xi'|^2 - xi^T HessV(q(t)) xi dt, V = -sum_{i<j} 1/r_ij, on xi(t+T) = e^{i theta} xi(t).
import sys, re, time, numpy as np
from scipy.integrate import solve_ivp

def rhs(t, y):
    q = y[:6].reshape(3, 2); a = np.zeros((3, 2))
    for i in range(3):
        for j in range(3):
            if i != j:
                d = q[j] - q[i]; a[i] += d/np.linalg.norm(d)**3
    return np.concatenate([y[6:12], a.ravel()])

def hessV(q):
    q = np.asarray(q).reshape(3, 2); H = np.zeros((6, 6))
    for i in range(3):
        for j in range(i+1, 3):
            d = q[i] - q[j]; r = np.linalg.norm(d)
            B = np.eye(2)/r**3 - 3*np.outer(d, d)/r**5
            for (a, b, s) in [(i, i, 1), (j, j, 1), (i, j, -1), (j, i, -1)]:
                H[2*a:2*a+2, 2*b:2*b+2] += s*B
    return H

def rhs_var(t, y):
    A = np.zeros((12, 12)); A[:6, 6:] = np.eye(6); A[6:, :6] = -hessV(y[:6])
    return np.concatenate([rhs(t, y[:12]), (A @ y[12:].reshape(12, 12)).ravel()])

def load(ics_file, eig_file):
    ics = {}
    for line in open(ics_file):
        p = line.split(); ics[int(p[0].rstrip(')'))] = [float(x) for x in p[1:5]]
    txt = open(eig_file).read(); blocks = re.split(r'i\.c\.\s+(\d+)', txt)[1:]
    ang = {int(blocks[k]): sorted(float(x) for x in blocks[k+1].split('stability angles:')[1].split()) for k in range(0, len(blocks), 2)}
    return ics, ang

def orbit(ic, variational=False):
    vx, vy, T, Ts = ic
    y0 = np.array([-1, 0, 0, 0, 1, 0, vx, vy, -2*vx, -2*vy, vx, vy], float)
    if variational:
        s = solve_ivp(rhs_var, [0, T], np.concatenate([y0, np.eye(12).ravel()]), method='DOP853', rtol=1e-13, atol=1e-13)
        return y0, T, s.y[:12, -1], s.y[12:, -1].reshape(12, 12)
    s = solve_ivp(rhs, [0, T], y0, method='DOP853', rtol=1e-13, atol=1e-13, dense_output=True)
    return y0, T, s.y[:, -1], s

def reduced_traces(M):                      # 8 unit multipliers + two reciprocal pairs: T_j = lambda_j + 1/lambda_j
    a = np.trace(M); b = 0.5*(a*a - np.trace(M @ M))
    s = a - 8; p = b - 28 - 8*s - 2
    d = np.sqrt(s*s - 4*p + 0j); return (s + d)/2, (s - d)/2

def parity_pred(theta, T1, T2):
    return np.sign(np.real((2*np.cos(theta) - T1)*(2*np.cos(theta) - T2)))

mode = sys.argv[1]; ics, ang = load(sys.argv[2], sys.argv[3])
if mode == 'krein':
    J = np.block([[np.zeros((6, 6)), np.eye(6)], [-np.eye(6), np.zeros((6, 6))]])
    for row in map(int, sys.argv[4:]):
        y0, T, yT, M = orbit(ics[row], True)
        T1, T2 = reduced_traces(M)
        print('row', row, 'closure %.1e  |M^T J M - J| %.1e  T1,T2 from traces: %.9f %.9f' % (np.linalg.norm(yT - y0), np.abs(M.T @ J @ M - J).max(), T1.real, T2.real))
        w, V = np.linalg.eig(M)
        for lam, v in zip(w, V.T):
            if abs(abs(lam) - 1) < 1e-6 and lam.imag > 1e-4:
                kappa = (1j*np.conj(v) @ J @ v).real
                print('   multiplier %.10f%+.10fi  angle/2pi %.8f (published %s)  Krein sign of i v^H J v: %s' % (lam.real, lam.imag, np.angle(lam)/(2*np.pi), ang[row], '+' if kappa > 0 else '-'))
elif mode == 'fourier':
    row = int(sys.argv[4]); K = int(sys.argv[5]) if len(sys.argv) > 5 else 48
    y0, T, yT, sol = orbit(ics[row]); nu = ang[row]; T1, T2 = 2*np.cos(2*np.pi*nu[0]), 2*np.cos(2*np.pi*nu[1])
    N = 2**14; tt = np.arange(N)*T/N; Q = sol.sol(tt)[:6].T
    What = np.fft.fft(np.array([hessV(q) for q in Q]), axis=0)/N
    print('row', row, 'closure %.1e  2 pi nu = %s  max|What_n| at n=K: %.1e (must be tiny for this method to be valid)' % (np.linalg.norm(yT - y0), np.round(2*np.pi*np.array(nu), 5), np.abs(What[K]).max()))
    ks = np.arange(-K, K+1); n = len(ks)
    B = -What[(ks[:, None] - ks[None, :]) % N].transpose(0, 2, 1, 3).reshape(6*n, 6*n)
    def spectrum(th):
        H = B + np.kron(np.diag(((2*np.pi*ks + th)/T)**2), np.eye(6))
        return np.linalg.eigvalsh((H + H.conj().T)/2)
    ev0 = spectrum(0.0)
    print('   theta = 0: lowest eigenvalues', np.round(ev0[:8], 6), ' -> index %d, nullity %d (|eig| < 1e-7)' % ((ev0 < -1e-7).sum(), (abs(ev0) < 1e-7).sum()))
    thetas = np.concatenate([np.linspace(0.002, 0.1, 50), np.linspace(0.1, np.pi, 300)[1:]])
    idx = [int((spectrum(th) < -1e-10).sum()) for th in thetas]
    jumps = [(round(float(thetas[j-1]), 4), round(float(thetas[j]), 4), idx[j-1], idx[j]) for j in range(1, len(idx)) if idx[j] != idx[j-1]]
    ok = sum(((-1)**i) == parity_pred(th, T1, T2) for i, th in zip(idx, thetas))
    print('   index at theta=0.002: %d ; at pi: %d ; jumps (theta_before, theta_after, i_before, i_after): %s' % (idx[0], idx[-1], jumps))
    print('   parity rule (-1)^i == sign[(2cos th - T1)(2cos th - T2)] holds on %d of %d samples' % (ok, len(thetas)))
    i0 = int((ev0 < -1e-7).sum())
    print('   Bott sums ind(gamma^k) = i_1 + sum_{j=1..k-1} i_{exp(2 pi i j/k)}:', {k: i0 + sum(int((spectrum(2*np.pi*j/k) < -1e-10).sum()) for j in range(1, k)) for k in (2, 3, 4, 5, 6)})
elif mode == 'fe':
    row = int(sys.argv[4]); thetas = [float(x) for x in sys.argv[5].split(',')]; etas = [float(x) for x in sys.argv[6:]]
    y0, T, yT, sol = orbit(ics[row]); nu = ang[row]; T1, T2 = 2*np.cos(2*np.pi*nu[0]), 2*np.cos(2*np.pi*nu[1])
    print('row', row, 'closure %.1e  2 pi nu = %s  predicted parity at thetas %s: %s' % (np.linalg.norm(yT - y0), np.round(2*np.pi*np.array(nu), 5), thetas, ['even' if parity_pred(th, T1, T2) > 0 else 'odd' for th in thetas]))
    def rmin(t):
        q = sol.sol(t)[:6].reshape(3, 2); return min(np.linalg.norm(q[i] - q[j]) for i in range(3) for j in range(i+1, 3))
    def mesh(eta):
        t = [0.0]
        while t[-1] < T: t.append(min(T, t[-1] + min(eta*rmin(t[-1])**1.5, T/200)))
        if t[-1] - t[-2] < 0.3*(t[-2] - t[-3]): t.pop(-2)
        return np.array(t)
    def neg_count(tm, theta):                # inertia of the cyclic block-tridiagonal P1 matrix by block elimination
        n = len(tm) - 1; h = np.diff(tm); rho = np.exp(1j*theta); I6 = np.eye(6)
        Wm = [hessV(sol.sol(0.5*(tm[j] + tm[j+1]))[:6]) for j in range(n)]
        Aaa = [I6/h[j] - h[j]*Wm[j]/3 for j in range(n)]; Aab = [-I6/h[j] - h[j]*Wm[j]/6 for j in range(n)]
        D = [(Aaa[j] + Aaa[j-1]).astype(complex) for j in range(n)]
        neg = 0; S = D[0].copy(); F = (np.conj(rho)*Aab[n-1].conj().T).astype(complex); G = D[n-1].copy()
        for k in range(n-1):
            neg += int((np.linalg.eigvalsh((S + S.conj().T)/2) < 0).sum())
            Sinv = np.linalg.inv(S); G -= F.conj().T @ Sinv @ F
            if k == n-2: break
            L = Aab[k].conj().T @ Sinv; S = D[k+1] - L @ Aab[k]; F = -L @ F
            if k+1 == n-2: F = F + Aab[n-2]
        return neg + int((np.linalg.eigvalsh((G + G.conj().T)/2) < 0).sum())
    for eta in etas:
        t0 = time.time(); tm = mesh(eta)
        print('   eta=%g nodes=%d: index at thetas %s = %s  (%.0f s)' % (eta, len(tm)-1, thetas, [neg_count(tm, th) for th in thetas], time.time()-t0))
