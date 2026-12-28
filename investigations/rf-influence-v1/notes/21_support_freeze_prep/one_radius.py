# The fixed reading "one radius fitted on all development families" (lock section 5, 4.6), formed on
# the 855 in-scope development orbits of rounds 1 to 3 (development data only; no round-4 orbit).
# Reading used here (the lock names none for several ladders): the C0 construction of the lock applied to the
# union of the rungs of all development ladders: cuts u_1/2, geometric means of consecutive distinct rungs, 2 u_m;
# the cut with the most near pairs right over all orbits, the smallest such cut on a tie.
import sys, json, math
from pathlib import Path
import numpy as np
ROOT = Path('/Users/bob/Developer/3body/wp1-wp4-demo-v1/investigations/rf-influence-v1')
sys.path.insert(0, str(ROOT/'experiments'/'134_round4_sims'))
import sims_common as C
st = C.stats()
sys.path.insert(0, str(ROOT/'experiments'/'132_round4_rule'))
import r4_dev
names = list(C.R3_SETS) + list(C.DEV_SETS)
orbs = []
per_set = {}
for name in names:
    recs = r4_dev.round3(name) if name in C.R3_SETS else r4_dev.development(name)
    per_set[name] = len(recs)
    for r in recs:
        rungs = np.asarray(r['rungs'], float)
        share = np.asarray(r['n_regular'], float) / np.asarray(r['n'], float)
        rho, code = st.rho50_coded(rungs, share)
        assert abs(rho / r['rho50'] - 1) < 1e-12 and code == r['code'], r['key']
        near = st.near_pairs(rungs, rho)
        yes = share >= st.LEVEL
        orbs.append((name, rungs, yes, near))
print('sets', per_set, 'orbits', len(orbs))
U = np.array(sorted({float(v) for _, rungs, _, _ in orbs for v in rungs}))
cuts = np.concatenate([[U[0] / 2], np.sqrt(U[:-1] * U[1:]), [U[-1] * 2]])
tot = np.zeros(len(cuts), dtype=np.int64)
n_near = 0
for name, rungs, yes, near in orbs:
    n_near += int(near.sum())
    for j, c in enumerate(cuts):
        tot[j] += int((((rungs <= c) == yes) & near).sum())
j = int(np.argmax(tot))
best = int(tot[j])
ties = [k for k in range(len(cuts)) if tot[k] == best]
print('distinct rungs in the union', len(U), 'cuts', len(cuts), 'near pairs', n_near)
print('most near pairs right', best, 'share', best / n_near)
print('cut (smallest on a tie)', repr(float(cuts[j])), 'index', j, 'tied cuts', [float(cuts[k]) for k in ties])
lo = U[j - 1] if j > 0 else 0.0
hi = U[j] if j < len(U) else math.inf
print('the count is the same for every radius P with', repr(float(lo)), '<= P <', repr(float(hi)))
order = np.argsort(-tot)[:6]
print('six best cuts', [(float(cuts[k]), int(tot[k])) for k in order])
# the same on the 0.25-decade grid of the lock (section 9.1) as a second reading
g = np.array([float(f'{10 ** (-jj / 4):.3g}') for jj in range(1, 25)])[::-1]
gc = np.concatenate([[g[0] / 2], np.sqrt(g[:-1] * g[1:]), [g[-1] * 2]])
tg = np.zeros(len(gc), dtype=np.int64)
for name, rungs, yes, near in orbs:
    for jj, c in enumerate(gc):
        tg[jj] += int((((rungs <= c) == yes) & near).sum())
jg = int(np.argmax(tg))
print('second reading, cuts of the 24-value grid of lock 9.1:', repr(float(gc[jg])), int(tg[jg]), int(tg[jg]) / n_near)
json.dump({'orbits': len(orbs), 'per_set': per_set, 'near_pairs': n_near, 'union_rungs': len(U), 'best_right': best,
           'cut_union_reading': float(cuts[j]), 'plateau': [float(lo), float(hi)], 'tied_cuts': [float(cuts[k]) for k in ties],
           'cut_grid_reading': float(gc[jg]), 'right_grid_reading': int(tg[jg])}, open('one_radius.json', 'w'), indent=1)
