"""Red-team check (leakage lens), DEVELOPMENT PHASE; nothing here is a test result. Red-team: where the proposed orbits of set A sit on the mass grid relative to measured development orbits.
Reads ids (masses are in the id) of test orbits, and development outcomes. Prints counts only."""
import json, numpy as np, pandas as pd, collections, pathlib
ROOT = pathlib.Path(__file__).resolve().parents[2]
print("DEVELOPMENT PHASE red-team check; ids and masses of test orbits only; outcomes of development orbits only")
def grid(oid):
    a, b = oid.rsplit(':', 1)[1].split('_'); return int(round(float(a)*1000)), int(round(float(b)*1000))
A = json.load(open(ROOT/'results/102_round3_sets/A_candidates.json'))
samp = {n: s['proposed_sample'] for n, s in A['strata'].items() if s['proposed_sample']}
s417 = [s['id'] for s in json.load(open(ROOT/'results/080_lockbox/liliao_large__nonhier135445/sample.json'))['sample']]
dev = pd.read_parquet(ROOT/'results/104_dev_master/dev_orbits.parquet', columns=['set','orbit_id','m1','m2','stratum','omega_1','omega_2'])
dev = dev[dev['set']=='opened']
rad = pd.read_csv(ROOT/'results/118_cap_judge/orbit_radii.csv'); rad = rad[rad['set']=='opened'].set_index('id')
st141 = list(dev['orbit_id'])
excl = json.load(open(ROOT/'results/102_round3_sets/A_exclusions.json'))
ex_all = excl['excluded_ids']
g417 = np.array([grid(i) for i in s417]); g141 = np.array([grid(i) for i in st141]); gex = np.array([grid(i) for i in ex_all])
def cheb(a, B): return np.abs(B - np.array(a)[None,:]).max(1).min()
print('measured: 417 orbits of opening 1, of which linearly stable', len(st141), '; excluded in all', len(ex_all))
for n, ids in samp.items():
    d417 = np.array([cheb(grid(i), g417) for i in ids]); d141 = np.array([cheb(grid(i), g141) for i in ids]); dex = np.array([cheb(grid(i), gex) for i in ids])
    q = lambda x: 'min %d, 25%% %d, median %d, 75%% %d, max %d' % tuple(np.quantile(x, [0, .25, .5, .75, 1]).astype(int))
    print(f'{n} (n={len(ids)}): grid steps to nearest of the 417: {q(d417)} | to nearest measured linearly stable (141): {q(d141)} | to nearest of the 1,172 excluded: {q(dex)}')
    print(f'      within 2 / 5 / 10 / 20 steps of a measured linearly stable orbit: {int((d141<=2).sum())} / {int((d141<=5).sum())} / {int((d141<=10).sum())} / {int((d141<=20).sum())}')
# mirror in the mass plane
set417 = set(map(tuple, g417)); set141 = set(map(tuple, g141))
allA = [i for ids in samp.values() for i in ids]
mir417 = sum((grid(i)[1], grid(i)[0]) in set417 for i in allA); mir141 = sum((grid(i)[1], grid(i)[0]) in set141 for i in allA)
print('A orbits whose mirror point (m1 <-> m2) is one of the 417 measured:', mir417, '; one of the 141:', mir141)
gA = np.array([grid(i) for i in allA]); 
def cheb_m(a, B): return np.abs(B - np.array([a[1], a[0]])[None,:]).max(1).min()
dm = np.array([cheb_m(grid(i), g141) for i in [x for n in ('st2','st3','st4') for x in samp[n]]])
print('linearly stable A orbits: grid steps from the MIRROR point to nearest measured linearly stable orbit: min %d, median %d; within 2: %d, within 5: %d' % (dm.min(), np.median(dm), (dm<=2).sum(), (dm<=5).sum()))
# how alike are development neighbours on the grid? (development outcomes only)
dev = dev.set_index('orbit_id').join(rad[['rho50','code','PE','rho_geo']], how='left')
dev['x'] = np.log10(dev['rho50']/dev['PE']); dev['lr'] = np.log10(dev['rho50'])
ok = dev[(dev['code']==0) & np.isfinite(dev['x'])]
G = np.array([grid(i) for i in ok.index]); X = ok['x'].values; LR = ok['lr'].values
D = np.abs(G[:,None,:]-G[None,:,:]).max(2); iu = np.triu_indices(len(ok), 1)
dd, dx, dl = D[iu], np.abs(X[:,None]-X[None,:])[iu], np.abs(LR[:,None]-LR[None,:])[iu]
print('development, opened family, %d linearly stable orbits with a radius inside the ladder: sd of x %.3f, sd of log10 rho_50 %.3f' % (len(ok), X.std(), LR.std()))
print('pairs of development orbits by grid distance: n pairs | median |dx| | median |d log10 rho_50| | corr of x')
for lo, hi in [(1,1),(2,2),(3,5),(6,10),(11,20),(21,50),(51,1000)]:
    m = (dd>=lo)&(dd<=hi)
    if m.sum() >= 5:
        i, j = iu[0][m], iu[1][m]
        c = np.corrcoef(np.r_[X[i], X[j]], np.r_[X[j], X[i]])[0,1]
        cl = np.corrcoef(np.r_[LR[i], LR[j]], np.r_[LR[j], LR[i]])[0,1]
        print(f'  {lo:>3}-{hi:<4}: {int(m.sum()):5d} | {np.median(dx[m]):.3f} | {np.median(dl[m]):.3f} | corr x {c:+.2f} | corr log rho50 {cl:+.2f}')
# the family as a surface
lab_n = 135445
print('grid points 301 x 501 =', 301*501, '; orbits', lab_n, '; one id per mass point (ids are the two masses)')
# where the linearly stable test orbits lie relative to the hull of measured stable orbits: by block
print('stratum of the 141 measured:', dict(collections.Counter(dev['stratum'])))
