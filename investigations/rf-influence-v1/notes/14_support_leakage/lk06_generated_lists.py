"""Red-team check (leakage lens), DEVELOPMENT PHASE. Sets L and H: the test lists against the exclusion lists and the
pilot, by family parameters only. Nothing is computed on an orbit. The generator of set U is not imported."""
import sys, json, importlib.util, collections, hashlib, os, pathlib
import numpy as np
sys.dont_write_bytecode = True
assert not os.environ.get('RFI_UNSEAL_LOCKBOX')
ROOT = pathlib.Path(__file__).resolve().parents[2]
def mod(rel, name):
    spec = importlib.util.spec_from_file_location(name, ROOT/rel); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m
print("DEVELOPMENT PHASE red-team check: family parameters only; nothing computed on an orbit")
lf = mod('experiments/111_lagrange_rehearsal/lagrange_family.py', 'lf')
tp = np.asarray(lf.test_params(), float)
ex = json.load(open(ROOT/'results/113_lagrange_dev/dev_exclusion_list.json')); cols, rows = ex['columns'], ex['orbits']
E = np.array([[float(r[cols.index(n)]) for n in ('beta', 'q', 'e')] for r in rows])
kept = np.array([bool(r[cols.index('kept_for_neighbour_runs')]) for r in rows])
print('L: exclusion entries', len(E), dict(collections.Counter(r[cols.index('origin')] for r in rows)), '; kept for neighbour runs', int(kept.sum()))
def unit_L(p):
    R = lf.REGION
    lo = np.array([R['beta'][0], R['log10_q'][0], R['e'][0]]); hi = np.array([R['beta'][1], R['log10_q'][1], R['e'][1]])
    return (np.column_stack([p[:, 0], np.log10(p[:, 1]), p[:, 2]]) - lo) / (hi - lo)
uT, uE = unit_L(tp), unit_L(E)
d = np.sqrt(((uT[:, None, :] - uE[None, :, :]) ** 2).sum(-1)); dk = d[:, kept].min(1)
print('L: candidates with the parameters of an exclusion entry:', int((d.min(1) < 1e-9).sum()), 'of', len(tp))
print('L: distance (unit box of the region) from a candidate to the nearest MEASURED development orbit: min %.4f, median %.4f; within 0.05 / 0.10: %d / %d of %d'
      % (dk.min(), np.median(dk), int((dk < 0.05).sum()), int((dk < 0.10).sum()), len(tp)))
pp = np.asarray([p[1:] for p in lf.pilot_params()], float)
print('L: pilot orbits', len(pp), '; in the exclusion list:', int((np.sqrt(((unit_L(pp)[:, None, :] - uE[None, :, :]) ** 2).sum(-1)).min(1) < 1e-9).sum()),
      '; smallest distance pilot to test candidate %.4f' % np.sqrt(((uT[:, None, :] - unit_L(pp)[None, :, :]) ** 2).sum(-1)).min())
stored = {json.loads(l)['id']: json.loads(l) for l in open(ROOT/'results/111_lagrange_rehearsal/pilot_prep.jsonl')}
same = 0
for k, (idx, b, q, e) in enumerate(lf.pilot_params()):
    g = next(v for i, v in stored.items() if i.endswith(f'P{k}'))['given']
    same += [g['beta'], g['q_m3_over_m2'], g['eccentricity']] == [b, q, e]
print('L: pilot parameters recomputed from the present generator equal those stored before the pilot runs (pilot_prep.jsonl):', same, 'of', len(pp))
print('L: SHA-256 of test_params():', hashlib.sha256(np.ascontiguousarray(tp).tobytes()).hexdigest())
uf = mod('experiments/114_unseen_family/unseen_family.py', 'uf')
tph = np.asarray(uf.test_params(), float)
exh = json.load(open(ROOT/'results/116_hier_dev/dev_exclusion_list.json')); cols, rows = exh['columns'], exh['orbits']
Eh = np.array([[float(r[cols.index(n)]) for n in ('q_in', 'q_out', 'X')] for r in rows])
kh = np.array([bool(r[cols.index('kept_for_neighbour_runs')]) for r in rows])
def unit_H(p):
    lo = np.array([0.2, 0.2, 0.0]); hi = np.array([0.6, 0.8, np.log(8.0)])
    return (np.column_stack([p[:, 0], p[:, 1], np.log(p[:, 2])]) - lo) / (hi - lo)
d = np.sqrt(((unit_H(tph)[:, None, :] - unit_H(Eh)[None, :, :]) ** 2).sum(-1)); f = d[:70][:, kh].min(1)
print('H: exclusion entries', len(Eh), '; kept for neighbour runs', int(kh.sum()), '; candidates with the parameters of an entry:', int((d.min(1) < 1e-9).sum()), 'of', len(tph))
print('H: earliest 70 candidates: within 0.05 / 0.10 of a measured development orbit: %d / %d; median distance %.4f' % (int((f < 0.05).sum()), int((f < 0.10).sum()), np.median(f)))
bands = {'1 to 1.5': (1, 1.5), '1.5 to 2.5': (1.5, 2.5), '2.5 to 4': (2.5, 4), '4 to 8': (4, 8.0001)}
print('H: earliest 70 candidates by band of X:', {b: int(((tph[:70, 2] >= lo) & (tph[:70, 2] < hi)).sum()) for b, (lo, hi) in bands.items()})
print('H: measured development orbits by band of X:', {b: int(((Eh[kh][:, 2] >= lo) & (Eh[kh][:, 2] < hi)).sum()) for b, (lo, hi) in bands.items()})
