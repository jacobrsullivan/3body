# Scale-invariant period per syzygy, T*/N_syz, for the 971 linearly stable i.c.s, by stability region.
# Usage: python period_per_syzygy.py <dir with the files fetched by fetch_tables.sh>
import sys, re, numpy as np
D = sys.argv[1]
T = {}; key = {}
for line in open(D+'/stab_ics_num.txt'):
    p = line.split(); i = int(p[0].rstrip(')')); T[i] = float(p[4]); key[(p[1][:40], p[2][:40])] = i
L = {}
for line in open(D+'/stab_syz.txt'):
    m = re.match(r'\s*(\d+)\)\s+(\d+)\s+(\d+)', line); L[int(m.group(1))] = int(m.group(3))
reg = {}
for r in ['Eight', 'Broucke', 'Intermediate_Moth', 'Shubart_S']:
    for line in open(D+'/stab_'+r+'.txt'):
        p = line.split(); reg[key[(p[1][:40], p[2][:40])]] = r
x = np.array([L[i] for i in sorted(T)]); y = np.array([T[i] for i in sorted(T)]); c = np.polyfit(x, y, 1)
print('all 971: T*/N_syz min %.4f max %.4f mean %.4f ; fit T* = %.5f N %+.4f ; max|resid| %.3f ; corr %.6f' % ((y/x).min(), (y/x).max(), (y/x).mean(), c[0], c[1], np.abs(y-np.polyval(c, x)).max(), np.corrcoef(x, y)[0, 1]))
for r in ['Eight', 'Broucke', 'Intermediate_Moth', 'Shubart_S']:
    ii = [i for i in sorted(T) if reg[i] == r]; xr = np.array([L[i] for i in ii]); yr = np.array([T[i] for i in ii]); c = np.polyfit(xr, yr, 1)
    print('  %-18s n=%d  T*/N_syz in [%.4f, %.4f]  fit T* = %.5f N %+.4f  max|resid| %.3f  T* range [%.2f, %.2f]' % (r, len(ii), (yr/xr).min(), (yr/xr).max(), c[0], c[1], np.abs(yr-np.polyval(c, xr)).max(), yr.min(), yr.max()))
