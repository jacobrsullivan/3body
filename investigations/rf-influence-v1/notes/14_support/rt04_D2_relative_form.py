import pathlib, sys; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from rt import *
print("DEVELOPMENT PHASE: development orbits only (set R3); a repair option for bar D2 is scored, nothing is decided here.")
rng=np.random.default_rng(1122334455)
o,s,orbs=load('D'); ins=o[o.in_scope].reset_index(drop=True)
LAD=np.array([0.01,0.018,0.03,0.056,0.1,0.178,0.3,0.56]); CUTS=cuts_of(LAD)
data=[]
for i in ins.orbit:
    g=s[s.orbit==i].sort_values('rho'); data.append((g.rho.values, g.n_regular.values.astype(float), g.n.values.astype(float)))
lg=np.linspace(np.log(0.02),np.log(0.4),600)
def centres(sl):
    rc=[]
    for r,k,n in data:
        p=np.clip(1/(1+np.exp(sl*(np.log(r)[None,:]-lg[:,None]))),1e-9,1-1e-9)
        rc.append(np.exp(lg[(k*np.log(p)+(n-k)*np.log(1-p)).sum(axis=1).argmax()]))
    return np.array(rc)
r50=np.array([orbs[i].r50 for i in ins.orbit]); P=ins.PE.values.astype(float)
def hw(v): return (np.percentile(v,84)-np.percentile(v,16))/2
def sim(cen,slope,two_stage,NS=2000,n_draw=96):
    n=len(cen); R=[]
    for b in range(NS):
        pool=rng.integers(0,n,n) if two_stage else np.arange(n)
        idx=pool[rng.integers(0,n,n_draw)]
        sh=rng.binomial(32,1/(1+(LAD[None,:]/cen[idx][:,None])**slope))/32
        ol=[Orb(LAD,sh[i]) for i in range(n_draw)]
        lr=np.array([math.log10(ob.r50) if ob.code==0 else np.nan for ob in ol]); m=~np.isnan(lr)
        xp=lr[m]-np.log10(P[idx][m]); pv=P[idx][rng.permutation(n_draw)]; xs=lr[m]-np.log10(pv[m])
        R.append((hw(xp)/hw(lr[m]), hw(xs)/hw(lr[m]), hw(xp)-hw(lr[m]), hw(xs)-hw(lr[m])))
    return np.array(R)
for name,cen,sl in [('experiment-112 model',r50,4.7),('centre refitted, exponent 5.25',centres(5.25),5.25)]:
    for ts in (False,True):
        R=sim(cen,sl,ts)
        print(f"{name} | {'two-stage' if ts else 'plain'}: ratio hw_x(P)/hw(log rho50) median {np.median(R[:,0]):.2f}; P(ratio<=0.80): P {np.mean(R[:,0]<=0.8):.3f}, shuffled {np.mean(R[:,1]<=0.8):.3f}; P(ratio<=0.85): P {np.mean(R[:,0]<=0.85):.3f}, shuffled {np.mean(R[:,1]<=0.85):.3f}; P(diff<=-0.02): P {np.mean(R[:,2]<=-0.02):.3f}, shuffled {np.mean(R[:,3]<=-0.02):.3f}")
