"""Experiment 004 (coordinator prototype): information truncation K, separately from the size N
of the Hill matrix. Figure-eight. Verdict taken from trace-based stability indices (which are
insensitive, to first order, to the splitting of the trivial multipliers), in plain time and with
a regularised clock."""
import sys, pathlib, numpy as np
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src")); sys.path.insert(0, str(ROOT / "experiments/001_clock"))
from rfi import stability as stab, hill
import clock_proto as cp

X1, Y1 = 0.97000436, -0.24308753
VX, VY, T = -0.9324073681390715, -0.8647314618349597, 6.325914009782121
s0 = np.array([X1, Y1, -X1, -Y1, 0, 0, -VX/2, -VY/2, -VX/2, -VY/2, VX, VY]); m = [1.0, 1.0, 1.0]
ref = np.sort(np.real(stab.stability_indices(stab.monodromy(s0, m, T, 2)[0], 8)[0]))
print("reference rho", ref)
N = 48
def cut(tab, K):
    out = np.zeros_like(tab); ns = tab.shape[0]
    for k in range(-K, K+1): out[k % ns] = tab[k % ns]
    return out
table, _ = hill.tidal_table(s0, m, T, 2, 1024)
print("\nplain time: K, verdict, rho, error")
for K in (0, 2, 4, 6, 8, 10, 12, 14, 16, 20, 24, 32):
    H = hill.analyse(s0, m, T, 2, N, table=cut(table, K))
    rho = np.array([complex(*r) for r in H["rho"]])
    err = np.max(np.abs(np.sort_complex(rho) - ref)) if np.all(np.abs(rho.imag) < 1e-9) else float("nan")
    print(f"  K={K:2d} {H['verdict']:9s} {H['type']} rho={[f'{r.real:+.5f}{r.imag:+.1e}j' for r in rho]} err={err:.1e}")
for p in (1.5,):
    gk, gKk, Ttau = cp.clock_tables(s0, m, T, p, 1024)
    print(f"\nclock p={p}: K, rho, error")
    for K in (0, 2, 4, 6, 8, 10, 12, 14, 16, 20, 24):
        rho = cp.hill_clock(cut(gk, K), cut(gKk, K), Ttau, N)
        v, t = stab.classify(rho)
        err = np.max(np.abs(np.sort(rho.real) - ref)) if np.all(np.abs(rho.imag) < 1e-9) else float("nan")
        print(f"  K={K:2d} {v:9s} {t} rho={[f'{r.real:+.5f}{r.imag:+.1e}j' for r in rho]} err={err:.1e}")
