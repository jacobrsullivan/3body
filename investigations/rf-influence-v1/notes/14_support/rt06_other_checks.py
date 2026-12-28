"""Red-team statistics, other checks (DEVELOPMENT PHASE; development orbits only; not a test).

What is read: the development stand-in tables of results/112_round3_stats/standins/, the
development reports of results/112_round3_stats/dev_reports/, the two exclusion lists, and, of
the test lists of sets L and H, the three family parameters of the candidates only (as the list
stage of the pipeline reads them). Nothing of set U (family hpro114) is read. No orbit is
integrated, prepared or predicted. Run time about 10 s, one process.

Run from the campaign folder:
    PYTHONDONTWRITEBYTECODE=1 .env/bin/python -B notes/14_support/rt06_other_checks.py
"""
import pathlib, sys; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from rt import *

print("DEVELOPMENT PHASE: development orbits only; nothing here is a test result.")
rng = np.random.default_rng(555)


def hw(v):
    return (np.percentile(v, 84) - np.percentile(v, 16)) / 2


# ---- 1. point values of the bar statistics against the reports of r3_analyse.py ---------------
print("\n[1] bar statistics on the in-scope development orbits: this code / r3_analyse.py")
for k in ['A', 'D', 'C2', 'L', 'H']:
    o, s, orbs = load(k)
    ins = o[o.in_scope]
    ol = [orbs[i] for i in ins.orbit]
    A = prep(ol, {'PE': ins.PE.values}, cuts_of(sorted(set(s.rho))))
    st = stats_idx(A, np.arange(len(ol)))
    j = json.load(open(ROOT + f'results/112_round3_stats/dev_reports/r3_analysis_{k}_dev_in_scope.json'))['bar_statistics']
    print(f"  {k}: n {len(ol)}; near pairs {int(A['nn'].sum())}; P {st['nearP']:.4f} / {j['near_P']:.4f}; C0 {st['nearC0']:.4f} / {j['near_C0']:.4f}; "
          f"median x {st['med']:+.4f} / {j['median_x_P']:+.4f}; half width {st['hw']:.4f} / {j['half_width_x_P']:.4f}")

# ---- 2. near pairs per orbit as a function of the measured radius (arithmetic on the ladders) ---
print("\n[2] near pairs per orbit on the registered ladders")
LAD = {'A and C2': [1e-05, 3e-05, 0.0001, 0.0003, 0.001, 0.003, 0.01, 0.03, 0.1], 'D': [0.01, 0.018, 0.03, 0.056, 0.1, 0.178, 0.3, 0.56],
       'L': [1e-05, 1.78e-05, 3.16e-05, 5.62e-05, 0.0001, 0.000178, 0.000316, 0.000562, 0.001, 0.00178, 0.00316, 0.00562, 0.01, 0.0178, 0.0316, 0.0562, 0.1],
       'H': [1e-05, 3.16e-05, 0.0001, 0.000316, 0.001, 0.00178, 0.00316, 0.00562, 0.01, 0.0178, 0.0316, 0.0422, 0.0562, 0.075, 0.1, 0.133, 0.178, 0.237, 0.316, 0.422, 0.562, 1],
       'U': [1e-05, 3.16e-05, 0.0001, 0.000316, 0.001, 0.00178, 0.00316, 0.00422, 0.00562, 0.0075, 0.01, 0.0133, 0.0178, 0.0237, 0.0316, 0.0422, 0.0562, 0.075, 0.1, 0.133, 0.178, 0.237, 0.316, 0.422, 0.562]}
for k, l in LAD.items():
    l = np.array(l)
    grid = np.exp(np.linspace(np.log(l[0] * 1.001), np.log(l[-1] * 0.999), 4000))
    nn = np.array([(np.abs(np.log10(l / g)) <= 0.5).sum() for g in grid])
    print(f"  ladder {k}: radius inside the ladder: {nn.min()} to {nn.max()} near pairs; radius below the ladder (coded): "
          f"{int((np.abs(np.log10(l / (l[0] / 3))) <= 0.5).sum())}; above (coded): {int((np.abs(np.log10(l / (l[-1] * 3))) <= 0.5).sum())}")

# ---- 3. pair-weighted against orbit-weighted share right --------------------------------------
print("\n[3] P minus C0: pairs pooled (registered) / mean of the per-orbit shares")
for kk in ['A', 'C2', 'L', 'D', 'H']:
    o, s, orbs = load(kk)
    ins = o[o.in_scope].reset_index(drop=True)
    ol = [orbs[i] for i in ins.orbit]
    cuts = cuts_of(sorted(set(s.rho)))
    nn = np.array([ob.nn for ob in ol])
    k = np.array([ob.right(float(p)) for ob, p in zip(ol, ins.PE)])
    kc = np.array([[ob.right(float(c)) for c in cuts] for ob in ol])
    print(f"  {kk}: pairs per orbit (count of orbits with 0, 1, 2, ... pairs) {np.bincount(nn).tolist()}; "
          f"{k.sum() / nn.sum() - kc.sum(0).max() / nn.sum():+.3f} / {(k / nn).mean() - (kc / nn[:, None]).mean(0).max():+.3f}")

# ---- 4. rules that know only the family parameters ----------------------------------------------
print("\n[4] rules that use the family parameters and nothing of the dynamics of the single orbit")
o, s, orbs = load('H')
ins = o[o.in_scope].reset_index(drop=True)
ol = [orbs[i] for i in ins.orbit]
cuts = cuts_of(sorted(set(s.rho)))
nn = np.array([ob.nn for ob in ol], float)
k = np.array([ob.right(float(p)) for ob, p in zip(ol, ins.PE)], float)
kc = np.array([[ob.right(float(c)) for c in cuts] for ob in ol], float)
r50 = np.array([ob.r50 for ob in ol])
X = ins.X.values
edges = [1, 1.5, 2.5, 4, 8.0001]
band = np.digitize(X, edges) - 1
tot_band = sum(kc[band == b].sum(0).max() for b in range(4))
b_, a_ = np.polyfit(np.log10(X), np.log10(r50), 1)
kpl = np.array([ob.right(float(10 ** (a_ + b_ * math.log10(xx)))) for ob, xx in zip(ol, X)], float)
kloo = 0
for i in range(len(ol)):
    m = np.arange(len(ol)) != i
    b1, a1 = np.polyfit(np.log10(X[m]), np.log10(r50[m]), 1)
    kloo += ol[i].right(float(10 ** (a1 + b1 * math.log10(X[i]))))
print(f"  hier114 development set ({len(ol)} orbits, {int(nn.sum())} near pairs): share of near pairs right: P {k.sum() / nn.sum():.3f}; "
      f"one refitted radius (C0) {kc.sum(0).max() / nn.sum():.3f}; one radius refitted in each band of X {tot_band / nn.sum():.3f}; "
      f"power law in X fitted to the same radii (exponent {b_:.2f}) {kpl.sum() / nn.sum():.3f}; the same fitted with the scored orbit left out {kloo / nn.sum():.3f}")
print(f"  rank correlation: rho_50 with X {pd.Series(r50).corr(pd.Series(X), method='spearman'):.3f}; P with X {pd.Series(ins.PE).corr(pd.Series(X), method='spearman'):.3f}; "
      f"x of P with X {pd.Series(np.log10(r50 / ins.PE.values)).corr(pd.Series(X), method='spearman'):.3f}")
x = np.log10(r50 / ins.PE.values)
o2, s2, orbs2 = load('L')
ins2 = o2[o2.in_scope].reset_index(drop=True)
ol2 = [orbs2[i] for i in ins2.orbit]
cuts2 = cuts_of(sorted(set(s2.rho)))
nn2 = np.array([ob.nn for ob in ol2], float)
k2 = np.array([ob.right(float(p)) for ob, p in zip(ol2, ins2.PE)], float)
kc2 = np.array([[ob.right(float(c)) for c in cuts2] for ob in ol2], float)
r502 = np.array([ob.r50 for ob in ol2])
A_ = np.c_[np.ones(len(ins2)), ins2.beta.values, ins2.e.values, np.log10(ins2.q.values)]
kloo2 = 0
for i in range(len(ol2)):
    m = np.arange(len(ol2)) != i
    c1, *_ = np.linalg.lstsq(A_[m], np.log10(r502[m]), rcond=None)
    kloo2 += ol2[i].right(float(10 ** (A_[i] @ c1)))
print(f"  Lagrange development set ({len(ol2)} orbits): P {k2.sum() / nn2.sum():.3f}; C0 {kc2.sum(0).max() / nn2.sum():.3f}; "
      f"linear fit of log rho_50 on (beta, e, log q) with the scored orbit left out {kloo2 / nn2.sum():.3f}")

# ---- 5. bar H1 with the X composition of the H test list (family parameter only) ---------------
print("\n[5] bar H1 with the composition in X of the opening candidates of the H test list (X of the candidates only)")
H = json.load(open(ROOT + 'results/114_unseen_family/test_list_records.json'))
Xt = np.array([r['given']['X_nominal_period_ratio'] for r in H['records']], float)
Pt = np.array([[r['given']['q_in_m3_over_m2'], r['given']['q_out_m1_over_pair'], r['given']['X_nominal_period_ratio']] for r in H['records']], float)
ex = json.load(open(ROOT + 'results/116_hier_dev/dev_exclusion_list.json'))
E = np.array([[r[1], r[2], r[3]] for r in ex['orbits']], float)
rel = (np.abs(Pt[:, None, :] - E[None, :, :]) / np.abs(E[None, :, :])).max(axis=2)
print(f"  H: {len(Pt)} candidates, {len(E)} exclusion entries, candidates equal to an entry within 1e-9: {int((rel < 1e-9).sum())}; nearest {rel.min():.4f}")
xc3 = np.array([orbs[i].x(0.12834240872314703) for i in ins.orbit])
comp = np.histogram(Xt[:66], edges)[0]
comp64 = np.round(comp * 64 / comp.sum()).astype(int)
for ts in (False, True):
    ok, ok3, med = [], [], []
    for _ in range(4000):
        idx = []
        for bb in range(4):
            pool = np.flatnonzero(band == bb)
            if ts:
                pool = pool[rng.integers(0, len(pool), len(pool))]
            idx.append(pool[rng.integers(0, len(pool), comp64[bb])])
        idx = np.concatenate(idx)
        med.append(np.median(x[idx]))
        ok.append(abs(med[-1]) <= 0.25)
        ok3.append(abs(np.median(xc3[idx])) <= 0.25)
    print(f"  bands of X among the 66 opening candidates {comp.tolist()} (development set: {np.bincount(band).tolist()}); {'two-stage' if ts else 'plain'} draw: "
          f"H1 met by P {np.mean(ok):.3f}, by C3 {np.mean(ok3):.3f}; median x of P, 5 % / 50 % / 95 %: {np.percentile(med, [5, 50, 95]).round(3).tolist()}")

# ---- 6. set L: test parameters against the exclusion list; share of the band of beta -----------
print("\n[6] set L: parameters of the test candidates only")
sys.path.insert(0, ROOT + 'experiments/111_lagrange_rehearsal')
import lagrange_family as LF  # noqa: E402
T = np.asarray(LF.test_params()).copy()
exl = json.load(open(ROOT + 'results/113_lagrange_dev/dev_exclusion_list.json'))
El = np.array([[r[1], r[2], r[3]] for r in exl['orbits']], float)
T[:, 1] = np.log10(T[:, 1]) if T[:, 1].min() > 0 else T[:, 1]
El[:, 1] = np.log10(El[:, 1])
lo, hi = np.array([0.08, -1.5, 0.10]), np.array([1.25, 0, 0.60])
d = np.abs((T[:, None, :] - El[None, :, :]) / (hi - lo)).max(axis=2)
print(f"  L: {len(T)} candidates, {len(El)} exclusion entries, exact matches {int((d < 1e-9).sum())}, smallest distance in the unit box {d.min():.5f}")
print(f"  share of all test candidates with beta from 0.08 to 0.12: {((T[:, 0] >= 0.08) & (T[:, 0] <= 0.12)).mean():.4f} "
      f"(in-scope development orbits in the band: {int((ins2.beta.between(0.08, 0.12)).sum())} of {len(ins2)})")

# ---- 7. reading a radius from two half-decade rungs: hier114 orbits measured on a fine ladder ----
print("\n[7] hier114 development orbits with a radius between 0.0316 and 0.1 on the fine ladder, read again from the two rungs 0.0316 and 0.1 alone")
allin = o[o.in_scope]
shift = []
for i in allin.orbit:
    ob = orbs[i]
    if 0.0316 < ob.r50 < 0.1:
        j1, j2 = int(np.argmin(abs(ob.r - 0.0316))), int(np.argmin(abs(ob.r - 0.1)))
        r2, c2 = rho50([ob.r[j1], ob.r[j2]], [ob.s[j1], ob.s[j2]])
        if c2 == 0:
            shift.append(math.log10(r2 / ob.r50))
print(f"  n = {len(shift)}; log10(two-rung radius / fine-ladder radius): median {np.median(shift):+.3f}, range {min(shift):+.3f} to {max(shift):+.3f}")

# ---- 8. set D without a share-curve model: the 12 radii read across 0.03 to 0.1 moved up -------
print("\n[8] set D (R3, 26 in-scope orbits), no share-curve model: the radii of the orbits measured on nine rungs moved up by a fixed amount")
oD, sD, orbsD = load('D')
insD = oD[oD.in_scope].reset_index(drop=True)
lr = np.log10([orbsD[i].r50 for i in insD.orbit])
nine = np.array([len(orbsD[i].r) == 9 for i in insD.orbit])
lp = np.log10(insD.PE.values)
C3 = math.log10(0.13341664064126332)
print(f"  orbits measured on nine rungs (top rung 0.1): {int(nine.sum())}; on thirteen: {int((~nine).sum())}; median x of P: {np.median((lr - lp)[nine]):+.3f} and {np.median((lr - lp)[~nine]):+.3f}")
for sh in (0.0, 0.03, 0.061, 0.08):
    l2 = lr + sh * nine
    out = []
    for ts in (False, True):
        a, b = [], []
        for _ in range(4000):
            pool = rng.integers(0, 26, 26) if ts else np.arange(26)
            idx = pool[rng.integers(0, 26, 96)]
            xx = l2[idx] - lp[idx]
            a.append(abs(np.median(xx)) <= 0.15 and hw(xx) <= 0.14)
            xc = l2[idx] - C3
            b.append(abs(np.median(xc)) <= 0.15 and hw(xc) <= 0.14)
        out.append((np.mean(a), np.mean(b)))
    print(f"  shift +{sh:.3f} dex: half width of log rho_50 {hw(l2):.3f}; both D bars met, plain / two-stage draw: P {out[0][0]:.3f} / {out[1][0]:.3f}; C3 {out[0][1]:.3f} / {out[1][1]:.3f}")

# ---- 9. the pattern rule of the overall conclusion, with made-up verdicts ------------------------
print("\n[9] conclude() of r3_analyse.py with made-up verdicts (no data)")
sys.path.insert(0, ROOT + 'experiments/110_round3_test')
import r3_analyse as R  # noqa: E402
base = dict(A='met', D='met', C2='met')
base['A-orbit'] = 'met'
for name, v in {'L uninformative, H uninformative, U met': dict(base, L='uninformative', H='uninformative', U='met'),
                'L met, H uninformative, U met': dict(base, L='met', H='uninformative', U='met'),
                'A not met, every other set uninformative': {'A': 'not met', 'A-orbit': 'uninformative', 'D': 'uninformative', 'C2': 'uninformative',
                                                             'L': 'uninformative', 'H': 'uninformative', 'U': 'uninformative'}}.items():
    c = R.conclude(v)
    print(f"  {name} -> pattern '{c['pattern']}'; the sentence ends: ...{c['sentence'][-120:]}")
