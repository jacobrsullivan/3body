"""Red-team check (leakage lens), DEVELOPMENT PHASE. Sets D and C2: how far the candidates lie from measured
development orbits in the mass plane, how alike development neighbours are, and how well the measured radius of
the nearest measured development orbit predicts a development orbit's radius (leave one out).
Reads ids of test candidates (the masses are in the id) and outcomes of development orbits. Prints counts only."""
import json, pathlib
import numpy as np, pandas as pd
ROOT = pathlib.Path(__file__).resolve().parents[2]
print("DEVELOPMENT PHASE red-team check: ids of test candidates; outcomes of development orbits only")
def mm(i):
    a, b = i.rsplit(':', 1)[1].split('_'); return float(a), float(b)
dev = pd.read_parquet(ROOT/'results/104_dev_master/dev_orbits.parquet', columns=['set', 'orbit_id', 'subset'])
rad = pd.read_csv(ROOT/'results/118_cap_judge/orbit_radii.csv')
ix = pd.read_parquet(ROOT/'data/derived/orbit_index.parquet', columns=['record_id', 'subset', 'is_view'])
hw = lambda x: (np.quantile(x, .84) - np.quantile(x, .16)) / 2
for name, f, subset, devsets, nwalk in (('D', 'results/102_round3_sets/D_candidates.json', 'roadmap_case1', ['R3', 'pilot1'], 177),
                                        ('C2', 'results/110_round3_test/sets/C2_candidates.json', 'roadmap_case2', ['R4', 'pilot2'], 235)):
    cand = json.load(open(ROOT/f))['candidates_in_draw_order']
    fam = ix[(ix.subset == subset) & (~ix.is_view)].record_id.tolist()
    F = np.array([mm(i) for i in fam]); C = np.array([mm(i) for i in cand])
    dv = dev[dev['set'].isin(devsets)].orbit_id.unique().tolist(); V = np.array([mm(i) for i in dv])
    st = np.array([np.median(np.diff(np.unique(F[:, 0]))), np.median(np.diff(np.unique(F[:, 1])))])
    print(f'--- set {name}: family {len(fam)} records; typical grid step {st[0]:.4f} and {st[1]:.4f}; development orbits with neighbour runs: {len(dv)}')
    w = np.max(np.abs(C[:, None, :] - V[None, :, :]) / st, axis=2).min(1)[:nwalk]
    print(f'    earliest {nwalk} candidates (the expected walk): grid steps to the nearest measured development orbit: min {w.min():.0f}, '
          f'25% {np.quantile(w, .25):.0f}, median {np.median(w):.0f}, 75% {np.quantile(w, .75):.0f}; within 2 / 5 / 10 steps: '
          f'{int((w <= 2).sum())} / {int((w <= 5).sum())} / {int((w <= 10).sum())}')
    r = rad[rad['set'].isin(devsets)].drop_duplicates('id'); r = r[(r.code == 0) & (r.PE > 0)].reset_index(drop=True)
    lr = np.log10(r.rho50.values); X = lr - np.log10(r.PE.values); G = np.array([mm(i) for i in r.id]) / st
    Dm = np.abs(G[:, None, :] - G[None, :, :]).max(2); iu = np.triu_indices(len(r), 1); dd = Dm[iu]
    print(f'    development: {len(r)} orbits with a radius inside the ladder; sd of x {X.std():.3f}; sd of log10 rho_50 {lr.std():.3f}')
    for lo, hi in [(0, 2), (3, 5), (6, 10), (11, 20), (21, 50), (51, 1e9)]:
        m = (dd >= lo) & (dd <= hi)
        if m.sum() >= 8:
            i, j = iu[0][m], iu[1][m]
            print(f'       pairs at {lo} to {hi if hi < 1e8 else "more"} steps: {int(m.sum())}; correlation of x {np.corrcoef(np.r_[X[i], X[j]], np.r_[X[j], X[i]])[0, 1]:+.2f}; '
                  f'of log10 rho_50 {np.corrcoef(np.r_[lr[i], lr[j]], np.r_[lr[j], lr[i]])[0, 1]:+.2f}')
    np.fill_diagonal(Dm, 1e9); j = Dm.argmin(1)
    x_nn, x_med = lr - lr[j], lr - np.median(lr)
    print(f'    leave one out, distance to the nearest other development orbit: median {np.median(Dm.min(1)):.0f} steps')
    print(f'       P:                                  median x {np.median(X):+.3f}; half width {hw(X):.3f}; within a factor 2: {int((np.abs(X) <= 0.301).sum())} of {len(r)}')
    print(f'       radius of the nearest measured orbit: median x {np.median(x_nn):+.3f}; half width {hw(x_nn):.3f}; within a factor 2: {int((np.abs(x_nn) <= 0.301).sum())} of {len(r)}')
    print(f'       one radius (the median):             half width {hw(x_med):.3f}; within a factor 2: {int((np.abs(x_med) <= 0.301).sum())} of {len(r)}')
# the same leave-one-out comparison on the opened family (stand-in for set A)
r = rad[rad['set'] == 'opened']; r = r[(r.code == 0) & (r.PE > 0)].reset_index(drop=True)
lr = np.log10(r.rho50.values); X = lr - np.log10(r.PE.values); G = np.array([mm(i) for i in r.id]) / 0.001
Dm = np.abs(G[:, None, :] - G[None, :, :]).max(2); np.fill_diagonal(Dm, 1e9); j = Dm.argmin(1)
print(f'--- opened family, {len(r)} development orbits, leave one out (median distance to the nearest other {np.median(Dm.min(1)):.0f} steps): '
      f'half width of x: P {hw(X):.3f}; radius of the nearest measured orbit {hw(lr - lr[j]):.3f}; one radius {hw(lr - np.median(lr)):.3f}')
