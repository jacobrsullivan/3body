# Checks on the published Sofia tables. Usage: python tables_check.py <dir with the files fetched by fetch_tables.sh>
import sys, re, itertools, collections
from mpmath import mp, mpf, mpc, floor, fabs, nint
mp.dps = 170
D = sys.argv[1]
def num(s): return mpf(s.replace('e','E'))

# ---------- A. 971 linearly stable i.c.s ----------
txt = open(D+'/stab_eig.txt').read()
blocks = re.split(r'i\.c\.\s+(\d+)', txt)[1:]
eig = {}; ang = {}
for k in range(0, len(blocks), 2):
    i = int(blocks[k]); b = blocks[k+1]
    e_part, a_part = b.split('stability angles:')
    lam = []
    for line in e_part.splitlines():
        m = re.match(r'\s*(-?[\d.]+e-?\d+)\s*([+-])\s*([\d.]+e-?\d+)i', line)
        if m: lam.append(mpc(num(m.group(1)), (1 if m.group(2)=='+' else -1)*num(m.group(3))))
    a = [num(x) for x in a_part.split()]
    eig[i] = lam; ang[i] = a
print('A1 entries:', len(eig), ' all have 4 eigenvalues:', all(len(v)==4 for v in eig.values()), ' 2 angles:', all(len(v)==2 for v in ang.values()))
print('A2 max | |lambda|-1 | =', mp.nstr(max(fabs(abs(l)-1) for v in eig.values() for l in v), 5))
# which angle is listed first?
first_bigger = sum(1 for a in ang.values() if a[0] > a[1])
print('A3 angle ordering: first>second in', first_bigger, 'of', len(ang), '; min angle', mp.nstr(min(min(a) for a in ang.values()),8), ' max angle', mp.nstr(max(max(a) for a in ang.values()),8))
# check angle = arg(lambda)/(2 pi) folded into (0,1/2)
import mpmath
bad = 0
for i in eig:
    th = sorted({mp.nstr(fabs(mpmath.arg(l))/(2*mp.pi), 30) for l in eig[i]})
    aa = sorted(mp.nstr(x, 30) for x in ang[i])
    if th != aa: bad += 1
print('A4 angles equal |arg lambda|/(2 pi) to 30 digits for', len(eig)-bad, 'of', len(eig))
# order-4 non-resonance: k1 w1 + k2 w2 = k0, 0<|k1|+|k2|<=4
ks = [(k1,k2) for k1 in range(-4,5) for k2 in range(-4,5) if 0 < abs(k1)+abs(k2) <= 4 and (k1>0 or (k1==0 and k2>0))]
def margin(w1,w2):
    best = None
    for k1,k2 in ks:
        x = k1*w1 + k2*w2
        d = fabs(x - nint(x))
        if best is None or d < best[0]: best = (d,k1,k2)
    return best
ms = {i: margin(*ang[i]) for i in ang}
worst = sorted(ms.items(), key=lambda t: t[1][0])[:6]
print('A5 order<=4 resonance margins, 6 smallest (i.c., dist to integer, k1, k2):')
for i,(d,k1,k2) in worst: print('    ', i, mp.nstr(d,6), k1, k2)
print('A5 number with margin < 1e-3:', sum(1 for v in ms.values() if v[0] < mpf('1e-3')), ' < 1e-6:', sum(1 for v in ms.values() if v[0] < mpf('1e-6')))
hist = collections.Counter((k1,k2) for (d,k1,k2) in ms.values())
print('A5 which (k1,k2) is nearest:', dict(hist))
# sign of det(I-P) on the reduced 4x4 and of det(I+P)
print('A6 sign det(I-P)>0 for all stable:', all((mp.re(mpmath.fprod([1-l for l in v])) > 0) for v in eig.values()))

# syzygy sequences and regions
syz = {}
for line in open(D+'/stab_syz.txt'):
    m = re.match(r'\s*(\d+)\)\s+(\d+)\s+(\d+)', line)
    if m: syz[int(m.group(1))] = (m.group(2), int(m.group(3)))
print('A7 syzygy entries:', len(syz), ' length field equals len(seq):', all(len(s)==n for s,n in syz.values()), ' alphabet:', sorted(set(''.join(s for s,_ in syz.values()))))
print('A7 immediate repeats (stutters) present in any sequence, cyclically:', any(any(s[j]==s[(j+1)%len(s)] for j in range(len(s))) for s,_ in syz.values()))
glob = {}
for line in open(D+'/stab_ics_num.txt'):
    p = line.split()
    glob[(p[1][:40], p[2][:40])] = int(p[0].rstrip(')'))
region = {}
for r in ['Eight','Broucke','Intermediate_Moth','Shubart_S']:
    for line in open(D+'/stab_'+r+'.txt'):
        p = line.split()
        if len(p) < 5: continue
        key = (p[1][:40], p[2][:40])
        region[glob[key]] = r
print('A8 region sizes:', dict(collections.Counter(region.values())), ' total mapped:', len(region))
def cyc_contains(s, pat):
    if len(pat) > 2*len(s): 
        return False
    return pat in (s + s + s)
P_BR = '213213'+'231231'
P_IM = '213213'+'2123'+'123123'
P_L1 = ('213'+'2123'+'123')*2
P_L2 = ('2123'+'123')*2
def classify(s):
    if re.fullmatch(r'(213)+', s) and (len(s)//3) % 2 == 0: return 'Eight'
    if cyc_contains(s, P_L1) or cyc_contains(s, P_L2): return 'Shubart_S'
    if cyc_contains(s, P_IM): return 'Intermediate_Moth'
    if cyc_contains(s, P_BR): return 'Broucke'
    return 'none'
conf = collections.Counter((region[i], classify(syz[i][0])) for i in region)
print('A9 confusion (database region, pattern rule as stated in the paper, tested in order Eight > largest > intermediate > Broucke):')
for k,v in sorted(conf.items()): print('    ', k, v)
# independence of the rules (how many satisfy each pattern, per region), linear and cyclic
for name,pat in [('Broucke (213)^2(231)^2',P_BR),('Interm (213)^2 2123 (123)^2',P_IM),('Large (213 2123 123)^2',P_L1),('Large (2123 123)^2',P_L2)]:
    c_lin = collections.Counter(region[i] for i in region if pat in syz[i][0])
    c_cyc = collections.Counter(region[i] for i in region if cyc_contains(syz[i][0], pat))
    print('A10 pattern', name, ' linear:', dict(c_lin), ' cyclic:', dict(c_cyc))
e8 = [i for i in region if region[i]=='Eight']
print('A11 Eight region: all of form (213)^(2k):', all(re.fullmatch(r'(213)+', syz[i][0]) and (len(syz[i][0])//3)%2==0 for i in e8), ' k range:', min(len(syz[i][0])//6 for i in e8), max(len(syz[i][0])//6 for i in e8))
print('A11 sequences of form (213)^(2k) outside the Eight region:', sum(1 for i in region if region[i]!='Eight' and re.fullmatch(r'(213)+', syz[i][0])))
lens = collections.defaultdict(list)
for i in region: lens[region[i]].append(syz[i][1])
for r,v in lens.items(): print('A12 syzygy length range', r, min(v), max(v), ' all even:', all(x%2==0 for x in v))

# ---------- B. 4860 free-fall orbits with central symmetry ----------
txt = open(D+'/sym_eig.txt').read()
blocks = re.split(r'i\.c\.\s+(\d+)\s*-->', txt)[1:]
types = collections.Counter(); detm = collections.Counter(); detp = collections.Counter(); he_sign = collections.Counter(); hh_sign = collections.Counter()
tol = mpf('1e-20')
for k in range(0, len(blocks), 2):
    b = blocks[k+1]; lam = []
    first = b.strip().split('\n\n')[0]          # first sub-block = the 4 eigenvalues; second = their moduli
    for line in first.splitlines():
        m = re.match(r'\s*(-?[\d.]+e-?\d+)\s*([+-])\s*([\d.]+e-?\d+)i', line)
        if m: lam.append(mpc(num(m.group(1)), (1 if m.group(2)=='+' else -1)*num(m.group(3))))
        else:
            m = re.match(r'\s*(-?[\d.]+e-?\d+)\s*$', line)
            if m: lam.append(mpc(num(m.group(1)), 0))
    assert len(lam) == 4, (blocks[k], len(lam))
    real = [l for l in lam if fabs(l.imag) < tol]
    unit = [l for l in lam if fabs(abs(l)-1) < mpf('1e-15') and fabs(l.imag) >= tol]
    if len(real) == 4:
        t = 'HH'; pos = sum(1 for l in real if l.real > 1); neg = sum(1 for l in real if l.real < -1); hh_sign[(pos,neg)] += 1
    elif len(real) == 2 and len(unit) == 2:
        t = 'HE'; he_sign['+' if real[0].real > 0 else '-'] += 1
    elif len(real) == 0 and len(unit) == 4: t = 'EE'
    elif len(real) == 0 and len(unit) == 0: t = 'LOX'
    else: t = 'other'
    types[t] += 1
    d1 = mpmath.fprod([1-l for l in lam]).real; d2 = mpmath.fprod([1+l for l in lam]).real
    detm[(t, '+' if d1 > 0 else '-')] += 1; detp[(t, '+' if d2 > 0 else '-')] += 1
print('B1 n orbits:', len(blocks)//2, ' types:', dict(types))
print('B2 sign det(I-P) by type:', dict(detm))
print('B3 sign det(I+P) by type:', dict(detp))
print('B4 HE: sign of the hyperbolic pair:', dict(he_sign), ' HH: (#pairs>1, #pairs<-1):', dict(hh_sign))
n = len(blocks)//2
neg1 = sum(v for (t,s),v in detm.items() if s=='-'); neg2 = sum(v for (t,s),v in detp.items() if s=='-')
print('B5 flagged unstable by det(I-P)<0:', neg1, 'of', n, ' by det(I+P)<0:', neg2)

# ---------- C. stable / hyperbolic-elliptic twin pairs ----------
def load(fn):
    rows = []
    for line in open(D+'/'+fn):
        p = line.split()
        if len(p) == 4: rows.append([num(x) for x in p])
    return rows
def pairs(fn):
    out = []; rows = []
    for line in open(D+'/'+fn):
        m = re.match(r'\s*(\d+)(?:\((\d+)\))?\s*o?\s+(\d\.\d+(?:e-?\d+)?)\s+(\d\.\d+(?:e-?\d+)?)\s*$', line)
        if m: rows.append((int(m.group(1)), num(m.group(3)), num(m.group(4))))
    for j in range(0, len(rows), 2): out.append((rows[j], rows[j+1]))
    return out
for label, allf, pf in [('satellites-821','sat_all.txt','sat_pairs.txt'), ('choreographies-462','chor_all.txt','chor_pairs.txt')]:
    rows = load(allf); pp = pairs(pf)
    print('C', label, 'solutions:', len(rows), ' pairs parsed:', len(pp))
    lower = 0
    for (a, b) in pp:
        st, he = (a, b) if a[2] < 1 else (b, a)     # stable member has second column < 1 (an angle); HE member has lambda > 1
        Ts, Th = rows[st[0]-1][3], rows[he[0]-1][3]
        rel = (Th - Ts)/Ts
        lower += (Ts < Th)
        print('    stable N=%d T*=%s | HE N=%d T*=%s | (T*_HE - T*_st)/T* = %s | lambda_HE-1 = %s | nu2_st = %s' % (st[0], mp.nstr(Ts, 22), he[0], mp.nstr(Th, 22), mp.nstr(rel, 4), mp.nstr(he[2]-1, 4), mp.nstr(st[2], 4)))
    print('C', label, ': stable twin has the smaller T* in', lower, 'of', len(pp), 'pairs')

# ---------- A13. margins by resonance order, and distribution of the smaller angle ----------
import math
def marg_order(w1, w2, order):
    best = None
    for k1 in range(-order, order+1):
        for k2 in range(-order, order+1):
            if abs(k1)+abs(k2) != order: continue
            x = k1*w1 + k2*w2; d = fabs(x - nint(x))
            if best is None or d < best: best = d
    return best
for order in (1,2,3,4):
    m = sorted(marg_order(ang[i][0], ang[i][1], order) for i in ang)
    print('A13 order', order, ': min', mp.nstr(m[0],4), ' median', mp.nstr(m[len(m)//2],4), ' count<1e-3:', sum(1 for x in m if x < mpf('1e-3')), ' <1e-6:', sum(1 for x in m if x < mpf('1e-6')), ' <1e-10:', sum(1 for x in m if x < mpf('1e-10')))
allm = sorted(min(marg_order(ang[i][0], ang[i][1], o) for o in (1,2,3,4)) for i in ang)
qs = [0, 0.1, 0.25, 0.5, 0.75, 0.9, 1.0]
print('A13 overall order<=4 margin quantiles', [(q, mp.nstr(allm[min(len(allm)-1, int(q*(len(allm)-1)))], 3)) for q in qs])
small = sorted(min(ang[i]) for i in ang); big = sorted(max(ang[i]) for i in ang)
print('A14 smaller angle quantiles', [(q, mp.nstr(small[int(q*(len(small)-1))], 3)) for q in qs])
print('A14 larger angle quantiles', [(q, mp.nstr(big[int(q*(len(big)-1))], 3)) for q in qs])
for r in ['Eight','Broucke','Intermediate_Moth','Shubart_S']:
    v = sorted(min(ang[i]) for i in region if region[i]==r)
    print('A14 region', r, 'n', len(v), 'median smaller angle', mp.nstr(v[len(v)//2],3), ' count smaller angle <1e-6:', sum(1 for x in v if x < mpf('1e-6')))
print('A15 figure-eight row (i.c. 1): angles', [mp.nstr(a, 20) for a in ang[1]], ' syzygy', syz[1])
