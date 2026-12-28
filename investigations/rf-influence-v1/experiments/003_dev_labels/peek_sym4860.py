"""Coordinator scout on the development catalogue (Hristov et al., 4,860 free-fall orbits with
central symmetry): confirm the starting-state convention and compare our O1 with their eigenvalues
on the first few orbits."""
import sys, pathlib, re, numpy as np
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))
from rfi import dynamics as dyn, stability as stab
raw = ROOT / "data/raw/hristov/3bodysym4860"
rows = [l.split() for l in (raw / "euler_100_4860.txt").read_text().splitlines() if l.strip()]
txt = (raw / "res_eigen.txt").read_text()
blocks = re.split(r"i\.c\.\s+\d+\s+-->", txt)[1:]
def parse_block(b):
    lines = [l for l in b.strip().splitlines() if l.strip()]
    ev = []
    for l in lines[:4]:
        mm = re.match(r"\s*(\S+)\s+([+-])\s+(\S+)i", l)
        ev.append(complex(float(mm.group(1)), float(mm.group(3)) * (1 if mm.group(2) == "+" else -1)))
    return ev
print(len(rows), "starting states;", len(blocks), "eigenvalue blocks")
m = [1.0, 1.0, 1.0]
for i in list(range(6)) + [100, 1000, 4859]:
    vx, vy, T, Ts = (float(x) for x in rows[i])
    s0 = np.array([-1, 0, 1, 0, 0, 0, vx, vy, vx, vy, -2*vx, -2*vy], float)
    E = dyn.energy(s0, m, 2)
    c1 = dyn.closure_error(s0, m, T, 2)
    A = stab.analyse(s0, m, T, 2)
    theirs = parse_block(blocks[i])
    rho_theirs = sorted([(theirs[0] + 1/theirs[0]).real, (theirs[1] + 1/theirs[1]).real])
    ours = sorted(r[0] for r in A["rho"])
    print(f"ic {i+1}: T={T:.4f} T*={Ts:.4f} (T|E|^1.5={T*abs(E)**1.5:.4f}) closure(T)={c1:.1e} O1={A['verdict']} {A['type']} "
          f"rho ours={ours} theirs={rho_theirs} radius ours={A['spectral_radius']:.6e} theirs={max(abs(e) for e in theirs):.6e}")
